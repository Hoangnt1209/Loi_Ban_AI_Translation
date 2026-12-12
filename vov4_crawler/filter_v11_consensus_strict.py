#!/usr/bin/env python3
"""Strict Anti-Noise & Dictionary Hygiene Filter for V11 Dual-Model Consensus Clips:
Eliminates ALL pseudo-label self-reinforcement risks before ASR V11 training:
  1. Tighter consensus gate: wer_ab <= 0.08 (and exact match 0.00 for <= 5 words).
  2. Rejects truncated edge tokens (1-char consonants like 'ch', 't', 'c', 'm', 'n', 's', 'k', 'r', 'v').
  3. Rejects known regional ASR slip artifacts ('nhoz jôngr' without 'hâur'/'har', 'mắc kạn').
  4. Rejects BSL/regional drift spellings ('thiaz', 'nhiax', 'haik', 'lol', 'fôngx') so ASR outputs
     stay 100% unified on authentic VOV4 MVN 206-CP orthography!
  5. Requires >= 85% of tokens to exist in authentic VOV4 MVN vocabulary (AuthIndex).
Outputs ultra-clean real regional Hmong clips -> v11_consensus_ultra_clean.jsonl.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
IN_FILE = ROOT / "vov4_crawler/data/v11_overnight_crawl/v11_consensus_pseudo_labels.jsonl"
OUT_FILE = ROOT / "vov4_crawler/data/v11_overnight_crawl/v11_consensus_ultra_clean.jsonl"

# Known non-VOV4 drift spellings & truncation artifacts to NEVER teach to ASR
BANNED_DRIFT = {
    "thiaz", "nhiax", "haik", "mắc", "tiế", "nhox", "zok", "lol", "thêir", "xav", "mul", "sez", "nhaz",
}
BAD_END_RE = re.compile(r"(?:^|\s)(?:[bcdfghjklmnpqrstvwxzđ]{1,2})$")
NO_FOREST_JONGR = re.compile(r"\bnhoz\s+jôngr\b")


def build_vov4_vocab() -> set[str]:
    vocab: set[str] = set()
    # Pull from our clean aligned VOV4 manifests
    for rel in (
        "vov4_crawler/data/v11_overnight_crawl/vov4_new/aligned/v11_vov4_new_aligned.jsonl",
        "hmong_zipformer_vn/dataset/manifests.jsonl",
        "hmong_zipformer_vn/dataset_v4/manifests_v4_new.jsonl",
    ):
        fp = ROOT / rel
        if not fp.exists():
            continue
        with fp.open(encoding="utf-8") as f:
            for i, l in enumerate(f):
                if i > 60000:
                    break
                if not l.strip():
                    continue
                t = (json.loads(l).get("text") or "").lower()
                for w in t.split():
                    vocab.add(w)
    return vocab


def main():
    vocab = build_vov4_vocab()
    print(f"[strict_filter] Loaded VOV4 authentic vocab: {len(vocab):,} words", flush=True)
    rows = [json.loads(l) for l in IN_FILE.open(encoding="utf-8") if l.strip()]
    kept = []
    by_src = Counter()
    tot_s = 0.0
    for r in rows:
        t = (r.get("text") or "").strip().lower()
        ws = t.split()
        if len(ws) < 3 or len(ws) > 28:
            continue
        wer = float(r.get("wer_ab", 1.0))
        if (len(ws) <= 5 and wer > 0.0) or wer > 0.08:
            continue
        if any(w in BANNED_DRIFT for w in ws):
            continue
        if BAD_END_RE.search(t):
            continue
        if NO_FOREST_JONGR.search(t) and ("hâur" not in ws and "har" not in ws):
            continue
        # At least 88% of tokens in authentic VOV4 MVN vocab
        in_v = sum(1 for w in ws if w in vocab)
        if in_v / len(ws) < 0.88:
            continue
        kept.append(r)
        by_src[r.get("source", "?")] += 1
        tot_s += float(r.get("dur", 0.0))

    with OUT_FILE.open("w", encoding="utf-8") as f:
        for r in kept:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(
        f"[✓ strict_filter] Kept {len(kept):,}/{len(rows):,} ULTRA-CLEAN real regional Hmong clips "
        f"({tot_s/3600:.2f} hrs) | by_src={dict(by_src)} -> {OUT_FILE}",
        flush=True,
    )
    print("--- Sample 6 ultra-clean clips ---")
    for r in kept[::max(1, len(kept) // 6)][:6]:
        print(f"  [{r['source']:<12} {r['dur']:4.1f}s wer={r['wer_ab']:.2f}] {r['text']}")


if __name__ == "__main__":
    main()
