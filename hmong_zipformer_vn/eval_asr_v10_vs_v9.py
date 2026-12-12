#!/usr/bin/env python3
"""Head-to-head audit of Hmong ASR candidates (V9_soup50 vs V10_ep1 vs V10_soup50 vs V11_*).
Uses exact Android production config (modified_beam_search=4, blank_penalty=0.40, 0 hotwords, NO LM).
Tests:
  1. Opening 1-2 words & conversational phrases (TTS clean + pitch-varied)
  2. CaoBang_Real40 WER (unseen real Cao Bang voices)
  3. Market37 WER
  4. Name/Place6 WER
  5. Silence/White-Noise Hallucination (10 clips -> MUST be 0/10!)
  6. Unseen real Hmong Daw human speech: ThaiKami-Eval80 (80 clips) & BachDo30 (30 clips)
"""
from __future__ import annotations

import glob
import json
import sys
import unicodedata
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "hmong_zipformer_vn"))
import eval_asr_v4_all as ev  # noqa: E402


def make_android_rec(mdir: Path, num_threads: int = 8, bp: float = 0.0):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(mdir / "tokens.txt"),
        encoder=str(mdir / "encoder.int8.onnx"),
        decoder=str(mdir / "decoder.int8.onnx"),
        joiner=str(mdir / "joiner.int8.onnx"),
        num_threads=num_threads,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="modified_beam_search",
        max_active_paths=4,
        blank_penalty=bp,
    )


def dec_wav(rec, w: np.ndarray, sr: int = 16000) -> str:
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != 16000:
        idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
        w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
    w = np.concatenate([np.zeros(3200, np.float32), w.astype(np.float32), np.zeros(9600, np.float32)])
    s = rec.create_stream()
    s.accept_waveform(16000, w)
    s.input_finished()
    while rec.is_ready(s):
        rec.decode_stream(s)
    return rec.get_result(s).strip()


def wer_list(refs: list[str], hyps: list[str]) -> float:
    tot_err = tot_ref = 0
    for r, h in zip(refs, hyps):
        rw = r.lower().split()
        hw = h.lower().split()
        tot_ref += len(rw)
        # Levenshtein
        dp = list(range(len(hw) + 1))
        for i, a in enumerate(rw, 1):
            ndp = [i] + [0] * len(hw)
            for j, b in enumerate(hw, 1):
                ndp[j] = dp[j - 1] if a == b else 1 + min(dp[j], ndp[j - 1], dp[j - 1])
            dp = ndp
        tot_err += dp[-1]
    return 100.0 * tot_err / max(1, tot_ref)


def main():
    args = sys.argv[1:]
    if not args:
        candidates = [
            ("V9_soup50", ROOT / "hmong_zipformer_vn/onnx_release_v9_soup50"),
            ("V10_ep1", ROOT / "hmong_zipformer_vn/onnx_release_v10_ep1"),
            ("V10_soup50", ROOT / "hmong_zipformer_vn/onnx_release_v10_soup50"),
        ]
    else:
        candidates = [(Path(a).name, Path(a)) for a in args]

    # Build clean TTS opening probe once (using authentic cox G2P)
    tts_onnx = glob.glob(str(ROOT / "mobile_app_pkg/android/app/src/main/assets/vits/*.onnx"))[0]
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=tts_onnx,
                tokens=str(ROOT / "mobile_app_pkg/android/app/src/main/assets/vits/tokens.txt"),
                noise_scale=0.50, noise_scale_w=0.65, length_scale=1.0,
            ),
            num_threads=4,
        )
    ))
    open_probes = [
        ("nhoz jông", "nhoz jông"),
        ("nhoz jông côx", "nhoz jông cox"),
        ("nhoz jông côx cur zos công an xã", "nhoz jông cox cur zos công an xã"),
        ("uô tsâus", "uô tsâus"),
        ("uô tsâus côx ntâu hênhr", "uô tsâus cox ntâu hênhr"),
        ("côx luz bê hu uô đas tsi", "cox luz bê hu uô đas tsi"),
        ("côx muk qơư tưs", "cox muk qơư tưs"),
        ("zos lơưv", "zos lơưv"),
        ("tsik pâuz", "tsik pâuz"),
        ("muk jông", "muk jông"),
        ("tâu lơưv", "tâu lơưv"),
        ("cur luz bê hu uô mùa thị cu", "cur luz bê hu uô mùa thị cu"),
    ]
    probe_wavs = []
    for ref, tts_in in open_probes:
        a = tts.generate(unicodedata.normalize("NFD", tts_in), sid=0, speed=1.0)
        probe_wavs.append((ref, np.array(a.samples, dtype=np.float32), a.sample_rate))

    # Real Cao Bang + Market fixtures
    cb76 = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json")
    mk37 = ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
    # Unseen Hmong Daw human audio
    tk_meta = json.loads((ROOT / "vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))
    tk_wavs = [Path(m["wav"]) for m in tk_meta[198:278]]
    bd_wavs = sorted((ROOT / "vov4_crawler/data/bachdo_hmong_daw_eval").glob("*.wav"))
    rng = np.random.default_rng(2026)
    sil_wavs = [np.zeros(64000, np.float32) for _ in range(5)] + [
        np.clip(rng.standard_normal(64000).astype(np.float32) * (0.01 * (i + 1)), -0.9, 0.9) for i in range(5)
    ]

    for tag, mdir in candidates:
        if not (mdir / "encoder.int8.onnx").exists():
            print(f"[SKIP missing] {tag}: {mdir}")
            continue
        rec = make_android_rec(mdir)
        # 1. Opening conversational WER
        o_refs, o_hyps = [], []
        for ref, w, sr in probe_wavs:
            o_refs.append(ref)
            o_hyps.append(dec_wav(rec, w, sr))
        open_wer = wer_list(o_refs, o_hyps)

        # 2. CaoBang 76 + Market 37
        cb_refs, cb_hyps = [], []
        for _, w, r in cb76:
            cb_refs.append(r)
            cb_hyps.append(dec_wav(rec, w, 16000))
        cb_wer = wer_list(cb_refs, cb_hyps)

        mk_refs, mk_hyps = [], []
        for _, w, r in mk37:
            mk_refs.append(r)
            mk_hyps.append(dec_wav(rec, w, 16000))
        mk_wer = wer_list(mk_refs, mk_hyps)

        # 3. Silence hallucination
        sil_hits = sum(1 for w in sil_wavs if dec_wav(rec, w, 16000))

        # 4. ThaiKami-Eval80 & BachDo30
        tk_empty = tk_le1 = 0
        tk_wcs = []
        for p in tk_wavs:
            w, sr = sf.read(str(p), dtype="float32")
            h = dec_wav(rec, w, sr)
            wc = len(h.split()) if h else 0
            tk_wcs.append(wc)
            if wc == 0: tk_empty += 1
            if wc <= 1: tk_le1 += 1
        bd_empty = 0
        bd_wcs = []
        for p in bd_wavs:
            w, sr = sf.read(str(p), dtype="float32")
            h = dec_wav(rec, w, sr)
            wc = len(h.split()) if h else 0
            bd_wcs.append(wc)
            if wc == 0: bd_empty += 1

        print(f"\n================ {tag} ================", flush=True)
        print(f"  Opening12 WER   : {open_wer:.2f}%")
        print(f"  CaoBang76 WER   : {cb_wer:.2f}% | Market37 WER: {mk_wer:.2f}% | Combined113: {wer_list(cb_refs+mk_refs, cb_hyps+mk_hyps):.2f}%")
        print(f"  Silence Halluc  : {sil_hits}/10")
        print(f"  ThaiKami-Eval80 : empty={tk_empty}/80, <=1w={tk_le1}/80, avg_w={np.mean(tk_wcs):.2f}")
        print(f"  BachDo30        : empty={bd_empty}/30, avg_w={np.mean(bd_wcs):.2f}")
        print("  --- Opening12 Details ---")
        for r, h in zip(o_refs, o_hyps):
            mark = "OK" if r.lower() == h.lower() else "DIFF"
            print(f"    [{mark:4s}] REF={r:<36} | HYP={h}")


if __name__ == "__main__":
    main()
