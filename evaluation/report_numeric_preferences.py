"""Compare the paired numeric-preference run with deployment BF16 and its matched SFT control."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"sailor2_numeric_preferences"


def trace_counts(rows, output_key):
    counts={}
    for r in rows:
        expected=re.findall(r"\d+",r["reference"])
        if expected and expected==re.findall(r"\d+",r["input"]):
            group=counts.setdefault(r["direction"],dict(n=0,matching=0))
            group["n"]+=1
            group["matching"]+=int(expected==re.findall(r"\d+",r[output_key]))
    return counts


def main():
    reports={}
    ordered=None
    for label,folder,key in [("project",OUT,"project"),("control_half",ROOT/"sailor2_dated_sources","half"),
                             ("ranked_half",OUT,"half"),("control_epoch1",ROOT/"sailor2_dated_sources","epoch1"),
                             ("ranked_epoch1",OUT,"epoch1")]:
        d=json.loads((folder/(key+".json")).read_bytes())
        ids=[(r["id"],r["input"],r["reference"],r["direction"]) for r in d["cases"]]
        if ordered is None:
            ordered=ids
        assert ordered==ids
        metrics={k:v["chrf"] for k,v in d["scores"].items()}
        reports[label]=dict(chrf=metrics,dev_digit_trace=trace_counts(d["cases"],key))
        if label.startswith("ranked"):
            reports[label]["missed"]=[g for g,v in metrics.items() if g.split("/")[0] in ("daily","service")
                                      and v < reports["project"]["chrf"][g]+int(g.startswith("service/"))]
    train={}
    for label in ("project","adapter_epoch1"):
        rows=[json.loads(line) for line in (OUT/(label+"_train.jsonl")).read_bytes().splitlines()]
        train[label]=trace_counts(rows,"generated")
    summary=dict(candidates=reports,train_digit_trace=train,
                 trace_scope="Exact ordered sequences of digit strings; equivalent written-out numbers may differ, incorrect units or actors may match.",
                 decision="retain deployment" if all(reports[k]["missed"] for k in ("ranked_half","ranked_epoch1"))
                 else "audit calendar and meaning gates before Q8")
    (OUT/"decision.json").write_text(json.dumps(summary,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
