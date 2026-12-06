# Lời Bản — Trợ Lý AI Phiên Dịch Giọng Nói Việt ⇄ Mông Ngoại Tuyến

**Lời Bản** là ứng dụng phiên dịch giọng nói hai chiều **Tiếng Việt ⇄ Tiếng Mông Việt Nam** chạy **100% ngoại tuyến** trên điện thoại Android, được xây dựng phục vụ công tác dân vận, tiếp dân và giải quyết thủ tục hành chính của **Công an xã Nguyễn Huệ, tỉnh Cao Bằng** · đồng hành cùng **Data for Life 2026**.

---

## 1. Bài Toán & Hướng Tiếp Cận

Tại nhiều địa bàn vùng cao, rào cản ngôn ngữ và tình trạng thiếu sóng di động khiến việc trao đổi trực tiếp giữa cán bộ cơ sở và bà con người Mông gặp nhiều khó khăn. Đồng thời, phần lớn người dân giao tiếp chủ yếu bằng lời nói, còn văn bản hành chính và phát thanh chính thống tại Việt Nam sử dụng **Chữ Mông Việt Nam — MVN** theo Nghị định 206-CP và Thông tư 34/2020/TT-BGDĐT.

**Lời Bản** giải quyết bài toán này bằng kiến trúc **Edge AI 3 tầng hoàn toàn ngoại tuyến**, đóng gói gọn trong 1 file APK Android (`~1,41 GB` · `arm64-v8a`), không cần Internet và không gửi dữ liệu ra máy chủ:

```mermaid
flowchart LR
    A["Giọng nói · Micro"] --> B["Streaming Zipformer ASR\nNhận dạng Việt & Mông"]
    B --> C["Hy-MT3-1.8B · GGUF Q5_K_M\nDịch thuật 2 chiều Việt ⇄ Mông"]
    C --> D["Piper VITS TTS\nTổng hợp giọng Mông 22,05 kHz"]
    D --> E["Loa ngoài / Loa cầm tay"]
```

- **Thống nhất đầu ra chuẩn MVN**: toàn bộ đường ống `ASR → NMT → TTS` dùng chuẩn Chữ Mông Việt Nam của Đài Tiếng nói Việt Nam VOV4, đồng thời chiều `Mông → Việt` hỗ trợ hiểu cả đầu vào viết theo hệ chữ RPA phổ biến trong cộng đồng.
- **Không hardcode, không hotword**: độ chính xác dịch thuật và nhận dạng đến hoàn toàn từ trọng số mô hình được huấn luyện trên dữ liệu sạch, không dùng bảng tra từ cưỡng bức hay tệp hotword.
- **Kiểm soát rò rỉ dữ liệu nghiêm ngặt**: toàn bộ bộ dữ liệu huấn luyện trải qua kiểm toán độc lập đảm bảo **`0%` rò rỉ** với các tập kiểm thử thực địa.

---

## 2. Kết Quả Thực Nghiệm Nổi Bật

Sau quá trình thử nghiệm và so sánh nhiều họ mô hình nền cho ngôn ngữ ít tài nguyên (`Qwen2.5-3B` → `Sailor2-1B` → `HY-MT1.5-1.8B` → `Hy-MT3-1.8B`), kiến trúc đạt hiệu năng tốt nhất cho từng tầng được lựa chọn triển khai chính thức:

### Dịch máy hai chiều Việt ⇄ Mông · `Hy-MT3-1.8B`

Mô hình `Hy-MT3-1.8B` được tinh chỉnh trên **187.731 mẫu song ngữ sạch** và lượng tử hóa `GGUF imatrix Q5_K_M` (`1,21 GB`), chạy nội bộ qua `llama.cpp`:

| Kiến trúc mô hình | Kích thước trên máy | `MacroAvg12` · 324 câu chưa từng thấy | Tiến bộ so với khởi điểm |
| :--- | :---: | :---: | :---: |
| `Qwen2.5-3B` | `1,80 GB · Q4` | `45,84 chrF++` | Khởi điểm |
| `Sailor2-1B` | `0,98 GB · Q8` | `52,65 chrF++` | `+6,81` |
| `HY-MT1.5-1.8B` | `1,06 GB · Q4` | `55,90 chrF++` | `+10,06` |
| **`Hy-MT3-1.8B` · Chính thức** | **`1,21 GB · Q5_K_M`** | **`58,22 chrF++`** | **`+12,38`** |

- **Trung bình 8 bộ kiểm thử thực địa độc lập (`748` ca chưa từng thấy)**: **`70,95 chrF++`** — nổi bật trên **VOV4 Live** (`70,62` Mông→Việt · `72,00` Việt→Mông), **Blind100** (`74,58`), **Tuyên truyền thực địa** (`71,42`) và **Hội thoại nhiều lượt** (`66,19`).
- **Độ tin cậy nghiệp vụ**: **`225/225` · `100%`** bảo toàn chính xác con số như CCCD, số điện thoại, ngày tháng và tiền tệ; **`0`** lỗi lẫn chữ RPA ở chiều Việt→Mông; **`0`** lỗi rò rỉ ký tự ngoại lai.

### Nhận dạng giọng nói & Tổng hợp tiếng nói

| Thành phần | Mô hình chính thức | Quy mô triển khai | Kết quả nổi bật |
| :--- | :--- | :---: | :--- |
| **ASR Tiếng Mông** | `Streaming Zipformer` + `RNN-LM` | `~81 MB` · INT8 | **`7,53%` WER** sạch · **`14,36%` WER** nhiễu ESC-50 `0 dB` · **`14,73%` WER** micro điện thoại · **`0/5`** ảo giác khoảng lặng |
| **ASR Tiếng Việt** | `Streaming Zipformer VI` | `~32 MB` · INT8 | Nhận dạng nhanh thuật ngữ hành chính và pháp luật ngoại tuyến |
| **TTS Tiếng Mông** | `Piper VITS` · Giọng VOV4 | `60,6 MB` · `22,05 kHz` | **`RTF = 0,023`** gần tức thì · chuẩn hóa Unicode NFD · đọc tự nhiên số điện thoại, CCCD và từ viết tắt (`VNeID`, `OTP`, `QR`, `AI`) |

- **Huấn luyện ASR Tiếng Mông**: huấn luyện kiến trúc `Streaming Zipformer2` Transducer với BPE 300 token chuẩn MVN trên **119,5 giờ** âm thanh thực tế (gồm **37,4 giờ** giọng nam VOV4), kết hợp tăng cường dữ liệu thực địa (`SpecAugment`, nhiễu môi trường ESC-50, mô phỏng micro điện thoại và vang phòng) và giải mã cùng `RNN-LM` (`blank_penalty = 0,40`, không dùng hotword).
- **Huấn luyện TTS Tiếng Mông**: tinh chỉnh `Piper VITS` `22,05 kHz` trên **~9 giờ** dữ liệu giọng phát thanh viên VOV4 sạch với bộ ký tự 174 ký hiệu Unicode NFD viết thường (không phụ thuộc eSpeak), giữ âm sắc trầm ấm và phát âm chính xác thanh điệu Chữ Mông Việt Nam.

---

## 3. Tính Năng Chính Của Ứng Dụng Android · Phiên Bản 1.0

1. **Hội thoại hai chiều**: mở ứng dụng là sẵn sàng trò chuyện ngay trên phiên mới; mọi lượt dịch được tự động lưu tức thì vào **ngăn kéo Lịch sử hội thoại** trượt từ mép trái để xem và nghe lại bất cứ lúc nào.
2. **Sổ tay**: tra cứu **160 từ và mẫu câu nghiệp vụ** chuẩn MVN kèm mục **Học tập** luyện phát âm và 8 thanh điệu tiếng Mông.
3. **Phát loa tuyên truyền**: tích hợp sẵn **10 thông báo chính thức** của Công an xã, hỗ trợ phát lặp liên tục, giữ sáng màn hình và phát lại nhanh từ **Lịch sử phát gần đây**.
4. **Trải nghiệm thực địa**: hỗ trợ chế độ **Sáng · Tối · Tăng độ tương phản** ngoài trời nắng, tùy chỉnh cỡ chữ và tốc độ đọc; toàn bộ dữ liệu lưu cục bộ trên thiết bị.

---

## 4. Cấu Trúc Dự Án & Đóng Gói

```text
voice_recognition/
├── mobile_app_pkg/              # Ứng dụng Android (Capacitor + llama.cpp + Sherpa-ONNX)
│   ├── www/                     # Giao diện web PWA (HTML, CSS, JS bundle)
│   └── android/                 # Mã nguồn Java native và cấu hình Gradle
├── qwen25_hmong_mvn_package/    # Pipeline dữ liệu sạch, kiểm toán và huấn luyện NMT
├── hmong_zipformer_vn/          # Pipeline huấn luyện Streaming Zipformer ASR & RNN-LM
├── hmong_piper_vn/              # Pipeline huấn luyện Piper VITS TTS giọng VOV4
├── evaluation/                  # Bộ kiểm thử độc lập 8 kịch bản thực địa (748 ca)
└── vov4_crawler/                # Thu thập và căn gióng ngữ liệu phát thanh VOV4
```

### Build file APK Android

```bash
cd mobile_app_pkg/android
./gradlew assembleDebug
```

File cài đặt đầu ra nằm tại `mobile_app_pkg/android/app/build/outputs/apk/debug/app-debug.apk` (`~1,41 GB` · `arm64-v8a`, tích hợp sẵn toàn bộ trọng số AI ngoại tuyến).

---

## 5. Giấy Phép & Cộng Đồng

- Phát triển phục vụ cộng đồng vùng cao và lực lượng Công an cơ sở tại tỉnh Cao Bằng.
- Sử dụng các nền tảng mã nguồn mở theo giấy phép tương ứng: `llama.cpp`, `Sherpa-ONNX`, `Piper VITS` và `Capacitor`.
