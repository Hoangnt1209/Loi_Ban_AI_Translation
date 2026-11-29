"""Tạo bảng ký hiệu (phoneme_id_map) cho Piper phoneme_type=text với chữ Mông Việt Nam.

Bảng mặc định của piper1-gpl là bảng IPA: thiếu 'đ' và phần lớn dấu kết hợp của chữ Việt
(huyền, sắc, hỏi, nặng, mũ, trăng, móc) -> các ký tự này bị BỎ khi tiền xử lý ("ô" thành "o").
Giữ nguyên id của bảng mặc định (khớp embedding của checkpoint gốc), thêm ký tự thiếu vào sau.

Chạy trong venv piper1:  python make_phoneme_map.py <metadata.csv> <out.json>
"""
import json
import sys
import unicodedata

from piper.phoneme_ids import DEFAULT_PHONEME_ID_MAP

csv_path, out_path = sys.argv[1], sys.argv[2]
VIET = "gđ" + "".join(chr(c) for c in (0x300, 0x301, 0x303, 0x309, 0x323, 0x302, 0x306, 0x31B))

need = set(VIET)
for line in open(csv_path, encoding="utf-8"):
    text = line.rstrip("\n").split("|")[-1]
    need.update(unicodedata.normalize("NFD", text))

id_map = {k: list(v) for k, v in DEFAULT_PHONEME_ID_MAP.items()}
next_id = max(i for v in id_map.values() for i in v) + 1
added = []
for ch in sorted(need):
    if ch not in id_map:
        id_map[ch] = [next_id]
        added.append(f"{ch!r}(U+{ord(ch):04X})={next_id}")
        next_id += 1
assert next_id <= 256, f"quá 256 ký hiệu: {next_id}"
json.dump(id_map, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(id_map)} ký hiệu, thêm {len(added)}: {', '.join(added)}")
