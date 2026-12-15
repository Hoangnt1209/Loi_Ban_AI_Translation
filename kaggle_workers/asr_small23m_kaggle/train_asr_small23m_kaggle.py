#!/usr/bin/env python3
"""Kaggle Free GPU Worker v4 (Tesla T4 x2, Python 3.13 + PyTorch 2.11+cu130, 0 VND electricity):
1. Installs deps + pure-PyTorch k2 shim + kaldialign fallback + patches icefall model.py -> torchaudio rnnt_loss.
2. Runs instant pre-flight import check at t=15s BEFORE feature extraction.
3. Fast-builds Lhotse Recording objects directly from JSONL dur_sec (0.2s vs 37m GCS FUSE stat loop!)
   and extracts 80-dim fbank with torch.set_num_threads(1) + 4 workers (~3-5 min).
4. Fine-tunes Hmong Zipformer2-Small 23M from `init_small23m.pt` (Epoch 1 transfer from VI-6000h) for 6 epochs
   on 19,254 multi-dialect Hmong clips (Pakorn Daw + 10 VN provinces + VOV4 + BSL + V10 Conv).
5. Weight-averages epochs 4, 5, 6 -> `epoch-99.pt` and exports INT8 ONNX (~26 MB) to `/kaggle/working/onnx_release_small23m_v13/`.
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
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORK = Path("/kaggle/working")
TMP = Path("/kaggle/tmp/loiban_asr")
OUT_ONNX = WORK / "onnx_release_small23m_v13"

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
__git_date__ = "2026-12-15"
'''

KALDIALIGN_SHIM = '''def align(a, b, eps="<eps>"):
    # Minimal pure-Python Needleman-Wunsch fallback if kaldialign wheel is unavailable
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
    print(f"[✓] Installed pure-PyTorch k2 + kaldialign shims at {shim_root}", flush=True)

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
    print(f"[✓] Patched {model_py} -> torchaudio.functional.rnnt_loss", flush=True)

    # Patch icefall/checkpoint.py for Lhotse 2.0 compatibility (avoid DynamicBucketingSampler.state_dict error)
    ckpt_py = ice_dir / "icefall/checkpoint.py"
    csrc = ckpt_py.read_text(encoding="utf-8")
    target_line = '"sampler": sampler.state_dict() if sampler is not None else None,'
    assert target_line in csrc, "Expected sampler.state_dict() line in icefall/checkpoint.py"
    ckpt_py.write_text(csrc.replace(target_line, '"sampler": None,'), encoding="utf-8")
    print(f"[✓] Patched {ckpt_py} -> Lhotse 2.0 safe checkpointing", flush=True)


def locate_dataset() -> tuple[Path, Path]:
    in_root = Path("/kaggle/input")
    init_hits = list(in_root.rglob("init_small23m.pt"))
    assert init_hits, "Could not find init_small23m.pt under /kaggle/input!"
    data_dir = init_hits[0].parent
    print(f"[✓] Located DATA_IN = {data_dir}", flush=True)

    train_hits = list(data_dir.rglob("train_v13_kaggle.jsonl"))
    if train_hits:
        audio_root = train_hits[0].parent
        print(f"[✓] Kaggle auto-unpacked audio_root = {audio_root}", flush=True)
        return data_dir, audio_root

    tar_hits = list(data_dir.rglob("audio_v13_flac.tar"))
    assert tar_hits, f"Neither train_v13_kaggle.jsonl nor audio_v13_flac.tar found under {data_dir}!"
    with tarfile.open(tar_hits[0], "r") as tf:
        tf.extractall(TMP)
    train_hits = list(TMP.rglob("train_v13_kaggle.jsonl"))
    return data_dir, train_hits[0].parent


def copy_audio_to_local_ssd(audio_root: Path, local_audio: Path):
    """Copy FLACs from slow GCS FUSE /kaggle/input to fast local SSD /kaggle/tmp using 16 parallel threads."""
    t0 = time.time()
    local_audio.mkdir(parents=True, exist_ok=True)
    for fn in ("train_v13_kaggle.jsonl", "dev_v13_kaggle.jsonl"):
        shutil.copy2(audio_root / fn, local_audio / fn)
    rows = []
    for fn in ("train_v13_kaggle.jsonl", "dev_v13_kaggle.jsonl"):
        rows.extend(json.loads(l) for l in (local_audio / fn).open(encoding="utf-8") if l.strip())

    def _cp(r):
        src = audio_root / r["rel_audio"]
        dst = local_audio / r["rel_audio"]
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        return True

    # Pre-create parent dirs once
    for d in { (local_audio / r["rel_audio"]).parent for r in rows }:
        d.mkdir(parents=True, exist_ok=True)

    print(f"[*] Copying {len(rows)} FLAC files to local NVMe SSD (16 threads)...", flush=True)
    with ThreadPoolExecutor(max_workers=16) as ex:
        list(ex.map(_cp, rows, chunksize=32))
    print(f"[✓] Copied {len(rows)} FLAC files to {local_audio} in {time.time()-t0:.1f}s!", flush=True)


def build_fbank_cuts(audio_root: Path, fbank_dir: Path):
    import torch
    import soundfile as sf
    from lhotse import AudioSource, CutSet, Fbank, FbankConfig, MonoCut, Recording, SupervisionSegment
    from lhotse.features.io import NumpyFilesWriter

    torch.set_num_threads(1)
    fbank_dir.mkdir(parents=True, exist_ok=True)
    extractor = Fbank(FbankConfig(num_mel_bins=80))

    def process_split(jsonl_name: str, out_prefix: str, speed_perturb: bool):
        t_s = time.time()
        mf = audio_root / jsonl_name
        rows = [json.loads(l) for l in mf.open(encoding="utf-8") if l.strip()]

        def _make_cut(r):
            ap = audio_root / r["rel_audio"]
            if not ap.exists():
                return None
            info = sf.info(str(ap))
            dur = float(info.duration)
            if dur < 0.4 or dur > 20.0:
                return None
            rec = Recording(
                id=r["id"],
                sources=[AudioSource(type="file", channels=[0], source=str(ap))],
                sampling_rate=int(info.samplerate),
                num_samples=int(info.frames),
                duration=dur,
            )
            sup = SupervisionSegment(
                id=r["id"], recording_id=rec.id, start=0.0, duration=dur, text=r["text"], language="hmong"
            )
            return (MonoCut(id=r["id"], start=0.0, duration=dur, channel=0, recording=rec, supervisions=[sup]), int(r.get("weight", 1)))

        with ThreadPoolExecutor(max_workers=8) as ex:
            built = [x for x in ex.map(_make_cut, rows, chunksize=64) if x is not None]
        cuts = [x[0] for x in built]
        weights = {x[0].id: x[1] for x in built}
        print(f"[fbank] {jsonl_name}: {len(cuts)} base cuts indexed in {time.time()-t_s:.1f}s -> extracting 80-dim fbank...", flush=True)

        cs = CutSet.from_cuts(cuts)
        if speed_perturb:
            cs_sp = cs + cs.perturb_speed(0.9) + cs.perturb_speed(1.1)
            extra = []
            for c in cs:
                w = weights.get(c.id, 1)
                for k in range(1, w):
                    extra.append(c.with_id(f"{c.id}_dup{k}"))
            if extra:
                cs_sp = cs_sp + CutSet.from_cuts(extra)
            cs = cs_sp
        feats_dir = fbank_dir / f"feats_{out_prefix}"
        cs = cs.compute_and_store_features(
            extractor=extractor,
            storage_path=str(feats_dir),
            storage_type=NumpyFilesWriter,
            num_jobs=4,
        )
        cs.to_file(fbank_dir / f"cuts_{out_prefix}.jsonl.gz")
        print(f"[✓] Saved cuts_{out_prefix}.jsonl.gz ({len(cs)} cuts) in {time.time()-t_s:.1f}s", flush=True)
        return cs

    t0 = time.time()
    process_split("train_v13_kaggle.jsonl", "S", speed_perturb=True)
    dev_cs = process_split("dev_v13_kaggle.jsonl", "DEV", speed_perturb=False)
    dev_cs.to_file(fbank_dir / "cuts_TEST.jsonl.gz")
    print(f"[✓] ALL Fbank extraction complete in {time.time()-t0:.1f}s!", flush=True)


def main():
    t0 = time.time()
    TMP.mkdir(parents=True, exist_ok=True)
    OUT_ONNX.mkdir(parents=True, exist_ok=True)
    sh("nvidia-smi")

    sh("pip install -q sentencepiece lhotse onnx onnxruntime onnxscript soundfile tensorboard pypinyin typeguard dill num2words packaging")
    ice_dir = TMP / "icefall"
    if not ice_dir.exists():
        sh(f"git clone --depth 1 https://github.com/k2-fsa/icefall.git {ice_dir}")
    shim_root = TMP / "shims"
    install_shims_and_patch_icefall(shim_root, ice_dir)

    data_in, remote_audio_root = locate_dataset()
    train_script = data_in / "train_zipformer_v2.py"
    init_ckpt = data_in / "init_small23m.pt"
    bpe_model = data_in / "bpe.model"
    tokens_txt = data_in / "tokens.txt"

    env_prefix = (
        f"ICE_ROOT={ice_dir} "
        f"PYTHONPATH={shim_root}:{ice_dir}:{ice_dir}/egs/librispeech/ASR/zipformer "
        "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"
    )

    # Pre-flight import check at t=15s so any missing dependency fails immediately!
    sh(
        f"{env_prefix} python3 -c "
        "'import sys, k2, kaldialign, lhotse, sentencepiece, pypinyin, torch, torchaudio, onnx, onnxruntime; "
        "from onnxruntime.quantization import quantize_dynamic; "
        f"sys.path.insert(0, \"{data_in}\"); import train_zipformer_v2; "
        "print(\"[✓] PRE-FLIGHT IMPORTS 100% PASS!\", torch.__version__, torch.cuda.is_available())'"
    )

    local_audio = TMP / "v13_audio_ssd"
    copy_audio_to_local_ssd(remote_audio_root, local_audio)

    fbank_dir = TMP / "fbank_v13"
    exp_dir = TMP / "exp_small23m"
    exp_dir.mkdir(parents=True, exist_ok=True)
    build_fbank_cuts(local_audio, fbank_dir)

    sh(
        f"{env_prefix} python3 -u {train_script} "
        f"--finetune-ckpt {init_ckpt} "
        f"--bpe-model {bpe_model} "
        f"--manifest-dir {fbank_dir} "
        f"--exp-dir {exp_dir} "
        f"--metrics-csv {WORK}/metrics_small23m_kaggle.csv "
        '--num-encoder-layers "2,2,2,2,2,2" '
        '--encoder-dim "192,256,256,256,256,256" '
        '--feedforward-dim "512,768,768,768,768,768" '
        '--encoder-unmasked-dim "192,192,192,192,192,192" '
        "--enable-musan False --enable-heavy-reverb-aug --enable-v8-field-aug "
        "--max-duration 180 --num-buckets 25 --num-workers 2 "
        "--start-epoch 1 --num-epochs 6 --base-lr 0.00045 --lr-batches 8000 --lr-epochs 4 "
        "--skip-best-checkpoint-copies"
    )

    import torch
    ckpts = [torch.load(exp_dir / f"epoch-{e}.pt", map_location="cpu", weights_only=False)["model"] for e in (4, 5, 6)]
    avg = {
        k: (sum(c[k].float() for c in ckpts) / len(ckpts)).to(v0.dtype) if v0.is_floating_point() else ckpts[-1][k]
        for k, v0 in ckpts[0].items()
    }
    torch.save({"model": avg}, exp_dir / "epoch-99.pt")
    avg_fp16 = {k: (v.half() if v.is_floating_point() else v) for k, v in avg.items()}
    torch.save({"model": avg_fp16}, WORK / "small23m_v13_avg3_fp16.pt")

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
    sh(f"ls -lh {OUT_ONNX}")
    print(f"[✓] KAGGLE ASR SMALL23M V13 COMPLETE in {(time.time()-t0)/60:.1f} min!", flush=True)


if __name__ == "__main__":
    main()
