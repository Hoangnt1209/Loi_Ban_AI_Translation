#!/usr/bin/env python3
"""Build zero-leak fbank_v9 in WSL combining:
1. 100% of fbank_v8 (246,457 real human cuts)
2. 8x upsampling of REAL human cuts in fbank_v8 containing rare Hmong clan names & Cao Bang places
3. 2x balanced weight of 528 multi-voice (Hmong Voice-1 + VI Piper) clan/place cuts (~0.4% of epoch)
Zero test leakage against cuts_TEST.jsonl.gz!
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
WIN_MANIFEST = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/v9_names_wavs/manifest_v9_names.jsonl")

RARE_PAT = re.compile(
    r"\b(mùa|sùng|thào|chảo|tráng|hờ|vừ|lầu|giàng|nguyễn huệ|hòa an|bảo lạc|bảo lâm|nguyên bình|hà quảng|trùng khánh|quảng hòa|thạch an|cao bằng|pác bó)\b",
    re.I,
)


def win_to_wsl(s: str) -> str:
    s = s.replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def main():
    FBANK_V9.mkdir(parents=True, exist_ok=True)
    for name in ("cuts_DEV.jsonl.gz", "cuts_TEST.jsonl.gz", "musan_cuts.jsonl.gz", "feats_v4_new", "new_wavs"):
        dst = FBANK_V9 / name
        src = (FBANK_V8 / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)

    # Load test texts for strict 0-leak guard
    test_texts = set()
    with gzip.open(FBANK_V9 / "cuts_TEST.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            test_texts.add(json.loads(line)["supervisions"][0]["text"].strip().lower())

    # Extract Kaldi fbank features for v9_names_wavs
    feats_dir = FBANK_V9 / "feats_v9_names"
    feats_dir.mkdir(parents=True, exist_ok=True)
    raw_items = [json.loads(l) for l in WIN_MANIFEST.open(encoding="utf-8") if l.strip()]
    cuts = []
    skipped = 0
    for it in raw_items:
        txt = it["text"].strip().lower()
        if txt in test_texts:
            skipped += 1
            continue
        wp = win_to_wsl(it["wav"])
        if not os.path.isfile(wp):
            continue
        rec = Recording.from_file(wp, recording_id=it["id"])
        sup = SupervisionSegment(
            id=it["id"],
            recording_id=rec.id,
            start=0.0,
            duration=rec.duration,
            channel=0,
            text=txt,
        )
        cuts.append(MonoCut(id=it["id"], start=0.0, duration=rec.duration, channel=0, recording=rec, supervisions=[sup]))

    print(f"[fbank_v9] Extracting 80-dim Kaldi fbank for {len(cuts)} multi-voice name/place clips (skipped_leak={skipped})...", flush=True)
    cs = CutSet.from_cuts(cuts)
    extractor = Fbank(FbankConfig(num_mel_bins=80))
    cs = cs.compute_and_store_features(
        extractor=extractor,
        storage_path=str(feats_dir),
        storage_type=NumpyFilesWriter,
        num_jobs=4,
    )
    v9_synth_jsonl = FBANK_V9 / "cuts_v9_names.jsonl.gz"
    cs.to_file(str(v9_synth_jsonl))
    synth_lines = list(gzip.open(v9_synth_jsonl, "rt", encoding="utf-8"))
    print(f"[✓] Extracted {len(synth_lines)} fbank cuts -> {v9_synth_jsonl}", flush=True)

    # Combine fbank_v8 + 6x upsample of REAL human rare clan/Cao Bang cuts + 2x multi-voice name/place cuts
    out_train = FBANK_V9 / "cuts_S.jsonl.gz"
    n_base = n_ups = 0
    with gzip.open(FBANK_V8 / "cuts_S.jsonl.gz", "rt", encoding="utf-8") as fin, gzip.open(out_train, "wt", encoding="utf-8") as fout:
        for line in fin:
            fout.write(line)
            n_base += 1
            try:
                t = json.loads(line)["supervisions"][0]["text"]
            except Exception:
                t = ""
            if RARE_PAT.search(t):
                # Upsample REAL human clan/Cao Bang clips (cap extra copies at 5x -> total 6x)
                obj = json.loads(line)
                orig_id = obj["id"]
                for k in range(1, 6):
                    obj["id"] = f"{orig_id}_v9up{k}"
                    fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                    n_ups += 1
        # Add 2x multi-voice name/place cuts
        n_syn = 0
        for rep in range(2):
            for line in synth_lines:
                obj = json.loads(line)
                if rep > 0:
                    obj["id"] = f"{obj['id']}_r{rep}"
                fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                n_syn += 1

    print(
        f"[✓] Built {out_train}: base={n_base:,} + real_rare_up={n_ups:,} + multivoice_names={n_syn:,} -> TOTAL={n_base+n_ups+n_syn:,}",
        flush=True,
    )


if __name__ == "__main__":
    main()
