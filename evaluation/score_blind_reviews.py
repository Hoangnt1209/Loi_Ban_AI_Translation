"""Score returned stage-one workbooks on source sentences common to all candidates."""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent


def score(paths):
    key = json.loads((HERE / "stage1_blind_key.json").read_text(encoding="utf8"))
    source = json.loads((HERE / "piper_scenes.json").read_text(encoding="utf8"))
    originals = {(lang, r["id"]): r["transcript"] for lang, rows in source["rows"].items() for r in rows}
    expected = defaultdict(set)
    for entry in key.values():
        expected[entry["lang"], entry["id"]].update(entry["models"])
    by_sentence = defaultdict(list)
    reviewers = set()
    varieties = set()
    notes = []
    submitted = 0
    skipped = 0
    for path in paths:
        with path.open("rb") as stream:
            book = load_workbook(stream, read_only=True, data_only=False)
            try:
                meta = book["Hướng dẫn"]
                reviewer, dialect = meta["B8"].value, meta["B7"].value
                sheet = book["Chấm bản dịch"]
                seen = set()
                grades = {}
                first_note = len(notes)
                for code, direction, text, translation, accuracy, naturalness, errors, suggestion in sheet.iter_rows(
                        min_row=2, max_col=8, values_only=True):
                    if code is None and all(x is None for x in (direction, text, translation, accuracy, naturalness, errors, suggestion)):
                        continue
                    if code not in key or code in seen:
                        raise ValueError(f"{path.name}: unknown or repeated code {code}")
                    seen.add(code)
                    row = key[code]
                    lang, uid = row["lang"], row["id"]
                    label = "Việt → Mông" if lang == "vi" else "Mông → Việt"
                    if (direction != label or text != originals[lang, uid] or
                            hashlib.sha256((translation or "").encode()).hexdigest() != row["output_sha256"]):
                        raise ValueError(f"{path.name}: source, direction or output changed at {code}")
                    for metric, value in (("meaning", accuracy), ("naturalness", naturalness)):
                        if value is None:
                            continue
                        if type(value) not in (int, float) or value not in range(1, 6):
                            raise ValueError(f"{path.name}: invalid {metric} mark at {code}")
                        for model in row["models"]:
                            grades.setdefault((lang, uid, metric), {})[model] = value
                    if errors or suggestion:
                        notes.append(dict(code=code, lang=lang, id=uid, models=row["models"],
                                          errors=errors, suggestion=suggestion))
                if seen != set(key):
                    raise ValueError(f"{path.name}: workbook is missing evaluation rows")
                if not grades and len(notes) == first_note:
                    skipped += 1
                    continue
                if not all(isinstance(v, str) and v.strip() and not v.startswith("=") for v in (reviewer, dialect)):
                    raise ValueError(f"{path.name}: enter reviewer code in B8 and language variety/script in B7")
                identity = reviewer.strip().casefold()
                if identity in reviewers:
                    raise ValueError(f"{path.name}: duplicate reviewer; supply their latest workbook only")
                reviewers.add(identity)
                varieties.add(dialect.strip())
                for (lang, uid, metric), marks in grades.items():
                    submitted += len(marks)
                    if set(marks) == expected[lang, uid]:
                        by_sentence[lang, uid, metric].append(marks)
            finally:
                book.close()
    grouped = defaultdict(lambda: defaultdict(list))
    for (lang, uid, metric), votes in by_sentence.items():
        for model in votes[0]:
            grouped[lang, metric][model].append(mean(v[model] for v in votes))
    return dict(scope="Paired development review only. Each sentence has equal weight. Each included reviewer "
                      "scored all alternatives for that sentence and metric. Blank cells do not contribute.",
                reviewers=len(reviewers), declared_varieties=sorted(varieties), blank_forms=skipped, submitted_model_marks=submitted,
                by_direction={lang: {metric: {model: dict(sentences=len(values), average=mean(values))
                                              for model, values in grouped[lang, metric].items()}
                                     for metric in ("meaning", "naturalness")} for lang in ("vi", "mvn")}, notes=notes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbooks", nargs="+", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(args.workbooks), ensure_ascii=False, indent=2))
