"""Đóng gói dataset 1 giọng cho Piper bản mới (piper1-gpl, --data.phoneme_type text).

Đầu vào : câu đã cắt (process.py --out-dir data/segments_daily) + danh sách id giữ lại
          (filter_tts_segments.py --spk-ref ... -> tts_keep_ids.txt)
Đầu ra  : <out>/wav/<id>.wav (hardlink/copy wav22) + <out>/metadata.csv dạng "<id>.wav|<văn bản>"

Văn bản được chuẩn hóa bằng normalize_text(verbalize_numbers(...)); app phải dùng ĐÚNG 2 hàm này (port sang JS/Java)
trước khi đưa chữ vào model, vì với phoneme_type=text mỗi ký tự (sau NFD) là một token.

python build_piper_voice1.py                       # mặc định data/segments_daily -> ../hmong_piper_vn/dataset_voice1
"""
import argparse
import collections
import json
import os
import re
import shutil
import unicodedata

from hmong_text import verbalize_numbers

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

_QUOTES = re.compile(r"[\"“”„«»‘’`´]")
_DASHES = re.compile(r"[–—―]")
_ALLOWED = re.compile(r"[^a-zà-ỹđ' ,.?!;:\-]")


def normalize_text(text: str) -> str:
    """Chữ thường, NFC, bỏ ngoặc kép, gộp dấu gạch, chỉ giữ chữ Latin có dấu Việt + dấu câu cơ bản."""
    t = unicodedata.normalize("NFC", text).lower()
    t = _QUOTES.sub(" ", t)
    t = _DASHES.sub(", ", t)
    t = t.replace("…", ".").replace("(", ", ").replace(")", ", ")
    t = _ALLOWED.sub(" ", t)
    t = re.sub(r"\s+([,.?!;:])", r"\1", t)
    t = re.sub(r"([,.?!;:])(?=[,.?!;:])", "", t)  # ",." -> "."
    t = re.sub(r"\s+", " ", t).strip(" ,;:")
    if t and t[-1] not in ".?!":
        t += "."
    return t


def link_or_copy(src, dst):
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seg-dir", default=os.path.join(HERE, "data", "segments_daily"))
    ap.add_argument("--keep", help="mặc định <seg-dir>/tts_keep_ids.txt")
    ap.add_argument("--out", default=os.path.join(ROOT, "hmong_piper_vn", "dataset_voice1"))
    ap.add_argument("--min-words", type=int, default=3)
    args = ap.parse_args()

    keep = set(open(args.keep or os.path.join(args.seg_dir, "tts_keep_ids.txt"), encoding="utf-8").read().split())
    rows = [json.loads(l) for l in open(os.path.join(args.seg_dir, "segments.jsonl"), encoding="utf-8") if l.strip()]
    os.makedirs(os.path.join(args.out, "wav"), exist_ok=True)

    lines, dur, skipped = [], 0.0, collections.Counter()
    symbols = collections.Counter()
    for r in rows:
        if r["id"] not in keep:
            continue
        src = os.path.join(args.seg_dir, "wav22", r["id"] + ".wav")
        if not os.path.exists(src):
            skipped["no_wav"] += 1
            continue
        text = normalize_text(verbalize_numbers(r["text"]))
        if re.search(r"\d", text):
            skipped["digits_left"] += 1
            continue
        if len(text.split()) < args.min_words:
            skipped["too_short"] += 1
            continue
        link_or_copy(src, os.path.join(args.out, "wav", r["id"] + ".wav"))
        lines.append(f"{r['id']}.wav|{text}\n")
        symbols.update(unicodedata.normalize("NFD", text))
        dur += r["duration"]

    with open(os.path.join(args.out, "metadata.csv"), "w", encoding="utf-8", newline="\n") as f:
        f.writelines(lines)
    print(f"[✓] {len(lines)} câu, {dur / 3600:.2f} giờ -> {args.out}")
    if skipped:
        print("    bỏ:", dict(skipped))
    print(f"    {len(symbols)} ký hiệu (NFD) — phải < 256:", "".join(sorted(symbols)))


if __name__ == "__main__":
    main()
