"""Re-score archived Q8 regression outputs after a bilingual overlap screen."""
import hashlib
import json
from collections import defaultdict

from rapidfuzz import fuzz, process
from sacrebleu.metrics import CHRF

from audit_train_conflicts import PACKAGE, ROUND, oriented
from paired_diagnostic import spoken_text


def read(path):
    return json.loads(path.read_bytes())


def main():
    train = PACKAGE / "data_v3_7/train_v3_7.jsonl"
    data = train.read_bytes()
    inventory = {"vi": {}, "mvn": {}}
    for line, record in enumerate(map(json.loads, data.splitlines()), 1):
        for direction, source, target in oriented(record):
            a, b = direction.split("_to_")
            inventory[a].setdefault(spoken_text(source), line)
            inventory[b].setdefault(spoken_text(target), line)
    choices = {lang: sorted(table) for lang, table in inventory.items()}
    texts = {lang: [" " + s + " " for s in items] for lang, items in choices.items()}
    reference = {r["id"]: r for r in read(ROUND / "results.json")["cases"]
                 if r["direction"] == "vi_to_mvn"}
    gate = read(ROUND / "service_gate.json")["groups"]
    rows = []
    for key, r in reference.items():
        hits = {}
        for lang, text in (("vi", r["input"]), ("mvn", r["reference"])):
            query = spoken_text(text)
            item, ratio, _ = process.extractOne(query, choices[lang], scorer=fuzz.ratio)
            excerpt = next((s for s in texts[lang] if " " + query + " " in s), None)
            hits[lang] = dict(similarity=round(ratio, 3), line=inventory[lang][item],
                              embedded_line=inventory[lang][excerpt.strip()] if excerpt else None,
                              flagged=ratio >= 87 or bool(excerpt))
        rows.append(dict(id=key, group=gate[key] if r["group"].startswith("regression/") else "validation",
                         clean=not any(v["flagged"] for v in hits.values()), matches=hits))
    history = read(ROUND / "q8_history_tuyenquang.json")
    by_key = {(r["id"], r["direction"]): r for r in history["cases"] if not r["group"].startswith("TuyenQuang/")}
    metric = CHRF()
    groups = defaultdict(list)
    for row in rows:
        if row["group"] != "validation":
            groups[row["group"], row["clean"]].append(row["id"])
    scores = []
    for (group, clean), keys in sorted(groups.items()):
        for direction in ("vi_to_mvn", "mvn_to_vi"):
            refs = [reference[k]["reference" if direction == "vi_to_mvn" else "input"] for k in keys]
            s = {m: metric.corpus_score([by_key[k,direction][m] for k in keys], [refs]).score
                 for m in ("current", "v3_7")}
            scores.append(dict(group=group, passes_surface_screen=clean, direction=direction, n=len(keys), **s))
    result = dict(source=train.name, sha256=hashlib.sha256(data).hexdigest(), cutoff=87,
                  scope="Development panels. Either side reaching the cutoff or fully contained as a word sequence in archived v3.7 train text is flagged. Common short phrases may match by chance.",
                  rows=rows, scores=scores)
    trial_file = ROUND / "v37_bf16.json"
    if trial_file.exists():
        trial = read(trial_file)
        mask = {r["id"]: r for r in rows}
        summary = []
        for group in ("service", "daily", "validation"):
            for direction in ("vi_to_mvn", "mvn_to_vi"):
                full = [r for r in trial["cases"] if r["direction"] == direction and mask[r["id"]]["group"] == group]
                for screened, panel in ((False, full), (True, [r for r in full if mask[r["id"]]["clean"]])):
                    values = {arm: metric.corpus_score([r[arm] for r in panel], [[r["reference"] for r in panel]]).score
                              for arm in trial["results"]}
                    summary.append(dict(group=group, direction=direction, screened=screened, n=len(panel), **values))
        result["v37_bf16"] = summary
    (ROUND / "v37_regression_overlap.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(scores))


if __name__ == "__main__":
    main()
