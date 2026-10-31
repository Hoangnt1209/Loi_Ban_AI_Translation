# 🌾 MôngLink — Hệ Sinh Thái AI Song Ngữ Tiếng Mông Việt Nam (On-Device Mobile AI)

> **Cầu nối ngôn ngữ số hóa toàn diện cho cộng đồng người Mông tại Việt Nam**  
> Tích hợp trọn vẹn 3 trụ cột AI: **Nhận dạng giọng nói (ASR)** ➔ **Dịch thuật song ngữ (MT)** ➔ **Đọc giọng nói tự nhiên (TTS)**  
> **100% Hoạt động Offline trên điện thoại Android — Chuẩn hóa theo Chữ Mông Việt Nam (MVN / RPA Việt)**.

---

## 📌 1. Bối cảnh & Bài toán cốt lõi (Problem Statement)

### Vấn đề thực tiễn:
Đồng bào dân tộc Mông là một trong những cộng đồng thiểu số có dân số đông đảo tại các tỉnh miền núi phía Bắc và Tây Nguyên (Hà Giang, Lào Cai, Lai Châu, Sơn La, Điện Biên, Yên Bái, Đắk Lắk...). Tuy nhiên:
1. **Rào cản ngôn ngữ & Thủ tục hành chính:** Nhiều người dân, đặc biệt là người cao tuổi và phụ nữ, gặp khó khăn khi giao tiếp bằng tiếng phổ thông khi đi làm thủ tục hành chính tại UBND, khám chữa bệnh tại trạm y tế, hoặc tiếp cận thông tin khuyến nông, pháp luật.
2. **Rào cản hạ tầng mạng (Offline-First):** Các bản làng vùng cao thường xuyên mất sóng di động hoặc không có kết nối internet 4G/5G. Do đó, các giải pháp AI phụ thuộc vào Cloud API (như Google Translate, OpenAI) hoàn toàn tê liệt.
3. **Thách thức về Chữ viết & Chính tả (Orthography Divide):**
   - Các công cụ dịch thuật quốc tế thường dùng bảng chữ **RPA Quốc tế** (dùng cho cộng đồng người Mông tại Mỹ, Lào, Thái Lan).
   - Trong khi đó, tại Việt Nam, hệ thống phát thanh truyền hình quốc gia (**VOV4**) và ngành giáo dục sử dụng **Chữ Mông Việt Nam (MVN / RPA Việt)** — sử dụng các ký tự nguyên âm tiếng Việt (`ă, â, đ, ê, ô, ơ, ư`) và các phụ âm đuôi thể hiện thanh điệu (`z, x, r, s, v, l`).

### Sứ mệnh của MôngLink:
Xây dựng một ứng dụng di động **"All-in-One Offline"** mang tên **MôngLink**, cho phép cán bộ cơ sở và người dân Mông cầm máy lên là có thể:
- **Nói tiếng Mông** ➔ Máy nghe và viết ra văn bản Chữ Mông Việt Nam (Streaming ASR).
- **Dịch tức thì** ➔ Máy tự động dịch chuẩn xác sang tiếng Việt (hoặc ngược lại) mà không cần internet (Local LLM MT).
- **Phát âm thanh** ➔ Máy tự động đọc to bản dịch bằng giọng nam bản ngữ trầm ấm, dễ nghe (Offline TTS).

---

## 🏗️ 2. Kiến trúc 3 Trụ Cột AI (The 3 Core Pillars)

```mermaid
flowchart LR
    A["🎙️ Âm thanh Giọng nói<br/>(Tiếng Mông / Việt)"] --> B["1. Streaming ASR<br/>(Zipformer INT8)<br/>Sherpa-ONNX"]
    B --> C["2. Song Ngữ MT<br/>(Qwen2.5-1.5B GGUF)<br/>llama.cpp Engine"]
    C --> D["3. Neural TTS<br/>(Piper VITS INT8)<br/>Male Voice"]
    D --> E["🔊 Âm thanh Bản dịch<br/>(Phát trực tiếp ra Loa)"]
```

### 🎙️ Trụ cột 1: Streaming Zipformer ASR (Speech-to-Text)
- **Kiến trúc:** Streaming Zipformer Pruned Transducer (`causal=1`, `chunk_size=16`, `left_context=128`).
- **Từ điển ký âm:** SentencePiece BPE 300 token chuẩn **Chữ Mông Việt Nam**.
- **Dữ liệu huấn luyện:** ~36 giờ âm thanh đa người nói (Pakorn Dataset + VOV4 Đài Tiếng nói Việt Nam đã tách nhạc nền qua Demucs + 3x Speed Perturb).
- **Hiệu năng:**
  - **Greedy WER:** **22.16%** | **Greedy CER:** **15.43%** (Kỷ lục hội tụ tối ưu).
  - Xuất mô hình **ONNX INT8** (~68 MB Encoder, 429 KB Decoder, 153 KB Joiner) nhận diện thời gian thực (Real-time Streaming) trên CPU điện thoại với độ trễ cực thấp (< 200ms).

### 🧠 Trụ cột 2: Local LLM Machine Translation (Việt ⟷ Mông MVN)
- **Mô hình nền tảng:** **Qwen2.5-1.5B-Instruct**.
- **Phương pháp huấn luyện:** Continuous Fine-tuning (QLoRA SFT 4-bit) từ checkpoint đã hấp thụ ngữ nghĩa tiếng Mông, thích ứng phong cách ký âm sang Chữ Mông Việt Nam.
- **Dữ liệu:** 8.039 cặp câu song ngữ chất lượng cao (14.474 prompts huấn luyện 2 chiều) chuyên sâu về hành chính công, y tế, đời sống.
- **Triển khai di động:** Lượng tử hóa **GGUF (Q4_K_M ~940 MB, Q8_0 ~1.6 GB)** chạy trên engine local C++ `llama.cpp` tích hợp trong Android.

### 🔊 Trụ cột 3: Neural Piper VITS TTS (Text-to-Speech)
- **Kiến trúc:** VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech).
- **Bộ lọc âm vực giọng Nam:** Lọc cao độ $F_0$ chuẩn xác **105 – 135 Hz**, đạt độ tự nhiên cao, dõng dạc và truyền cảm.
- **Hỗ trợ đa giọng nói (Multi-speaker):**
  - `speaker_id=0`: Giọng nam bản ngữ Pakorn.
  - `speaker_id=1`: Giọng nam phát thanh viên VOV4 Đài Tiếng nói Việt Nam.
- **Triển khai di động:** Mô hình ONNX (~73 MB) xuất âm thanh 22.05 kHz mượt mà tức thì.

---

## 📁 3. Sơ đồ cấu trúc Thư mục Dự án (Project Structure)

```text
voice_recognition/
├── README.md                                  # Tài liệu tổng quan dự án MôngLink
├── .gitignore                                 # Bộ lọc file nặng (>100MB) cho GitHub
├── pairs_vi_mvn.jsonl                         # Tập 8.039 cặp câu song ngữ chuẩn MVN
│
├── vov4_crawler/                              # [DATA PIPELINE] Thu thập & Xử lý âm thanh
│   ├── crawler.py                             # Tool crawl tin tức & audio từ VOV4
│   ├── extract_and_align.py                   # Tách nhạc nền (Demucs) & căn chỉnh (MMS CTC)
│   ├── orthography.py                         # Bộ chuyển đổi 2 chiều: RPA Quốc tế ⟷ Chữ Mông VN
│   └── build_training_datasets.py             # Script sinh dữ liệu huấn luyện chuẩn
│
├── hmong_zipformer_vn/                        # [ASR ENGINE] Huấn luyện & Xuất Streaming ASR
│   ├── train_zipformer_vn.py                  # Mã nguồn train Zipformer (hỗ trợ auto-resume, GC)
│   ├── export_onnx_streaming.sh               # Script đóng gói & lượng tử hóa ONNX INT8
│   ├── data/lang_bpe_300/tokens.txt           # Danh mục 300 token BPE Chữ Mông VN
│   └── onnx_release/                          # Thư mục chứa model ONNX INT8 xuất xưởng
│
├── qwen25_hmong_mvn_package/                  # [MT ENGINE] Fine-tune Dịch thuật Song ngữ
│   ├── data/                                  # Dữ liệu train.jsonl (14.474 câu), dev, test
│   ├── train_qlora.py                         # Script huấn luyện QLoRA 4-bit SFT
│   ├── merge_lora.py                          # Gộp trọng số LoRA vào model gốc
│   ├── translate.py                           # CLI test dịch thử 2 chiều trực tiếp
│   ├── convert_to_gguf.py                     # Script convert sang định dạng GGUF
│   └── README.md                              # Hướng dẫn chi tiết chạy train MT
│
├── hmong_piper_vn/                            # [TTS ENGINE] Huấn luyện Đọc Giọng Nam
│   ├── preview_tts.html                       # Giao diện web nghe thử các mẫu giọng đọc
│   ├── hmong_male_vn.onnx.json                # File config ánh xạ âm vị phoneme Chữ Mông VN
│   └── generate_samples.py                    # Script sinh các file audio mẫu
│
├── mobile_app_pkg/                            # [MOBILE APP] Mã nguồn Ứng dụng Android MôngLink
│   └── android/                               # Dự án Android Studio (Kotlin + C++ JNI)
│       └── app/src/main/                      # Giao diện, sherpa-onnx runtime, llama.cpp JNI
│
└── stream_mic_zipformer.py                    # Tool test thu âm micro & nhận diện trực tiếp
```

---

## 🚀 4. Hướng dẫn Khởi chạy Nhanh cho Thành viên Nhóm

### 1. Thử nghiệm Nhận dạng Giọng nói trực tiếp (ASR Micro)
Yêu cầu Python $\ge 3.10$:
```bash
pip install sherpa-onnx sounddevice numpy
python stream_mic_zipformer.py
```
*Nói vào micro bằng tiếng Mông, mô hình sẽ stream văn bản Chữ Mông Việt Nam ra màn hình theo thời gian thực.*

### 2. Thử nghiệm Dịch thuật Song ngữ (MT)
Sử dụng gói trong thư mục `qwen25_hmong_mvn_package`:
```bash
cd qwen25_hmong_mvn_package
pip install -r requirements.txt

# Dịch thử Việt -> Mông VN:
python translate.py --direction vi2mvn --text "Hôm nay bà con cùng nhau đi làm đường giao thông nông thôn."

# Dịch thử Mông VN -> Việt:
python translate.py --direction mvn2vi --text "Nhoz hâuv luz xênhv no muôx ntiêx nênhs hmôngz uôs nhoz."
```

### 3. Nghe thử các mẫu Giọng đọc TTS (Text-to-Speech)
Mở trực tiếp file sau bằng trình duyệt web (Chrome / Edge / Firefox):
👉 [preview_tts.html](file:///c:/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/preview_tts.html)

---

## 📋 5. Quy ước Chuẩn Chính tả Toàn Dự án (Strict Orthography Rules)

Tất cả các thành viên trong nhóm khi thêm dữ liệu hoặc viết code **BẮT BUỘC** tuân thủ nguyên tắc:

1. **Chữ Mông Việt Nam (MVN / RPA Việt) là chuẩn duy nhất:**
   - Sử dụng các nguyên âm tiếng Việt: `ă, â, đ, ê, ô, ơ, ư`.
   - Các phụ âm đầu tương ứng: âm `/ʒ/` viết là `j` (thay vì `z` trong RPA quốc tế), âm `/j/` viết là `z` (thay vì `y` trong RPA quốc tế).
   - Thanh điệu: Thể hiện bằng 6 phụ âm cuối `z, x, r, s, v, l` (thay vì hệ thanh điệu cũ `b, m, d, j, v, s, g`).
2. **Kiểm tra dữ liệu tự động:**
   - Luôn sử dụng module [vov4_crawler/orthography.py](file:///c:/Users/Admin/Documents/learn/voice_recognition/vov4_crawler/orthography.py) để chuẩn hóa hoặc kiểm tra chéo các tập dữ liệu mới trước khi đưa vào huấn luyện.

---

## 👥 6. Đóng góp & Git Workflow

- **Branching:** Tạo nhánh mới theo tính năng (`feature/asr-improvement`, `feature/android-ui`, `feature/mt-evaluation`).
- **File kích thước lớn:** Tuyệt đối không commit các file trọng số nặng (`.safetensors`, `.gguf`, `.ckpt`, `.apk`, `.zip` > 100MB) lên GitHub. File `.gitignore` đã được cấu hình sẵn để bảo vệ repo.
- Các file mô hình đã build xong sẽ được phát hành thông qua mục **GitHub Releases** hoặc đồng bộ qua Cloud Drive của nhóm.

---
*Dự án MôngLink — Ứng dụng Trí tuệ Nhân tạo phục vụ cộng đồng và đồng bào vùng cao.*
