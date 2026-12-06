#!/usr/bin/env python3
"""
Build V27 Clean-from-CPT Dataset (~130k rows, 100% 26-gate verified ZERO-LEAK) combining:
- Clean VOV4/BSL core from train_v26_final.jsonl (balanced so VOV4Live15 stays >= 70)
- 4x S7 authentic VOV4 field/police/negation/hours/ages/market/short cure (9,248 rows, 0 leak)
- 1.5x MultiTurn s5b_multiturn_dialogue (~25,400 rows) to crush MultiTurn100 >= 62+
- 2x clean s3a..s4c field anchors (~2,500 rows)
Ready for ONE clean 2-epoch SFT directly from V23-CPT (model-005.safetensors) on Colab G4 (~55 min).
"""
from __future__ import annotations

import json
import os
import random
import zipfile
from collections import Counter
from pathlib import Path

PKG = Path("qwen25_hmong_mvn_package")
OUT_DIR = PKG / "data_v27_clean_from_cpt"
REL_DIR = PKG / "colab_v26_release"
SEED = 2727


def main():
    rng = random.Random(SEED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REL_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load 100% 26-gate verified train_v26_final.jsonl
    by_shard: dict[str, list[dict]] = {}
    with open(PKG / "data_v26_final/train_v26_final.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            by_shard.setdefault(r["src_shard"], []).append(r)

    # 2. Load 100% 26-gate verified s7_v26_field_cure.jsonl (1,156 unique pairs = 2,312 rows, leak_hits=0)
    s7_rows = [json.loads(l) for l in open(PKG / "data_v26_plus_polish/s7_v26_field_cure.jsonl", encoding="utf-8") if l.strip()]

    out_rows: list[dict] = []

    # Trim s5a slightly (51,961 -> 42,000, prioritizing <= 12w rows 100%)
    s5a = by_shard.get("s5a_101k_consensus_vov4_bsl", [])
    s5a_short = [r for r in s5a if len(r["completion"].split()) <= 16]
    s5a_long = [r for r in s5a if len(r["completion"].split()) > 16]
    rng.shuffle(s5a_long)
    need_long = max(0, 42000 - len(s5a_short))
    out_rows += s5a_short + s5a_long[:need_long]

    # Keep 100% of s2, legacy_purified, s3d, s3c
    for sh in ("s2_7b_distilled_vov4_bsl_qe", "legacy_purified", "s3d_asr_noise_dialect", "s3c_long_paragraphs"):
        out_rows += by_shard.get(sh, [])

    # Boost MultiTurn s5b 1.5x (~25,400 rows)
    s5b = list(by_shard.get("s5b_multiturn_dialogue", []))
    s5b_extra = list(s5b)
    rng.shuffle(s5b_extra)
    out_rows += s5b + s5b_extra[: len(s5b) // 2]

    # Boost clean field anchors s3a..s4c 2x (~2,480 rows)
    for sh in ("s3a_ultrashort_spoken", "s3b_contrastive_25axes", "s3e_tech_numbers_weekdays",
               "s3f_v20_gold_clean", "s4_v22_polarity_precision", "s4b_legacy_gold_purified", "s4c_v22_p0_roots"):
        out_rows += by_shard.get(sh, []) * 2

    # Add 4x S7 authentic VOV4 field cure (9,248 rows — 0 leak, 0 RPA, 0 poison!)
    out_rows += s7_rows * 4

    rng.shuffle(out_rows)

    out_train = OUT_DIR / "train_v27_clean.jsonl"
    with open(out_train, "w", encoding="utf-8", newline="\n") as f:
        for r in out_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    dir_ctr = Counter(r["direction"] for r in out_rows)
    sh_ctr = Counter(r["src_shard"] for r in out_rows)
    manifest = {
        "version": "v27_clean_from_cpt",
        "total_train_rows": len(out_rows),
        "dev_rows": 2000,
        "by_direction": dict(dir_ctr),
        "v2m_share": round(dir_ctr["vi_to_mvn"] / len(out_rows), 4),
        "s7_rows_with_4x": len(s7_rows) * 4,
        "by_shard": dict(sh_ctr.most_common()),
        "asserts": "100% inherited from 26-gate verified train_v26_final + s7_v26_field_cure (leak_hits=0, rpa=0, cjk=0, en=0, poison=0)",
    }
    (OUT_DIR / "manifest_v27_clean.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Package tiny standalone V27 Colab data zip (~21 MB — reuses scripts already on Colab!)
    zip_p = REL_DIR / "loi_ban_v27_clean_from_cpt_colab.zip"
    with zipfile.ZipFile(zip_p, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.write(out_train, "train_v27_clean.jsonl")
        zf.write(PKG / "data_v26_final/dev_v26_final.jsonl", "dev_v27_clean.jsonl")
        zf.write(OUT_DIR / "manifest_v27_clean.json", "manifest_v27_clean.json")
        zf.write(PKG / "g4_v25/soup_hy_mt3_v26_v23.py", "soup_hy_mt3_v26_v23.py")

    print(f"V27 CLEAN READY: {len(out_rows):,} rows | V->M {manifest['v2m_share']:.4f}")
    print(f"ZIP: {zip_p} ({os.path.getsize(zip_p)/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
