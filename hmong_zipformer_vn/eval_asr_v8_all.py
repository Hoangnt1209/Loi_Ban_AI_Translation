#!/usr/bin/env python3
"""Comprehensive ASR V8 Field Benchmark:
Compares V7_soup50 (deployed baseline), V7_avg12, V8_avg12, V8_ep2, V8_soup50
with lm_scale in [0.0 (NO-LM), 0.08, 0.15] across:
  - Clean Studio, Extreme Quiet (-28dB), ESC-50 SNR 0dB, Phone-Mic, Heavy Reverb, Combo Field Hell
  - Silence/Noise Hallucination (20 clips)
  - Real outdoor Tuyen Quang interviews (11 clips)
  - Unseen everyday Hmong Daw (BachDo 30 clips)
  - Unseen everyday Hmong conversational (ThaiKami-Eval80 80 clips)
"""
import json
import sys
from pathlib import Path
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_asr_v4_all as ev
from eval_asr_v6_full10 import simulate_phone_mic
from stress_test_asr_all_conditions import (
    SR, apply_gain_db, apply_heavy_reverb, apply_combo_field_hell,
    eval_items, eval_hallucination, make_recognizer,
)


def decode_unlabeled_dir(recog, wav_paths):
    pad = np.zeros(int(SR * 0.5), dtype=np.float32)
    lead = np.zeros(int(SR * 0.2), dtype=np.float32)
    wcs, empty = [], 0
    samples = []
    for p in wav_paths:
        w, sr = sf.read(str(p), dtype="float32")
        if w.ndim > 1: w = w.mean(axis=1)
        st = recog.create_stream()
        st.accept_waveform(sr, lead if sr == SR else np.zeros(int(sr * 0.2), dtype=np.float32))
        st.accept_waveform(sr, w)
        st.accept_waveform(sr, pad if sr == SR else np.zeros(int(sr * 0.5), dtype=np.float32))
        st.input_finished()
        while recog.is_ready(st): recog.decode_stream(st)
        hyp = recog.get_result(st).strip()
        wc = len(hyp.split()) if hyp else 0
        wcs.append(wc)
        if wc <= 1: empty += 1
        samples.append((p.name, hyp))
    return {"n": len(wav_paths), "avg_words": round(float(np.mean(wcs)), 2), "le1w": empty, "samples": samples[:5]}


def main():
    cb76 = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json")
    mk37 = ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
    base = cb76 + mk37
    esc_paths = sorted(ev.ESC50_DIR.glob("*.wav"))
    esc_wavs = [ev.load_wav16(p) for p in esc_paths[:40]]
    rng = np.random.default_rng(2026)

    conditions = {
        "01_clean_studio": base,
        "04_quiet_m28dB": [(c, apply_gain_db(w, -28.0), r) for c, w, r in base],
        "09_esc50_snr0dB": ev.load_esc50_mixed(base, snr_db=0.0),
        "10_phone_mic": [(c, simulate_phone_mic(w, rng=rng), r) for c, w, r in base],
        "12_heavy_reverb": [(c, apply_heavy_reverb(w, rng), r) for c, w, r in base],
        "15_combo_field_hell": [
            (c, apply_combo_field_hell(w, esc_wavs[i % len(esc_wavs)], rng), r)
            for i, (c, w, r) in enumerate(base)
        ],
    }

    halluc_items = [(f"silence_{i}", np.zeros(SR * 4, dtype=np.float32)) for i in range(5)]
    halluc_items += [(f"white_noise_{i}", np.clip(rng.standard_normal(SR * 4).astype(np.float32) * (0.01 * (i + 1)), -0.9, 0.9)) for i in range(5)]
    halluc_items += [(f"esc50_pure_{esc_paths[i].stem}", esc_wavs[i][:SR * 5]) for i in range(min(10, len(esc_wavs)))]

    tq_wavs = sorted(Path("vov4_crawler/data/lhpt_tuyenquang_interview_probe").glob("*.wav"))
    bd_wavs = sorted(Path("vov4_crawler/data/bachdo_hmong_daw_eval").glob("*.wav"))
    tk_meta = json.loads(Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))
    tk_eval80_wavs = [Path(m["wav"]) for m in tk_meta[198:278]]

    lm_v2 = "hmong_zipformer_vn/rnn_lm_mvn_bpe300_v2/mvn_rnn_lm_v2.int8.onnx"
    candidates = [
        ("V7_soup50_LM015", Path("hmong_zipformer_vn/onnx_release_v7_soup50"), lm_v2, 0.15, 0.40),
        ("V7_soup50_noLM",  Path("hmong_zipformer_vn/onnx_release_v7_soup50"), "",    0.00, 0.40),
        ("V7_avg12_noLM",   Path("hmong_zipformer_vn/onnx_release_v7_avg12"),  "",    0.00, 0.40),
        ("V8_ep2_noLM",     Path("hmong_zipformer_vn/onnx_release_v8_ep2"),    "",    0.00, 0.40),
        ("V8_avg12_noLM",   Path("hmong_zipformer_vn/onnx_release_v8_avg12"),  "",    0.00, 0.40),
        ("V8_avg12_LM008",  Path("hmong_zipformer_vn/onnx_release_v8_avg12"),  lm_v2, 0.08, 0.40),
        ("V8_avg12_LM015",  Path("hmong_zipformer_vn/onnx_release_v8_avg12"),  lm_v2, 0.15, 0.40),
        ("V8_soup50_noLM",  Path("hmong_zipformer_vn/onnx_release_v8_soup50"), "",    0.00, 0.40),
        ("V8_soup50_LM008", Path("hmong_zipformer_vn/onnx_release_v8_soup50"), lm_v2, 0.08, 0.40),
    ]

    results = {}
    for tag, mdir, lm, sc, bp in candidates:
        if not (mdir / "encoder.int8.onnx").exists():
            print(f"[SKIP missing] {tag}: {mdir}")
            continue
        print(f"\n================ {tag} ================", flush=True)
        recog = make_recognizer(mdir, lm=lm, lm_scale=sc, bp=bp, num_threads=8)
        results[tag] = {}
        for cname, items in conditions.items():
            r = eval_items(recog, items)
            results[tag][cname] = r
            print(f"  {cname:22s}: WER={r['wer']:6.2f}% | CER={r['cer']:6.2f}% | len={r['len_ratio']:.2f} | RTF={r['rtf']:.4f}", flush=True)
        r_hal = eval_hallucination(recog, halluc_items)
        results[tag]["17_silence_halluc"] = r_hal
        r_tq = decode_unlabeled_dir(recog, tq_wavs)
        r_bd = decode_unlabeled_dir(recog, bd_wavs)
        r_tk = decode_unlabeled_dir(recog, tk_eval80_wavs)
        results[tag]["field_tuyenquang_11"] = r_tq
        results[tag]["bachdo_hmong_daw_30"] = r_bd
        results[tag]["thaikami_eval80"] = r_tk
        print(f"  {'17_silence_halluc':22s}: triggers={r_hal['false_triggers']}/{r_hal['n']} (words={r_hal['halluc_words']})", flush=True)
        print(f"  {'field_tuyenquang_11':22s}: avg_w={r_tq['avg_words']:5.2f} | <=1w={r_tq['le1w']}/{r_tq['n']} | tq330='{dict(r_tq['samples']).get('tuyenquang_330.wav','')}'", flush=True)
        print(f"  {'bachdo_hmong_daw_30':22s}: avg_w={r_bd['avg_words']:5.2f} | <=1w={r_bd['le1w']}/{r_bd['n']}", flush=True)
        print(f"  {'thaikami_eval80':22s}: avg_w={r_tk['avg_words']:5.2f} | <=1w={r_tk['le1w']}/{r_tk['n']}", flush=True)

    out_p = Path("hmong_zipformer_vn/benchmark_asr_v8_field.json")
    out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved ASR V8 Field Benchmark -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
