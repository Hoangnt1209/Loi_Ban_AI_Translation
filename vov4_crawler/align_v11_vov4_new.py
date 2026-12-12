#!/usr/bin/env python3
"""GPU Forced Alignment of the 69 brand-new VOV4 2025-2026 episodes (31.44h)
against their exact official MVN 206-CP text using MahmoudAshraf/mms-300m-1130-forced-aligner.
Outputs clean 16 kHz mono WAV segments + manifest -> vov4_crawler/data/v11_overnight_crawl/vov4_new/aligned/
with strict 0% leakage against protected eval fixtures & Adversarial80.
"""
from __future__ import annotations

import gc
import json
import re
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "vov4_crawler"))
import align_asr_v4_corpus as al  # noqa: E402

IN_META = ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/vov4_new_articles.jsonl"
OUT_DIR = ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/aligned"
WAV_DIR = OUT_DIR / "wavs16"
OUT_MANIFEST = OUT_DIR / "v11_vov4_new_aligned.jsonl"


def main():
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WAV_DIR.mkdir(parents=True, exist_ok=True)

    blocked_arts, _blocked_urls, blocked_texts = al.load_protected_sets()
    adv = ROOT / "evaluation/adversarial_field_80.json"
    if adv.exists():
        for it in json.loads(adv.read_text(encoding="utf-8")):
            if it.get("src"):
                nt = al.norm_text_clean(it["src"])
                if nt:
                    blocked_texts.add(nt)

    articles = [json.loads(l) for l in IN_META.open(encoding="utf-8") if l.strip()]
    print(f"[align_v11] Loading MMS-300M forced aligner on {al.DEV} for {len(articles)} brand-new VOV4 episodes...", flush=True)
    model, inv = al.load_aligner()

    tot_segs = 0
    tot_sec = 0.0
    min_score = 0.88
    with OUT_MANIFEST.open("w", encoding="utf-8") as fout:
        for idx, r in enumerate(articles, 1):
            rid = str(r["id"])
            if rid in blocked_arts:
                continue
            wp = Path(r["wav"])
            if not wp.exists():
                continue
            try:
                x16, sr = sf.read(str(wp), dtype="float32")
                if x16.ndim > 1:
                    x16 = x16.mean(axis=1)
                if sr != 16000 or len(x16) < 16000 * 5:
                    continue
                dur = len(x16) / 16000.0
                dec_str, dec_frames, fdur = al.batched_emissions_greedy(model, inv, x16, batch_size=16)
                paras = [p.strip() for p in (r.get("text") or "").split("\n") if p.strip()]
                blocks = al.build_paragraph_blocks(
                    paras, title=r.get("title", ""), target_words_min=45, target_words_max=140
                )
                all_cands = []
                for blk in blocks:
                    for s, st, en, score, a_dec in al.align_block(dec_str, dec_frames, fdur, blk):
                        st = max(0.0, st)
                        en = min(dur, en)
                        d = en - st
                        if 1.2 <= d <= 14.0 and score >= min_score:
                            all_cands.append((s, st, en, score, a_dec))
                kept = al.deduplicate_spans(all_cands)
                art_n = 0
                art_sec = 0.0
                for k, (raw_txt, st, en, score, _a_dec) in enumerate(kept):
                    clean_txt = al.norm_text_clean(raw_txt)
                    if not clean_txt or clean_txt in blocked_texts:
                        continue
                    w16 = x16[int(st * 16000) : int(en * 16000)]
                    if len(w16) < int(1.2 * 16000):
                        continue
                    rms = float(np.sqrt(np.mean(w16 * w16)))
                    peak = float(np.max(np.abs(w16)))
                    if rms < 0.008 or peak < 0.02:
                        continue
                    w16_norm = (w16 / max(1e-4, peak) * 0.90).astype(np.float32)
                    sid = f"vov4new_{rid}_{k:03d}"
                    wav_out = WAV_DIR / f"{sid}.wav"
                    sf.write(str(wav_out), w16_norm, 16000, subtype="PCM_16")
                    d = round(len(w16_norm) / 16000.0, 3)
                    fout.write(json.dumps({
                        "id": sid,
                        "wav": str(wav_out),
                        "dur": d,
                        "text": clean_txt,
                        "score": round(score, 4),
                        "source": "vov4_new_2026",
                    }, ensure_ascii=False) + "\n")
                    art_n += 1
                    art_sec += d
                fout.flush()
                tot_segs += art_n
                tot_sec += art_sec
                if idx <= 5 or idx % 10 == 0 or idx == len(articles):
                    print(
                        f"  [{idx:2d}/{len(articles)}] {rid}: +{art_n:3d} segs ({art_sec:5.1f}s) | "
                        f"CUM={tot_sec/3600:.2f}h ({tot_segs:,} segs) | elapsed={(time.perf_counter()-t0)/60:.1f}m",
                        flush=True,
                    )
            except Exception:
                traceback.print_exc()
            if idx % 20 == 0:
                gc.collect()
                if al.DEV == "cuda":
                    torch.cuda.empty_cache()

    print(
        f"[✓ align_v11] Aligned {tot_segs:,} gold VOV4-2026 segments ({tot_sec/3600:.2f} hrs) "
        f"in {(time.perf_counter()-t0)/60:.1f} min -> {OUT_MANIFEST}",
        flush=True,
    )


if __name__ == "__main__":
    main()
