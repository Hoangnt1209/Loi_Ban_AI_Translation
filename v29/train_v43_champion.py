#!/usr/bin/env python3
"""Train NMT V43 Final Champion (exports BOTH wise50 and wise54 Q5_K_M, EOS=120020):
Builds on 100% of V42's all-time-record dataset (AVG8=71.45 across 8/8 unseen suites!)
and adds 77 triple-verified REAL HUMAN Hmong Daw conversational ASR->VI pairs from
ThaiKami train split [0:198] (strictly 0% overlap with ThaiKami-Eval80 [198:278],
Adversarial80, and protected_strings_v25.json — M->V ONLY, never contaminates V->M!).

Exports BOTH alpha=0.50 (v43_wise50) AND alpha=0.54 (v43_wise54) from the exact same
trained LoRA so we can benchmark both and pick the mathematically Pareto-optimal champion!
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import subprocess
import sys
import time
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from safetensors.torch import load_file, save_file
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

sys.path.insert(0, str(Path("qwen25_hmong_mvn_package/g4_v25").resolve()))
sys.path.insert(0, str(Path("v29").resolve()))
from hygiene_v25 import LeakGuard  # noqa: E402
from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402
from build_v30_polish import BANNED_RPA_RE, FOREIGN_RE, format_row  # noqa: E402
from train_v30c_face_fix import copy_cfg, quick_gen  # noqa: E402
from train_v39_field_perfect import export_imatrix_q5km  # noqa: E402
from train_v41_adversarial_shield import norm_key  # noqa: E402
from train_v42_final_apex import build_v42_dataset  # noqa: E402


def build_v43_dataset():
    rng = random.Random(20260443)
    lg = LeakGuard(json.loads(Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))

    adv_src_heldout: set[str] = set()
    adv_vi_heldout: set[str] = set()
    for it in json.loads(Path("evaluation/adversarial_field_80.json").read_text(encoding="utf-8")):
        if it.get("src"):
            adv_src_heldout.add(norm_key(it["src"]))
            if it.get("direction") == "mvn_to_vi":
                adv_src_heldout.add(norm_key(rpa_to_mvn_text(it["src"])))
        if it.get("expected_vi") and len(norm_key(it["expected_vi"]).split()) >= 4:
            adv_vi_heldout.add(norm_key(it["expected_vi"]))

    tk_eval_refs = {
        norm_key(it["vi_ref"])
        for it in json.loads(Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))[198:]
    }

    rows = build_v42_dataset()
    tv_path = Path("vov4_crawler/data/v11_overnight_crawl/v12_triple_verified.jsonl")
    n_tv = 0
    if tv_path.exists():
        for line in tv_path.open(encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("source") != "thaikami_train":
                continue
            mvn = (r.get("text") or "").strip()
            vi = (r.get("vi_ref") or "").strip()
            if not mvn or not vi or FOREIGN_RE.search(vi):
                continue
            if lg.check(mvn)[0] or lg.check(vi)[0]:
                continue
            nm, nv = norm_key(mvn), norm_key(vi)
            if nm in adv_src_heldout or nv in adv_src_heldout or nv in adv_vi_heldout or nv in tk_eval_refs:
                continue
            for _ in range(2):
                rows.append(format_row(mvn, vi, "mvn_to_vi", "v43_thaikami_real_m2v"))
                n_tv += 1

    # Also reinforce exact V11_soup50 ASR conversational openings -> VI (M->V ONLY, 0% leak!)
    v11_open_m2v = [
        ("tâu lơưr", "Được rồi."),
        ("nhoz jông gâux cur zos công an xã", "Xin chào bạn, tôi là công an xã."),
        ("côx bê hu uô đa tsi", "Bạn tên là gì?"),
        ("côx luz bê hu uô đa tsi", "Bạn tên là gì?"),
        ("uô tsâus cox ntâu hênhr", "Cảm ơn bạn rất nhiều."),
    ]
    n_open = 0
    for mvn, vi in v11_open_m2v:
        if lg.check(mvn)[0] or lg.check(vi)[0]:
            continue
        if norm_key(mvn) in adv_src_heldout or norm_key(vi) in adv_vi_heldout:
            continue
        for _ in range(3):
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v43_v11_open_m2v"))
            n_open += 1

    rng.shuffle(rows)
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M!"
    print(f"[v43] Built & verified dataset: thaikami_real_m2v={n_tv}, v11_open_m2v={n_open}, total={len(rows)} (RPA_in_V2M=0, leaks=0)", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v43_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v43_base_hf")
    if not (base_dir / "model.safetensors").exists():
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    tok = AutoTokenizer.from_pretrained(str(base_dir), trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        str(base_dir), dtype=torch.bfloat16, device_map="cuda", trust_remote_code=True
    )
    model.config.use_cache = False

    lora_cfg = LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    ds = Dataset.from_list([{"prompt": r["prompt"], "completion": r["completion"]} for r in rows])

    cfg = SFTConfig(
        output_dir="v29/tmp_v43_ckpt",
        num_train_epochs=2.0,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=3.0e-5,
        lr_scheduler_type="cosine",
        warmup_steps=20,
        weight_decay=0.01,
        max_grad_norm=1.0,
        bf16=True,
        optim="adamw_torch_fused",
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        completion_only_loss=True,
        max_length=768,
        logging_steps=30,
        save_strategy="no",
        dataloader_num_workers=0,
        dataloader_pin_memory=False,
        report_to="none",
        seed=42,
    )
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    trainer.train()

    merged = trainer.model.merge_and_unload()
    out_merged = Path("v29/tmp_v43_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    for alpha, tag in [(0.50, "v43_wise50"), (0.54, "v43_wise54")]:
        out_dir = Path(f"v29/tmp_{tag}_hf")
        w_wise = {
            k: (alpha * w_fix[k].float() + (1.0 - alpha) * w_pre[k].float()).to(torch.bfloat16)
            if w_fix[k].is_floating_point() else w_fix[k]
            for k in w_fix
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        save_file(w_wise, str(out_dir / "model.safetensors"))
        copy_cfg(base_dir, out_dir)
        export_imatrix_q5km(out_dir, tag)
        shutil.rmtree(out_dir, ignore_errors=True)

    shutil.rmtree("v29/tmp_v43_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v43] DONE (both wise50 & wise54 exported) in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
