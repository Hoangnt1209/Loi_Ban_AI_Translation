#!/usr/bin/env python3
"""Unified 10-Panel Edge AI Hmong ASR Benchmark (Accuracy + Real Edge Speed + Size).

Evaluates any Streaming Zipformer ONNX directory (Large 67MB vs Small 18MB vs future 54-ethnic bundles)
under exact Android production decoding (0 hotwords, NO RNN-LM, blank_penalty=0.0):
  [Edge Efficiency]
    - Total ONNX MB & Encoder MB
    - Real-Time Factor (RTF) & Avg/P95 Chunk Latency (ms) at num_threads=1 AND num_threads=4
  [Vietnamese Hmong Real-Field Accuracy - Zero-Leak]
    1. Opening12       (1-4w conversational greetings & proper name "Mùa Thị Cu")
    2. CaoBang76       (unseen real Cao Bang speakers)
    3. Market37        (unseen real rural market speech)
    4. Clean113        (combined CaoBang76 + Market37)
    5. Quiet -28dB     (low-volume distant speaker)
    6. Phone-Mic       (8kHz telephony bandpass + phone mic)
    7. Heavy-Reverb    (RT60=0.65s room reverberation)
    8. Silence/Noise10 (MUST be 0/10 hallucinations)
    9. ThaiKami-Eval80 (80 unseen real human Hmong Daw clips - recall & empty rate)
   10. PakornDaw50     (50 external HuggingFace Pakorn2112 real Hmong Daw clips - cross-dialect WER/CER)
"""
from __future__ import annotations

import argparse
import glob
import json
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "hmong_zipformer_vn"))
import eval_asr_v4_all as ev  # noqa: E402


def find_onnx(mdir: Path, prefix: str) -> str:
    for pat in (f"{prefix}.int8.onnx", f"*{prefix}*.int8.onnx", f"{prefix}.onnx", f"*{prefix}*.onnx"):
        c = sorted(mdir.glob(pat))
        if c:
            return str(c[0])
    raise FileNotFoundError(f"Missing {prefix} onnx in {mdir}")


def make_rec(mdir: Path, num_threads: int = 4, method: str = "modified_beam_search", bp: float = 0.0):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(mdir / "tokens.txt"),
        encoder=find_onnx(mdir, "encoder"),
        decoder=find_onnx(mdir, "decoder"),
        joiner=find_onnx(mdir, "joiner"),
        num_threads=num_threads,
        sample_rate=16000,
        feature_dim=80,
        decoding_method=method,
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


def edit_dist(a: list[str], b: list[str]) -> int:
    dp = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        ndp = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            ndp[j] = dp[j - 1] if x == y else 1 + min(dp[j], ndp[j - 1], dp[j - 1])
        dp = ndp
    return dp[-1]


def calc_wer_cer(refs: list[str], hyps: list[str]) -> tuple[float, float]:
    w_err = w_ref = c_err = c_ref = 0
    for r, h in zip(refs, hyps):
        rw, hw = r.lower().split(), h.lower().split()
        w_err += edit_dist(rw, hw)
        w_ref += len(rw)
        rc, hc = list(r.lower().replace(" ", "")), list(h.lower().replace(" ", ""))
        c_err += edit_dist(rc, hc)
        c_ref += len(rc)
    return 100.0 * w_err / max(1, w_ref), 100.0 * c_err / max(1, c_ref)


def bench_streaming_speed(mdir: Path, wavs: list[tuple[np.ndarray, int]], threads: int, method: str) -> dict:
    rec = make_rec(mdir, num_threads=threads, method=method, bp=0.0)
    # warmup
    s0 = rec.create_stream()
    s0.accept_waveform(16000, wavs[0][0][:16000])
    s0.input_finished()
    while rec.is_ready(s0):
        rec.decode_stream(s0)

    chunk_ms = []
    tot_dur = 0.0
    t0 = time.perf_counter()
    for w, sr in wavs:
        if sr != 16000:
            idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
            w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
        tot_dur += len(w) / 16000.0
        s = rec.create_stream()
        step = 2560  # 160ms streaming frame (exact Android WebView chunk)
        for i in range(0, len(w), step):
            c0 = time.perf_counter()
            s.accept_waveform(16000, w[i : i + step])
            while rec.is_ready(s):
                rec.decode_stream(s)
            dt_c = (time.perf_counter() - c0) * 1000.0
            if dt_c > 1.0:
                chunk_ms.append(dt_c)
        s.accept_waveform(16000, np.zeros(9600, np.float32))
        s.input_finished()
        while rec.is_ready(s):
            rec.decode_stream(s)
    wall = time.perf_counter() - t0
    return {
        "rtf": round(wall / max(1e-6, tot_dur), 4),
        "avg_chunk_ms": round(float(np.mean(chunk_ms)) if chunk_ms else 0.0, 2),
        "p95_chunk_ms": round(float(np.percentile(chunk_ms, 95)) if chunk_ms else 0.0, 2),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="List of tag=dir pairs")
    ap.add_argument("--method", default="modified_beam_search")
    ap.add_argument("--out", default="evaluation/daily_qa_round/edge_asr_benchmark.json")
    args = ap.parse_args()

    # 1. Opening12 probes (Piper VITS VOV4)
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
    open_wavs = []
    for ref, tin in open_probes:
        a = tts.generate(unicodedata.normalize("NFD", tin), sid=0, speed=1.0)
        open_wavs.append((ref, np.array(a.samples, dtype=np.float32), a.sample_rate))

    # 2. Real CaoBang76 + Market37 = Clean113 (+ Phone-Mic / Quiet / Heavy-Reverb)
    cb76 = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json")
    mk37 = ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
    clean113 = cb76 + mk37

    # 3. ThaiKami-Eval80 & PakornHmongDaw50
    tk80 = json.loads((ROOT / "vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))[198:278]
    pk50 = json.loads((ROOT / "evaluation/pakorn_hmong_daw_50/manifest.json").read_text(encoding="utf-8"))

    # Speed subset: 10 real ThaiKami wavs (~33s)
    speed_wavs = []
    for it in tk80[:10]:
        w, sr = sf.read(str(ROOT / it["wav"]), dtype="float32")
        if w.ndim > 1:
            w = w.mean(axis=1)
        speed_wavs.append((w, sr))

    # Silence / white-noise 10 clips
    rng = np.random.default_rng(12345)
    sil_clips = [np.zeros(16000 * d, np.float32) for d in (1, 2, 3, 4, 5)] + [
        (rng.standard_normal(16000 * d).astype(np.float32) * amp)
        for d, amp in [(2, 0.002), (2, 0.005), (3, 0.01), (3, 0.015), (4, 0.02)]
    ]

    report = {}
    for spec in args.models:
        tag, dstr = spec.split("=", 1)
        mdir = Path(dstr)
        enc_p = Path(find_onnx(mdir, "encoder"))
        tot_mb = sum(f.stat().st_size for f in mdir.glob("*.onnx")) / (1024 * 1024)
        enc_mb = enc_p.stat().st_size / (1024 * 1024)

        sp1 = bench_streaming_speed(mdir, speed_wavs, threads=1, method=args.method)
        sp4 = bench_streaming_speed(mdir, speed_wavs, threads=4, method=args.method)

        rec = make_rec(mdir, num_threads=8, method=args.method, bp=0.0)

        # Opening12
        o_refs, o_hyps = [], []
        for ref, w, sr in open_wavs:
            o_refs.append(ref)
            o_hyps.append(dec_wav(rec, w, sr))
        open_wer, _ = calc_wer_cer(o_refs, o_hyps)

        # Clean113 (CaoBang76, Market37) + Quiet + Phone-Mic + Heavy-Reverb
        def apply_quiet28(w: np.ndarray) -> np.ndarray:
            rms = float(np.sqrt(np.mean(w * w)) + 1e-8)
            target = 10.0 ** (-28.0 / 20.0)
            return np.clip(w * (target / rms), -1.0, 1.0).astype(np.float32)

        def apply_phone_mic(w: np.ndarray) -> np.ndarray:
            # Fast vectorized 8kHz telephony downsample + upsample + ~300Hz high-pass
            n = len(w)
            w8 = np.interp(np.linspace(0, n - 1, max(1, n // 2)), np.arange(n), w).astype(np.float32)
            w16 = np.interp(np.linspace(0, len(w8) - 1, n), np.arange(len(w8)), w8).astype(np.float32)
            # First-order high-pass (pre-emphasis) approximation, fully vectorized
            out = np.empty_like(w16)
            out[0] = w16[0]
            out[1:] = w16[1:] - 0.85 * w16[:-1]
            return np.clip(out * 0.90, -1.0, 1.0).astype(np.float32)

        def apply_heavy_reverb(w: np.ndarray) -> np.ndarray:
            # Deterministic exponential-decay concrete-hall RIR (RT60 ~ 0.65s)
            rng_r = np.random.default_rng(777)
            rir_len = int(16000 * 0.65)
            t = np.arange(rir_len, dtype=np.float32) / 16000.0
            rir = rng_r.standard_normal(rir_len).astype(np.float32) * np.exp(-6.91 * t / 0.65)
            rir[0] = 1.0
            rir /= np.sqrt(np.sum(rir * rir)) + 1e-8
            y = np.convolve(w, rir, mode="full")[: len(w)]
            return np.clip(y / (np.max(np.abs(y)) + 1e-8) * min(0.95, float(np.max(np.abs(w)) + 1e-4)), -1.0, 1.0).astype(np.float32)

        def eval_fixture(items, transform=None):
            rs, hs = [], []
            for _name, w, ref_txt in items:
                ww = w.astype(np.float32)
                if transform is not None:
                    ww = transform(ww)
                rs.append(ref_txt)
                hs.append(dec_wav(rec, ww, 16000))
            return calc_wer_cer(rs, hs)

        cb_wer, _ = eval_fixture(cb76)
        mk_wer, _ = eval_fixture(mk37)
        cl_wer, cl_cer = eval_fixture(clean113)
        q_wer, _ = eval_fixture(clean113, apply_quiet28)
        ph_wer, _ = eval_fixture(clean113, apply_phone_mic)
        rv_wer, _ = eval_fixture(clean113, apply_heavy_reverb)

        # Silence10
        sil_halluc = sum(1 for w in sil_clips if dec_wav(rec, w, 16000))

        # ThaiKami-Eval80
        tk_empty = 0
        tk_words = 0
        for it in tk80:
            w, sr = sf.read(str(ROOT / it["wav"]), dtype="float32")
            h = dec_wav(rec, w, sr)
            if not h:
                tk_empty += 1
            tk_words += len(h.split())

        # PakornHmongDaw50 (External cross-dialect Hmong Daw benchmark)
        pk_refs, pk_hyps = [], []
        for it in pk50:
            w, sr = sf.read(it["wav"], dtype="float32")
            pk_refs.append(it["mvn_ref"])
            pk_hyps.append(dec_wav(rec, w, sr))
        pk_wer, pk_cer = calc_wer_cer(pk_refs, pk_hyps)

        res = {
            "total_mb": round(tot_mb, 2),
            "encoder_mb": round(enc_mb, 2),
            "speed_1t": sp1,
            "speed_4t": sp4,
            "opening12_wer": round(open_wer, 2),
            "caobang76_wer": round(cb_wer, 2),
            "market37_wer": round(mk_wer, 2),
            "clean113_wer": round(cl_wer, 2),
            "clean113_cer": round(cl_cer, 2),
            "quiet28_wer": round(q_wer, 2),
            "phone_mic_wer": round(ph_wer, 2),
            "heavy_reverb_wer": round(rv_wer, 2),
            "silence10_halluc": sil_halluc,
            "thaikami80_empty": tk_empty,
            "thaikami80_avg_words": round(tk_words / len(tk80), 2),
            "pakorn_daw50_wer": round(pk_wer, 2),
            "pakorn_daw50_cer": round(pk_cer, 2),
        }
        report[tag] = res
        print(f"\n=== EDGE ASR BENCHMARK: {tag} ({tot_mb:.2f} MB | enc={enc_mb:.2f} MB) ===")
        print(f"  Speed 1-thread : RTF={sp1['rtf']:.4f} | chunk_avg={sp1['avg_chunk_ms']}ms | p95={sp1['p95_chunk_ms']}ms")
        print(f"  Speed 4-thread : RTF={sp4['rtf']:.4f} | chunk_avg={sp4['avg_chunk_ms']}ms | p95={sp4['p95_chunk_ms']}ms")
        print(f"  Opening12 WER  : {open_wer:.2f}% | CaoBang76={cb_wer:.2f}% | Market37={mk_wer:.2f}% | Clean113={cl_wer:.2f}% (CER {cl_cer:.2f}%)")
        print(f"  Field Stress   : Quiet-28dB={q_wer:.2f}% | Phone-Mic={ph_wer:.2f}% | Heavy-Reverb={rv_wer:.2f}% | Silence={sil_halluc}/10")
        print(f"  Real Human Daw : ThaiKami80 empty={tk_empty}/80 ({tk_words/len(tk80):.2f} w/clip) | PakornDaw50 WER={pk_wer:.2f}% / CER={pk_cer:.2f}%")

    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[✓] Saved benchmark report -> {out_p}")


if __name__ == "__main__":
    main()
