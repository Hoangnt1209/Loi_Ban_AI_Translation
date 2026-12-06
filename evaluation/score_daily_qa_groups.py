import json, csv
from pathlib import Path
from sacrebleu.metrics import CHRF

D = Path("evaluation/daily_qa_round")


def read(p):
    return json.loads(p.read_bytes())


run = read(D / "results.json")
mapping = read(D / "service_gate.json")["groups"]
examples = [r for r in run["cases"] if r["group"].startswith("regression/")]
q8 = {
    (r["direction"], r["id"]): r["q8"]
    for r in read(D.parent / "daily_translation_48/results.json")["rows"]
}
for r in examples:
    r["archived_q8"] = q8[r["direction"], r["id"]]
models = ["archived_q8", "round48", *run["results"]]
if (D / "q8_results.json").exists():
    quantized = read(D / "q8_results.json")
    panel = {
        (r["direction"], r["id"]): r
        for r in quantized["cases"]
        if r["group"].startswith("regression/")
    }
    for name in quantized["models"]:
        label = name + "_q8_matched"
        for r in examples:
            match = panel[r["direction"], r["id"]]
            assert (match["input"], match["reference"]) == (r["input"], r["reference"])
            r[label] = match[name]
        models.append(label)
metric = CHRF()
summary = []
for name in models:
    for g in ("service", "daily"):
        for direction in ("vi_to_mvn", "mvn_to_vi"):
            rows = [
                r
                for r in examples
                if mapping[r["id"]] == g and r["direction"] == direction
            ]
            summary.append(
                dict(
                    model=name,
                    group=g,
                    direction=direction,
                    n=len(rows),
                    chrf=round(
                        metric.corpus_score(
                            [r[name] for r in rows], [[r["reference"] for r in rows]]
                        ).score,
                        3,
                    ),
                )
            )
with (D / "group_scores.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=list(summary[0]))
    w.writeheader()
    w.writerows(summary)
for arm in models:
    print(arm, [(x["n"], x["chrf"]) for x in summary if x["model"] == arm])
