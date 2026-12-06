"""Compare short-utterance specialization with initialization and the easy control."""
import json
from pathlib import Path

from rapidfuzz.distance import Levenshtein


def read(path):
    return json.loads(path.read_bytes())


def scores(rows):
    word_edits = char_edits = words = chars = 0
    for row in rows:
        ref, hyp = (row[key].split() for key in ("reference", "hypothesis"))
        word_edits += Levenshtein.distance(ref, hyp)
        word_chars, hyp_chars = row["reference"], row["hypothesis"]
        char_edits += Levenshtein.distance(word_chars, hyp_chars)
        words += len(ref)
        chars += len(word_chars)
    return dict(n=len(rows), wer=100*word_edits/words, cer=100*char_edits/chars)


def main():
    evaluation = Path(__file__).resolve().parent
    experiments = evaluation / "zipformer_article_curriculum"
    trial = experiments / "short_utterances"
    report = {}
    eligible = True
    for condition in ("clean", "noise"):
        filename = condition + ".json"
        paths = [evaluation / ("zipformer_" + condition + "_dev.json"),
                 experiments / filename, trial / filename]
        arms = [read(path)["checkpoints"][0] for path in paths]
        def references(arm):
            return {r["id"]: r["reference"] for r in arm["rows"]}
        assert references(arms[0]) == references(arms[1]) == references(arms[2])
        result = {}
        for label, arm in zip(("base", "easy", "short"), arms):
            result[label] = dict(all={k: arm[k] for k in ("wer", "cer")},
                                 short=scores([r for r in arm["rows"]
                                               if len(r["reference"].split()) <= 10]))
        for subset, metrics in (("all", ("wer","cer")), ("short", ("wer",))):
            eligible &= all(result["short"][subset][k] < result["base"][subset][k]
                            for k in metrics)
        report[condition] = result
    report["eligible_by_development_gate"] = eligible
    (trial / "decision.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
