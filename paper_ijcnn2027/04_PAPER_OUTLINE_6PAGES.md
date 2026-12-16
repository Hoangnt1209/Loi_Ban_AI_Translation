# Khung Bài Báo 6 Trang Chuẩn IEEE (`IJCNN 2027`)

- **Định dạng**: `\documentclass[conference]{IEEEtran}` · 2 cột · tối đa **6 trang** (tính cả tài liệu tham khảo).
- **Tiêu đề chính thức chốt**:
  > **Concordance-Gated Synthetic Data and Asymmetric Cross-Orthographic Distillation for On-Device Extremely Low-Resource Neural Machine Translation**
- **Câu chuyện nghiên cứu cốt lõi (Core Research Narrative)**: Không trình bày như một danh sách ghép nối nhiều kỹ thuật; bài báo chứng minh rằng **bài toán truyền tri thức xuyên chính tả và nhạy phương ngữ (*cross-orthographic & dialect-sensitive knowledge transfer*) tồn tại thực tế**, chỉ rõ **các phương pháp tổng hợp/KD đối xứng và lượng tử hóa thông thường thất bại ở đâu**, và chứng minh cơ chế của ta giải quyết trực diện các điểm gãy đó như thế nào.
- **Khóa phạm vi (Scope Lock — ĐÚNG 2 đóng góp chính để đủ độ sâu trong 6 trang & 6 tuần)**:
  - **Novelty chính (Core #1)**: *Asymmetric Cross-Orthographic & Dialect-Sensitive Distillation* — đánh giá độc lập trên **3 trục** (*Orthographic · Phonological · Dialectal*), chứng minh vượt trội *Conventional Symmetric KD* và giữ `0%` rò rỉ chính tả cộng đồng ở chiều đích.
  - **Novelty bổ trợ (Core #2)**: *Concordance-Gated Synthetic Data* — cổng chất lượng đa tín hiệu (không mặc định round-trip = đúng), đo *precision / coverage* và chứng minh không loại bỏ có hệ thống các cấu trúc ngôn ngữ hợp lệ.
  - **Ablation có điều kiện**: *Checkpoint Selection / Weight Merging* (chỉ giữ nếu pairwise 1D interpolation $\alpha \in \{0, 0.25, 0.35, 0.50, 0.65, 1.0\}$ vượt checkpoint đơn có ý nghĩa thống kê trên từng chiều dịch và không hy sinh phương ngữ).
  - **Đánh giá kỹ thuật & triển khai (Engineering / Deployment Eval)**: *Importance-matrix-guided GGUF Quantization* (trên các tensor lượng tử hóa được `llama.cpp` hỗ trợ: `BF16`, `Uncalibrated`, `Plain-Text`, `Chat-Template`, `MVN+RPA`) + đo toàn diện trên Xiaomi 15T Pro (`size`, `peak RAM`, `prefill`, `decode tok/s`, `energy`).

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
- **III-C. Conditional Weight Interpolation Analysis**:
  - Nội suy từng cặp checkpoint $\theta(\alpha) = (1 - \alpha)\theta_{\text{A}} + \alpha\theta_{\text{B}}$ ($\alpha \in \{0, 0.25, 0.35, 0.50, 0.65, 1.0\}$) từ cùng khởi tạo `V23-CPT`; đo validation loss độc lập, hiệu năng tách từng chiều (`V→M`, `M→V`) và từng phương ngữ (`VOV4`, `SonLa`, `TuyenQuang`, `RPA`), so với checkpoint đơn tốt nhất, `CPO` và ensemble.
- **III-D. Engineering Evaluation: GGUF Quantization & Android Profiling**:
  - Áp dụng **importance-matrix-guided quantization across supported quantizable tensors** trên decoder-only `Hy-MT3-1.8B` (ghi rõ ngoại lệ mặc định `output.weight` / `token_embd.weight` của `llama.cpp`); đối chiếu `BF16` vs. `Uncalibrated Q4/Q5` vs. `Plain-Text imatrix` vs. `Chat-Template imatrix` vs. `MVN+RPA calibration`, kèm kiểm tra calibration coverage.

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

## Kịch Bản Chặn Trước 5 Câu Hỏi Gắt Nhất Của Reviewer #2

1. ***"What is genuinely novel about asymmetric cross-orthographic distillation compared with conventional multilingual KD (e.g., NoDaLiDa 2025, LoResMT 2025)?"***
   - Trả lời bằng **Table 3 (Ablation A2)**: Đối chứng trực tiếp *Conventional Symmetric KD* vs. *Asymmetric Cross-Orthographic Distillation* trên cùng teacher/student và ngân sách tính toán — chứng minh KD đối xứng làm phân mảnh dung lượng `1,8B` và rò rỉ chính tả `RPA` sang đầu ra, còn cơ chế bất đối xứng giữ `0%` rò rỉ đích trong khi vẫn hiểu đa chính tả ở đầu vào.
2. ***"How do you distinguish orthographic normalization from dialect adaptation?"***
   - Trả lời bằng **3 trục đánh giá độc lập** (*Orthographic · Phonological · Dialectal*): tách riêng câu chỉ khác quy ước mặt chữ (`MVN ↔ RPA`) với câu khác từ vựng/cấu trúc phương ngữ (`Mông Hoa Sa Pa` vs. `Mông Trắng / Sơn La / Tuyên Quang`) — không bao giờ đánh đồng chuẩn hóa chính tả với thích nghi phương ngữ.
3. ***"How do you ensure that synthetic data quality gating does not systematically discard valid low-resource linguistic constructions?"***
   - Trả lời bằng **bảng thống kê Precision / Recall / Coverage của cổng lọc** (kiểm tra mẫu bị loại theo từng lý do lọc + soi tay ngẫu nhiên nhóm bị loại bởi người bản địa) để chứng minh cổng lọc loại đúng lỗi *False-Friend* và sao chép tiếng Việt mà vẫn giữ đa dạng cấu trúc hợp lệ.
4. ***"Does weight merging provide statistically meaningful improvements over selecting the best individual checkpoint?"***
   - Trả lời bằng **Ablation A3 (1D interpolation + paired bootstrap significance test)** trên từng chiều dịch và từng phương ngữ — chỉ giữ weight merging nếu thực sự vượt checkpoint đơn có ý nghĩa thống kê mà không làm tụt phương ngữ nào.
5. ***"Does the proposed method outperform simpler alternatives under the same on-device memory and computational budget — and what is the zero-shot baseline of Hy-MT3-1.8B?"***
   - Trả lời bằng **Table 2 & Table 5**: Báo cáo đầy đủ **Zero-Shot `Hy-MT3-1.8B`** + **Tokenizer Fertility (`VI/MVN/RPA`)** + **`V23-CPT`** + **`NLLB-200`** + **`Sailor2-1B`** + **`Qwen2.5-3B`** cùng 6 chỉ số thực trên Xiaomi 15T Pro (`GGUF size`, `Peak RAM`, `Prefill`, `Decode tok/s`, `Energy`, `chrF++`).
