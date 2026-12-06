"""Replay existing development fixtures through the bare Zipformer and Sailor2 models.

Run from any directory with --output FILE. Supply --gguf to compare another
checkpoint. This is a regression panel with known historical exposure.
"""

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from llama_cpp import Llama
from rapidfuzz.distance import Levenshtein
from sacrebleu.metrics import CHRF
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "vov4_crawler/data"
ASSETS = ROOT / "mobile_app_pkg/android/app/src/main/assets"
sys.path.insert(0, str(ROOT / "hmong_zipformer_vn"))
from benchmark_asr import beam_recognizer, file_sha256, spoken_text

sys.path.insert(0, str(DATA / "asr_vietnamese_reference"))
from benchmark_vietnamese_models import zipformer


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def fixtures():
    vi = DATA / "asr_vietnamese_reference"
    for row in read(vi / "fixture.json"):
        yield "vi", "FLEURS", row["id"], ROOT / row["wav"], row["reference"], None
    services = vi / "service_pair_replay"
    for row in read(services / "android_replay.json")["rows"]:
        yield "vi", "Piper", row["id"], services / (row["id"] + ".wav"), row["reference"], row["expected"]
    for row in read(DATA / "vov4_paired_broadcast_facts_android_replay.json")["cases"]:
        wav = DATA / "segments/wav16" / (row["id"] + ".wav")
        if file_sha256(wav) != row["sourceAudioSha256"]:
            raise ValueError(f"Audio does not match paired reference: {wav}")
        yield "mvn", "VOV4", row["id"], wav, row["referenceMvn"], row["referenceVi"]


def vietnamese_files(comparison=None):
    if comparison:
        return [comparison / f"{part}-epoch-11-avg-2.int8.onnx" for part in
                ("encoder", "decoder", "joiner")] + [comparison / "tokens.txt"]
    return [ASSETS / "zipformer_vi" / name for name in
            ("encoder.int8.onnx", "decoder.onnx", "joiner.int8.onnx", "tokens.txt")]


def build_recognizers(mvn_model=None, use_hotwords=True, vi_model=None):
    mvn_model = Path(mvn_model or ROOT / "hmong_zipformer_vn/onnx_release_v2").resolve()
    vi_files = vietnamese_files(vi_model)
    hotwords = ASSETS / "zipformer/hotwords.txt"
    mvn = beam_recognizer(mvn_model, hotwords if use_hotwords else "", ASSETS / "zipformer/bpe.vocab")
    vi = zipformer(*vi_files)

    def recognize_mvn(samples):
        stream = mvn.create_stream()
        stream.accept_waveform(16000, samples)
        stream.accept_waveform(16000, np.zeros(8000, dtype=np.float32))
        stream.input_finished()
        while mvn.is_ready(stream):
            mvn.decode_stream(stream)
        return mvn.get_result(stream).strip()

    files = [*mvn_model.glob("*.int8.onnx"), mvn_model / "tokens.txt",
             *vi_files,
             ASSETS / "zipformer/bpe.vocab"]
    if use_hotwords:
        files.append(hotwords)
    return {"vi": vi, "mvn": recognize_mvn}, {
        (p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else f"{p.parent.name}/{p.name}"):
        file_sha256(p) for p in files
        if p in vi_files or "epoch-" not in p.name}


def system_prompt():
    js = (ROOT / "mobile_app_pkg/js/services/translatorService.js").read_text(encoding="utf8")
    declaration = js.split("const MVN_SYSTEM_PROMPT =", 1)[1].split(";", 1)[0]
    return "".join(json.loads(s) for s in re.findall(r'"(?:\\.|[^"\\])*"', declaration))


def translate(model, system, lang, source):
    if not source.strip():
        return ""
    instruction = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                   if lang == "vi" else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
    prompt = (f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{instruction}\n"
              f"{source}<|im_end|>\n<|im_start|>assistant\n")
    return model(prompt, temperature=0, max_tokens=160,
                 stop=["<|im_end|>", "<|endoftext|>"])["choices"][0]["text"].strip()


def summarize(rows):
    result = {}
    for dataset, group in rows.items():
        words = chars = word_errors = char_errors = 0
        for row in group:
            ref, hyp = (spoken_text(row[k]) for k in ("transcript", "asr"))
            words += len(ref.split())
            word_errors += Levenshtein.distance(ref.split(), hyp.split())
            chars += len(ref.replace(" ", ""))
            char_errors += Levenshtein.distance(ref.replace(" ", ""), hyp.replace(" ", ""))
        summary = dict(n=len(group), words=words, word_edits=word_errors, characters=chars,
                       character_edits=char_errors, wer=100*word_errors/words, cer=100*char_errors/chars)
        paired = [r for r in group if r["translation_reference"] and "from_audio" in r]
        if paired:
            refs = [[r["translation_reference"] for r in paired]]
            for key in ("from_transcript", "from_audio"):
                summary[key + "_chrF"] = CHRF().corpus_score([r[key] for r in paired], refs).score
        result[dataset] = summary
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--gguf", type=Path, default=ROOT /
                        "qwen25_hmong_mvn_package/models/gguf/hmong-sailor2-1b-attention-merge-q8_0.gguf")
    parser.add_argument("--scene-panel", type=Path, help="Replay WAVs saved by synthetic_dialogue.py")
    parser.add_argument("--wav-dir", type=Path)
    parser.add_argument("--snr", type=float, help="Mix recorded ESC-50 noise at this dB SNR")
    parser.add_argument("--mvn-model", type=Path, help="Alternative Mông Zipformer ONNX directory")
    parser.add_argument("--vi-zipformer-150m", type=Path, help="Alternative Vietnamese 150M Zipformer directory")
    parser.add_argument("--asr-only", action="store_true")
    parser.add_argument("--language", choices=("vi", "mvn"), help="Evaluate one source language")
    parser.add_argument("--without-hotwords", action="store_true", help="Disable only the Mông static hotword file")
    args = parser.parse_args()
    if bool(args.scene_panel) != bool(args.wav_dir):
        parser.error("--scene-panel and --wav-dir must be supplied together")
    if args.scene_panel:
        rows = read(args.scene_panel)["rows"]
        items = [(lang, lang, r["id"], args.wav_dir / f"{lang}-{r['id']}.wav",
                  r["transcript"], r["translation_reference"]) for lang in rows for r in rows[lang]]
    else:
        items = fixtures()
    if args.language:
        items = [row for row in items if row[0] == args.language]
    decoders, fingerprints = build_recognizers(args.mvn_model, use_hotwords=not args.without_hotwords,
                                              vi_model=args.vi_zipformer_150m)
    system = system_prompt()
    model = None if args.asr_only else Llama(model_path=str(args.gguf), n_ctx=1024, n_threads=8, n_batch=256, verbose=False)
    groups = defaultdict(list)
    noise_sources = []
    if args.snr is not None:
        from benchmark_recorded_noise import load_noise
        noise_samples, noise_sources = load_noise(("1",))
    for index, (lang, dataset, uid, wav, ref, target) in enumerate(items):
        samples, rate = sf.read(wav, dtype="float32", always_2d=True)
        samples = samples.mean(axis=1)
        if rate != 16000:
            divisor = gcd(rate, 16000)
            samples = resample_poly(samples, 16000//divisor, rate//divisor)
        row = dict(id=uid, lang=lang, audio=wav.relative_to(ROOT).as_posix() if wav.is_relative_to(ROOT) else wav.name,
                   sha256=file_sha256(wav), transcript=ref, translation_reference=target)
        if noise_sources:
            noise = noise_sources[index % len(noise_sources)]
            recording = noise_samples[noise["filename"]]
            offset = (1000 * index) % len(recording)
            times = np.arange(len(samples))
            segment = np.take(recording, times + offset, mode="wrap")
            if np.max(np.abs(segment)) < 1e-4:
                offset = int(np.argmax(np.abs(recording)))
                segment = np.take(recording, times + offset, mode="wrap")
            energy = np.linalg.norm(segment.astype("float64"))
            if energy == 0:
                raise ValueError(f"Silent noise track: {noise['filename']}")
            mixed = samples + segment * (np.linalg.norm(samples) / energy * 10**(-args.snr / 20))
            samples = (mixed / max(1., np.max(np.abs(mixed)))).astype("float32")
            if not np.isfinite(samples).all():
                raise ValueError(f"Invalid noisy waveform: {uid}")
            row["noise"] = noise["filename"]
            row["noise_offset"] = offset
        hyp = row["asr"] = decoders[lang](samples)
        if target and model is not None:
            row["from_transcript"] = translate(model, system, lang, ref)
            row["from_audio"] = translate(model, system, lang, hyp)
        groups[dataset].append(row)
    summary = summarize(groups)
    report = dict(scope="Historical diagnostic fixtures. Bare models, CPU, no LoRA or app routing.",
                  gguf=args.gguf.name if model else None, gguf_sha256=file_sha256(args.gguf) if model else None,
                  asr_files=fingerprints, mvn_hotwords=not args.without_hotwords,
                  system_prompt_sha256=hashlib.sha256(system.encode()).hexdigest(),
                  snr_db=args.snr, noise_sources=noise_sources, summary=summary, rows=groups)
    pending = args.output.with_suffix(".tmp")
    pending.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    pending.replace(args.output)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
