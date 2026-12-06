"""Paired chrF intervals on the development panel, grouping lexically similar inputs."""
import argparse
import json
from pathlib import Path
import numpy as np
from rapidfuzz.fuzz import ratio
from sacrebleu.metrics import CHRF


def clusters(rows):
    parents=list(range(len(rows)))
    def root(i):
        while parents[i]!=i:
            i=parents[i]
        return i
    for i,r in enumerate(rows):
        for j in range(i):
            if any(ratio(r[k].casefold(),rows[j][k].casefold())>=82 for k in ("input","reference")):
                parents[root(i)]=root(j)
    return [[i for i in range(len(rows)) if root(i)==g] for g in sorted({root(i) for i in range(len(rows))})]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("baseline")
    p.add_argument("candidate")
    args=p.parse_args()
    rows=json.loads(args.file.read_bytes())["cases"]
    metric=CHRF()
    rng=np.random.default_rng(421)
    out={}
    for group in sorted({r["group"] for r in rows}):
        part=[r for r in rows if r["group"]==group]
        cl=clusters(part)
        draws=rng.integers(0,len(cl),size=(2000,len(cl)))
        scores=[]
        points=[]
        for arm in (args.baseline,args.candidate):
            refs=[[r["reference"] for r in part]]
            hyps=[r[arm] for r in part]
            stats=np.array(metric._extract_corpus_statistics(hyps,refs))
            by_cluster=np.stack([stats[indices].sum(axis=0) for indices in cl])
            score=lambda s:metric._compute_score_from_stats(s.tolist()).score
            points.append(score(by_cluster.sum(axis=0)))
            assert abs(points[-1]-metric.corpus_score(hyps,refs).score)<1e-8
            scores.append(np.array([score(s) for s in by_cluster[draws].sum(axis=1)]))
        out[group]=dict(n=len(part),clusters=len(cl),delta=points[1]-points[0],interval95=np.quantile(scores[1]-scores[0],[.025,.975]).tolist())
    path=args.file.with_name(args.file.stem+"_intervals.json")
    path.write_text(json.dumps(dict(scope="Approximate paired development intervals; connected groups of lexically similar cases, not field sampling or a final test.",baseline=args.baseline,candidate=args.candidate,scores=out),indent=2),encoding="utf8")


if __name__=="__main__":
    main()
