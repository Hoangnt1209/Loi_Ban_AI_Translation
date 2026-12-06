"""Compare isolated training and decoding changes on identical development cases."""
import json
import re
from collections import Counter
from pathlib import Path
from audit_training_calendar_coverage import dates


HERE=Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def date_values(s):
    values=[(d,m) for d,m,_ in dates(s)]
    values.extend((int(d),int(m)) for d,m in re.findall(r"\bngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\b",s,re.I))
    return Counter(values)


def main():
    directory=HERE/"sailor2_target_dropout"
    original=read(HERE/"sailor2_context_decoding/results.json")
    combined=read(directory/"context_decoding/results.json")
    control=read(HERE/"sailor2_archived_dialogue/epoch1.json")
    half=read(directory/"half.json")
    assert original["baseline_reproduced"]==combined["baseline_reproduced"]==len(original["cases"])
    report={}
    for label,trial,k in [("base",original,"greedy"),("base_contrast",original,"source_contrast"),
        ("training_control",control,"epoch1"),("dropout_half",half,"half"),
        ("dropout_epoch1",combined,"greedy"),("dropout_contrast",combined,"source_contrast")]:
        assert [(r["id"],r["input"],r["reference"],r["direction"]) for r in trial["cases"]]==[
            (r["id"],r["input"],r["reference"],r["direction"]) for r in original["cases"]]
        scores=trial["scores"][k] if k in trial["scores"] else trial["scores"]
        bygroup={g:v["chrf"] for g,v in scores.items()}
        eligible=[r for r in trial["cases"] if date_values(r["input"]) and date_values(r["input"])==date_values(r["reference"])]
        dates_by_direction={}
        for direction in ("vi_to_mvn","mvn_to_vi"):
            selected=[r for r in eligible if r["direction"]==direction]
            dates_by_direction[direction]=dict(n=len(selected),numeric_date_multiset_preserved=sum(date_values(r["input"])==date_values(r[k]) for r in selected))
        review=[dict(id=r["id"],group=r["group"],reference=r["reference"],prediction=r[k]) for r in trial["cases"]
                if r["group"]=="calendar/mvn_to_vi" or r["group"]=="daily/mvn_to_vi" and r["id"] in ("market-1","market-2","route-1","route-2")]
        base=report["base"]["chrf"] if label!="base" else bygroup
        misses=[g for g,v in bygroup.items() if g.startswith(("daily/","service/")) and v<base[g]+int(g.startswith("service/"))]
        report[label]=dict(chrf=bygroup,numeric_date_diagnostic=dates_by_direction,meaning_review=review,failed_score_groups=misses if label!="base" else [])
    (directory/"comparison.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf8")
    for label,r in report.items():
        print(label,{k:round(v,2) for k,v in r["chrf"].items() if k.startswith(("daily/","service/"))},r["failed_score_groups"])


if __name__=="__main__":
    main()
