"""Select from training-only exact decodes to extend coverage of the shared 516 recordings."""
import argparse
import json
from pathlib import Path
import numpy as np
from zipformer_article_curriculum import OUT,article,cuts,spoken_text,write_cuts
from zipformer_voice_distance import make_encoder


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("encoder",type=Path)
    args=parser.parse_args()
    out=OUT/"acoustic_diversity"
    out.mkdir(exist_ok=True)
    read=lambda f:json.loads((OUT/f).read_bytes())
    shared=read("matched.json")["shared_cut_ids"]
    control=list(cuts(OUT/"easy/cuts_S.jsonl.gz"))
    assert [c["id"] for c in control[:len(shared)]]==shared
    pool={c["id"]:c for c in cuts(OUT/"train_probe.jsonl.gz")}
    accepted=sorted(r["id"] for r in read("probe_decode.json")["checkpoints"][0]["rows"]
                    if spoken_text(r["reference"])==spoken_text(r["hypothesis"]))
    lengths=np.array([len(pool[k]["supervisions"][0]["text"].split()) for k in accepted])
    durations=np.array([pool[k]["duration"] for k in accepted])
    articles=np.array([article(k) for k in accepted])
    vec=make_encoder(args.encoder)
    vectors=np.stack([vec(k) for k in accepted])
    common=np.stack([vec(k) for k in shared])
    sims=(vectors@common.T).max(axis=1)
    original=sims.copy()
    eligible=np.ones(len(accepted),dtype=bool)
    selected=[]
    for target in control[len(shared):]:
        # Preserve the distribution of word counts and durations from the matched easy arm.
        length=len(target["supervisions"][0]["text"].split())
        cost=abs(lengths-length)+abs(durations-target["duration"])
        indices=np.flatnonzero(eligible)
        candidates=indices[cost[indices]<=cost[indices].min()+1.5]
        i=candidates[sims[candidates].argmin()]
        selected.append(dict(id=accepted[i],matched_control=target["id"],similarity_to_common=float(original[i]),
                             similarity_at_selection=float(sims[i]),duration_delta=float(durations[i]-target["duration"]),word_delta=int(lengths[i]-length)))
        eligible &= articles!=articles[i]
        sims=np.maximum(sims,vectors@vectors[i])
    manifest=control[:len(shared)]+[pool[x["id"]] for x in selected]
    assert len({c["id"] for c in manifest})==len(control)==580
    write_cuts(out/"cuts_S.jsonl.gz",manifest)
    control_ids=[c["id"] for c in control[len(shared):]]
    report=dict(shared=len(shared),eligible=len(accepted),selection=selected,
                mean_similarity_to_common_control=float(original[[accepted.index(k) for k in control_ids]].mean()),
                mean_similarity_to_common_selected=float(np.mean([r["similarity_to_common"] for r in selected])),
                criterion="All four clean/noisy WER/CER must decrease vs initialization; compare matched easy control and fixed prior acoustic quartiles. Development only.")
    (out/"design.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(report["eligible"],len(selected),report["mean_similarity_to_common_control"],report["mean_similarity_to_common_selected"])


if __name__=="__main__":
    main()
