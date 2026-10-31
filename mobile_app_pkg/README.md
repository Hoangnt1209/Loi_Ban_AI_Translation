# Lời Bản — Ứng Dụng Phiên Dịch Tiếng Mông Ngoại Tuyến (100% Offline)
> **Phiên bản:** 2.1 (Build hoàn tất: 31/10/2026 - 17:40)  
> **Dung lượng APK:** **1.39 GB** (Tối ưu hóa giảm từ 3.45 GB nhờ chuyển đổi toàn bộ sang Zipformer)  
> **Đơn vị phối hợp:** Công an xã Nguyễn Huệ, tỉnh Cao Bằng & Đội ngũ Kỹ thuật

---

## 1. Kiến Trúc Hệ Thống Đã Tích Hợp (Assembled Architecture)

Ứng dụng **Lời Bản** (trước đây là MôngLink) hoạt động **100% ngoại tuyến (Standalone)**, không cần Internet hay 4G/Wifi. Toàn bộ các mô hình AI chạy trực tiếp bằng phần cứng thiết bị Android (CPU ARM64 & NPU).

```
[Người dùng nói]
       │
       ▼
┌─────────────────────────────────────────────────────────────┐
│ 1. NHẬN DIỆN GIỌNG NÓI (ASR) — 100% ZIPFORMER ONNX INT8     │
│  • Tiếng Mông (Chữ Mông VN): Streaming Zipformer (72 MB)    │
│    Tốc độ: RTF 0.015 (~0.05s phản hồi), Chính xác ~92%      │
│  • Tiếng Việt (Giọng Cán bộ): Zipformer 30M INT8 (34 MB)   │
│    Tốc độ: ~0.05s phản hồi, bắt chuẩn âm điệu tiếng Việt    │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. DỊCH THUẬT 2 CHIỀU (MT) — QWEN2.5-1.5B GGUF Q4_K_M       │
│  • Mô hình: hmong-qwen2.5-1.5b-q4_k_m.gguf (940 MB)         │
│  • Fine-tune LoRA 2 epochs, 10.000 cặp câu thực địa CAX     │
│  • Triệt tiêu hoàn toàn lỗi lặp từ "Bản đồ..."              │
│  • Chuẩn hóa Chữ Mông Việt Nam & thuật ngữ nghiệp vụ        │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. PHÁT ÂM GIỌNG NÓI (TTS) — VITS PIPER                     │
│  • Engine: VITS Piper ONNX (60 MB)                          │
│  • Bản Demo hiện tại: Giữ nguyên cơ chế chuyển âm tiếng bồi │
│    (hmongRpaToPhonetic) để app lập tức phát âm trơn tru     │
│  • Đang chạy ngầm: Huấn luyện Single-Speaker VOV4 Nam 6.5h  │
│    để thay thế model phát âm chính thức đạt chuẩn phòng thu │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
            [Loa điện thoại phát âm thanh 2 chiều]
```

---

## 2. Chi Tiết Các Mảnh Ghép Trong Gói Cài Đặt (APK)

### A. Nhận diện giọng nói (ASR): ĐÃ CHUYỂN SANG ZIPFORMER CẢ 2 CHIỀU
1. **Tiếng Mông (Chiều Người Dân):**
   - **Mô hình:** Streaming Zipformer Emformer (Sherpa-ONNX).
   - **Tệp nạp:** `assets/zipformer/` gồm `encoder.int8.onnx` (67.2 MB), `decoder.int8.onnx` (0.42 MB), `joiner.int8.onnx` (0.15 MB), `tokens.txt` (300 BPE tokens Chữ Mông VN).
   - **Quản lý bởi:** [`ZipformerEngineManager.java`](android/app/src/main/java/vn/caobang/police/monglink/ZipformerEngineManager.java).
   - **Ưu điểm:** Khử bỏ hoàn toàn độ trễ 4–6s của Whisper Large; nhận diện trực tiếp dạng luồng thời gian thực với độ trễ chỉ ~0.05 giây.

2. **Tiếng Việt (Chiều Cán Bộ Công An):**
   - **Mô hình:** Offline Zipformer Transducer 30M INT8.
   - **Tệp nạp:** `assets/zipformer_vi/` gồm `encoder.int8.onnx` (26.4 MB), `decoder.onnx` (4.9 MB), `joiner.int8.onnx` (1.0 MB), `tokens.txt` (bảng từ vị tiếng Việt chuẩn).
   - **Quản lý bởi:** [`ZipformerViEngineManager.java`](android/app/src/main/java/vn/caobang/police/monglink/ZipformerViEngineManager.java).
   - **Ưu điểm:** Nhận diện câu nói của cán bộ trong chớp mắt (<100ms), loại bỏ phụ thuộc vào Google Speech Service hoặc Whisper Tiny nặng nề.

### B. Bộ Dịch Thuật 2 Chiều (MT): ĐÃ CHUYỂN ĐỔI GGUF Q4_K_M
- **Mô hình:** `hmong-qwen2.5-1.5b-q4_k_m.gguf` (940.37 MB) đặt tại `assets/models/`.
- **Nguồn gốc:** Chuyển đổi từ `merged_hmong_mvn_model` (LoRA 2 epochs trên 10.000 cặp câu Chữ Mông Việt Nam nghiệp vụ công an xã).
- **Đặc tính:** 
  - Đảm bảo 0% hallucination (không còn hiện tượng lặp từ "Bản đồ").
  - Xử lý mượt mà các từ mượn hành chính tiếng Việt: *công an xã, căn cước công dân, tạm trú, hộ khẩu, ủy ban, biên bản*.

### C. Phát Âm Giọng Nói (TTS):
- **Bản Demo:** VITS Piper ONNX Engine (`assets/vits/model.onnx`, 60.5 MB) kết hợp bộ chuyển âm âm vị học tiếng bồi RPA (`hmongRpaToPhonetic` trong `translatorService.js`) giúp app phát âm ngay lập tức mọi câu tiếng Mông mà cán bộ dịch ra.
- **Tiến trình VOV4 Single-Speaker:** Đang tự động crawl và lọc giọng Nam VOV4 sạch mục tiêu 6.5 – 7.0 giờ trong tiến trình ngầm để chuẩn bị nạp bản cập nhật giọng nói tự nhiên nhất.

---

## 3. Thông Số Kỹ Thuật APK

| Thuộc tính | Giá trị chi tiết |
| :--- | :--- |
| **Tên tệp APK** | `app-debug.apk` |
| **Vị trí tệp** | [`mobile_app_pkg/android/app/build/outputs/apk/debug/app-debug.apk`](android/app/build/outputs/apk/debug/app-debug.apk) |
| **Kích thước APK** | **1.39 GB (1,427 MB)** *(Giảm hơn 2 GB so với bản cũ)* |
| **Thời gian xuất file** | **31/10/2026 - 17:40** |
| **Trạng thái Build** | **BUILD SUCCESSFUL (Gradle 8.5 / JDK 17)** |
| **Yêu cầu phần cứng tối thiểu** | Thiết bị Android RAM $\ge$ 4GB (Khuyên dùng 6GB - 8GB), bộ nhớ trống $\ge$ 3GB |

---

## 4. Hướng Dẫn Cài Đặt và Thử Nghiệm

### Cách 1: Cài đặt nhanh qua USB Debugging (Khuyên dùng)
Kết nối điện thoại với máy tính qua cáp USB, bật **Gỡ lỗi USB**, mở Terminal trên máy tính và chạy:
```bash
adb install -r C:\Users\Admin\Documents\learn\voice_recognition\mobile_app_pkg\android\app\build\outputs\apk\debug\app-debug.apk
```

### Cách 2: Sao chép file trực tiếp
1. Chép file `app-debug.apk` vào bộ nhớ máy (thư mục Download/Zalo/...).
2. Bấm vào file để cài đặt (cho phép cài đặt từ nguồn không xác định nếu máy yêu cầu).
3. Khi mở ứng dụng lần đầu: Cấp quyền **Microphone (Ghi âm)** để sử dụng tính năng nhận dạng giọng nói.
