# Tổng Hợp Các Phát Hiện Thực Nghiệm & Bằng Chứng Đã Kiểm Chứng

Tài liệu này gom toàn bộ **6 phát hiện khoa học có thật** đã đo được trong quá trình xây dựng hệ thống dịch máy ngoại tuyến `1,8B`, kèm đường dẫn tới tệp log/manifest gốc để đảm bảo **100% tái lập được (*reproducible*)** khi viết bài báo IJCNN 2027.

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

- **Giải pháp tổng quát**: **Concordance-Grounded Synthesis + 2-Agent Independent Adversarial Audit** (tác nhân sinh dữ liệu không bao giờ tự duyệt mình; mọi từ nội dung tổng hợp phải đối chiếu nghĩa trong concordance song song thật; lọc cứu hộ *surgical rescue* loại bỏ chữ số & từ viết tắt khỏi mẫu số tỷ lệ copy tiếng Việt để tránh ẩn lỗi "súp tiếng Việt" sau số điện thoại/biển số).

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

## Phát Hiện 4 · Trộn Trọng Số Cùng Lưu Vực (*Same-Basin Weight Merging*) Vượt Trội DPO/CPO Batch Nhỏ Trên 1,8B

- **Bằng chứng thực nghiệm đã quan sát**:
  - Tinh chỉnh on-policy `CPO` (`model-004`) / `DPO` batch nhỏ trên mô hình `1,8B` ngôn ngữ ít tài nguyên gây **mất ổn định phân phối từ vựng và sụt điểm mạnh** (phải bỏ hẳn nhánh `V23-CPO` bị collapse).
  - Ngược lại, **Same-Basin Weight Merging (Linear / WiSE-FT)** trộn trọng số ở độ chính xác `FP32` giữa các mô hình SFT có **cùng tổ tiên CPT (`V23-CPT`)** giúp dung hòa xuất sắc giữa độ chuẩn phát thanh (`VOV4Live15`) và độ bền thực địa (`PoliceField24`, `Adversarial80`, `Auditor2_60`) mà không cần thêm GPU huấn luyện.
- **Kết quả đo xác thực của bản Champion hiện tại (`Hy-MT3-1.8B` Weight-Merged `Q5_K_M`, `1,21 GB`)**:
  - Nguồn file: `evaluation/daily_qa_round/v44_wise52_q5km_*.json`, `adv80_v44_wise52_q5km.json`, `auditor2_60_v44_wise52_q5km.json`.
  - **`Raw324 MacroAvg12`**: **`56,74 chrF++`** (`VOV4Live15`: `M→V 66,67` / `V→M 70,62`; `Validation`: `M→V 58,44` / `V→M 59,92`; `Daily`: `M→V 66,99` / `V→M 61,24`; `Service`: `M→V 65,98` / `V→M 60,47`).
  - **2 Bộ Stress-Test Mù Độc Lập (2 Auditor khác nhau)**:
    - `Adversarial80`: **`77 / 80` (`96,25%` PASS)** · `M→V 73,89 chrF++` · `V→M back 67,53 chrF++`.
    - `Auditor2_60` (tạo độc lập hoàn toàn sau khi khóa model): nâng từ `31 / 60` (`51,7%`) lên **`40 / 60` (`66,67%` PASS)** · `M→V 66,04` · `V→M back 66,39`.
  - **Độ sạch tuyệt đối (`Blind100`)**: `Digits = 80/80`, `RPA leak = 0`, `CJK = 0`, `English leak = 0`, `Antonym collapse = 0`.

---

## Phát Hiện 5 · Sụp Đổ Hiệu Chuẩn `imatrix` Do Lệch Định Dạng Prompt (*Template-Mismatch Calibration Collapse*)

- **Phát hiện cực hiếm cho lượng tử hóa cạnh (`GGUF`)**:
  - Khi lượng tử hóa mô hình `1,8B` từ `BF16` xuống `Q4_K_M` / `Q5_K_M` bằng `llama-imatrix`, nếu dùng **tập hiệu chuẩn văn bản thô (*plain text*)** thay vì **đúng mẫu chat template thực tế của mô hình (`<｜hy_User｜>...<｜hy_Assistant｜>...`)**, điểm `chrF++` trên tập nghiệp vụ khó (`PoliceField24`) **tụt tới `-7,7 chrF++`**!
  - Khi hiệu chuẩn bằng **đúng chat template**, `imatrix Q5_K_M` (`1,21 GB`) chỉ lệch **`~0,20 chrF++`** so với `BF16` (`3,42 GB`), trong khi giảm **`2,8×` dung lượng RAM/bộ nhớ**.
- **Hiệu năng đo thực trên thiết bị di động (Xiaomi 15T Pro · Dimensity 9400+ · 100% CPU offline)**:
  - Cấu hình `6` nhân lớn (`--cpu-mask 0xfc`, chừa 2 nhân cho ASR/TTS & UI): **Prefill `78,2 tok/s`** (`~320 ms` cho prompt 25 token), **Decode `25,0–27,0 tok/s`** (`~2,0s` trọn câu 43 token), phát giọng nói tức thì qua Streaming SSE + `StreamingSpeechQueue`.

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
