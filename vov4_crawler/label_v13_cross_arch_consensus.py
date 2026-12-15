#!/usr/bin/env python3
"""Fast 6-Worker Dual-Model Consensus Labeler for V13 10-Province Hmong TV Audio (0% GPU).

Runs Model A (V12_soup50) and Model B (V10_soup50) across 6 parallel CPU workers (num_threads=1 each)
for ~8x speedup, keeping ONLY clips with WER_AB <= 0.08, >= 4 words, and 0% leak.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))
from hygiene_v25 import LeakGuard  # noqa: E402

_REC_A = None
_REC_B = None


def norm_key(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (s or "").lower())).strip()


def edit_dist(a: list[str], b: list[str]) -> int:
    dp = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        ndp = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            ndp[j] = dp[j - 1] if x == y else 1 + min(dp[j], ndp[j - 1], dp[j - 1])
        dp = ndp
    return dp[-1]


def _make_rec(mdir: str):
    p = Path(mdir)
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(p / "tokens.txt"),
        encoder=str(p / "encoder.int8.onnx"),
        decoder=str(p / "decoder.int8.onnx"),
        joiner=str(p / "joiner.int8.onnx"),
        num_threads=1,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="modified_beam_search",
        max_active_paths=4,
        blank_penalty=0.0,
    )


def _init_worker(ma: str, mb: str):
    global _REC_A, _REC_B
    _REC_A = _make_rec(ma)
    _REC_B = _make_rec(mb)


def _dec(rec, w: np.ndarray) -> str:
    w_pad = np.concatenate([np.zeros(3200, np.float32), w, np.zeros(9600, np.float32)])
    s = rec.create_stream()
    s.accept_waveform(16000, w_pad)
    s.input_finished()
    while rec.is_ready(s):
        rec.decode_stream(s)
    return rec.get_result(s).strip()


def _score_one(args_tuple):
    it, max_wer = args_tuple
    wp = Path(it["wav"])
    if not wp.exists():
        return None
    w, _sr = sf.read(str(wp), dtype="float32")
    if w.ndim > 1:
        w = w.mean(axis=1)
    ha = _dec(_REC_A, w)
    hb = _dec(_REC_B, w)
    wa, wb = ha.lower().split(), hb.lower().split()
    if len(wa) < 4 or len(wb) < 4:
        return None
    wer_ab = edit_dist(wa, wb) / max(len(wa), len(wb))
    if wer_ab > max_wer:
        return None
    if any(len(tok) == 1 and tok not in ("a", "i", "u", "o", "e") for tok in wa):
        return None
    return {
        "id": it["id"],
        "province": it["province"],
        "wav": str(wp),
        "text": ha.lower(),
        "text_b": hb.lower(),
        "wer_ab": round(wer_ab, 4),
        "dur_sec": it["dur_sec"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-a", default="hmong_zipformer_vn/onnx_release_v12_soup50")
    ap.add_argument("--model-b", default="hmong_zipformer_vn/onnx_release_v10_soup50")
    ap.add_argument("--in-manifest", default="vov4_crawler/data/v13_multidialect/provincial_vad_manifest.jsonl")
    ap.add_argument("--out-manifest", default="vov4_crawler/data/v13_multidialect/provincial_consensus_gold.jsonl")
    ap.add_argument("--max-wer", type=float, default=0.08)
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()

    t0 = time.time()
    lg = LeakGuard(json.loads((ROOT / "qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))
    forb = set()
    for p in (
        ROOT / "evaluation/adversarial_field_80.json",
        ROOT / "evaluation/adversarial_auditor2_60.json",
    ):
        if p.exists():
            for it in json.loads(p.read_text(encoding="utf-8")):
                if it.get("src"):
                    forb.add(norm_key(it["src"]))

    items = [json.loads(l) for l in (ROOT / args.in_manifest).open(encoding="utf-8") if l.strip()]
    print(f"[6-Worker Consensus] Scoring {len(items)} provincial clips ({args.workers} workers, 0% GPU)...", flush=True)

    kept = 0
    tot_sec = 0.0
    by_prov: dict[str, int] = {}
    out_p = ROOT / args.out_manifest
    with ProcessPoolExecutor(
        max_workers=args.workers,
        initializer=_init_worker,
        initargs=(str(ROOT / args.model_a), str(ROOT / args.model_b)),
    ) as ex, out_p.open("w", encoding="utf-8") as fout:
        for idx, res in enumerate(ex.map(_score_one, [(it, args.max_wer) for it in items], chunksize=16), 1):
            if res is not None:
                nk = norm_key(res["text"])
                if nk not in forb and not lg.check(res["text"])[0]:
                    fout.write(json.dumps(res, ensure_ascii=False) + "\n")
                    kept += 1
                    tot_sec += float(res["dur_sec"])
                    by_prov[res["province"]] = by_prov.get(res["province"], 0) + 1
            if idx % 500 == 0 or idx == len(items):
                print(f"  [{idx}/{len(items)}] kept={kept} ({tot_sec/3600:.2f}h) in {time.time()-t0:.1f}s", flush=True)

    print(f"\n[✓] Provincial Consensus GOLD: kept={kept}/{len(items)} clips ({tot_sec/3600:.2f}h) in {time.time()-t0:.1f}s")
    print("  By province:", json.dumps(by_prov, ensure_ascii=False))


if __name__ == "__main__":
    main()
