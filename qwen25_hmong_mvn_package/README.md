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
│   ├── train.jsonl          # 14.474 câu train 2 chiều (prompt / completion)
│   ├── dev.jsonl            # 802 câu validation
│   ├── test.jsonl           # 802 câu test độc lập
│   └── pairs_vi_mvn.jsonl   # 8.039 cặp câu gốc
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

