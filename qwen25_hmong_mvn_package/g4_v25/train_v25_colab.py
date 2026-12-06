#!/usr/bin/env python3
"""
MongLink V25 one-shot Colab trainer: Hy-MT3-1.8B (HunYuanDenseV1, tokenizer 120818, EOS 120020)
on 1x RTX PRO 6000 Blackwell 96 GB, BF16.

Every stage is independent, resumable and (with --drive-dir) Drive-backed:

  check     env + data check (GPU name/VRAM, library versions, row/token statistics, wall-time estimate)
  cpt       OPTIONAL strict-zero-leak monolingual MVN CPT from tencent/Hy-MT3-1.8B (see README_V25.md: model-005 was
            CPT-trained on a corpus that V25 LeakGuard flags 1.7% of; this stage redoes it with the V25-guarded corpus)
  sft       full-parameter BF16 SFT from --base-weights (V23 CPT model-005.safetensors, or the `cpt` output),
            completion-only loss, greedy chrF++ on 300 dev items every --eval-steps, best checkpoint kept
  kd        OPTIONAL (default OFF; needs --kd-teacher): same as sft but loss = a*CE + (1-a)*T^2*KL(teacher||student).
            Refuses any teacher whose tokenizer is not identical to the student's (all 7B teachers are refused).
  cpo       OPTIONAL (default OFF): on-policy CPO (cpo_alpha=1.0 NLL anchor, beta 0.1, lr 3e-6) on >= 4000 pairs mined
            from train_v25 sources only (chosen = gold, rejected = student greedy output that fails a hygiene_v25 gate)
  export    HF -> GGUF f16 (pinned llama.cpp) -> imatrix (1,000 train_v25 samples, --parse-special) ->
            Q4_K_M / Q5_K_M / Q6_K / Q8_0 -> gguf_set_metadata eos 120020 on EVERY output -> delete f16 tmp
  fidelity  each quant vs BF16 HF greedy outputs on 300 dev items: exact-match + chrF++ vs reference;
            writes fidelity_v25.json and recommends the smallest quant with exact >= 75% and chrF drop <= 1.0
  all       check -> sft -> export -> fidelity (cpt / kd / cpo only when their flags are given)

Usage (Colab; the bundle zip is extracted into --work-dir so the repo layout is mirrored):
  python -u qwen25_hmong_mvn_package/g4_v25/train_v25_colab.py --stage check
  python -u .../train_v25_colab.py --stage sft --base-weights /content/model-005.safetensors --strict-base-check
  python -u .../train_v25_colab.py --stage export
  python -u .../train_v25_colab.py --stage fidelity
  add --smoke to run any stage on 64 rows with tiny steps.

Hyperparameters (SFT) and why they fit 96 GB WITHOUT gradient checkpointing (measured, see README_V25.md):
  - fp32 master weights + BF16 autocast ("bf16=True" mixed precision). 1.8B params x (4 B weight + 4 B grad + 8 B Adam)
    = 28.8 GB static (+3.6 GB autocast weight cache). Pure-BF16 weights (V23) lose most lr=2e-5 updates to BF16 rounding
    (BF16 spacing at |w|~0.02 is ~1.2e-4 > per-step update ~2e-5); 96 GB makes the correct mixed precision affordable.
  - Measured on this model (RTX 5070 Ti, transformers 5.12.1, SDPA): activations WITHOUT checkpointing ~4.4 MB per
    token (incl. 120,818-vocab logits); WITH checkpointing ~0.2 MB/token but ~30% slower.
    Token budget 12,288 tokens/micro-batch -> ~54 GB activations + ~33 GB static = ~87 GB < 95 GB usable.
  - per-device batch 32 (x grad-accum 2 = 64 effective, same as the proven V23 run), length-bucketed so a typical
    micro-batch is 32 x ~220 tok = ~7k tokens; the long tail (rows > 384 tokens) is packed into smaller fixed batches that
    respect the 12,288-token budget (constant number of batches per epoch -> exact resume). The most expensive batch
    runs at step 0 (OOM fail-fast); if it still OOMs, the stage retries once with gradient checkpointing.
  - adamw_torch_fused, lr 2e-5 cosine, warmup 3%, weight_decay 0.01, 2 epochs, max_length 1024, NEFTune off, seed 202625.
  - Throughput reference: the V23 Colab run on the same GPU class did 9,058 steps x 64 rows (mean 224 tokens) in ~2.4 h
    = ~15k tokens/s (pure BF16, no GC). The estimate below uses 14k tokens/s.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
os.environ.setdefault("TRL_EXPERIMENTAL_SILENCE", "1")

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent
for _p in (HERE, PKG / "g4_v23"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import hygiene_v25 as H  # noqa: E402  (imports hygiene_v23 as H.hyg)

hyg = H.hyg

# ----------------------------------------------------------------------------------------------- constants
EOS_STR = H.HY18_EOS                       # <｜hy_place▁holder▁no▁2｜>
EOS_ID = H.HY18_EOS_ID                     # 120020
STOP_STRS = [EOS_STR, "<｜hy_place▁holder▁no▁8｜>", "<｜hy_User｜>"]   # == evaluation/eval_common_v25.STOPS_HY
STUDENT_HUB_ID = "tencent/Hy-MT3-1.8B"
LLAMA_CPP_REPO = "https://github.com/ggml-org/llama.cpp.git"
LLAMA_CPP_COMMIT = "6d8a8886fa44a4a404c58ace93052ea680193981"   # == local $env:TEMP\monglink-llama-cpp-converter
QUANTS = ["Q4_K_M", "Q5_K_M"]
DEFAULT_QUANTS_STR = ",".join(QUANTS)
GGUF_PREFIX = "hmong-hy-mt3-1.8b-v25"
SEED = 202625

REF_TOKENS_PER_SEC = 14_000      # conservative; V23 measured ~15k tok/s on the same GPU class (pure BF16, no GC)
ACT_MB_PER_TOKEN = 4.4           # measured, no gradient checkpointing (incl. logits)
DEFAULT_TOKEN_BUDGET = 12_288    # tokens per micro-batch for 96 GB without gradient checkpointing

FID_EXACT_MIN = 0.75
FID_CHRF_DROP_MAX = 1.0
CPO_MIN_PAIRS = 4000
CPT_FLUENT_CHRF = 40.0           # probe: mean chrF++ >= 40 on training prompts -> base already translates (not CPT)
CPT_SFT_NLL = 1.0                # probe: V->M gold NLL/token < 1.0 -> translation-tuned (V23 SFT 0.43, CPT 2.00)
CPT_RAW_NLL = 3.5                # probe: V->M gold NLL/token > 3.5 -> raw base without MVN CPT (base 5.39)


def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def banner(msg: str, ch: str = "!") -> None:
    bar = ch * 100
    print(f"\n{bar}\n{ch*3} {msg}\n{bar}\n", flush=True)


# ----------------------------------------------------------------------------------------------- context / paths
class Ctx:
    def __init__(self, a):
        self.a = a
        self.smoke = bool(a.smoke)
        self.work = Path(a.work_dir).resolve()
        self.out = self.work / ("v25_out_smoke" if self.smoke else "v25_out")
        self.models = self.out / "models"
        self.ckpts = self.out / "ckpts"
        self.gguf = self.out / "gguf"
        self.reports = self.out / "reports"
        self.data_out = self.out / "data"
        for d in (self.models, self.ckpts, self.gguf, self.reports, self.data_out):
            d.mkdir(parents=True, exist_ok=True)
        data_dir = PKG / "data_v25_hy_mt3"
        self.train_p = Path(a.data) if a.data else data_dir / "train_v25.jsonl"
        self.dev_p = Path(a.dev) if a.dev else data_dir / "dev_v25.jsonl"
        self.drive = Path(a.drive_dir) if a.drive_dir else None
        if self.drive is not None:
            self.drive = self.drive / ("v25_out_smoke" if self.smoke else "v25_out")
            self.drive.mkdir(parents=True, exist_ok=True)

    # Drive mirror helpers --------------------------------------------------------------------------
    def drive_path(self, local: Path) -> Path | None:
        if self.drive is None:
            return None
        return self.drive / local.resolve().relative_to(self.out)

    def push(self, local: Path, background: bool = False) -> threading.Thread | None:
        """Copy a file/dir to the Drive mirror (atomic: write *.partial then rename)."""
        dst = self.drive_path(local)
        if dst is None or not local.exists():
            return None

        def _copy():
            tmp = dst.with_name(dst.name + ".partial")
            try:
                if tmp.exists():
                    shutil.rmtree(tmp) if tmp.is_dir() else tmp.unlink()
                tmp.parent.mkdir(parents=True, exist_ok=True)
                if local.is_dir():
                    shutil.copytree(local, tmp)
                else:
                    shutil.copy2(local, tmp)
                if dst.exists():
                    shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
                tmp.rename(dst)
                log(f"[drive] synced {local.name} -> {dst}")
            except Exception as e:  # never kill training because Drive hiccupped
                log(f"[drive] WARNING sync of {local} failed: {e}")

        if background:
            t = threading.Thread(target=_copy, daemon=False)
            t.start()
            return t
        _copy()
        return None

    def pull(self, local: Path) -> bool:
        """Restore a file/dir from the Drive mirror if it is missing locally (runtime was reset)."""
        if local.exists():
            return True
        src = self.drive_path(local)
        if src is None or not src.exists():
            return False
        log(f"[drive] restoring {src} -> {local}")
        local.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, local)
        else:
            shutil.copy2(src, local)
        return True


# ----------------------------------------------------------------------------------------------- data helpers
def read_jsonl(p: Path) -> list[dict]:
    with open(p, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def row_view(r: dict) -> dict | None:
    """{prompt, completion(with EOS), direction, src, tgt, history} from a train_v25 / dev_v25 row."""
    p, c = r.get("prompt"), r.get("completion")
    if not p or not c:
        return None
    parsed = H.parse_training_row({"prompt": p, "completion": c})
    if parsed is None or parsed["direction"] not in ("vi_to_mvn", "mvn_to_vi"):
        return None
    d = r.get("direction") or parsed["direction"]
    src = parsed["vi"] if d == "vi_to_mvn" else parsed["mvn"]
    tgt = parsed["mvn"] if d == "vi_to_mvn" else parsed["vi"]
    comp = c if c.endswith(EOS_STR) else c.rstrip() + EOS_STR
    return {"prompt": p, "completion": comp, "direction": d, "src": src, "tgt": tgt,
            "history": parsed.get("history") or [], "src_shard": r.get("src_shard", "")}


def load_rows(p: Path, limit: int | None = None, seed: int = SEED) -> list[dict]:
    if not p.exists():
        raise FileNotFoundError(f"data file not found: {p}")
    rows = [v for v in (row_view(r) for r in read_jsonl(p)) if v]
    if limit is not None and len(rows) > limit:
        rng = random.Random(seed)
        rows = rng.sample(rows, limit)
    return rows


def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


def pick_dev(rows: list[dict], n: int) -> list[dict]:
    """Deterministic 50/50-direction subset (ordered by sha1 of the prompt, independent of file order)."""
    by = {"vi_to_mvn": [], "mvn_to_vi": []}
    for r in sorted(rows, key=lambda r: sha1(r["prompt"])):
        by[r["direction"]].append(r)
    half = n // 2
    a, b = by["vi_to_mvn"][:half], by["mvn_to_vi"][: n - min(half, len(by["vi_to_mvn"]))]
    out = a + b
    if len(out) < n:  # one direction short: top up from the other
        rest = [r for r in by["vi_to_mvn"][half:] + by["mvn_to_vi"][len(b):]]
        out += rest[: n - len(out)]
    return out[:n]


def n_predict_for(src: str) -> int:
    """== evaluation/eval_common_v25.n_predict_for"""
    return int(min(512, max(96, 64 + 4 * len((src or "").split()))))


def chrf_pp(hyps: list[str], refs: list[str]) -> float:
    from sacrebleu.metrics import CHRF
    if not hyps:
        return 0.0
    return float(CHRF(word_order=2).corpus_score(hyps, [refs]).score)


def norm_out(s: str) -> str:
    return " ".join((s or "").split())


# ----------------------------------------------------------------------------------------------- GPU / model helpers
def vram_gb() -> float:
    import torch
    if torch.cuda.is_available():
        return torch.cuda.get_device_properties(0).total_memory / 1024 ** 3
    return 0.0


def gpu_name() -> str:
    import torch
    return torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"


def precision_plan(a) -> dict:
    """96 GB: fp32 master weights + bf16 autocast, fused AdamW, no GC. <40 GB (local smoke): bf16 weights, 8-bit Adam, GC."""
    v = vram_gb()
    big = v >= 40.0
    master = a.master_weights if a.master_weights != "auto" else ("fp32" if big else "bf16")
    optim = a.optim if a.optim != "auto" else ("adamw_torch_fused" if big else "adamw_bnb_8bit")
    if a.gc == "auto":
        use_gc = not big
    else:
        use_gc = a.gc == "on"
    workers = 4 if (big and os.name != "nt") else 0
    return {"vram_gb": round(v, 1), "master": master, "optim": optim, "gc": use_gc, "workers": workers}


def free_cuda():
    import torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def _link_or_copy(src: Path, dst: Path) -> None:
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    try:
        os.symlink(src, dst)
        return
    except OSError:
        pass
    try:
        os.link(src, dst)
        return
    except OSError:
        pass
    shutil.copy2(src, dst)


def resolve_config_source(spec: str, smoke_dir: Path) -> Path:
    """Local dir with config/tokenizer, or a Hub id (only *.json / *.jinja downloaded, never weights)."""
    p = Path(spec)
    if p.is_dir():
        return p
    from huggingface_hub import snapshot_download
    return Path(snapshot_download(spec, allow_patterns=["*.json", "*.jinja", "*.txt", "*.model", "*.tiktoken"]))


def assemble_base(ctx: Ctx, weights: str, config_src: str) -> Path:
    """Turn a bare model-00X.safetensors into an HF dir (config + tokenizer from config_src)."""
    w = Path(weights)
    if w.is_dir():
        if not (w / "config.json").exists():
            raise FileNotFoundError(f"{w} has no config.json")
        return w
    if not w.exists():
        raise FileNotFoundError(f"--base-weights not found: {w}  (upload model-005.safetensors to Drive, see README_V25.md)")
    cfg_dir = resolve_config_source(config_src, ctx.out)
    out = ctx.models / f"base_{w.stem}"
    out.mkdir(parents=True, exist_ok=True)
    for f in cfg_dir.iterdir():
        if f.is_file() and f.suffix in (".json", ".jinja", ".txt", ".model") and not f.name.endswith(".index.json") \
                and f.name not in ("training_args.bin",):
            shutil.copy2(f, out / f.name)
    _link_or_copy(w.resolve(), out / "model.safetensors")
    # sanity: tensor count / dtype / vocab
    from safetensors import safe_open
    with safe_open(str(out / "model.safetensors"), "pt") as f:
        keys = list(f.keys())
        emb = [k for k in keys if k.endswith("embed_tokens.weight")]
        shape = f.get_slice(emb[0]).get_shape() if emb else None
    cfg = json.loads((out / "config.json").read_text(encoding="utf-8"))
    log(f"[base] {w.name}: {len(keys)} tensors, embed {shape}, config vocab {cfg.get('vocab_size')}, "
        f"tie_word_embeddings={cfg.get('tie_word_embeddings')}, config from {cfg_dir}")
    if shape and cfg.get("vocab_size") and shape[0] != cfg["vocab_size"]:
        raise ValueError(f"embedding rows {shape[0]} != config vocab {cfg['vocab_size']} (wrong config source?)")
    return out


def load_tokenizer(path):
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(str(path))
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    if tok.eos_token_id != EOS_ID:
        raise ValueError(f"tokenizer eos {tok.eos_token_id} != {EOS_ID}: not a Hy-MT 1.8B tokenizer")
    return tok


def load_model(path, master: str = "bf16", device: int = 0):
    import torch
    from transformers import AutoModelForCausalLM
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
    dtype = torch.float32 if master == "fp32" else torch.bfloat16
    model, info = AutoModelForCausalLM.from_pretrained(
        str(path), dtype=dtype, device_map={"": device}, attn_implementation="sdpa", output_loading_info=True)
    missing = [k for k in info.get("missing_keys", []) if "lm_head" not in k]
    if missing or info.get("mismatched_keys"):
        raise RuntimeError(f"weights do not match the architecture: missing={missing[:5]} "
                           f"mismatched={info.get('mismatched_keys')[:5] if info.get('mismatched_keys') else []}")
    model.config.use_cache = False
    return model


def save_bf16(model, tok, out_dir: Path) -> Path:
    """Save an inference copy in BF16 (tied lm_head dropped so the GGUF has no duplicate output tensor)."""
    import torch
    tmp = out_dir.with_name(out_dir.name + ".tmp")
    if tmp.exists():
        shutil.rmtree(tmp)
    sd = {k: v.detach().to("cpu", torch.bfloat16).contiguous() for k, v in model.state_dict().items()}
    if getattr(model.config, "tie_word_embeddings", False):
        sd.pop("lm_head.weight", None)
    model.save_pretrained(str(tmp), state_dict=sd, safe_serialization=True)
    tok.save_pretrained(str(tmp))
    cp = tmp / "config.json"
    cfg = json.loads(cp.read_text(encoding="utf-8"))
    cfg["dtype"] = "bfloat16"
    if "torch_dtype" in cfg:
        cfg["torch_dtype"] = "bfloat16"
    cfg["use_cache"] = True
    cp.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    tmp.rename(out_dir)
    return out_dir


def stop_token_ids(tok) -> list[int]:
    ids = []
    for s in STOP_STRS:
        i = tok.convert_tokens_to_ids(s)
        if isinstance(i, int) and i >= 0 and i != tok.unk_token_id:
            ids.append(i)
    return ids or [EOS_ID]


def generate_greedy(model, tok, prompts: list[str], max_new: list[int], batch_size: int = 32) -> list[str]:
    """Greedy decoding with the exact prompt string (BOS already inside, add_special_tokens=False),
    per-item n_predict and the llama-server stop set. Output text is cut at the first stop token."""
    import torch
    stops = stop_token_ids(tok)
    stop_set = set(stops)
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    outs = [""] * len(prompts)
    old_side = tok.padding_side
    tok.padding_side = "left"
    dev = next(model.parameters()).device
    was_training = model.training
    model.eval()
    try:
        for s in range(0, len(order), batch_size):
            ids = order[s:s + batch_size]
            enc = tok([prompts[i] for i in ids], return_tensors="pt", padding=True, add_special_tokens=False).to(dev)
            mx = max(max_new[i] for i in ids)
            with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
                gen = model.generate(**enc, max_new_tokens=mx, do_sample=False, num_beams=1, temperature=None,
                                     top_p=None, top_k=None, repetition_penalty=1.0, eos_token_id=stops,
                                     pad_token_id=tok.pad_token_id, use_cache=True)
            new = gen[:, enc["input_ids"].shape[1]:].tolist()
            for row, i in zip(new, ids):
                row = row[:max_new[i]]
                cut = next((k for k, t in enumerate(row) if t in stop_set), len(row))
                outs[i] = tok.decode(row[:cut], skip_special_tokens=False).strip()
    finally:
        tok.padding_side = old_side
        model.train(was_training)
    return outs


def gold_nll(model, tok, prompt: str, completion: str) -> float:
    import torch
    dev = next(model.parameters()).device
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    c = tok(completion, add_special_tokens=False)["input_ids"]
    ids = torch.tensor([p + c], device=dev)
    labels = ids.clone()
    labels[:, :len(p)] = -100
    with torch.no_grad(), torch.autocast("cuda", dtype=torch.bfloat16, enabled=dev.type == "cuda"):
        return float(model(input_ids=ids, labels=labels).loss)


# ----------------------------------------------------------------------------------------------- base CPT probe
def probe_base(model, tok, rows: list[dict], strict: bool, report: Path) -> dict:
    """5 training-data prompts (3 V->M + 2 M->V, single-turn, 6-25 source words). A CPT checkpoint does not translate
    yet (V23 CPT: chrF++ ~17-20, V->M gold NLL ~2.0); an SFT/CPO checkpoint does (chrF++ ~70+, NLL ~0.4-0.5)."""
    cand = [r for r in sorted(rows, key=lambda r: sha1("probe" + r["prompt"]))
            if not r["history"] and 6 <= len(r["src"].split()) <= 25]
    pick = [r for r in cand if r["direction"] == "vi_to_mvn"][:3] + [r for r in cand if r["direction"] == "mvn_to_vi"][:2]
    if len(pick) < 5:
        pick = (pick + cand)[:5]
    hyps = generate_greedy(model, tok, [r["prompt"] for r in pick], [96] * len(pick), batch_size=1)
    from sacrebleu.metrics import CHRF
    ch = CHRF(word_order=2)
    items = []
    for r, h in zip(pick, hyps):
        items.append({"direction": r["direction"], "src": r["src"], "gold": r["tgt"], "out": h,
                      "chrf": round(ch.sentence_score(h, [r["tgt"]]).score, 1),
                      "gold_nll": round(gold_nll(model, tok, r["prompt"], r["completion"]), 3)})
    mean_chrf = sum(i["chrf"] for i in items) / max(1, len(items))
    v2m = [i["gold_nll"] for i in items if i["direction"] == "vi_to_mvn"]
    v2m_nll = sum(v2m) / max(1, len(v2m))
    if mean_chrf >= CPT_FLUENT_CHRF or v2m_nll < CPT_SFT_NLL:
        verdict = "NOT_CPT_TRANSLATES_ALREADY"
    elif v2m_nll > CPT_RAW_NLL:
        verdict = "RAW_BASE_NO_MVN_CPT"
    else:
        verdict = "CPT_OK"
    res = {"verdict": verdict, "mean_chrf": round(mean_chrf, 1), "v2m_gold_nll": round(v2m_nll, 3), "items": items,
           "thresholds": {"fluent_chrf": CPT_FLUENT_CHRF, "sft_nll": CPT_SFT_NLL, "raw_nll": CPT_RAW_NLL}}
    report.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    ch_ = "#" if verdict == "CPT_OK" else "!"
    banner(f"BASE CHECK: {verdict} | mean chrF++ on 5 training prompts = {mean_chrf:.1f} | V->M gold NLL/token = "
           f"{v2m_nll:.3f}  (CPT expected: chrF < {CPT_FLUENT_CHRF:.0f}, NLL {CPT_SFT_NLL}-{CPT_RAW_NLL})", ch_)
    for i in items:
        print(f"  [{i['direction']}] chrF {i['chrf']:5.1f} nll {i['gold_nll']:.2f} | {i['src'][:70]!r} -> {i['out'][:90]!r}")
    if verdict == "NOT_CPT_TRANSLATES_ALREADY":
        banner("WARNING: --base-weights ALREADY TRANSLATES FLUENTLY. It is NOT a CPT checkpoint (likely V23 SFT/CPO "
               "model-003/004, which absorbed the poisoned train_v23_platinum). V25 must start from CPT.")
        if strict:
            raise SystemExit("--strict-base-check: aborting. Point --base-weights at model-005 (CPT) or run --stage cpt.")
    elif verdict == "RAW_BASE_NO_MVN_CPT":
        banner("WARNING: --base-weights looks like the RAW tencent base (no MVN continued pre-training). "
               "Run --stage cpt first or point --base-weights at model-005.")
        if strict:
            raise SystemExit("--strict-base-check: aborting (raw base).")
    return res


# ----------------------------------------------------------------------------------------------- sampler
class TokenBudgetBatchSampler:
    """Batch sampler = LengthBucketSampler (train_v24_hy_mt3_apex.py) + a per-micro-batch token budget.
    * rows with length <= budget // bs: shuffled per epoch, sorted inside mega-chunks of bs*64, cut into batches of bs
      (identical to LengthBucketSampler);
    * longer rows: sorted by length and packed into FIXED batches with n_rows * max_len <= budget (composition does not
      depend on the epoch, so len() is constant and resume is exact);
    * the batch with the most padded tokens runs first (OOM fail-fast at step 0);
    * epoch-seeded (set_epoch) so a resumed run replays the same order."""

    def __init__(self, lengths, batch_size: int, token_budget: int | None = None, seed: int = SEED):
        self.lengths = [int(x) for x in lengths]
        self.bs = max(1, int(batch_size))
        self.budget = int(token_budget) if token_budget else None
        self.seed = seed
        self.epoch = 0
        thr = (self.budget // self.bs) if self.budget else float("inf")
        self.normal = [i for i, l in enumerate(self.lengths) if l <= thr]
        longs = sorted((i for i, l in enumerate(self.lengths) if l > thr), key=lambda i: (self.lengths[i], i))
        self.long_batches: list[list[int]] = []
        cur: list[int] = []
        for i in longs:
            L = self.lengths[i]
            if cur and (len(cur) >= self.bs or (len(cur) + 1) * L > self.budget):
                self.long_batches.append(cur)
                cur = []
            cur.append(i)
        if cur:
            self.long_batches.append(cur)
        self.mega = self.bs * 64
        n = len(self.normal)
        self._n_normal = sum(math.ceil(min(self.mega, n - s) / self.bs) for s in range(0, n, self.mega))

    def set_epoch(self, epoch: int) -> None:
        self.epoch = int(epoch)

    def __len__(self) -> int:
        return self._n_normal + len(self.long_batches)

    def cost(self, b) -> int:
        return len(b) * max(self.lengths[x] for x in b)

    def batches(self, epoch: int) -> list[list[int]]:
        g = random.Random(self.seed + epoch)
        idx = list(self.normal)
        g.shuffle(idx)
        out = []
        for s in range(0, len(idx), self.mega):
            chunk = sorted(idx[s:s + self.mega], key=lambda k: self.lengths[k])
            out += [chunk[j:j + self.bs] for j in range(0, len(chunk), self.bs)]
        out += [list(b) for b in self.long_batches]
        if len(out) > 1:
            mi = max(range(len(out)), key=lambda bi: self.cost(out[bi]))
            first = out.pop(mi)
            g.shuffle(out)
            out.insert(0, first)
        return out

    def __iter__(self):
        e = self.epoch
        self.epoch += 1
        yield from self.batches(e)

    def describe(self) -> dict:
        all_b = self.batches(0)
        costs = [self.cost(b) for b in all_b]
        return {"batches_per_epoch": len(all_b), "long_rows": sum(len(b) for b in self.long_batches),
                "long_batches": len(self.long_batches), "max_tokens_per_batch": max(costs) if costs else 0,
                "mean_tokens_per_batch": round(sum(costs) / max(1, len(costs)), 1)}


# ----------------------------------------------------------------------------------------------- KD loss
def kd_loss(student_logits, teacher_logits, labels, alpha: float = 0.5, T: float = 1.0, n_items=None):
    """alpha * CE(student, gold) + (1 - alpha) * T^2 * KL(teacher || student), summed over completion tokens and
    divided by n_items (token count of the whole gradient-accumulation window, like TRL's own loss)."""
    import torch
    import torch.nn.functional as F
    tgt = labels[:, 1:]
    mask = tgt.ne(-100)
    s = student_logits[:, :-1][mask].float()
    t = teacher_logits[:, :-1][mask].float()
    y = tgt[mask]
    ce = F.cross_entropy(s, y, reduction="sum")
    kl = F.kl_div(F.log_softmax(s / T, dim=-1), F.log_softmax(t / T, dim=-1), log_target=True, reduction="sum") * (T * T)
    n = mask.sum() if n_items is None else n_items
    n = torch.as_tensor(n, device=s.device, dtype=torch.float32).clamp(min=1)
    return (alpha * ce + (1.0 - alpha) * kl) / n, ce.detach() / n, kl.detach() / n


def check_same_tokenizer(student_tok, teacher_path: str, probe_texts: list[str]) -> dict:
    from transformers import AutoTokenizer
    ttok = AutoTokenizer.from_pretrained(teacher_path)
    sv, tv = student_tok.get_vocab(), ttok.get_vocab()
    same_vocab = sv == tv
    same = sum(student_tok(x, add_special_tokens=False)["input_ids"] == ttok(x, add_special_tokens=False)["input_ids"]
               for x in probe_texts)
    res = {"teacher": teacher_path, "student_vocab": len(sv), "teacher_vocab": len(tv), "identical_vocab": same_vocab,
           "identical_tokenization": f"{same}/{len(probe_texts)}", "teacher_eos": ttok.eos_token_id}
    if not same_vocab or same != len(probe_texts) or ttok.eos_token_id != student_tok.eos_token_id:
        raise SystemExit(f"[kd] REFUSED: teacher tokenizer differs from the student's ({res}). Logit KD needs an "
                         f"identical tokenizer; HY-MT1.5-7B / Hy-MT3-7B (vocab 128167) cannot be used. See README_V25.md.")
    return res


# ----------------------------------------------------------------------------------------------- trainer + callbacks
def build_safe_cfg(cfg_cls, **kw):
    import dataclasses
    valid = {f.name for f in dataclasses.fields(cfg_cls)}
    if "warmup_ratio" in kw and "warmup_ratio" not in valid and "warmup_steps" in valid:
        kw["warmup_steps"] = kw.pop("warmup_ratio")
    dropped = sorted(k for k in kw if k not in valid)
    if dropped:
        log(f"[cfg] {cfg_cls.__name__} ignores unknown args: {dropped}")
    return cfg_cls(**{k: v for k, v in kw.items() if k in valid})


def make_callbacks(ctx: Ctx, tok, dev_rows, run_name: str, best_dir: Path, eval_steps: int, gen_bs: int,
                   max_new_cap: int | None):
    from transformers import TrainerCallback

    class EpochSync(TrainerCallback):
        trainer = None

        def on_epoch_begin(self, args, state, control, **kw):
            s = getattr(self.trainer, "v25_sampler", None)
            if s is not None:
                s.set_epoch(int(state.epoch + 1e-6))

    class Throughput(TrainerCallback):
        t0 = None
        s0 = 0

        def on_train_begin(self, args, state, control, **kw):
            self.t0, self.s0 = time.time(), state.global_step

        def on_step_end(self, args, state, control, **kw):
            d = state.global_step - self.s0
            if d in (10, 50) or (d > 0 and d % 500 == 0):
                el = time.time() - self.t0
                rate = d / max(el, 1e-6)
                left = (state.max_steps - state.global_step) / max(rate, 1e-9)
                import torch
                peak = torch.cuda.max_memory_allocated() / 1024 ** 3 if torch.cuda.is_available() else 0
                log(f"[eta] step {state.global_step}/{state.max_steps} | {rate*60:.1f} steps/min | peak VRAM "
                    f"{peak:.1f} GB | ETA {left/60:.1f} min")

    class GenEval(TrainerCallback):
        """Greedy chrF++ on dev items every eval_steps; best BF16 copy saved to best_dir (+ Drive)."""

        def __init__(self):
            self.state_p = best_dir.with_name(best_dir.name + "_evals.json")
            ctx.pull(self.state_p)
            self.hist = json.loads(self.state_p.read_text(encoding="utf-8")) if self.state_p.exists() else {"evals": []}
            self.best = max([e["chrf"] for e in self.hist["evals"]], default=-1.0)
            self.prompts = [r["prompt"] for r in dev_rows]
            self.refs = [r["tgt"] for r in dev_rows]
            self.mx = [min(n_predict_for(r["src"]), max_new_cap) if max_new_cap else n_predict_for(r["src"])
                       for r in dev_rows]
            self.last_step = -1
            self.threads = []

        def run(self, step, model):
            if step == self.last_step or not self.prompts:
                return
            self.last_step = step
            t = time.time()
            hyps = generate_greedy(model, tok, self.prompts, self.mx, batch_size=gen_bs)
            score = chrf_pp(hyps, self.refs)
            per = {}
            for d in ("vi_to_mvn", "mvn_to_vi"):
                ix = [i for i, r in enumerate(dev_rows) if r["direction"] == d]
                per[d] = round(chrf_pp([hyps[i] for i in ix], [self.refs[i] for i in ix]), 2) if ix else None
            exact = sum(norm_out(h) == norm_out(r) for h, r in zip(hyps, self.refs)) / max(1, len(hyps))
            ev = {"step": step, "chrf": round(score, 3), "per_direction": per, "exact_vs_ref": round(exact, 4),
                  "n": len(hyps), "seconds": round(time.time() - t, 1)}
            is_best = score > self.best
            ev["best"] = is_best
            self.hist["evals"].append(ev)
            log(f"[eval] step {step}: dev chrF++ {score:.2f} {per} exact {exact:.3f} "
                f"({'NEW BEST' if is_best else f'best {self.best:.2f}'}) in {ev['seconds']}s")
            if is_best:
                self.best = score
                save_bf16(model, tok, best_dir)
                (best_dir / "v25_best.json").write_text(json.dumps({**ev, "run": run_name, "samples": [
                    {"src": r["src"], "ref": r["tgt"], "out": h} for r, h in list(zip(dev_rows, hyps))[:20]]},
                    ensure_ascii=False, indent=2), encoding="utf-8")
                self.hist["best"] = ev
                th = ctx.push(best_dir, background=True)
                if th:
                    self.threads.append(th)
            self.state_p.write_text(json.dumps(self.hist, ensure_ascii=False, indent=2), encoding="utf-8")
            ctx.push(self.state_p)
            free_cuda()

        def on_step_end(self, args, state, control, model=None, **kw):
            if eval_steps > 0 and state.global_step > 0 and state.global_step % eval_steps == 0:
                self.run(state.global_step, model)

        def on_train_end(self, args, state, control, model=None, **kw):
            self.run(state.global_step, model)
            for th in self.threads:
                th.join()

    class DriveSync(TrainerCallback):
        """After every checkpoint save: copy it to Drive in the background, keep only the newest one there."""

        def __init__(self):
            self.th = None

        def on_save(self, args, state, control, **kw):
            if ctx.drive is None:
                return
            ck = Path(args.output_dir) / f"checkpoint-{state.global_step}"
            if not ck.exists():
                return
            if self.th is not None:
                self.th.join()

            def _go():
                ctx.push(ck)
                dd = ctx.drive_path(ck).parent
                for old in dd.glob("checkpoint-*"):
                    if old.name != ck.name and not old.name.endswith(".partial"):
                        shutil.rmtree(old, ignore_errors=True)

            self.th = threading.Thread(target=_go, daemon=False)
            self.th.start()

        def on_train_end(self, args, state, control, **kw):
            if self.th is not None:
                self.th.join()

    es = EpochSync()
    return es, [es, Throughput(), GenEval(), DriveSync()]


def restore_checkpoints(ctx: Ctx, ckpt_dir: Path) -> bool:
    """True if a resumable checkpoint exists locally (restored from Drive when the runtime was reset)."""
    if any(ckpt_dir.glob("checkpoint-*")):
        return True
    if ctx.drive is None:
        return False
    dd = ctx.drive_path(ckpt_dir)
    if dd is None or not dd.exists():
        return False
    cks = sorted((p for p in dd.glob("checkpoint-*") if not p.name.endswith(".partial")),
                 key=lambda p: int(p.name.split("-")[-1]))
    if not cks:
        return False
    log(f"[drive] restoring checkpoint {cks[-1]} -> {ckpt_dir}")
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(cks[-1], ckpt_dir / cks[-1].name)
    return True


def build_trainer(model, tok, ds, cfg, token_budget, callbacks, teacher=None, kd_alpha=0.5, kd_T=1.0):
    import torch
    from torch.utils.data import DataLoader
    from trl import SFTTrainer

    class V25Trainer(SFTTrainer):
        v25_sampler = None

        def get_train_dataloader(self):
            ds2 = self._remove_unused_columns(self.train_dataset, description="training")
            try:
                import pyarrow.compute as pc
                lens = pc.list_value_length(ds2.data.column("input_ids")).to_pylist()
            except Exception:
                lens = [len(x) for x in ds2["input_ids"]]
            ml = self.args.max_length or 10 ** 9
            lens = [min(int(x), ml) for x in lens]
            self.v25_sampler = TokenBudgetBatchSampler(lens, self.args.per_device_train_batch_size, token_budget,
                                                       seed=self.args.seed)
            log(f"[sampler] {self.v25_sampler.describe()} (bs={self.args.per_device_train_batch_size}, "
                f"token_budget={token_budget})")
            nw = self.args.dataloader_num_workers
            dl = DataLoader(ds2, batch_sampler=self.v25_sampler, collate_fn=self.data_collator, num_workers=nw,
                            pin_memory=self.args.dataloader_pin_memory and nw > 0,
                            persistent_workers=bool(self.args.dataloader_persistent_workers and nw > 0))
            return self.accelerator.prepare(dl)

        def compute_loss(self, model, inputs, return_outputs=False, num_items_in_batch=None):
            if teacher is None:
                return super().compute_loss(model, inputs, return_outputs=return_outputs,
                                            num_items_in_batch=num_items_in_batch)
            labels = inputs.get("labels")
            if labels is None:
                labels = inputs["input_ids"].clone()
                if "completion_mask" in inputs:
                    labels[inputs["completion_mask"] == 0] = -100
                labels[inputs["attention_mask"] == 0] = -100
            fwd = {k: inputs[k] for k in ("input_ids", "attention_mask", "position_ids") if k in inputs}
            out = model(**fwd, use_cache=False)
            with torch.no_grad():
                t_logits = teacher(**fwd, use_cache=False).logits
            loss, ce, kl = kd_loss(out.logits, t_logits, labels, kd_alpha, kd_T, num_items_in_batch)
            if self.state.global_step % max(1, self.args.logging_steps) == 0 and model.training:
                self._kd_last = {"kd_ce": float(ce), "kd_kl": float(kl)}
            return (loss, out) if return_outputs else loss

        def log(self, logs, *args, **kw):
            if getattr(self, "_kd_last", None):
                logs = {**logs, **self._kd_last}
            return super().log(logs, *args, **kw)

    tr = V25Trainer(model=model, args=cfg, train_dataset=ds, processing_class=tok, callbacks=callbacks)
    return tr


# ----------------------------------------------------------------------------------------------- estimates
def token_lengths(tok, rows: list[dict], cap: int = 1024) -> list[int]:
    out = []
    B = 512
    for s in range(0, len(rows), B):
        enc = tok([r["prompt"] + r["completion"] for r in rows[s:s + B]], add_special_tokens=False)["input_ids"]
        out += [min(len(x), cap) for x in enc]
    return out


def wall_time_estimate(lengths: list[int], epochs: float, eval_every: int, eff_batch: int, dev_n: int) -> dict:
    n = len(lengths)
    tok_total = sum(lengths) * epochs
    steps = math.ceil(n / eff_batch) * epochs
    train_min = tok_total / REF_TOKENS_PER_SEC / 60
    n_evals = int(steps // eval_every) + 1 if eval_every > 0 else 1
    eval_min = n_evals * (0.25 * dev_n / 60 + 0.3)  # ~0.25 s per dev item batched greedy + BF16 save
    s = sorted(lengths)
    return {"rows": n, "epochs": epochs, "mean_tokens": round(sum(lengths) / max(1, n), 1),
            "p99_tokens": s[int(0.99 * (n - 1))] if n else 0, "max_tokens": s[-1] if n else 0,
            "optimizer_steps": int(steps), "train_tokens": int(tok_total), "train_min": round(train_min, 1),
            "evals": n_evals, "eval_min": round(eval_min, 1), "total_min": round(train_min * 1.08 + eval_min + 6, 1),
            "assumes_tokens_per_sec": REF_TOKENS_PER_SEC}


# ----------------------------------------------------------------------------------------------- stage: check
def stage_check(ctx: Ctx):
    import importlib
    a = ctx.a
    info = {"gpu": gpu_name(), "vram_gb": round(vram_gb(), 1), "python": sys.version.split()[0]}
    for m in ("torch", "transformers", "trl", "accelerate", "datasets", "sacrebleu", "safetensors", "tokenizers",
              "rapidfuzz"):
        try:
            info[m] = importlib.import_module(m).__version__
        except Exception as e:
            info[m] = f"MISSING ({e.__class__.__name__})"
    info["plan"] = precision_plan(a)
    du = shutil.disk_usage(str(ctx.work))
    info["disk_free_gb"] = round(du.free / 1024 ** 3, 1)
    banner(f"GPU {info['gpu']} | VRAM {info['vram_gb']} GB | disk free {info['disk_free_gb']} GB", "#")
    for k, v in info.items():
        print(f"  {k:14s} {v}")
    if info["vram_gb"] < 80 and not ctx.smoke:
        banner("WARNING: < 80 GB VRAM. The V25 hyperparameters assume an RTX PRO 6000 96 GB; the script will fall back to "
               "BF16 weights + 8-bit Adam + gradient checkpointing (slower, different numerics).")
    for p in (ctx.train_p, ctx.dev_p):
        print(f"  data {p}: {'OK' if p.exists() else 'MISSING'}")
    if ctx.train_p.exists():
        rows = load_rows(ctx.train_p, limit=64 if ctx.smoke else None)
        from collections import Counter
        info["train_rows"] = len(rows)
        info["train_directions"] = dict(Counter(r["direction"] for r in rows))
        info["train_multiturn_rows"] = sum(1 for r in rows if r["history"])
        bad = [r for r in rows if not r["prompt"].startswith(hyg.HY18_BOS + hyg.SYS_PROMPT + hyg.HY18_SYS_END)
               or not r["prompt"].endswith(hyg.HY18_AST)]
        info["template_violations"] = len(bad)
        cfg_src = a.base_config
        try:
            tok = load_tokenizer(resolve_config_source(cfg_src, ctx.out))
            lens = token_lengths(tok, rows, a.max_length)
            info["estimate_sft"] = wall_time_estimate(lens, a.epochs, a.eval_steps, a.batch_size * a.grad_accum,
                                                      a.dev_n)
            print(f"  SFT estimate: {json.dumps(info['estimate_sft'])}")
        except Exception as e:
            print(f"  (token estimate skipped: {e})")
        if bad:
            banner(f"{len(bad)} train rows violate the exact student template")
    if ctx.dev_p.exists():
        info["dev_rows"] = len(load_rows(ctx.dev_p))
    if a.base_weights:
        info["base_weights_exists"] = Path(a.base_weights).exists()
        print(f"  base weights {a.base_weights}: {'OK' if info['base_weights_exists'] else 'MISSING'}")
    (ctx.reports / "check_v25.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    ctx.push(ctx.reports / "check_v25.json")
    return info


# ----------------------------------------------------------------------------------------------- stage: cpt (optional)
def stage_cpt(ctx: Ctx):
    """Optional strict-zero-leak MVN CPT from the tencent base (same recipe as V23 stage_student_cpt: 1 epoch, lr 1.2e-5,
    max_len 512, eff. batch 64, loss on all tokens) on the V25-LeakGuard-filtered authentic corpus built by
    package_v25_bundle.py (bundle_extra/cpt_mono_v25.jsonl)."""
    import torch
    from datasets import Dataset
    from trl import SFTConfig
    a = ctx.a
    out_dir = ctx.models / "v25_cpt"
    if ctx.pull(out_dir) and (out_dir / "config.json").exists() and not ctx.smoke:
        log(f"[cpt] SKIP: {out_dir} exists")
        return out_dir
    corpus = Path(a.cpt_data) if a.cpt_data else ctx.work / "bundle_extra" / "cpt_mono_v25.jsonl"
    if not corpus.exists():
        raise FileNotFoundError(f"CPT corpus missing: {corpus} (build it with package_v25_bundle.py --with-cpt-corpus)")
    texts = [r["text"] for r in read_jsonl(corpus) if r.get("text")]
    guard = H.LeakGuard(H.load_protected_strings())
    leaked = [t for t in texts if guard.check(t)[0]]
    if leaked:
        raise SystemExit(f"[cpt] FATAL: {len(leaked)} CPT lines hit the LeakGuard, e.g. {leaked[0][:120]!r}")
    if ctx.smoke:
        texts = texts[:64]
    base = Path(a.cpt_base) if a.cpt_base and Path(a.cpt_base).is_dir() else \
        resolve_hub_weights(a.cpt_base or STUDENT_HUB_ID)
    tok = load_tokenizer(base)
    plan = precision_plan(a)
    model = load_model(base, plan["master"])
    ds = Dataset.from_list([{"text": t + EOS_STR} for t in texts])
    bs = 2 if ctx.smoke else a.batch_size
    ga = 1 if ctx.smoke else max(1, 64 // bs)
    ckpt = ctx.ckpts / "v25_cpt"
    cfg = build_safe_cfg(
        SFTConfig, output_dir=str(ckpt), num_train_epochs=1, max_steps=5 if ctx.smoke else -1, max_length=512,
        per_device_train_batch_size=bs, gradient_accumulation_steps=ga, learning_rate=1.2e-5,
        lr_scheduler_type="cosine", warmup_ratio=0.03, weight_decay=0.01, bf16=True, optim=plan["optim"],
        gradient_checkpointing=plan["gc"], gradient_checkpointing_kwargs={"use_reentrant": False},
        completion_only_loss=False, dataset_text_field="text", logging_steps=1 if ctx.smoke else 50,
        save_strategy="no" if ctx.smoke else "steps", save_steps=500, save_total_limit=2, report_to="none",
        dataloader_num_workers=plan["workers"], seed=SEED, data_seed=SEED, neftune_noise_alpha=None)
    es, cbs = make_callbacks(ctx, tok, [], "v25_cpt", out_dir, 0, 1, None)
    tr = build_trainer(model, tok, ds, cfg, None if ctx.smoke else a.token_budget, [c for c in cbs])
    es.trainer = tr
    tr.train(resume_from_checkpoint=(not ctx.smoke) and restore_checkpoints(ctx, ckpt))
    save_bf16(tr.model, tok, out_dir)
    ctx.push(out_dir)
    log(f"[cpt] saved {out_dir}")
    del tr, model
    free_cuda()
    return out_dir


def resolve_hub_weights(spec: str) -> Path:
    p = Path(spec)
    if p.is_dir():
        return p
    from huggingface_hub import snapshot_download
    return Path(snapshot_download(spec))


# ----------------------------------------------------------------------------------------------- stage: sft / kd
def stage_sft(ctx: Ctx, kd: bool = False):
    import torch
    from datasets import Dataset
    from transformers import set_seed
    from trl import SFTConfig
    a = ctx.a
    name = "v25_kd" if kd else "v25_sft"
    best_dir = ctx.models / f"{name}_best"
    last_dir = ctx.models / f"{name}_last"
    ckpt_dir = ctx.ckpts / name
    if ctx.pull(last_dir) and (last_dir / "config.json").exists() and not a.force and not ctx.smoke:
        log(f"[{name}] SKIP: finished model exists at {last_dir} (use --force to retrain)")
        ctx.pull(best_dir)
        return best_dir
    set_seed(SEED)
    plan = precision_plan(a)
    rows = load_rows(ctx.train_p, limit=64 if ctx.smoke else None)
    dev_all = load_rows(ctx.dev_p)
    dev = pick_dev(dev_all, 16 if ctx.smoke else a.dev_n)
    # base weights: explicit flag > finished `cpt` stage output
    bw = a.base_weights
    if not bw and (ctx.models / "v25_cpt" / "config.json").exists():
        bw = str(ctx.models / "v25_cpt")
    if not bw:
        raise SystemExit("--base-weights is required (path to model-005.safetensors or an HF dir)")
    base = assemble_base(ctx, bw, a.base_config)
    tok = load_tokenizer(base)
    resuming = (not ctx.smoke) and restore_checkpoints(ctx, ckpt_dir)
    model = load_model(base, plan["master"])
    if not resuming:
        probe_base(model, tok, rows, a.strict_base_check, ctx.reports / f"{name}_base_probe.json")
    teacher = None
    if kd:
        if not a.kd_teacher:
            raise SystemExit("--stage kd needs --kd-teacher <same-tokenizer 1.8B HunYuan model dir>")
        tk = check_same_tokenizer(tok, a.kd_teacher, [r["prompt"] + r["completion"] for r in rows[:200]])
        log(f"[kd] teacher tokenizer check passed: {tk}")
        teacher = load_model(a.kd_teacher, "bf16")
        teacher.eval()
        for p_ in teacher.parameters():
            p_.requires_grad_(False)
    bs = 2 if ctx.smoke else a.batch_size
    ga = 1 if ctx.smoke else a.grad_accum
    budget = None if ctx.smoke else (a.token_budget // 2 if kd else a.token_budget)
    lens = token_lengths(tok, rows, a.max_length)
    est = wall_time_estimate(lens, a.epochs, a.eval_steps, bs * ga, len(dev))
    banner(f"[{name}] rows={len(rows):,} dev={len(dev)} | plan={plan} | bs={bs}x{ga} budget={budget} | "
           f"estimate ~{est['total_min']} min ({est})", "#")
    ds = Dataset.from_list([{"prompt": r["prompt"], "completion": r["completion"]} for r in rows])
    cfg = build_safe_cfg(
        SFTConfig, output_dir=str(ckpt_dir), num_train_epochs=a.epochs, max_steps=5 if ctx.smoke else -1,
        max_length=a.max_length, per_device_train_batch_size=bs, gradient_accumulation_steps=ga,
        learning_rate=a.lr, lr_scheduler_type="cosine", warmup_ratio=0.03, weight_decay=0.01, bf16=True,
        tf32=torch.cuda.is_available(), optim=plan["optim"], gradient_checkpointing=plan["gc"],
        gradient_checkpointing_kwargs={"use_reentrant": False}, completion_only_loss=True,
        logging_steps=1 if ctx.smoke else 25, logging_first_step=True,
        save_strategy="no" if ctx.smoke else "steps", save_steps=a.save_steps, save_total_limit=2,
        report_to="none", dataloader_num_workers=plan["workers"], seed=SEED, data_seed=SEED,
        neftune_noise_alpha=None, eos_token=EOS_STR, pad_token=tok.pad_token)
    es, cbs = make_callbacks(ctx, tok, dev, name, best_dir, 2 if ctx.smoke else a.eval_steps,
                             4 if ctx.smoke else a.gen_batch, 48 if ctx.smoke else None)

    def _train(cfg_):
        tr_ = build_trainer(model, tok, ds, cfg_, budget, cbs, teacher=teacher, kd_alpha=a.kd_alpha, kd_T=a.kd_temp)
        es.trainer = tr_
        tr_.train(resume_from_checkpoint=resuming if resuming else None)
        return tr_

    try:
        tr = _train(cfg)
    except torch.OutOfMemoryError:
        if plan["gc"]:
            raise
        banner(f"[{name}] OOM without gradient checkpointing -> retrying once WITH gradient checkpointing")
        model.zero_grad(set_to_none=True)
        free_cuda()
        cfg.gradient_checkpointing = True
        tr = _train(cfg)
    save_bf16(tr.model, tok, last_dir)
    ctx.push(last_dir)
    summary = {"run": name, "rows": len(rows), "plan": plan, "bs": bs, "grad_accum": ga, "token_budget": budget,
               "lr": a.lr, "epochs": a.epochs, "max_length": a.max_length, "global_step": tr.state.global_step,
               "log_history_tail": tr.state.log_history[-5:], "estimate": est, "best_dir": str(best_dir),
               "last_dir": str(last_dir)}
    evp = best_dir.with_name(best_dir.name + "_evals.json")
    if evp.exists():
        summary["evals"] = json.loads(evp.read_text(encoding="utf-8"))
    (ctx.reports / f"{name}_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2,
                                                                 default=str), encoding="utf-8")
    ctx.push(ctx.reports / f"{name}_summary.json")
    log(f"[{name}] done: best={best_dir} last={last_dir}")
    del tr, model, teacher
    free_cuda()
    return best_dir


# ----------------------------------------------------------------------------------------------- stage: cpo (optional)
def load_auth_index(path: Path):
    """AuthIndex pickle shipped in the bundle. Loaded directly (no source-signature check: the source corpora are not
    on Colab). The pickle is our own artifact built by hygiene_v25.AuthIndex.load_or_build."""
    import pickle
    with open(path, "rb") as f:
        obj = pickle.load(f)
    if not isinstance(obj, H.AuthIndex):
        raise TypeError(f"{path} is not a hygiene_v25.AuthIndex")
    obj._derive()
    return obj


def gate_reasons(direction: str, src: str, out: str, auth) -> set[str]:
    """hygiene_v25 gates applied to a target-language string (data-derived detectors + AGENTS tables in hygiene_v23)."""
    r = set()
    if not out.strip():
        return {"empty"}
    if H.has_cjk_thai(out):
        r.add("cjk")
    if direction == "vi_to_mvn":
        if H.english_tokens(out, auth, vi=src):
            r.add("english")
        if H.rpa_shaped_tokens(out, auth, vi=src) or H.banned_rpa_table_hit(out):
            r.add("rpa")
        if H.copied_vi_ngrams(src, out, auth):
            r.add("copied_vi")
        if not H.digits_match(src, out):
            r.add("digit")
        if H.is_semantically_poisoned(src, out):
            r.add("polarity")
    else:
        if not H.digits_match(out, src):
            r.add("digit")
        if H.is_semantically_poisoned(out, src):
            r.add("polarity")
        if H.norm_key(out) == H.norm_key(src):
            r.add("untranslated_echo")
    return r


def stage_cpo(ctx: Ctx):
    import torch
    from datasets import Dataset
    a = ctx.a
    sft_dir = Path(a.cpo_base) if a.cpo_base else ctx.models / "v25_sft_best"
    ctx.pull(sft_dir)
    if not (sft_dir / "config.json").exists():
        raise SystemExit(f"[cpo] SFT model missing: {sft_dir} (run --stage sft first)")
    out_dir = ctx.models / "v25_cpo"
    pairs_p = ctx.data_out / "cpo_pairs_v25.jsonl"
    rep_p = ctx.reports / "cpo_v25.json"
    plan = precision_plan(a)
    tok = load_tokenizer(sft_dir)
    min_pairs = 4 if ctx.smoke else CPO_MIN_PAIRS
    report = {"sft_model": str(sft_dir), "min_pairs": min_pairs}
    # ---------------- 1) on-policy mining from the exact SFT checkpoint CPO is applied to
    if not pairs_p.exists() or ctx.smoke:
        rows = load_rows(ctx.train_p, limit=64 if ctx.smoke else None)
        rng = random.Random(SEED + 7)
        rng.shuffle(rows)
        rows = rows[: (64 if ctx.smoke else a.cpo_mine_rows)]
        auth_p = Path(a.auth_index) if a.auth_index else PKG / "data_v25_hy_mt3" / "cache" / "auth_index_v25.pkl"
        auth = load_auth_index(auth_p)
        guard = H.LeakGuard(H.load_protected_strings())
        model = load_model(sft_dir, "bf16")
        t0 = time.time()
        hyps = generate_greedy(model, tok, [r["prompt"] for r in rows],
                               [min(n_predict_for(r["src"]), 256) for r in rows],
                               batch_size=4 if ctx.smoke else a.gen_batch * 2)
        log(f"[cpo] generated {len(hyps):,} on-policy outputs in {time.time()-t0:.0f}s")
        del model
        free_cuda()
        from collections import Counter
        stats, reasons_ct = Counter(), Counter()
        pairs = []
        for r, h in zip(rows, hyps):
            if norm_out(h) == norm_out(r["tgt"]):
                stats["same_as_gold"] += 1
                continue
            new = gate_reasons(r["direction"], r["src"], h, auth) - gate_reasons(r["direction"], r["src"], r["tgt"], auth)
            if not new:
                stats["passes_gates"] += 1
                continue
            if guard.check(h)[0]:
                stats["drop_leakguard"] += 1
                continue
            reasons_ct.update(new)
            stats["pair"] += 1
            pairs.append({"prompt": r["prompt"], "chosen": r["tgt"], "rejected": h, "direction": r["direction"],
                          "reasons": sorted(new), "src_shard": r["src_shard"]})
        with open(pairs_p, "w", encoding="utf-8") as f:
            for p_ in pairs:
                f.write(json.dumps(p_, ensure_ascii=False) + "\n")
        report.update({"mined_rows": len(rows), "stats": dict(stats), "reasons": dict(reasons_ct)})
        ctx.push(pairs_p)
    pairs = read_jsonl(pairs_p)
    report["pairs"] = len(pairs)
    if len(pairs) < min_pairs:
        report["skipped"] = f"only {len(pairs)} pairs < {min_pairs}: CPO skipped (AGENTS.md: no small-batch preference)"
        rep_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        banner(f"[cpo] {report['skipped']}")
        return None
    # ---------------- 2) full-parameter CPO
    try:
        from trl.experimental.cpo import CPOConfig, CPOTrainer
    except Exception:
        from trl import CPOConfig, CPOTrainer
    model = load_model(sft_dir, plan["master"])
    ds = Dataset.from_list([{"prompt": p_["prompt"], "chosen": p_["chosen"], "rejected": p_["rejected"]}
                            for p_ in pairs])
    bs = 1 if ctx.smoke else 8
    ga = 1 if ctx.smoke else 4
    ckpt = ctx.ckpts / "v25_cpo"
    cfg = build_safe_cfg(
        CPOConfig, output_dir=str(ckpt), num_train_epochs=1, max_steps=3 if ctx.smoke else -1,
        per_device_train_batch_size=bs, gradient_accumulation_steps=ga, learning_rate=3e-6, beta=0.1, cpo_alpha=1.0,
        loss_type="sigmoid", max_length=a.max_length, max_completion_length=512, lr_scheduler_type="cosine",
        warmup_ratio=0.05, weight_decay=0.0, bf16=True, optim=plan["optim"], gradient_checkpointing=plan["gc"],
        gradient_checkpointing_kwargs={"use_reentrant": False}, logging_steps=1 if ctx.smoke else 20,
        save_strategy="no" if ctx.smoke else "steps", save_steps=200, save_total_limit=2, report_to="none",
        dataloader_num_workers=plan["workers"], remove_unused_columns=False, seed=SEED)
    tr = CPOTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    tr.train(resume_from_checkpoint=(not ctx.smoke) and restore_checkpoints(ctx, ckpt))
    save_bf16(tr.model, tok, out_dir)
    del tr, model
    free_cuda()
    # ---------------- 3) accept only if dev chrF++ does not drop
    dev = pick_dev(load_rows(ctx.dev_p), 16 if ctx.smoke else a.dev_n)
    mx = [min(n_predict_for(r["src"]), 48 if ctx.smoke else 512) for r in dev]
    scores = {}
    for tag, d in (("sft", sft_dir), ("cpo", out_dir)):
        m = load_model(d, "bf16")
        scores[tag] = chrf_pp(generate_greedy(m, tok, [r["prompt"] for r in dev], mx, a.gen_batch), [r["tgt"] for r in dev])
        del m
        free_cuda()
    report["dev_chrf"] = {k: round(v, 3) for k, v in scores.items()}
    report["accepted"] = scores["cpo"] >= scores["sft"] - 0.3
    rep_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    ctx.push(rep_p)
    ctx.push(out_dir)
    banner(f"[cpo] dev chrF++ SFT {scores['sft']:.2f} -> CPO {scores['cpo']:.2f} | accepted={report['accepted']}", "#")
    return out_dir


# ----------------------------------------------------------------------------------------------- stage: export
def exe(p: Path) -> Path:
    return p.with_suffix(".exe") if os.name == "nt" else p


def find_bin(dirs: list[Path], name: str) -> Path | None:
    for d in dirs:
        for c in (d / name, d / "Release" / name, d / "bin" / name, d / "bin" / "Release" / name):
            c = exe(c)
            if c.exists():
                return c
    return None


def ensure_llama_cpp(ctx: Ctx) -> tuple[Path, dict]:
    """Pinned llama.cpp checkout + llama-quantize / llama-imatrix / llama-server (CUDA build on Colab, CPU fallback)."""
    a = ctx.a
    llama = Path(a.llama_cpp_dir) if a.llama_cpp_dir else ctx.work / "llama.cpp"
    if not (llama / "convert_hf_to_gguf.py").exists():
        log(f"[export] cloning llama.cpp @ {LLAMA_CPP_COMMIT[:10]} -> {llama}")
        subprocess.run(["git", "clone", "--filter=blob:none", LLAMA_CPP_REPO, str(llama)], check=True)
        subprocess.run(["git", "-C", str(llama), "checkout", LLAMA_CPP_COMMIT], check=True)
    try:
        head = subprocess.run(["git", "-C", str(llama), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception:
        head = "unknown"
    if head and head != LLAMA_CPP_COMMIT:
        log(f"[export] NOTE llama.cpp HEAD {head[:10]} != pinned {LLAMA_CPP_COMMIT[:10]}")
    dirs = [Path(a.llama_bin_dir)] if a.llama_bin_dir else []
    dirs += [llama / "build" / "bin", llama / "build"]
    names = ["llama-quantize", "llama-imatrix", "llama-server"]
    bins = {n: find_bin(dirs, n) for n in names}
    if any(v is None for v in bins.values()):
        build = llama / "build"
        cuda = shutil.which("nvcc") is not None
        flags = ["-DLLAMA_CURL=OFF", "-DCMAKE_BUILD_TYPE=Release", "-DLLAMA_BUILD_TESTS=OFF"]
        if cuda:
            flags += ["-DGGML_CUDA=ON", "-DCMAKE_CUDA_ARCHITECTURES=native"]
        log(f"[export] building llama.cpp ({'CUDA' if cuda else 'CPU'}) ...")
        r = subprocess.run(["cmake", "-B", str(build), "-S", str(llama), *flags])
        if r.returncode != 0 and cuda:
            log("[export] CUDA configure failed -> CPU build")
            shutil.rmtree(build, ignore_errors=True)
            subprocess.run(["cmake", "-B", str(build), "-S", str(llama), "-DGGML_CUDA=OFF", *flags[:3]], check=True)
        subprocess.run(["cmake", "--build", str(build), "--config", "Release", "-j", str(os.cpu_count() or 4),
                        "--target", *names], check=True)
        bins = {n: find_bin(dirs, n) for n in names}
    missing = [n for n, v in bins.items() if v is None]
    if missing:
        raise FileNotFoundError(f"llama.cpp binaries missing: {missing}")
    return llama, {**{k: str(v) for k, v in bins.items()}, "commit": head}


def set_eos_and_verify(llama: Path, gguf_p: Path) -> int:
    """AGENTS.md mandatory post-step on EVERY gguf + read-back verification."""
    script = llama / "gguf-py" / "gguf" / "scripts" / "gguf_set_metadata.py"
    env = {**os.environ, "PYTHONPATH": str(llama / "gguf-py") + os.pathsep + os.environ.get("PYTHONPATH", "")}
    subprocess.run([sys.executable, str(script), str(gguf_p), "tokenizer.ggml.eos_token_id", str(EOS_ID), "--force"],
                   check=True, env=env)
    code = ("import sys; from gguf import GGUFReader; r=GGUFReader(sys.argv[1]); "
            "print(int(r.fields['tokenizer.ggml.eos_token_id'].contents()))")
    v = subprocess.run([sys.executable, "-c", code, str(gguf_p)], capture_output=True, text=True, env=env, check=True)
    eos = int(v.stdout.strip().splitlines()[-1])
    if eos != EOS_ID:
        raise RuntimeError(f"{gguf_p.name}: eos_token_id {eos} != {EOS_ID} after gguf_set_metadata")
    return eos


def build_calibration(rows: list[dict], n: int, out_p: Path) -> dict:
    """n train_v25 samples: 50/50 directions, 40% with <= 6 source words, exact template (prompt + completion + EOS)."""
    rng = random.Random(SEED + 11)
    pools = {}
    for d in ("vi_to_mvn", "mvn_to_vi"):
        for short in (True, False):
            pools[(d, short)] = [r for r in rows if r["direction"] == d and (len(r["src"].split()) <= 6) == short]
            rng.shuffle(pools[(d, short)])
    want = {}
    for d in ("vi_to_mvn", "mvn_to_vi"):
        nd = n // 2 if d == "vi_to_mvn" else n - n // 2
        want[(d, True)] = round(nd * 0.4)
        want[(d, False)] = nd - want[(d, True)]
    pick = []
    for k, m in want.items():
        got = pools[k][:m]
        pick += got
        if len(got) < m:  # top up from the other length bucket of the same direction
            other = pools[(k[0], not k[1])]
            pick += [r for r in other if r not in got][: m - len(got)]
    rng.shuffle(pick)
    out_p.write_text("\n".join(r["prompt"] + r["completion"] for r in pick) + "\n", encoding="utf-8")
    return {"samples": len(pick), "short_le6": sum(len(r["src"].split()) <= 6 for r in pick),
            "vi_to_mvn": sum(r["direction"] == "vi_to_mvn" for r in pick), "file": str(out_p)}


def resolve_final_model(ctx: Ctx) -> Path:
    a = ctx.a
    if a.model:
        return Path(a.model)
    cpo_rep = ctx.reports / "cpo_v25.json"
    ctx.pull(cpo_rep)
    if cpo_rep.exists() and json.loads(cpo_rep.read_text(encoding="utf-8")).get("accepted"):
        ctx.pull(ctx.models / "v25_cpo")
        if (ctx.models / "v25_cpo" / "config.json").exists():
            return ctx.models / "v25_cpo"
    best = ctx.models / "v25_sft_best"
    ctx.pull(best)
    return best


def stage_export(ctx: Ctx):
    a = ctx.a
    model_dir = resolve_final_model(ctx)
    if not (model_dir / "config.json").exists():
        raise SystemExit(f"[export] model dir missing: {model_dir}")
    llama, bins = ensure_llama_cpp(ctx)
    tag = "v25-smoke" if ctx.smoke else "v25"
    f16 = ctx.gguf / f"{GGUF_PREFIX.replace('v25', tag)}_tmp_f16.gguf"
    rows = load_rows(ctx.train_p, limit=64 if ctx.smoke else None)
    calib = build_calibration(rows, 64 if ctx.smoke else a.calib_n, ctx.gguf / "imatrix_calib_v25.txt")
    log(f"[export] calibration {calib}")
    env = {**os.environ}
    t0 = time.time()
    subprocess.run([sys.executable, str(llama / "convert_hf_to_gguf.py"), str(model_dir), "--outfile", str(f16),
                    "--outtype", "f16"], check=True, env=env)
    set_eos_and_verify(llama, f16)
    imat = ctx.gguf / f"{tag}.imatrix"
    ngl = str(a.ngl)
    subprocess.run([bins["llama-imatrix"], "-m", str(f16), "-f", calib["file"], "-o", str(imat), "-c", "512",
                    "--parse-special", "-ngl", ngl], check=True)
    quants = [q.strip().upper() for q in (a.quants or DEFAULT_QUANTS_STR).split(",") if q.strip()]
    if not quants:
        quants = list(QUANTS)
    log(f"[export] quant targets: {quants}")
    outs = []
    for q in quants:
        out = ctx.gguf / f"{GGUF_PREFIX.replace('v25', tag)}-imatrix-{q.lower()}.gguf"
        subprocess.run([bins["llama-quantize"], "--imatrix", str(imat), str(f16), str(out), q], check=True)
        eos = set_eos_and_verify(llama, out)
        h = hashlib.sha256()
        with open(out, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 24), b""):
                h.update(chunk)
        outs.append({"quant": q, "file": out.name, "bytes": out.stat().st_size, "eos_token_id": eos,
                     "sha256": h.hexdigest()})
        log(f"[export] {q}: {out.name} {out.stat().st_size/1e9:.2f} GB eos={eos}")
    f16.unlink(missing_ok=True)   # AGENTS.md disk hygiene: delete the f16 tmp immediately
    man = {"model_dir": str(model_dir), "llama_cpp": bins, "calibration": calib, "imatrix": imat.name,
           "quants": outs, "f16_deleted": not f16.exists(), "minutes": round((time.time() - t0) / 60, 1)}
    mp = ctx.gguf / "export_v25.json"
    mp.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    for o in outs:
        ctx.push(ctx.gguf / o["file"])
    ctx.push(mp)
    ctx.push(imat)
    banner(f"[export] {len(outs)} GGUFs written to {ctx.gguf} (eos {EOS_ID} verified on every file; f16 deleted)", "#")
    return man


# ----------------------------------------------------------------------------------------------- stage: fidelity
SERVER_FLAGS = ["-c", "4096", "-np", "1", "-b", "512", "-ub", "512", "-fa", "off", "--cache-ram", "0",
                "--seed", "42", "--temp", "0", "--top-k", "1", "--repeat-penalty", "1.0"]
SAMPLING = {"temperature": 0.0, "top_k": 1, "top_p": 1.0, "min_p": 0.0, "typical_p": 1.0, "seed": 42,
            "repeat_penalty": 1.0, "repeat_last_n": 0, "presence_penalty": 0.0, "frequency_penalty": 0.0,
            "dry_multiplier": 0.0, "mirostat": 0, "cache_prompt": False, "n_probs": 0}


def _post(url: str, payload: dict, timeout: float = 600) -> dict:
    import urllib.request
    req = urllib.request.Request(url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def llama_server_outputs(server_bin: str, gguf_p: Path, items: list[dict], ngl: int, max_new_cap: int | None) -> list[str]:
    """Canonical deterministic llama-server settings (== evaluation/eval_common_v25.py, except -ngl/-t)."""
    import socket
    import tempfile
    import urllib.request
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    threads = str(max(1, (os.cpu_count() or 8)))
    argv = [server_bin, "-m", str(gguf_p), "--host", "127.0.0.1", "--port", str(port), *SERVER_FLAGS,
            "-t", threads, "-tb", threads, "-ngl", str(ngl)]
    with tempfile.TemporaryDirectory(prefix="v25fid-") as td:
        logp = Path(td) / "srv.log"
        with open(logp, "wb") as lf:
            proc = subprocess.Popen(argv, stdout=lf, stderr=lf, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                t0 = time.time()
                while True:
                    if proc.poll() is not None:
                        raise RuntimeError(f"llama-server exited: {logp.read_bytes()[-1500:].decode('utf-8', 'replace')}")
                    try:
                        with urllib.request.urlopen(url + "/health", timeout=2) as r:
                            if r.status == 200:
                                break
                    except Exception:
                        pass
                    if time.time() - t0 > 300:
                        raise RuntimeError("llama-server not healthy after 300 s")
                    time.sleep(0.5)
                outs = []
                for it in items:
                    npred = n_predict_for(it["src"])
                    if max_new_cap:
                        npred = min(npred, max_new_cap)
                    d = _post(url + "/completion", {**SAMPLING, "prompt": it["prompt"], "n_predict": npred,
                                                    "stop": STOP_STRS})
                    outs.append((d.get("content") or "").strip())
                return outs
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()


def stage_fidelity(ctx: Ctx):
    a = ctx.a
    model_dir = resolve_final_model(ctx)
    man_p = ctx.gguf / "export_v25.json"
    ctx.pull(man_p)
    if not man_p.exists():
        raise SystemExit("[fidelity] export_v25.json missing: run --stage export first")
    man = json.loads(man_p.read_text(encoding="utf-8"))
    for q in man["quants"]:
        ctx.pull(ctx.gguf / q["file"])
    dev = pick_dev(load_rows(ctx.dev_p), 16 if ctx.smoke else a.fid_n)
    cap = 48 if ctx.smoke else None
    refs = [r["tgt"] for r in dev]
    # ---------------- BF16 HF reference (cached; batch 1 so padding never changes the reference)
    key = sha1(str(model_dir.resolve()) + "|" + "|".join(r["prompt"] for r in dev) + f"|{cap}")[:16]
    bf_p = ctx.reports / f"fidelity_bf16_outputs_{key}.json"
    if bf_p.exists():
        bf = json.loads(bf_p.read_text(encoding="utf-8"))
    else:
        tok = load_tokenizer(model_dir)
        model = load_model(model_dir, "bf16")
        mx = [min(n_predict_for(r["src"]), cap) if cap else n_predict_for(r["src"]) for r in dev]
        t0 = time.time()
        bf = generate_greedy(model, tok, [r["prompt"] for r in dev], mx, batch_size=a.fid_hf_batch)
        log(f"[fidelity] BF16 HF reference: {len(bf)} outputs in {time.time()-t0:.0f}s")
        bf_p.write_text(json.dumps(bf, ensure_ascii=False), encoding="utf-8")
        del model
        free_cuda()
    bf_chrf = chrf_pp(bf, refs)
    short = [i for i, r in enumerate(dev) if len(r["src"].split()) <= 6]
    _, bins = ensure_llama_cpp(ctx)
    res = {"model_dir": str(model_dir), "n": len(dev), "short_le6": len(short), "bf16_chrf": round(bf_chrf, 3),
           "criteria": {"exact_min": FID_EXACT_MIN, "chrf_drop_max": FID_CHRF_DROP_MAX},
           "server": {"flags": SERVER_FLAGS, "ngl": a.ngl, "sampling": SAMPLING, "stops": STOP_STRS}, "quants": []}
    samples = {}
    for q in sorted(man["quants"], key=lambda x: x["bytes"]):
        t0 = time.time()
        outs = llama_server_outputs(bins["llama-server"], ctx.gguf / q["file"], dev, a.ngl, cap)
        ex = [norm_out(o) == norm_out(b) for o, b in zip(outs, bf)]
        qc = chrf_pp(outs, refs)
        per_dir = {}
        for d in ("vi_to_mvn", "mvn_to_vi"):
            ix = [i for i, r in enumerate(dev) if r["direction"] == d]
            per_dir[d] = {"exact": round(sum(ex[i] for i in ix) / max(1, len(ix)), 4),
                          "chrf": round(chrf_pp([outs[i] for i in ix], [refs[i] for i in ix]), 3),
                          "bf16_chrf": round(chrf_pp([bf[i] for i in ix], [refs[i] for i in ix]), 3)}
        ent = {"quant": q["quant"], "file": q["file"], "gb": round(q["bytes"] / 1e9, 3),
               "exact_vs_bf16": round(sum(ex) / max(1, len(ex)), 4),
               "exact_vs_bf16_short_le6": round(sum(ex[i] for i in short) / max(1, len(short)), 4) if short else None,
               "chrf": round(qc, 3), "chrf_drop": round(bf_chrf - qc, 3), "per_direction": per_dir,
               "seconds": round(time.time() - t0, 1)}
        ent["passes"] = ent["exact_vs_bf16"] >= FID_EXACT_MIN and ent["chrf_drop"] <= FID_CHRF_DROP_MAX
        res["quants"].append(ent)
        samples[q["quant"]] = [{"src": dev[i]["src"], "bf16": bf[i], "quant": outs[i]} for i in range(len(dev)) if not ex[i]][:25]
        log(f"[fidelity] {q['quant']}: exact {ent['exact_vs_bf16']:.3f} chrF {qc:.2f} (drop {ent['chrf_drop']:+.2f}) "
            f"passes={ent['passes']}")
    ok = [e for e in res["quants"] if e["passes"]]
    res["recommended"] = min(ok, key=lambda e: e["gb"])["quant"] if ok else None
    res["recommendation"] = (f"{res['recommended']} = smallest quant with exact >= {FID_EXACT_MIN:.0%} and chrF drop "
                             f"<= {FID_CHRF_DROP_MAX}") if ok else \
        "no quant meets the criteria: ship Q8_0 or investigate (imatrix calibration / quant type)"
    res["mismatch_samples"] = samples
    for p in (ctx.reports / "fidelity_v25.json", ctx.gguf / "fidelity_v25.json"):
        p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    ctx.push(ctx.reports / "fidelity_v25.json")
    banner(f"[fidelity] BF16 chrF++ {bf_chrf:.2f} | recommended: {res['recommendation']}", "#")
    for e in res["quants"]:
        print(f"  {e['quant']:7s} {e['gb']:.2f} GB exact {e['exact_vs_bf16']:.3f} short {e['exact_vs_bf16_short_le6']} "
              f"chrF {e['chrf']:.2f} drop {e['chrf_drop']:+.2f} {'PASS' if e['passes'] else 'fail'}")
    return res


# ----------------------------------------------------------------------------------------------- main
STAGES = ["check", "cpt", "sft", "kd", "cpo", "export", "fidelity", "all"]


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", required=True, choices=STAGES)
    ap.add_argument("--work-dir", default=str(ROOT), help="bundle root (outputs go to <work-dir>/v25_out)")
    ap.add_argument("--drive-dir", default=None, help="Drive mirror for checkpoints/models/GGUFs/reports")
    ap.add_argument("--data", default=None, help="train jsonl (default data_v25_hy_mt3/train_v25.jsonl)")
    ap.add_argument("--dev", default=None, help="dev jsonl (default data_v25_hy_mt3/dev_v25.jsonl)")
    ap.add_argument("--smoke", action="store_true", help="64 rows, tiny steps, every stage")
    ap.add_argument("--force", action="store_true", help="retrain even if the finished model exists")
    # base / sft
    ap.add_argument("--base-weights", default=None, help="model-005.safetensors (V23 CPT) or an HF dir")
    ap.add_argument("--base-config", default=STUDENT_HUB_ID, help="config/tokenizer source when --base-weights is a file")
    ap.add_argument("--strict-base-check", action="store_true", help="abort if the base already translates (not CPT)")
    ap.add_argument("--epochs", type=float, default=2.0)
    ap.add_argument("--lr", type=float, default=2e-5)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--grad-accum", type=int, default=2)
    ap.add_argument("--max-length", type=int, default=1024)
    ap.add_argument("--token-budget", type=int, default=DEFAULT_TOKEN_BUDGET)
    ap.add_argument("--eval-steps", type=int, default=400)
    ap.add_argument("--save-steps", type=int, default=500)
    ap.add_argument("--dev-n", type=int, default=300)
    ap.add_argument("--gen-batch", type=int, default=64)
    ap.add_argument("--master-weights", choices=["auto", "fp32", "bf16"], default="auto")
    ap.add_argument("--optim", default="auto")
    ap.add_argument("--gc", choices=["auto", "on", "off"], default="auto")
    # cpt
    ap.add_argument("--cpt-data", default=None)
    ap.add_argument("--cpt-base", default=None, help="default tencent/Hy-MT3-1.8B")
    # kd
    ap.add_argument("--kd-teacher", default=None, help="same-tokenizer 1.8B HunYuan HF dir (default OFF)")
    ap.add_argument("--kd-alpha", type=float, default=0.5)
    ap.add_argument("--kd-temp", type=float, default=1.0)
    # cpo
    ap.add_argument("--cpo", action="store_true", help="with --stage all: also run cpo")
    ap.add_argument("--cpo-base", default=None)
    ap.add_argument("--cpo-mine-rows", type=int, default=60000)
    ap.add_argument("--auth-index", default=None)
    # export / fidelity
    ap.add_argument("--model", default=None, help="HF dir to export (default: accepted CPO, else SFT best)")
    ap.add_argument("--llama-cpp-dir", default=None)
    ap.add_argument("--llama-bin-dir", default=None)
    ap.add_argument("--quants", default=DEFAULT_QUANTS_STR,
                    help="comma-separated GGUF quant types to export (default: Q4_K_M,Q5_K_M)")
    ap.add_argument("--calib-n", type=int, default=1000)
    ap.add_argument("--fid-n", type=int, default=300)
    ap.add_argument("--fid-hf-batch", type=int, default=1)
    ap.add_argument("--ngl", type=int, default=99, help="llama.cpp GPU layers for imatrix/fidelity (0 = CPU like Android)")
    return ap.parse_args(argv)


def main(argv=None):
    a = parse_args(argv)
    ctx = Ctx(a)
    log(f"[v25] stage={a.stage} smoke={ctx.smoke} work={ctx.work} out={ctx.out} drive={ctx.drive}")
    if a.stage == "check":
        stage_check(ctx)
    elif a.stage == "cpt":
        stage_cpt(ctx)
    elif a.stage == "sft":
        stage_sft(ctx, kd=False)
    elif a.stage == "kd":
        stage_sft(ctx, kd=True)
    elif a.stage == "cpo":
        stage_cpo(ctx)
    elif a.stage == "export":
        stage_export(ctx)
    elif a.stage == "fidelity":
        stage_fidelity(ctx)
    elif a.stage == "all":
        stage_check(ctx)
        if a.cpt_data or (ctx.work / "bundle_extra" / "cpt_mono_v25.jsonl").exists() and not a.base_weights:
            stage_cpt(ctx)
        stage_sft(ctx, kd=bool(a.kd_teacher))
        if a.cpo:
            stage_cpo(ctx)
        stage_export(ctx)
        stage_fidelity(ctx)


if __name__ == "__main__":
    main()
