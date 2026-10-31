# 🎺 Lời Bản (loiban.apk) — Trợ Lý AI Phiên Dịch Tiếng Mông Ngoại Tuyến

> **Giải pháp ứng dụng trí tuệ nhân tạo biên (Edge AI) phục vụ công tác dân vận, tuần tra bản làng và giải quyết thủ tục hành chính cho cán bộ, chiến sĩ Công an xã Nguyễn Huệ (Huyện Hòa An, Tỉnh Cao Bằng).**
> *Đồng hành cùng Đề án Data for Life 2026.*

---

## 🏛️ 1. Kiến Trúc Hệ Thống (Offline Edge AI Pipeline)

Ứng dụng **Lời Bản** được thiết kế chạy **100% ngoại tuyến (offline)** trên thiết bị di động của cán bộ chiến sĩ, không phụ thuộc vào Internet hay sóng 4G/Wifi vùng cao.

```mermaid
graph LR
    A["🎙️ Giọng nói (Microphone)"] --> B["⚡ Zipformer ASR\n(Sherpa-ONNX)"]
    B --> C["🧠 Qwen2.5-1.5B MôngLink\n(GGUF INT4 / Q4_K_M)"]
    C --> D["🔊 VITS Piper TTS\n(Sherpa-ONNX 22.05 kHz)"]
    D --> E["📢 Loa ngoài / Loa cầm tay"]
```

### Chi tiết 3 tầng mô hình AI:

1. **ASR (Speech-to-Text)**:
   - **Tiếng Mông**: `Streaming Zipformer ASR Chữ Mông Việt Nam (MVN)` chạy qua Sherpa-ONNX runtime (RTF 0.015, độ trễ ~0.05s).
   - **Tiếng Việt**: `Zipformer Tiếng Việt 30M INT8` nhận diện nhanh, chính xác thuật ngữ pháp luật và hành chính.
2. **LLM (Dịch thuật 2 chiều Việt ⇄ Mông)**:
   - Mô hình `Qwen2.5-1.5B-Instruct` được fine-tune chuyên sâu trên bộ ngữ liệu Chữ Mông Việt Nam (RPA Việt), lượng hóa INT4 (Q4_K_M, ~986 MB), chạy ngầm native qua server llama.cpp tích hợp sẵn trong APK.
3. **TTS (Text-to-Speech)**:
   - Mô hình `VITS Piper ONNX` (22.05 kHz) huấn luyện từ kho âm thanh phát thanh viên VOV4 Đài Tiếng nói Việt Nam. Phát âm tự nhiên, trầm ấm, xử lý hoàn hảo hiện tượng xen kẽ từ mượn hành chính (Code-Switching: *VNeID, thẻ căn cước, biên bản, công an xã...*).

---

## 📱 2. Bốn Trụ Cột Chức Năng Của Ứng Dụng

### 💬 1. Hội Thoại Hai Chiều (Voice Interpretation)

- Nhấn giữ nút Micro để nói tiếng Việt hoặc tiếng Mông; hệ thống nhận dạng, dịch 2 chiều và tự động phát âm thanh ra loa.
- Tích hợp sẵn **26 câu giao tiếp nhanh nghiệp vụ** chia theo 6 chủ đề:
  1. *Chào hỏi & Tiếp dân*
  2. *Hỏi thông tin công dân*
  3. *Căn cước & VNeID*
  4. *Tạm trú & Cư trú*
  5. *Giao nộp vũ khí & An ninh*
  6. *Hướng dẫn & Hoàn tất*

### 📚 2. Từ Điển Nghiệp Vụ & Bảng 8 Thanh Điệu RPA

- **27 câu nghiệp vụ hoàn chỉnh trong 1 thẻ**: Thay vì dịch từ cụt, mỗi mục từ là một câu giao tiếp thực tế trọn vẹn:
  - 🇻🇳 *Dòng 1: Câu nghiệp vụ tiếng Việt in đậm.*
  - 🗣️ *Dòng 2: Câu chữ Mông RPA chuẩn (MVN).*
  - 📖 *Dòng 3: Phiên âm đọc bồi chuẩn tiếng Việt cho cả câu.*
  - 🔊 *Nút Loa: Phát giọng đọc VITS chuẩn.*
  - 📌 *Nút Ghim: Đưa ngay câu này sang màn hình Phát loa.*
- **Bảng 8 Thanh Điệu Chữ Mông RPA**:
  - Trình bày dạng thẻ Executive Card sang trọng, phân biệt 8 thanh điệu qua phụ âm cuối (`-z`, `-x`, `-v`, `-s`, `-r`, `-k`, `-l`, `∅`).
  - Kèm mô tả âm vực, chỉ số cao độ (pitch), từ mẫu và ngữ cảnh giao tiếp.

### 📢 3. Phát Loa Tuyên Truyền Lưu Động (Loudspeaker Broadcast)

- Tích hợp sẵn **7 bài tuyên truyền mẫu** bằng tiếng Mông phục vụ phát loa cầm tay hoặc loa gắn trên xe tuần tra:
  - *Vận động giao nộp súng kíp & vũ khí tự chế.*
  - *Phòng chống ma túy, bảo vệ bản làng.*
  - *Cảnh giác lừa đảo qua mạng & không vượt biên trái phép.*
  - *Cài đặt ứng dụng định danh điện tử VNeID.*
  - *Cảnh báo an toàn đường đèo dốc, sạt lở mùa mưa lũ.*
- Tính năng phát lặp lại liên tục (Infinite loop) khi đi tuần tra.

### ⚙️ 4. Cài Đặt Hệ Thống & Trợ Năng

- Tùy chỉnh tốc độ đọc (0.6x – 1.2x).
- Điều chỉnh cỡ chữ (Nhỏ / Vừa / Lớn / Cực lớn).
- Chế độ tương phản cao cho người lớn tuổi hoặc dùng ngoài trời nắng gắt.
- Giữ sáng màn hình khi tuần tra (WakeLock).

---

## 📦 3. Cài Đặt & Sử Dụng

### Cài đặt file APK trên điện thoại Android

1. Tải trực tiếp file: [**`loiban.apk`**](loiban.apk) *(Dung lượng ~1.45 GB, tích hợp đầy đủ trọng số AI Edge).*
2. Chép vào điện thoại Android (phiên bản Android 9.0 trở lên).
3. Bấm mở file và chọn **Cài đặt (Install)**.
4. Mở app **Lời Bản** và cấp quyền ghi âm Micro khi được yêu cầu.

### Chạy thử nghiệm trên máy tính

Ứng dụng có thể chạy trực tiếp trên trình duyệt máy tính qua máy chủ web cục bộ:

```bash
# Khởi chạy máy chủ nội bộ tại cổng 8088
python -m http.server 8088 --directory mobile_app_pkg/www
```

Truy cập: **`http://localhost:8088/`**

### Bản Showcase Trình Diễn Độc Lập

Xem file [**`preview_loi_ban.html`**](preview_loi_ban.html) — Giao diện điện thoại ảo kèm bảng điều khiển nghe thử toàn bộ kho 61 file audio VITS tiếng Mông nhúng sẵn Base64.

---

## 🛠️ 4. Cấu Trúc Thư Mục Dự Án

```
voice_recognition/
├── loiban.apk                  # File bộ cài Android chính thức (1.45 GB)
├── preview_loi_ban.html        # Bản trình diễn tương tác độc lập (Showcase)
├── README.md                   # Tài liệu hướng dẫn toàn diện
│
├── mobile_app_pkg/             # Mã nguồn ứng dụng di động & Web App Lời Bản
│   ├── www/                    # Giao diện PWA (HTML, CSS tokens/components, JS)
│   │   ├── js/data/            # Dữ liệu 27 câu từ điển (corpus.js), bài phát loa
│   │   ├── audio/              # Kho 61 file audio VITS WAV (22.05 kHz)
│   │   └── index.html          # Khung ứng dụng chính thức
│   └── android/                # Dự án native Android (Capacitor + Sherpa-ONNX + llama.cpp)
│       └── app/src/main/       # Mã nguồn Java (MainActivity, Zipformer, Llama, VITS)
│
├── models/                     # Thư mục lưu trữ trọng số AI Edge
│   ├── hmong-qwen2.5-1.5b-...  # Trọng số LLM Qwen (GGUF INT4)
│   ├── vits_piper_vn/          # Trọng số TTS VITS Piper (ONNX)
│   └── zipformer/              # Trọng số ASR Zipformer tiếng Mông & tiếng Việt
│
├── hmong_piper_vn/             # Pipeline huấn luyện TTS Piper tiếng Mông (VOV4 dataset)
├── hmong_zipformer_vn/         # Pipeline huấn luyện ASR Zipformer tiếng Mông (k2 / icefall)
├── qwen25_hmong_mvn_package/   # Pipeline fine-tune LLM Qwen2.5-1.5B và xuất GGUF
└── vov4_crawler/               # Công cụ thu thập và xử lý âm thanh tiếng Mông từ VOV4
```

---

## 🔬 5. Quy Trình Huấn Luyện & Tái Lập Hệ Thống

### 1. Thu thập dữ liệu phát thanh VOV4

```bash
cd vov4_crawler
python crawl_extra_vov4.py   # Thu thập bản tin tiếng Mông kèm audio và bài viết
python process.py            # Cắt audio theo câu, căn gióng text-audio
```

### 2. Huấn luyện mô hình TTS VITS Piper

```bash
cd hmong_piper_vn
bash run_train_vov4_single.sh  # Huấn luyện VITS Piper tiếng Mông chuẩn Chữ Mông VN
```

### 3. Huấn luyện mô hình ASR Zipformer

```bash
cd hmong_zipformer_vn
bash run_persistent.sh         # Huấn luyện Zipformer Transducer trên bộ dữ liệu Chữ Mông VN
```

### 4. Fine-tune mô hình Dịch thuật Qwen-1.5B

```bash
cd qwen25_hmong_mvn_package
python build_extended_training_data.py  # Xây dựng cặp song ngữ nghiệp vụ
python translate.py                    # Đánh giá BLEU / chrF
```

### 5. Đóng gói ứng dụng di động (Build APK)

```bash
cd mobile_app_pkg
npx esbuild www/js/main.js --bundle --outfile=www/js/bundle.js
npx cap copy android
cd android
./gradlew assembleDebug
```

File APK đầu ra tại `mobile_app_pkg/android/app/build/outputs/apk/debug/app-debug.apk` được đổi tên thành `loiban.apk`.

---

## ⚖️ 6. Giấy Phép & Bản Quyền

- Dự án phát triển phục vụ cộng đồng và lực lượng Công an cơ sở.
- Chuẩn chính tả Chữ Mông theo quy định Chữ Mông Việt Nam (MVN / Ban Dân tộc).
- Các mô hình nguồn mở tuân thủ giấy phép Apache 2.0 (Sherpa-ONNX, Qwen2.5) và MIT (Piper VITS).
