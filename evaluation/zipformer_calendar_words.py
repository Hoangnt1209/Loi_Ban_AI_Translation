"""Count edits to observed calendar and negation words in existing ASR dev decodes."""
import json
from collections import Counter
from pathlib import Path

from rapidfuzz.distance import Levenshtein

HERE = Path(__file__).resolve().parent
GROUPS = {"calendar_words": {"hnuz","hli","shông"}, "negation_word": {"tsi"}}


def main():
    report = {}
    for condition in ("clean","noise"):
        source = json.loads((HERE / f"zipformer_{condition}_dev.json").read_bytes())
        candidate = json.loads((HERE / f"zipformer_full_{condition}_dev.json").read_bytes())
        models = [source["checkpoints"][0],candidate["checkpoints"][-1]]
        refs = lambda m: {r["id"]:r["reference"] for r in m["rows"]}
        assert refs(models[0]) == refs(models[1])
        for label, model in zip(("baseline","full_epoch"),models):
            counts = {group:Counter() for group in GROUPS}
            errors = []
            for row in model["rows"]:
                ref,hyp = [row[k].casefold().split() for k in ("reference","hypothesis")]
                for group, words in GROUPS.items():
                    counts[group]["reference_tokens"] += sum(w in words for w in ref)
                for op,i,j in Levenshtein.editops(ref,hyp):
                    left = ref[i] if op != "insert" else ""
                    right = hyp[j] if op != "delete" else ""
                    for group, words in GROUPS.items():
                        if left in words or right in words:
                            counts[group][op] += 1
                            errors.append(dict(id=row["id"], group=group, op=op, source=left, hypothesis=right))
            report[f"{condition}/{label}"] = dict(checkpoint=model["path"], counts=counts,errors=errors)
    output = dict(scope="144 development utterances. Exact word forms under one minimum-edit alignment; does not score calendar values or sentence-level polarity.", groups={g:sorted(v) for g,v in GROUPS.items()},results=report)
    (HERE / "zipformer_calendar_words.json").write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf8")
    for k,v in report.items():
        print(k,v["counts"])


if __name__ == "__main__":
    main()
