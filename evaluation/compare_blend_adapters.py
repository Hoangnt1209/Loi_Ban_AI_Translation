"""Summarize BF16 development scores for matched attention-adapter trials."""
import json
import math
from pathlib import Path

from sacrebleu.metrics import CHRF
from safetensors import safe_open


def main():
    folder = Path(__file__).resolve().parent / "daily_qa_round"
    data = json.loads((folder / "results.json").read_bytes())
    mask = {r["id"]: r for r in json.loads((folder / "v37_regression_overlap.json").read_bytes())["rows"]}
    arms = ("blend_scale1000", "blend_key1000")
    experiment = {}
    for arm in arms:
        adapter = folder / ("adapter_" + arm)
        with safe_open(adapter / "adapter_model.safetensors", framework="pt") as weights:
            params = sum(math.prod(weights.get_slice(k).get_shape()) for k in weights.keys())
        experiment[arm] = dict(parameters=params, direction_counts=data["results"][arm]["direction_counts"],
                               targets=json.loads((adapter / "adapter_config.json").read_bytes())["target_modules"])
    assert experiment[arms[0]]["parameters"] == experiment[arms[1]]["parameters"]
    assert experiment[arms[0]]["direction_counts"] == experiment[arms[1]]["direction_counts"]
    metric = CHRF()
    scores = []
    for group in ("daily", "service", "validation"):
        for direction in ("vi_to_mvn", "mvn_to_vi"):
            rows = [r for r in data["cases"] if r["direction"] == direction and mask[r["id"]]["clean"]
                    and mask[r["id"]]["group"] == group]
            values = {k: metric.corpus_score([r[k] for r in rows], [[r["reference"] for r in rows]]).score
                      for k in ("base", *arms)}
            scores.append(dict(group=group, direction=direction, n=len(rows), **values))
    path = folder / "blend_attention_targets.json"
    path.write_text(json.dumps(dict(experiment=experiment, scores=scores), indent=2), encoding="utf8")
    print(path.read_text(encoding="utf8"))


if __name__ == "__main__":
    main()
