# P0 Baseline & Tokenizer Fertility Report (`IJCNN 2027`)

Báo cáo thực nghiệm **P0** được tạo tự động 100% từ [run_p0_baselines.py](../scripts/run_p0_baselines.py) và lưu chi tiết máy đọc tại [p0_baseline_report.json](p0_baseline_report.json).

---

## 1. Cấu Hình Định Danh & Giải Mã Chuẩn (Reproducibility Spec)

| Thông số | Giá trị xác thực |
| :--- | :--- |
| **Base Model ID & Revision** | `tencent/Hy-MT3-1.8B` (`AutoModelForCausalLM`, `HunYuanDenseV1ForCausalLM`) · commit `3e6f986e50bc409f31168973183bf653b236174d` |
| **CPT Checkpoint** | `monglink_v23/model-005.safetensors` (`V23-CPT`, nạp trực tiếp lên kiến trúc `Hy-MT3-1.8B`) |
| **Precision & Decoding** | `bfloat16` · Greedy decoding (`do_sample=False`) · `max_new_tokens=160` · `eos_token_id=120020` · `batch_size=16` |
| **Bộ Kiểm Thử (`n`)** | `Raw324` (`324` câu / `12` nhóm con: `162` `VI→MVN`, `162` `MVN→VI`) + `162` câu đối chiếu khớp `RPA→VI` + `50` câu `RPA` bản địa (`PakornHmongDaw50`) |
| **Thước Đo Chuẩn** | `sacrebleu` `CHRF(word_order=2)` (`chrF++`), `CHRF(word_order=0)` (`chrF`), và `BLEU` |

---

## 2. Phân Tích Tokenizer Fertility (`Hy-MT3-1.8B` · `vocab = 120.818`)

$$\text{Fertility} = \frac{\text{Số subword token}}{\text{Số từ khoảng trắng}}$$

| Nhóm văn bản | Số câu | Số từ | `Fertility` (seq) | `Fertility` (word) | Từ bị tách `>= 2` tok | Từ bị tách `>= 3` tok | `UNK` | Độ dài token (mean / p50 / p95 / max) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tiếng Việt (`VI` · Raw162)** | `162` | `2.556` | `1,683` | `1,678` | `54,8%` | `11,1%` | `0` | `26,6 / 23,0 / 50,9 / 69` |
| **Mông chuẩn (`MVN 206-CP` · Std 117)** | `117` | `2.127` | **`2,431`** | **`2,424`** | **`84,4%`** | **`42,6%`** | `0` | `44,2 / 44,0 / 77,6 / 100` |
| **Mông địa phương (`MVN` · SL/TQ 45)** | `45` | `561` | **`2,455`** | **`2,426`** | **`84,1%`** | **`42,1%`** | `0` | `30,6 / 22,0 / 62,0 / 77` |
| **Mông `RPA` (chuyển từ Raw162)** | `162` | `2.689` | `2,049` | `2,034` | `79,1%` | `20,5%` | `0` | `34,0 / 32,0 / 63,9 / 90` |
| **Mông `RPA` bản địa (`Pakorn50`)** | `50` | `1.918` | `2,052` | `2,051` | `76,1%` | `21,2%` | `0` | `78,7 / 78,0 / 96,0 / 121` |

> **Nhận định khoa học**:
> 1. Dù cả `VI`, `MVN 206-CP` và `RPA` đều dùng bảng chữ cái Latinh và có `0` `UNK` (nhờ byte-fallback BPE), **`MVN 206-CP` bị phân mảnh nặng gấp đôi `RPA` ở mức `>= 3` token/từ (`42,6%` vs `20,5–21,2%`)** và cao hơn **`+45%` fertility** so với Tiếng Việt (`2,43` vs `1,68`).
> 2. Lưu ý đúng chuẩn học thuật: fertility thấp hơn của `RPA` phản ánh tần suất subword trong dữ liệu tiền huấn luyện web chứ **không tự chứng minh** mô hình hiểu `RPA` tốt — cần đối chiếu trực tiếp bằng điểm dịch Zero-Shot ở Bảng 3 dưới đây.

---

## 3. Kết Quả Định Lượng: `Zero-Shot` vs. `V23-CPT` (Phát Hiện Sụp Đổ Quên Xuyên Chính Tả)

| Mô hình (BF16 Greedy) | `Raw324` MacroAvg12 (`chrF++` / `BLEU`) | `VI → MVN` (`n=162`) | `MVN → VI` (`n=162`) | `RPA → VI` (`n=162`) | `VOV4Live15` (`V→M / M→V / RPA→V` `chrF++`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`Hy-MT3-1.8B` Zero-Shot** *(Student Prompt)* | `16,88` / `5,90` | `15,92` *(BLEU `7,02`)* | `19,42` *(BLEU `6,47`)* | **`20,92`** *(BLEU `7,55`)* | `12,99` / `16,58` / `17,28` |
| **`Hy-MT3-1.8B` Zero-Shot** *(Minimal EN Prompt)* | — | — | — | — | `9,19` / `17,61` / **`24,11`** |
| **`Hy-MT3-1.8B` + `V23-CPT`** *(MVN-only CPT)* | `19,07` / `7,89` | `17,67` *(BLEU `7,34`)* | **`23,37`** *(BLEU `10,98`)* | **`15,54`** *(BLEU `5,48`)* | `15,08` / **`23,67`** / **`12,09`** |

### Hai Phát Hiện Nền Tảng Rút Ra Ngay Từ P0
1. **Xác nhận `Hy-MT3-1.8B` gốc KHÔNG có năng lực dịch `MVN 206-CP` (`VI→MVN` thực chất là copy/paraphrase Tiếng Việt)**:
   - Điểm `15,92 chrF++` ở `VI→MVN` hoàn toàn đến từ từ mượn/tên riêng trùng nhau (`Mây Nghiêng`, `Suối Chàm`, `trạm y tế xã`); thực tế mô hình gần như không sinh được tiếng Mông MVN.
   - Ở chiều vào, `Hy-MT3-1.8B` gốc thiên vị nhẹ sang `RPA` (`20,92` vs `19,42`, và trên `VOV4Live15` prompt tiếng Anh là **`24,11` vs `17,61`**, chênh `+6,50 chrF++`).
2. **Phát hiện hiện tượng *"Catastrophic Cross-Orthographic Forgetting"* sau `MVN-Only CPT`**:
   - Huấn luyện tiếp `V23-CPT` thuần `MVN` kéo `MVN → VI` tăng mạnh (`19,42 → 23,37`, riêng `VOV4Live15` tăng `+7,09 chrF++`), **nhưng làm năng lực `RPA → VI` sụp đổ ngay lập tức (`20,92 → 15,54`, tụt `-5,38 chrF++`; riêng `VOV4Live15` tụt từ `17,28 → 12,09`)!**
   - Đây là bằng chứng trực tiếp và thuyết phục nhất chứng minh **tại sao bài toán *Asymmetric Cross-Orthographic Distillation* là cần thiết** để vừa làm chủ đầu ra `MVN 206-CP` vừa khôi phục & nâng mạnh năng lực hiểu `RPA` ở đầu vào.

---

## 4. Ví Dụ Lỗi Tiêu Biểu (Chờ Native Speaker Xác Nhận)

| Chiều | Nguồn (`SRC`) | Tham chiếu (`REF`) | `Hy-MT3` Zero-Shot | Phân tích lỗi |
| :---: | :--- | :--- | :--- | :--- |
| `V→M` | *"Tôi muốn mua hai con lợn."* | `Cur xar zuôr oz tuk buô.` | *"Hai con lợn tôi muốn mua."* | Không biết tiếng Mông MVN — đảo ngữ lại thành câu Tiếng Việt |
| `V→M` | *"Tôi chưa đến Mây Nghiêng."* | `Cur tsik tâu txos Mây Nghiêng.` | *"Tôi chưa đến Mây Nghiêng."* | Sao chép nguyên văn Tiếng Việt |
| `M→V` | `Txox cêr ntơưv Mây Nghiêng muk trâu Suối Chàm puôk zos đêz?` | *"Đường đi từ Mây Nghiêng đến Suối Chàm có xa không?"* | *"Có chuyện gì vậy, Mây Nghiêng, **con trâu** Suối Chàm đã bị bắt rồi à?"* | **Ảo giác giả âm xuyên ngôn ngữ**: nhầm giới từ Mông `trâu` (*đến/cho*) thành danh từ Việt *"con trâu"*! |
| `M→V` | `Cur xar zuôr oz tuk buô.` | *"Tôi muốn mua hai con lợn."* | *"Có chuyện gì vậy?"* | Đoán mò hoàn toàn không hiểu từ vựng MVN |
| `RPA→V` | `Nyob zoo pej xeem, peb yog cán bộ công an xã tuaj lub zos ua hauj lwm hnub no.` | *"Chào bà con, chúng tôi là cán bộ công an xã xuống bản làm việc hôm nay."* | *"Đang có lực lượng cảnh sát xã đang làm việc tại đây."* | Bắt được lờ mờ bối cảnh từ từ mượn `công an xã` + `ua hauj lwm`, nhưng bỏ sót hoàn toàn lời chào & chủ ngữ |
