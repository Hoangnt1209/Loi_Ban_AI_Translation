"""Shorten matched training cuts only, pointing to the original stored features."""
import gzip
import json
from pathlib import Path
from zipformer_article_curriculum import DATA,OUT,cuts,save,spoken_text,write_cuts


def main():
    originals={r["id"]:r for r in map(json.loads,(DATA/"segments/segments.jsonl").read_bytes().splitlines())}
    data=list(cuts(OUT/"hard/cuts_S.jsonl.gz"))
    changed=0
    for cut in data:
        src=originals.get(cut["id"])
        if not src:
            continue
        sup,=cut["supervisions"]
        # VOV4 training WAVs are independent cropped recordings beginning at zero.
        assert cut["start"]==sup["start"]==0 and cut["duration"]==sup["duration"]
        if abs(cut["duration"]-src["duration"])>.03 or spoken_text(sup["text"])!=spoken_text(src["text"]):
            continue
        assert cut["duration"]>1
        cut["duration"]=round(cut["duration"]-.28,8)
        sup["duration"]=cut["duration"]
        changed+=1
    folder=OUT/"short_training_tail"
    folder.mkdir(exist_ok=True)
    write_cuts(folder/"cuts_S.jsonl.gz",data)
    save("tail_trial_design.json",dict(control="hard",n=len(data),changed=changed,removed_seconds=.28,
        feature_storage="Same full features on disk. Lhotse reads the shorter interval.",criterion="Measure unchanged original dev audio with and without noise. All four WER/CER values must improve over initialization before considering further evaluation."))
    print(changed,"of",len(data))


if __name__=="__main__":
    main()
