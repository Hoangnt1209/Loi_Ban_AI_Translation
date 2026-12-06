"""Report the training-tail ablation on original full-length development clips."""
import json
from pathlib import Path
from rapidfuzz.distance import Levenshtein
from summarize_zipformer_noise import summarize


def read(path):
    return json.loads(path.read_bytes())


def main():
    here=Path(__file__).resolve().parent
    out=here/"zipformer_article_curriculum"
    groups={r["id"]:r["quartile"] for r in read(out/"acoustic_distance.json")["rows"]}
    report=dict(scope="All scores use untrimmed development inputs. Distance quartiles relative to current fine-tuning examples only.",conditions={})
    for condition in ("clean","noise"):
        base=read(here/f"zipformer_{condition}_dev.json")["checkpoints"][0]
        hard=read(out/(condition+".json"))["checkpoints"][1]
        short=read(out/"short_training_tail"/(condition+".json"))["checkpoints"][0]
        quartiles={}
        for name,model in [("base",base),("full_training_tail",hard),("short_training_tail",short)]:
            assert {r["id"] for r in model["rows"]}==groups.keys()
            q=[]
            for i in range(1,5):
                rows=[r for r in model["rows"] if groups[r["id"]]==i]
                errors=sum(Levenshtein.distance(r["reference"].split(),r["hypothesis"].split()) for r in rows)
                words=sum(len(r["reference"].split()) for r in rows)
                q.append(dict(quartile=i,n=len(rows),errors=errors,words=words,wer=100*errors/words))
            quartiles[name]=q
        report["conditions"][condition]=dict(short_vs_base=summarize(base,short),short_vs_hard=summarize(hard,short),quartiles=quartiles)
    report["passes_development"]=all(c["short_vs_base"][k]<0 for c in report["conditions"].values() for k in ("delta_wer","delta_cer"))
    report["deployment"]="retain; development screening only"
    (out/"tail_decision.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(report["passes_development"],[(c, v["short_vs_base"]["wer"],v["short_vs_base"]["cer"]) for c,v in report["conditions"].items()])


if __name__=="__main__":
    main()
