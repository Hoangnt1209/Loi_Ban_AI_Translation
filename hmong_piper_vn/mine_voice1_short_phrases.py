#!/usr/bin/env python3
"""
Extract original 4,971 Voice-1 9h WAVs from hmong_voice1_tts_data_2026-11-29_v2.zip (untouched!)
AND mine 100%-exact same-speaker short 2-5 word phrase slices bounded by natural interior pauses,
strictly gated by ASR V4 exact contiguous substring match (CER == 0.0%) against the clip's ground-truth text!
"""
import json
import math
import pathlib
import re
import time
import unicodedata
import zipfile

import numpy as np
import sherpa_onnx
import soundfile as sf
from scipy.signal import resample_poly

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
PIPER_DIR = ROOT / "hmong_piper_vn"
VOICE1_ZIP = PIPER_DIR / "hmong_voice1_tts_data_2026-11-29_v2.zip"
ASR_DIR = ROOT / "mobile_app_pkg/android/app/src/main/assets/zipformer"
OUT_DIR = PIPER_DIR / "dataset_voice1_v4_short"
ORIG_WAV_DIR = OUT_DIR / "wav_orig"
SHORT_WAV_DIR = OUT_DIR / "wav_short"

HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]


def hmong_int(n: int) -> str:
    if n < 0:
        return "âm " + hmong_int(-n)
    if n < 10:
        return HMONG_DIGITS[n]
    if n < 20:
        return "câuv" if n == 10 else f"câuv {HMONG_DIGITS[n - 10]}"
    if n < 100:
        t, u = divmod(n, 10)
        return f"{HMONG_DIGITS[t]} câuv" if u == 0 else f"{HMONG_DIGITS[t]} câuv {HMONG_DIGITS[u]}"
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0:
            return f"{HMONG_DIGITS[h]} pua"
        if r < 10:
            return f"{HMONG_DIGITS[h]} pua xông {HMONG_DIGITS[r]}"
        return f"{HMONG_DIGITS[h]} pua {hmong_int(r)}"
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return f"{hmong_int(k)} cxênhz" if r == 0 else f"{hmong_int(k)} cxênhz {hmong_int(r)}"
    return " ".join(HMONG_DIGITS[int(ch)] for ch in str(n))


def normalize_piper_text(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").strip()
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b", r"\1\2\3", s)
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    s = re.sub(r"(\d+)\s*%", lambda m: f"{hmong_int(int(m.group(1)))} fênhv pua", s)
    s = re.sub(r"(\d+),(\d+)", lambda m: f"{hmong_int(int(m.group(1)))} phẩy {hmong_int(int(m.group(2)))}", s)
    s = re.sub(r"\b(\d{1,6})\b", lambda m: hmong_int(int(m.group(1))), s)
    s = s.replace("“", "").replace("”", "").replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def norm_words(s: str) -> list[str]:
    s = unicodedata.normalize("NFC", (s or "").lower())
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    return [w for w in s.split() if w]


def find_pause_chunks(x: np.ndarray, sr: int) -> list[tuple[int, int]]:
    """Split waveform at genuine interior silence pauses (frame RMS < 0.012 for >= 120ms)."""
    frame = int(0.02 * sr)  # 20ms frames
    n_frames = len(x) // frame
    if n_frames < 20:
        return []
    rms = np.sqrt(np.mean(x[:n_frames * frame].reshape(n_frames, frame) ** 2, axis=1))
    silent = rms < 0.012

    # Find speech islands separated by >= 6 silent frames (120ms)
    chunks = []
    in_speech = False
    start_f = 0
    sil_run = 0
    for i in range(n_frames):
        if not silent[i]:
            if not in_speech:
                start_f = i
                in_speech = True
            sil_run = 0
        else:
            if in_speech:
                sil_run += 1
                if sil_run >= 6:
                    end_f = i - sil_run + 1
                    s_idx = max(0, (start_f - 2) * frame)
                    e_idx = min(len(x), (end_f + 2) * frame)
                    dur = (e_idx - s_idx) / sr
                    if 0.42 <= dur <= 2.30:
                        chunks.append((s_idx, e_idx))
                    in_speech = False
                    sil_run = 0
    if in_speech:
        s_idx = max(0, (start_f - 2) * frame)
        e_idx = len(x)
        dur = (e_idx - s_idx) / sr
        if 0.42 <= dur <= 2.30:
            chunks.append((s_idx, e_idx))
    return chunks


def decode_asr(recog, x22: np.ndarray, sr: int) -> str:
    g = math.gcd(sr, 16000)
    w16 = resample_poly(x22, 16000 // g, sr // g).astype(np.float32)
    s = recog.create_stream()
    s.accept_waveform(16000, w16)
    s.accept_waveform(16000, np.zeros(int(0.45 * 16000), dtype=np.float32))
    s.input_finished()
    while recog.is_ready(s):
        recog.decode_stream(s)
    return recog.get_result(s).strip()


def exact_contiguous_span(hyp_words: list[str], ref_words: list[str]) -> bool:
    lh, lr = len(hyp_words), len(ref_words)
    if lh == 0 or lh > lr:
        return False
    for i in range(lr - lh + 1):
        if ref_words[i:i + lh] == hyp_words:
            return True
    return False


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ORIG_WAV_DIR.mkdir(parents=True, exist_ok=True)
    SHORT_WAV_DIR.mkdir(parents=True, exist_ok=True)

    recog = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(ASR_DIR / "tokens.txt"),
        encoder=str(ASR_DIR / "encoder.int8.onnx"),
        decoder=str(ASR_DIR / "decoder.int8.onnx"),
        joiner=str(ASR_DIR / "joiner.int8.onnx"),
        num_threads=8,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="greedy_search",
    )

    t0 = time.perf_counter()
    orig_rows = []
    short_rows = []
    cand_chunks = 0
    seen_short_text = {}

    with zipfile.ZipFile(VOICE1_ZIP) as zf:
        keep_ids = set(zf.read("vov4_crawler/data/segments_daily/tts_keep_ids.txt").decode("utf-8").splitlines())
        segs = [json.loads(l) for l in zf.read("vov4_crawler/data/segments_daily/segments.jsonl").decode("utf-8").splitlines() if l.strip()]
        kept = [s for s in segs if s["id"] in keep_ids]
        print(f"[*] Processing {len(kept):,} original Voice-1 9h segments...", flush=True)

        for idx, seg in enumerate(kept, 1):
            cid = seg["id"]
            arc_path = f"vov4_crawler/data/segments_daily/wav22/{cid}.wav"
            if arc_path not in zf.namelist():
                continue
            orig_p = ORIG_WAV_DIR / f"{cid}.wav"
            if not orig_p.exists():
                orig_p.write_bytes(zf.read(arc_path))

            norm_txt = normalize_piper_text(seg["text"])
            orig_rows.append((f"wav_orig/{cid}.wav", norm_txt))
            ref_ws = norm_words(norm_txt)

            # Mine pause-bounded 2-5 word slices from the exact same Voice-1 WAV!
            x, sr = sf.read(str(orig_p), dtype="float32", always_2d=True)
            mono = x[:, 0]
            chunks = find_pause_chunks(mono, sr)
            for ci, (s_i, e_i) in enumerate(chunks):
                cand_chunks += 1
                sub = mono[s_i:e_i].copy()
                # Smooth 15ms edge fade so zero clicks
                fn = min(len(sub) // 4, int(0.015 * sr))
                if fn > 0:
                    sub[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
                    sub[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
                hyp = decode_asr(recog, sub, sr)
                h_ws = norm_words(hyp)
                if 2 <= len(h_ws) <= 5 and exact_contiguous_span(h_ws, ref_ws):
                    phrase = " ".join(h_ws) + "."
                    # Cap identical phrases at max 3 copies for lexical diversity
                    if seen_short_text.get(phrase, 0) >= 3:
                        continue
                    seen_short_text[phrase] = seen_short_text.get(phrase, 0) + 1
                    sid = f"{cid}_s{ci}"
                    sp = SHORT_WAV_DIR / f"{sid}.wav"
                    sf.write(str(sp), sub, sr)
                    short_rows.append((f"wav_short/{sid}.wav", phrase, round(len(sub) / sr, 2), len(h_ws)))

            if idx % 1000 == 0 or idx == len(kept):
                print(f"  [{idx:,}/{len(kept):,}] cand_chunks={cand_chunks:,} | exact_short_kept={len(short_rows):,} ({time.perf_counter()-t0:.1f}s)", flush=True)

    # Write manifest
    meta_p = OUT_DIR / "metadata_v4_short.jsonl"
    with meta_p.open("w", encoding="utf-8") as f:
        for rel, txt in orig_rows:
            f.write(json.dumps({"wav": rel, "text": txt, "kind": "orig_9h"}, ensure_ascii=False) + "\n")
        for rel, txt, dur, wc in short_rows:
            f.write(json.dumps({"wav": rel, "text": txt, "kind": "short_slice", "dur": dur, "words": wc}, ensure_ascii=False) + "\n")

    wc_dist = {w: sum(1 for r in short_rows if r[3] == w) for w in (2, 3, 4, 5)}
    print(f"\n[✓] DONE! orig_9h={len(orig_rows):,} | exact_0CER_short_slices={len(short_rows):,} | word_dist={wc_dist}", flush=True)
    for r in short_rows[:12]:
        print(f"  sample: {r[0]} ({r[2]}s, {r[3]}w) -> {r[1]}")


if __name__ == "__main__":
    main()
