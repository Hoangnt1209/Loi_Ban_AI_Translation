"""Evaluate the existing Mông acoustic review thresholds and locate the weakest window."""

import hashlib
import io
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import soundfile as sf
from rapidfuzz.distance import Levenshtein

from paired_diagnostic import ASSETS, DATA, ROOT, file_sha256, read, spoken_text

sys.path.insert(0, str(DATA / "asr_public_audio_spots"))
from transcribe import mong_recognizer, mong_result


HERE = Path(__file__).parent


def thresholds():
    java = ROOT / "mobile_app_pkg/android/app/src/main/java/vn/caobang/police/monglink/ZipformerEngineManager.java"
    source = java.read_text(encoding="utf8")
    def value(name):
        return float(re.search(rf"\b{name} = (-?[0-9.]+)f?;", source)[1])
    return value("V2_REVIEW_SCORE"), int(value("V2_REVIEW_SPAN_TOKENS")), value("V2_REVIEW_SPAN_SCORE")


def locate(result, width, threshold):
    scores = np.asarray(result.ys_probs, dtype=np.float64)
    if len(scores) != len(result.tokens) or len(scores) < width or not np.isfinite(scores).all():
        return None
    means = np.convolve(scores, np.ones(width) / width, mode="valid")
    start = int(means.argmin())
    if means[start] >= threshold:
        return None
    pieces = [s.replace("▁", " ") for s in result.tokens]
    joined = "".join(pieces)
    if joined.strip() != result.text.strip():
        return None
    left = sum(map(len, pieces[:start]))
    right = left + sum(map(len, pieces[start:start + width]))
    all_words = list(re.finditer(r"\S+", joined))
    indices = [i for i, m in enumerate(all_words) if m.start() < right and m.end() > left]
    if not indices:
        return None
    first, last = all_words[indices[0]], all_words[indices[-1]]
    return dict(start_word=indices[0], end_word=indices[-1]+1, text=joined[first.start():last.end()])


def evaluate(model, raw, reference, config):
    samples, sr = sf.read(io.BytesIO(raw), dtype="float32")
    if sr != 16000 or samples.ndim != 1:
        raise ValueError("Expected 16 kHz mono")
    result = mong_result(model, samples)
    mean_limit, width, span_limit = config
    weak = locate(result, width, span_limit)
    scores = np.asarray(result.ys_probs, dtype=np.float64)
    mean_low = bool(len(scores) and np.isfinite(scores).all() and scores.mean() < mean_limit)
    hyp = spoken_text(result.text).split()
    ref = spoken_text(reference).split()
    edits = Levenshtein.editops(hyp, ref)
    # Insertions in the hyp -> ref alignment represent words missing from the ASR.
    # They have no emitted token that can be quoted back to the speaker.
    wrong_words = {edit.src_pos for edit in edits if edit.tag != "insert"}
    marked = set(range(weak["start_word"], weak["end_word"])) if weak else set()
    if weak and hyp != [spoken_text(w) for w in result.text.split()]:
        raise ValueError("ASR token and word offsets differ")
    return dict(asr=result.text.strip(), weak_span=weak, utterance_low=mean_low,
                reference_words=len(ref), characters=len("".join(ref)),
                character_edits=Levenshtein.distance("".join(ref), "".join(hyp)),
                edits=len(edits), omitted=len(edits)-len(wrong_words), wrong_words=len(wrong_words),
                marked=len(marked), marked_wrong=len(marked & wrong_words))


def summarize(rows):
    flagged = [r for r in rows if r["weak_span"] or r["utterance_low"]]
    localized = [r for r in rows if r["weak_span"]]
    return dict(clips=len(rows), wer=100*sum(r["edits"] for r in rows)/sum(r["reference_words"] for r in rows),
                cer=100*sum(r["character_edits"] for r in rows)/sum(r["characters"] for r in rows),
                erroneous=sum(bool(r["edits"]) for r in rows),
                flagged=len(flagged), flagged_erroneous=sum(bool(r["edits"]) for r in flagged),
                correct_flagged=sum(not r["edits"] for r in flagged), localized=len(localized),
                spans_with_error=sum(bool(r["marked_wrong"]) for r in localized),
                **{k:sum(r[k] for r in rows) for k in ("edits", "omitted", "wrong_words", "marked", "marked_wrong")})


def main():
    config = thresholds()
    model = mong_recognizer()
    model_dir = ROOT / "hmong_zipformer_vn/onnx_release_v2"
    loaded = [model_dir / name for name in ("encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt")]
    loaded.extend(ASSETS / "zipformer" / name for name in ("bpe.vocab", "hotwords.txt"))
    hashes = {p.relative_to(ROOT).as_posix():file_sha256(p) for p in loaded}
    earlier = read(HERE / "baseline.json")["asr_files"]
    if any(earlier.get(name) != digest for name, digest in hashes.items()):
        raise ValueError("Model or decoding assets differ from the ASR baseline")
    groups = {}
    with ZipFile(HERE / "bo-thu-hoi-thoai.zip") as archive:
        for label, filename, key in (("broadcast", "baseline.json", "VOV4"),
                                    ("turns", "piper_scenes.json", "mvn"),
                                    ("stories", "piper_stories.json", "mvn")):
            rows = []
            for case in read(HERE / filename)["rows"][key]:
                uid = case["id"]
                raw = ((ROOT / case["audio"]).read_bytes() if label == "broadcast"
                       else archive.read(f"audio/mvn-{uid}.wav"))
                result = evaluate(model, raw, case["transcript"], config)
                if result["asr"] != case["asr"]:
                    raise ValueError(f"Baseline mismatch: {uid}")
                rows.append(dict(id=uid, sha256=hashlib.sha256(raw).hexdigest(), **result))
            groups[label] = dict(summary=summarize(rows), rows=rows)
    fixture = DATA / "asr_caobang_voices/episode_disjoint_fixture.json"
    rows = []
    for item in read(fixture):
        raw = (ROOT / item["wav_directory"] / (item["id"] + ".wav")).read_bytes()
        rows.append(dict(id=item["id"], sha256=hashlib.sha256(raw).hexdigest(),
                         **evaluate(model, raw, item["text"], config)))
    groups["cao_bang_broadcast"] = dict(reference_file=fixture.relative_to(ROOT).as_posix(),
                                        reference_sha256=file_sha256(fixture), summary=summarize(rows), rows=rows)
    report = dict(scope="Frozen development audio. Bare decoder, before any Android retries. "
                        "Worst qualifying six-token window expanded to whole words. Missing words counted separately.",
                  thresholds=config, model_hashes=hashes, groups=groups)
    (HERE / "uncertain_words.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print({k:v["summary"] for k,v in groups.items()})


if __name__ == "__main__":
    main()
