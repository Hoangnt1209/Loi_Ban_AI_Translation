"""Screen the current and native-Mông Piper voices by offline ASR round trip."""

from collections import Counter
from math import gcd
import json
from pathlib import Path
import sys
import time
import unicodedata

import numpy as np
import onnxruntime as ort
from sacrebleu import corpus_chrf
from scipy.signal import resample_poly
import soundfile as sf


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vov4_crawler/data/asr_v3_broader"))
from benchmark_quiet_gain import build_recognizer, decode, distance, words


def synthesize(model, config, text, speaker):
    alphabet = config["phoneme_id_map"]
    pad = alphabet["_"]
    ids = alphabet["^"] + pad
    missing = Counter()
    for char in unicodedata.normalize("NFC", text.lower()):
        if char in alphabet:
            ids.extend(alphabet[char] + pad)
        else:
            missing[char] += 1
    ids.extend(alphabet["$"])
    durations = config["inference"]
    wave = model.run(None, {
        "input": np.asarray([ids], dtype=np.int64),
        "input_lengths": np.asarray([len(ids)], dtype=np.int64),
        "scales": np.asarray([durations[key] for key in ("noise_scale", "length_scale", "noise_w")],
                             dtype=np.float32),
        "sid": np.asarray([speaker], dtype=np.int64),
    })[0].reshape(-1)
    return wave, missing


def recognize(recognizer, wave, sample_rate, source):
    ratio = gcd(sample_rate, 16000)
    recognition = decode(recognizer, resample_poly(wave, 16000 // ratio, sample_rate // ratio))
    return {
        "recognition": recognition,
        "edit_distance": distance(words(source), words(recognition)),
        "duration": round(len(wave) / sample_rate, 3),
    }


def main():
    output = HERE / "eval_samples/app_output_comparison"
    probes = json.loads((output / "roundtrip.json").read_text(encoding="utf8"))["rows"]
    model_path = HERE / "hmong_male_vn.onnx"
    config = json.loads(model_path.with_suffix(".onnx.json").read_text(encoding="utf8"))
    assert config["phoneme_type"] == "text"
    sample_rate = config["audio"]["sample_rate"]
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    ort.set_seed(28)
    model = ort.InferenceSession(str(model_path), sess_options=options, providers=["CPUExecutionProvider"])
    recognizer = build_recognizer()
    rows = []
    for item in probes:
        key, source = item["id"], item["hmm"]
        existing, rate = sf.read(output / f"{key}.wav", dtype="float32")
        variants = {"android_vi_phonetic": recognize(recognizer, existing, rate, source)}
        for speaker in (0, 1):
            start = time.perf_counter()
            wave, missing = synthesize(model, config, source, speaker)
            elapsed = time.perf_counter() - start
            assert np.isfinite(wave).all() and len(wave) > sample_rate / 10
            peak = np.max(np.abs(wave))
            wave *= 0.9 / max(peak, 0.01)
            label = f"char_piper_{speaker}"
            sf.write(output / f"{key}_{label}.wav", wave, sample_rate)
            variants[label] = {**recognize(recognizer, wave, sample_rate, source),
                               "unmapped_characters": missing, "synthesis_seconds": round(elapsed, 3)}
        rows.append({**item, "reference_words": len(words(source)), "variants": variants})

    summary = {}
    for label in rows[0]["variants"]:
        matches = [row["variants"][label] for row in rows]
        errors = sum(item["edit_distance"] for item in matches)
        summary[label] = {
            "wer": errors / sum(row["reference_words"] for row in rows),
            "chrf": round(corpus_chrf([item["recognition"] for item in matches],
                                      [[row["hmm"] for row in rows]]).score, 2),
            "exact": sum(item["edit_distance"] == 0 for item in matches),
            "nonempty": sum(bool(item["recognition"]) for item in matches),
        }
    report = {
        "scope": "Android phonetic synthesis WAVs and direct-text candidate WAVs decoded by the same "
                 "Zipformer V2. A diagnostic proxy only. No listener judgments or recording through a microphone.",
        "probes": len(rows), "summary": summary, "rows": rows,
    }
    (output / "speech_comparison.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                                    encoding="utf8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
