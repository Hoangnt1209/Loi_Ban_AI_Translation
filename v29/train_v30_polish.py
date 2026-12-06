#!/usr/bin/env python3
"""Train V30 surgical micro-LoRA (r=16, lr=2e-5, 1.5 ep) on v29_lin30 base + WiSE-FT 0.45 & 0.60."""
from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from safetensors.torch import load_file, save_file
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer


def copy_cfg(src_dir: Path, dst_dir: Path):
    for fn in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "chat_template.jinja"):
        s = src_dir / fn
        if s.exists():
            shutil.copy2(s, dst_dir / fn)


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v30_base_hf")
    out_merged = Path("v29/tmp_v30_lora_hf")
    data_path = Path("v29/train_v30_polish.jsonl")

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
    model.print_trainable_parameters()

    rows = [json.loads(line) for line in data_path.open(encoding="utf-8")]
    ds = Dataset.from_list([{"prompt": r["prompt"], "completion": r["completion"]} for r in rows])

    cfg = SFTConfig(
        output_dir="v29/tmp_v30_ckpt",
        num_train_epochs=1.5,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=2.0e-5,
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
        logging_steps=25,
        save_strategy="no",
        dataloader_num_workers=0,
        dataloader_pin_memory=False,
        report_to="none",
        seed=42,
    )
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    trainer.train()

    merged = trainer.model.merge_and_unload()
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    # Build 2 WiSE-FT candidates: alpha=0.45 and alpha=0.60
    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")
    for alpha, tag in [(0.45, "wise45"), (0.60, "wise60")]:
        out_dir = Path(f"v29/tmp_v30_{tag}_hf")
        w_wise = {
            k: (alpha * w_fix[k].float() + (1.0 - alpha) * w_pre[k].float()).to(torch.bfloat16)
            if w_fix[k].is_floating_point() else w_fix[k]
            for k in w_fix
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        save_file(w_wise, str(out_dir / "model.safetensors"))
        copy_cfg(base_dir, out_dir)
        print(f"[v30] Saved WiSE-FT alpha={alpha} -> {out_dir}", flush=True)

    shutil.rmtree("v29/tmp_v30_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"[v30] TRAINING + WISE-FT DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
