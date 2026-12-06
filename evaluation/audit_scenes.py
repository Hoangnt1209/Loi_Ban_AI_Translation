"""Check regression text against available historical tuning sources, without loading test outputs."""

import argparse
import json
from pathlib import Path

from rapidfuzz import fuzz, process

from paired_diagnostic import ROOT, file_sha256, read, spoken_text


def source_strings(value):
    if isinstance(value, str):
        if "<|im_start|>user" in value:
            value = value.rsplit("<|im_start|>user", 1)[1].split("<|im_end|>", 1)[0]
        yield from value.replace("<|im_end|>", "").splitlines()
    elif isinstance(value, list):
        for item in value:
            yield from source_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from source_strings(item)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extra-jsonl", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).parent
    card_ids = {uid for card in read(here / "scenes.json") for uid in card["turns"]}
    deck = read(ROOT / "hmong_recording_kit/remote/deck.json")["prompts"]
    cases = [c for c in [*deck, *read(here / "dialogue_probes.json")] if c["id"] in card_ids]
    names = {n for c in cases for n in c.get("places", []) + c.get("people", [])}
    hits = {n: [] for n in names}
    mt = ROOT / "qwen25_hmong_mvn_package"
    sources = {*mt.glob("data*/*train*.jsonl"), *mt.glob("data_corpus*/pairs.jsonl"),
               *mt.glob("data_codex_vov4/*batch*.jsonl"), *args.extra_jsonl}
    inventory = {}
    sentences = {}
    for path in sorted(sources):
        label = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name
        matched_names = set()
        count = 0
        with path.open(encoding="utf-8-sig") as file:
            for line in file:
                if not line.strip():
                    continue
                count += 1
                for fragment in source_strings(json.loads(line)):
                    key = spoken_text(fragment)
                    if not key:
                        continue
                    sentences.setdefault(key, label)
                    for name in names - matched_names:
                        if " " + spoken_text(name) + " " in " " + key + " ":
                            matched_names.add(name)
        for name in matched_names:
            hits[name].append(label)
        inventory[label] = dict(rows=count, sha256=file_sha256(path))
    unique = sorted(sentences)
    results = []
    for case in cases:
        row = {"id": case["id"]}
        for lang in ("vi", "mvn"):
            key = spoken_text(case[lang])
            match = process.extractOne(key, unique, scorer=fuzz.ratio, score_cutoff=90)
            row[lang] = None if not match else {"similarity": round(match[1], 2), "source": sentences[match[0]]}
        results.append(row)
    report = dict(scope="Exact and >=90 normalized character similarity to individual historical text fields/lines. "
                        "No inference about unlisted sources, paraphrases or base pretraining.",
                  sources=inventory, unique_strings=len(unique), name_hits=hits, rows=results)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
