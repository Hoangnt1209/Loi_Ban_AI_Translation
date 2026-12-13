# Lời Bản — Trợ Lý AI Phiên Dịch Giọng Nói Việt ⇄ Mông Ngoại Tuyến

[![Data for Life 2026](https://img.shields.io/badge/Data_for_Life_2026-Top_30_Exhibition_Round-122137?style=flat-square)](#)
[![Offline Edge AI](https://img.shields.io/badge/Runtime-100%25_Offline_%C2%B7_Zero_Egress-31988F?style=flat-square)](#)
[![Android APK](https://img.shields.io/badge/Android-arm64--v8a_%C2%B7_1.55_GB_APK-CD8B41?style=flat-square)](#)
[![Data Hygiene](https://img.shields.io/badge/Evaluation-0%25_Data_Leakage-527EB9?style=flat-square)](#)

**Lời Bản** · dự án của đội **Rồng Rắn Lên Mây** · là ứng dụng phiên dịch giọng nói hai chiều **Tiếng Việt ⇄ Tiếng Mông Việt Nam** chạy **100% ngoại tuyến** trên điện thoại Android. Sản phẩm hướng tới công tác dân vận, tiếp dân và hỗ trợ thủ tục hành chính tại **Công an xã Nguyễn Huệ, tỉnh Cao Bằng**, đạt **Top 30 Vòng Triển lãm · Data for Life mùa 4 năm 2026** do Bộ Công an tổ chức.

---

## 1. Kiến Trúc Hệ Thống · Offline Edge AI Pipeline

![Lời Bản — Kiến trúc Edge AI ngoại tuyến phong cách Excalidraw](figures/loi_ban_architecture_excalidraw.png)

Toàn bộ đường ống từ huấn luyện đến suy luận trên thiết bị được tách bạch thành 3 luồng chính với **0 kết nối ra Internet lúc vận hành**:

- **Luồng A · Huấn luyện & Đóng gói ngoại tuyến**: Thu thập và căn gióng dữ liệu âm thanh VOV4 cùng ngữ liệu thực địa, kiểm định `0%` rò rỉ dữ liệu → tinh chỉnh 3 họ mô hình bằng PyTorch trên GPU → xuất trọng số `ONNX` và lượng tử hóa `GGUF imatrix Q5_K_M` → đóng gói thành 1 tệp APK Android `arm64-v8a` duy nhất dung lượng `~1,55 GB`.
- **Luồng B · Phiên dịch giọng nói streaming thời gian thực**: Giao diện `Android App UI` xây dựng trên `Capacitor PWA · Native JNI Bridge · Streaming Speech Queue` thu âm trực tiếp qua micro, chuyển luồng PCM tới `Streaming Zipformer ASR` qua `Sherpa-ONNX JNI`, gửi bản ghi qua `HTTP 127.0.0.1:8080 · SSE` tới `Hy-MT3-1.8B NMT` chạy trên `llama.cpp`, đồng thời tách mệnh đề và tổng hợp trước âm thanh qua `Piper VITS TTS` xuất thẳng ra loa thiết bị bằng `AudioTrack`.
- **Luồng C · Lưu trữ cục bộ & Phát lại**: Mọi lịch sử hội thoại, bộ **160 mẫu câu** sổ tay nghiệp vụ và **10 bản phát loa tuyên truyền** được lưu trữ trực tiếp tại `Local Storage` ngay trên điện thoại.

### Nguyên tắc thiết kế cốt lõi
- **Thống nhất đầu ra chuẩn MVN**: toàn bộ đầu ra tiếng Mông tuân thủ chuẩn **Chữ Mông Việt Nam — MVN** theo Nghị định 206-CP, Thông tư 34/2020/TT-BGDĐT và chuẩn phát thanh VOV4; đồng thời chiều `Mông → Việt` hỗ trợ hiểu cả đầu vào gõ bằng chữ RPA phổ biến trong cộng đồng.
- **Không hardcode · Không hotword**: độ chính xác nhận dạng và dịch thuật đến hoàn toàn từ trọng số mô hình, không dùng bảng tra từ cưỡng bức hay tệp hotword.
- **Kiểm soát rò rỉ dữ liệu tuyệt đối**: toàn bộ tập huấn luyện trải qua kiểm toán độc lập đảm bảo **`0%` rò rỉ** với mọi tập kiểm thử thực địa.

---

## 2. Kết Quả Thực Nghiệm Nổi Bật

Sau quá trình đánh giá và so sánh nhiều kiến trúc mô hình nền cho ngôn ngữ ít tài nguyên (`Qwen2.5-3B` → `Sailor2-1B` → `HY-MT1.5-1.8B` → `Hy-MT3-1.8B`), bộ 3 mô hình đạt cân bằng tốt nhất giữa độ chính xác và độ trễ di động được triển khai chính thức:

### Dịch máy hai chiều Việt ⇄ Mông · `Hy-MT3-1.8B`

Mô hình `Hy-MT3-1.8B` được tinh chỉnh trên dữ liệu song ngữ sạch và lượng tử hóa `GGUF imatrix Q5_K_M` · dung lượng `1,21 GB` · suy luận streaming cục bộ qua `llama.cpp`:

| Kiến trúc mô hình | Quy cách triển khai | `MacroAvg12` · 324 câu chưa từng thấy | Tiến bộ so với khởi điểm |
| :--- | :---: | :---: | :---: |
| `Qwen2.5-3B` | `1,80 GB · Q4` | `45,84 chrF++` | Khởi điểm |
| `Sailor2-1B` | `0,98 GB · Q8` | `52,65 chrF++` | `+6,81` |
| `HY-MT1.5-1.8B` | `1,06 GB · Q4` | `55,90 chrF++` | `+10,06` |
| **`Hy-MT3-1.8B` · Chính thức** | **`1,21 GB · Q5_K_M`** | **`58,22 chrF++`** | **`+12,38`** |

- **Kiểm thử thực địa độc lập trên 8 bộ chuẩn · 748 ca chưa từng thấy**: đạt trên **`70 chrF++` trung bình**, nổi bật ở **VOV4 Live**, **Tuyên truyền thực địa**, **Nghiệp vụ Công an xã** và **Hội thoại nhiều lượt**.
- **Độ tin cậy dữ liệu nghiệp vụ**: bảo toàn chính xác **`225/225` · `100%`** chữ số như CCCD, số điện thoại, ngày tháng và tiền tệ; **`0`** lỗi lẫn chữ RPA ở chiều Việt → Mông; **`0`** ký tự ngoại lai.

### Nhận dạng giọng nói & Tổng hợp tiếng nói · `Sherpa-ONNX`

| Thành phần | Mô hình chính thức | Quy cách trên máy | Điểm nổi bật |
| :--- | :--- | :---: | :--- |
| **ASR Tiếng Mông** | `Streaming Zipformer` | `INT8 ONNX · 0 Hotword` | **`8,28%` WER** sạch · **`13,28%` WER** micro điện thoại · **`0/10`** ảo giác khoảng lặng · giải mã thuần tốc độ cao |
| **ASR Tiếng Việt** | `Streaming Zipformer VI` | `INT8 ONNX` | Nhận dạng thời gian thực thuật ngữ hành chính và pháp luật ngoại tuyến |
| **TTS Tiếng Mông & Tiếng Việt** | `Piper VITS` | `Sherpa-ONNX · 22,05 kHz` | **`RTF = 0,023`** gần tức thì · 100% ngoại tuyến cho cả 2 ngôn ngữ · chuẩn hóa Unicode NFD · phát streaming theo mệnh đề thẳng ra `AudioTrack` |

- **Huấn luyện ASR Tiếng Mông**: kiến trúc `Streaming Zipformer` Transducer dùng bộ từ vựng BPE chuẩn MVN trên kho âm thanh phát thanh VOV4 và giọng nói vùng cao thực tế, kết hợp tăng cường nhiễu môi trường, micro điện thoại và độ vang phòng thực địa, giải mã thuần không hotword.
- **Huấn luyện TTS Tiếng Mông**: tinh chỉnh `Piper VITS` tần số `22,05 kHz` trên dữ liệu giọng phát thanh viên VOV4 sạch với bộ ký tự Unicode NFD viết thường, không phụ thuộc eSpeak, tích hợp đọc tự nhiên số điện thoại, CCCD, tiền tệ và từ viết tắt như `VNeID`, `OTP`, `QR`.

---

## 3. Tính Năng Chính Của Ứng Dụng Android

1. **Hội thoại hai chiều streaming**: hỗ trợ nói và nhập văn bản ở cả 2 chiều `Việt ⇄ Mông`; dịch và tổng hợp giọng nói cuốn chiếu theo từng mệnh đề để rút ngắn thời gian chờ phát âm đầu tiên; tự động lưu toàn bộ lịch sử vào ngăn kéo trượt bên trái.
2. **Sổ tay nghiệp vụ & Học tập**: tra cứu nhanh **160 từ và mẫu câu** chuẩn MVN cho công tác cơ sở, kèm phần luyện phát âm và 8 thanh điệu tiếng Mông.
3. **Phát loa tuyên truyền**: tích hợp sẵn **10 thông báo chính thức** của Công an xã, hỗ trợ phát lặp liên tục, giữ sáng màn hình và phát lại tức thì từ lịch sử.
4. **Tối ưu cho môi trường thực địa**: giao diện hỗ trợ chế độ **Sáng · Tối · Tương phản cao** ngoài trời nắng, tùy chỉnh cỡ chữ và tốc độ đọc; toàn bộ dữ liệu nằm hoàn toàn trên thiết bị.

---

## 4. Cấu Trúc Mã Nguồn & Đóng Gói APK

```text
voice_recognition/
├── figures/                     # Sơ đồ kiến trúc hệ thống phong cách Excalidraw
├── mobile_app_pkg/              # Ứng dụng Android · Capacitor PWA + JNI + llama.cpp + Sherpa-ONNX
│   ├── js/                      # Mã nguồn frontend và bộ điều phối streaming TTS
│   ├── www/                     # Tài nguyên web PWA đã đóng gói
│   └── android/                 # Mã nguồn Java native và cấu hình build Gradle
├── qwen25_hmong_mvn_package/    # Pipeline dữ liệu sạch, kiểm toán 0% rò rỉ và huấn luyện NMT
├── hmong_zipformer_vn/          # Pipeline huấn luyện Streaming Zipformer ASR
├── hmong_piper_vn/              # Pipeline huấn luyện Piper VITS TTS giọng VOV4
├── evaluation/                  # Bộ kiểm thử độc lập 8 kịch bản thực địa · 748 ca và stress test
└── vov4_crawler/                # Thu thập và căn gióng ngữ liệu phát thanh VOV4 & thực địa
```

### Build tệp APK Android

```bash
cd mobile_app_pkg/android
./gradlew assembleDebug
```

Tệp cài đặt đầu ra nằm tại `mobile_app_pkg/android/app/build/outputs/apk/debug/app-debug.apk` · dung lượng `~1,55 GB` · kiến trúc `arm64-v8a`, tích hợp sẵn toàn bộ mô hình AI ngoại tuyến.

---

## 5. Đội Ngũ & Giấy Phép

- **Đội phát triển · Rồng Rắn Lên Mây**: Hoàng Ngọc Dũng · Phạm Đại Thắng · Nguyễn Thanh Hoàng · Võ Thanh Bằng · Lò Minh Thuận.
- **Sứ mệnh**: Phục vụ cộng đồng đồng bào vùng cao và lực lượng Công an cơ sở tại tỉnh Cao Bằng.
- **Nền tảng mã nguồn mở sử dụng**: `llama.cpp`, `Sherpa-ONNX`, `Piper VITS`, `PyTorch` và `Capacitor` theo giấy phép tương ứng của từng dự án.
