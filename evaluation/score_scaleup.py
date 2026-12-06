"""Score the nested train-size trials on overlap-screened development panels."""
import json
from pathlib import Path

from sacrebleu.metrics import CHRF


def main():
    folder = Path(__file__).resolve().parent / "daily_qa_round"
    trial = json.loads((folder / "v37_bf16.json").read_bytes())
    screen = json.loads((folder / "v37_regression_overlap.json").read_bytes())
    groups = {r["id"]: r["group"] for r in screen["rows"] if r["clean"]}
    arms = [a for a in ("v37_base", "v37_scale1000", "v37_scale_full", "v37_scale1000_aligned") if a in trial["results"]]
    metric = CHRF()
    output = []
    for group in ("service", "daily", "validation"):
        for direction in ("vi_to_mvn", "mvn_to_vi"):
            panel = [r for r in trial["cases"] if groups.get(r["id"]) == group and r["direction"] == direction]
            assert len(panel) == len({r["id"] for r in panel}) > 0
            refs = [[r["reference"] for r in panel]]
            values = {a: metric.corpus_score([r[a] for r in panel], refs).score for a in arms}
            output.append(dict(group=group, direction=direction, n=len(panel), chrf=values))
    path = folder / "scaleup_chrf.json"
    path.write_text(json.dumps(output, indent=2), encoding="utf8")
    for row in output:
        print(row["group"], row["direction"], row["n"], {k: round(v, 2) for k,v in row["chrf"].items()})


if __name__ == "__main__":
    main()
