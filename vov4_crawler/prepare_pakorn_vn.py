"""Làm sạch và chuyển đổi bộ Pakorn (1.982 câu RPA) sang Chữ Mông Việt Nam chuẩn:
  1. Đổi toàn bộ chữ số (năm, số đếm, phần trăm) sang chữ tiếng Mông trước khi chuyển hệ chữ.
  2. Loại bỏ các câu bị cắt ngang ở ranh giới 10s (không kết thúc bằng dấu câu hoặc bị đứt từ)
     hoặc chứa từ tiếng Anh / chữ Thái không chuẩn.
  3. Chuyển đổi từng âm tiết RPA -> Chữ Mông Việt Nam qua orthography.py.
  4. Xuất metadata chuẩn cho:
     - Piper TTS (speaker_id = 0: Pakorn Nam)
     - Zipformer ASR (chữ thường, không dấu câu)
"""
import json
import os
import re
import zipfile

from orthography import convert_text_rpa_to_vn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAKORN_ZIP = os.path.join(ROOT, "hmong_pakorn_dataset.zip")
PAKORN_DIR = os.path.join(ROOT, "vov4_crawler", "data", "pakorn_raw")
OUT_DIR = os.path.join(ROOT, "vov4_crawler", "data", "pakorn_vn")

DIGITS_RPA = {
    0: "npaum",
    1: "ib",
    2: "ob",
    3: "peb",
    4: "plaub",
    5: "tsib",
    6: "rau",
    7: "xya",
    8: "yim",
    9: "cuaj",
}


def number_to_rpa(n: int) -> str:
    """Chuyển số nguyên dương (0 -> 999,999,999) sang chữ Hmong RPA."""
    if n == 0:
        return "xoom"
    parts = []
    if n >= 1_000_000:
        m = n // 1_000_000
        parts.append(f"{number_to_rpa(m)} lab")
        n %= 1_000_000
    if n >= 1_000:
        t = n // 1_000
        parts.append(f"{number_to_rpa(t)} txhiab")
        n %= 1_000
    if n >= 100:
        h = n // 100
        parts.append(f"{DIGITS_RPA[h]} pua")
        n %= 100
    if n >= 10:
        d = n // 10
        u = n % 10
        if d == 1:
            parts.append("kaum" if u == 0 else f"kaum {DIGITS_RPA[u]}")
        else:
            parts.append(f"{DIGITS_RPA[d]} caug" if u == 0 else f"{DIGITS_RPA[d]} caug {DIGITS_RPA[u]}")
    elif n > 0:
        parts.append(DIGITS_RPA[n])
    return " ".join(parts)


THAI_RE = re.compile(r"[\u0E00-\u0E7F]")
# Các từ tiếng Anh phổ biến trong bộ Pakorn không đọc theo âm Hmong
ENG_UPPER_RE = re.compile(r"\b[A-Z]{2,}\b|\b(?:National|Steering|Committee|Laos|Prime|Minister|Ministry|Government|World|Bank|United|Nations|Covid|COVID|ASEAN|Facebook|YouTube|Google|Province|District)\b")


def verbalize_numbers_rpa(text: str) -> str:
    # Xoá dấu phẩy ngăn cách hàng nghìn trong số: 6,744,759 -> 6744759
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    # Số thập phân: 50.7 -> 50 phawv 7
    text = re.sub(r"(\d+)\.(\d+)", lambda m: f"{m.group(1)} phawv {m.group(2)}", text)
    # Phần trăm: 70% -> 70 feem pua
    text = re.sub(r"(\d+)\s*%", lambda m: f"{m.group(1)} feem pua", text)

    def _rep(m):
        val = int(m.group(0))
        if val > 999_999_999:
            return m.group(0)
        return number_to_rpa(val)

    return re.sub(r"\b\d+\b", _rep, text)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    meta_in = os.path.join(PAKORN_DIR, "transcripts.txt")
    if not os.path.exists(meta_in):
        print(f"[*] Giải nén {PAKORN_ZIP} -> {PAKORN_DIR}...")
        os.makedirs(PAKORN_DIR, exist_ok=True)
        with zipfile.ZipFile(PAKORN_ZIP, "r") as zf:
            zf.extractall(PAKORN_DIR)
    lines = [l.strip() for l in open(meta_in, encoding="utf-8") if l.strip()]

    kept_tts, kept_asr = [], []
    stats = {"total": len(lines), "thai_or_eng": 0, "mid_cut_number": 0, "kept": 0, "tts_strict": 0}

    for i, line in enumerate(lines):
        wav_fn, text = line.split("|", 1)
        utt_id = os.path.splitext(wav_fn.strip())[0]
        text = text.strip()

        # 1. Loại bỏ câu có chữ Thái hoặc từ tiếng Anh nguyên cụm
        if THAI_RE.search(text) or ENG_UPPER_RE.search(text):
            stats["thai_or_eng"] += 1
            continue

        # 2. Phát hiện câu bị cắt đứt giữa số ở đầu/cuối câu (như hmong_00003 kết thúc bằng '6,7' và hmong_00004 bắt đầu bằng '744,759')
        if re.search(r"\d+,\d*$", text) or re.match(r"^\d", text):
            stats["mid_cut_number"] += 1
            continue

        # 3. Đổi số sang chữ RPA rồi chuyển toàn câu sang Chữ Mông Việt Nam
        text_rpa_clean = verbalize_numbers_rpa(text)
        if re.search(r"\d", text_rpa_clean):
            continue

        text_vn = convert_text_rpa_to_vn(text_rpa_clean)
        # Dọn khoảng trắng và dấu câu thừa
        text_vn = re.sub(r"\s+", " ", text_vn).strip()
        text_asr = re.sub(r"[^\w\s]", " ", text_vn.lower())
        text_asr = re.sub(r"\s+", " ", text_asr).strip()

        wav_path = os.path.join(PAKORN_DIR, "wavs", wav_fn.strip())
        if not os.path.exists(wav_path):
            continue

        stats["kept"] += 1
        rec = {
            "id": utt_id,
            "wav": wav_path,
            "speaker_id": 0,
            "speaker": "pakorn_male",
            "gender": "male",
            "text_rpa": text_rpa_clean,
            "text_vn": text_vn,
            "text_asr": text_asr,
            "ends_with_punct": text[-1] in ".!?",
        }
        kept_asr.append(rec)
        # Với TTS, chỉ lấy những câu kết thúc trọn vẹn bằng dấu chấm câu để nhịp ngắt cuối câu tự nhiên
        if rec["ends_with_punct"]:
            stats["tts_strict"] += 1
            kept_tts.append(rec)

    with open(os.path.join(OUT_DIR, "pakorn_asr_vn.jsonl"), "w", encoding="utf-8") as f:
        for r in kept_asr:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    with open(os.path.join(OUT_DIR, "pakorn_tts_vn.jsonl"), "w", encoding="utf-8") as f:
        for r in kept_tts:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("[✓] Thống kê làm sạch & chuyển hệ chữ Pakorn -> Mông Việt Nam:")
    print(json.dumps(stats, indent=2, ensure_ascii=False))
    print("\nMẫu 3 câu sau khi chuyển sang Chữ Mông Việt Nam:")
    for r in kept_tts[:3]:
        print(f"  [{r['id']}] RPA: {r['text_rpa'][:85]}")
        print(f"           VN : {r['text_vn'][:85]}")


if __name__ == "__main__":
    main()
