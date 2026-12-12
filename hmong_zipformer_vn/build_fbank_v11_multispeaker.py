#!/usr/bin/env python3
"""Build zero-leak fbank_v11_multispeaker in WSL combining:
1. 100% of fbank_v10_conv (271,116 cuts: V8 + V9 clan/CaoBang + V10 conv openings)
2. 2x weight of 3,166 brand-new 2025-2026 VOV4 GOLD aligned segments (4.61h, score>=0.88)
3. 1x weight (2x for Bao Son La regional & short <=5w real cuts) of ALL ~14,000+ newly aligned
   official-text VOV4 backlog + Bao Son La Phase 2 GOLD segments (~20h, score>=0.88)
4. 2x-3x weight of 1,019 ULTRA-CLEAN real Cao Bang TV / Ha Giang TV / VTV5 / Conv / hf_nhatminh /
   ThaiKami[0:198] clips (1.22h, wer_ab<=0.08, 100% VOV4 vocab verified, 0% overlap with ANY eval!)
Strict zero-leak guard against cuts_TEST.jsonl.gz and adversarial_field_80.json!
"""
from __future__ import annotations

import gzip
import json
import os
import re
from pathlib import Path

from lhotse import CutSet, Fbank, FbankConfig, MonoCut, Recording, SupervisionSegment
from lhotse.features.io import NumpyFilesWriter

BASE = Path("/home/adaptive/zipformer_hmong_vn_work")
FBANK_V8 = BASE / "fbank_v8"
FBANK_V9 = BASE / "fbank_v9"
FBANK_V10 = BASE / "fbank_v10_conv"
FBANK_V11 = BASE / "fbank_v11_multispeaker"
WIN_ROOT = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
WIN_ADV80 = WIN_ROOT / "evaluation/adversarial_field_80.json"

NEW_MANIFESTS = [
    ("v11_vov4_new", WIN_ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/aligned/v11_vov4_new_aligned.jsonl", 2),
    ("v11_official_extra", WIN_ROOT / "vov4_crawler/data/v11_overnight_crawl/aligned_official_extra/v11_official_extra_aligned.jsonl", 1),
    ("v11_regional_clean", WIN_ROOT / "vov4_crawler/data/v11_overnight_crawl/v11_consensus_ultra_clean.jsonl", 2),
]


def win_to_wsl(s: str) -> str:
    s = s.replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def norm_txt(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().strip())).strip()


def main():
    FBANK_V11.mkdir(parents=True, exist_ok=True)
    for name in ("cuts_DEV.jsonl.gz", "cuts_TEST.jsonl.gz", "musan_cuts.jsonl.gz", "feats_v4_new", "new_wavs"):
        dst = FBANK_V11 / name
        src = (FBANK_V8 / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)
    for name, parent in (("feats_v9_names", FBANK_V9), ("feats_v10_conv", FBANK_V10)):
        dst = FBANK_V11 / name
        src = (parent / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)

    # Strict 0-leak forbidden set: cuts_TEST + adversarial_field_80
    forb: set[str] = set()
    with gzip.open(FBANK_V11 / "cuts_TEST.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            forb.add(norm_txt(json.loads(line)["supervisions"][0]["text"]))
    if WIN_ADV80.exists():
        for it in json.loads(WIN_ADV80.read_text(encoding="utf-8")):
            if it.get("src"):
                forb.add(norm_txt(it["src"]))

    # Extract 80-dim Kaldi fbank features for ALL new V11 real human audio manifests
    feats_dir = FBANK_V11 / "feats_v11_multi"
    feats_dir.mkdir(parents=True, exist_ok=True)

    cuts = []
    meta_weight: dict[str, int] = {}
    seen_ids: set[str] = set()
    skipped_leak = skipped_missing = 0

    for tag, mf_path, base_w in NEW_MANIFESTS:
        if not mf_path.exists():
            print(f"[WARN] Missing manifest: {mf_path}", flush=True)
            continue
        cnt = 0
        for line in mf_path.open(encoding="utf-8"):
            if not line.strip():
                continue
            it = json.loads(line)
            txt = (it.get("text") or "").strip().lower()
            if not txt or len(txt.split()) < 2:
                continue
            if norm_txt(txt) in forb:
                skipped_leak += 1
                continue
            wp = win_to_wsl(it["wav"])
            if not os.path.isfile(wp):
                skipped_missing += 1
                continue
            cid = f"{tag}_{it['id']}"
            if cid in seen_ids:
                continue
            seen_ids.add(cid)
            try:
                rec = Recording.from_file(wp, recording_id=cid)
            except Exception:
                continue
            if rec.duration < 0.7 or rec.duration > 18.0:
                continue
            sup = SupervisionSegment(
                id=cid, recording_id=rec.id, start=0.0, duration=rec.duration, channel=0, text=txt
            )
            cuts.append(MonoCut(id=cid, start=0.0, duration=rec.duration, channel=0, recording=rec, supervisions=[sup]))
            src = it.get("source", "")
            w = base_w
            if src in ("yt_caobang", "yt_conv", "thaikami_train", "bslp2") or len(txt.split()) <= 5:
                w = max(w, 2)
            if src in ("yt_caobang", "thaikami_train"):
                w = 3
            meta_weight[cid] = w
            cnt += 1
        print(f"  [fbank_v11] Loaded {cnt:,} clean real human cuts from {tag}", flush=True)

    print(
        f"[fbank_v11] Extracting 80-dim Kaldi fbank for {len(cuts):,} brand-new real human clips "
        f"(skipped_leak={skipped_leak}, skipped_missing={skipped_missing})...",
        flush=True,
    )
    cs = CutSet.from_cuts(cuts)
    extractor = Fbank(FbankConfig(num_mel_bins=80))
    cs = cs.compute_and_store_features(
        extractor=extractor,
        storage_path=str(feats_dir),
        storage_type=NumpyFilesWriter,
        num_jobs=4,
    )
    v11_new_jsonl = FBANK_V11 / "cuts_v11_new.jsonl.gz"
    cs.to_file(str(v11_new_jsonl))
    new_lines = list(gzip.open(v11_new_jsonl, "rt", encoding="utf-8"))
    print(f"[✓] Extracted {len(new_lines):,} new real human fbank cuts -> {v11_new_jsonl}", flush=True)

    # Combine 100% fbank_v10_conv + weighted new V11 real human cuts
    out_train = FBANK_V11 / "cuts_S.jsonl.gz"
    n_v10 = n_v11 = 0
    with gzip.open(out_train, "wt", encoding="utf-8") as fout:
        with gzip.open(FBANK_V10 / "cuts_S.jsonl.gz", "rt", encoding="utf-8") as fin:
            for line in fin:
                fout.write(line)
                n_v10 += 1
        for line in new_lines:
            obj = json.loads(line)
            orig_id = obj["id"]
            reps = meta_weight.get(orig_id, 1)
            for k in range(reps):
                if k > 0:
                    obj["id"] = f"{orig_id}_r{k}"
                fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                n_v11 += 1

    print(
        f"[✓] Built {out_train}: v10={n_v10:,} + v11_new_real_human={n_v11:,} -> TOTAL={n_v10+n_v11:,}",
        flush=True,
    )


if __name__ == "__main__":
    main()
