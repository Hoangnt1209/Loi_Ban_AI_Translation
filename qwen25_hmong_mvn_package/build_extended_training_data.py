import json
import os

BASE_PAIRS = r"c:\Users\Admin\Documents\learn\voice_recognition\pairs_vi_mvn.jsonl"
NEW_PAIRS = r"c:\Users\Admin\Documents\learn\voice_recognition\pairs_codeswitching_2k.jsonl"
MERGED_PAIRS = r"c:\Users\Admin\Documents\learn\voice_recognition\pairs_vi_mvn_extended_10k.jsonl"
OUT_DIR = r"c:\Users\Admin\Documents\learn\voice_recognition\qwen25_hmong_mvn_package\data"

all_pairs = []
with open(BASE_PAIRS, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            all_pairs.append(json.loads(line))

with open(NEW_PAIRS, "r", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            all_pairs.append(json.loads(line))

print(f"Total merged pairs: {len(all_pairs)}")

with open(MERGED_PAIRS, "w", encoding="utf-8") as f:
    for p in all_pairs:
        f.write(json.dumps(p, ensure_ascii=False) + "\n")

SYSTEM_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). "
    "Chỉ dịch nội dung được cung cấp sang ngôn ngữ đích được chỉ định. "
    "Khi dịch sang tiếng Mông, luôn luôn sử dụng CHỮ MÔNG VIỆT NAM (với các nguyên âm tiếng Việt ă, â, đ, ê, ô, ơ, ư và các ký hiệu thanh điệu z, x, r, s, v, l). "
    "Giữ nguyên ý nghĩa, tên riêng, chức danh và các từ mượn hành chính nếu có. "
    "Không giải thích, không thêm bớt thông tin ngoài văn bản cần dịch."
)

splits = {"train": [], "dev": [], "test": []}

for p in all_pairs:
    sp = p.get("split", "train")
    if sp not in splits:
        sp = "train"
    vi = p["vi"].strip()
    mvn = p["mvn"].strip()
    sid = p.get("source_id", "")
    cat = p.get("category", "")

    # 1. vi -> mvn
    splits[sp].append({
        "prompt": (
            f"<|im_start|>system\n{SYSTEM_PROMPT}<|im_end|>\n"
            f"<|im_start|>user\nDịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam).\n\n"
            f"Văn bản cần dịch:\n{vi}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        ),
        "completion": f"{mvn}<|im_end|>",
        "direction": "vi_to_mvn",
        "source_id": sid,
        "category": cat
    })

    # 2. mvn -> vi
    splits[sp].append({
        "prompt": (
            f"<|im_start|>system\n{SYSTEM_PROMPT}<|im_end|>\n"
            f"<|im_start|>user\nDịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt.\n\n"
            f"Văn bản cần dịch:\n{mvn}<|im_end|>\n"
            f"<|im_start|>assistant\n"
        ),
        "completion": f"{vi}<|im_end|>",
        "direction": "mvn_to_vi",
        "source_id": sid,
        "category": cat
    })

for sp, items in splits.items():
    out_file = os.path.join(OUT_DIR, f"{sp}.jsonl")
    with open(out_file, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"Saved {len(items)} bidirectional examples to {out_file}")

