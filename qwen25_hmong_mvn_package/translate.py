#!/usr/bin/env python3
"""
Test inference for Vietnamese <-> Hmong (Chữ Mông Việt Nam - MVN).
Can run on either merged model or base model + LoRA adapter.
"""

import argparse
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

SYSTEM_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). "
    "Chỉ dịch nội dung được cung cấp sang ngôn ngữ đích được chỉ định. "
    "Khi dịch sang tiếng Mông, luôn luôn sử dụng CHỮ MÔNG VIỆT NAM (với các nguyên âm tiếng Việt ă, â, đ, ê, ô, ơ, ư và các ký hiệu thanh điệu z, x, r, s, v, l). "
    "Giữ nguyên ý nghĩa, phủ định, thời gian, số lượng, tên riêng và mức độ chắc chắn. "
    "Không giải thích, không thêm bớt thông tin ngoài văn bản cần dịch."
)


def parse_args():
    parser = argparse.ArgumentParser(description="Bidirectional VI <-> MVN Translation")
    parser.add_argument("--model-path", type=str, default="./merged_hmong_mvn_model", help="Path to merged model or base model")
    parser.add_argument("--adapter-path", type=str, default=None, help="Optional LoRA adapter path (if model-path is base model)")
    parser.add_argument("--direction", choices=["vi2mvn", "mvn2vi"], default="vi2mvn", help="Translation direction")
    parser.add_argument("--text", type=str, default="Chào bạn, hôm nay bạn có khỏe không?", help="Text to translate")
    parser.add_argument("--num-beams", type=int, default=3, help="Beam search size (default: 3)")
    parser.add_argument("--repetition-penalty", type=float, default=1.15, help="Repetition penalty (default: 1.15)")
    return parser.parse_args()


def main():
    args = parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading model on {device}...")

    tokenizer = AutoTokenizer.from_pretrained(args.model_path, use_fast=True)
    dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
    model = AutoModelForCausalLM.from_pretrained(
        args.model_path,
        torch_dtype=dtype if device == "cuda" else torch.float32,
        device_map="auto" if device == "cuda" else None,
    )

    if args.adapter_path:
        print(f"Loading LoRA adapter from {args.adapter_path}...")
        model = PeftModel.from_pretrained(model, args.adapter_path)

    model.eval()

    if args.direction == "vi2mvn":
        instruction = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam)."
    else:
        instruction = "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt."

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"{instruction}\n\nVăn bản cần dịch:\n{args.text}"},
    ]

    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

    print(f"\n--- Input ({args.direction}) ---")
    print(args.text)
    print("--- Translating ---")

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            num_beams=args.num_beams,
            repetition_penalty=args.repetition_penalty,
            no_repeat_ngram_size=3,
            do_sample=False,
            eos_token_id=tokenizer.encode("<|im_end|>")[-1],
        )

    response = tokenizer.decode(outputs[0][inputs.input_ids.shape[-1]:], skip_special_tokens=True).strip()
    print(f"--- Result ---\n{response}\n")


if __name__ == "__main__":
    main()

