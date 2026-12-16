# Kế Hoạch 6 Tuần Nộp Bài IJCNN 2027 (`17/12/2026 → 31/01/2027`)

- **Mốc cứng**: `31/01/2027` (`~6,5` tuần)
- **Định dạng**: `6` trang hoàn chỉnh, mẫu `IEEEtran` (`\documentclass[conference]{IEEEtran}`), nộp PDF qua cổng chính thức IJCNN 2027.
- **Nguyên tắc tiết kiệm tài nguyên**: Chạy các vòng fine-tune ablation trên **Kaggle GPU (`T4 x2`) / Colab**, chỉ đánh giá GGUF & lượng tử hóa nhanh trên máy nhà.

---

## Checklist Khóa Thiết Kế Thực Nghiệm (8 Cổng Bắt Buộc · Khóa Trước Khi Train Thêm)

- [ ] **1. Chốt phạm vi ngôn ngữ học & dữ liệu**: Phân biệt rõ 3 lớp *Orthographic / Phonological / Dialect variation* (`MVN 206-CP` Sa Pa Mông Hoa vs. `RPA` Mông Trắng), chốt số lượng parallel gốc (`< 100k`), monolingual, và quy trình lấy mẫu test độc lập.
- [ ] **2. Baseline NMT sạch**: Không synthetic data, không KD (gồm cả `NLLB-200` / encoder-decoder ngoài lẫn `Hy-MT3-1.8B` `Authentic-Only` từ cùng gốc `V23-CPT`).
- [ ] **3. So sánh Conventional KD vs. Asymmetric Cross-Orthographic Distillation**: Chứng minh định lượng cơ chế bất đối xứng (`completion_only_loss`) vượt trội KD đối xứng thông thường về cả `chrF++` lẫn tỷ lệ rò rỉ hệ chữ `RPA` ở đầu ra.
- [ ] **4. Ablation Concordance-Gated vs. Ungated Synthetic Data**: Đo cả *precision / coverage* của cổng lọc (không dựa đơn thuần vào round-trip consistency!) lẫn chất lượng NMT sau lọc.
- [ ] **5. Kiểm chứng đường cong nội suy Same-Basin Weight Merging**: Chạy quét 1D $\alpha \in \{0.0, 0.25, 0.35, 0.50, 0.65, 1.0\}$ từ cùng khởi tạo `V23-CPT`, đối chiếu với model đơn tốt nhất, `CPO`, và ensemble.
- [ ] **6. Đánh giá lượng tử hóa trên đúng kiến trúc Decoder-Only NMT (`Hy-MT3-1.8B`)**: So sánh `BF16` vs. `Q4_K_M / Q5_K_M` không imatrix vs. `Plain-Text imatrix` vs. `Chat-Template imatrix`, xác minh không có lỗi tiền xử lý và chạy kiểm chứng chéo trên `FLORES-200`.
- [ ] **7. Đo thực địa ngoại tuyến trên Android**: `TTFT`, `prefill tok/s`, `decode tok/s`, `RAM`, `model size`, mức tiêu thụ năng lượng/pin trên Xiaomi 15T Pro.
- [ ] **8. Đánh giá người bản địa (`Human Eval`) & kiểm tra rò rỉ `RPA`**: Chấm tay `60–80` câu mù (Adequacy & Fluency `1–5`) + báo cáo `RPA leak rate` có kiểm chứng độc lập.

---

## Tổng Quan 4 Thí Nghiệm Kiểm Chứng Bắt Buộc Phải Có (Khóa Chặt Reviewer #2)

Để bài báo không bị chê *"thiếu ablation công bằng"* hay *"chỉ đo trên 1 ngôn ngữ"*, cần hoàn thành đúng **4 cụm thực nghiệm gọn** trong 2 tuần đầu:

### Ablation A1 · Tác Động Của Lọc Nhiễu Giả Nghĩa (`Raw Synthetic` vs. `Concordance-Grounded`)
- **Mục tiêu**: Chứng minh định lượng rằng lọc bằng tần suất/perplexity thông thường vẫn để lọt *False-Friend Poisoning*, trong khi quy trình *Concordance-Grounded + 2-Agent Audit* nâng mạnh độ chính xác ngữ nghĩa và giảm tỷ lệ sập nghĩa.
- **Thiết lập công bằng**: Cùng 1 checkpoint gốc `V23-CPT`, cùng ngân sách bước huấn luyện & hyperparameter, chỉ đổi dữ liệu SFT:
  1. `Authentic-Only` (không có dữ liệu tổng hợp)
  2. `+ Raw Unfiltered Synthetic` (có dữ liệu tổng hợp thô chưa lọc *false-friend*)
  3. `+ Concordance-Grounded Synthetic` (đã qua 2-Agent Audit & LeakGuard `0%` rò rỉ)
- **Chỉ số đo**: `Raw324 MacroAvg12`, `PoliceField24`, `Field40`, `Blind100`, `Adversarial80 Pass%`, `Auditor2_60 Pass%`, `False-Friend Error Rate`, `Digit Preservation %`.

### Ablation A2 · Huấn Luyện Đa Hệ Chữ Bất Đối Xứng (`MVN-Only` vs. `Symmetric` vs. `Asymmetric`)
- **Mục tiêu**: Chứng minh `Asymmetric Multi-Script SFT` (`completion_only_loss=True`: đầu ra `V→M` 100% `MVN`, đầu vào `M→V` học thêm `RPA` + nhiễu lệch 1 thanh điệu ASR) đạt **tốt nhất ở cả 2 chiều** với **`0%` rò rỉ hệ chữ RPA ở đầu ra**.
- **Thiết lập công bằng**:
  1. `MVN-Only` (không có dữ liệu `RPA` ở bất kỳ chiều nào)
  2. `Symmetric Multi-Script` (cho phép `RPA` xuất hiện cả ở đích hoặc trộn không khóa loss)
  3. `Asymmetric Multi-Script (Ours)` (khóa `completion_only_loss=True`, `RPA` + ASR tone-slip chỉ ở đầu vào `M→V` + kiểm tra rò rỉ ngược `RPA → MVN`)
- **Chỉ số đo**: `V→M chrF++`, `V→M RPA Leakage Rate (0/748)`, `M→V on MVN Input`, `M→V on RPA Input`, `M→V on Noisy ASR Input (ThaiKami80 E2E)`.

### Ablation A3 · Trộn Trọng Số Cùng Lưu Vực vs. Tối Ưu Sở Thích (`SFT` vs. `CPO/DPO` vs. `Same-Basin Weight Merging`)
- **Mục tiêu**: Chứng minh trên mô hình `1,8B` ngôn ngữ cực ít tài nguyên, `Same-Basin Weight Merging` (Linear / WiSE-FT từ cùng gốc CPT) giữ ổn định ngữ pháp, `100%` chữ số và cân bằng giữa miền tin tức (`VOV4Live15`) với miền thực địa (`PoliceField24`, `Adversarial80`), vượt trội hẳn `CPO/DPO` batch nhỏ vốn dễ gây sụp đổ phân phối.
- **Tận dụng dữ liệu đã có**: Đã có sẵn các mốc `V23-SFT`, `V23-CPO` (collapsed), `V23-Soup50`, `V29-SFT`, `WiSE-FT (α = 0,25 / 0,35 / 0,50 / 0,52)` trong `evaluation/daily_qa_round/` — chỉ cần tổng hợp lại trên cùng bảng đo thống nhất!

### Ablation A4 · Sụp Đổ Hiệu Chuẩn `imatrix` & Tổng Quát Hóa Đa Ngôn Ngữ (`Cross-Lingual Sanity Check`)
- **Mục tiêu**: Lượng hóa **Template-Mismatch Calibration Collapse** khi lượng tử hóa `GGUF` (`BF16` vs. `Q5_K_M` vs. `Q4_K_M` · `Plain-Text imatrix` vs. `Chat-Template imatrix`) — **VÀ kiểm chứng nhanh trên 1–2 ngôn ngữ ít tài nguyên công khai trong `FLORES-200`** (ví dụ Việt ↔ Khmer / Lào / Myanmar bằng `Hy-MT3-1.8B` gốc, **không cần train, chạy mất ~1 giờ**) để chứng minh hiện tượng này mang tính tổng quát chứ không riêng tiếng Mông!
- **Bổ sung External Baselines**: Chạy so sánh thêm `NLLB-200` (chiều `RPA` & `VI`) + `Qwen2.5-3B` + `Sailor2-1B` + `HY-MT1.5-1.8B` + `Hy-MT3-1.8B (Ours)` + bảng đo tốc độ thực trên **Xiaomi 15T Pro** (`prefill tok/s`, `decode tok/s`, RAM, kích thước tệp).

---

## Lộ Trình Chi Tiết 6 Tuần

| Tuần | Mốc thời gian | Công việc trọng tâm | Sản phẩm bàn giao (Deliverable) |
| :---: | :---: | :--- | :--- |
| **Tuần 1** | `17/12 – 23/12` | Khóa dataset ablation công bằng (từ `V23-CPT`), chạy xong **A4 (`imatrix` Plain vs. Chat-Template + `FLORES-200` sanity check + External Baseline `NLLB-200`)** và tổng hợp **A3 (`SFT` vs `CPO` vs `Weight Merging`)** từ kết quả đã có. | Bảng kết quả hoàn chỉnh cho A3 & A4 + script tái lập trong `paper_ijcnn2027/scripts/`. |
| **Tuần 2** | `24/12 – 30/12` | Chạy xong **A1 (`Raw` vs `Filtered Synthetic`)** và **A2 (`MVN-only` vs `Symmetric` vs `Asymmetric`)** trên Kaggle/Colab (`0đ` điện máy nhà); chuẩn bị bộ **60–80 câu mù** cho người Mông bản địa chấm tay (*Adequacy & Fluency 1–5*). | Toàn bộ 4 bảng Ablation hoàn tất 100%, đã qua kiểm tra `0%` rò rỉ. |
| **Tuần 3** | `31/12 – 06/01` | Thu kết quả **Human Evaluation** (tính điểm trung bình + mức độ đồng thuận liên người chấm); vẽ xong **3 Hình chuẩn IEEE** (300 DPI vector PDF/PNG):<br>1. Kiến trúc tổng thể 4 giai đoạn (*Concordance Synthesis → Asymmetric SFT → Same-Basin Soup → Chat-Template Imatrix*).<br>2. Đường cong Ablation & So sánh đa kiến trúc (`Qwen2.5-3B`, `Sailor2-1B`, `HY-MT1.5`, `Hy-MT3`).<br>3. Biểu đồ *Template-Mismatch Imatrix Collapse* (`Plain` vs `Chat-Template`) & *Pareto Size vs. chrF++ vs. tok/s* trên Android. | Thư mục `paper_ijcnn2027/figures/` đạt chuẩn in 2 cột IEEE (chữ rõ, không rối, không lạm dụng ngoặc đơn). |
| **Tuần 4** | `07/01 – 13/01` | Viết bản thảo đầy đủ **6 trang LaTeX (`IEEEtran`)**: Abstract, Sec I–VI, Bảng phân tích lỗi định tính (*False-Friend Case Study*), Ethics & Limitations. | Bản nháp `v1.pdf` đủ 6 trang, biên dịch sạch không cảnh báo tràn lề (`overfull hbox`). |
| **Tuần 5** | `14/01 – 20/01` | **Phản biện giả lập (Mock Peer Review)** theo 3 góc reviewer IJCNN (NLP/MT · Edge Quantization · Ethics/Reproducibility); vá mọi điểm yếu câu chữ, kiểm chứng lại 100% số liệu trong bảng khớp với JSON log, rà soát BibTeX. | Bản nháp `v2.pdf` đã qua audit độc lập, 100% trích dẫn xác thực. |
| **Tuần 6** | `21/01 – 31/01` | Đọc lại tiếng Anh học thuật, kiểm tra quy chuẩn ẩn danh (*double-blind* nếu IJCNN yêu cầu — kiểm tra kỹ hướng dẫn tác giả IJCNN 2027!), kiểm tra PDF eXpress, **nộp sớm trước hạn 48 giờ (`29/01/2027`)**. | **Nộp thành công IJCNN 2027!** |

---

## Cổng Kiểm Định Trước Khi Nộp (Go/No-Go Checklist)
- [ ] Kiểm tra quy định **Double-Blind Review** của IJCNN 2027 (ẩn tên tác giả, tên trường, link GitHub cá nhân trong bản nộp đầu tiên).
- [ ] Kiểm tra chính sách trình bày online/in-person và nguồn hỗ trợ phí đăng ký IEEE trước khi nộp.
- [ ] `0` số liệu ước lượng hoặc thiếu file log đối chứng; `0` ví dụ nhạy cảm/định kiến.
- [ ] Đúng chuẩn **tối đa 6 trang IEEE 2 cột** (tính cả References theo quy định chính thức của IJCNN 2027 — cần kiểm tra lại mục *Paper Length* trên trang chủ trước Tuần 4).
