"""Build an article-traced training pool and matched hard/easy acoustic curricula."""
import argparse
import gzip
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from rapidfuzz import fuzz,process
from rapidfuzz.distance import Levenshtein
from paired_diagnostic import DATA,ROOT,spoken_text

HERE=Path(__file__).resolve().parent
OUT=HERE/"zipformer_article_curriculum"


def cuts(file):
    with gzip.open(file,"rt",encoding="utf8") as f:
        yield from map(json.loads,f)


def write_cuts(file,items):
    with gzip.open(file,"wt",encoding="utf8") as f:
        for r in items:
            f.write(json.dumps(r,ensure_ascii=False)+"\n")


def save(file,obj):
    (OUT/file).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf8")


def article(uid):
    return uid.removeprefix("e1999_").rsplit("_",1)[0]


def prepare(work):
    rng=random.Random(917)
    seed=work/"exp_piper_e1999_nov29/real_control/fbank"
    held_ids=set()
    held_text=set()
    for folder in (work/"fbank_v2",seed):
        for part in (("DEV","TEST") if folder!=seed else ("DEV",)):
            for r in cuts(folder/f"cuts_{part}.jsonl.gz"):
                held_ids.add(article(r["id"]))
                held_text.add(spoken_text(r["supervisions"][0]["text"]))
    for r in json.loads((HERE/"no_hotwords_broadcast.json").read_bytes())["rows"]["VOV4"]:
        held_ids.add(article(r["id"]))
        held_text.add(spoken_text(r["transcript"]))
    split=json.loads((ROOT/"qwen25_hmong_mvn_package/sailor2_balanced_2k/vov4_article_holdout.json").read_bytes())
    held_ids.update("vov4_"+str(i) for k in ("dev","test") for i in split[k]["article_ids"])
    base=list(cuts(seed/"cuts_S.jsonl.gz"))
    held_ids.update(article(r["id"]) for r in base)
    prior=sorted(held_text|{spoken_text(r["supervisions"][0]["text"]) for r in base})
    rows=[r for r in cuts(work/"fbank_v2/cuts_S.jsonl.gz") if r["id"].startswith("vov4_") and article(r["id"]) not in held_ids]
    segments={r["id"]:r for r in map(json.loads,(DATA/"segments/segments.jsonl").read_bytes().splitlines())}
    articles={str(r["id"]):r for r in map(json.loads,(DATA/"articles.jsonl").read_bytes().splitlines())}
    rng.shuffle(rows)
    kept=[];meta={};counts=Counter()
    for r in rows:
        uid=r["id"];s=segments.get(uid)
        if not s or s["score"]<1 or s["music_ratio"]!=0 or counts[s["article"]]>=3:
            continue
        text=spoken_text(r["supervisions"][0]["text"])
        if not 8<=len(text.split())<=30 or text!=spoken_text(s["text"]):
            continue
        rec=articles.get(s["article"],{})
        idx=next((i for i,p in enumerate(rec.get("paragraphs",[])) if " "+text+" " in " "+spoken_text(p)+" "),None)
        if idx is None or process.extractOne(text,prior,scorer=fuzz.ratio,score_cutoff=87):
            continue
        counts[s["article"]]+=1
        prior.append(text);kept.append(r)
        meta[uid]=dict(article=s["article"],url=rec["url"],paragraph=idx,start=s["start"],end=s["end"],alignment=s["score"],transcript=r["supervisions"][0]["text"])
        if len(kept)==900:
            break
    write_cuts(OUT/"train_probe.jsonl.gz",kept)
    save("sources.json",meta)
    save("design.json",dict(seed=917,pool=len(kept),articles=len(counts),criterion="Promote only if WER and CER both improve over initialization on clean and 10 dB noise; evaluate ASR independently of translator. Compare matched control; no final test decoding.",hard="One internal edit with first and last two words exact. At most one hard example per article. Pair with exact decode of similar length.",limitations="Published script and automatic alignment, no new human transcript. Speaker independence unverified."))
    print(len(kept),len(counts))


def select(work):
    rng=random.Random(918)
    pool={r["id"]:r for r in cuts(OUT/"train_probe.jsonl.gz")}
    results=json.loads((OUT/"probe_decode.json").read_bytes())["checkpoints"][0]["rows"]
    assert set(pool)=={r["id"] for r in results}
    hard=[];easy=[]
    for r in sorted(results,key=lambda r:r["id"]):
        a,b=(spoken_text(r[k]).split() for k in ("reference","hypothesis"))
        if a==b:
            easy.append(r)
        elif a[:2]==b[:2] and a[-2:]==b[-2:] and Levenshtein.distance(a,b)==1:
            hard.append(r)
    rng.shuffle(hard)
    matched=[];used=set()
    for h in hard:
        if article(h["id"]) in used:
            continue
        def dist(e):
            return (abs(len(e["reference"].split())-len(h["reference"].split())),abs(pool[e["id"]]["duration"]-pool[h["id"]]["duration"]))
        candidates=[e for e in easy if article(e["id"]) not in used and article(e["id"])!=article(h["id"])]
        if not candidates:
            break
        e=min(candidates,key=dist)
        used.update((article(h["id"]),article(e["id"])))
        matched.append(dict(hard=h,easy=e))
        if len(matched)==64:break
    assert matched
    base=list(cuts(work/"exp_piper_e1999_nov29/real_control/fbank/cuts_S.jsonl.gz"))
    rng.shuffle(base)
    for key in ("hard","easy"):
        common=base[len(matched):]
        mix=common+[pool[p[key]["id"]] for p in matched]
        assert len({r["id"] for r in mix})==len(base)==580
        folder=OUT/key
        folder.mkdir(exist_ok=True)
        write_cuts(folder/"cuts_S.jsonl.gz",mix)
    save("matched.json",dict(pairs=matched,shared_cut_ids=[r["id"] for r in common],eligible_hard=len(hard),eligible_easy=len(easy)))
    print(len(matched),"matched pairs")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["prepare","select"])
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    (prepare if args.mode=="prepare" else select)(args.work)
