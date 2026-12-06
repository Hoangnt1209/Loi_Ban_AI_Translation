#!/usr/bin/env python3
"""
Direct Greedy PyTorch 4-bit NF4 BF16 Evaluator for Super-Teacher tencent/HY-MT1.5-7B + adapter_hy_mt_7b_v8.
Runs the exact 324 unseen benchmark cases (same panels as eval_v4_raw_q8.py) + 24 Công an xã Nguyễn Huệ field cases
with greedy decoding (do_sample=False, max_new_tokens=160, zero hardcoding/hints).
"""
import json
import sys
import time
from pathlib import Path

import torch
from peft import PeftModel
from sacrebleu.metrics import CHRF
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package"))

from eval_police_field_24 import FIELD_CASES_MVN_TO_VI, FIELD_CASES_VI_TO_MVN
from eval_v4_raw_q8 import load_all_cases, score_groups
from train_hy_mt_7b_local import ADAPTER_DIR, HY7B_EOS, MODEL_ID, batch_translate_7b


def main():
    t0 = time.time()
    print(f"[Eval 7B] Loading {MODEL_ID} (4-bit NF4 BF16) + {ADAPTER_DIR.name}...", flush=True)
    tok = AutoTokenizer.from_pretrained(str(ADAPTER_DIR), use_fast=True, padding_side="left", local_files_only=True)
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
        MODEL_ID,
        quantization_config=bnb_cfg,
        device_map={"": 0},
        low_cpu_mem_usage=True,
        local_files_only=True,
    )
    model = PeftModel.from_pretrained(base, str(ADAPTER_DIR)).eval()

    # 1. Exact 324 unseen benchmark cases
    panels = ["daily_qa", "tuyenquang", "sonla", "vov4_live_15"]
    cases = load_all_cases(panels)
    t_eval = time.time()
    for direction in ("vi_to_mvn", "mvn_to_vi"):
        idxs = [i for i, c in enumerate(cases) if c["direction"] == direction]
        texts = [cases[i]["input"] for i in idxs]
        preds = batch_translate_7b(model, tok, eos_id, texts, direction, bs=12, max_new_tokens=160)
        for i, p in zip(idxs, preds):
            cases[i]["hy_mt_7b_v8"] = p
    elapsed = round(time.time() - t_eval, 1)
    sub_scores = score_groups(cases, "hy_mt_7b_v8", "subgroup")
    avg12 = sum(v["chrf"] for v in sub_scores.values()) / len(sub_scores)

    print(f"\n=== tencent/HY-MT1.5-7B V8 QLoRA ({elapsed}s) | MacroAvg12 = {avg12:.2f} ===", flush=True)
    for g, sc in sorted(sub_scores.items()):
        print(f"  {g:28s}: chrF={sc['chrf']:5.2f} (n={sc['total']}, blank={sc['blank']})", flush=True)

    out_324 = ROOT / "evaluation" / "daily_qa_round" / "hy_mt_7b_v8_raw.json"
    out_324.write_text(
        json.dumps(
            {
                "models": {
                    "hy_mt_7b_v8": {
                        "base": MODEL_ID,
                        "adapter": str(ADAPTER_DIR),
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

    # 2. Exact 24 Công an xã Nguyễn Huệ field cases + round-trip back-translation
    vi_texts = [t for _, t in FIELD_CASES_VI_TO_MVN]
    mvn_preds = batch_translate_7b(model, tok, eos_id, vi_texts, "vi_to_mvn", bs=12, max_new_tokens=160)
    back_vis = batch_translate_7b(model, tok, eos_id, mvn_preds, "mvn_to_vi", bs=12, max_new_tokens=160)

    mvn_texts = [t for _, t in FIELD_CASES_MVN_TO_VI]
    vi_preds = batch_translate_7b(model, tok, eos_id, mvn_texts, "mvn_to_vi", bs=12, max_new_tokens=160)

    police_out = {
        "model": "tencent/HY-MT1.5-7B + adapter_hy_mt_7b_v8 (4-bit NF4 BF16)",
        "vi_to_mvn": [
            {"id": cid, "vi": v, "mvn": m, "back_vi": b}
            for (cid, v), m, b in zip(FIELD_CASES_VI_TO_MVN, mvn_preds, back_vis)
        ],
        "mvn_to_vi": [
            {"id": cid, "mvn": m, "vi": v}
            for (cid, m), v in zip(FIELD_CASES_MVN_TO_VI, vi_preds)
        ],
    }
    out_24 = ROOT / "evaluation" / "daily_qa_round" / "hy_mt_7b_v8_police_field_24.json"
    out_24.write_text(json.dumps(police_out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== CÔNG AN XÃ NGUYỄN HUỆ 24 CASES (HY-MT1.5-7B V8) ===", flush=True)
    for row in police_out["vi_to_mvn"]:
        print(f"[{row['id']}]\n  MVN : {row['mvn']}\n  BACK: {row['back_vi']}", flush=True)
    for row in police_out["mvn_to_vi"]:
        print(f"[{row['id']}]\n  VI  : {row['vi']}", flush=True)
    print(f"\n[✓] Saved 324 -> {out_324.name} | 24 -> {out_24.name} (total {time.time()-t0:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
