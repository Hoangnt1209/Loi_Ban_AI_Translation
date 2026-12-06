"""Compare two APKs on matched recordings, including quoted ASR review messages."""

import json
from pathlib import Path

from rapidfuzz.distance import Levenshtein

from paired_diagnostic import read, spoken_text


HERE = Path(__file__).parent
FIELDS = ("asr", "review", "from_audio", "from_transcript", "text_route", "voice_route")


def compare(before, after):
    baseline = {r["id"]:r for r in before}
    if len(baseline) != len(before) or len(after) != len(before) or set(baseline) != {r["id"] for r in after}:
        raise ValueError("Expected matched and unique recording IDs")
    changes = {k:[] for k in FIELDS}
    quotes = []
    for r in after:
        old = baseline[r["id"]]
        if r["transcript"] != old["transcript"] or r["translation_reference"] != old["translation_reference"]:
            raise ValueError(f"Reference changed for {r['id']}")
        for key, changed in changes.items():
            if old.get(key) != r.get(key):
                changed.append(r["id"])
        msg = r.get("message") or ""
        if not msg.startswith("Chưa nghe rõ đoạn “"):
            continue
        quote = msg.split("“",1)[1].split("”",1)[0]
        if not r["review"] or not quote or quote not in r["asr"]:
            raise ValueError(f"Review message not grounded in ASR for {r['id']}")
        decoded = spoken_text(r["asr"]).split()
        span = spoken_text(quote).split()
        hits = [i for i in range(len(decoded)) if decoded[i:i+len(span)] == span]
        errors = Levenshtein.editops(decoded, spoken_text(r["transcript"]).split())
        incorrect = {edit.src_pos for edit in errors if edit.tag != "insert"}
        wrong = None if len(hits) != 1 else sum(i in incorrect for i in range(hits[0], hits[0]+len(span)))
        quotes.append(dict(id=r["id"], text=quote, marked_words=len(span), incorrect_words=wrong))
    return dict(n=len(after), requires_review=sum(r["review"] for r in after), changed_ids=changes,
                returned_from_audio=sum(bool(r["from_audio"]) for r in after) if "from_audio" in after[0] else None,
                localized=len(quotes), with_error=sum(bool(r["incorrect_words"]) for r in quotes),
                ambiguous_offset=sum(r["incorrect_words"] is None for r in quotes), excerpts=quotes)


if __name__ == "__main__":
    report = dict(groups={})
    for group, older, newer in (("turns", "android_before_span_all.json", "android_span_all.json"),
                                ("stories", "android_stories.json", "android_span_stories.json"),
                                ("broadcast", "android_before_span_broadcast.json", "android_span_broadcast.json")):
        old, new = read(HERE / older), read(HERE / newer)
        for item, apk in (("before_apk_sha256", old), ("after_apk_sha256", new)):
            if report.setdefault(item, apk["apk_sha256"]) != apk["apk_sha256"]:
                raise ValueError("Unexpected APK fingerprints")
        report["groups"][group] = {lang:compare(old["rows"][lang], rows) for lang,rows in new["rows"].items()}
    (HERE / "android_span_comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n",
                                                       encoding="utf8")
