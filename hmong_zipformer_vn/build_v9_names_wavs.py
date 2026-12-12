#!/usr/bin/env python3
"""Generate clean multi-voice / multi-speed / VTLN-varied Hmong clan-name & Cao Bang locality WAVs
for Hmong ASR V9 (0 hotwords, 0 test leakage).

Why: In fbank_v8 (246,457 cuts), 'mùa' appeared only 33 times (0.013%), 'nguyễn huệ' 6 times,
'hòa an' 3 times, 'thạch an' 3 times, 'nguyên bình' 0 times, 'pác bó' 0 times!
We synthesize ~1,200 diverse utterances (0.5% of epoch) combining BOTH Hmong Voice-1 Piper TTS
and Vietnamese Piper TTS (for authentic Vietnamese-tone clan/place pronunciation) with speed
and slight pitch/formant variations, paired with 8x upsampling of REAL human clan/place cuts.
"""
from __future__ import annotations

import json
import random
import unicodedata
import wave
import zipfile
from pathlib import Path

import numpy as np
import sherpa_onnx

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
ASSETS = ROOT / "mobile_app_pkg" / "android" / "app" / "src" / "main" / "assets"
OUT_DIR = ROOT / "hmong_zipformer_vn" / "v9_names_wavs"

HMONG_NAMES = [
    "mùa thị cu", "mùa a páo", "mùa a dơ", "mùa thị nụ", "mùa thị ly", "mùa a sáng", "mùa thị mỷ",
    "giàng a páo", "giàng thị mỷ", "giàng a sính", "giàng thị súa", "giàng a tùng", "giàng a chư",
    "sùng a tùng", "sùng thị mỷ", "sùng a páo", "sùng a sính", "sùng thị dở", "sùng a lềnh",
    "lầu thị mỷ", "lầu a sính", "lầu a páo", "lầu thị súa", "lầu a chư", "lầu thị cu",
    "vàng a sính", "vàng thị súa", "vàng a páo", "vàng a tùng", "vàng thị mẩy", "vàng thị cu",
    "thào a chư", "thào a páo", "thào thị mỷ", "thào a sính", "thào thị súa", "thào a lềnh",
    "hầu a lềnh", "hầu a páo", "hầu thị mỷ", "hầu a sính", "hầu thị súa", "hầu a tùng",
    "lý văn páo", "lý thị mỷ", "lý a sính", "lý thị súa", "lý văn sính", "lý thị cu",
    "dương thị súa", "dương thị noọng", "dương văn páo", "dương a tùng", "dương thị mỷ",
    "chảo a sáng", "chảo thị mẩy", "tráng a pao", "tráng thị mỷ", "phàn thị mẩy", "phàn a sính",
    "vừ a dình", "vừ thị mỷ", "hờ a sính", "hờ thị súa", "cứ a páo", "lù a sính",
]

CAO_BANG_PLACES = [
    "xã nguyễn huệ huyện hòa an tỉnh cao bằng",
    "xã nguyễn huệ tỉnh cao bằng",
    "huyện hòa an tỉnh cao bằng",
    "huyện bảo lạc tỉnh cao bằng",
    "huyện bảo lâm tỉnh cao bằng",
    "huyện nguyên bình tỉnh cao bằng",
    "huyện hà quảng tỉnh cao bằng",
    "huyện trùng khánh tỉnh cao bằng",
    "huyện quảng hòa tỉnh cao bằng",
    "huyện thạch an tỉnh cao bằng",
    "huyện hạ lang tỉnh cao bằng",
    "khu di tích pác bó huyện hà quảng",
    "jok lũng luông xã nguyễn huệ",
    "jok co pheo xã nguyễn huệ",
    "jok lũng nặm xã nguyễn huệ",
    "jok công án xã nguyễn huệ",
    "jok đông sằng xã nguyễn huệ",
    "jok nà tấu tỉnh cao bằng",
    "jok ka liệng xã thụy hùng huyện thạch an",
    "xã ngọc đào huyện hà quảng tỉnh cao bằng",
    "tỉnh hà giang", "tỉnh lào cai", "thị xã sa pa", "huyện mù cang chải",
    "huyện mèo vạc", "huyện đồng văn", "tỉnh sơn la", "tỉnh điện biên", "tỉnh lai châu", "thành phố hà nội",
]

TEMPLATES_NAME = [
    "cur luz bê hu uô {name}",
    "nhoz jông cur luz bê hu uô {name}",
    "pos {name} nhoz {place}",
    "zơưv {name} nhoz {place}",
    "tix lâus {name} tuôx ntơưv {place}",
    "công an xã chơư {name} muk uô căn cước công dân",
    "{name} nhoz {place} tuôx đăng cir định danh điện tử",
    "cur zos {name} shông no cur nhoz {place}",
    "chuôz zis {name} nhoz {place} tu zus yis thiêz nhux",
    "côx puôk pâuz {name} nhoz {place}",
]

TEMPLATES_PLACE = [
    "cur zos công an {place}",
    "hnuz no pêz muk {place} chiê yax kriê pháp luật",
    "cur txix {place} tuôx hà nội",
    "pox nhuôs nhoz {place} đăng cir tạm trú",
    "txox cêr muk {place} ntêr pêk tsơưs cây số",
]


def resample_16k(x: np.ndarray, sr: int, pitch_factor: float = 1.0) -> np.ndarray:
    eff_sr = sr * pitch_factor
    n_out = max(1, int(round(len(x) * 16000.0 / eff_sr)))
    return np.interp(
        np.linspace(0.0, 1.0, n_out, endpoint=False),
        np.linspace(0.0, 1.0, len(x), endpoint=False),
        x,
    ).astype(np.float32)


def write_wav16(path: Path, x: np.ndarray):
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    if peak > 0.92:
        x = x * (0.90 / peak)
    pcm = np.clip(x * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    hm_tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(ASSETS / "vits" / "model.onnx"),
                tokens=str(ASSETS / "vits" / "tokens.txt"),
                data_dir="", noise_scale=0.50, noise_scale_w=0.65, length_scale=0.98,
            ), num_threads=4,
        )
    ))
    espeak_out = Path(r"C:\Users\Admin\.gemini\antigravity\brain\930ca253-2035-4473-b04b-e2b9ed1dd0eb\scratch\espeak_tmp")
    if not (espeak_out / "phontab").exists() and not (espeak_out / "espeak-ng-data" / "phontab").exists():
        espeak_out.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ASSETS / "vits_vi" / "espeak-ng-data.zip", "r") as zf:
            zf.extractall(espeak_out)
    espeak_dir = espeak_out / "espeak-ng-data" if (espeak_out / "espeak-ng-data" / "phontab").exists() else espeak_out
    vi_tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(ASSETS / "vits_vi" / "model.onnx"),
                tokens=str(ASSETS / "vits_vi" / "tokens.txt"),
                data_dir=str(espeak_dir), noise_scale=0.50, noise_scale_w=0.65, length_scale=1.0,
            ), num_threads=4,
        )
    ))

    rng = random.Random(20260409)
    items = []
    # 1. Hmong-TTS full sentences covering ALL 66 names x diverse templates & places (2x each with varied speed/pitch)
    for name in HMONG_NAMES:
        for rep in range(3):
            tpl = rng.choice(TEMPLATES_NAME)
            place = rng.choice(CAO_BANG_PLACES)
            text = tpl.format(name=name, place=place)
            # Also add explicit short self-intro for every name on rep==0
            if rep == 0:
                text = f"cur luz bê hu uô {name}"
            items.append(("hm", text))

    # 2. Hmong-TTS place sentences (4x per Cao Bang / Northern place)
    for place in CAO_BANG_PLACES:
        for tpl in TEMPLATES_PLACE:
            items.append(("hm", tpl.format(place=place)))

    # 3. Vietnamese-TTS pure proper names & place phrases (authentic Vietnamese tones for clan/place names!)
    for name in HMONG_NAMES:
        items.append(("vi", name))
        items.append(("vi", f"{name}, {rng.choice(CAO_BANG_PLACES[:12])}"))
    for place in CAO_BANG_PLACES:
        # Strip 'jok ' so VI TTS speaks clean Vietnamese locality names too
        vi_place = place.replace("jok ", "xóm ")
        items.append(("vi", vi_place))

    # Extra focus on Mùa Thị Cu & Cao Bằng core places
    for extra in [
        ("hm", "cur luz bê hu uô mùa thị cu"),
        ("hm", "pos mùa thị cu nhoz xã nguyễn huệ huyện hòa an tỉnh cao bằng"),
        ("hm", "mùa thị cu tuôx công an xã nguyễn huệ"),
        ("hm", "nhoz jông cur luz bê hu uô mùa thị cu"),
        ("vi", "mùa thị cu"),
        ("vi", "bà mùa thị cu ở xã nguyễn huệ huyện hòa an tỉnh cao bằng"),
    ]:
        for _ in range(3):
            items.append(extra)

    manifest_path = OUT_DIR / "manifest_v9_names.jsonl"
    written = 0
    with manifest_path.open("w", encoding="utf-8") as mf:
        for idx, (engine, text) in enumerate(items):
            spd = rng.uniform(0.88, 1.12)
            pitch = rng.uniform(0.93, 1.07)
            if engine == "hm":
                t_in = unicodedata.normalize("NFD", text.replace("côx", "cox")).lower()
                a = hm_tts.generate(t_in, sid=0, speed=spd)
            else:
                a = vi_tts.generate(text, sid=0, speed=spd)
            x = np.asarray(a.samples, dtype=np.float32)
            if len(x) < 1600:
                continue
            w16 = resample_16k(x, a.sample_rate, pitch_factor=pitch)
            # Clean label: lowercase MVN / Vietnamese without punctuation
            label = text.replace(",", "").strip().lower()
            wav_p = OUT_DIR / f"v9n_{idx:04d}.wav"
            write_wav16(wav_p, w16)
            mf.write(json.dumps({
                "id": f"v9n_{idx:04d}",
                "wav": str(wav_p),
                "text": label,
                "dur": round(len(w16) / 16000.0, 3),
                "engine": engine,
            }, ensure_ascii=False) + "\n")
            written += 1
            if written % 150 == 0:
                print(f"  [v9_names] synthesized {written}/{len(items)} clips...", flush=True)
    print(f"[✓] Synthesized {written} multi-voice name/place clips -> {manifest_path}", flush=True)


if __name__ == "__main__":
    main()
