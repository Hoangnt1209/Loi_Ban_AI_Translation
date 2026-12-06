"""Run evaluation-only, provisional bilingual prompts through both Piper voices."""

import argparse
import json
import tempfile
from math import gcd
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import onnxruntime as ort
import soundfile as sf
from llama_cpp import Llama
from piper import PiperVoice
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, build_recognizers, file_sha256, read, summarize, system_prompt, translate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mvn-zip", type=Path, required=True)
    parser.add_argument("--vi-onnx", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scenes", type=Path, help="Conversation cards with turn IDs from the recording deck or probes")
    parser.add_argument("--stories", type=Path, help="Synthesize the listed sentences as one continuous recording")
    parser.add_argument("--wav-dir", type=Path, help="Keep the exact WAVs for listening or an Android replay")
    args = parser.parse_args()
    panel = Path(__file__).with_name("dialogue_probes.json")
    cases = read(panel)
    if args.scenes and args.stories:
        parser.error("Choose either individual scene turns or continuous stories")
    if args.scenes or args.stories:
        deck = read(ROOT / "hmong_recording_kit/remote/deck.json")["prompts"]
        by_id = {case["id"]: case for case in [*deck, *cases]}
        if args.stories:
            cases = [dict(id=card["id"], scene=card["scene"], turn=1, **{
                lang: " ".join(by_id[uid][lang] for uid in card["turns"])
                for lang in ("vi", "mvn")}) for card in read(args.stories)]
        else:
            cases = [dict(by_id[uid], scene=card["scene"], turn=i)
                     for card in read(args.scenes) for i, uid in enumerate(card["turns"], 1)]
        if len({case["id"] for case in cases}) != len(cases):
            raise ValueError("Duplicate turn ID in scene cards")
    if args.wav_dir:
        args.wav_dir.mkdir(parents=True, exist_ok=True)
    decoders, hashes = build_recognizers()
    gguf = ROOT / "qwen25_hmong_mvn_package/models/gguf/hmong-sailor2-1b-attention-merge-q8_0.gguf"
    model = Llama(model_path=str(gguf), n_ctx=1024, n_threads=8, n_batch=256, verbose=False)
    system = system_prompt()
    groups = {"vi": [], "mvn": []}
    with tempfile.TemporaryDirectory() as tmp:
        with ZipFile(args.mvn_zip) as archive:
            members = [n for n in archive.namelist() if n.endswith(".onnx")]
            if len(members) != 1:
                raise ValueError("Expected one Mông ONNX in this archive")
            for name in (members[0], members[0] + ".json"):
                (Path(tmp) / Path(name).name).write_bytes(archive.read(name))
        mvn_model = Path(tmp) / Path(members[0]).name
        ort.set_seed(29)
        voice_hashes = {}
        for lang, target, path in (("vi", "mvn", args.vi_onnx), ("mvn", "vi", mvn_model)):
            voice_hashes[lang] = dict(model=path.name, sha256=file_sha256(path),
                                      config_sha256=file_sha256(str(path) + ".json"))
            voice = PiperVoice.load(path)
            for case in cases:
                # The text-based Piper model was trained on lowercase characters.
                source = case[lang].lower() if lang == "mvn" else case[lang]
                chunks = list(voice.synthesize(source))
                wave = np.concatenate([chunk.audio_float_array for chunk in chunks])
                rate = voice.config.sample_rate
                divisor = gcd(rate, 16000)
                samples = resample_poly(wave, 16000//divisor, rate//divisor)
                if args.wav_dir:
                    sf.write(args.wav_dir / f"{lang}-{case['id']}.wav", samples, 16000, subtype="FLOAT")
                hyp = decoders[lang](samples)
                groups[lang].append(dict(id=case["id"], scene=case.get("scene"), turn=case.get("turn"),
                                         transcript=case[lang], asr=hyp,
                                         translation_reference=case[target], seconds=len(wave)/rate,
                                         from_transcript=translate(model, system, lang, case[lang]),
                                         from_audio=translate(model, system, lang, hyp)))
            del voice
    report = dict(scope="Synthetic Piper in both directions; provisional MVN references; diagnostic only.",
                  panel_sha256=file_sha256(panel), seed=29, voices=voice_hashes, asr_files=hashes,
                  gguf_sha256=file_sha256(gguf), summary=summarize(groups), rows=groups)
    if args.scenes or args.stories:
        report["scenes_sha256"] = file_sha256(args.scenes or args.stories)
        report["deck_sha256"] = file_sha256(ROOT / "hmong_recording_kit/remote/deck.json")
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
