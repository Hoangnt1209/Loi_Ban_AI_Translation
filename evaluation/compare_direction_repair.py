"""Measure per-utterance paired uncertainty on the single-request development panel."""
import json
import argparse
from pathlib import Path

import numpy as np
from sacrebleu.metrics import CHRF


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",nargs="?",type=Path,default=Path(__file__).resolve().parent/"sailor2_direction_repair")
    folder=parser.parse_args().folder
    data = json.loads((folder/"single_dialogue.json").read_bytes())
    metric = CHRF()
    rng = np.random.default_rng(714)
    groups = {}
    for group in sorted(data["metrics"]["base"]):
        rows = [r for r in data["cases"] if r["group"]==group]
        refs = [[r["reference"] for r in rows]]
        draws = rng.integers(0,len(rows),size=(1000,len(rows)))
        scores = {}
        for label in ("base","control","candidate"):
            segment_stats = np.array(metric._extract_corpus_statistics([r[label] for r in rows],refs))
            def score(total):
                return metric._compute_score_from_stats(total.tolist()).score
            assert np.isclose(score(segment_stats.sum(axis=0)),data["metrics"][label][group]["chrf"])
            scores[label] = np.array([score(t) for t in segment_stats[draws].sum(axis=1)])
        groups[group] = dict(n=len(rows),delta_vs_control=data["metrics"]["candidate"][group]["chrf"]-
                             data["metrics"]["control"][group]["chrf"],
                             paired_interval=np.percentile(scores["candidate"]-scores["control"],[2.5,97.5]).tolist(),
                             changed=sum(r["control"]!=r["candidate"] for r in rows))
    report = dict(scope="Exploratory utterance bootstrap; related dialogue turns may covary. Four calendar pairs previously seen. These are development estimates.",groups=groups)
    (folder/"single_intervals.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(groups)


if __name__ == "__main__":
    main()
