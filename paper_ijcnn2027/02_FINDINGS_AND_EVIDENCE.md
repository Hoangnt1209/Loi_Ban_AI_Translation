# Tổng Hợp Các Quan Sát Thực Nghiệm Sơ Bộ & Bằng Chứng Trên Đĩa

> **Trạng thái học thuật**: Các con số trong tài liệu này là **kết quả thực nghiệm sơ bộ có thật trên đĩa** (*preliminary empirical evidence*, gắn nguyên đường dẫn tệp log/manifest để kiểm toán được). Chúng **chưa** được tuyên bố là chứng minh tổng quát cuối cùng cho đến khi vượt qua đầy đủ **8 cổng xác thực có kiểm soát** (controlled ablations + `FLORES-200` cross-check + Human Eval của người bản địa) trong [01_SIX_WEEK_PLAN.md](01_SIX_WEEK_PLAN.md).

---

## Bối Cảnh Kiến Trúc & Kết Quả Thực Nghiệm P0 Đã Khóa (`Zero-Shot` · `Fertility` · `V23-CPT`)

1. **Kiến trúc NMT lõi & Kết quả P0 xác thực (`paper_ijcnn2027/results/p0_baseline_report.md`)**:
   - Mô hình nền là **Decoder-Only Translation LLM (`tencent/Hy-MT3-1.8B` · revision `3e6f986e50bc409f31168973183bf653b236174d`)** tương thích trực tiếp `llama.cpp` GGUF, hỗ trợ `102` ngôn ngữ (có Tiếng Việt) nhưng **KHÔNG hỗ trợ Tiếng Mông**.
   - **Tokenizer Fertility (`vocab = 120.818`, `UNK = 0`)**: `VI = 1,683` (`>=3` tok: `11,1%`) · `RPA bản địa = 2,052` (`>=3` tok: `21,2%`) · **`MVN 206-CP = 2,431–2,455` (`>=3` tok: `42,1–42,6%` — phân mảnh nặng gấp đôi `RPA`!)**.
   - **Zero-Shot `Hy-MT3-1.8B` (`Raw324`, BF16 Greedy)**: `MacroAvg12 chrF++ = 16,88` (`BLEU = 5,90`); `VI→MVN = 15,92` (thực chất sao chép/paraphrase Tiếng Việt; `VOV4Live15` chỉ `9,19–12,99`); `MVN→VI = 19,42` (ảo giác giả âm xuyên ngôn ngữ, ví dụ nhầm giới từ Mông `trâu` thành *"con trâu"*); `RPA→VI = 20,92` (riêng `VOV4Live15` prompt EN: `RPA→VI = 24,11` vs `MVN→VI = 17,61`).
   - **Phát hiện *Catastrophic Cross-Orthographic Forgetting* sau `V23-CPT` (`MVN-only CPT`)**: `MVN→VI` tăng (`19,42 → 23,37`, `VOV4Live15: +7,09 chrF++`), **nhưng `RPA→VI` sụp đổ ngay lập tức (`20,92 → 15,54`, `-5,38 chrF++`; `VOV4Live15: 17,28 → 12,09`)** — tạo động lực khoa học trực tiếp cho *Asymmetric Cross-Orthographic Distillation*!
2. **Phân tách 3 trục biến thiên ngôn ngữ học độc lập** (*không coi chuẩn hóa chính tả = giải quyết phương ngữ*):
   - **Trục 1 · Orthographic variation**: Khác quy ước chính tả trên cùng nền Latinh (`MVN 206-CP` vs. `RPA`) → *Mô hình có xử lý chính xác cả hai quy ước mà không rò hệ chữ đích không?*
   - **Trục 2 · Phonological variation**: Khác hệ thống nguyên âm, phụ âm và thanh điệu (`8` ký hiệu thanh MVN vs. `7` thanh RPA + biến điệu `-d`) → *Mô hình có bảo toàn khác biệt âm vị/thanh điệu tránh đảo nghĩa không?*
   - **Trục 3 · Dialectal variation**: `MVN 206-CP` (Nghị định `206-CP`, 27/11/1961) dựa trên **Mông Hoa Sa Pa**, còn `RPA` chủ yếu phản ánh **Mông Trắng (*Hmong Daw*)** ở Lào & Cao Bằng → *Mô hình có dịch đúng từ vựng/cấu trúc đặc thù phương ngữ thay vì chỉ đổi mặt chữ không?*
   - Bài toán cốt lõi: **Cross-orthographic and dialect-sensitive representation learning under asymmetric supervision**.

---

## Phát Hiện 1 · Ngôn Ngữ Cực Ít Tài Nguyên Theo Đúng Hai Chuẩn Học Thuật Kinh Điển

- **Bằng chứng định lượng**:
  - Số cặp song ngữ công khai `Việt ↔ Mông MVN 206-CP` trên OPUS / FLORES-200 / NLLB-200 / Google Translate = **`0`** (toàn bộ hệ thống thương mại & mở hiện tại chỉ hỗ trợ chữ `RPA` hải ngoại).
  - Số bài Wikipedia bằng `MVN 206-CP` = **`0`** → xếp trọn vào **Class 0 (*The Left-Behinds*)** theo `Joshi et al. (ACL 2020)`.
  - Số cặp song ngữ thật độc nhất sau khi tự thu thập phát thanh (`VOV4`, `Báo Sơn La`, tài liệu chính thống) vẫn dưới ngưỡng **`< 100.000` (`0,1M`)** → đạt chuẩn **Extremely Low-Resource NMT** theo `Ranathunga et al. (ACM CSUR 2023)`.
- **Cấu trúc kho dữ liệu sạch sau kiểm toán** (xác thực tại `qwen25_hmong_mvn_package/data_v28_master/manifest_v28_master.json` và `data_v29_final/manifest_v29_final.json`):
  - Tập huấn luyện đa chiều đã kiểm toán: `186.179` dòng (`data_v28_master`) → `187.731` dòng (`data_v29_final`, gồm `98.701` `M→V` và `89.030` `V→M`, tỷ lệ `V→M = 47,4%`) + `2.000` dòng Dev tách biệt hoàn toàn.
  - Bảo vệ chống rò rỉ đối với **`1.028+` chuỗi kiểm thử** trên `8` bộ đánh giá ẩn (`748+` câu) + `2` bộ stress-test mù (`140` câu) với **`LEAK_HITS = 0`** (bao gồm cả kiểm tra sau khi quy đổi ngược `RPA → MVN`!).

---

## Phát Hiện 2 · Hiện Tượng "Nhiễu Từ Giả Nghĩa" Trong Dữ Liệu Tổng Hợp (*False-Friend Semantic Poisoning*)

- **Bản chất phát hiện**: Khi dùng LLM lớn tạo dữ liệu tổng hợp cho ngôn ngữ cực ít tài nguyên, lỗi nguy hiểm nhất **không phải là từ bịa vô nghĩa** (dễ bị lọc bởi từ điển hay perplexity), mà là **LLM ghép từ hoàn toàn có thật trong corpus chính thống nhưng SAI HẲN NGHĨA**.
- **Bằng chứng cụ thể đã phát hiện qua kiểm toán đối chiếu song song (`s5a` concordances & `WEB_ATTESTATION_V25.md`, 80 khái niệm)**:

| Từ/Cụm MVN | Tần suất thật trong corpus | Nghĩa thật đã chứng thực (`VOV4` / đối chiếu) | Nghĩa bị LLM tổng hợp gán sai (Poison) | Vì sao bộ lọc tần suất/PPL bị lọt? |
| :--- | :---: | :--- | :--- | :--- |
| `tov qaz` / `tov kaz` | `1.222` câu | *"sau / sau đó / sau khi"* | *"nợ"* | Từ rất phổ biến, PPL thấp |
| `hur si` | `1.686+` câu | *"sạch / toàn bộ"* (`nzuôr têk hur si`) | *"khỏe / mệt"* | Xuất hiện dày trong văn nói thật |
| `khơưv` | cao | *"hàng hóa / đồ đạc"* (`RPA: khoom`) | *"khóa cửa / khóa cổng"* | Giả âm gần với tiếng Việt *"khóa"* |
| `ntêk` | cao | *"bắt giữ"* (`ntêk cxov`, `RPA: ntes`) | *"muối"* | Nhầm thanh điệu/phụ âm đầu |
| `phôngv` | cao | *"phát biểu / chúc / phong"* | *"khẩu súng / vật liệu nổ"* | Nhầm ngữ cảnh văn bản công an |
| `qir` | cao | *"nguyên nhân / khởi đầu"* | *"buộc garô / chìa khóa"* | Suy diễn nghĩa sai ngữ cảnh |
| `hâur` | rất cao | *"trong"* | *"ngoài"* | Đảo cực nghĩa (*antonym collapse*) |
| `txơưk mêt` / `ntxuôr` | `0` nguồn web | Không tồn tại (chỉ có trong bản tổng hợp lỗi) | *"mệt"* / *"rửa"* (đúng phải là `nzuôr`) | Nhái hình thái từ tiếng Việt/RPA |

- **Giải pháp tổng quát (Cổng chất lượng đa tín hiệu — *Concordance-Gated Quality Gate*)**:
  - **Không mặc định round-trip consistency đồng nghĩa với dịch đúng** (vì cả hai chiều `V→M` và `M→V` có thể mắc cùng một lỗi lệch nghĩa).
  - Kết hợp đồng thời **5 tín hiệu kiểm soát độc lập**: (1) *Concordance semantic grounding* (đối chiếu từ vựng nội dung trên kho song song chính thống `VOV4`), (2) *Orthographic & phonological validity* (không pha chữ RPA/biến thể địa phương vào đích MVN), (3) *Structural & numeric invariants* (`100%` khớp đa tập chữ số, tách chữ số & viết tắt khỏi mẫu số copy ratio trong *Surgical Rescue*), (4) *Back-Converted LeakGuard* (`0%` rò rỉ ngay cả sau khi quy đổi ngược `RPA → MVN`), và (5) *2-Agent Independent Audit + Human-Verified Spot Checks* (đo *precision / coverage* của tập dữ liệu sau lọc trong Tuần 1–2).

---

## Phát Hiện 3 · Huấn Luyện Đa Hệ Chữ Bất Đối Xứng (*Asymmetric Multi-Script SFT*)

- **Bối cảnh thực tế**: Khảo sát dân tộc học & ngôn ngữ học Cao Bằng (`Trần Trí Dõi 2020`, `Nguyễn Văn Hiệp 2024`) chỉ ra: phần lớn người Mông không đọc thạo chữ dân tộc (`~76–86%` dùng thuần giọng nói), số biết chữ tại Cao Bằng chủ yếu dùng **`RPA`**, trong khi pháp luật, giáo dục (Thông tư `34/2020`), phát thanh (`VOV4`/`VTV5`) và hệ thống TTS 1:1 bắt buộc dùng **`MVN 206-CP`**.
- **Cơ chế kỹ thuật**:
  - Giữ **100% mục tiêu đầu ra `V→M`** trên chuẩn duy nhất `MVN 206-CP` (không làm phân mảnh dung lượng 1,8B).
  - Bổ sung dữ liệu hệ chữ `RPA` (`10.850` dòng `s8d_rpa_input_m2v_only`), biến thể địa phương Sơn La/Tuyên Quang (`2.930` dòng `quarantine_bsl_tq_m2v`) và nhiễu lệch thanh điệu ASR (`4.152` dòng `s3d_asr_noise_dialect`) **CHỈ ở phía đầu vào `M→V`** kết hợp `completion_only_loss=True` — đồng thời kiểm tra rò rỉ ngược `rpa_to_mvn_text()` trước `LeakGuard`.
- **Kết quả kiểm chứng trên đĩa**:
  - Rò rỉ hệ chữ `RPA` trên đầu ra `V→M`: **`0 / 748`** (`0,0%`) trên toàn bộ 8 bộ đánh giá chuẩn và **`0 / 100`** trên `Blind100` (`blind100_v44_wise52_q5km.json`).
  - Bảo toàn chữ số: **`80 / 80` (`100%`)** trên `Blind100`, **`45 / 45` (`100%`)** trên `HackathonJudge50`, **`243 / 243` (`100%`)** trên các bộ chuẩn V23–V44.

---

## Quan Sát 4 · Nội Suy / Trộn Trọng Số (*Weight Merging* — Ablation Có Điều Kiện)

- **Vai trò trong paper**: **Chỉ đưa vào làm Ablation có điều kiện** (không mặc định gọi là *"Same-Basin"* nếu chưa chứng minh không có rào cản loss trên tập validation độc lập).
- **Quan sát thực nghiệm sơ bộ**:
  - Tinh chỉnh on-policy `CPO` (`model-004`) / `DPO` batch nhỏ trên `1,8B` gây mất ổn định phân phối (nhánh `V23-CPO` bị collapse).
  - Nội suy trọng số `FP32` giữa hai checkpoint cùng khởi tạo `V23-CPT` cho kết quả cân bằng giữa miền phát thanh (`VOV4Live15`) và miền thực địa (`PoliceField24`, `Adversarial80`, `Auditor2_60`).
  - **Điều kiện bắt buộc để giữ vào paper**: (i) kiểm tra **pairwise interpolation** theo $\alpha \in \{0.0, 0.25, 0.35, 0.50, 0.65, 1.0\}$ trên **validation loss độc lập**; (ii) tách kết quả **từng chiều dịch (`V→M` và `M→V`)**; (iii) kiểm tra xem có đánh đổi phương ngữ này lấy phương ngữ khác không (`VOV4` vs `SonLa` vs `TuyenQuang` vs `RPA`); và (iv) kiểm định có ý nghĩa thống kê so với **checkpoint đơn tốt nhất** và **ensemble**.
- **Kết quả sơ bộ xác thực trên đĩa của bản Champion hiện tại (`Hy-MT3-1.8B` Weight-Merged `Q5_K_M`, `1,21 GB`)**:
  - Nguồn file: `evaluation/daily_qa_round/v44_wise52_q5km_*.json`, `adv80_v44_wise52_q5km.json`, `auditor2_60_v44_wise52_q5km.json`.
  - **`Raw324 MacroAvg12`**: **`56,74 chrF++`** (`VOV4Live15`: `M→V 66,67` / `V→M 70,62`; `Validation`: `M→V 58,44` / `V→M 59,92`; `Daily`: `M→V 66,99` / `V→M 61,24`; `Service`: `M→V 65,98` / `V→M 60,47`).
  - **2 Bộ Stress-Test Mù Độc Lập (2 Auditor khác nhau)**:
    - `Adversarial80`: **`77 / 80` (`96,25%` PASS)** · `M→V 73,89 chrF++` · `V→M back 67,53 chrF++`.
    - `Auditor2_60` (tạo độc lập hoàn toàn sau khi khóa model): nâng từ `31 / 60` (`51,7%`) lên **`40 / 60` (`66,67%` PASS)** · `M→V 66,04` · `V→M back 66,39`.
  - **Độ sạch tuyệt đối (`Blind100`)**: `Digits = 80/80`, `RPA leak = 0`, `CJK = 0`, `English leak = 0`, `Antonym collapse = 0`.

---

## Quan Sát 5 · Lượng Tử Hóa Hướng Dẫn Bởi Importance Matrix (`imatrix`) & Đánh Giá Triển Khai Android (*Engineering Evaluation*)

- **Vai trò trong paper**: **Engineering & Deployment Evaluation** (không tuyên bố là phát minh thuật toán lượng tử hóa mới).
- **Mô tả kỹ thuật chính xác theo tài liệu `llama.cpp`**:
  - Vì `Hy-MT3-1.8B` là decoder-only causal LLM, ta áp dụng **importance-matrix-guided quantization across the model's supported quantizable tensors** (lưu ý: theo mặc định `llama.cpp` không áp `imatrix` lên một số tensor như `output.weight` và `token_embd.weight`).
- **Quan sát sơ bộ cần kiểm chứng độc lập**:
  - So sánh sơ bộ cho thấy hiệu chuẩn `Plain-Text imatrix` giảm mạnh (`-7,7 chrF++` trên `PoliceField24`) so với `Chat-Template imatrix`, trong khi `Q5_K_M` (`1,21 GB`) sát `BF16` (`~0,20 chrF++`).
  - **Không mặc định chat template luôn thắng**: Tuần 1 phải chạy so sánh sạch (loại trừ lỗi tiền xử lý) giữa `BF16`, `Uncalibrated Q4_K_M / Q5_K_M`, `Plain-Text imatrix`, `Chat-Template imatrix`, và `MVN+RPA real-distribution calibration`, kèm kiểm tra độ phủ token (*calibration coverage*).
- **Hiệu năng đo thực trên Android (Xiaomi 15T Pro · Dimensity 9400+ · 100% CPU offline)**:
  - Lưu ý: `1,8B` không phải "siêu nhỏ" trên di động, nên paper sẽ báo cáo trung thực đủ **6 chỉ số triển khai** cho cả **`Q4_K_M` (`~1,08 GB`)** lẫn **`Q5_K_M` (`~1,21 GB`)**: *GGUF model size · Peak RAM · Prefill latency (`78,2 tok/s` sơ bộ) · Decode speed (`25,0–27,0 tok/s` sơ bộ) · Energy/battery consumption · Translation quality drop vs. BF16*, và đối chiếu trực diện với các lựa chọn gọn hơn (`Sailor2-1B`) và lớn hơn (`Qwen2.5-3B`).

---

## Phát Hiện 6 · Bẫy Đánh Giá Tĩnh & Giá Trị Của Giao Thức 2-Auditor Độc Lập

- Các bộ benchmark cố định dễ tạo cảm giác an toàn ảo (điểm `80–90 chrF++` trên tập quen nhưng rớt `51,7%` khi gặp **Auditor #2** độc lập thiết kế các câu lẫy mới về vật nuôi hiếm, cảm xúc, câu ngắn 1–2 từ, bẫy lừa đảo/biên giới).
- Đề xuất tiêu chuẩn đánh giá cho NMT ít tài nguyên phải kết hợp: **Multi-Domain Core (`Raw324`) + Hard Constraints (`Digits 100%`, `0% Script Leak`, `0% Antonym Collapse`) + Blind Independent Auditor Suites + End-to-End Speech→Translation**.

---

## Ma Trận Tình Trạng Số Liệu (Cái Đã Có vs. Cái Cần Chạy Bổ Sung Trong Tuần 1–2)

| Bảng trong Paper | Trạng thái | Ghi chú thực thi |
| :--- | :---: | :--- |
| **Table 1 · Thống kê Corpus & Chống rò rỉ** | **Đã có 100%** | Trích trực tiếp từ `manifest_v28_master.json` & `manifest_v29_final.json` (tách rõ *Public = 0*, *Authentic < 100k*, *Augmented 187k*). |
| **Table 2 · So sánh đa kiến trúc (`Qwen2.5-3B`, `Sailor2-1B`, `HY-MT1.5-1.8B`, `Hy-MT3-1.8B`) + `NLLB-200`** | **Đã có 80%** | Cần chạy thêm 1 mốc **`NLLB-200`** (~30 phút) để có external baseline chuẩn học thuật. |
| **Table 3 · Controlled Ablation A1 (Raw vs. Filtered Synthetic) & A2 (MVN-Only vs. Sym vs. Asym)** | **Cần chạy (Tuần 2)** | Chạy gọn từ cùng gốc `V23-CPT` trên Kaggle/Colab (`0đ` điện) để khóa chặt tính công bằng khoa học. |
| **Table 4 · Weight Merging vs. SFT vs. CPO & Imatrix Calibration (`Plain` vs. `Chat-Template` + `FLORES-200` cross-lingual check)** | **Đã có 70%** | Đã có số liệu Việt–Mông; chạy thêm `1 giờ` kiểm chứng `Plain vs. Chat-Template imatrix` trên `FLORES-200` (Việt ↔ Khmer/Lào) để chứng minh tính tổng quát! |
| **Table 5 · Human Evaluation (`60–80` câu) & Hiệu năng thực trên Android (`Q4` vs `Q5` vs `BF16`)** | **Đã có 50%** | Đã có số đo Xiaomi 15T Pro; cần thêm 1 buổi chấm tay của 1–2 người Mông bản địa. |
