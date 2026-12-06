"""Create a local listening/review list from current APK and diagnostic runs. Evaluation only."""

import argparse
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from rapidfuzz.distance import Levenshtein

from paired_diagnostic import read, spoken_text

HERE = Path(__file__).parent
# Human-readable observations on the displayed Vietnamese outputs, never consumed by inference or training.
NOTES = {
    "READ_CORE_005": "Từ audio, tự thêm tên Châu và chuyển tuổi thành số tháng.",
    "office-4": "Tên người đổi trong bản dịch từ audio. Bản nhập chuẩn giữ tên.",
    "READ_NEW_2021": "Từ audio, tự thêm bút chì.",
    "office-1": "Từ audio, báo mất giấy khai sinh thành tự giới thiệu là người mẫu giấy tờ.",
    "office-2": "Từ audio, hỏi cần mang giấy gì thành hỏi có phải ghi nhận thông tin.",
    "office-3": "Từ audio, lời mời đến xã buổi sáng thành kế hoạch đi ngày mai. Bản nhập chuẩn cũng thiếu địa điểm.",
    "READ_EXT_170": "Lời chuẩn bị dịch thành xin cấp lại bằng lái ngày mai, sai loại giấy và mốc bảy ngày.",
    "READ_CORE_003": "Bản nhập chuẩn đổi chưa nghe rõ thành vẫn nghe rõ. Bản từ audio tự thêm nghe kém một bên tai.",
    "READ_CORE_004": "Từ audio, lời cảm ơn thành mô tả đau đốt sống cổ.",
    "READ_CORE_097": "Từ audio mất hướng rẽ phải và số mét cụ thể. Bản nhập chuẩn cũng mất hai chi tiết.",
    "READ_NEW_2233": "Từ audio, nghe nói có khói gần chợ thành có thể bị dị ứng thực phẩm.",
    "READ_NEW_2043": "Từ audio, thêm cảm xúc hoảng hốt.",
    "READ_EXT_172": "Từ audio, mất lời cảnh báo khóa SIM, phong tỏa tài khoản và hành động tắt máy.",
    "READ_NEW_2001": "Từ audio, không hiểu thành không thể nóng bỏng được nữa.",
    "READ_CORE_098": "Từ audio, đổi địa danh, mất giờ 7 giờ 30 và mục đích phòng cháy rừng.",
    "READ_EXT_194": "Từ audio, phòng cháy rừng thành phòng dịch bệnh. Bản nhập chuẩn cũng sai chủ đề.",
    "READ_NEW_2024": "Từ audio, xin giá tốt hơn thành cần ghế thoải mái hơn.",
    "READ_CORE_007": "Lời chuẩn mời ăn cơm chiều thành nhờ mua rau buổi trưa.",
    "READ_EXT_151": "Lời chuẩn nhờ mang cáng và bông băng đến đầu dốc thành gọi xe đi bệnh viện huyện.",
    "READ_NEW_2228": "Từ audio, tin đường chưa ngập thành rủ đi bộ tới chợ.",
    "READ_CORE_095": "Lời chuẩn nói xe chạy 6 giờ sáng hằng ngày thành từ sáng sớm hôm kia.",
    "story-papers": "Bản nhập chuẩn đổi chưa nghe rõ thành vẫn nghe rõ và đổi việc rơi ví thành hết tiền.",
    "story-witness": "Bản nhập chuẩn đảo ý chưa nghe rõ thành vẫn nghe rõ.",
}


def build(field, regional, output):
    book = Workbook()
    guide = book.active
    guide.title = "Cách đọc"
    hdr = ["Nhóm", "Tình huống / nguồn", "Mã lượt", "Chiều", "Nội dung tiếng Việt để tìm",
           "Nguyên văn nguồn", "Zipformer nghe được", "Số lỗi từ ASR", "Bản dịch tham khảo",
           "Dịch từ lời chuẩn", "Dịch từ audio", "Chi tiết cần kiểm tra", "Thông báo từ app"]
    sheets = {}
    for name in ("Câu yếu trên APK", "Chờ duyệt nghĩa", "Lượt khớp tham khảo", "Chạy mô hình riêng",
                 "Nhiễu mô phỏng", "Thu địa phương chưa duyệt"):
        sh = sheets[name] = book.create_sheet(name)
        sh.append(hdr)
    probes = {r["id"]: r for r in read(HERE / "dialogue_probes.json")}

    def add(r, lang, dataset, target=None):
        uid = r["id"]
        ref, hyp = r["transcript"], r["asr"]
        gold, typed, voice = r.get("translation_reference"), r.get("from_transcript"), r.get("from_audio")
        edits = Levenshtein.distance(spoken_text(ref).split(), spoken_text(hyp).split())
        labels, notes = [], []
        if r.get("review"):
            labels.append("Cần xác nhận ASR")
        if edits:
            labels.append("ASR khác lời chuẩn")
        if gold and (typed == "" or voice == ""):
            labels.append("Thiếu bản dịch")
        if target is None:
            if lang == "mvn" and uid in NOTES:
                notes.append(NOTES[uid])
            names = probes.get(uid, {})
            for name in names.get("places", []) + names.get("people", []):
                for label, out in (("lời chuẩn", typed), ("audio", voice)):
                    if out and spoken_text(name) not in spoken_text(out):
                        notes.append(f"Tên {name} chưa khớp mặt chữ trong bản từ {label}.")
            if notes:
                labels.append("Sai hoặc lệch chi tiết")
            target = "Câu yếu trên APK" if labels else None
        different = gold and any(spoken_text(x) != spoken_text(gold) for x in (typed, voice) if x)
        if not labels:
            labels.append("Cần người song ngữ duyệt" if different else "Khớp theo phép đo hiện có")
        if not target:
            target = "Chờ duyệt nghĩa" if different else "Lượt khớp tham khảo"
        sheets[target].append([" · ".join(labels), r.get("scene") or dataset, uid,
                               "Việt → Mông" if lang == "vi" and gold else "Mông → Việt" if gold else lang + " ASR",
                               ref if lang == "vi" else gold, ref, hyp, edits, gold, typed, voice,
                               " ".join(notes), r.get("message") or r.get("voice_message")])

    for filename in ("android_span_all.json", "android_span_stories.json"):
        for lang, rows in read(HERE / filename)["rows"].items():
            for r in rows:
                add(r, lang, filename)
    for filename in ("piper_scenes.json", "piper_stories.json", "baseline.json", "android_span_broadcast.json",
                     "noisy_scenes.json"):
        for key, rows in read(HERE / filename)["rows"].items():
            for r in rows:
                add(r, r.get("lang", key), key, "Nhiễu mô phỏng" if filename.startswith("noisy") else "Chạy mô hình riêng")
    old = {r["id"]: r for r in read(HERE / "caobang_vi_zipformer.json")["rows"]}
    for r in read(regional)["rows"]:
        if any(old[r["id"]][k] != r[k] for k in ("word_edits", "audio_sha256", "transcript_sha256")):
            raise ValueError("Regional diagnostic mismatch")
        add(r, "vi", "ViMD validation Cao Bằng", "Chạy mô hình riêng")
    for r in read(field)["rows"]["mvn"]:
        sheets["Thu địa phương chưa duyệt"].append([
            "Cần nhắc lại" if r["review"] else "Chưa có chuẩn", "Bản thu địa phương", r["id"], "Mông → Việt",
            None, None, r.get("asr"), None, None, None, r.get("from_audio"),
            "Bản chép máy. Chưa có lời gốc và bản dịch được duyệt.", r.get("message")])
    for line in [
        "Danh sách kiểm tra nội bộ. Mỗi dòng là một lượt theo chiều và điều kiện ghi ở đầu bảng.",
        "Ba trang đầu sau hướng dẫn bao phủ 88 lượt đối thoại và 6 lượt kể trên APK hiện tại. Lọc theo tình huống hoặc chiều.",
        "Câu yếu gồm lỗi từ ASR, lượt bị giữ và sai lệch thông tin đã thấy. Một câu có thể thuộc nhiều nhóm lỗi.",
        "Cần duyệt nghĩa là đầu ra khác bản tham khảo nhưng chưa đủ căn cứ kết luận sai. Khớp theo phép đo cũng chưa xác nhận độ tự nhiên.",
        "Nguồn Piper là giọng tổng hợp. Các câu tiếng Mông tham khảo hội thoại chưa được người thông thạo tiếng Mông địa phương duyệt.",
        "Trang chạy mô hình riêng có thêm phép đo phát thanh trên APK (76 đoạn ASR). Dòng cùng mã có thể xuất hiện ở nhiều điều kiện.",
        "25 bản thu địa phương được giữ riêng. Trang này chỉ ghi bản nghe máy và trạng thái trả lời. Không dùng những dòng này làm đáp án.",
        "ViMD của Dinh và cộng sự, EMNLP 2024, CC BY-NC-ND 4.0, dùng đối chiếu nội bộ. Bản gốc được giữ trong cột nguyên văn.",
        "https://huggingface.co/datasets/nguyendv02/ViMD_Dataset · https://aclanthology.org/2024.emnlp-main.426/",
    ]:
        guide.append([line])
    guide.column_dimensions["A"].width = 108
    for row in guide:
        row[0].alignment = Alignment(wrap_text=True, vertical="center")
        guide.row_dimensions[row[0].row].height = 35
    for sh in sheets.values():
        sh.freeze_panes = "F2"
        sh.auto_filter.ref = sh.dimensions
        for i,w in enumerate([33,32,23,17,59,60,60,13,60,60,60,60,55],1):
            sh.column_dimensions[get_column_letter(i)].width=w
        for i,row in enumerate(sh,1):
            sh.row_dimensions[i].height = 38 if i==1 else 88
            for cell in row:
                cell.alignment = Alignment(wrap_text=True,vertical="center")
                if i==1:
                    cell.font = Font(color="FFFFFF",bold=True)
                    cell.fill = PatternFill("solid",fgColor="184B46")
    book.save(output)
    print([(s.title,s.max_row-1) for s in sheets.values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("field", "regional", "output"):
        parser.add_argument(name, type=Path)
    opts = parser.parse_args()
    build(opts.field, opts.regional, opts.output)
