#!/usr/bin/env python3
"""Kaggle Free GPU Worker V15 (Tesla T4 x2, 0 VND electricity):
Small 23M Full-Corpus Polish + Real MUSAN CutMix + Alignment Outlier Filter + 2-Phase LR Annealing.

Attaches TWO Kaggle datasets (no re-upload of 11.37 GB base pack!):
  1. `hoangnt1209/loiban-asr-v14-full-pack` (153.25h clean FLAC shards, bpe.model, tokens.txt)
  2. `hoangnt1209/loiban-asr-v15-boost-pack` (init_small23m_v14.pt + 240 real MUSAN noise FLACs + upgraded trainer)

5 Key Upgrades over V14:
  1. Warm-start from 10-epoch converged `init_small23m_v14.pt` (val_wer 10.72%) + 14 epochs deep LR annealing.
  2. Real environmental noise CutMix (`--enable-musan True --musan-snr 5 20`) from 240 MUSAN clips (0% ESC-50 leak).
  3. Calibrated V8 field aug (`--field-aug-prob 0.45`) + 3-epoch final polish (`--polish-last-epochs 3` -> p=0.25)
     so clean/provincial tone nuances sharpen while Heavy-Reverb/Phone-Mic robustness improves further!
  4. Alignment outlier filter (`2.0 <= chars/sec <= 32.0`) removes corrupted MMS forced-alignment cuts.
  5. Wall-clock guard (`--max-wall-minutes 600`) + `/kaggle/working` checkpoint safety + dynamic `avail[-3:]` avg.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORK = Path("/kaggle/working")
TMP = Path("/kaggle/tmp/loiban_asr_v15")
OUT_ONNX = WORK / "onnx_release_small23m_v15"

K2_SHIM_INIT = '''import torch
import torch.nn.functional as F
from . import version

__version__ = version.__version__
with_cuda = True


class Fsa:
    pass


class DenseFsaVec:
    pass


class SymbolTable:
    def __init__(self, id2sym=None, sym2id=None):
        self._id2sym = id2sym or {}
        self._sym2id = sym2id or {}

    @classmethod
    def from_file(cls, filename):
        id2sym, sym2id = {}, {}
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 2:
                    sym, idx = parts[0], int(parts[1])
                    id2sym[idx] = sym
                    sym2id[sym] = idx
        return cls(id2sym, sym2id)

    def __getitem__(self, key):
        return self._id2sym[key] if isinstance(key, int) else self._sym2id[key]

    def __contains__(self, key):
        return (key in self._id2sym) if isinstance(key, int) else (key in self._sym2id)

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    @property
    def ids(self):
        return list(self._id2sym.keys())

    @property
    def symbols(self):
        return list(self._sym2id.keys())


class RaggedShape:
    def __init__(self, row_splits_tensor):
        self._row_splits = row_splits_tensor

    def row_splits(self, axis=1):
        return self._row_splits


class RaggedTensor:
    def __init__(self, data, values=None, device=None):
        if isinstance(data, RaggedTensor):
            self._rows = [list(r) for r in data._rows]
            self.device = device or data.device
        elif isinstance(data, torch.Tensor):
            self._rows = [list(r) for r in data.tolist()]
            self.device = device or data.device
        elif isinstance(data, list):
            self._rows = [list(r) for r in data]
            self.device = device or torch.device("cpu")
        else:
            raise TypeError(f"Unsupported RaggedTensor input: {type(data)}")
        self.dtype = torch.int32
        self._rebuild_cache()

    def _rebuild_cache(self):
        splits = [0]
        for r in self._rows:
            splits.append(splits[-1] + len(r))
        self._row_splits = torch.tensor(splits, dtype=torch.int32, device=self.device)
        flat = [item for r in self._rows for item in r]
        self.values = torch.tensor(flat, dtype=torch.int32, device=self.device)
        self.shape = RaggedShape(self._row_splits)
        self.dim0 = len(self._rows)
        self.num_axes = 2

    def tot_size(self, axis=0):
        return self.dim0 if axis == 0 else self.values.numel()

    def to(self, device):
        return RaggedTensor(self._rows, device=device)

    def pad(self, mode="constant", padding_value=0):
        max_len = max((len(r) for r in self._rows), default=0)
        padded = [r + [padding_value] * (max_len - len(r)) for r in self._rows]
        return torch.tensor(padded, dtype=torch.int64, device=self.device)

    def tolist(self):
        return [list(r) for r in self._rows]


class _RaggedOps:
    @staticmethod
    def cat(tensors, axis=0):
        device = tensors[0].device
        if axis == 0:
            rows = []
            for t in tensors:
                rows.extend(t._rows)
            return RaggedTensor(rows, device=device)
        elif axis == 1:
            rows = []
            for i in range(tensors[0].dim0):
                row = []
                for t in tensors:
                    row.extend(t._rows[i])
                rows.append(row)
            return RaggedTensor(rows, device=device)
        raise ValueError(f"Unsupported axis: {axis}")


ragged = _RaggedOps()


def swoosh_l(x: torch.Tensor) -> torch.Tensor:
    return F.softplus(x - 4.0) - 0.08 * x - 0.035


def swoosh_l_forward(x: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return F.softplus(x - 4.0) - 0.08 * x - 0.035


def swoosh_l_forward_and_deriv(x: torch.Tensor):
    with torch.no_grad():
        return F.softplus(x - 4.0) - 0.08 * x - 0.035, torch.sigmoid(x - 4.0) - 0.08


def swoosh_r(x: torch.Tensor) -> torch.Tensor:
    return F.softplus(x - 1.0) - 0.08 * x - 0.313261687


def swoosh_r_forward(x: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return F.softplus(x - 1.0) - 0.08 * x - 0.313261687


def swoosh_r_forward_and_deriv(x: torch.Tensor):
    with torch.no_grad():
        return F.softplus(x - 1.0) - 0.08 * x - 0.313261687, torch.sigmoid(x - 1.0) - 0.08
'''

K2_SHIM_VERSION = '''__version__ = "1.24.4"
__build_type__ = "Release"
__git_sha1__ = "pytorch-cu130-shim"
__git_date__ = "2026-12-17"
'''

KALDIALIGN_SHIM = '''def align(a, b, eps="<eps>"):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1): dp[i][0] = i
    for j in range(n + 1): dp[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    res = []
    i, j = m, n
    while i > 0 or j > 0:
        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else 1):
            res.append((a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            res.append((a[i - 1], eps)); i -= 1
        else:
            res.append((eps, b[j - 1])); j -= 1
    res.reverse()
    return res
'''

PATCHED_RNNT_BLOCK = '''        import torchaudio

        am_proj = self.joiner.encoder_proj(encoder_out).unsqueeze(2)
        lm_proj = self.joiner.decoder_proj(decoder_out).unsqueeze(1)
        logits = self.joiner(am_proj, lm_proj, project_input=False)

        targets_int32 = y_padded.to(device=encoder_out.device, dtype=torch.int32).contiguous()
        logit_lengths_int32 = encoder_out_lens.to(device=encoder_out.device, dtype=torch.int32).contiguous()
        target_lengths_int32 = y_lens.to(device=encoder_out.device, dtype=torch.int32).contiguous()

        with torch_autocast(enabled=False):
            simple_logits = (am.float().unsqueeze(2) + lm.float().unsqueeze(1)).contiguous()
            simple_loss = torchaudio.functional.rnnt_loss(
                logits=simple_logits,
                targets=targets_int32,
                logit_lengths=logit_lengths_int32,
                target_lengths=target_lengths_int32,
                blank=blank_id,
                reduction="sum",
            )
            pruned_loss = torchaudio.functional.rnnt_loss(
                logits=logits.float().contiguous(),
                targets=targets_int32,
                logit_lengths=logit_lengths_int32,
                target_lengths=target_lengths_int32,
                blank=blank_id,
                reduction="sum",
            )
'''


def sh(cmd: str, check: bool = True):
    print(f"\n$ {cmd}", flush=True)
    r = subprocess.run(cmd, shell=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {cmd}")


def install_shims_and_patch_icefall(shim_root: Path, ice_dir: Path):
    k2_dir = shim_root / "k2"
    k2_dir.mkdir(parents=True, exist_ok=True)
    (k2_dir / "__init__.py").write_text(K2_SHIM_INIT, encoding="utf-8")
    (k2_dir / "version.py").write_text(K2_SHIM_VERSION, encoding="utf-8")
    (shim_root / "kaldialign.py").write_text(KALDIALIGN_SHIM, encoding="utf-8")

    model_py = ice_dir / "egs/librispeech/ASR/zipformer/model.py"
    src = model_py.read_text(encoding="utf-8")
    pat = re.compile(
        r"        with torch_autocast\(enabled=False\):\n"
        r"            simple_loss, \(px_grad, py_grad\) = k2\.rnnt_loss_smoothed\(.*?"
        r"            pruned_loss = k2\.rnnt_loss_pruned\(.*?\n            \)\n",
        re.DOTALL,
    )
    new_src, n = pat.subn(PATCHED_RNNT_BLOCK, src, count=1)
    assert n == 1, "Failed to patch icefall model.py forward_transducer block!"
    model_py.write_text(new_src, encoding="utf-8")

    ckpt_py = ice_dir / "icefall/checkpoint.py"
    csrc = ckpt_py.read_text(encoding="utf-8")
    target_line = '"sampler": sampler.state_dict() if sampler is not None else None,'
    assert target_line in csrc, "Expected sampler.state_dict() line in icefall/checkpoint.py"
    ckpt_py.write_text(csrc.replace(target_line, '"sampler": None,'), encoding="utf-8")
    print("[✓] Installed k2/kaldialign shims + patched icefall model.py & checkpoint.py", flush=True)


def locate_datasets() -> tuple[Path, Path]:
    in_root = Path("/kaggle/input")
    v14_hits = list(in_root.rglob("train_v14_full.jsonl"))
    assert v14_hits, "Could not find train_v14_full.jsonl under /kaggle/input!"
    v14_dir = v14_hits[0].parent

    v15_hits = list(in_root.rglob("init_small23m_v14.pt"))
    assert v15_hits, "Could not find init_small23m_v14.pt under /kaggle/input!"
    v15_dir = v15_hits[0].parent

    print(f"[✓] Located V14_BASE = {v14_dir}", flush=True)
    print(f"[✓] Located V15_BOOST = {v15_dir}", flush=True)
    return v14_dir, v15_dir


def build_musan_and_fbank(v14_dir: Path, v15_dir: Path, fbank_dir: Path):
    import soundfile as sf
    import torch
    from lhotse import AudioSource, CutSet, Fbank, FbankConfig, MonoCut, Recording, SupervisionSegment
    from lhotse.features.io import NumpyFilesWriter

    try:
        import lilcom  # noqa: F401
        from lhotse.features.io import LilcomChunkyWriter
        writer_cls = LilcomChunkyWriter
        print("[✓] Using LilcomChunkyWriter (~4x smaller fbank, faster I/O!)", flush=True)
    except Exception:
        writer_cls = NumpyFilesWriter
        print("[*] Lilcom unavailable -> using NumpyFilesWriter", flush=True)

    torch.set_num_threads(1)
    fbank_dir.mkdir(parents=True, exist_ok=True)
    extractor = Fbank(FbankConfig(num_mel_bins=80))

    # 1. Extract REAL MUSAN noise cuts (~10 seconds!)
    t_m = time.time()
    musan_tmp = TMP / "musan_flac"
    if musan_tmp.exists():
        shutil.rmtree(musan_tmp)
    musan_tmp.mkdir(parents=True, exist_ok=True)
    with tarfile.open(v15_dir / "musan_real_noise.tar.pack", "r") as tf:
        tf.extractall(musan_tmp)
    m_rows = [json.loads(l) for l in (v15_dir / "musan_real_noise.jsonl").open(encoding="utf-8") if l.strip()]
    m_cuts = []
    for r in m_rows:
        ap = musan_tmp / r["filename"]
        if not ap.exists():
            continue
        info = sf.info(str(ap))
        dur = float(info.duration)
        if dur < 1.0:
            continue
        rec = Recording(
            id=f"musan_{r['id']}",
            sources=[AudioSource(type="file", channels=[0], source=str(ap))],
            sampling_rate=int(info.samplerate),
            num_samples=int(info.frames),
            duration=dur,
        )
        m_cuts.append(MonoCut(id=f"musan_{r['id']}", start=0.0, duration=dur, channel=0, recording=rec, supervisions=[]))
    musan_cs = CutSet.from_cuts(m_cuts).compute_and_store_features(
        extractor=extractor,
        storage_path=str(fbank_dir / "feats_musan"),
        storage_type=writer_cls,
        num_jobs=4,
    )
    musan_cs.to_file(fbank_dir / "musan_cuts.jsonl.gz")
    shutil.rmtree(musan_tmp)
    print(f"[✓] Built REAL MUSAN noise cuts: {len(musan_cs)} clips in {time.time()-t_m:.1f}s!", flush=True)

    # 2. Stream-extract V14 shards with alignment outlier filter + richer multi-dialect speed diversity
    train_rows = [json.loads(l) for l in (v14_dir / "train_v14_full.jsonl").open(encoding="utf-8") if l.strip()]
    dev_rows = [json.loads(l) for l in (v14_dir / "dev_v14_full.jsonl").open(encoding="utf-8") if l.strip()]

    by_shard_train: dict[str, list[dict]] = defaultdict(list)
    by_shard_dev: dict[str, list[dict]] = defaultdict(list)
    for r in train_rows:
        by_shard_train[r["shard"]].append(r)
    for r in dev_rows:
        by_shard_dev[r["shard"]].append(r)

    # 3x SP on non-VOV4 conversational/dialect sources; 1x alt speed (0.9 or 1.1) on BSL & V11 multi-speaker!
    SP3_SOURCES = {"v12_v12tv", "v12_v10conv", "v12_v9n", "v13_pakorn", "v13_prov", "v14_conv_ns", "v12_pakorn"}
    SP2_SOURCES = {"v12_bsl", "v12_v11"}

    shards = sorted(set(by_shard_train.keys()) | set(by_shard_dev.keys()))
    all_train_cuts = []
    all_dev_cuts = []
    filtered_outliers = 0
    t0 = time.time()

    for s_idx, sname in enumerate(shards):
        ts = time.time()
        cur_dir = TMP / f"cur_shard_{s_idx:02d}"
        if cur_dir.exists():
            shutil.rmtree(cur_dir)
        cur_dir.mkdir(parents=True, exist_ok=True)
        with tarfile.open(v14_dir / sname, "r") as tf:
            tf.extractall(cur_dir)

        def make_base_cuts(rows: list[dict], filter_outliers: bool):
            nonlocal filtered_outliers

            def _one(r):
                ap = cur_dir / r["filename"]
                if not ap.exists():
                    return None
                info = sf.info(str(ap))
                dur = float(info.duration)
                txt = (r.get("text") or "").strip().lower()
                if dur < 0.45 or dur > 20.0 or len(txt) < 2:
                    return ("OUTLIER", None)
                if filter_outliers:
                    cps = len(txt.replace(" ", "")) / max(0.25, dur)
                    # Drop clearly misaligned forced-alignment garbage (<2.0 or >32.0 chars/sec)
                    if cps < 2.0 or cps > 32.0:
                        return ("OUTLIER", None)
                rec = Recording(
                    id=r["id"],
                    sources=[AudioSource(type="file", channels=[0], source=str(ap))],
                    sampling_rate=int(info.samplerate),
                    num_samples=int(info.frames),
                    duration=dur,
                )
                sup = SupervisionSegment(
                    id=r["id"], recording_id=rec.id, start=0.0, duration=dur, text=txt, language="hmong"
                )
                return (
                    "OK",
                    (
                        MonoCut(id=r["id"], start=0.0, duration=dur, channel=0, recording=rec, supervisions=[sup]),
                        int(r.get("weight", 1)),
                        bool(r.get("speed_perturb", False)),
                        str(r.get("source", "")),
                    ),
                )

            with ThreadPoolExecutor(max_workers=8) as ex:
                res = list(ex.map(_one, rows, chunksize=64))
            ok = []
            for item in res:
                if item is None:
                    continue
                if item[0] == "OUTLIER":
                    filtered_outliers += 1
                else:
                    ok.append(item[1])
            return ok

        t_built = make_base_cuts(by_shard_train.get(sname, []), filter_outliers=True)
        if t_built:
            base_cuts = [x[0] for x in t_built]
            sp3_cuts = [x[0] for x in t_built if x[3] in SP3_SOURCES or len(x[0].supervisions[0].text.split()) <= 4]
            sp09_cuts = [x[0] for i, x in enumerate(t_built) if x[3] in SP2_SOURCES and (i % 2 == 0)]
            sp11_cuts = [x[0] for i, x in enumerate(t_built) if x[3] in SP2_SOURCES and (i % 2 == 1)]
            weights = {x[0].id: (x[1] if x[3] in SP3_SOURCES else (2 if x[3] == "v12_bsl" else 1)) for x in t_built}

            cs = CutSet.from_cuts(base_cuts)
            if sp3_cuts:
                s3 = CutSet.from_cuts(sp3_cuts)
                cs = cs + s3.perturb_speed(0.9) + s3.perturb_speed(1.1)
            if sp09_cuts:
                cs = cs + CutSet.from_cuts(sp09_cuts).perturb_speed(0.9)
            if sp11_cuts:
                cs = cs + CutSet.from_cuts(sp11_cuts).perturb_speed(1.1)

            cs = cs.compute_and_store_features(
                extractor=extractor,
                storage_path=str(fbank_dir / f"feats_S_{s_idx:02d}"),
                storage_type=writer_cls,
                num_jobs=4,
            )
            for c in cs:
                all_train_cuts.append(c)
                w = weights.get(c.id, 1)
                for k in range(1, w):
                    all_train_cuts.append(c.with_id(f"{c.id}_dup{k}"))

        d_built = make_base_cuts(by_shard_dev.get(sname, []), filter_outliers=False)
        if d_built:
            d_cs = CutSet.from_cuts([x[0] for x in d_built]).compute_and_store_features(
                extractor=extractor,
                storage_path=str(fbank_dir / f"feats_DEV_{s_idx:02d}"),
                storage_type=writer_cls,
                num_jobs=4,
            )
            all_dev_cuts.extend(list(d_cs))

        shutil.rmtree(cur_dir)
        print(
            f"  [Fbank Shard {s_idx+1:02d}/{len(shards):02d}] {sname} in {time.time()-ts:.1f}s | "
            f"cum_train={len(all_train_cuts):,} | outliers_dropped={filtered_outliers}",
            flush=True,
        )

    train_cs = CutSet.from_cuts(all_train_cuts)
    dev_cs = CutSet.from_cuts(all_dev_cuts)
    train_cs.to_file(fbank_dir / "cuts_S.jsonl.gz")
    dev_cs.to_file(fbank_dir / "cuts_DEV.jsonl.gz")
    dev_cs.to_file(fbank_dir / "cuts_TEST.jsonl.gz")

    train_h = sum(c.duration for c in all_train_cuts) / 3600.0
    print(
        f"[✓] ALL V15 Fbank + MUSAN complete in {(time.time()-t0)/60:.1f} min! "
        f"train={len(all_train_cuts):,} cuts ({train_h:.1f}h/epoch) | dev={len(all_dev_cuts):,} | "
        f"alignment_outliers_dropped={filtered_outliers}",
        flush=True,
    )
    sh(f"df -h {TMP}")


def main():
    t0 = time.time()
    TMP.mkdir(parents=True, exist_ok=True)
    OUT_ONNX.mkdir(parents=True, exist_ok=True)
    sh("nvidia-smi")

    sh("pip install -q sentencepiece lhotse onnx onnxruntime onnxscript soundfile tensorboard pypinyin typeguard dill num2words packaging")
    sh("pip install -q lilcom", check=False)

    ice_dir = TMP / "icefall"
    if not ice_dir.exists():
        sh(f"git clone --depth 1 https://github.com/k2-fsa/icefall.git {ice_dir}")
    shim_root = TMP / "shims"
    install_shims_and_patch_icefall(shim_root, ice_dir)

    v14_dir, v15_dir = locate_datasets()
    train_script = v15_dir / "train_zipformer_v2.py"
    init_ckpt = v15_dir / "init_small23m_v14.pt"
    bpe_model = v14_dir / "bpe.model"
    tokens_txt = v14_dir / "tokens.txt"

    env_prefix = (
        f"ICE_ROOT={ice_dir} "
        f"PYTHONPATH={shim_root}:{ice_dir}:{ice_dir}/egs/librispeech/ASR/zipformer "
        "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"
    )

    sh(
        f"{env_prefix} python3 -c "
        "'import sys, k2, kaldialign, lhotse, sentencepiece, pypinyin, torch, torchaudio, onnx, onnxruntime; "
        "from onnxruntime.quantization import quantize_dynamic; "
        f"sys.path.insert(0, \"{v15_dir}\"); import train_zipformer_v2; "
        "print(\"[✓] V15 PRE-FLIGHT 100% PASS!\", torch.__version__, torch.cuda.is_available())'"
    )

    fbank_dir = TMP / "fbank_v15"
    exp_dir = WORK / "exp_small23m_v15"
    exp_dir.mkdir(parents=True, exist_ok=True)
    build_musan_and_fbank(v14_dir, v15_dir, fbank_dir)

    sh(
        f"{env_prefix} python3 -u {train_script} "
        f"--finetune-ckpt {init_ckpt} "
        f"--bpe-model {bpe_model} "
        f"--manifest-dir {fbank_dir} "
        f"--exp-dir {exp_dir} "
        f"--metrics-csv {WORK}/metrics_small23m_v15.csv "
        '--num-encoder-layers "2,2,2,2,2,2" '
        '--encoder-dim "192,256,256,256,256,256" '
        '--feedforward-dim "512,768,768,768,768,768" '
        '--encoder-unmasked-dim "192,192,192,192,192,192" '
        "--enable-musan True --musan-snr 5 20 "
        "--enable-heavy-reverb-aug --enable-v8-field-aug --field-aug-prob 0.45 --polish-last-epochs 3 "
        "--max-duration 240 --num-buckets 30 --num-workers 2 "
        "--start-epoch 1 --num-epochs 12 --base-lr 0.00022 --lr-batches 8000 --lr-epochs 4 "
        "--max-wall-minutes 590 --skip-best-checkpoint-copies"
    )

    import torch
    avail = sorted(
        [p for p in exp_dir.glob("epoch-*.pt") if p.stem.split("-")[1].isdigit()],
        key=lambda p: int(p.stem.split("-")[1]),
    )
    assert avail, f"No epoch-*.pt found in {exp_dir}!"
    chosen = avail[-3:]
    print(f"[✓] Averaging last {len(chosen)} checkpoints: {[p.name for p in chosen]}", flush=True)
    ckpts = [torch.load(p, map_location="cpu", weights_only=False)["model"] for p in chosen]
    avg = {
        k: (sum(c[k].float() for c in ckpts) / len(ckpts)).to(v0.dtype) if v0.is_floating_point() else ckpts[-1][k]
        for k, v0 in ckpts[0].items()
    }
    torch.save({"model": avg}, exp_dir / "epoch-99.pt")
    avg_fp16 = {k: (v.half() if v.is_floating_point() else v) for k, v in avg.items()}
    torch.save({"model": avg_fp16}, WORK / "small23m_v15_avg3_fp16.pt")

    sh(
        f"CUDA_VISIBLE_DEVICES='' {env_prefix} python3 {ice_dir}/egs/librispeech/ASR/zipformer/export-onnx-streaming.py "
        f"--tokens {tokens_txt} --use-averaged-model 0 --epoch 99 --avg 1 --exp-dir {exp_dir} "
        '--num-encoder-layers "2,2,2,2,2,2" --downsampling-factor "1,2,4,8,4,2" '
        '--feedforward-dim "512,768,768,768,768,768" --num-heads "4,4,4,8,4,4" '
        '--encoder-dim "192,256,256,256,256,256" --query-head-dim 32 --value-head-dim 12 '
        '--pos-head-dim 4 --pos-dim 48 --encoder-unmasked-dim "192,192,192,192,192,192" '
        '--cnn-module-kernel "31,31,15,15,15,31" --decoder-dim 512 --joiner-dim 512 '
        "--causal True --chunk-size 16 --left-context-frames 128 --fp16 False"
    )
    for part in ("encoder", "decoder", "joiner"):
        shutil.copy2(exp_dir / f"{part}-epoch-99-avg-1-chunk-16-left-128.int8.onnx", OUT_ONNX / f"{part}.int8.onnx")
    shutil.copy2(tokens_txt, OUT_ONNX / "tokens.txt")
    shutil.rmtree(exp_dir, ignore_errors=True)
    sh(f"ls -lh {OUT_ONNX}")
    print(f"[✓] KAGGLE ASR SMALL23M V15 MUSAN-POLISH 100% GREEN COMPLETE in {(time.time()-t0)/60:.1f} min!", flush=True)


if __name__ == "__main__":
    main()
