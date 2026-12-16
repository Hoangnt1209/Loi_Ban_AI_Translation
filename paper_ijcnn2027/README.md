# IJCNN 2027 Paper Workspace — On-Device Extremely Low-Resource NMT

Thư mục nghiên cứu độc lập cho bài báo mục tiêu **IJCNN 2027** (*International Joint Conference on Neural Networks* · IEEE CIS & INNS · CORE B · IEEE Xplore / Scopus).

- **Hạn nộp Full Paper**: `31/01/2027` (`6` trang chuẩn `IEEEtran` 2 cột)
- **Thông báo kết quả**: `15/03/2027` · **Hội nghị**: `14–18/06/2027` (Cape Town, South Africa)
- **Tên bài chốt chính thức**:
  > ***Concordance-Gated Synthetic Data and Asymmetric Cross-Orthographic Distillation for On-Device Extremely Low-Resource Neural Machine Translation***
- **Phạm vi ngôn ngữ học cốt lõi**: Phân tách rõ 3 lớp biến thiên thay vì gộp chung:
  1. **Orthographic variation**: khác quy ước chính tả trên cùng nền Latinh (`MVN 206-CP` vs. `RPA`).
  2. **Phonological variation**: khác hệ thống nguyên âm, phụ âm đầu và thanh điệu (`8` ký hiệu thanh MVN vs. `7` thanh RPA + biến điệu `-d`).
  3. **Dialect variation**: khác phương ngữ nền (`Mông Hoa Sa Pa` làm chuẩn MVN 206-CP vs. `Mông Trắng / Hmong Daw` phổ biến tại Cao Bằng & Lào trong RPA).
- **Khóa phạm vi (Scope Lock cho 6 tuần — đúng 2 đóng góp chính)**:
  - **Novelty chính**: *Asymmetric Cross-Orthographic Distillation* (đánh giá tách biệt trên 3 trục *Orthographic / Phonological / Dialectal*).
  - **Novelty bổ trợ**: *Concordance-Gated Synthetic Data* (đo *precision / coverage* cổng lọc, bảo đảm không loại nhầm cấu trúc hợp lệ).
  - **Ablation có điều kiện**: *Weight Merging* (chỉ giữ nếu đường cong nội suy 1D chứng minh vượt trội checkpoint đơn theo từng chiều dịch và không hy sinh phương ngữ).
  - **Đánh giá kỹ thuật & triển khai**: *Importance-matrix-guided GGUF Quantization* (trên các tensor lượng tử hóa được hỗ trợ bởi `llama.cpp`) & đo thực tế Android (`size`, `peak RAM`, `prefill`, `decode tok/s`, `energy`).
- **Kiến trúc NMT lõi**: **Decoder-only Translation LLM (`Hy-MT3-1.8B` · `AutoModelForCausalLM`)** vốn hỗ trợ 102 ngôn ngữ gồm Tiếng Việt nhưng **chưa hỗ trợ chính thức Tiếng Mông** → phải báo cáo đầy đủ **Zero-Shot Baseline** & **Tokenizer Fertility (`VI / MVN / RPA`)** trước khi CPT/SFT.

---

## Nguyên Tắc Đóng Khung Quốc Tế (Bắt Buộc Giữ Xuyên Suốt Bài)

1. **Định vị bài toán phổ quát**: Giải bài toán dịch máy ngoại tuyến trên mô hình nhỏ `1,8B` cho các ngôn ngữ **cực ít tài nguyên (`Extremely Low-Resource`) có phân mảnh hệ chữ (*Statutory Orthography vs. Community Script*)** — trích dẫn chuẩn định lượng `Ranathunga et al. (ACM CSUR 2023)` (`< 100k` cặp song ngữ gốc) và `Joshi et al. (ACL 2020)` (`Class 0 · The Left-Behinds`).
2. **Testbed thực tế có tính pháp lý & xã hội cao**: Dùng cặp ngôn ngữ **Tiếng Việt ⇄ Tiếng Mông Việt Nam** (`MVN 206-CP` chính thức theo Nghị định 206-CP / Thông tư 34/2020 / VOV4–VTV5 vs. `RPA` cộng đồng & dịch vụ toàn cầu) làm bài kiểm chứng thực chiến — **không đặt tên riêng địa phương hay tên hệ chữ vào tiêu đề bài**.
3. **Tính tổng quát không phụ thuộc ngôn ngữ**: Mọi phương pháp (*Concordance-Grounded Synthesis*, *2-Agent Adversarial Audit*, *Asymmetric `completion_only_loss` Multi-Script SFT*, *Same-Basin Weight Merging*, *Chat-Template `imatrix` Calibration*) đều áp dụng trực tiếp được cho mọi ngôn ngữ thiểu số đa hệ chữ và LLM lượng tử hóa cạnh.
4. **Kỷ luật học thuật tuyệt đối**: Mọi bảng trong bài chỉ chứa **số liệu đo thật có kiểm chứng (`0%` rò rỉ dữ liệu kiểm thử)**; không dùng tên mã thí nghiệm nội bộ (`V22`, `V28`, `V44`) trong bản thảo cuối — đổi sang tên khoa học chuẩn (`Base CPT`, `SFT-Raw`, `SFT-Filtered`, `SFT-Asym`, `Weight-Merged`).

---

## Cấu Trúc Thư Mục `paper_ijcnn2027/`

| Tệp | Nội dung chính |
| :--- | :--- |
| [01_SIX_WEEK_PLAN.md](01_SIX_WEEK_PLAN.md) | Kế hoạch chi tiết 6 tuần (`17/12/2026 → 31/01/2027`), 4 bảng Ablation có kiểm soát, lịch chạy Kaggle/Colab 0đ điện & cổng Go/No-Go |
| [02_FINDINGS_AND_EVIDENCE.md](02_FINDINGS_AND_EVIDENCE.md) | Toàn bộ 6 phát hiện thực nghiệm đã kiểm chứng trên đĩa + ví dụ *False-Friend Poisoning* + ma trận cái đã có vs. cái cần chạy bổ sung |
| [03_RELATED_WORK_SURVEY.md](03_RELATED_WORK_SURVEY.md) | Tổng quan tài liệu 2020–2026 theo 5 trụ cột + bảng đối chiếu khoảng trống nghiên cứu (*Gap Matrix*) |
| [04_PAPER_OUTLINE_6PAGES.md](04_PAPER_OUTLINE_6PAGES.md) | Khung chi tiết 6 trang IEEE 2 cột, phân bổ dung lượng từng mục, 3 Hình, 5 Bảng & kịch bản đối đáp Reviewer #2 |
| [references.bib](references.bib) | Kho trích dẫn BibTeX chuẩn IEEE cho các paper nền tảng & 2024–2026 |
