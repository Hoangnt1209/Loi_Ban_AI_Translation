"""Locate historical target-side matches to calendar development generations."""
import json
from rapidfuzz import fuzz,process
from audit_train_conflicts import HERE,PACKAGE,oriented
from paired_diagnostic import spoken_text


def main():
    directory=HERE/"sailor2_token_contrasts"
    cases=json.loads((directory/"epoch1.json").read_bytes())["cases"]
    train=PACKAGE/"data_v3_3/train_v3_3.jsonl"
    targets={"mvn_to_vi":{},"vi_to_mvn":{}}
    for line,data in enumerate(train.read_bytes().splitlines(),1):
        for direction,_,t in oriented(json.loads(data)):
            targets[direction].setdefault(spoken_text(t),dict(line=line,target=t))
    out=[]
    for r in cases:
        if not r["group"].startswith("calendar/"):
            continue
        corpus=targets[r["direction"]]
        nearest={}
        for k in ("reference","project","epoch1"):
            query=spoken_text(r[k])
            value,score,_=process.extractOne(query,corpus.keys(),scorer=fuzz.ratio)
            nearest[k]=dict(**corpus[value],ratio=score,query=r[k])
        out.append(dict(id=r["id"],direction=r["direction"],neighbors=nearest))
    report=dict(scope="Diagnostic only. Lexical similarity to one historical corpus does not establish memorization or alignment quality. Development rows must never be used for training.",file=str(train.relative_to(HERE.parent)),rows=out)
    (directory/"calendar_neighbors.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf8")
    for r in out:
        print(r["direction"],[round(v["ratio"]) for v in r["neighbors"].values()])


if __name__=="__main__":
    main()
