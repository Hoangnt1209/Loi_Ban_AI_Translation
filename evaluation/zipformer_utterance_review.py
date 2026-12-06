"""Calibrate sentence-level repeat requests on real broadcast clips without lexical features."""
import hashlib
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import average_precision_score


def arrays(rows):
    scores=[];faults=[]
    for r in rows:
        # A pooled score, not a calibrated probability: word errors are dependent.
        probs=np.asarray(r["probabilities"],dtype=float)
        assert len(probs)==len(r["words"])
        scores.append(1-np.prod(1-probs) if len(probs) else 1.)
        faults.append(bool(r["deletions"] or any(r["errors"])))
    return np.array(scores),np.array(faults)


def metrics(scores,faults,threshold):
    accept=scores<threshold
    flagged=~accept
    bad=int(np.sum(accept&faults))
    return dict(n=len(faults),errors=int(faults.sum()),accepted=int(accept.sum()),
                errors_accepted=bad,coverage=float(accept.mean()),
                accepted_exact=float(1-bad/accept.sum()) if accept.any() else None,
                error_recall=float(np.mean(flagged[faults])),average_precision=average_precision_score(faults,scores))


def main():
    here=Path(__file__).resolve().parent
    path=here/"zipformer_word_confidence.json"
    groups=json.loads(path.read_bytes())["groups"]
    cal=groups["calibration"]
    cal_articles={r["article"] for r in cal}
    assert not cal_articles.intersection(r["article"] for k in ("fit","development","paired_broadcast") for r in groups[k])
    scores,faults=arrays(cal)
    # Highest coverage at or above the declared recall floor on calibration only.
    threshold=max(t for t in np.unique(scores) if np.mean(scores[faults]>=t)>=.8)
    result=dict(scope="Any transcript edit after normalization, including deletions. Does not certify preservation of entities, meaning, speaker or language variety.",
                source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),threshold=threshold,
                criterion="Both development panels must have >=80% error recall, >=90% exact among accepted, and >=50% accepted. No change to application or model.",groups={})
    for k in ("calibration","development","paired_broadcast"):
        scores,faults=arrays(groups[k])
        stats=metrics(scores,faults,threshold)
        stats["passed"]=stats["coverage"]>=.5 and (stats["accepted_exact"] or 0)>=.9 and stats["error_recall"]>=.8
        result["groups"][k]=stats
    result["eligible"]=all(result["groups"][k]["passed"] for k in ("development","paired_broadcast"))
    (here/"zipformer_utterance_review.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    print(result["groups"])


if __name__=="__main__":
    main()
