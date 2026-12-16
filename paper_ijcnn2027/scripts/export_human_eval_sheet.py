#!/usr/bin/env python3
"""Export Blind Randomized Human Evaluation Sheet (80 items) for Native Hmong Raters (IJCNN 2027).

Creates:
  - `paper_ijcnn2027/human_eval_sheet_80.csv` (blind A/B outputs, randomized per row)
  - `paper_ijcnn2027/results/human_eval_blind_key.json` (reveals which system is A vs B per row)
Scoring rubric columns: Adequacy (1-5), Fluency (1-5), MVN 206-CP Orthographic Compliance (0/1),
Preference (A / B / Tie), and Notes.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
SAMPLES_JSON = ROOT / "paper_ijcnn2027/results/e3_e4_qualitative_samples.json"
OUT_CSV = ROOT / "paper_ijcnn2027/human_eval_sheet_80.csv"
OUT_KEY = ROOT / "paper_ijcnn2027/results/human_eval_blind_key.json"


def main():
    data = json.loads(SAMPLES_JSON.read_text(encoding="utf-8"))
    e3 = data["E3_symmetric_kd"]
    e4 = data["E4_asymmetric_ours"]
    rng = random.Random(2027)

    rows = []
    key = []
    item_id = 0
    for split, direction in [("v2m_40", "VI->MVN"), ("rpa_40", "RPA->VI")]:
        for r3, r4 in zip(e3[split], e4[split]):
            item_id += 1
            flip = rng.random() < 0.5
            sys_a, out_a = ("E4_asymmetric_ours", r4["hyp"]) if flip else ("E3_symmetric_kd", r3["hyp"])
            sys_b, out_b = ("E3_symmetric_kd", r3["hyp"]) if flip else ("E4_asymmetric_ours", r4["hyp"])
            rows.append({
                "item_id": f"HE_{item_id:02d}",
                "direction": direction,
                "source_text": r4["src"],
                "reference_text": r4["ref"],
                "system_A": out_a,
                "system_B": out_b,
                "A_adequacy_1_5": "",
                "A_fluency_1_5": "",
                "A_mvn_compliant_0_1": "",
                "B_adequacy_1_5": "",
                "B_fluency_1_5": "",
                "B_mvn_compliant_0_1": "",
                "preference_A_B_Tie": "",
                "rater_notes": "",
            })
            key.append({
                "item_id": f"HE_{item_id:02d}",
                "direction": direction,
                "system_A": sys_a,
                "system_B": sys_b,
            })

    rng.shuffle(rows)
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    OUT_KEY.write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[✓] Exported {len(rows)} blind human-eval items -> {OUT_CSV}")
    print(f"[✓] Saved blind key -> {OUT_KEY}")


if __name__ == "__main__":
    main()
