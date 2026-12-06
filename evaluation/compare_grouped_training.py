"""Export comparable BF16 development predictions for the two grouping trials."""
import csv
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    output = root / "sailor2_contiguous"
    arms = [("base", "sailor2_parallel_archive", "project"),
            ("control", "sailor2_parallel_archive", "epoch1"),
            ("articles_half", "sailor2_contiguous", "half"),
            ("articles_full", "sailor2_contiguous", "epoch1"),
            ("turns_half", "sailor2_turn_pairs", "half"),
            ("turns_full", "sailor2_turn_pairs", "epoch1")]
    translations = {}
    metrics = {}
    for label, folder, step in arms:
        result = json.loads((root/folder/(step+".json")).read_bytes())
        metrics[label] = {g: s["chrf"] for g, s in result["scores"].items()}
        for case in result["cases"]:
            key = case["id"], case["direction"], case["group"]
            row = translations.setdefault(key, {k: case[k] for k in
                                               ("id", "direction", "group", "input", "reference")})
            assert row["input"] == case["input"] and row["reference"] == case["reference"]
            assert label not in row
            row[label] = case[step]
    assert len(translations) == 200 and all(len(r) == 5 + len(arms) for r in translations.values())
    with (output / "comparison.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=next(iter(translations.values())).keys())
        writer.writeheader()
        writer.writerows(translations.values())
    (output / "bf16_scores.json").write_text(json.dumps(metrics, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
