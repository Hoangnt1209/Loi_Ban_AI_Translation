"""Find short unlabelled broadcast intervals bracketed by two archived alignments."""
import json
import re
from collections import defaultdict
from pathlib import Path

from rapidfuzz import fuzz,process
from paired_diagnostic import spoken_text
from screen_archived_dialogue_train import exclusion_strings


def main():
    root=Path(__file__).resolve().parent
    data=root.parent/"vov4_crawler/data"
    audit=json.loads((root/"spelled_dates_asr_train_coverage.json").read_bytes())
    allowed={r["article"]:r for r in audit["other_local_sources"]["unaligned_source_articles"]}
    sources={str(r["id"]):r for s in (data/"articles.jsonl").read_bytes().splitlines() for r in [json.loads(s)]}
    by_article=defaultdict(list)
    for s in (data/"segments/segments.jsonl").read_bytes().splitlines():
        r=json.loads(s)
        if r["article"] in allowed and r["score"]>=.9 and r["music_ratio"]<=.05:
            by_article[r["article"]].append(r)
    held=sorted(exclusion_strings()[0]-{""})
    pattern=re.compile(r"\bhnuz\s+(?:xiêz\s+)?\d{1,2}/\d{1,2}\b",re.I)
    windows=[]
    for aid,entry in allowed.items():
        body=" ".join(" ".join(sources[aid]["paragraphs"]).split()).lower()
        aligned=[]
        for clip in by_article[aid]:
            text=" ".join(clip["text"].split()).lower().strip(" .,;:!?")
            if not text or body.count(text)!=1:
                continue
            start=body.index(text)
            aligned.append((start,start+len(text),clip))
        aligned.sort(key=lambda a:a[0])
        for left,right in zip(aligned,aligned[1:]):
            if left[1]>=right[0]:
                continue
            gap=body[left[1]:right[0]].strip(" .,;:!?")
            if not pattern.search(gap) or not 4<=len(gap.split())<=65:
                continue
            start,end=left[2]["end"],right[2]["start"]
            if not 2<=end-start<=25 or not 1.3<=len(gap.split())/(end-start)<=6:
                continue
            if process.extractOne(spoken_text(gap),held,scorer=fuzz.ratio,score_cutoff=82):
                continue
            windows.append(dict(article=aid,source=entry["url"],mp3=entry["mp3"],start=start,end=end,
                                left=left[2]["id"],right=right[2]["id"],written_gap=gap))
    output=dict(scope="Prospective acoustic review only. The date is in the printed gap; adjacent clip times do not verify what was spoken. No training label assigned.",windows=windows)
    (root/"unaligned_calendar_windows.json").write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf8")
    print(len(windows),len({r["article"] for r in windows}))


if __name__=="__main__":
    main()
