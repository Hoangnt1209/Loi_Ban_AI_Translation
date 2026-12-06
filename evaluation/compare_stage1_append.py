"""Compare dialogue augmentation with equal-step news replay, clustered by source."""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from sacrebleu.metrics import CHRF

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def compare(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row)
    metric = CHRF()
    sufficient = []
    for group in groups.values():
        refs = [[r["reference"] for r in group]]
        sufficient.append([np.sum(metric._extract_corpus_statistics([r[k] for r in group], refs), axis=0)
                           for k in ("news", "dialogue")])
    stats = np.array(sufficient)
    def both(indices):
        return [metric._compute_score_from_stats(s.tolist()).score for s in stats[indices].sum(axis=0)]
    news, dialogue = both(np.arange(len(groups)))
    for key, observed in (("news", news), ("dialogue", dialogue)):
        direct = metric.corpus_score([r[key] for r in rows], [[r["reference"] for r in rows]]).score
        assert abs(direct - observed) < 1e-8
    rng = np.random.default_rng(42)
    deltas = []
    for _ in range(2000):
        left, right = both(rng.integers(len(groups), size=len(groups)))
        deltas.append(right - left)
    return dict(n=len(rows), groups=len(groups), news=news, dialogue=dialogue, difference=dialogue-news,
                bootstrap_percentiles_2_5_and_97_5=np.percentile(deltas, [2.5, 97.5]).tolist())


def main():
    prefix = "stage1_published_base_0.0002_append_"
    control, trial = (read(prefix + arm + ".json") for arm in ("news", "dialogue"))
    original = read("stage1_published_base_0.0002.json")["training_pair_ids"]
    assert control["training_pair_ids"][:len(original)] == trial["training_pair_ids"][:len(original)] == original
    assert len(control["training_pair_ids"]) == len(trial["training_pair_ids"]) == 157
    assert set(control["training_pair_ids"]) == set(original)
    assert len(set(trial["training_pair_ids"])) == 157
    corpus = HERE.parent / "qwen25_hmong_mvn_package/data_corpus_30k_service/pairs.jsonl"
    with corpus.open(encoding="utf8") as file:
        articles = {r["pair_id"]: r.get("ref_vov4_id") for r in map(json.loads, file)}
    cases = defaultdict(list)
    for a, b in zip(control["cases"], trial["cases"], strict=True):
        assert all(a[k] == b[k] for k in ("id", "direction", "input", "reference", "published"))
        cases["articles/" + a["direction"]].append(dict(group=articles[a["id"]], reference=a["reference"],
                                                       news=a["adapted"], dialogue=b["adapted"]))
    scenes = {r["id"]: r["scene"] for r in read("piper_scenes.json")["rows"]["vi"]}
    for r in read("stage1_append_comparison.json")["rows"]:
        name = "stage1_published_lora_0.0002_append_"
        cases["dialogues/" + r["direction"]].append(dict(group=scenes[r["id"]], reference=r["reference"],
                                                         news=r[name+"news"], dialogue=r[name+"dialogue"]))
    result = {key: compare(rows) for key, rows in cases.items()}
    (HERE / "stage1_append_summary.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
