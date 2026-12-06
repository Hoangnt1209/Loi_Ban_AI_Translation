"""Check whether each 160-token answer actually extends its observed 80-token counterpart."""

import csv, json
from collections import Counter
from pathlib import Path
from sacrebleu.metrics import CHRF

d = Path("evaluation/daily_qa_round")
read = lambda p: json.loads(p.read_bytes())
a, b = (read(d / f) for f in ("q8_results.json", "q8_results_160.json"))
group = read(d / "service_gate.json")["groups"]
rows = []
score = CHRF()
for model in ("current", "service"):
    assert a["models"][model]["sha256"] == b["models"][model]["sha256"]
    for short, long in zip(a["cases"], b["cases"], strict=True):
        assert all(
            short[k] == long[k]
            for k in ("id", "direction", "input", "reference", "group")
        )
        x, y = short[model], long[model]
        # A split UTF-8 character can appear as a replacement character at an old output boundary.
        if x == y:
            relation = "same"
        elif y.startswith(x.rstrip("\ufffd")) and long[model + "_tokens"] > 80:
            relation = "extends"
        else:
            relation = "different"
        rows.append(
            dict(
                model=model,
                id=short["id"],
                group=(
                    group[short["id"]]
                    if short["group"].startswith("regression")
                    else "article_validation"
                ),
                direction=short["direction"],
                reference=short["reference"],
                at_80=x,
                at_160=y,
                tokens_at_160=long[model + "_tokens"],
                stop_at_160=long[model + "_stop"],
                relation=relation,
            )
        )
with (d / "length_audit.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for model in ("current", "service"):
    panel = [r for r in rows if r["model"] == model]
    print(
        model,
        Counter(r["relation"] for r in panel),
        Counter(r["stop_at_160"] for r in panel),
        "over 80",
        sum(r["tokens_at_160"] > 80 for r in panel),
    )
    for gr in ("service", "daily", "article_validation"):
        group_rows = [r for r in panel if r["group"] == gr]
        print(
            gr,
            [
                round(
                    score.corpus_score(
                        [
                            r["at_160"]
                            for r in group_rows
                            if r["direction"] == direction
                        ],
                        [
                            [
                                r["reference"]
                                for r in group_rows
                                if r["direction"] == direction
                            ]
                        ],
                    ).score,
                    2,
                )
                for direction in ("vi_to_mvn", "mvn_to_vi")
            ],
        )
