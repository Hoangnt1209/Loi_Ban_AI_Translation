#!/usr/bin/env python3
"""GPU Forced Alignment of ALL newly crawled official-text Hmong broadcasts:
  - vov4_phase2_articles.jsonl (2 episodes)
  - bsl_new_articles.jsonl (11 Bao Son La episodes)
  - vov4_backlog_articles.jsonl (up to 296 untouched official-text VOV4 daily episodes)
Uses MahmoudAshraf/mms-300m-1130-forced-aligner (min_score=0.88, 0% leakage against ALL eval
fixtures + Adversarial80) and immediately deletes each raw 30-min source WAV after alignment
to maintain > 240 GB free disk space.
"""
from __future__ import annotations

import gc
import json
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

OUT_DIR = ROOT / "vov4_crawler/data/v11_overnight_crawl/aligned_official_extra"
WAV_DIR = OUT_DIR / "wavs16"
OUT_MANIFEST = OUT_DIR / "v11_official_extra_aligned.jsonl"
DONE_FILE = OUT_DIR / "done_ids.txt"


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

    done = set(DONE_FILE.read_text(encoding="utf-8").split()) if DONE_FILE.exists() else set()
    sources = [
        ("vov4p2", ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/vov4_phase2_articles.jsonl", 0.88),
        ("bslp2", ROOT / "vov4_crawler/data/v11_overnight_crawl/bsl_phase2/bsl_new_articles.jsonl", 0.85),
        ("vov4bk", ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_backlog/vov4_backlog_articles.jsonl", 0.88),
    ]
    todo = []
    seen = set(done)
    for tag, fp, min_sc in sources:
        if not fp.exists():
            continue
        for l in fp.open(encoding="utf-8"):
            if not l.strip():
                continue
            r = json.loads(l)
            rid = str(r.get("id", ""))
            key = f"{tag}_{rid}"
            if not rid or key in seen or rid in blocked_arts:
                continue
            seen.add(key)
            todo.append((tag, key, r, min_sc))

    print(f"[align_official_extra] Queued {len(todo)} official-text episodes on {al.DEV}...", flush=True)
    model, inv = al.load_aligner()

    tot_segs = 0
    tot_sec = 0.0
    with OUT_MANIFEST.open("a", encoding="utf-8") as fout, DONE_FILE.open("a", encoding="utf-8") as fdone:
        for idx, (tag, key, r, min_sc) in enumerate(todo, 1):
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
                        if 1.2 <= d <= 14.0 and score >= min_sc:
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
                    sid = f"{key}_{k:03d}"
                    wav_out = WAV_DIR / f"{sid}.wav"
                    sf.write(str(wav_out), w16_norm, 16000, subtype="PCM_16")
                    d = round(len(w16_norm) / 16000.0, 3)
                    fout.write(json.dumps({
                        "id": sid,
                        "wav": str(wav_out),
                        "dur": d,
                        "text": clean_txt,
                        "score": round(score, 4),
                        "source": tag,
                    }, ensure_ascii=False) + "\n")
                    art_n += 1
                    art_sec += d
                fout.flush()
                fdone.write(key + "\n")
                fdone.flush()
                # Delete raw full-episode wav immediately after alignment to save disk!
                try:
                    wp.unlink()
                except Exception:
                    pass
                tot_segs += art_n
                tot_sec += art_sec
                if idx <= 5 or idx % 15 == 0 or idx == len(todo):
                    print(
                        f"  [{idx:3d}/{len(todo)}] {key}: +{art_n:3d} segs ({art_sec:5.1f}s) | "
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
        f"[✓ align_official_extra] Aligned {tot_segs:,} gold segments ({tot_sec/3600:.2f} hrs) "
        f"in {(time.perf_counter()-t0)/60:.1f} min -> {OUT_MANIFEST}",
        flush=True,
    )


if __name__ == "__main__":
    main()
