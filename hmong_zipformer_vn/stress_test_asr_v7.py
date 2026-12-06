#!/usr/bin/env python3
"""18-condition ASR Stress Test comparing V6_avg234 vs V7_avg12 vs V7_ep2 with golden blank_penalty=0.40."""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_asr_v4_all as ev
from eval_asr_v6_full10 import simulate_phone_mic
from stress_test_asr_all_conditions import (
    SR, apply_gain_db, apply_walkie_talkie, apply_heavy_reverb,
    apply_speed_wsola, apply_combo_field_hell, eval_items, eval_hallucination, make_recognizer
)


def main():
    cb76 = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json")
    mk37 = ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
    base = cb76 + mk37
    esc_paths = sorted(ev.ESC50_DIR.glob("*.wav"))
    esc_wavs = [ev.load_wav16(p) for p in esc_paths[:40]]
    rng = np.random.default_rng(2026)

    conditions = {
        "01_clean_studio": base,
        "02_quiet_minus12dB": [(c, apply_gain_db(w, -12.0), r) for c, w, r in base],
        "03_very_quiet_minus20dB": [(c, apply_gain_db(w, -20.0), r) for c, w, r in base],
        "04_extreme_quiet_minus28dB": [(c, apply_gain_db(w, -28.0), r) for c, w, r in base],
        "05_loud_clipped_plus12dB": [(c, apply_gain_db(w, +12.0, clip=True), r) for c, w, r in base],
        "06_esc50_snr15dB": ev.load_esc50_mixed(base, snr_db=15.0),
        "07_esc50_snr10dB": ev.load_esc50_mixed(base, snr_db=10.0),
        "08_esc50_snr5dB": ev.load_esc50_mixed(base, snr_db=5.0),
        "09_esc50_snr0dB": ev.load_esc50_mixed(base, snr_db=0.0),
        "10_phone_mic_sim": [(c, simulate_phone_mic(w, rng=rng), r) for c, w, r in base],
        "11_walkie_talkie_narrowband": [(c, apply_walkie_talkie(w), r) for c, w, r in base],
        "12_heavy_room_reverb": [(c, apply_heavy_reverb(w, rng), r) for c, w, r in base],
        "13_speed_fast_1.25x": [(c, apply_speed_wsola(w, 1.25), r) for c, w, r in base],
        "14_speed_slow_0.80x": [(c, apply_speed_wsola(w, 0.80), r) for c, w, r in base],
        "15_combo_field_hell": [
            (c, apply_combo_field_hell(w, esc_wavs[i % len(esc_wavs)], rng), r)
            for i, (c, w, r) in enumerate(base)
        ],
    }

    halluc_items = [(f"silence_{i}", np.zeros(SR * 4, dtype=np.float32)) for i in range(5)]
    halluc_items += [(f"white_noise_{i}", np.clip(rng.standard_normal(SR * 4).astype(np.float32) * (0.01 * (i + 1)), -0.9, 0.9)) for i in range(5)]
    halluc_items += [(f"esc50_pure_{esc_paths[i].stem}", esc_wavs[i][:SR * 5]) for i in range(min(10, len(esc_wavs)))]

    lm_v2 = "hmong_zipformer_vn/rnn_lm_mvn_bpe300_v2/mvn_rnn_lm_v2.int8.onnx"
    models = [
        ("V6_avg234_LMv2_bp04", Path("hmong_zipformer_vn/onnx_release_v6_avg234"), lm_v2, 0.18, 0.40),
        ("V7_avg12_LMv2_bp04", Path("hmong_zipformer_vn/onnx_release_v7_avg12"), lm_v2, 0.18, 0.40),
        ("V7_ep2_LMv2_bp04", Path("hmong_zipformer_vn/onnx_release_v7_ep2"), lm_v2, 0.18, 0.40),
    ]

    results = {}
    for tag, mdir, lm, sc, bp in models:
        print(f"\n================ {tag} ================", flush=True)
        recog = make_recognizer(mdir, lm=lm, lm_scale=sc, bp=bp, num_threads=8)
        results[tag] = {}
        for cname, items in conditions.items():
            r = eval_items(recog, items)
            results[tag][cname] = r
            print(f"  {cname:28s}: WER={r['wer']:6.2f}% | CER={r['cer']:6.2f}% | len={r['len_ratio']:.2f}", flush=True)
        r_hal = eval_hallucination(recog, halluc_items)
        results[tag]["17_silence_noise_halluc"] = r_hal
        print(f"  {'17_silence_noise_halluc':28s}: false_triggers={r_hal['false_triggers']}/{r_hal['n']} | halluc_words={r_hal['halluc_words']}", flush=True)

    out_p = Path("hmong_zipformer_vn/stress_test_asr_v7.json")
    out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved V7 18-condition ASR stress test -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
