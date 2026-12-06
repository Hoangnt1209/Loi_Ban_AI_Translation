"""Compare the two Q8 training runs and check repeatability of the deployed GGUF."""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def main():
    folders=[HERE/f for f in ("sailor2_target_dropout","sailor2_parallel_archive")]
    report={}
    for mode,suffix in [("single","_slots1_dialogue"),("parallel","")]:
        paths=[d/("q8_epoch1_160"+suffix+".json") for d in folders]
        a,b=[json.loads(p.read_bytes()) for p in paths]
        assert a["models"]["current"]["sha256"]==b["models"]["current"]["sha256"]
        diffs=[]
        for r,s in zip(a["cases"],b["cases"],strict=True):
            assert all(r[k]==s[k] for k in ("id","direction","input","reference","group"))
            if r["current"]!=s["current"]:
                diffs.append(dict(id=r["id"],direction=r["direction"]))
        metrics={key:{g:r["chrf"] for g,r in trial["models"][arm]["scores"].items()}
                 for key,trial,arm in [("base_first",a,"current"),("base_second",b,"current"),("pairs279",a,"epoch1"),("pairs295",b,"epoch1")]}
        report[mode]=dict(n=len(b["cases"]),baseline_changes=len(diffs),changed=diffs,scores=metrics,
                          sha256={k:trial["models"][arm]["sha256"] for k,trial,arm in [("base",a,"current"),("pairs279",a,"epoch1"),("pairs295",b,"epoch1")]})
    assert report["single"]["sha256"]==report["parallel"]["sha256"]
    report["production"]="retain; calendar and action meaning still incorrect"
    (folders[-1]/"q8_comparison.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    for k in ("single","parallel"):
        r=report[k]
        print(k,r["baseline_changes"],r["n"],[(g,*(round(r["scores"][m][g],2) for m in ("base_second","pairs279","pairs295"))) for g in r["scores"]["base_second"] if g.startswith(("service/","daily/"))])


if __name__=="__main__":
    main()
