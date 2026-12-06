"""Compare WER and CER changes using paired resampling of VOV4 articles."""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein


def summarize(baseline, candidate):
    articles = defaultdict(lambda: np.zeros((2, 3), dtype=int))
    old_rows = {r["id"]: r for r in baseline["rows"]}
    assert set(old_rows) == {r["id"] for r in candidate["rows"]}
    for r in candidate["rows"]:
        old = old_rows[r["id"]]
        assert old["reference"] == r["reference"]
        article = r["id"].rsplit("_", 1)[0]
        for i, tokenize in enumerate([str.split, list]):
            ref = tokenize(r["reference"])
            old_errors = Levenshtein.distance(ref, tokenize(old["hypothesis"]))
            new_errors = Levenshtein.distance(ref, tokenize(r["hypothesis"]))
            articles[article][i] += (old_errors, new_errors, len(ref))
    counts = np.stack(list(articles.values()))
    rng = np.random.default_rng(42)
    draws = counts[rng.integers(len(counts), size=(2000, len(counts)))].sum(axis=1)
    deltas = 100 * (draws[:, :, 1] - draws[:, :, 0]) / draws[:, :, 2]
    return dict(articles=len(counts), utterances=len(old_rows),
                wer=candidate["wer"], cer=candidate["cer"],
                delta_wer=candidate["wer"] - baseline["wer"],
                delta_cer=candidate["cer"] - baseline["cer"],
                delta_wer_95pct=np.percentile(deltas[:, 0], [2.5, 97.5]).tolist(),
                delta_cer_95pct=np.percentile(deltas[:, 1], [2.5, 97.5]).tolist())


if __name__ == "__main__":
    folder = Path(__file__).parent
    results = {}
    for condition in ["clean", "noise"]:
        panel = json.loads((folder / f"zipformer_{condition}_dev.json").read_bytes())
        full = json.loads((folder / f"zipformer_full_{condition}_dev.json").read_bytes())
        frozen = json.loads((folder / f"zipformer_frozen_{condition}_dev.json").read_bytes())
        for field in ["chunk_size", "left_context_frames", "seed", "dev_after_screen", "noise_sources", "snr_db"]:
            assert panel.get(field) == full.get(field) == frozen.get(field)
        baseline, *short = panel["checkpoints"]
        candidates = short + full["checkpoints"] + frozen["checkpoints"]
        assert len(candidates) == 4
        results[condition] = {"baseline": {k:baseline[k] for k in ["path","wer","cer"]}}
        for candidate in candidates:
            name = Path(candidate["path"]).parent.name
            results[condition][name] = summarize(baseline,candidate)
    results["selection"] = [arm for arm in ["False","True","full","frozen"] if all(
        results[c][arm][d] < 0 for c in ["clean","noise"] for d in ["delta_wer","delta_cer"])]
    results["scope"] = "Development screening. Known broadcast domain; speakers not established. Noise is simulated."
    (folder/"zipformer_noise_decision.json").write_text(json.dumps(results,indent=2),encoding="utf8")
