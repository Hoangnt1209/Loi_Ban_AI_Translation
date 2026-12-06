#!/usr/bin/env python3
"""
10-Suite Comprehensive ASR Benchmark (including simulated Android Phone-Mic + RIR + Quiet -11.3dB suite
and real Cao Bang field recording qualitative comparison on READ_CORE_069 / 061 / 002).
"""
import argparse
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import sherpa_onnx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_asr_v4_all as ev


def simulate_phone_mic(wav: np.ndarray, sr: int = 16000, rng=None) -> np.ndarray:
    """Physically match measured Cao Bang Android phone-mic gap:
       - 300-3400Hz bandpass (extra -8dB bass & -5dB treble roll-off)
       - Mild causal room RIR (T60 ~ 0.25s)
       - Quiet gain (-11.3 dB = 0.272x amplitude)
    """
    sos = butter(3, [300.0, 3400.0], btype="bandpass", fs=sr, output="sos")
    y = sosfilt(sos, wav).astype(np.float32)
    # Causal room RIR (180ms exponential decay with random reflections)
    t = np.arange(int(0.18 * sr), dtype=np.float32) / sr
    if rng is None:
        rng = np.random.default_rng(2026)
    rir = rng.standard_normal(len(t)).astype(np.float32) * np.exp(-t / 0.045) * 0.08
    rir[0] = 1.0
    y = np.convolve(y, rir, mode="full")[:len(y)].astype(np.float32)
    # Match measured -11.3 dB quiet level (-26.6 dB vs -15.3 dB)
    y = np.clip(y * 0.272, -0.99, 0.99).astype(np.float32)
    return y


def eval_suite_full(recog, items, tail_pad_s=0.4):
    pad = np.zeros(int(16000 * tail_pad_s), dtype=np.float32)
    w_ed = w_ref = c_ed = c_ref = h_words = 0
    aud_s = 0.0
    t0 = time.perf_counter()
    for _, wav, ref in items:
        st = recog.create_stream()
        st.accept_waveform(16000, np.concatenate([wav, pad]))
        st.input_finished()
        while recog.is_ready(st):
            recog.decode_stream(st)
        hyp = ev.norm_txt(recog.get_result(st))
        rw, hw = ref.split(), hyp.split()
        w_ed += ev.edit_dist(rw, hw)
        w_ref += max(1, len(rw))
        h_words += len(hw)
        c_ed += ev.edit_dist(ref, hyp)
        c_ref += max(1, len(ref))
        aud_s += len(wav) / 16000.0
    el = time.perf_counter() - t0
    return {
        "n": len(items),
        "wer": round(100.0 * w_ed / max(1, w_ref), 2),
        "cer": round(100.0 * c_ed / max(1, c_ref), 2),
        "rtf": round(el / max(0.01, aud_s), 4),
        "hyp_words": h_words,
        "ref_words": w_ref,
        "len_ratio": round(h_words / max(1, w_ref), 3),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="tag=dir_path pairs")
    ap.add_argument("--lm", type=str, default="hmong_zipformer_vn/rnn_lm_mvn_bpe300/mvn_rnn_lm.int8.onnx")
    ap.add_argument("--lm-scale", type=float, default=0.18)
    ap.add_argument("--blank-penalty", type=float, default=1.0)
    ap.add_argument("--max-paths", type=int, default=6)
    ap.add_argument("--out", type=str, default="hmong_zipformer_vn/benchmark_v6_full10.json")
    args = ap.parse_args()

    suites = {
        "v2_frozen_898": ev.load_json_fixture("asr_v3_pilot/v2_frozen_test_full.json"),
        "caobang_76": ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json"),
        "caobang_ref_59": ev.load_json_fixture("asr_caobang_reference/evaluation_fixture.json"),
        "market_37": ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json"),
        "additional_20": ev.load_json_fixture("asr_v3_daily/additional_holdout/additional_fixture.json"),
        "baosonla_holdout": ev.load_baosonla_holdout(),
    }
    noise_base = suites["caobang_76"] + suites["market_37"]
    suites["esc50_snr10dB"] = ev.load_esc50_mixed(noise_base, snr_db=10.0)
    suites["esc50_snr5dB"] = ev.load_esc50_mixed(noise_base, snr_db=5.0)
    rng = np.random.default_rng(2026)
    suites["phone_mic_sim_113"] = [(cid, simulate_phone_mic(w, rng=rng), ref) for cid, w, ref in noise_base]
    suites["field_caobang_71"] = ev.load_field_caobang()

    cb_dir = Path(r"C:\Users\Admin\AppData\Local\MongLinkRecorder\data\ban-thu\CB-57f04a543df7532860a9")
    cb_probes = {n: ev.load_wav16(cb_dir / f"{n}.wav") for n in ("READ_CORE_069", "READ_CORE_061", "READ_CORE_002") if (cb_dir / f"{n}.wav").exists()}
    pad = np.zeros(int(16000 * 0.4), dtype=np.float32)

    results = {}
    for item in args.models:
        tag, mdir = item.split("=", 1)
        mdir = Path(mdir)
        print(f"\n=== 10-SUITE EVAL: {tag} (lm={bool(args.lm)}, sc={args.lm_scale}, bp={args.blank_penalty}) ===", flush=True)
        kw = dict(
            tokens=str(mdir / "tokens.txt"),
            encoder=str(mdir / "encoder.int8.onnx"),
            decoder=str(mdir / "decoder.int8.onnx"),
            joiner=str(mdir / "joiner.int8.onnx"),
            num_threads=8, sample_rate=16000, feature_dim=80,
            decoding_method="modified_beam_search" if args.lm else "greedy_search",
            max_active_paths=args.max_paths,
            blank_penalty=args.blank_penalty,
        )
        if args.lm:
            kw["lm"] = args.lm
            kw["lm_scale"] = args.lm_scale
        recog = sherpa_onnx.OnlineRecognizer.from_transducer(**kw)
        results[tag] = {}
        for sn, its in suites.items():
            r = eval_suite_full(recog, its)
            results[tag][sn] = r
            print(f"  {sn:20s}: WER={r['wer']:5.2f}% | CER={r['cer']:5.2f}% | len={r['hyp_words']}/{r['ref_words']} ({r['len_ratio']:.2f}) | RTF={r['rtf']:.4f}", flush=True)
        results[tag]["_cb_probes"] = {}
        for pn, pw in cb_probes.items():
            st = recog.create_stream()
            st.accept_waveform(16000, np.concatenate([pw, pad]))
            st.input_finished()
            while recog.is_ready(st):
                recog.decode_stream(st)
            hyp = recog.get_result(st).strip()
            results[tag]["_cb_probes"][pn] = hyp
            print(f"    [PROBE {pn}] {hyp}", flush=True)

    out_p = Path(args.out)
    out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved 10-suite ASR benchmark -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
