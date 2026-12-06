#!/usr/bin/env python3
"""
Intra-Architecture Weight Soup for Hy-MT3-1.8B (both derived from V23-CPT model-005.safetensors):
Blends Model A (e.g. V26/V26+ Best — VOV4Live15 70.38, Validation 59.76, 0% RPA/poison)
with Model B (e.g. V23-Apex Soup50 — Field40 73.68, Hackathon50 79.88, MultiTurn 61.99, 243/243 digits)
in FP32, saving a clean BF16 HF directory ready for GGUF imatrix export.

Usage:
  python -X utf8 qwen25_hmong_mvn_package/g4_v25/soup_hy_mt3_v26_v23.py \
      --model-a <path_to_v26_hf_or_safetensors> \
      --model-b monglink_v23/v23_apex_soup50_hf \
      --alpha 0.60 \
      --out monglink_v23/v26_v23_soup60_hf
"""
from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file


def resolve_safetensors(p: Path) -> tuple[Path, Path]:
    if p.is_file() and p.suffix == ".safetensors":
        return p, p.parent
    sf = p / "model.safetensors"
    if sf.exists():
        return sf, p
    raise FileNotFoundError(f"No model.safetensors found at {p}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-a", required=True, help="V26/V26+ HF dir or model.safetensors")
    ap.add_argument("--model-b", required=True, help="V23-Apex Soup50 HF dir or model.safetensors")
    ap.add_argument("--alpha", type=float, default=0.60, help="Weight for model-a (1-alpha for model-b)")
    ap.add_argument("--out", required=True, help="Output HF directory")
    ap.add_argument("--config-dir", default=None, help="Fallback config/tokenizer dir if model-a is bare .safetensors")
    a = ap.parse_args()

    t0 = time.time()
    sf_a, dir_a = resolve_safetensors(Path(a.model_a))
    sf_b, dir_b = resolve_safetensors(Path(a.model_b))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    print(f"[soup] loading A ({a.alpha:.2f}): {sf_a}", flush=True)
    wa = load_file(str(sf_a), device="cpu")
    print(f"[soup] loading B ({1.0 - a.alpha:.2f}): {sf_b}", flush=True)
    wb = load_file(str(sf_b), device="cpu")

    ka, kb = set(wa.keys()), set(wb.keys())
    assert ka == kb, f"Key mismatch! only_a={ka - kb}, only_b={kb - ka}"

    blended = {}
    for k in wa:
        ta, tb = wa[k], wb[k]
        assert ta.shape == tb.shape, f"Shape mismatch on {k}: {ta.shape} vs {tb.shape}"
        if ta.is_floating_point():
            blended[k] = (ta.float() * a.alpha + tb.float() * (1.0 - a.alpha)).to(torch.bfloat16)
        else:
            blended[k] = ta

    save_file(blended, str(out / "model.safetensors"))

    cfg_src = Path(a.config_dir) if a.config_dir else (dir_a if (dir_a / "config.json").exists() else dir_b)
    for fn in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "chat_template.jinja"):
        src = cfg_src / fn
        if src.exists():
            shutil.copy2(src, out / fn)

    print(f"[soup] DONE in {time.time() - t0:.1f}s -> {out} ({len(blended)} tensors)", flush=True)


if __name__ == "__main__":
    main()
