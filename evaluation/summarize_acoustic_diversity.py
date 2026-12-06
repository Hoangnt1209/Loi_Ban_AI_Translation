"""Apply the declared development gate and report worst-distance quartile errors."""
from pathlib import Path
import json
from rapidfuzz.distance import Levenshtein
from summarize_zipformer_noise import summarize


def main():
    root=Path(__file__).resolve().parent
    out=root/"zipformer_article_curriculum"
    dest=out/"acoustic_diversity"
    read=lambda p:json.loads(p.read_bytes())
    far={r["id"] for r in read(out/"acoustic_distance.json")["rows"] if r["quartile"]==1}
    report={}
    for condition in ("clean","noise"):
        old=read(root/f"zipformer_{condition}_dev.json")
        control=read(out/(condition+".json"))
        candidate=read(dest/(condition+".json"))
        for key in ("chunk_size","left_context_frames","seed","dev_after_screen","snr_db","noise_sources"):
            assert old.get(key)==control.get(key)==candidate.get(key)
        base=old["checkpoints"][0]
        easy=control["checkpoints"][0]
        new=candidate["checkpoints"][0]
        q={}
        for name,m in [("base",base),("easy",easy),("diverse",new)]:
            rows=[r for r in m["rows"] if r["id"] in far]
            assert len(rows)==len(far)==36
            edits=sum(Levenshtein.distance(r["reference"].split(),r["hypothesis"].split()) for r in rows)
            words=sum(len(r["reference"].split()) for r in rows)
            q[name]=dict(n=len(rows),word_errors=edits,words=words,wer=100*edits/words)
        report[condition]=dict(base={k:base[k] for k in ("wer","cer")},vs_base=summarize(base,new),
                               vs_easy=summarize(easy,new),distant_quartile=q)
    report["eligible"]=all(report[c]["vs_base"][k]<0 for c in ("clean","noise") for k in ("delta_wer","delta_cer"))
    (dest/"decision.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(report["eligible"],[(c,report[c]["vs_base"]["wer"],report[c]["vs_base"]["cer"],report[c]["distant_quartile"]["diverse"]["wer"]) for c in ("clean","noise")])


if __name__=="__main__":
    main()
