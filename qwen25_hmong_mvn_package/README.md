# Gói Fine-tune Qwen2.5-1.5B Song ngữ Việt <-> Hmong (Chữ Mông Việt Nam)

Gói này được đóng gói khép kín hoàn toàn (all-in-one) để mang sang bất kỳ máy GPU nào (Linux, Windows, Kaggle, Colab) là có thể chạy ngay lập tức mà không cần tải thêm bất kỳ file trọng số nào từ bên ngoài!

---

## 1. Cấu trúc thư mục

```text
qwen25_hmong_mvn_package/
├── base_model/              # Trọng số model gốc safetensors đã finetune Hmong RPA
│   ├── model.safetensors
│   ├── config.json
│   ├── tokenizer.json
│   └── tokenizer_config.json
├── data/                    # Dữ liệu chuẩn Chữ Mông Việt Nam (MVN)
│   ├── train.jsonl          # 19.454 mẫu train 2 chiều (9.727 vi->mvn + 9.727 mvn->vi)
│   ├── dev.jsonl            # 1.202 mẫu validation (601 vi->mvn + 601 mvn->vi)
│   ├── test.jsonl           # 802 mẫu test độc lập (401 vi->mvn + 401 mvn->vi)
│   └── pairs_vi_mvn.jsonl   # 8.039 cặp câu gốc (+ cặp code-switching hành chính mở rộng)
├── train_qlora.py           # Script train QLoRA / LoRA SFT
├── merge_lora.py            # Script hợp nhất adapter vào model gốc
├── translate.py             # Script dịch thử nghiệm 2 chiều trực tiếp
├── convert_to_gguf.py       # Script hướng dẫn xuất GGUF
└── requirements.txt         # Thư viện cần cài đặt
```

---

## 2. Hướng dẫn chạy từng bước

### Bước 1: Cài đặt môi trường
Khuyến nghị tạo môi trường ảo Python 3.10 hoặc 3.11:
```bash
pip install -r requirements.txt
```

### Bước 2: Bắt đầu Train (QLoRA)
Chạy lệnh sau:
```bash
python train_qlora.py --epochs 3 --batch-size 2 --grad-accum 8 --lr 1e-4
```
*Lưu ý:*
- Script sẽ tự động nhận diện GPU và nạp 4-bit NF4 (`bitsandbytes`).
- VRAM yêu cầu: chỉ khoảng **6 GB - 8 GB VRAM** (chạy ngon lành trên RTX 3060, 4060, 4070, 5070 hoặc T4/P100 trên Cloud).
- Adapter tốt nhất sẽ được lưu tại thư mục `./hmong_mvn_adapter/`.

### Bước 3: Hợp nhất (Merge) Adapter
Sau khi train xong, hợp nhất LoRA adapter vào base model để tạo ra model độc lập:
```bash
python merge_lora.py --base-model ./base_model --adapter-dir ./hmong_mvn_adapter --output-dir ./merged_hmong_mvn_model
```

### Bước 4: Chạy thử bản dịch ngay
Dịch từ tiếng Việt sang tiếng Mông Việt Nam:
```bash
python translate.py --model-path ./merged_hmong_mvn_model --direction vi2mvn --text "Hôm nay bà con trong bản cùng nhau đi làm đường."
```

Dịch từ tiếng Mông Việt Nam sang tiếng Việt:
```bash
python translate.py --model-path ./merged_hmong_mvn_model --direction mvn2vi --text "Nhoz hâuv luz xênhv no muôx ntiêx nênhs hmôngz uôs nhoz."
```

### Bước 5: Xuất sang GGUF (chạy trên Android / llama.cpp)
```bash
python convert_to_gguf.py --model-dir ./merged_hmong_mvn_model --out-dir ./gguf_output
```

---

## 3. Kết Quả Sau Huấn Luyện & Kiểm Thử Thực Tế (`hmong-qwen2.5-1.5b-q4_k_m.gguf`)

### 3.1. Kích thước mô hình sau khi hợp nhất và lượng tử hóa (`models/gguf/`)

| Phiên bản | Định dạng / Mức nén | Dung lượng | Mục đích sử dụng |
| :--- | :--- | :---: | :--- |
| `hmong-qwen2.5-1.5b-f16.gguf` | FP16 (Merged full) | `3.09 GB` (`3,093,668,960` bytes) | Đánh giá độ chính xác gốc / GPU |
| `hmong-qwen2.5-1.5b-q8_0.gguf` | INT8 (`Q8_0`) | `1.65 GB` (`1,646,572,640` bytes) | Máy cấu hình cao / Server cục bộ |
| `hmong-qwen2.5-1.5b-q5_k_m.gguf` | 5-bit (`Q5_K_M`) | `1.13 GB` (`1,125,049,952` bytes) | Cân bằng chất lượng / RAM |
| **`hmong-qwen2.5-1.5b-q4_k_m.gguf`** | **4-bit (`Q4_K_M`)** | **`~986 MB` (`940.37 MiB`)** | **Đóng gói chạy Offline trong APK Android** |

---

### 3.2. Kết quả dịch thuật 2 chiều (Việt ⇄ Mông MVN)

Kiểm thử trực tiếp trên mô hình GGUF `Q4_K_M` với `ChatML System Prompt` chuẩn Chữ Mông Việt Nam (`temperature=0.1`, `repeat_penalty=1.2`):

#### A. Chiều Tiếng Việt $\rightarrow$ Tiếng Mông (MVN) & Thuật ngữ hành chính

| Câu đầu vào (Tiếng Việt) | Kết quả mô hình dịch (Chữ Mông Việt Nam) | Đánh giá |
| :--- | :--- | :--- |
| Chào bà con, chúng tôi là Công an xã Nguyễn Huệ. | `Nyob trâu pêx xênhv, pêz zos công an xã Nguyễn Huệ.` | Chuẩn ngữ nghĩa, giữ nguyên tên xã |
| Bác cho chúng tôi kiểm tra thẻ Căn cước công dân. | `Cox paz liz pêk xưv trâus shuôk đêiv ntơưr Căn cước công dân trâu pêz.` | Giữ đúng cụm thuật ngữ hành chính |
| Hôm nay tôi muốn làm thẻ căn cước. | `Hnuz no cur xar uô thẻ căn cước.` | Câu tự nhiên, đúng trật tự từ |
| Bác đã cài ứng dụng VNeID trên điện thoại chưa? | `Cox puôk tâu cài ứng dụng VNeID trâu hâur xor tôngx lơưv?` | Chính xác ngữ pháp câu hỏi |
| Bà con đi lại trên đường đèo sạt lở phải cẩn thận. | `Pêx xênhv tâus cêr tơưv têngv tsuv cẩn thận.` | Đúng ngữ cảnh tuyên truyền |
| Nhà bác ở thôn nào? | `Cox luz tsêr nhoz hâur luz jok tưs?` | Chuẩn xác |
| Tôi muốn đăng ký tạm trú ở đây. | `Cur xar sâu bê nhoz đrêk ntơưv no.` | Chuẩn nghiệp vụ cư trú |

#### B. Chiều Tiếng Mông (MVN) $\rightarrow$ Tiếng Việt

| Câu đầu vào (Chữ Mông Việt Nam) | Kết quả mô hình dịch (Tiếng Việt) | Đánh giá |
| :--- | :--- | :--- |
| `Cur xar uô thẻ căn cước.` | `Tôi muốn làm thẻ căn cước.` | Chuẩn xác 100% |
| `Hnuz no cur tuôx uô đêiv bar pêx xênhv.` | `Hôm nay tôi đến làm căn cước.` | Chuẩn xác 100% |

---

### 3.3. Kiểm thử End-to-End (Zipformer ASR ➔ Qwen2.5 GGUF) bảo toàn Tên Riêng

Khi kết nối chuỗi nhận diện giọng nói đầu vào (nhả chữ IN HOA) qua bộ chuẩn hóa chữ hoa giữ họ tên người Mông (`Vàng`, `Giàng`, `Thào`, `Sùng`, `Mùa`, `Tù`, `Nguyễn`,...) sang `Qwen2.5`:

| Câu nói đầu vào | Kết quả dịch sang Tiếng Mông (MVN) | Bảo toàn tên riêng |
| :--- | :--- | :---: |
| `Tù Cong A đang ở đâu?` | `Tù Cong A nhoz kror tưs?` | Giữ 100% **`Tù Cong A`** |
| `Anh Tù Cong A đang ở đâu?` | `Cox Tù Cong A nhoz kror tưs?` | Giữ 100% **`Tù Cong A`** |
| `Thằng Vàng A Páo đang ở đâu?` | `Thang Vàng A Páo nhoz kror tưs?` | Giữ 100% **`Vàng A Páo`** |
| `Thằng Giàng A Lử đang ở đâu?` | `Thang Giàng A Lử nhoz kror tưs?` | Giữ 100% **`Giàng A Lử`** |
| `Thằng Thào A Dơ đang ở đâu?` | `Thangz Thào A Dơ nhoz kror tưs?` | Giữ 100% **`Thào A Dơ`** |

