#!/usr/bin/env python3
"""
Comprehensive 7-Suite Head-to-Head Benchmark for Streaming Zipformer ASR:
  Compares V1 (APK), V2, V3_expanded_noise, and V4 (150+h) on:
    1. V2 Frozen Unseen Test (898 clips, 1.37h)
    2. Cao Bang Voices Episode-Disjoint (76 clips)
    3. Cao Bang Reference (59 clips)
    4. Market Holdout (37 clips)
    5. Additional Daily Holdout (20 clips)
    6. Bao Son La Unseen Holdout (26 clips, Tay Bac dialect)
    7. Unseen ESC-50 Recorded Noise Stress Test (SNR 10dB & 5dB on Cao Bang + Market)
    8. 71 Real Human Cao Bang Field Recordings (MongLinkRecorder/data/ban-thu/)
"""
import argparse
import csv
import json
from pathlib import Path
import re
import time
import unicodedata
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import sherpa_onnx

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "vov4_crawler/data"
ESC50_DIR = DATA / "asr_v3_broader/recorded_noise_esc50"
FIELD_CB_DIR = Path(r"C:\Users\Admin\AppData\Local\MongLinkRecorder\data\ban-thu")


def norm_txt(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").casefold()
    return " ".join(re.findall(r"[^\W_]+", s))


def edit_dist(a, b):
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev if ca == cb else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1]


def load_wav16(p: Path) -> np.ndarray:
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    mono = x[:, 0]
    if sr != 16000:
        from math import gcd
        g = gcd(sr, 16000)
        mono = resample_poly(mono, 16000 // g, sr // g).astype(np.float32)
    return mono


def resolve_audio_path(p_str: str) -> Path:
    s = str(p_str).replace("\\", "/")
    if s.startswith("/mnt/c/"):
        s = "C:/" + s[7:]
    p = Path(s)
    if p.exists():
        return p
    # Relative to ROOT or DATA
    for base in (ROOT, DATA):
        cand = base / s
        if cand.exists():
            return cand
    return p


def load_json_fixture(rel_path: str):
    fp = DATA / rel_path
    obj = json.loads(fp.read_text(encoding="utf-8"))
    rows = obj.get("rows", []) if isinstance(obj, dict) else obj
    items = []
    for r in rows:
        cid = str(r.get("id") or "").strip()
        ap = (r.get("audio_path") or r.get("wav") or r.get("path") or "").strip()
        if not ap and cid:
            wdir = (r.get("wav_directory") or "").strip()
            if wdir:
                ap = f"{wdir}/{cid}.wav"
            else:
                ap = f"vov4_crawler/data/segments/wav16/{cid}.wav"
        if not ap:
            continue
        p = resolve_audio_path(ap)
        if not p.is_file():
            continue
        ref = norm_txt(r.get("text") or r.get("reference") or "")
        if not ref:
            continue
        items.append((cid or p.stem, load_wav16(p), ref))
    return items


def load_baosonla_holdout():
    csv_p = DATA / "asr_baosonla_review/review_queue.csv"
    base_dir = DATA / "asr_baosonla_review"
    items = []
    with csv_p.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            cid = row.get("id") or row.get("clip_id") or ""
            ref = norm_txt(row.get("reviewed_mvn") or row.get("publisher_text") or row.get("reference") or row.get("text") or "")
            af = (row.get("audio_file") or f"wav16/{cid}.wav").strip()
            wp = base_dir / af
            if wp.is_file() and ref:
                items.append((cid, load_wav16(wp), ref))
    return items


def load_esc50_mixed(base_items, snr_db=10.0):
    noises = sorted(ESC50_DIR.glob("*.wav"))
    if not noises:
        return []
    noise_wavs = [load_wav16(p) for p in noises]
    rng = np.random.default_rng(2026 + int(snr_db))
    mixed = []
    for idx, (cid, clean, ref) in enumerate(base_items):
        nw = noise_wavs[idx % len(noise_wavs)]
        if len(nw) < len(clean):
            nw = np.tile(nw, (len(clean) // len(nw)) + 1)[: len(clean)]
        else:
            st = int(rng.integers(0, max(1, len(nw) - len(clean) + 1)))
            nw = nw[st : st + len(clean)]
        p_sig = float(np.mean(clean ** 2)) + 1e-10
        p_noi = float(np.mean(nw ** 2)) + 1e-10
        scale = np.sqrt(p_sig / (p_noi * (10.0 ** (snr_db / 10.0))))
        y = np.clip(clean + nw * scale, -0.99, 0.99).astype(np.float32)
        mixed.append((cid, y, ref))
    return mixed


def load_field_caobang():
    items = []
    if not FIELD_CB_DIR.exists():
        return items
    for meta_p in sorted(FIELD_CB_DIR.rglob("*.json")):
        try:
            m = json.loads(meta_p.read_text(encoding="utf-8"))
        except Exception:
            continue
        wav_p = meta_p.with_suffix(".wav")
        if not wav_p.exists():
            continue
        ref = norm_txt(m.get("text_hmong") or m.get("hmong") or m.get("prompt_hmong") or m.get("text") or "")
        if not ref:
            continue
        items.append((meta_p.stem, load_wav16(wav_p), ref))
    return items


def make_recog(model_dir: Path, threads=8):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(model_dir / "tokens.txt"),
        encoder=str(model_dir / "encoder.int8.onnx"),
        decoder=str(model_dir / "decoder.int8.onnx"),
        joiner=str(model_dir / "joiner.int8.onnx"),
        num_threads=threads,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="greedy_search",
    )


def eval_suite(recog, items, tail_pad_s=0.4):
    pad = np.zeros(int(16000 * tail_pad_s), dtype=np.float32)
    w_ed, w_ref, c_ed, c_ref, aud_s = 0, 0, 0, 0, 0.0
    t0 = time.perf_counter()
    for _, wav, ref in items:
        st = recog.create_stream()
        st.accept_waveform(16000, np.concatenate([wav, pad]))
        st.input_finished()
        while recog.is_ready(st):
            recog.decode_stream(st)
        hyp = norm_txt(recog.get_result(st))
        rw, hw = ref.split(), hyp.split()
        w_ed += edit_dist(rw, hw)
        w_ref += max(1, len(rw))
        c_ed += edit_dist(ref, hyp)
        c_ref += max(1, len(ref))
        aud_s += len(wav) / 16000.0
    el = time.perf_counter() - t0
    return {
        "n": len(items),
        "wer": round(100.0 * w_ed / max(1, w_ref), 2),
        "cer": round(100.0 * c_ed / max(1, c_ref), 2),
        "rtf": round(el / max(0.01, aud_s), 4),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v4-dir", type=str, default=str(ROOT / "hmong_zipformer_vn/onnx_release_v4"))
    ap.add_argument("--out-json", type=str, default=str(ROOT / "hmong_zipformer_vn/benchmark_v4_all.json"))
    args = ap.parse_args()

    models = {
        "V1_APK": ROOT / "mobile_app_pkg/android/app/src/main/assets/zipformer",
        "V2": ROOT / "hmong_zipformer_vn/onnx_release_v2",
        "V3_exp_noise": DATA / "asr_v3_expanded_noise/onnx_int8",
        "V4_ep6_avg3": ROOT / "hmong_zipformer_vn/onnx_release_v4_ep6",
        "V4_ep8_avg3": Path(args.v4_dir),
    }
    models = {k: v for k, v in models.items() if (v / "encoder.int8.onnx").exists()}

    print("[*] Preloading all 8 benchmark suites into RAM...", flush=True)
    suites = {
        "v2_frozen_898": load_json_fixture("asr_v3_pilot/v2_frozen_test_full.json"),
        "caobang_76": load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json"),
        "caobang_ref_59": load_json_fixture("asr_caobang_reference/evaluation_fixture.json"),
        "market_37": load_json_fixture("asr_v3_pilot/market_holdout_fixture.json"),
        "additional_20": load_json_fixture("asr_v3_daily/additional_holdout/additional_fixture.json"),
        "baosonla_holdout": load_baosonla_holdout(),
    }
    noise_base = suites["caobang_76"] + suites["market_37"]
    suites["esc50_snr10dB"] = load_esc50_mixed(noise_base, snr_db=10.0)
    suites["esc50_snr5dB"] = load_esc50_mixed(noise_base, snr_db=5.0)
    suites["field_caobang_71"] = load_field_caobang()

    for k, v in suites.items():
        print(f"  Suite {k:20s}: {len(v):4d} clips", flush=True)

    results = {}
    for mname, mdir in models.items():
        print(f"\n=== Evaluating {mname} ({mdir}) ===", flush=True)
        recog = make_recog(mdir)
        results[mname] = {}
        for sname, items in suites.items():
            if not items:
                continue
            r = eval_suite(recog, items)
            results[mname][sname] = r
            print(f"  {sname:20s} (n={r['n']:3d}): WER={r['wer']:5.2f}% | CER={r['cer']:5.2f}% | RTF={r['rtf']:.4f}", flush=True)

    Path(args.out_json).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved full benchmark -> {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
