"""Build the local text-only bilingual review sheet and a separate scoring key."""
import hashlib
import json
import random
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation


HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def main():
    output = HERE / "stage1_cham_mu.xlsx"
    if output.exists():
        previous = load_workbook(output, read_only=True)
        try:
            scores = previous["Chấm bản dịch"].iter_rows(min_row=2, min_col=5, max_col=8, values_only=True)
            if any(any(value is not None for value in row) for row in scores) or any(
                    previous["Hướng dẫn"][cell].value is not None for cell in ("B7", "B8", "B9")):
                raise FileExistsError(f"Review in progress: {output}")
        finally:
            previous.close()
    excluded = set(read("stage1_text_control.json")["excluded_ids"])
    groups = {}
    keys = {}
    for name, filename, field in (
        ("Sailor2 hiện tại Q8", "piper_scenes.json", "from_transcript"),
        ("Sailor2 v3.7 Q8", "v37_scenes.json", "from_transcript"),
        ("Qwen2.5 Q4", "stage1_qwen_q4.json", "prediction"),
    ):
        data = read(filename)
        corpus = data.get("rows") or {lang: block["rows"] for lang, block in data["results"].items()}
        for lang, records in corpus.items():
            for r in records:
                if r["id"] in excluded:
                    continue
                source = r.get("source", r.get("transcript"))
                case = groups.setdefault((lang, r["id"]), (source, {}))
                assert case[0] == source
                case[1].setdefault(r[field], []).append(name)
    rng = random.Random(20261129)
    cases = list(groups.items())
    rng.shuffle(cases)
    book = Workbook()
    sheet = book.active
    sheet.title = "Chấm bản dịch"
    sheet.append(["Mã", "Chiều", "Lời gốc", "Bản dịch cần chấm", "Đúng nghĩa 1–5",
                  "Tự nhiên 1–5", "Chi tiết thêm, bỏ, đổi", "Cách nói phù hợp tại xã"])
    for (lang, uid), (source, alternatives) in cases:
        assert sum(map(len, alternatives.values())) == 3
        choices = list(alternatives.items())
        rng.shuffle(choices)
        for prediction, models in choices:
            code = f"B{len(keys) + 1:03d}"
            keys[code] = dict(id=uid, lang=lang, models=models,
                              output_sha256=hashlib.sha256(prediction.encode()).hexdigest())
            sheet.append([code, "Việt → Mông" if lang == "vi" else "Mông → Việt", source, prediction])
    sheet.freeze_panes = "C2"
    sheet.auto_filter.ref = f"A1:H{sheet.max_row}"
    for col, width in zip("ABCDEFGH", (9, 18, 54, 54, 18, 18, 46, 46)):
        sheet.column_dimensions[col].width = width
    for row in sheet:
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    validation = DataValidation(type="whole", operator="between", formula1="1",
                                formula2="5", allow_blank=True, showErrorMessage=True)
    sheet.add_data_validation(validation)
    validation.add(f"E2:F{sheet.max_row}")
    notes = book.create_sheet("Hướng dẫn")
    for line in [
        "Phiếu chấm hội thoại đã dùng để phát triển. Chỉ gửi tệp Excel cho người chấm.",
        "Chấm từng bản độc lập theo cách nói người dân tại xã hiểu. Bỏ trống nếu chưa chắc.",
        "Đúng nghĩa từ 1 (sai ý chính) đến 5 (truyền đạt đủ mọi chi tiết).",
        "Tự nhiên từ 1 (rất khó hiểu) đến 5 (người tại địa bàn sẽ nói như vậy).",
        "Ghi rõ chi tiết thêm, bỏ hoặc đổi, nhất là tên, địa danh, số, ngày giờ, phủ định và thuật ngữ.",
        "Các mô hình cho cùng một bản dịch chỉ xuất hiện một lần trong cùng một lượt.",
        "Biến thể tiếng Mông và hệ chữ người chấm sử dụng", "Mã người chấm", "Ngày chấm",
    ]:
        notes.append([line])
    notes.column_dimensions["A"].width = 110
    notes.column_dimensions["B"].width = 42
    notes["A10"] = "Điền biến thể và hệ chữ vào B7, mã người chấm vào B8, ngày chấm vào B9. Giữ nguyên mã và nội dung câu."
    book.save(output)
    (HERE / "stage1_blind_key.json").write_text(json.dumps(keys, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
