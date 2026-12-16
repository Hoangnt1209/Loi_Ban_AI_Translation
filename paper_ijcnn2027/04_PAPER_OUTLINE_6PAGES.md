# Khung Bài Báo 6 Trang Chuẩn IEEE (`IJCNN 2027`)

- **Định dạng**: `\documentclass[conference]{IEEEtran}` · 2 cột · tối đa **6 trang** (tính cả tài liệu tham khảo).
- **Tiêu đề chính thức chốt**:
  > **Concordance-Gated Synthetic Data and Asymmetric Cross-Orthographic Distillation for On-Device Extremely Low-Resource Neural Machine Translation**
- **Câu chuyện nghiên cứu cốt lõi (Core Research Narrative)**: Không trình bày như một danh sách ghép nối nhiều kỹ thuật; bài báo chứng minh rằng **bài toán truyền tri thức xuyên chính tả và nhạy phương ngữ (*cross-orthographic & dialect-sensitive knowledge transfer*) tồn tại thực tế**, chỉ rõ **các phương pháp tổng hợp/KD đối xứng và lượng tử hóa thông thường thất bại ở đâu**, và chứng minh cơ chế của ta giải quyết trực diện các điểm gãy đó như thế nào.
- **Phân tầng đóng góp rõ ràng**:
  - **Novelty chính**: *Asymmetric Cross-Orthographic Distillation* (`completion_only_loss` — giải quyết đồng thời 3 lớp biến thiên *Orthographic / Phonological / Dialect* trên đầu vào `MVN + RPA + ASR noise`, chuẩn hóa 100% đầu ra `MVN 206-CP` với `0%` rò rỉ) + phân tích đường cong nội suy *Same-Basin Weight Merging*.
  - **Novelty bổ trợ**: *Concordance-Gated Synthetic Data* (cổng chất lượng đa tín hiệu, không lệ thuộc round-trip consistency, đo precision/coverage sau lọc + kiểm toán độc lập).
  - **Mục tiêu triển khai & đánh giá Edge**: Lượng tử hóa *Chat-Template `imatrix`* trên đúng kiến trúc **Decoder-Only Translation LLM (`Hy-MT3-1.8B`)** + đánh giá thực tế trên Android (`latency`, `RAM`, `model size`, `energy`) & *Human Evaluation*.

---

## Phân Bổ Dung Lượng Chi Tiết (Chuẩn 6 Trang = 12 Cột)

### Abstract (~180–200 từ · 0,35 cột)
- Bối cảnh: Dịch máy ngoại tuyến trên thiết bị di động (`1,8B`) cho các ngôn ngữ cực ít tài nguyên (`Class 0`, `< 100k` cặp gốc) bị cản trở đồng thời bởi (i) nhiễu từ giả nghĩa (*False-Friend Semantic Poisoning*) trong dữ liệu tổng hợp từ LLM, (ii) phân mảnh giữa hệ chữ pháp quy và hệ chữ cộng đồng, và (iii) sụt giảm mạnh chất lượng khi lượng tử hóa 4–5 bit.
- Phương pháp: Đề xuất quy trình 4 tầng: (1) Tổng hợp dữ liệu bám đối chiếu song song + kiểm toán đối kháng 2 tác nhân; (2) Chưng cất đa hệ chữ bất đối xứng (`completion_only_loss`) giữ `0%` rò rỉ hệ chữ ở chiều đích; (3) Trộn trọng số cùng lưu vực CPT (*Same-Basin Weight Merging*) thay thế tối ưu sở thích batch nhỏ; và (4) Hiệu chuẩn lượng tử hóa `imatrix` khớp mẫu hội thoại (*Chat-Template Calibration*).
- Kết quả tóm tắt: Kiểm chứng trên bài toán thực tế Việt ⇄ Mông Việt Nam (trên `8` bộ kiểm thử chuẩn `748+` câu, `2` bộ kiểm thử mù độc lập `140` câu, đánh giá người bản địa và kiểm chứng chéo trên `FLORES-200`). Đạt `0%` rò rỉ hệ chữ đích, `100%` bảo toàn chữ số, khắc phục mức tụt `-7,7 chrF++` do lệch template `imatrix`, và chạy mượt `25–27 tok/s` (`1,21 GB`) hoàn toàn ngoại tuyến trên điện thoại Android.

### Section I · Introduction (~1,2 cột)
- Mở bài bằng bài toán phổ quát: triển khai dịch máy ngoại tuyến trên vùng sâu/vùng biên giới nơi không có Internet cho các ngôn ngữ `Class 0` (`Joshi et al., 2020`) và `Extremely Low-Resource < 100k` (`Ranathunga et al., 2023`).
- Chỉ ra 3 nút thắt khoa học mà các giải pháp server lớn bỏ sót: *False-Friend Poisoning* trong dữ liệu tổng hợp · xung đột *Statutory vs. Community Script* · sụp đổ hiệu chuẩn lượng tử hóa cạnh (`Template-Mismatch Imatrix Collapse`).
- Giới thiệu testbed thực chiến: Việt ↔ Mông Việt Nam (`MVN 206-CP` theo quy định quốc gia/VOV4 vs. `RPA` cộng đồng) và liệt kê rõ **4 đóng góp chính** dạng bullet ngắn gọn.

### Section II · Related Work (~1,2 cột)
- Chia đúng 4 tiểu mục súc tích bám [03_RELATED_WORK_SURVEY.md](03_RELATED_WORK_SURVEY.md):
  - *A. Extremely Low-Resource & Minority Language NMT*
  - *B. LLM Synthetic Data & Hallucination Filtering*
  - *C. Multi-Script / Digraphic Translation & Weight Merging*
  - *D. On-Device LLM Quantization (`GGUF / imatrix`)*

### Section III · Methodology (~2,8 cột + **Figure 1**)
- **Figure 1** (ngang 2 cột, gọn đẹp): Sơ đồ pipeline 4 giai đoạn: *Authentic Concordance & 2-Agent Audit → Asymmetric Multi-Script SFT (`completion_only_loss`) → Same-Basin CPT Weight Merging → Chat-Template `imatrix` Q5_K_M On-Device Deployment*.
- **III-A. Concordance-Grounded Synthesis & 2-Agent Adversarial Audit**:
  - Định nghĩa hình thức lỗi *False-Friend Semantic Poisoning* (`freq(w) >> 0` nhưng `sense_aligned(w, target) = 0`).
  - Bộ lọc đa tầng: Tra đối chiếu song song trên kho chính thống, bộ lọc *Surgical Rescue* (tách chữ số & từ viết tắt ra khỏi mẫu số copy ratio), và `Back-Converted LeakGuard` (quy đổi ngược hệ chữ phụ về hệ chữ chuẩn trước khi kiểm tra `exact / 5-gram / Jaccard < 0,80`).
  - Tách biệt hoàn toàn tác nhân sinh dữ liệu và tác nhân kiểm toán độc lập.
- **III-B. Asymmetric Cross-Orthographic & Dialect-Sensitive Distillation (`completion_only_loss`)**:
  - Phân tách hình thức 3 lớp biến thiên (*Orthographic*, *Phonological*, *Dialect*: Sa Pa Mông Hoa vs. Hmong Daw).
  - Công thức mục tiêu huấn luyện bất đối xứng: khóa mất mát chỉ trên phần trả lời đích `y` (`V→M` thuần 100% hệ chuẩn pháp quy `MVN 206-CP`; `M→V` chấp nhận `MVN`, `RPA`, biến thể địa phương và nhiễu thanh điệu ASR) — chứng minh vượt trội *Conventional Symmetric KD* (so sánh trực diện với khung của `de Gibert et al., NoDaLiDa 2025` & `Velayuthan et al., LoResMT 2025`).
- **III-C. Same-Basin Weight Interpolation Analysis**:
  - Nội suy tuyến tính $\theta(\alpha) = (1 - \alpha)\theta_{\text{A}} + \alpha\theta_{\text{B}}$ từ cùng khởi tạo `V23-CPT`; kiểm chứng thực nghiệm hành vi loss landscape qua 6 điểm $\alpha \in [0, 1]$, so sánh với model đơn tốt nhất, `CPO`, và ensemble.
- **III-D. Chat-Template Importance-Matrix (`imatrix`) Quantization cho Decoder-Only NMT**:
  - Làm rõ kiến trúc NMT lõi là **decoder-only causal LLM (`Hy-MT3-1.8B`)** nên `imatrix` áp dụng cho toàn bộ mô hình NMT; đối chiếu `Un-calibrated` vs. `Plain-Text imatrix` vs. `Chat-Template imatrix` (với phân phối token MVN + RPA, loại trừ lỗi tiền xử lý).

### Section IV · Experimental Setup (~1,5 cột + **Table 1**)
- **Testbed & Dữ liệu** (**Table 1**: tách bạch *Public Bitext = 0*, *Curated Authentic Unique Pairs < 100k*, *Audited Augmented Bidirectional Instances*, *Disjoint Dev = 2.000*, *Protected Leakage Keys = 1.028+*).
- **Bộ Benchmark 10 Tập** (`8` bộ chuẩn `748+` câu trải đều tin tức, đời sống, hành chính, hội thoại nhiều lượt + `2` bộ stress-test mù từ 2 Auditor độc lập `Adversarial80` & `Auditor2_60` + `FLORES-200` cho thí nghiệm kiểm chứng chéo `imatrix`).
- **Mô hình so sánh & Cấu hình phần cứng**: `NLLB-200`, `Qwen2.5-3B`, `Sailor2-1B`, `HY-MT1.5-1.8B`, `Hy-MT3-1.8B`; phần cứng huấn luyện (Cloud GPU) và thiết bị triển khai (Xiaomi 15T Pro · Dimensity 9400+ · Android `libllama-server.so`, `0` hotword, `0` quy tắc hậu dịch cứng).

### Section V · Results and Analysis (~3,5 cột + **Tables 2–5** + **Figures 2–3**)
- **Table 2 · Main Results**: So sánh toàn diện các kiến trúc nền (`NLLB-200`, `Qwen2.5-3B`, `Sailor2-1B`, `HY-MT1.5-1.8B`, `Hy-MT3-1.8B` của ta) trên `Raw324`, `PoliceField24`, `Blind100`, `MultiTurn100`, `Adversarial80`, `Auditor2_60`, `Digits%`, `RPA Leak`.
- **Table 3 · Controlled Ablations (A1 & A2)**:
  - *A1*: `Authentic-Only` vs. `+ Raw Synthetic` vs. `+ Concordance-Grounded Synthetic`.
  - *A2*: `MVN-Only` vs. `Symmetric Multi-Script` vs. `Asymmetric Multi-Script (Ours)`.
- **Table 4 · Weight Merging & Chat-Template `imatrix` Quantization (A3 & A4)**:
  - `SFT` vs. `CPO` vs. `Same-Basin Weight Merging (α sweep)`.
  - `BF16` vs. `Q5_K_M` vs. `Q4_K_M` với `Plain-Text` vs. `Chat-Template imatrix` (trên cả Việt–Mông lẫn kiểm chứng chéo `FLORES-200`).
- **Figure 2**: Biểu đồ cột/đường thể hiện cú rơi `-7,7 chrF++` của `Plain-Text imatrix` vs. độ ổn định của `Chat-Template imatrix` + đường Pareto *Kích thước (GB) vs. Chất lượng (`chrF++`) vs. Tốc độ (`tok/s`)*.
- **Table 5 · Human Evaluation (`60–80` câu mù) & Hiệu năng Android Thực Tế** (`Prefill tok/s`, `Decode tok/s`, `RAM`, `Disk Size`, `TTFT`).
- **Figure 3 / Qualitative Error Analysis**: Bảng so sánh ngắn 4–5 ví dụ điển hình của *False-Friend Poisoning* trước/sau thanh lọc và giới hạn còn lại (từ vựng hiếm, phương ngữ cực xa).

### Section VI · Conclusion, Limitations & Ethics (~0,6 cột)
- Tóm tắt ngắn 3 phát hiện cốt lõi có thể nhân bản sang các ngôn ngữ thiểu số khác.
- **Limitations & Ethics Statement**: Minh bạch rằng bộ dữ liệu lấy từ nguồn phát thanh công khai & tài liệu hành chính công, không chứa thông tin định danh cá nhân (PII); thảo luận giới hạn phương ngữ cực hiếm và hướng mở rộng sang kiến trúc **LoRA Bundle** cho nhiều ngôn ngữ dân tộc cùng dùng chung 1 lõi `1,8B`.

### References (~0,85 cột · 20–26 trích dẫn chuẩn IEEE)

---

## Kịch Bản Chặn Trước 4 Câu Hỏi Gắt Nhất Của Reviewer #2

1. ***"Why MVN 206-CP? Isn't this an artificial/niche problem?"***
   - Trả lời sẵn ngay ở Section I & II: Trích dẫn Nghị định `206-CP`, Thông tư `34/2020`, `VOV4/VTV5`, khảo sát dân tộc học (`Trần Trí Dõi 2020`, `Nguyễn Văn Hiệp 2024`) và đặt thẳng trong bài toán tổng quát *Digraphic / Statutory-vs-Community Script Low-Resource NMT* (tương tự Punjabi, Kurdish, Uzbek).
2. ***"Your total dataset has 187k rows, so is it really 'Extremely Low-Resource'?"***
   - Tách rõ 3 con số trong Table 1: `Public MVN bitext = 0` (`Joshi Class 0`), `Curated authentic unique pairs < 100k` (`Ranathunga Extremely Low-Resource`), và `187k` là tổng số lượt huấn luyện hai chiều sau khi tổng hợp có kiểm toán.
3. ***"Do your quantization findings generalize beyond Hmong?"***
   - Đưa thẳng kết quả kiểm chứng chéo `Plain vs. Chat-Template imatrix` trên `FLORES-200` (1–2 ngôn ngữ Đông Nam Á khác) ngay trong Table 4.
4. ***"chrF++ on self-curated benchmarks might be biased."***
   - Chặn bằng 3 lớp: (i) `0%` rò rỉ kể cả sau quy đổi ngược hệ chữ (`1.028+` chuỗi khóa); (ii) `2` bộ stress-test mù độc lập từ `2` Auditor (`Adversarial80`, `Auditor2_60`); và (iii) **Human Evaluation** có người Mông bản địa chấm điểm độc lập.
