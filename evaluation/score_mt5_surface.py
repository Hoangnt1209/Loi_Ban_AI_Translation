"""Score visible translations after skipping the mT5 pretraining sentinels."""
import json
import re

from sacrebleu.metrics import CHRF
from audit_train_conflicts import ROUND


def main():
    report = json.loads((ROUND/"mt5_base_trial.json").read_bytes())
    rows = report["cases"]
    options = ("before", "after", "sailor_bf16")
    info = {}
    metric = CHRF()
    for group in sorted({r["group"] for r in rows}):
        panel = [r for r in rows if r["group"] == group]
        info[group] = {}
        for key in options:
            raw = [r[key] for r in panel]
            texts = [re.sub(r"<extra_id_\d+>", "", s).strip() for s in raw] if key != "sailor_bf16" else raw
            info[group][key] = dict(n=len(panel),chrf=metric.corpus_score(texts,[[r["reference"] for r in panel]]).score,
                                    blank=sum(not s for s in texts), exact_copy=sum(s==r["input"] for s,r in zip(texts,panel)),
                                    contained_sentinel=sum(s!=t for s,t in zip(raw,texts)))
    (ROUND/"mt5_surface_scores.json").write_text(json.dumps(info,indent=2),encoding="utf8")
    for k,v in info.items():
        print(k,[round(v[x]["chrf"],2) for x in options])


if __name__ == "__main__":
    main()
