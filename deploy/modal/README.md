# Lời Bản cho iOS — PWA + backend trên Modal

iPhone không chạy được llama.cpp / sherpa-onnx native như APK Android, nên bản iOS là **PWA**
(cài từ Safari ra màn hình chính) gọi **3 mô hình chạy trên Modal**. Cùng một domain HTTPS phục vụ
cả giao diện lẫn API → không lo CORS, micro hoạt động (iOS bắt buộc HTTPS).

```
iPhone (Safari / PWA) ──HTTPS──► Modal: loiban
  www/ (giao diện, service worker)     ├─ /api/transcribe_b64  Zipformer Mông + Việt (sherpa-onnx)
                                       ├─ /v1/chat/completions Qwen2.5-1.5B GGUF Q4_K_M (llama.cpp)
                                       ├─ /api/tts_stream      VITS Piper (sherpa-onnx)
                                       └─ /api/health
```

| Tính năng | Có mạng | Mất mạng |
| --- | --- | --- |
| Từ điển, bảng 8 thanh điệu | ✅ | ✅ (service worker cache) |
| Phát loa 61 câu thu sẵn | ✅ | ✅ (cache audio) |
| Hội thoại: nhận giọng → dịch → đọc | ✅ qua Modal | ❌ báo trong app, không treo |

## 1. Cài Modal CLI (một lần)

```bash
pip install modal
```

```bash
modal setup
```

## 2. Tải trọng số mô hình lên Volume

Trọng số bị `.gitignore`, nhưng **`loiban.apk` chứa đủ cả 3 model** trong `assets/`. Tải APK
(thư mục `app_LoiBan` trên Drive), giải nén đúng cấu trúc rồi đẩy lên Volume:

```
loiban-models/
  llm/hmong-qwen2.5-1.5b-q4_k_m.gguf
  zipformer/     encoder.int8.onnx decoder.int8.onnx joiner.int8.onnx tokens.txt
  zipformer_vi/  encoder.int8.onnx decoder.onnx      joiner.int8.onnx tokens.txt
  vits/          model.onnx tokens.txt espeak-ng-data/
```

```bash
mkdir -p /tmp/loiban/models/llm && unzip -q loiban.apk 'assets/zipformer/*' 'assets/zipformer_vi/*' 'assets/vits/*' 'assets/models/*.gguf' -d /tmp/loiban/apk
```

```bash
mv /tmp/loiban/apk/assets/zipformer /tmp/loiban/apk/assets/zipformer_vi /tmp/loiban/apk/assets/vits /tmp/loiban/models/ && mv /tmp/loiban/apk/assets/models/hmong-qwen2.5-1.5b-q4_k_m.gguf /tmp/loiban/models/llm/
```

```bash
modal volume create loiban-models
```

```bash
modal volume put loiban-models /tmp/loiban/models /
```

## 3. Deploy

```bash
modal deploy deploy/modal/app.py
```

- App: link in ra cuối lệnh deploy, dạng `https://<workspace>--loiban.<region>.modal.run/` (hiện tại: https://leviathan3311--loiban.us-east.modal.run/)
- Kiểm tra: `<link app>/api/health` → `"ok": true` khi đủ 4 engine.

**Tờ mã QR quảng cáo** (không deploy lên web): mở file `marketing/qr.html` trên máy bằng trình duyệt rồi in hoặc chụp lại. Mã iPhone trỏ tới app trên Modal, mã Android trỏ tới `loiban_v2.apk` trên Google Drive (cần chia sẻ "Bất kỳ ai có liên kết"). Đổi link bằng `qr.html?app=<link web>&apk=<link apk>`.

## 4. Chi phí & độ trễ

- Mặc định **scale-to-zero** (`min_containers=0`): không dùng thì không tốn tiền; lần đầu sau ~10 phút
  nghỉ mất ~20–40 s khởi động (app hiện "Máy chủ AI đang khởi động"). Container giữ ấm 10 phút.
- Đi thực địa cần phản hồi tức thì: `LOIBAN_MIN_CONTAINERS=1 modal deploy deploy/modal/app.py`
  (1 container CPU 4 lõi chạy liên tục — xem bảng giá Modal hiện hành).
- CPU 4 lõi đủ cho Qwen 1.5B Q4 (~vài giây/câu); không cần GPU.

## 5. Chạy thử trên máy

```bash
pip install "fastapi[standard]==0.115.12" "sherpa-onnx==1.13.8" llama-cpp-python numpy
```

```bash
cd deploy/modal && MODELS_DIR=/đường/dẫn/models WEB_DIR=../../mobile_app_pkg/www uvicorn server:app --port 8088
```

Audio phát loa nằm dạng base64 trong `www/audio/vits_embedded_preview.json`; khi deploy, image tự
giải nén ra `*.wav`. Chạy local thì giải nén một lần:

```bash
python deploy/modal/extract_audio.py mobile_app_pkg/www/audio
```

## Nếu không dùng Modal

| Phương án | Ưu | Nhược |
| --- | --- | --- |
| **Modal (khuyến nghị)** | Bạn đã có tài khoản, HTTPS sẵn, scale-to-zero | Cold start khi để 0 container |
| Hugging Face Spaces (Docker, CPU free) | Miễn phí | Ngủ sau 48 h không dùng, CPU 2 lõi chậm |
| VPS (Hetzner/DigitalOcean 4 vCPU) + Caddy | Luôn ấm, giá cố định ~20–30 USD/tháng | Tự vận hành, tự gia hạn SSL |
| Giao diện tĩnh trên Netlify + API ở trên | Nhánh `monglink-mvn-netlify` đã dùng Netlify | Phải đặt `window.LOIBAN_API_BASE` và bật CORS |

Chạy AI ngay trên iPhone (WASM/WebGPU) **không khuyến nghị**: model Qwen ~1 GB vượt giới hạn bộ nhớ
tab Safari trên nhiều iPhone, và iOS có thể xoá cache của web app.

## Đã kiểm tra / chưa kiểm tra

Đã chạy server trên máy với **model thật lấy từ `loiban.apk`** (30/11/2026):

| Bước | Kết quả |
| --- | --- |
| `/api/health` | Đủ 4 engine `ready`, nạp model ~10 s |
| Dịch Việt → Mông | "Hôm nay tôi muốn làm thẻ căn cước." → "Hnuz no cur xar uô thẻ căn cước." (~0,7–3 s) |
| Dịch Mông → Việt | "Cur xar uô thẻ căn cước." → "Tôi muốn làm thẻ căn cước." |
| Nhận giọng tiếng Việt | Đúng nguyên câu (~0,07 s) |
| Nhận giọng tiếng Mông | Chạy được; với giọng **máy đọc** thì sai nhiều — cần thử với người nói thật |
| TTS VITS | WAV 22,05 kHz (~0,2 s) |
| Giao diện, micro giả (Chromium) | Nói → nhận dạng → dịch → đọc chạy đủ chuỗi |
| Giao diện, engine Safari giả lập iPhone | Gõ câu → dịch đúng → phát giọng đọc |
| Offline (WebKit) | Tắt server: app vẫn mở, Từ điển + 61 câu phát loa chạy |

> ⚠️ **Mã nguồn `www/js/**/*.js` trên mọi nhánh đều cũ hơn `www/js/bundle.js`.** Bundle trên `main`
> giống hệt bản trong `loiban_v2.apk` (đã có prompt đúng định dạng fine-tune, chuẩn hoá chữ IN HOA,
> dịch streaming, từ điển lõi). **Đừng chạy `esbuild` từ mã nguồn hiện tại** — sẽ mất các tính năng đó.
> Phần web/iOS được vá thẳng vào `bundle.js` (~17 dòng: gọi API Modal thay cho `127.0.0.1:8080`,
> chờ kết quả nhận giọng bất đồng bộ, chỉ dùng Web Speech cho tiếng Việt). Nên commit mã nguồn thật
> lên repo rồi chuyển các bản vá này về mã nguồn.

**Chưa làm:** deploy lên Modal (cần `modal setup` bằng tài khoản của bạn) và thử trên iPhone thật
(quyền micro, giọng đọc qua loa ngoài, độ trễ mạng 4G).

## Tự động deploy (GitHub Actions)

`.github/workflows/web-deploy.yml` deploy bản web từ nhánh `main`:

- **Push lên `main`** có đổi `mobile_app_pkg/www/**` hoặc `deploy/modal/**`: chạy test, kiểm tra đã tăng `VERSION` trong `sw.js`, deploy, thử nhanh (`deploy/ci/smoke_test.py`).
- **00:00 giờ Việt Nam mỗi đêm**: tải APK trên Drive (`deploy/ci/apk.json` → `drive_file_id`). Nếu APK khác lần deploy trước: kiểm tra GGUF, so giao diện trong APK với `www`, đưa model đã đổi lên Volume và trỏ `llm/CURRENT` tới GGUF của APK (`deploy/ci/sync_apk.py`), rồi deploy và thử nhanh.
- **Chạy tay**: tab Actions → *Web deploy* → *Run workflow* (chọn *force* để deploy dù APK không đổi).

Cần hai secret của repo: `MODAL_TOKEN_ID`, `MODAL_TOKEN_SECRET` (`modal token new`).
Để link và QR không đổi, cập nhật APK bằng **Quản lý phiên bản → Tải phiên bản mới lên** trên chính file Drive đó, không tải file mới.
