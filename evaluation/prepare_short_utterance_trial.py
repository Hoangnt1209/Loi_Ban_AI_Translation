"""Select short acoustic training cuts using the audited broadcast training pool."""
import json
import random

from zipformer_article_curriculum import OUT, article, cuts, spoken_text, write_cuts


def main():
    out = OUT / "short_utterances"
    out.mkdir(exist_ok=True)
    control = list(cuts(OUT / "easy/cuts_S.jsonl.gz"))
    shared = json.loads((OUT / "matched.json").read_bytes())["shared_cut_ids"]
    assert [c["id"] for c in control[:len(shared)]] == shared
    pool = {c["id"]: c for c in cuts(OUT / "train_probe.jsonl.gz")}
    decoded = json.loads((OUT / "probe_decode.json").read_bytes())["checkpoints"][0]["rows"]
    eligible = [r for r in decoded if spoken_text(r["reference"]) == spoken_text(r["hypothesis"])]
    random.Random(317).shuffle(eligible)
    selected = []
    articles = set()
    for row in sorted(eligible, key=lambda r: len(r["reference"].split())):
        source = article(row["id"])
        if source in articles:
            continue
        articles.add(source)
        selected.append(pool[row["id"]])
        if len(selected) == len(control) - len(shared):
            break
    combined = control[:len(shared)] + selected
    assert len({c["id"] for c in combined}) == len(control) == len(combined)
    write_cuts(out / "cuts_S.jsonl.gz", combined)
    def lengths(rows):
        return [len(r["supervisions"][0]["text"].split()) for r in rows]
    design = dict(criterion="All four clean/noisy WER/CER must improve over initialization. Short-utterance WER must improve for both clean/noisy. Secondary comparator is matched easy. Development only.",
                  ordering="Shortest exact training decodes first. Seeded tie break 317, at most one per article.",
                  shared=len(shared), changed=len(selected), selected=[r["id"] for r in selected],
                  lengths=lengths(selected), control_lengths=lengths(control[len(shared):]))
    (out / "design.json").write_text(json.dumps(design, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
