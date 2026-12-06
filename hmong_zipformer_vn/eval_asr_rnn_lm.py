#!/usr/bin/env python3
"""
Benchmark Deployed Zipformer V4 INT8 + Hmong MVN Neural RNN-LM Shallow Fusion (0 hotwords!)
across ALL 9 unseen ASR suites (1,378 clips):
  - Baseline 1: greedy_search (lm_scale=0)
  - Baseline 2: modified_beam_search (max_active_paths=4, no LM)
  - Sweep:      modified_beam_search + mvn_rnn_lm.int8.onnx at lm_scale in [0.10, 0.15, 0.20, 0.25, 0.30]
"""
import argparse
import json
import sys
from pathlib import Path
import sherpa_onnx

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eval_asr_v4_all as ev


def make_recog_lm(model_dir: Path, method: str = "modified_beam_search", lm_path: str = "", lm_scale: float = 0.0, paths: int = 4, threads: int = 8):
    kw = dict(
        tokens=str(model_dir / "tokens.txt"),
        encoder=str(model_dir / "encoder.int8.onnx"),
        decoder=str(model_dir / "decoder.int8.onnx"),
        joiner=str(model_dir / "joiner.int8.onnx"),
        num_threads=threads,
        sample_rate=16000,
        feature_dim=80,
        decoding_method=method,
    )
    if method == "modified_beam_search":
        kw["max_active_paths"] = paths
        if lm_path and lm_scale > 0:
            kw["lm"] = str(lm_path)
            kw["lm_scale"] = float(lm_scale)
            kw["lm_shallow_fusion"] = True
    return sherpa_onnx.OnlineRecognizer.from_transducer(**kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--asr-dir", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/onnx_release_v4"))
    ap.add_argument("--lm", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/rnn_lm_mvn_bpe300/mvn_rnn_lm.int8.onnx"))
    ap.add_argument("--scales", type=str, default="0.0,0.10,0.15,0.20,0.25,0.30")
    ap.add_argument("--paths", type=int, default=4)
    ap.add_argument("--quick", action="store_true", help="Fast sweep on caobang_76 + esc50_snr5dB + v2_frozen_898 first")
    ap.add_argument("--out-json", type=str, default=str(ev.ROOT / "hmong_zipformer_vn/benchmark_v4_rnn_lm.json"))
    args = ap.parse_args()

    asr_dir = Path(args.asr_dir)
    lm_path = Path(args.lm)
    assert lm_path.exists(), f"Missing LM ONNX: {lm_path}"

    print("[*] Preloading unseen ASR benchmark suites into RAM...", flush=True)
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

    if args.quick:
        eval_suites = {k: suites[k] for k in ("caobang_76", "caobang_ref_59", "baosonla_holdout", "esc50_snr5dB", "field_caobang_71")}
    else:
        eval_suites = suites

    configs = [("V4_greedy", "greedy_search", "", 0.0)]
    for sc in [float(x) for x in args.scales.split(",") if x.strip()]:
        if sc <= 0:
            configs.append((f"V4_mbs{args.paths}_noLM", "modified_beam_search", "", 0.0))
        else:
            configs.append((f"V4_mbs{args.paths}_LM_{sc:.2f}", "modified_beam_search", str(lm_path), sc))

    results = {}
    for tag, method, lp, sc in configs:
        print(f"\n=== Evaluating {tag} ===", flush=True)
        recog = make_recog_lm(asr_dir, method=method, lm_path=lp, lm_scale=sc, paths=args.paths)
        results[tag] = {}
        for sname, items in eval_suites.items():
            r = ev.eval_suite(recog, items)
            results[tag][sname] = r
            delta = ""
            if tag != "V4_greedy" and "V4_greedy" in results:
                d_wer = r["wer"] - results["V4_greedy"][sname]["wer"]
                delta = f"  (vs greedy: {d_wer:+.2f}%)"
            print(f"  {sname:20s} (n={r['n']:3d}): WER={r['wer']:5.2f}% | CER={r['cer']:5.2f}% | RTF={r['rtf']:.4f}{delta}", flush=True)

    Path(args.out_json).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved RNN-LM benchmark -> {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
