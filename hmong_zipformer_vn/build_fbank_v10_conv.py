#!/usr/bin/env python3
"""Build zero-leak fbank_v10_conv in WSL combining:
1. 100% of fbank_v9 (251,118 cuts: fbank_v8 + 6x real rare clan/Cao Bang + 2x V9 names)
2. 4x upsampling of REAL human conversational & short (<=5w) cuts from fbank_v8
   (nhoz jong, cox/côx, uô tsâus, luz bê, qơư tưs, tsik pâuz, muk jông, tâu lơưv)
3. 2x weight of v10_conv multi-pitch/varied-lead-silence conversational opening clips (~0.8% of epoch)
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
WIN_ROOT = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
WIN_MANIFEST = WIN_ROOT / "hmong_zipformer_vn/v10_conv_wavs/manifest_v10_conv.jsonl"
WIN_ADV80 = WIN_ROOT / "evaluation/adversarial_field_80.json"

CONV_PAT = re.compile(
    r"\b(nhoz jông|côx|cox|uô tsâus|uô tsâuk|luz bê|qơư tưs|tsik pâuz|muk jông|tâu lơưv|tos mê)\b",
    re.I,
)


def win_to_wsl(s: str) -> str:
    s = s.replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def norm_txt(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().strip())).strip()


def main():
    FBANK_V10.mkdir(parents=True, exist_ok=True)
    for name in ("cuts_DEV.jsonl.gz", "cuts_TEST.jsonl.gz", "musan_cuts.jsonl.gz", "feats_v4_new", "new_wavs"):
        dst = FBANK_V10 / name
        src = (FBANK_V8 / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)
    # Symlink V9 feats so cuts_S from V9 resolve cleanly
    v9_feats = FBANK_V10 / "feats_v9_names"
    if v9_feats.exists() or v9_feats.is_symlink():
        v9_feats.unlink()
    v9_feats.symlink_to((FBANK_V9 / "feats_v9_names").resolve())

    # Strict 0-leak forbidden set: cuts_TEST + adversarial_field_80
    forb: set[str] = set()
    with gzip.open(FBANK_V10 / "cuts_TEST.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            forb.add(norm_txt(json.loads(line)["supervisions"][0]["text"]))
    if WIN_ADV80.exists():
        for it in json.loads(WIN_ADV80.read_text(encoding="utf-8")):
            if it.get("src"):
                forb.add(norm_txt(it["src"]))

    # Extract 80-dim Kaldi fbank features for v10_conv_wavs
    feats_dir = FBANK_V10 / "feats_v10_conv"
    feats_dir.mkdir(parents=True, exist_ok=True)
    raw_items = [json.loads(l) for l in WIN_MANIFEST.open(encoding="utf-8") if l.strip()]
    cuts = []
    skipped = 0
    for it in raw_items:
        txt = it["text"].strip().lower()
        if norm_txt(txt) in forb:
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

    print(f"[fbank_v10] Extracting 80-dim Kaldi fbank for {len(cuts)} conversational clips (skipped_leak={skipped})...", flush=True)
    cs = CutSet.from_cuts(cuts)
    extractor = Fbank(FbankConfig(num_mel_bins=80))
    cs = cs.compute_and_store_features(
        extractor=extractor,
        storage_path=str(feats_dir),
        storage_type=NumpyFilesWriter,
        num_jobs=4,
    )
    v10_synth_jsonl = FBANK_V10 / "cuts_v10_conv.jsonl.gz"
    cs.to_file(str(v10_synth_jsonl))
    synth_lines = list(gzip.open(v10_synth_jsonl, "rt", encoding="utf-8"))
    print(f"[✓] Extracted {len(synth_lines)} fbank cuts -> {v10_synth_jsonl}", flush=True)

    # Combine: 100% fbank_v9 + 3x extra real short/conversational cuts from fbank_v8 + 2x v10_conv synth
    out_train = FBANK_V10 / "cuts_S.jsonl.gz"
    n_v9 = n_real_conv = n_syn = 0
    with gzip.open(out_train, "wt", encoding="utf-8") as fout:
        with gzip.open(FBANK_V9 / "cuts_S.jsonl.gz", "rt", encoding="utf-8") as fin:
            for line in fin:
                fout.write(line)
                n_v9 += 1

        # Upsample REAL human short (<=5w) & conversational cuts from fbank_v8 (3 extra copies, capped)
        with gzip.open(FBANK_V8 / "cuts_S.jsonl.gz", "rt", encoding="utf-8") as fin8:
            for line in fin8:
                obj = json.loads(line)
                t = (obj.get("supervisions") or [{}])[0].get("text", "").strip()
                if not t:
                    continue
                wc = len(t.split())
                if wc <= 5 or CONV_PAT.search(t):
                    orig_id = obj["id"]
                    reps = 4 if (wc <= 4 or "nhoz jông" in t.lower() or "luz bê" in t.lower()) else 2
                    for k in range(1, reps + 1):
                        obj["id"] = f"{orig_id}_v10c{k}"
                        fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                        n_real_conv += 1

        # Add 2x multi-pitch v10_conv clips
        for rep in range(2):
            for line in synth_lines:
                obj = json.loads(line)
                if rep > 0:
                    obj["id"] = f"{obj['id']}_r{rep}"
                fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                n_syn += 1

    print(
        f"[✓] Built {out_train}: v9={n_v9:,} + real_conv_up={n_real_conv:,} + v10_conv_synth={n_syn:,} -> TOTAL={n_v9+n_real_conv+n_syn:,}",
        flush=True,
    )


if __name__ == "__main__":
    main()
