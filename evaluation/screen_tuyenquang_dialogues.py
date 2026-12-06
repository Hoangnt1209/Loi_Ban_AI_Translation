"""Inventory four textbook dialogues by paragraph position; store only hashes and provenance."""
import hashlib
import json
from collections import Counter

import requests
from bs4 import BeautifulSoup
from rapidfuzz import fuzz, process

from audit_scenes import source_strings
from audit_train_conflicts import PACKAGE, ROUND
from paired_diagnostic import spoken_text as normalize

URL = "https://luatminhkhue.vn/van-ban/quyet-dinh-444-qd-ubnd-2019-tai-lieu-boi-duong-tieng-dan-toc-mong-cho-can-bo-tuyen-quang.aspx"
POSITIONS = [
    [(i, i) for i in (1, 3, 4, 5, 6, 7, 8)],
    [(i, i) for i in range(1, 7)] + [(i, i - 1) for i in range(8, 12)],
    [(1, 1)] + [(i, i - 1) for i in range(3, 10)],
    [(i, i) for i in range(1, 10)],
]


def dialogue_columns(archive=None):
    if archive is None:
        response = requests.get(URL, timeout=25)
        response.raise_for_status()
        content = response.content
    else:
        content = archive.read_bytes()
    soup = BeautifulSoup(content, "html.parser")
    table, = [t for t in soup.find_all("table") if "I. HỘI THOẠI 1" in t.get_text(" ", strip=True)
              and len(t.find_all("tr")) == 4]
    return [[[p.get_text(" ", strip=True).removeprefix("-").strip() for p in td.find_all("p")]
             for td in tr.find_all("td", recursive=False)] for tr in table.find_all("tr")]


def cases(archive=None):
    manifest = json.loads((ROUND / "tuyenquang_dialogue_inventory.json").read_bytes())
    dialogues = dialogue_columns(archive)
    examples = []
    for row in manifest["rows"]:
        if row["disposition"] != "source_review_only":
            continue
        lesson = row["dialogue"]
        values = {k: col[row[k+"_paragraph"]] for k, col in zip(("vi", "mvn"), dialogues[lesson-1], strict=True)}
        for k, value in values.items():
            if hashlib.sha256(value.encode()).hexdigest() != row[k]["sha256"]:
                raise ValueError(f"Source changed at {lesson}, {k}, paragraph {row[k+'_paragraph']}")
        for a, b in (("vi","mvn"), ("mvn","vi")):
            direction = a + "_to_" + b
            examples.append(dict(id=f"{lesson}-{row['vi_paragraph']}", group=direction,
                                 direction=direction, input=values[a], reference=values[b]))
    return examples


def main():
    files = sorted(set(PACKAGE.glob("data*/*train*.jsonl")) | set(PACKAGE.glob("data_corpus*/pairs.jsonl"))
                   | set(PACKAGE.glob("data_codex_vov4/*batch*.jsonl")) | set(ROUND.glob("*train*.jsonl"))
                   | {ROUND / "explicit_replies.jsonl"})
    inventory = {}
    for path in files:
        for n, raw in enumerate(path.read_bytes().splitlines(), 1):
            for s in source_strings(json.loads(raw)):
                inventory.setdefault(normalize(s), (path.relative_to(ROUND.parents[1]).as_posix(), n))
    inventory.pop("", None)
    choices = sorted(inventory)
    rows = []
    for lesson, ((vi, mvn), positions) in enumerate(zip(dialogue_columns(), POSITIONS, strict=True), 1):
        for i, j in positions:
            row = dict(dialogue=lesson, vi_paragraph=i, mvn_paragraph=j)
            flagged = False
            for lang, value in (("vi", vi[i]), ("mvn", mvn[j])):
                assert value
                match, ratio, _ = process.extractOne(normalize(value), choices, scorer=fuzz.ratio)
                row[lang] = dict(sha256=hashlib.sha256(value.encode()).hexdigest(),
                                 similarity=round(ratio, 2), nearest=inventory[match])
                flagged |= ratio >= 87
            row["disposition"] = ("alignment_uncertain" if (lesson, i) == (4, 3)
                                  else "train_overlap" if flagged else "source_review_only")
            rows.append(row)
    report = dict(url=URL, scope="Source review only. Held outside training and final test. Unknown pretraining exposure.",
                  excluded_unpaired_vi_paragraph=[1, 2], train_files=len(files), train_strings=len(choices), rows=rows)
    (ROUND / "tuyenquang_dialogue_inventory.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(Counter(r["disposition"] for r in rows))


if __name__ == "__main__":
    main()
