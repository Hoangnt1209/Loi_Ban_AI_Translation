"""Inspect terminal edits before accepting an ASR right-padding change."""
import argparse
import json
from collections import Counter
from pathlib import Path
from rapidfuzz.distance import Levenshtein


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames",type=int,choices=(30,40),default=30)
    parser.add_argument("--waveform-silence",action="store_true")
    args=parser.parse_args()
    frames=args.frames
    suffix="" if frames==30 else str(frames)
    candidate_label=f"padding{frames}"
    root = Path(__file__).resolve().parent
    trial = root/"zipformer_article_curriculum/padding_trial"
    if args.waveform_silence:
        trial = trial.parent/"silence_features"
        candidate_label = "silence50"
        suffix = ""
    results = {}
    eligible = True
    for condition in ("clean","noise"):
        arms = {}
        outputs = []
        for label,path in (("padding50",root/f"zipformer_{condition}_dev.json"),
                           (candidate_label,trial/f"{condition}{suffix}.json")):
            arm=json.loads(path.read_bytes())["checkpoints"][0]
            rows={r["id"]:r for r in arm["rows"]}
            outputs.append(rows)
            counts=Counter()
            for r in rows.values():
                ref=r["reference"].split()
                hyp=r["hypothesis"].split()
                for edit in Levenshtein.editops(ref,hyp):
                    if edit.tag=="insert" and edit.src_pos==len(ref):
                        counts["insert"]+=1
                    if edit.tag=="delete" and edit.src_pos==len(ref)-1:
                        counts["delete"]+=1
            arms[label]=dict(n=len(rows),wer=arm["wer"],cer=arm["cer"],
                             end_insert=counts["insert"],end_delete=counts["delete"])
        a,b=outputs
        assert a.keys()==b.keys() and all(a[i]["reference"]==b[i]["reference"] for i in a)
        arms["changed_utterances"]=[dict(id=i,reference=a[i]["reference"],before=a[i]["hypothesis"],after=b[i]["hypothesis"])
                                    for i in a if a[i]["hypothesis"]!=b[i]["hypothesis"]]
        parent,candidate=(arms[k] for k in ("padding50",candidate_label))
        eligible &= all(candidate[k]<parent[k] for k in ("wer","cer"))
        eligible &= candidate["end_delete"]<=parent["end_delete"]
        results[condition]=arms
    results["eligible_by_dev_gate"]=eligible
    (trial/f"decision{suffix}.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf8")
    print({k:(results[k]["padding50"],results[k][candidate_label]) for k in ("clean","noise")},eligible)


if __name__ == "__main__":
    main()
