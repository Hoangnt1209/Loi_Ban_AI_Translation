"""Benchmark khách quan ASR Streaming Zipformer trên tập Held-Out Test (100% bài viết chưa từng thấy)
để đo WER, Word Accuracy, CER, Char Accuracy và RTF cho từng cấu hình giải mã / mô hình.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
import json
import os
from pathlib import Path
import re
import time
import unicodedata
import numpy as np
import sherpa_onnx


PROJECT = Path(__file__).resolve().parents[1]
ASR_ASSETS = PROJECT / "mobile_app_pkg/android/app/src/main/assets/zipformer"
MODEL_FILES = ("encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt")


def edit_dist(a, b):
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev if ca == cb else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1]


def preload_test_audio(cuts):
    t0 = time.time()
    items = []
    for cut in cuts:
        audio = cut.load_audio()
        if audio.ndim == 2:
            audio = audio[0]
        items.append((audio.astype(np.float32), cut.sampling_rate, cut.supervisions[0].text.strip()))
    print(f"[*] Đã nạp sẵn {len(items)} câu test vào RAM trong {time.time()-t0:.1f}s", flush=True)
    return items


def eval_config(name, recognizer, items, tail_pad_sec=0.0, normalize=str.strip, groups=None, on_decoded=None):
    totals = Counter()
    grouped = defaultdict(Counter)
    t0 = time.time()

    for index, (audio, sr, ref) in enumerate(items):
        decode_start = time.time() if groups is not None else 0
        st = recognizer.create_stream()
        st.accept_waveform(sr, audio)
        if tail_pad_sec > 0:
            st.accept_waveform(sr, np.zeros(int(sr * tail_pad_sec), dtype=np.float32))
        st.input_finished()
        while recognizer.is_ready(st):
            recognizer.decode_stream(st)
        res = recognizer.get_result(st)
        recognition = (res.text if hasattr(res, "text") else str(res)).strip()
        hyp = normalize(recognition)

        ref_words = ref.split()
        counts = {
            "utterances": 1,
            "word_edits": edit_dist(ref_words, hyp.split()),
            "reference_words": max(1, len(ref_words)),
            "character_edits": edit_dist(ref, hyp),
            "reference_characters": max(1, len(ref)),
            "audio_seconds": len(audio) / sr,
        }
        totals.update(counts)
        if groups is not None:
            bucket = grouped[groups[index]]
            bucket.update(counts)
            bucket["decode_seconds"] += time.time() - decode_start
        if on_decoded is not None:
            on_decoded(index, recognition, counts)

    elapsed = time.time() - t0
    wer = 100 * totals["word_edits"] / max(1, totals["reference_words"])
    cer = 100 * totals["character_edits"] / max(1, totals["reference_characters"])
    rtf = elapsed / max(0.01, totals["audio_seconds"])
    result = {
        "config": name,
        "utterances": len(items),
        "audio_hours": round(totals["audio_seconds"] / 3600.0, 3),
        "wer_pct": round(wer, 2),
        "word_acc_pct": round(100.0 - wer, 2),
        "cer_pct": round(cer, 2),
        "char_acc_pct": round(100.0 - cer, 2),
        "rtf": round(rtf, 4),
        "word_edits": totals["word_edits"],
        "reference_words": totals["reference_words"],
        "character_edits": totals["character_edits"],
        "reference_characters": totals["reference_characters"],
        "decode_seconds": elapsed,
        "audio_seconds": totals["audio_seconds"],
    }
    if groups is not None:
        result["prompt_priority"] = {key: field_totals([counts]) for key, counts in sorted(grouped.items())}
    print(
        f"[{name:40s}] WER={result['wer_pct']:5.2f}% (WordAcc={result['word_acc_pct']:5.2f}%) | "
        f"CER={result['cer_pct']:5.2f}% (CharAcc={result['char_acc_pct']:5.2f}%) | RTF={result['rtf']:.4f}",
        flush=True,
    )
    return result


def manifest_rows(path):
    with path.open(encoding="utf-8-sig") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def file_sha256(path):
    with Path(path).open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def spoken_text(text):
    # Keep MVN vowels and tone letters while ignoring casing and punctuation.
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold()))


def verified_field_items(heldout, train):
    import soundfile as sf

    rows = manifest_rows(heldout)
    if not rows:
        raise ValueError("The held-out manifest has no reviewed recordings.")
    train_rows = manifest_rows(train)
    training_speakers = {row["speaker"] for row in train_rows}
    used_wavs = {row["wav_sha256"] for row in train_rows}
    items = defaultdict(list)
    clips = defaultdict(list)
    dialects = {}
    seen = set()
    ids = set()
    root = heldout.parent.resolve()
    for row in rows:
        if row["id"] in ids:
            raise ValueError(f'Duplicate held-out utterance ID: {row["id"]}')
        ids.add(row["id"])
        if row["speaker"] in training_speakers or row["wav_sha256"] in used_wavs:
            raise ValueError(f'Held-out recording overlaps training: {row["id"]}')
        if row["wav_sha256"] in seen:
            raise ValueError(f'Duplicate held-out audio: {row["id"]}')
        seen.add(row["wav_sha256"])
        path = (root / row["audio_filepath"]).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f'Recording path leaves the manifest directory: {row["id"]}')
        if sha256(path.read_bytes()).hexdigest() != row["wav_sha256"]:
            raise ValueError(f'Recording checksum mismatch: {row["id"]}')
        audio, rate = sf.read(path, dtype="float32")
        reference = spoken_text(row["text"])
        if rate != 16000 or audio.ndim != 1 or len(audio) == 0 or not reference:
            raise ValueError(f'Expected 16 kHz mono audio and a reviewed transcript: {row["id"]}')
        speaker = row["speaker"]
        items[speaker].append((audio, rate, reference))
        clips[speaker].append({
            "id": row["id"], "speaker": speaker, "reference": row["text"],
            "wav_sha256": row["wav_sha256"], "priority": row.get("priority"), "topic": row.get("topic"),
        })
        dialect = row.get("mvn_dialect")
        if dialect in ("mong-do", "mong-lenh", "other") and dialects.setdefault(speaker, dialect) != dialect:
            raise ValueError(f'Inconsistent self-reported dialect for held-out speaker: {speaker}')
    return items, dialects, clips


def prompt_priority(value):
    return "service" if value is True else "standard" if value is False else "unknown"


def beam_recognizer(model, hotwords, bpe):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(model / "tokens.txt"), encoder=str(model / "encoder.int8.onnx"),
        decoder=str(model / "decoder.int8.onnx"), joiner=str(model / "joiner.int8.onnx"),
        num_threads=2, sample_rate=16000, feature_dim=80, decoding_method="modified_beam_search",
        max_active_paths=4, modeling_unit="bpe", bpe_vocab=str(bpe), hotwords_file=str(hotwords),
        hotwords_score=1.5,
    )


def field_totals(metrics):
    totals = {field: sum(row[field] for row in metrics) for field in (
        "utterances", "word_edits", "reference_words", "character_edits",
        "reference_characters", "audio_seconds", "decode_seconds",
    )}
    totals["wer_pct"] = round(100 * totals["word_edits"] / totals["reference_words"], 2)
    totals["cer_pct"] = round(100 * totals["character_edits"] / totals["reference_characters"], 2)
    totals["rtf"] = round(totals["decode_seconds"] / totals["audio_seconds"], 4)
    return totals


def evaluate_field(args):
    items, dialects, references = verified_field_items(args.field_manifest, args.field_train_manifest)
    report = {
        "scope": "Desktop Zipformer on reviewed held-out WAVs. Speaker and WAV overlap are checked against "
                 "the supplied local training manifest. Field provenance and Android microphone behavior "
                 "are outside this check.",
        "heldout_manifest_sha256": file_sha256(args.field_manifest),
        "training_manifest_sha256": file_sha256(args.field_train_manifest),
        "heldout_speakers": len(items),
        "dialect_source": "Self-reported speaker profile; unknown includes recordings without a profile label.",
        "prompt_priority_source": "Recorder deck priority. Standard contains unprioritized prompts; unknown lacks a label.",
        "decoder": {"hotwords_sha256": file_sha256(args.hotwords), "bpe_vocab_sha256": file_sha256(args.bpe_vocab),
                    "method": "modified_beam_search", "max_active_paths": 4, "hotwords_score": 1.5,
                    "tail_pad_seconds": 0.5},
        "models": {},
    }
    for name, model in (("baseline", args.model_dir), ("candidate", args.candidate_model_dir)):
        if not model:
            continue
        model_path = Path(model)
        rec = beam_recognizer(model_path, args.hotwords, args.bpe_vocab)
        decoded = []
        by_speaker = {}
        for speaker, clips in items.items():
            metadata = references[speaker]

            def record(index, recognition, counts):
                decoded.append({**metadata[index], "recognition": recognition,
                                "word_edits": counts["word_edits"], "reference_words": counts["reference_words"]})

            by_speaker[speaker] = eval_config(f"{name} / {speaker}", rec, clips, 0.5, spoken_text,
                                              [prompt_priority(row["priority"]) for row in metadata], record)
        dialect_metrics = defaultdict(list)
        priority_metrics = defaultdict(list)
        for speaker, metrics in by_speaker.items():
            dialect_metrics[dialects.get(speaker, "unknown")].append(metrics)
            for priority, group in metrics["prompt_priority"].items():
                priority_metrics[priority].append(group)
        by_dialect = {dialect: {"speakers": len(metrics), **field_totals(metrics)}
                      for dialect, metrics in sorted(dialect_metrics.items())}
        by_priority = {priority: {"speakers": len(metrics), **field_totals(metrics)}
                       for priority, metrics in sorted(priority_metrics.items())}
        report["models"][name] = {"directory": str(model),
                                  "model_sha256": {file: file_sha256(model_path / file) for file in MODEL_FILES},
                                  "total": field_totals(list(by_speaker.values())),
                                  "speakers": by_speaker, "self_reported_dialects": by_dialect,
                                  "prompt_priority": by_priority, "rows": decoded}
    if "candidate" in report["models"]:
        before = report["models"]["baseline"]["total"]
        after = report["models"]["candidate"]["total"]
        report["delta_wer_percentage_points"] = round(after["wer_pct"] - before["wer_pct"], 2)
        report["delta_cer_percentage_points"] = round(after["cer_pct"] - before["cer_pct"], 2)
        baseline_groups = report["models"]["baseline"]["prompt_priority"]
        candidate_groups = report["models"]["candidate"]["prompt_priority"]
        report["delta_by_prompt_priority"] = {
            group: {
                "wer_percentage_points": round(results["wer_pct"] - baseline_groups[group]["wer_pct"], 2),
                "cer_percentage_points": round(results["cer_pct"] - baseline_groups[group]["cer_pct"], 2),
            }
            for group, results in candidate_groups.items()
        }
    args.out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir")
    ap.add_argument("--test-cuts", default="/home/adaptive/zipformer_hmong_vn_work/fbank_v2/cuts_TEST.jsonl.gz")
    ap.add_argument("--hotwords", default=ASR_ASSETS / "hotwords.txt")
    ap.add_argument("--bpe-vocab", default=ASR_ASSETS / "bpe.vocab")
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--field-manifest", type=Path, help="Reviewed heldout_asr_manifest.jsonl from the recorder importer")
    ap.add_argument("--field-train-manifest", type=Path, help="Training JSONL used for the speaker and audio split check")
    ap.add_argument("--candidate-model-dir", help="Optional second Zipformer INT8 export using the same BPE vocabulary")
    ap.add_argument("--label", default="V1")
    args = ap.parse_args()
    if args.field_manifest:
        args.model_dir = args.model_dir or (PROJECT / "hmong_zipformer_vn/onnx_release_v2")
        args.field_train_manifest = args.field_train_manifest or args.field_manifest.with_name("combined_asr_manifest.jsonl")
        args.out_json = args.out_json or args.field_manifest.with_name("field_asr_benchmark.json")
        inputs = {args.field_manifest.resolve(), args.field_train_manifest.resolve()}
        if args.out_json.resolve() in inputs:
            ap.error("--out-json must be separate from the input manifests")
        try:
            evaluate_field(args)
        except (ValueError, KeyError, OSError) as error:
            ap.error(str(error))
        return
    if args.field_train_manifest or args.candidate_model_dir:
        ap.error("--field-train-manifest and --candidate-model-dir require --field-manifest")

    from lhotse import CutSet
    args.model_dir = args.model_dir or (PROJECT / "hmong_zipformer_vn/onnx_release")
    args.out_json = args.out_json or (PROJECT / "hmong_zipformer_vn/benchmark_v1_results.json")

    cuts = CutSet.from_file(args.test_cuts)
    print(f"=== BENCHMARK {args.label} TRÊN {len(cuts)} CÂU HELD-OUT TEST (UNSEEN ARTICLES) ===", flush=True)
    items = preload_test_audio(cuts)

    enc = os.path.join(args.model_dir, "encoder.int8.onnx")
    dec = os.path.join(args.model_dir, "decoder.int8.onnx")
    joi = os.path.join(args.model_dir, "joiner.int8.onnx")
    tok = os.path.join(args.model_dir, "tokens.txt")

    rec_greedy = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=tok, encoder=enc, decoder=dec, joiner=joi,
        num_threads=8, sample_rate=16000, feature_dim=80, decoding_method="greedy_search",
    )
    rec_beam = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=tok, encoder=enc, decoder=dec, joiner=joi,
        num_threads=8, sample_rate=16000, feature_dim=80,
        decoding_method="modified_beam_search", max_active_paths=4,
        modeling_unit="bpe", bpe_vocab=str(args.bpe_vocab),
        hotwords_file=str(args.hotwords), hotwords_score=1.5,
    )

    results = [
        eval_config(f"{args.label} (No-Pad, greedy_search)", rec_greedy, items, tail_pad_sec=0.0),
        eval_config(f"{args.label} (Pad 0.5s, greedy_search)", rec_greedy, items, tail_pad_sec=0.5),
        eval_config(f"{args.label} (Pad 0.5s, Beam+Hotwords)", rec_beam, items, tail_pad_sec=0.5),
    ]
    with open(args.out_json, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[✓] Đã lưu kết quả benchmark tại: {args.out_json}")


if __name__ == "__main__":
    main()
