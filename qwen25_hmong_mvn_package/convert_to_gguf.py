#!/usr/bin/env python3
"""
Convert merged HuggingFace model to GGUF format and quantize (q4_k_m, q8_0, etc.)
Requires llama.cpp tools (convert_hf_to_gguf.py and llama-quantize).
"""

import os
import sys
import subprocess
import argparse


def parse_args():
    parser = argparse.ArgumentParser(description="Convert merged model to GGUF")
    parser.add_argument("--model-dir", type=str, default="./merged_hmong_mvn_model", help="Merged model directory")
    parser.add_argument("--out-dir", type=str, default="./gguf_output", help="Directory for exported GGUF files")
    parser.add_argument("--llama-cpp-dir", type=str, default=None, help="Path to cloned llama.cpp repository")
    return parser.parse_args()


def main():
    args = parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    f16_gguf = os.path.join(args.out_dir, "hmong-mvn-qwen2.5-1.5b-f16.gguf")

    print("=" * 60)
    print("  GGUF Export Guide for Qwen2.5-1.5B Hmong MVN")
    print("=" * 60)

    # Check if llama.cpp convert script exists
    convert_script = None
    if args.llama_cpp_dir:
        candidate = os.path.join(args.llama_cpp_dir, "convert_hf_to_gguf.py")
        if os.path.exists(candidate):
            convert_script = candidate

    if convert_script:
        print(f"Running conversion: python {convert_script} {args.model_dir} --outfile {f16_gguf} --outtype f16")
        cmd = [sys.executable, convert_script, args.model_dir, "--outfile", f16_gguf, "--outtype", "f16"]
        subprocess.run(cmd, check=True)
        print(f"Exported F16 GGUF to: {f16_gguf}")

        # Quantize to q4_k_m and q8_0 if llama-quantize binary is found
        for q_type in ["q4_k_m", "q8_0"]:
            q_out = os.path.join(args.out_dir, f"hmong-mvn-qwen2.5-1.5b-{q_type}.gguf")
            quant_bin = os.path.join(args.llama_cpp_dir, "build", "bin", "llama-quantize")
            if not os.path.exists(quant_bin):
                quant_bin = "llama-quantize"
            try:
                print(f"Quantizing to {q_type} -> {q_out}")
                subprocess.run([quant_bin, f16_gguf, q_out, q_type], check=True)
            except Exception as e:
                print(f"Could not quantize {q_type}: {e}")
    else:
        print("Note: llama.cpp convert script not found locally.")
        print("To convert to GGUF, run the following commands with llama.cpp:")
        print("1. git clone https://github.com/ggerganov/llama.cpp")
        print("2. pip install -r llama.cpp/requirements.txt")
        print(f"3. python llama.cpp/convert_hf_to_gguf.py {args.model_dir} --outfile {f16_gguf} --outtype f16")
        print(f"4. llama-quantize {f16_gguf} {os.path.join(args.out_dir, 'hmong-mvn-qwen2.5-1.5b-q4_k_m.gguf')} q4_k_m")
        print(f"5. llama-quantize {f16_gguf} {os.path.join(args.out_dir, 'hmong-mvn-qwen2.5-1.5b-q8_0.gguf')} q8_0")


if __name__ == "__main__":
    main()

