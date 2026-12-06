"""Compare distinct targets of identical normalized train inputs on both sides."""
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROUND = HERE / "daily_qa_round"
PACKAGE = ROOT / "qwen25_hmong_mvn_package"


def normalized(text):
    return " ".join(unicodedata.normalize("NFC", text).casefold().split())


def eligible_pairs(rows, quarantine):
    def key(row, prefix=""):
        return normalized(row[prefix + "vi"]), normalized(row[prefix + "mvn"])

    blocked = {key(row) for row in quarantine}
    accepted = []
    for row in rows:
        if key(row) in blocked:
            continue
        if "source_vi" in row and "source_mvn" in row and key(row, "source_") in blocked:
            continue
        accepted.append(row)
    return accepted


def oriented(row):
    if "prompt" in row:
        user = row["prompt"].rsplit("<|im_start|>user\n", 1)[1]
        source = user.split("\n", 1)[1].split("<|im_end|>", 1)[0]
        target = row["completion"].removesuffix("<|im_end|>")
        yield row["direction"], source, target
    else:
        yield "vi_to_mvn", row["vi"], row["mvn"]
        yield "mvn_to_vi", row["mvn"], row["vi"]


def audit(paths):
    inputs = defaultdict(dict)
    for path in paths:
        for line, raw in enumerate(path.read_bytes().splitlines(), 1):
            for direction, src, tgt in oriented(json.loads(raw)):
                inputs[direction, normalized(src)].setdefault(
                    normalized(tgt), [str(path.relative_to(ROOT)), line]
                )
    result = {}
    for direction in ("vi_to_mvn", "mvn_to_vi"):
        selected = [(s, t) for (d, s), t in inputs.items() if d == direction]
        conflicts = [
            dict(source=s, targets=t, digit_sequences_differ=len({
                tuple(re.findall(r"\d+", target)) for target in t
            }) > 1)
            for s, t in selected if len(t) > 1
        ]
        result[direction] = dict(unique_sources=len(selected), multiple_targets=len(conflicts),
                                 digit_flags=sum(r["digit_sequences_differ"] for r in conflicts),
                                 cases=conflicts)
    return result


if __name__ == "__main__":
    mixtures = {"round_dialogues": list(sorted(ROUND.glob("*train*.jsonl"))),
                "archives": [PACKAGE / "data_v3_8/train_v3_8.jsonl",
                             PACKAGE / "data_corpus_30k_service/train.jsonl"]}
    for name, paths in mixtures.items():
        result = audit(paths)
        out = ROUND / f"{name}_target_conflicts.json"
        out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf8")
        print(name, {d: (r["unique_sources"], r["multiple_targets"], r["digit_flags"])
                     for d, r in result.items()})
