"""Screen reviewed Mông inputs for complete contiguous archived conflict phrases."""
import csv
import json
import re
import unicodedata
from collections import Counter

from audit_train_conflicts import ROUND


def tokens(value):
    return tuple(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", value).casefold()))


def main():
    conflicts = json.loads((ROUND / "archives_target_conflicts.json").read_bytes())
    sources = conflicts["mvn_to_vi"]["cases"]
    pending = {tokens(r["mvn"]) for r in map(json.loads, (ROUND / "ambiguous_archive_rows.jsonl").read_bytes().splitlines())}
    reviewed = list(csv.DictReader((ROUND / "q8_160_meaning_review.csv").read_text(encoding="utf-8-sig").splitlines()))
    cases = json.loads((ROUND / "q8_results_160.json").read_bytes())["cases"]
    cases = {r["id"]: r for r in cases if r["group"] == "regression/mvn_to_vi"}
    out = []
    for r in reviewed:
        if r["scope"] != "message" or r["direction"] != "mvn_to_vi":
            continue
        words = tokens(cases[r["id"]]["input"])
        hits = []
        for source in sources:
            phrase = tokens(source["source"])
            if any(words[i:i+len(phrase)] == phrase for i in range(len(words)-len(phrase)+1)):
                hits.append(dict(source=source["source"], quarantined=phrase in pending,
                                 whole_sentence=words == phrase))
        out.append(dict(id=r["id"], assessment=r["current"], matches=hits))
    assert {r["id"] for r in out} == set(cases) and len(out) == len(cases)
    totals = Counter((r["assessment"], bool(r["matches"])) for r in out)
    result = dict(scope="Seen Q8 regression, Mông to Vietnamese. Surface-form screen only; not causal attribution.",
                  archived_inputs=len(sources), quarantined_inputs=len(pending), rows=out)
    (ROUND / "conflict_error_overlap.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
    print(totals)
    print([r for r in out if r["matches"]])


if __name__ == "__main__":
    main()
