"""Compare both fixed-budget curricula on identical references and noise draws."""
import hashlib
import json
from pathlib import Path
from summarize_zipformer_noise import summarize


def read(path):
    return json.loads(path.read_bytes())


def main():
    here=Path(__file__).resolve().parent
    trial=here/"zipformer_article_curriculum"
    matched=read(trial/"matched.json")
    report=dict(pool=read(trial/"design.json"),replaced=len(matched["pairs"]),
                shared=len(matched["shared_cut_ids"]),conditions={})
    for condition in ("clean","noise"):
        old=read(here/f"zipformer_{condition}_dev.json")
        new=read(trial/(condition+".json"))
        for key in ("chunk_size","left_context_frames","seed","dev_after_screen","train_cuts","snr_db","noise_sources"):
            assert old.get(key)==new.get(key)
        base=old["checkpoints"][0]
        easy,hard=new["checkpoints"]
        assert Path(easy["path"]).parent.name=="easy" and Path(hard["path"]).parent.name=="hard"
        compare={}
        for name,reference,candidate in [("easy_vs_base",base,easy),("hard_vs_base",base,hard),("hard_vs_easy",easy,hard)]:
            result=summarize(reference,candidate)
            prev={r["id"]:r for r in reference["rows"]}
            result["changed_utterances"]=sum(prev[r["id"]]["hypothesis"]!=r["hypothesis"] for r in candidate["rows"])
            compare[name]=result
        report["conditions"][condition]=dict(baseline={k:base[k] for k in ("wer","cer")},comparisons=compare)
    report["eligible_for_further_validation"]=[arm for arm in ("easy","hard") if all(
        c["comparisons"][arm+"_vs_base"][key]<0 for c in report["conditions"].values() for key in ("delta_wer","delta_cer"))]
    report["training_manifest_sha256"]={arm:hashlib.sha256((trial/arm/"cuts_S.jsonl.gz").read_bytes()).hexdigest() for arm in ("easy","hard")}
    report["production"]="retained; this comparison is development only"
    (trial/"decision.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(report["eligible_for_further_validation"],[(k,v["comparisons"]["hard_vs_easy"]["delta_wer"]) for k,v in report["conditions"].items()])


if __name__=="__main__":
    main()
