#!/usr/bin/env python3
"""
Merge LoRA adapter weights back into base model to produce a full safetensors checkpoint,
ready for direct inference or GGUF conversion via llama.cpp.
"""

import os
import argparse
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


def parse_args():
    parser = argparse.ArgumentParser(description="Merge LoRA adapter into base model")
    parser.add_argument("--base-model", type=str, default="./base_model", help="Path to base model folder")
    parser.add_argument("--adapter-dir", type=str, default="./hmong_mvn_adapter", help="Path to LoRA adapter folder")
    parser.add_argument("--output-dir", type=str, default="./merged_hmong_mvn_model", help="Path to save merged model")
    return parser.parse_args()


def main():
    args = parse_args()
    print(f"Loading base model from: {args.base_model}...")
    dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
    base_model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        torch_dtype=dtype,
        device_map="cpu",
    )
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, use_fast=True)

    print(f"Loading LoRA adapter from: {args.adapter_dir}...")
    model = PeftModel.from_pretrained(base_model, args.adapter_dir)

    print("Merging adapter weights into base model...")
    merged_model = model.merge_and_unload()

    print(f"Saving merged model to: {args.output_dir}...")
    os.makedirs(args.output_dir, exist_ok=True)
    merged_model.save_pretrained(args.output_dir, safe_serialization=True)
    tokenizer.save_pretrained(args.output_dir)
    print("Merge complete! Standalone HuggingFace model saved successfully.")


if __name__ == "__main__":
    main()

