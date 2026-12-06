#!/usr/bin/env python3
"""
Head-to-Head 9-Suite Unseen Benchmark (1,378 clips):
  V4_ep8_avg3 (5.81% WER baseline) vs V5_ep5_avg4 vs V5_ep5_avg4_ema
"""
import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eval_asr_v4_all as ev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v4-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v4"))
    ap.add_argument("--v5-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v5"))
    ap.add_argument("--v5-ema-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v5_ema"))
    ap.add_argument("--v5-ep4-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v5_ep4_ema"))
    ap.add_argument("--v5-ep4-raw-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v5_ep4"))
    ap.add_argument("--out-json", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/benchmark_v5_vs_v4.json"))
    args = ap.parse_args()

    models = {
        "V4_ep8_avg3": Path(args.v4_dir),
        "V5_ep5_avg3": Path(args.v5_dir),
        "V5_ep5_avg2_ema": Path(args.v5_ema_dir),
        "V5_ep4_avg1_ema": Path(args.v5_ep4_dir),
        "V5_ep4_avg2": Path(args.v5_ep4_raw_dir),
    }
    models = {k: v for k, v in models.items() if (v / "encoder.int8.onnx").exists()}

    print("[*] Preloading all 9 unseen ASR benchmark suites into RAM...", flush=True)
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
    suites["field_caobang_71"] = ev.load_field_caobang()

    total_clips = sum(len(v) for v in suites.values())
    print(f"[*] Loaded {len(suites)} suites ({total_clips} total clips)", flush=True)

    results = {}
    for mname, mdir in models.items():
        print(f"\n=== Evaluating {mname} ({mdir}) ===", flush=True)
        recog = ev.make_recog(mdir)
        results[mname] = {}
        for sname, items in suites.items():
            if not items:
                continue
            r = ev.eval_suite(recog, items)
            results[mname][sname] = r
            delta = ""
            if mname != "V4_ep8_avg3" and "V4_ep8_avg3" in results and sname in results["V4_ep8_avg3"]:
                d_wer = r["wer"] - results["V4_ep8_avg3"][sname]["wer"]
                delta = f"  (vs V4: {d_wer:+.2f}%)"
            print(f"  {sname:20s} (n={r['n']:3d}): WER={r['wer']:5.2f}% | CER={r['cer']:5.2f}% | RTF={r['rtf']:.4f}{delta}", flush=True)

    Path(args.out_json).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved V5 vs V4 benchmark -> {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
