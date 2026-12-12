#!/usr/bin/env python3
"""Build zero-leak fbank_v12_reverb_daw in WSL:
1. 100% of fbank_v11_multispeaker (295,864 cuts: V8 + V9 + V10 + 19,636 brand-new V11 real human cuts)
2. 8x weight of the 77 triple-verified REAL HUMAN Hmong Daw conversational clips (ThaiKami[0:198],
   0% overlap with Eval80 [198:278]) + 4x weight of triple-verified hf_nhatminh clips!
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
FBANK_V12 = BASE / "fbank_v12_reverb_daw"
WIN_ROOT = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
TV_MANIFEST = WIN_ROOT / "vov4_crawler/data/v11_overnight_crawl/v12_triple_verified.jsonl"
WIN_ADV80 = WIN_ROOT / "evaluation/adversarial_field_80.json"


def win_to_wsl(s: str) -> str:
    s = s.replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def norm_txt(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().strip())).strip()


def main():
    FBANK_V12.mkdir(parents=True, exist_ok=True)
    for name in ("cuts_DEV.jsonl.gz", "cuts_TEST.jsonl.gz", "musan_cuts.jsonl.gz", "feats_v4_new", "new_wavs"):
        dst = FBANK_V12 / name
        src = (FBANK_V8 / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)
    for name, parent in (("feats_v9_names", FBANK_V9), ("feats_v10_conv", FBANK_V10), ("feats_v11_multi", FBANK_V11)):
        dst = FBANK_V12 / name
        src = (parent / name).resolve()
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)

    forb: set[str] = set()
    with gzip.open(FBANK_V12 / "cuts_TEST.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            forb.add(norm_txt(json.loads(line)["supervisions"][0]["text"]))
    if WIN_ADV80.exists():
        for it in json.loads(WIN_ADV80.read_text(encoding="utf-8")):
            if it.get("src"):
                forb.add(norm_txt(it["src"]))

    feats_dir = FBANK_V12 / "feats_v12_tv"
    feats_dir.mkdir(parents=True, exist_ok=True)
    cuts = []
    weights = {}
    for line in TV_MANIFEST.open(encoding="utf-8"):
        if not line.strip():
            continue
        it = json.loads(line)
        txt = (it.get("text") or "").strip().lower()
        if not txt or norm_txt(txt) in forb:
            continue
        wp = win_to_wsl(it["wav"])
        if not os.path.isfile(wp):
            continue
        cid = f"v12tv_{it['id']}"
        rec = Recording.from_file(wp, recording_id=cid)
        sup = SupervisionSegment(id=cid, recording_id=rec.id, start=0.0, duration=rec.duration, channel=0, text=txt)
        cuts.append(MonoCut(id=cid, start=0.0, duration=rec.duration, channel=0, recording=rec, supervisions=[sup]))
        weights[cid] = 8 if it.get("source") == "thaikami_train" else 4

    print(f"[fbank_v12] Extracting fbank for {len(cuts)} triple-verified real Hmong Daw clips...", flush=True)
    cs = CutSet.from_cuts(cuts)
    cs = cs.compute_and_store_features(
        extractor=Fbank(FbankConfig(num_mel_bins=80)),
        storage_path=str(feats_dir),
        storage_type=NumpyFilesWriter,
        num_jobs=4,
    )
    tv_jsonl = FBANK_V12 / "cuts_v12_tv.jsonl.gz"
    cs.to_file(str(tv_jsonl))
    tv_lines = list(gzip.open(tv_jsonl, "rt", encoding="utf-8"))

    out_train = FBANK_V12 / "cuts_S.jsonl.gz"
    n_v11 = n_tv = 0
    with gzip.open(out_train, "wt", encoding="utf-8") as fout:
        with gzip.open(FBANK_V11 / "cuts_S.jsonl.gz", "rt", encoding="utf-8") as fin:
            for line in fin:
                fout.write(line)
                n_v11 += 1
        for line in tv_lines:
            obj = json.loads(line)
            oid = obj["id"]
            for k in range(weights.get(oid, 4)):
                if k > 0:
                    obj["id"] = f"{oid}_r{k}"
                fout.write(json.dumps(obj, ensure_ascii=False) + "\n")
                n_tv += 1
    print(f"[✓] Built {out_train}: v11={n_v11:,} + v12_tv_daw={n_tv:,} -> TOTAL={n_v11+n_tv:,}", flush=True)


if __name__ == "__main__":
    main()
