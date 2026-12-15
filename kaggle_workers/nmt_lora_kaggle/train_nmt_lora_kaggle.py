#!/usr/bin/env python3
"""Kaggle Free GPU Worker (T4 x2 / P100, 0 VND electricity):
Fine-tunes a compact ~20 MB LoRA Adapter on Hy-MT3-1.8B (or HY-MT1.5-1.8B) for ANY Vietnamese
ethnic language pair (VI <-> Hmong / Tay-Nung / Thai / Muong / Khmer / Ede / Dao...)
and exports BOTH PEFT adapter + llama.cpp GGUF LoRA (~20 MB) to /kaggle/working/.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

WORK = Path("/kaggle/working")
DATA_IN = Path("/kaggle/input/loiban-nmt-ethnic-pack")


def sh(cmd: str):
    print(f"\n$ {cmd}", flush=True)
    r = subprocess.run(cmd, shell=True)
    if r.returncode != 0:
        raise RuntimeError(f"Failed ({r.returncode}): {cmd}")


def main():
    sh("nvidia-smi")
    sh("pip install -q -U transformers peft trl datasets accelerate bitsandbytes sentencepiece gguf")

    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import SFTConfig, SFTTrainer

    cfg_p = DATA_IN / "job_config.json"
    cfg = json.loads(cfg_p.read_text(encoding="utf-8")) if cfg_p.exists() else {}
    base_model = cfg.get("base_model", "tencent/HY-MT1.5-1.8B")
    train_file = DATA_IN / cfg.get("train_jsonl", "train.jsonl")
    lang_code = cfg.get("lang_code", "ethnic_lang")
    epochs = float(cfg.get("epochs", 2.0))
    lr = float(cfg.get("lr", 1.5e-4))
    lora_r = int(cfg.get("lora_r", 16))

    print(f"[*] Training GGUF LoRA Bundle: lang={lang_code} | base={base_model} | r={lora_r} | lr={lr} | epochs={epochs}", flush=True)
    tok = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
    )
    model.config.use_cache = False
    model.gradient_checkpointing_enable()

    lora_cfg = LoraConfig(
        r=lora_r,
        lora_alpha=lora_r * 2,
        lora_dropout=0.05,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        bias="none",
        task_type="CAUSAL_LM",
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    rows = [json.loads(l) for l in train_file.open(encoding="utf-8") if l.strip()]
    ds = Dataset.from_list(rows)
    print(f"[*] Loaded {len(ds)} clean zero-leak rows", flush=True)

    out_adapter = WORK / f"lora_{lang_code}"
    trainer = SFTTrainer(
        model=model,
        processing_class=tok,
        train_dataset=ds,
        args=SFTConfig(
            output_dir=str(WORK / "tmp_ckpt"),
            num_train_epochs=epochs,
            per_device_train_batch_size=4,
            gradient_accumulation_steps=8,
            learning_rate=lr,
            lr_scheduler_type="cosine",
            warmup_ratio=0.05,
            fp16=True,
            optim="adamw_bnb_8bit",
            logging_steps=25,
            save_strategy="no",
            max_length=512,
            completion_only_loss=True,
            report_to="none",
        ),
    )
    trainer.train()
    model.save_pretrained(str(out_adapter))
    tok.save_pretrained(str(out_adapter))
    print(f"[✓] Saved PEFT LoRA adapter -> {out_adapter}", flush=True)

    # Convert PEFT LoRA -> compact ~20 MB llama.cpp GGUF LoRA directly on Kaggle!
    lcpp = Path("/kaggle/tmp/llama.cpp")
    if not lcpp.exists():
        sh(f"git clone --depth 1 https://github.com/ggml-org/llama.cpp.git {lcpp}")
    out_gguf = WORK / f"loiban-lora-{lang_code}-f16.gguf"
    sh(f"python3 {lcpp}/convert_lora_to_gguf.py --base {base_model} --outfile {out_gguf} {out_adapter}")
    sh(f"ls -lh {out_gguf}")
    print("[✓] KAGGLE NMT GGUF LORA BUNDLE READY!", flush=True)


if __name__ == "__main__":
    main()
