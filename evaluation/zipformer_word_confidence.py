"""Fit a word-error probability from Zipformer scores without lexical features."""
import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from rapidfuzz import fuzz, process
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.preprocessing import StandardScaler
from paired_diagnostic import ROOT, DATA, ASSETS, Levenshtein, beam_recognizer, file_sha256, read, spoken_text

HERE=Path(__file__).resolve().parent


def inspect(recognizer, row):
    path=DATA/"segments/wav16"/(row["id"]+".wav")
    pcm,sr=sf.read(path,dtype="float32")
    assert sr==16000 and pcm.ndim==1
    stream=recognizer.create_stream()
    stream.accept_waveform(sr,pcm)
    stream.accept_waveform(sr,np.zeros(8000,dtype=np.float32))
    stream.input_finished()
    while recognizer.is_ready(stream):
        recognizer.decode_stream(stream)
    result=recognizer.get_result_all(stream)
    words=[]
    for token,score in zip(result.tokens,result.ys_probs,strict=True):
        if not words or token.startswith(" "):
            words.append(["",[]])
        words[-1][0]+=token.strip()
        words[-1][1].append(float(score))
    aligned=[(s,probs) for w,probs in words for s in spoken_text(w).split()]
    text=[s for s,_ in aligned]
    assert text==spoken_text(result.text).split()
    changes=Levenshtein.editops(spoken_text(row["text"]).split(),text)
    wrong={op.dest_pos for op in changes if op.tag!="delete"}
    features=[[min(v),np.mean(v),len(v),np.mean(aligned[max(0,i-1)][1]),np.mean(aligned[min(len(text)-1,i+1)][1])]
              for i,(_,v) in enumerate(aligned)]
    return dict(id=row["id"],article=row["id"].split("_")[1],reference=row["text"],hypothesis=result.text.strip(),
                words=text,features=features,errors=[int(i in wrong) for i in range(len(text))],
                deletions=sum(op.tag=="delete" for op in changes),audio_sha256=file_sha256(path))


def main():
    base=ROOT/"hmong_zipformer_vn"
    dev=read(HERE/"zipformer_clean_dev.json")["checkpoints"][0]["rows"]
    broadcast=read(HERE/"no_hotwords_broadcast.json")["rows"]["VOV4"]
    panels={"development":[dict(id=r["id"],text=r["reference"]) for r in dev],
            "paired_broadcast":[dict(id=r["id"],text=r["transcript"]) for r in broadcast]}
    held=[r for group in panels.values() for r in group]
    articles={r["id"].split("_")[1] for r in held}
    avoids=[spoken_text(r["text"]) for r in held]
    by_article=defaultdict(list)
    for line in (base/"dataset/manifests_v2.jsonl").read_bytes().splitlines():
        r=json.loads(line)
        # All in_v1_article entries are assigned to train by prepare_asr_data_v2.split_article_disjoint.
        if r["in_v1_article"] and r["id"].startswith("vov4_") and r["id"].split("_")[1] not in articles:
            by_article[r["article"]].append(r)
    rng=random.Random(42)
    ids=sorted(by_article)
    rng.shuffle(ids)
    boundary=int(len(ids)*.75)
    for label,subset,limit in (("fit",ids[:boundary],320),("calibration",ids[boundary:],110)):
        pool=[r for a in subset for r in rng.sample(by_article[a],min(4,len(by_article[a])))]
        rng.shuffle(pool)
        kept=[]
        for r in pool:
            text=spoken_text(r["text"])
            if not process.extractOne(text,avoids,scorer=fuzz.ratio,score_cutoff=87):
                kept.append(r)
                avoids.append(text)
                if len(kept)==limit:
                    break
        panels[label]=kept
    rec=beam_recognizer(base/"onnx_release_v2","",ASSETS/"zipformer/bpe.vocab")
    groups={k:[inspect(rec,r) for r in v] for k,v in panels.items()}
    def arrays(rows):
        return np.array([f for r in rows for f in r["features"]]),np.array([e for r in rows for e in r["errors"]])
    x,y=arrays(groups["fit"])
    scaler=StandardScaler().fit(x)
    model=LogisticRegression(max_iter=300).fit(scaler.transform(x),y)
    x,y=arrays(groups["calibration"])
    prob=model.predict_proba(scaler.transform(x))[:,1]
    thresholds=np.unique(prob)
    # Maximize recall subject to 80% precision, at least 10 flags; if infeasible use best F1 only as diagnostic.
    def counts(y,p,t):
        flags=p>=t
        tp=int(y[flags].sum())
        return dict(flagged=int(flags.sum()),tp=tp,precision=tp/max(1,flags.sum()),recall=tp/max(1,y.sum()),
                    false_positive_rate=int(flags.sum()-tp)/max(1,(1-y).sum()))
    cuts=[(float(t),counts(y,prob,t)) for t in thresholds]
    eligible=[(t,c) for t,c in cuts if c["precision"]>=.8 and c["flagged"]>=10]
    if eligible:
        threshold=max(eligible,key=lambda item:(item[1]["recall"],item[1]["precision"]))[0]
    else:
        threshold=max(cuts,key=lambda item:2*item[1]["tp"]/(item[1]["flagged"]+y.sum()))[0]
    summary={}
    for k,rows in groups.items():
        x,y=arrays(rows)
        p=model.predict_proba(scaler.transform(x))[:,1]
        summary[k]=dict(clips=len(rows),articles=len({r["article"] for r in rows}),words=len(y),errors=int(y.sum()),
                        deletions=sum(r["deletions"] for r in rows),average_precision=average_precision_score(y,p),
                        **counts(y,p,threshold))
        for r in rows:
            values=r.pop("features")
            r["probabilities"]=model.predict_proba(scaler.transform(values))[:,1].tolist() if values else []
    passed=bool(eligible) and all(summary[k]["precision"]>=.8 and summary[k]["recall"]>=.6 and summary[k]["false_positive_rate"]<=.1
                                for k in ("development","paired_broadcast"))
    report=dict(scope="No-hotword INT8 diagnostic on real publisher speech. Word alignment is approximate; deleted words have no emitted token. Historical acoustic training exposure possible in paired broadcast. No speaker-disjoint claim.",
                gate="On both evaluation panels precision >= .80, recall >= .60, false-positive rate <= .10.",
                calibration_feasible=bool(eligible),threshold=threshold,passed=passed,summary=summary,groups=groups)
    (HERE/"zipformer_word_confidence.json").write_text(json.dumps(report,ensure_ascii=False),encoding="utf8")
    print(summary,flush=True)

if __name__=="__main__":
    main()
