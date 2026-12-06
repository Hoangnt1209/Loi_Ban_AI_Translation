"""Freeze reviewed recordings against a roster assigned before training.

reviews is a recorder review_sheet CSV. roster is a CSV with speaker_id,
utt_id, session_id, family_id, lang (vi/mvn) and split (train/validation/test).
Group paraphrases, minimal pairs and all turns of a dialogue under one family.
WAV paths in the review sheet may be absolute or relative to the sheet.
The output directory must be new. Unreviewed clips never supply training labels.
"""

import argparse
import csv
import hashlib
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path

from rapidfuzz import fuzz, process


def load_table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def normalized(text):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold()))


def register(rows):
    groups = {}
    assignments = {}
    for entry in rows:
        row = {k: (v or "").strip() for k, v in entry.items()}
        key = row["speaker_id"], row["utt_id"]
        split = row["split"]
        if key in assignments or not all(key) or split not in {"train", "validation", "test"}:
            raise ValueError(f"Invalid or duplicate registration: {key}")
        if row["lang"] not in {"vi", "mvn"}:
            raise ValueError(f"Unknown recording language: {key}")
        for field in ("speaker_id", "session_id", "family_id"):
            value = row[field]
            if not value or groups.setdefault((field, value), split) != split:
                raise ValueError(f"Missing or conflicting {field}: {key}")
        assignments[key] = row
    return assignments


def historical_texts(extra_sources=()):
    here = Path(__file__).resolve().parent
    root = here.parent
    manifest = json.loads((here / "overlap.json").read_text(encoding="utf8"))["sources"]
    dialogue_source = json.loads((here / "stage1_thaikami_inventory.json").read_text(encoding="utf8"))
    manifest[dialogue_source["local_file"]] = {"sha256": dialogue_source["local_sha256"]}
    paths = {name: root / name for name in manifest}
    for path in extra_sources:
        key = path.name if path.name in manifest else str(path.resolve())
        paths[key] = path
    index = set()
    hashes = {}
    for name, path in sorted(paths.items()):
        if not path.exists() and name in manifest and Path(name).name == name:
            path = Path(os.environ.get("LOCALAPPDATA", "")) / "MongLinkRecorder/model-review" / name
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if name in manifest and digest != manifest[name]["sha256"]:
                raise ValueError(f"Historical corpus changed: {path}")
            hashes[name] = digest
            stream.seek(0)
            for line in stream:
                row = json.loads(line)
                if "prompt" in row:
                    user = row["prompt"].rsplit("<|im_start|>user", 1)[-1].split("<|im_end|>", 1)[0].strip()
                    fields = [user.split("\n", 1)[-1].strip(), row["completion"].replace("<|im_end|>", "")]
                elif "mvn" in row:
                    fields = [row["vi"], row["mvn"]]
                else:
                    fields = [row["src"], row["ref"]]
                for field in fields:
                    index.update(normalized(fragment) for fragment in [field, *field.splitlines()] if fragment.strip())
    return index, hashes


def freeze(reviews, roster_path, output, extra_sources=()):
    assignments = register(load_table(roster_path))
    buckets = {split: [] for split in ("test", "validation", "train")}
    seen = set()
    for row in load_table(reviews):
        key = row["speaker_id"].strip(), row["utt_id"].strip()
        if key in seen:
            raise ValueError(f"Duplicate review: {key}")
        seen.add(key)
        if row.get("review_exclusion") or row.get("training_issue") or not all(
                row.get(k, "").strip() for k in ("reviewed_vi", "reviewed_mvn")):
            continue
        assignment = assignments[key]
        wav = reviews.parent / row["wav_path"]
        with wav.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != row["wav_sha256"]:
            raise ValueError(f"Recording changed since review: {key}")
        buckets[assignment["split"]].append({
            **assignment, "wav": str(wav.resolve()), "wav_sha256": digest,
            "vi": row["reviewed_vi"].strip(), "mvn": row["reviewed_mvn"].strip(),
            "dialect": row.get("mvn_dialect", "")})
    # Reject conflicts, including a near duplicate on just one language side.
    # The operator can move a whole family or quarantine it before freezing.
    previous = {"vi": set(), "mvn": set()}
    here = Path(__file__).parent
    deck = json.loads((here.parent / "hmong_recording_kit/remote/deck.json").read_text(encoding="utf8"))["prompts"]
    probes = json.loads((here / "dialogue_probes.json").read_text(encoding="utf8"))
    scenes = json.loads((here / "scenes.json").read_text(encoding="utf8"))
    used = {uid for scene in scenes for uid in scene["turns"]}
    stories = json.loads((here / "long_turns.json").read_text(encoding="utf8"))
    used.update(uid for story in stories for uid in story["turns"])
    by_id = {row["id"]: row for row in [*deck, *probes]}
    for story in stories:
        for lang in previous:
            previous[lang].add(normalized(" ".join(by_id[uid][lang] for uid in story["turns"])))
    for row in [*deck, *probes]:
        if row["id"] in used:
            for lang in previous:
                previous[lang].add(normalized(row[lang]))
    # Public diagnostic references must also stay out of new field splits.
    for filename in ("backtranslation_probe.json", "paraphrase_probe.json"):
        for row in json.loads((here / filename).read_text(encoding="utf8"))["rows"]:
            source = row["source_lang"]
            target = "mvn" if source == "vi" else "vi"
            previous[source].add(normalized(row["original"]))
            previous[target].add(normalized(row["reference"]))
            if "reworded" in row:
                previous[source].add(normalized(row["reworded"]))
    baseline = json.loads((here / "baseline.json").read_text(encoding="utf8"))
    for rows in baseline["rows"].values():
        for row in rows:
            lang = row["lang"]
            previous[lang].add(normalized(row["transcript"]))
            if row["translation_reference"]:
                previous["mvn" if lang == "vi" else "vi"].add(normalized(row["translation_reference"]))
    regional = json.loads((here / "caobang_vi_zipformer.json").read_text(encoding="utf8"))["rows"]
    # The regional evaluation stores hashes so that its source material stays with its publisher.
    regional_text = {row["transcript_sha256"] for row in regional}
    audio_hashes = {row["audio_sha256"] for row in regional}
    audio_hashes.update(row["sha256"] for rows in baseline["rows"].values() for row in rows)
    broadcast = json.loads((here / "uncertain_words.json").read_text(encoding="utf8"))["groups"]["cao_bang_broadcast"]
    reference = here.parent / broadcast["reference_file"]
    data = reference.read_bytes()
    if hashlib.sha256(data).hexdigest() != broadcast["reference_sha256"]:
        raise ValueError("Broadcast references changed since the ASR diagnostic")
    previous["mvn"].update(normalized(row["text"]) for row in json.loads(data))
    audio_hashes.update(row["sha256"] for row in broadcast["rows"])
    history, training_hashes = historical_texts(extra_sources) if all(buckets.values()) else (set(), {})
    lora = json.loads((here / "paraphrase_lora.json").read_text(encoding="utf8"))
    history.update(normalized(text) for text in lora["variants"].values())
    for row in lora["cases"]:
        source, target = row["direction"].split("_to_")
        previous[source].add(normalized(row["input"]))
        previous[target].add(normalized(row["reference"]))
    for split, group in buckets.items():
        if not group:
            raise ValueError(f"No eligible reviewed recordings for {split}")
        if split in {"validation", "test"}:
            missing = {"vi", "mvn"} - {row["lang"] for row in group}
            if missing:
                raise ValueError(f"Missing reviewed source audio in {split}: {', '.join(sorted(missing))}")
        for row in group:
            if row["wav_sha256"] in audio_hashes:
                raise ValueError(f"Duplicate recording: {row['utt_id']}")
            audio_hashes.add(row["wav_sha256"])
            for lang, earlier in previous.items():
                key = normalized(row[lang])
                if split != "train" and process.extractOne(key, history, scorer=fuzz.ratio, score_cutoff=90):
                    raise ValueError(f"Overlapping historical text: {split}/{row['utt_id']} ({lang})")
                if lang == "vi" and hashlib.sha256(key.encode()).hexdigest() in regional_text:
                    raise ValueError(f"Overlapping regional reference: {split}/{row['utt_id']}")
                if not key or process.extractOne(key, earlier, scorer=fuzz.ratio, score_cutoff=90):
                    raise ValueError(f"Empty or overlapping {lang} reference: {split}/{row['utt_id']}")
        for lang in previous:
            previous[lang].update(normalized(row[lang]) for row in group)
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staged = Path(tmp) / "split"
        staged.mkdir()
        hashes = {}
        for split, rows in buckets.items():
            rows.sort(key=lambda r: (r["speaker_id"], r["utt_id"]))
            data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
            (staged / f"{split}.jsonl").write_bytes(data)
            hashes[split] = {"n": len(rows), "sha256": hashlib.sha256(data).hexdigest(),
                             "source_audio": {lang: sum(r["lang"] == lang for r in rows) for lang in ("vi", "mvn")},
                             "speakers": len({r["speaker_id"] for r in rows}),
                             "sessions": len({r["session_id"] for r in rows})}
        (staged / "lock.json").write_text(json.dumps(hashes, indent=2) + "\n", encoding="utf8")
        (staged / "training_sources.json").write_text(json.dumps(training_hashes, indent=2) + "\n", encoding="utf8")
        staged.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("reviews", "roster", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--training-jsonl", action="append", type=Path, default=[])
    args = parser.parse_args()
    freeze(args.reviews, args.roster, args.output, args.training_jsonl)
