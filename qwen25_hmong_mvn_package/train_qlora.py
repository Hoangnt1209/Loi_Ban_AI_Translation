#!/usr/bin/env python3
"""
Fine-tune Qwen2.5-1.5B on Vietnamese <-> Hmong (Chữ Mông Việt Nam - MVN).
Loads base weights directly from ./base_model (already trained on Hmong RPA).
Trains with LoRA / QLoRA SFT on bidirectional ChatML prompt/completion pairs.
"""

import os
import argparse
import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, prepare_model_for_kbit_training, get_peft_model
from trl import SFTConfig, SFTTrainer


def parse_args():
    parser = argparse.ArgumentParser(description="Train Qwen2.5 on Vietnamese <-> Hmong MVN")
    parser.add_argument("--model-dir", type=str, default="./base_model", help="Path to base model folder")
    parser.add_argument("--data-dir", type=str, default="./data", help="Path to folder containing train.jsonl and dev.jsonl")
    parser.add_argument("--output-dir", type=str, default="./hmong_mvn_adapter", help="Directory to save LoRA adapter")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=2, help="Per device train batch size")
    parser.add_argument("--grad-accum", type=int, default=8, help="Gradient accumulation steps")
    parser.add_argument("--lr", type=float, default=1e-4, help="Learning rate")
    parser.add_argument("--max-length", type=int, default=512, help="Maximum sequence length")
    parser.add_argument("--use-4bit", action="store_true", default=True, help="Enable 4-bit QLoRA")
    parser.add_argument("--no-4bit", action="store_false", dest="use_4bit", help="Disable 4-bit quantization (use full bf16/fp16 LoRA)")
    return parser.parse_args()


def main():
    args = parse_args()
    print("=" * 60)
    print("  Qwen2.5-1.5B Vietnamese <-> Hmong MVN Fine-tuning")
    print("=" * 60)
    print(f"Base model dir: {args.model_dir}")
    print(f"Data dir:       {args.data_dir}")
    print(f"Output dir:     {args.output_dir}")
    print(f"Epochs:         {args.epochs}")
    print(f"4-bit QLoRA:    {args.use_4bit}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"GPU device:     {torch.cuda.get_device_name(0)}")
    print("=" * 60)

    # 1. Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(args.model_dir, use_fast=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 2. Load Datasets
    data_files = {
        "train": os.path.join(args.data_dir, "train.jsonl"),
        "validation": os.path.join(args.data_dir, "dev.jsonl"),
    }
    ds = load_dataset("json", data_files=data_files)
    print(f"Loaded {len(ds['train'])} train examples, {len(ds['validation'])} dev examples.")

    # 3. Model & Quantization Configuration
    has_bf16 = torch.cuda.is_available() and torch.cuda.is_bf16_supported()
    dtype = torch.bfloat16 if has_bf16 else (torch.float16 if torch.cuda.is_available() else torch.float32)

    quant_config = None
    if args.use_4bit and torch.cuda.is_available():
        try:
            quant_config = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_use_double_quant=True,
                bnb_4bit_compute_dtype=dtype,
            )
            print("Configured BitsAndBytes 4-bit quantization (NF4).")
        except Exception as e:
            print(f"Warning: bitsandbytes 4-bit setup failed ({e}), falling back to {dtype} LoRA.")
            quant_config = None

    model_kwargs = {"torch_dtype": dtype}
    if quant_config is not None:
        model_kwargs["quantization_config"] = quant_config
        model_kwargs["device_map"] = "auto"
    elif torch.cuda.is_available():
        model_kwargs["device_map"] = "auto"

    model = AutoModelForCausalLM.from_pretrained(args.model_dir, **model_kwargs)
    if quant_config is not None:
        model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False

    # 4. LoRA Configuration
    peft_config = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )

    # 5. Training Arguments
    training_args = SFTConfig(
        output_dir=args.output_dir,
        num_train_epochs=args.epochs,
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        gradient_accumulation_steps=args.grad_accum,
        gradient_checkpointing=True,
        optim="paged_adamw_8bit" if quant_config is not None else "adamw_torch",
        lr_scheduler_type="cosine",
        warmup_ratio=0.05,
        weight_decay=0.01,
        logging_steps=25,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        save_total_limit=2,
        max_length=args.max_length,
        completion_only_loss=True,
        eos_token="<|im_end|>",
        report_to="none",
        bf16=has_bf16,
        fp16=not has_bf16 and torch.cuda.is_available(),
        seed=20261031,
    )

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=ds["train"],
        eval_dataset=ds["validation"],
        peft_config=peft_config,
        processing_class=tokenizer,
    )

    print("\nStarting SFT training...")
    trainer.train()

    print(f"\nTraining completed! Saving LoRA adapter to {args.output_dir}...")
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print("All saved successfully!")


if __name__ == "__main__":
    main()

