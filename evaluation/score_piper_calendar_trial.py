"""Decide the paired acoustic experiment against the pre-training gate."""
import json
from pathlib import Path

from probe_spelled_dates import surfaces


def main():
    folder = Path(__file__).resolve().parent/"zipformer_article_curriculum/synthetic_calendar"
    read = lambda name: json.loads((folder/name).read_text(encoding="utf8"))
    plan = read("plan.json")
    forms = surfaces("mvn")
    metrics = {}
    checkpoints = {}
    examples = {}
    correct = {}
    for condition in ("clean","noise","diagnostic"):
        report = read(condition+".json")
        scores = {}
        ids = None
        for arm,model in zip(("parent","control","dates"),report["checkpoints"],strict=True):
            rows = model["rows"]
            by_id = {r["id"]:r["reference"] for r in rows}
            if ids is not None:
                assert ids==by_id
            ids = by_id
            checkpoints[arm] = model["path"]
            scores[arm] = {metric:model[metric] for metric in ("wer","cer")}
            if condition=="diagnostic":
                assert len(rows)==12 and all(r["reference"] in forms for r in rows)
                correct[arm] = sum(forms.get(r["hypothesis"].casefold().strip())==forms[r["reference"]] for r in rows)
                for r in rows:
                    sample = examples.setdefault(r["id"],dict(date=forms[r["reference"]],reference=r["reference"]))
                    sample[arm] = r["hypothesis"]
        metrics[condition] = dict(n=len(ids),by_arm=scores)
    real_pass = all(metrics[c]["by_arm"]["dates"][m] < metrics[c]["by_arm"]["parent"][m]
                    for c in ("clean","noise") for m in ("wer","cer"))
    date_pass = correct["dates"]>max(correct["parent"],correct["control"])
    decision = dict(gate=plan["gate"],checkpoints=checkpoints,metrics=metrics,
                    isolated_full_date_exact=correct,examples=examples,
                    real_gate_met=real_pass,synthetic_gate_met=date_pass,
                    decision="additional independent validation required" if real_pass and date_pass else "retain existing checkpoint")
    (folder/"decision.json").write_text(json.dumps(decision,ensure_ascii=False,indent=2),encoding="utf8")
    print(metrics,correct,decision["decision"])


if __name__=="__main__":
    main()
