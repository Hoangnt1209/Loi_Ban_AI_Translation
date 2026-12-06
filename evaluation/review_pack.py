"""Package the conversation cards, listening sheet and paired audio for offline review."""

import argparse
import csv
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from rapidfuzz.distance import Levenshtein
from paired_diagnostic import spoken_text


def build(waves, dest):
    here = Path(__file__).parent

    def read(name):
        return json.loads((here / name).read_text(encoding="utf8"))

    data = read("piper_scenes.json")["rows"]
    overlap = {r["id"]: r for r in read("overlap.json")["rows"]}
    book = Workbook()
    cards = book.active
    cards.title = "Tình huống thực địa"
    cards.append(["Tình huống", "Nhiệm vụ cho hai người nói", "Chi tiết cần đối chiếu", "Đã thử"])
    for scene in read("scenes.json"):
        cards.append([scene["scene"], scene["field_task"], scene["check"], "TTS hai chiều"])
    with (here / "field_scenarios.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            cards.append([*row.values(), "Chờ thu thực địa"])
    turns = book.create_sheet("Nghe và đối chiếu")
    turns.append(["Tình huống", "Lượt", "Chiều dịch", "Nghe WAV", "Lời đưa vào TTS",
                  "Zipformer", "Bản dịch tham khảo tạm", "Sailor2 từ lời chuẩn",
                  "Sailor2 từ audio", "Trùng/gần trùng ngữ liệu đã rà",
                  "Lỗi thêm", "Lỗi bỏ", "Lỗi đổi", "Đúng nghĩa 1–5", "Tự nhiên 1–5",
                  "Tầng lỗi và cách sửa bản tham khảo", "Số phép sửa ASR", "Điểm cần nghe / đối chiếu",
                  "v3.7 từ lời chuẩn", "v3.7 từ cùng WAV", "Zipformer khi thêm nhiễu 10 dB",
                  "Sailor2 hiện tại từ audio nhiễu"])
    def indexed(name):
        return {(lang, r["id"]): r for lang, rows in read(name)["rows"].items() for r in rows}
    candidate = indexed("v37_scenes.json")
    noisy = indexed("noisy_scenes.json")
    android_stories = indexed("android_span_stories.json")
    android_before = indexed("android_before_span_all.json")
    android_after = indexed("android_span_all.json")
    app = book.create_sheet("Android ngoại tuyến")
    app.append(["Tình huống", "Lượt", "Chiều dịch", "Nghe WAV", "Lời đưa vào TTS", "Zipformer trên APK",
                "Tham khảo tạm", "APK dịch từ lời chuẩn", "APK dịch từ audio", "Cảnh báo nhận dạng cũ",
                "Cảnh báo nhận dạng mới", "Kết quả ở bước dịch", "Lý do kiểm tra bản dịch", "Điểm cần nghe hoặc đọc lại"])
    field = book.create_sheet("Phiếu thu mới")
    field.append(["Mã người", "Mã phiên", "Mã cuộc thoại / họ câu", "Mã lượt", "Ngôn ngữ nguồn",
                  "Biến thể tự khai", "Điều kiện thu", "Tệp âm thanh", "Nguyên văn nghe được",
                  "Dịch tham chiếu", "Mã người duyệt", "Trạng thái", "Phần chưa rõ"])
    stories = book.create_sheet("Nghe bài kể dài")
    stories.append(["Bài kể", "Chiều dịch", "Nghe WAV", "Giây", "Lời đưa vào TTS", "Zipformer",
                    "Tham khảo tạm", "Sailor2 từ lời chuẩn", "Sailor2 từ audio",
                    "Android từ lời chuẩn", "Android chép từ audio", "Android từ audio", "Lý do giữ bản dịch"])
    notes = book.create_sheet("Cách dùng")
    for line in [
        "Giải nén toàn bộ gói vào cùng một thư mục. Bấm Nghe WAV trên trang Nghe và đối chiếu.",
        "88 WAV lượt đơn và 6 WAV bài kể dài là giọng tổng hợp. Các bản Mông dùng hệ chữ MVN và đang chờ người thông thạo biến thể mục tiêu duyệt.",
        "Mỗi lượt được phát riêng ở hai chiều. Các lượt đứng cùng tình huống không đo khả năng nhớ các lượt trước.",
        "Để thu thực địa, dùng nhiệm vụ mở ở trang đầu. Mỗi bên kể bằng lời của mình, có thể hỏi thêm hoặc đính chính. Dùng thông tin hư cấu khi thử họ tên, giấy tờ và lịch hẹn.",
        "Ghi mã người, phiên và cuộc thoại trước khi thu. Dành riêng người và phiên cho train, validation hoặc test trước khi lựa chọn mô hình. Tách các gia đình câu có cùng ý hoặc chỉ đổi địa danh.",
        "Người duyệt nghe audio trước, chép nguyên văn và viết bản dịch của mình trước khi đối chiếu với mô hình. Ghi phần chưa rõ và biến thể tiếng Mông. Thực hiện đánh giá mù riêng khi so checkpoint.",
        "Đối chiếu nơi chốn, người, con số, ngày giờ, phủ định, vai nói và trình tự. Ghi riêng chi tiết bị thêm, bỏ, đổi. Với sự kiện được kể lại, kiểm tra ai chứng kiến và ai chỉ nghe kể.",
        "Chấm 1 nếu sai nghĩa chính hoặc rất khó hiểu, 3 nếu hiểu được nhưng cần sửa, 5 nếu đúng nghĩa hoặc tự nhiên trọn vẹn. Bỏ trống khi chưa đủ khả năng đánh giá.",
        "Các lời thoại hành chính là ngữ liệu thử phiên dịch. Khi đánh giá, đối chiếu lời gốc với lời dịch. Giữ bản thu người thật và bộ test cuối ngoài gói này.",
        "Trang Android ngoại tuyến ghi kết quả thật của hai bản APK trên cùng máy giả lập ở chế độ máy bay. Ô dịch trống có thể do cần xác nhận bản chép hoặc do bản dịch chưa giữ được thông tin.",
    ]:
        notes.append([line])

    temp = dest.with_suffix(".tmp")
    with ZipFile(temp, "w", compression=ZIP_DEFLATED) as archive:
        def add_audio(lang, uid):
            name = f"audio/{lang}-{uid}.wav"
            archive.write(waves / Path(name).name, name)
            return name

        for lang, rows in data.items():
            for r in rows:
                uid = r["id"]
                name = add_audio(lang, uid)
                similarities = [hit["similarity"] for key, hit in overlap[uid].items() if key != "id" and hit]
                edits = Levenshtein.distance(spoken_text(r["transcript"]).split(), spoken_text(r["asr"]).split())
                if edits:
                    hint = "Nghe lại TTS và đối chiếu ASR trước, sau đó so hai bản dịch."
                elif r["from_transcript"] != r["from_audio"]:
                    hint = "ASR khớp sau chuẩn hóa. So chữ hoa, dấu câu và độ ổn định của dịch."
                else:
                    hint = "ASR khớp sau chuẩn hóa. Đối chiếu nghĩa và bản tham khảo."
                other = candidate[lang, uid]
                noise = noisy[lang, uid]
                turns.append([r["scene"], r["turn"], "Việt → Mông" if lang == "vi" else "Mông → Việt",
                              "Nghe WAV", r["transcript"], r["asr"], r["translation_reference"],
                              r["from_transcript"], r["from_audio"],
                              f"{max(similarities):.0f}%" if similarities else "Chưa thấy ở ngưỡng 90%",
                              None, None, None, None, None, None, edits, hint,
                              other["from_transcript"], other["from_audio"], noise["asr"], noise["from_audio"]])
                link = turns.cell(turns.max_row, 4)
                link.hyperlink = name
                link.style = "Hyperlink"
                old, new = android_before[lang, uid], android_after[lang, uid]
                if new["review"]:
                    check = "Dừng trước bước dịch. Nghe WAV và kiểm tra phần ASR yêu cầu xác nhận."
                elif not new["from_transcript"]:
                    check = "Đầu vào chuẩn cũng bị giữ. Kiểm tra bản dịch từ lời chuẩn trước."
                elif spoken_text(new["asr"]) != spoken_text(r["transcript"]):
                    check = "ASR khác lời gốc. So hai bản dịch để tìm chi tiết sai lan từ nhận dạng."
                elif new["from_audio"] != new["from_transcript"]:
                    check = "Các từ ASR khớp sau chuẩn hóa. Rà dấu câu, chữ hoa và khác biệt đường dịch."
                else:
                    check = "Hai đường cho cùng bản dịch. Đối chiếu nghĩa với bản tham khảo và lời nói."
                app.append([r["scene"], r["turn"], "Việt → Mông" if lang == "vi" else "Mông → Việt",
                            "Nghe WAV", r["transcript"], new["asr"], r["translation_reference"],
                            new["from_transcript"], new["from_audio"], old.get("message"), new.get("message"),
                            "Cần xác nhận ASR" if new["review"] else new["voice_route"], new.get("voice_message"), check])
                app.cell(app.max_row, 4).hyperlink = name
                app.cell(app.max_row, 4).style = "Hyperlink"
        for lang, rows in read("piper_stories.json")["rows"].items():
            for r in rows:
                android = android_stories[lang, r["id"]]
                stories.append([r["scene"], "Việt → Mông" if lang == "vi" else "Mông → Việt",
                                "Nghe WAV", round(r["seconds"], 1), r["transcript"], r["asr"],
                                r["translation_reference"], r["from_transcript"], r["from_audio"],
                                android["from_transcript"], android["asr"], android["from_audio"],
                                (android.get("message") or "Cần xác nhận ASR") if android["review"]
                                else android.get("voice_message")])
                link = stories.cell(stories.max_row, 3)
                link.hyperlink = add_audio(lang, r["id"])
                link.style = "Hyperlink"
        for sheet, widths, height in [
            (cards, [39, 84, 67, 21], 56), (turns, [32, 7, 16, 13] + [54]*5 + [23]*8 + [54]*5, 85),
            (field, [20]*8 + [48]*2 + [20]*3, 50), (notes, [108], 45),
            (stories, [42, 16, 13, 8] + [68]*9, 120),
            (app, [37, 7, 17, 13] + [58]*10, 85),
        ]:
            sheet.freeze_panes = "A2" if sheet != turns else "E2"
            for idx, width in enumerate(widths, 1):
                sheet.column_dimensions[get_column_letter(idx)].width = width
            if sheet != notes:
                sheet.auto_filter.ref = sheet.dimensions
            for i, row in enumerate(sheet, 1):
                head = i == 1 and sheet != notes
                sheet.row_dimensions[i].height = 32 if head else height
                for cell in row:
                    cell.alignment = Alignment(wrap_text=True, vertical="center")
                    if head:
                        cell.fill = PatternFill("solid", fgColor="184B46")
                        cell.font = Font(color="FFFFFF", bold=True)
        xlsx = io.BytesIO()
        book.save(xlsx)
        archive.writestr("Kich-ban-va-phieu-doi-chieu.xlsx", xlsx.getvalue())
    temp.replace(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("waves", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build(args.waves, args.destination)
