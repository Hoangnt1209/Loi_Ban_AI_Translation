#!/usr/bin/env python3
"""
Comprehensive All-Conditions ASR Stress Test:
Compares V4 (current APK baseline) vs V6_soup65 + RNN-LM V2 vs V6_avg234 + RNN-LM V2
across 18 real-world acoustic, noise, gain, channel, speed, streaming, hallucination, and CPU latency conditions.
"""
import json
import sys
import time
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import sherpa_onnx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_asr_v4_all as ev
from eval_asr_v6_full10 import simulate_phone_mic

SR = 16000


def apply_gain_db(wav: np.ndarray, db: float, clip: bool = True) -> np.ndarray:
    gain = 10.0 ** (db / 20.0)
    y = wav * gain
    if clip:
        y = np.clip(y, -0.99, 0.99)
    return y.astype(np.float32)


def apply_walkie_talkie(wav: np.ndarray) -> np.ndarray:
    """Steep 5th-order 300-3000Hz narrowband + mild soft-clipping (walkie-talkie / 2G call)."""
    sos = butter(5, [300.0, 3000.0], btype="bandpass", fs=SR, output="sos")
    y = sosfilt(sos, wav).astype(np.float32)
    y = np.tanh(y * 1.8) / 1.8
    return y.astype(np.float32)


def apply_heavy_reverb(wav: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Empty concrete commune office / hall reverb (RT60 ~ 0.65s)."""
    t = np.arange(int(0.65 * SR), dtype=np.float32) / SR
    rir = rng.standard_normal(len(t)).astype(np.float32) * np.exp(-t / 0.14) * 0.18
    rir[0] = 1.0
    # Add 2 distinct early wall reflections at 25ms and 62ms
    rir[int(0.025 * SR)] += 0.45
    rir[int(0.062 * SR)] += 0.28
    y = np.convolve(wav, rir, mode="full")[:len(wav)].astype(np.float32)
    peak = max(1e-6, float(np.max(np.abs(y))))
    orig_peak = max(1e-6, float(np.max(np.abs(wav))))
    y = y * (orig_peak / peak)
    return np.clip(y, -0.99, 0.99).astype(np.float32)


def apply_speed_wsola(wav: np.ndarray, rate: float) -> np.ndarray:
    """Pitch-preserving OLA time-stretch (rate > 1 = faster, rate < 1 = slower)."""
    win = 400  # 25ms
    hop_out = 160  # 10ms
    hop_in = int(round(hop_out * rate))
    if len(wav) < win * 2:
        return wav.astype(np.float32)
    hann = np.hanning(win).astype(np.float32)
    n_frames = max(1, (len(wav) - win) // hop_in)
    out_len = n_frames * hop_out + win
    out = np.zeros(out_len, dtype=np.float32)
    norm = np.zeros(out_len, dtype=np.float32)
    for i in range(n_frames):
        s_in = i * hop_in
        s_out = i * hop_out
        frame = wav[s_in:s_in + win]
        if len(frame) < win:
            break
        out[s_out:s_out + win] += frame * hann
        norm[s_out:s_out + win] += hann
    norm = np.maximum(norm, 1e-6)
    return np.clip(out / norm, -0.99, 0.99).astype(np.float32)


def apply_combo_field_hell(wav: np.ndarray, noise_wav: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Worst-case real Cao Bang field: Heavy Reverb + ESC-50 SNR=5dB + Phone-Mic Bandpass + Quiet -12dB."""
    y = apply_heavy_reverb(wav, rng)
    # Mix noise at SNR=5dB
    if len(noise_wav) < len(y):
        reps = int(np.ceil(len(y) / max(1, len(noise_wav))))
        nw = np.tile(noise_wav, reps)[:len(y)]
    else:
        off = int(rng.integers(0, max(1, len(noise_wav) - len(y) + 1)))
        nw = noise_wav[off:off + len(y)]
    s_rms = float(np.sqrt(np.mean(y ** 2) + 1e-10))
    n_rms = float(np.sqrt(np.mean(nw ** 2) + 1e-10))
    target_n = s_rms / (10.0 ** (5.0 / 20.0))
    y = y + nw * (target_n / n_rms)
    # Phone-mic bandpass + -12dB quiet
    sos = butter(3, [300.0, 3400.0], btype="bandpass", fs=SR, output="sos")
    y = sosfilt(sos, y).astype(np.float32)
    y = apply_gain_db(y, -12.0, clip=True)
    return y


def eval_items(recog, items, chunk_ms: int = 0, tail_pad_s: float = 0.4):
    pad = np.zeros(int(SR * tail_pad_s), dtype=np.float32)
    w_ed = w_ref = c_ed = c_ref = h_words = 0
    aud_s = 0.0
    t0 = time.perf_counter()
    chunk_n = int(SR * chunk_ms / 1000) if chunk_ms > 0 else 0
    for _, wav, ref in items:
        st = recog.create_stream()
        full = np.concatenate([wav, pad])
        if chunk_n > 0:
            for i in range(0, len(full), chunk_n):
                st.accept_waveform(SR, full[i:i + chunk_n])
                while recog.is_ready(st):
                    recog.decode_stream(st)
        else:
            st.accept_waveform(SR, full)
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
        aud_s += len(wav) / float(SR)
    el = time.perf_counter() - t0
    return {
        "n": len(items),
        "wer": round(100.0 * w_ed / max(1, w_ref), 2),
        "cer": round(100.0 * c_ed / max(1, c_ref), 2),
        "len_ratio": round(h_words / max(1, w_ref), 3),
        "rtf": round(el / max(0.01, aud_s), 4),
    }


def eval_hallucination(recog, noise_items):
    pad = np.zeros(int(SR * 0.4), dtype=np.float32)
    false_triggers = 0
    total_halluc_words = 0
    samples = []
    for cid, wav in noise_items:
        st = recog.create_stream()
        st.accept_waveform(SR, np.concatenate([wav, pad]))
        st.input_finished()
        while recog.is_ready(st):
            recog.decode_stream(st)
        hyp = ev.norm_txt(recog.get_result(st))
        if hyp:
            false_triggers += 1
            total_halluc_words += len(hyp.split())
            samples.append({"id": cid, "hyp": hyp})
    return {
        "n": len(noise_items),
        "false_triggers": false_triggers,
        "halluc_words": total_halluc_words,
        "samples": samples[:5],
    }


def make_recognizer(mdir: Path, lm: str = "", lm_scale: float = 0.18, bp: float = 1.0, num_threads: int = 8):
    kw = dict(
        tokens=str(mdir / "tokens.txt"),
        encoder=str(mdir / "encoder.int8.onnx"),
        decoder=str(mdir / "decoder.int8.onnx"),
        joiner=str(mdir / "joiner.int8.onnx"),
        num_threads=num_threads,
        sample_rate=SR,
        feature_dim=80,
        decoding_method="modified_beam_search" if lm else "greedy_search",
        max_active_paths=6 if lm else 4,
        blank_penalty=bp if lm else 0.0,
    )
    if lm:
        kw["lm"] = lm
        kw["lm_scale"] = lm_scale
    return sherpa_onnx.OnlineRecognizer.from_transducer(**kw)


def main():
    print("Loading base unseen suites (caobang_76 + market_37 = 113 clips) + ESC-50 noises...", flush=True)
    cb76 = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json")
    mk37 = ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
    base = cb76 + mk37
    print(f"Base clips: {len(base)}", flush=True)

    esc_paths = sorted(ev.ESC50_DIR.glob("*.wav"))
    esc_wavs = [ev.load_wav16(p) for p in esc_paths[:40]]
    rng = np.random.default_rng(2026)

    conditions = {}
    conditions["01_clean_studio"] = base
    conditions["02_quiet_minus12dB"] = [(c, apply_gain_db(w, -12.0), r) for c, w, r in base]
    conditions["03_very_quiet_minus20dB"] = [(c, apply_gain_db(w, -20.0), r) for c, w, r in base]
    conditions["04_extreme_quiet_minus28dB"] = [(c, apply_gain_db(w, -28.0), r) for c, w, r in base]
    conditions["05_loud_clipped_plus12dB"] = [(c, apply_gain_db(w, +12.0, clip=True), r) for c, w, r in base]
    conditions["06_esc50_snr15dB"] = ev.load_esc50_mixed(base, snr_db=15.0)
    conditions["07_esc50_snr10dB"] = ev.load_esc50_mixed(base, snr_db=10.0)
    conditions["08_esc50_snr5dB"] = ev.load_esc50_mixed(base, snr_db=5.0)
    conditions["09_esc50_snr0dB"] = ev.load_esc50_mixed(base, snr_db=0.0)
    conditions["10_phone_mic_sim"] = [(c, simulate_phone_mic(w, rng=rng), r) for c, w, r in base]
    conditions["11_walkie_talkie_narrowband"] = [(c, apply_walkie_talkie(w), r) for c, w, r in base]
    conditions["12_heavy_room_reverb"] = [(c, apply_heavy_reverb(w, rng), r) for c, w, r in base]
    conditions["13_speed_fast_1.25x"] = [(c, apply_speed_wsola(w, 1.25), r) for c, w, r in base]
    conditions["14_speed_slow_0.80x"] = [(c, apply_speed_wsola(w, 0.80), r) for c, w, r in base]
    conditions["15_combo_field_hell"] = [
        (c, apply_combo_field_hell(w, esc_wavs[i % len(esc_wavs)], rng), r)
        for i, (c, w, r) in enumerate(base)
    ]

    # Hallucination test (20 pure non-speech clips: 5 silence + 5 gaussian/pink noise + 10 ESC-50 ambient)
    halluc_items = []
    for i in range(5):
        halluc_items.append((f"silence_{i}", np.zeros(SR * 4, dtype=np.float32)))
    for i in range(5):
        w = rng.standard_normal(SR * 4).astype(np.float32) * (0.01 * (i + 1))
        halluc_items.append((f"white_noise_{i}", np.clip(w, -0.9, 0.9)))
    for i in range(min(10, len(esc_wavs))):
        halluc_items.append((f"esc50_pure_{esc_paths[i].stem}", esc_wavs[i][:SR * 5]))

    lm_v2 = "hmong_zipformer_vn/rnn_lm_mvn_bpe300_v2/mvn_rnn_lm_v2.int8.onnx"
    models = [
        ("V4_APK_baseline", Path("hmong_zipformer_vn/onnx_release_v4"), "", 0.0, 0.0),
        ("V6_soup65_LMv2", Path("hmong_zipformer_vn/onnx_release_v6_soup65"), lm_v2, 0.18, 1.0),
        ("V6_avg234_LMv2", Path("hmong_zipformer_vn/onnx_release_v6_avg234"), lm_v2, 0.18, 1.0),
    ]

    results = {}
    for tag, mdir, lm, sc, bp in models:
        print(f"\n================ {tag} ================", flush=True)
        recog = make_recognizer(mdir, lm=lm, lm_scale=sc, bp=bp, num_threads=8)
        results[tag] = {}
        for cname, items in conditions.items():
            r = eval_items(recog, items)
            results[tag][cname] = r
            print(f"  {cname:28s}: WER={r['wer']:6.2f}% | CER={r['cer']:6.2f}% | len={r['len_ratio']:.2f} | RTF={r['rtf']:.4f}", flush=True)

        # 16: True 100ms streaming chunk stress on phone_mic_sim
        r_str = eval_items(recog, conditions["10_phone_mic_sim"], chunk_ms=100)
        results[tag]["16_streaming_100ms_phone"] = r_str
        print(f"  {'16_streaming_100ms_phone':28s}: WER={r_str['wer']:6.2f}% | CER={r_str['cer']:6.2f}% | len={r_str['len_ratio']:.2f} | RTF={r_str['rtf']:.4f}", flush=True)

        # 17: Hallucination on pure silence / noise
        r_hal = eval_hallucination(recog, halluc_items)
        results[tag]["17_silence_noise_halluc"] = r_hal
        print(f"  {'17_silence_noise_halluc':28s}: false_triggers={r_hal['false_triggers']}/{r_hal['n']} | halluc_words={r_hal['halluc_words']} | ex={r_hal['samples'][:2]}", flush=True)

        # 18: Single-thread CPU RTF (simulating low-end Android phone, 30 clips)
        recog_1t = make_recognizer(mdir, lm=lm, lm_scale=sc, bp=bp, num_threads=1)
        r_1t = eval_items(recog_1t, base[:30], chunk_ms=100)
        results[tag]["18_cpu_1thread_100ms_rtf"] = r_1t
        print(f"  {'18_cpu_1thread_100ms_rtf':28s}: WER={r_1t['wer']:6.2f}% | RTF_1thread={r_1t['rtf']:.4f}", flush=True)

    out_p = Path("hmong_zipformer_vn/stress_test_asr_all_conditions.json")
    out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved full 18-condition ASR stress test -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
