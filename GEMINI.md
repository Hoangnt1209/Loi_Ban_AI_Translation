---
description: Quy tắc bắt buộc về đặt tên model/version, bảng màu thương hiệu đồng bộ với slide Lời Bản (Rồng rắn lên mây), và quy chuẩn trình bày không lạm dụng ngoặc đơn cho mọi slide, biểu đồ và tài liệu thuyết trình.
---

# Quy Tắc Trình Bày, Đặt Tên Model & Bảng Màu — Lời Bản (BẮT BUỘC)

Áp dụng cho **mọi** slide, biểu đồ (`presentation_charts/`), sơ đồ, báo cáo và văn bản thuyết trình của dự án **Lời Bản** — đồng bộ 100% với bộ slide chính thức `Rồng rắn lên mây pptx.pdf`.

---

## 1. Quy Tắc Đặt Tên Model & Version (Model vs. Version)

- **Khác kiến trúc / khác model nền → GỌI THẲNG TÊN MODEL**, **TUYỆT ĐỐI KHÔNG** gọi là `Version 1 / 2 / 3 / 4`:
  - Dịch máy NMT / LLM: `Qwen2.5-3B`, `Sailor2-1B`, `HY-MT1.5-1.8B`, `Hy-MT3-1.8B`
  - Nhận diện giọng nói ASR: `Streaming Zipformer`
  - Tổng hợp giọng nói TTS: `Piper VITS`
- **Từ `Version` (`V1`, `V2`, `V3`...) CHỈ dùng khi nói về các đợt nâng cấp trên CÙNG MỘT kiến trúc model**:
  - Đúng: `Hy-MT3-1.8B V1 → V2 → V3`, `Streaming Zipformer V1 → V2`, `Piper VITS V1 → V2`.
  - Sai: gọi `Qwen2.5-3B` là `V1`, `Sailor2-1B` là `V2`, `HY-MT1.5-1.8B` là `V3`, `Hy-MT3-1.8B` là `V4`.
- **Không phơi mã thí nghiệm nội bộ** (`V10.1`, `V14.3`, `V22-Apex`, `V23-Soup50`, `V26`, `V28`, `V29`) ra slide, biểu đồ hay tài liệu thuyết trình bên ngoài.

---

## 2. Bảng Màu Thống Nhất (Chuẩn Slide `Rồng rắn lên mây pptx.pdf`)

Mọi biểu đồ và hình minh họa phải dùng **đúng mã màu HEX dưới đây** để đồng bộ thị giác với slide, không tự ý chọn bảng màu mặc định khác.

### 2.1. Nền, Bề Mặt & Chữ (Canvas & Typography)

| Vai trò | Mã HEX | Ghi chú sử dụng |
|---|---|---|
| Nền slide / nền biểu đồ | `#FAF7F1` | Kem ấm; có thể xuất PNG nền trong suốt đặt lên `#FAF7F1` |
| Bề mặt thẻ nổi (Card) | `#FFFFFF` | Thẻ nội dung đặt trên nền kem |
| Đường lưới / viền mảnh | `#E5E0D8` | Lưới trục mờ, hài hòa với nền kem |
| Tiêu đề chính (kỹ thuật) | `#122137` | Xanh than đậm, dùng cho tiêu đề slide & biểu đồ |
| Tiêu đề nhấn (văn hóa / bìa) | `#3F2512` | Nâu trầm |
| Phụ đề / nhãn trục / chú thích | `#596472` | Xám xanh trung tính |

### 2.2. Màu Theo 4 Trụ Cột Hệ Thống (Pillar Palette — chuẩn Slide 09, 10, 11, 14)

| Trụ cột | Màu chính | Màu đậm / viền | Nền nhạt (Tint) |
|---|---|---|---|
| **Dataset** | `#527EB9` | `#3F679E` | `#EEF4FB` |
| **ASR · Streaming Zipformer** | `#31988F` | `#428F85` | `#F2FAF7` |
| **NMT / LLM · HY-MT** | `#CD8B41` | `#BF6F20` | `#FDF7F1` |
| **TTS · Piper VITS** | `#6B62CB` | `#8780CC` | `#F3F2FC` |

### 2.3. Màu Cố Định Cho Từng Model Khi So Sánh (Model Identity Palette)

Khi so sánh nhiều kiến trúc model trên cùng một biểu đồ hoặc qua nhiều slide, **mỗi model luôn giữ nguyên một màu duy nhất**:

| Model | Màu cố định | Mã HEX | Vai trò |
|---|---|---|---|
| `Qwen2.5-3B` | Xám đá | `#596472` | Khởi điểm (Baseline) |
| `Sailor2-1B` | Xanh dương trầm | `#527EB9` | Bước chuyển gọn nhẹ |
| `HY-MT1.5-1.8B` | Tím chàm dịu | `#6B62CB` | Tiền nhiệm chuyên dịch |
| `Hy-MT3-1.8B` | Xanh ngọc | `#31988F` | Bản chính thức (Champion) |

- **Quy tắc nâng cấp Version trên CÙNG 1 model**: Dùng **dải sắc độ cùng một họ màu** (nhạt → đậm dần theo `V1 → V2 → V3`, bản mới nhất dùng đúng màu chính của model đó) — **KHÔNG** lấy màu của model khác tô cho version mới.
  - Ví dụ cho `Hy-MT3-1.8B`: `V1` `#9AD3CD` → `V2` `#5EB5AC` → `V3` `#31988F`.
  - Ví dụ cho `Streaming Zipformer`: `V1` `#9AD3CD` → `V2` `#31988F`.
  - Ví dụ cho `Piper VITS`: `V1` `#B5B0E8` → `V2` `#6B62CB`.

---

## 3. Quy Tắc Không Đóng Mở Ngoặc `(...)` Vô Tội Vạ

- **Cấm** đóng mở ngoặc đơn `(...)` tràn lan để nhồi đơn vị, giải thích phụ, số liệu phụ hay thẻ phân loại vào:
  - Tiêu đề slide, tiêu đề biểu đồ, phụ đề
  - Nhãn trục X/Y, nhãn cột, chú giải (legend)
  - Thẻ số liệu (KPI cards) và chú thích dưới biểu đồ
- **Cách trình bày thay thế chuẩn**:
  - Dùng dấu chấm giữa `·` để ngăn cách ngắn gọn: `1,21 GB · Q5_K_M`, `MacroAvg12 chrF++ · 324 câu chưa từng thấy`, `Tổng 187.731 mẫu · 0% rò rỉ kiểm thử`.
  - Dùng xuống dòng kết hợp cấp chữ (chữ chính đậm, dòng phụ nhỏ hơn & màu `#596472`):
    - Đúng: `Hy-MT3-1.8B` / `1,21 GB · Chính thức`
    - Sai: `Hy-MT3-1.8B (1,21 GB - Chính thức)`
  - Với tên trụ cột: viết `Dữ liệu ASR`, `Dịch máy NMT`, `Tổng hợp giọng nói TTS` thay vì `Dữ liệu nhận dạng giọng nói (ASR)`.
  - Với giải thích chỉ số: viết `Tỷ lệ lỗi từ · càng thấp càng tốt` thay vì `Tỷ lệ lỗi từ (càng thấp càng tốt)`.
- **Ngoại lệ duy nhất**: Chỉ dùng ngoặc đơn trong đoạn văn xuôi dài khi cần chú thích viết tắt hoặc văn bản pháp quy bắt buộc ở lần xuất hiện đầu tiên, và không dùng quá 1 cặp ngoặc trong cùng một câu.
