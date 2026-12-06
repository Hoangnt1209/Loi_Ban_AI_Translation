#!/usr/bin/env python3
"""
Full 468-Case Greedy Evaluator for Upgraded Super-Teacher tencent/HY-MT1.5-7B + adapter_hy_mt_7b_v11.
Evaluates in ONE GPU load (~5 min on RTX 5070 Ti):
  1. Exact 324 unseen official cases (daily_qa, tuyenquang, sonla, vov4_live_15)
  2. Exact 24 Công an xã Nguyễn Huệ field cases
  3. Exact 40 Field Propaganda / Suspicion / Hygiene / Kinship / Weights cases
  4. Exact 80 Red-Team Stress Test cases
"""
import json
import re
import sys
import time
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package"))

from eval_police_field_24 import FIELD_CASES_MVN_TO_VI, FIELD_CASES_VI_TO_MVN
from eval_v4_raw_q8 import load_all_cases, score_groups
from field_propaganda_stress_40 import CASES_40_V2M
from redteam_stress_80 import MVN_TO_VI_20, VI_TO_MVN_60
from train_v10_hymt_pipeline import HY7B_EOS, MODEL_7B_ID, batch_translate_7b

ADAPTER_V11 = ROOT / "qwen25_hmong_mvn_package" / "adapter_hy_mt_7b_v11"
OUT_DIR = ROOT / "evaluation" / "daily_qa_round"


def main():
    t0 = time.time()
    print(f"[Eval 7B V11] Loading {MODEL_7B_ID} (4-bit NF4 BF16) + {ADAPTER_V11.name}...", flush=True)
    tok = AutoTokenizer.from_pretrained(str(ADAPTER_V11), use_fast=True, padding_side="left", local_files_only=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    eos_id = tok.convert_tokens_to_ids(HY7B_EOS)

    bnb_cfg = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=torch.bfloat16,
    )
    base = AutoModelForCausalLM.from_pretrained(
        MODEL_7B_ID,
        quantization_config=bnb_cfg,
        device_map={"": 0},
        low_cpu_mem_usage=True,
        local_files_only=True,
    )
    model = PeftModel.from_pretrained(base, str(ADAPTER_V11)).eval()

    # 1. Exact 324 unseen official cases
    cases = load_all_cases(["daily_qa", "tuyenquang", "sonla", "vov4_live_15"])
    t_eval = time.time()
    for direction in ("vi_to_mvn", "mvn_to_vi"):
        idxs = [i for i, c in enumerate(cases) if c["direction"] == direction]
        texts = [cases[i]["input"] for i in idxs]
        preds = batch_translate_7b(model, tok, eos_id, texts, direction, bs=16, max_new_tokens=180)
        for i, p in zip(idxs, preds):
            cases[i]["hy_mt_7b_v11"] = p
    elapsed = round(time.time() - t_eval, 1)
    sub_scores = score_groups(cases, "hy_mt_7b_v11", "subgroup")
    avg12 = sum(v["chrf"] for v in sub_scores.values()) / len(sub_scores)

    print(f"\n=== tencent/HY-MT1.5-7B V11 Super-Teacher ({elapsed}s) | MacroAvg12 = {avg12:.2f} ===", flush=True)
    for g, sc in sorted(sub_scores.items()):
        print(f"  {g:28s}: chrF={sc['chrf']:5.2f} (n={sc['total']}, blank={sc['blank']})", flush=True)

    (OUT_DIR / "hy_mt_7b_v11_raw.json").write_text(
        json.dumps(
            {
                "models": {
                    "hy_mt_7b_v11": {
                        "base": MODEL_7B_ID,
                        "adapter": str(ADAPTER_V11),
                        "elapsed_sec": elapsed,
                        "macro_avg_12": round(avg12, 2),
                        "subgroup_scores": sub_scores,
                    }
                },
                "cases": cases,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # 2. 24 Công an xã Nguyễn Huệ
    p24_v = [t for _, t in FIELD_CASES_VI_TO_MVN]
    p24_m = batch_translate_7b(model, tok, eos_id, p24_v, "vi_to_mvn", bs=16, max_new_tokens=180)
    p24_b = batch_translate_7b(model, tok, eos_id, p24_m, "mvn_to_vi", bs=16, max_new_tokens=180)
    p24_m2 = [t for _, t in FIELD_CASES_MVN_TO_VI]
    p24_v2 = batch_translate_7b(model, tok, eos_id, p24_m2, "mvn_to_vi", bs=16, max_new_tokens=180)
    (OUT_DIR / "hy_mt_7b_v11_police_field_24.json").write_text(
        json.dumps(
            {
                "model": "HY-MT1.5-7B V11",
                "vi_to_mvn": [{"id": cid, "vi": v, "mvn": m, "back_vi": b} for (cid, v), m, b in zip(FIELD_CASES_VI_TO_MVN, p24_m, p24_b)],
                "mvn_to_vi": [{"id": cid, "mvn": m, "vi": v} for (cid, m), v in zip(FIELD_CASES_MVN_TO_VI, p24_v2)],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    # 3. 40 Field Propaganda / Suspicion / Hygiene / Kinship / Weights
    f40_v = [t for _, t in CASES_40_V2M]
    f40_m = batch_translate_7b(model, tok, eos_id, f40_v, "vi_to_mvn", bs=12, max_new_tokens=220)
    f40_b = batch_translate_7b(model, tok, eos_id, f40_m, "mvn_to_vi", bs=12, max_new_tokens=220)
    f40_rows = [
        {"id": cid, "vi": v, "mvn": m, "back_vi": b, "digits_ok": re.findall(r"\d+", v) == re.findall(r"\d+", m)}
        for (cid, v), m, b in zip(CASES_40_V2M, f40_m, f40_b)
    ]
    (OUT_DIR / "field40_hy_mt_7b_v11.json").write_text(
        json.dumps({"model": "HY-MT1.5-7B V11", "cases": f40_rows}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[7B V11] Field 40 digits_ok = {sum(r['digits_ok'] for r in f40_rows)}/40", flush=True)

    # 4. 80 Red-Team Stress Test
    rt_v = [t for _, t in VI_TO_MVN_60]
    rt_m = batch_translate_7b(model, tok, eos_id, rt_v, "vi_to_mvn", bs=12, max_new_tokens=220)
    rt_b = batch_translate_7b(model, tok, eos_id, rt_m, "mvn_to_vi", bs=12, max_new_tokens=220)
    rt_m2 = [t for _, t in MVN_TO_VI_20]
    rt_v2 = batch_translate_7b(model, tok, eos_id, rt_m2, "mvn_to_vi", bs=12, max_new_tokens=220)
    rt_v_rows = [
        {"id": cid, "vi": v, "mvn": m, "back_vi": b, "digits_ok": re.findall(r"\d+", v) == re.findall(r"\d+", m)}
        for (cid, v), m, b in zip(VI_TO_MVN_60, rt_m, rt_b)
    ]
    rt_m_rows = [{"id": cid, "mvn": m, "vi": v} for (cid, m), v in zip(MVN_TO_VI_20, rt_v2)]
    (OUT_DIR / "redteam_stress_80_hy_mt_7b_v11.json").write_text(
        json.dumps({"model": "HY-MT1.5-7B V11", "vi_to_mvn": rt_v_rows, "mvn_to_vi": rt_m_rows}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[7B V11] Red-Team 80 digits_ok = {sum(r['digits_ok'] for r in rt_v_rows)}/60", flush=True)
    print(f"[✓] ALL 468 UNSEEN CASES EVALUATED ON HY-MT1.5-7B V11 in {time.time()-t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
