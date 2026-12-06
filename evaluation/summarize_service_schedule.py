"""Compare the four fixed BF16 checkpoints against their matched baseline."""
import json
from pathlib import Path
from statistics import median

from sacrebleu.metrics import CHRF


def main():
    root = Path(__file__).resolve().parent
    folder = root / "sailor2_service_preferences_schedule"
    earlier = root / "sailor2_service_preferences"
    read = lambda path: json.loads(path.read_bytes())
    baseline = read(folder / "project.json")
    criteria = read(folder / "manifest.json")
    summary = {"scope": criteria["scope"], "gate": criteria["gate"],
               "calendar_gate": criteria["extra_gate"], "checkpoints": {}}
    for key in ["project", *criteria["checkpoints"]]:
        result = read(folder / f"{key}.json")
        assert [(r["id"], r["direction"], r["input"], r["reference"]) for r in result["cases"]] == [
            (r["id"], r["direction"], r["input"], r["reference"]) for r in baseline["cases"]]
        metric = {group: v["chrf"] for group, v in result["scores"].items()}
        below = [group for group, score in metric.items()
                 if group.split("/")[0] in {"service", "daily"}
                 and score < baseline["scores"][group]["chrf"] + int(group.startswith("service/"))]
        if key == "project":
            ranking = read(earlier / "score_transfer.json")["installed_bf16"]["metrics"]
        else:
            ranks = read(folder / f"rank_{key}.json")
            ranking = {}
            for group, label in [("train", "reviewed_train"), ("dev", "service_dev")]:
                margins = [a - b for r in ranks if r["group"] == group for a, b in [r["scores"]]]
                ranking[label] = dict(total=len(margins), reference_preferred=sum(x > 0 for x in margins),
                                      median_logprob_gap=median(margins))
        summary["checkpoints"][key] = dict(chrf=metric, preference=ranking,
                                            failed_metric_groups=below if key != "project" else [])
    summary["calendar_outputs"] = [
        {k: r[k] for k in ("id", "direction", "input", "reference", "project", *criteria["checkpoints"])}
        for r in result["cases"] if r["group"].startswith("calendar/")]
    before, after = [[json.loads(line) for line in p.read_bytes().splitlines()] for p in
                     [earlier / "train_outputs.jsonl", folder / "adapter_epoch4_train_outputs.jsonl"]]
    assert [(r["pair_id"], r["reference"], r["mvn"]) for r in before] == [
        (r["pair_id"], r["reference"], r["mvn"]) for r in after]
    refs = [[r["reference"] for r in before]]
    summary["train_generation_mvn_to_vi"] = dict(n=len(before), **{
        key: CHRF().corpus_score([r["generated"] for r in rows], refs).score
        for key, rows in [("project", before), ("epoch4", after)]})
    all_failed = all(summary["checkpoints"][key]["failed_metric_groups"] for key in criteria["checkpoints"])
    summary["decision"] = ("Keep deployment. Every candidate failed a required development metric."
                           if all_failed else "Review all meaning gates before any Q8 comparison.")
    (folder / "decision.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
