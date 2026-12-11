# Lời Bản cho iOS (chạy offline trên máy)

App iOS dùng lại nguyên giao diện `mobile_app_pkg/www` (chung với web và Android). Bốn mô hình chạy ngay trên iPhone, không cần mạng:

| Việc | Mô hình | Thư viện |
|---|---|---|
| Dịch Việt ⇄ Mông | Hy-MT3-1.8B (GGUF) | llama.cpp (GPU Metal) |
| Nghe tiếng Mông | Streaming Zipformer | sherpa-onnx |
| Nghe tiếng Việt | Streaming Zipformer tiếng Việt | sherpa-onnx |
| Đọc tiếng Mông | Piper VITS | sherpa-onnx |

Cách hoạt động: app chạy một máy chủ nhỏ ở `127.0.0.1:47815`, trả lời đúng bốn lệnh như máy chủ web trên Modal (`/api/health`, `/api/transcribe_b64`, `/api/tts_stream`, `/v1/chat/completions`). Giao diện vốn đã gọi bốn lệnh này, nên không phải sửa dòng nào trong `www`. Thông số mô hình và các bước xử lý chữ, âm thanh giống hệt `deploy/modal/server.py` và bản Android.

Khác bản Android ở một điểm: nghe tiếng Mông chưa dùng RNN-LM, vì sherpa-onnx cho iOS chưa có tuỳ chọn này cho nhận dạng streaming.

## Chuẩn bị (một lần)

Cần: máy Mac có Xcode, iPhone chạy iOS 16.4 trở lên và có RAM từ 6 GB (iPhone 12 Pro, 13 Pro, 14 trở lên), dây cáp, một Apple ID (tài khoản miễn phí được).

1. Lấy file `LoiBan.apk` (bản phát hành Android), rồi chạy:
   ```bash
   cd mobile_app_pkg/ios
   ./setup.sh ~/Downloads/LoiBan.apk
   ```
   Lệnh này tải thư viện cho iOS vào `vendor/` và lấy mô hình từ APK vào `models/` (khoảng 1,4 GB). Hai thư mục này không đưa lên git.
2. Mở `LoiBan.xcodeproj` bằng Xcode.
3. Xcode → Settings → Accounts → bấm **+** → đăng nhập Apple ID.
4. Chọn target **LoiBan** → tab **Signing & Capabilities** → **Team**: chọn tên mình (Personal Team).
   Nếu báo trùng Bundle Identifier thì đổi `vn.caobang.police.loiban.ios` thành tên khác, ví dụ thêm tên mình vào cuối.

## Cài lên iPhone bằng dây

1. Cắm iPhone vào Mac, bấm **Tin cậy** trên iPhone.
2. Trên iPhone: Cài đặt → Quyền riêng tư & Bảo mật → **Chế độ nhà phát triển** → bật, máy sẽ khởi động lại.
3. Trong Xcode, chọn iPhone của mình ở thanh trên cùng, bấm nút **Run** (▶). Lần đầu mất vài phút vì app nặng khoảng 1,5 GB.
4. Lần đầu mở app, iPhone báo "nhà phát triển không được tin cậy": vào Cài đặt → Cài đặt chung → **Quản lý VPN & thiết bị** → chọn Apple ID của mình → **Tin cậy**.
5. Mở Lời Bản, cho phép dùng micro. Lần mở đầu các mô hình cần khoảng 10–20 giây để nạp.

## Cài thêm cho iPhone khác

Không cần làm lại phần Chuẩn bị. Với mỗi iPhone mới, dùng đúng máy Mac và Apple ID đã cài:

1. Cắm iPhone đó vào Mac, mở khoá máy, bấm **Tin cậy** máy tính này.
2. Trên iPhone đó: bật **Chế độ nhà phát triển** như bước 2 ở trên (máy khởi động lại, mở khoá rồi bấm **Bật**).
3. Trên Mac chạy:
   ```bash
   ./install.sh
   ```
   Script tự tìm mọi iPhone đang cắm dây, thêm máy vào Apple ID, dựng, ký và cài app. Cắm nhiều máy cùng lúc thì cài lần lượt từng máy. Nếu thiếu bước nào trên điện thoại, script nói rõ phải làm gì.
4. Trên iPhone đó: Cài đặt → Cài đặt chung → **Quản lý VPN & thiết bị** → chọn Apple ID của người cài → **Tin cậy**.

Không dùng script thì làm bằng tay ở bước 3: trong Xcode chọn iPhone đó ở thanh trên cùng rồi bấm **Run** (▶).

Mỗi iPhone có hạn 7 ngày riêng, kể từ lúc cài lên máy đó. Gia hạn: cắm dây và chạy lại `./install.sh`, không phải làm lại bước 1, 2, 4. iPhone của người khác không cần đăng nhập Apple ID của bạn; họ chỉ cần tin cậy nhà phát triển ở bước 4.

Tuỳ chọn của script:
- `TEAM=ABCDE12345 ./install.sh`: ký bằng Apple ID khác đã đăng nhập trong Xcode (mã Team 10 ký tự).
- `BUNDLE_ID=vn.ten-ban.loiban ./install.sh`: đổi mã app khi Xcode báo trùng.

## Lưu ý với tài khoản miễn phí

- App chỉ chạy được **7 ngày**. Hết hạn thì cắm dây và bấm Run lại, dữ liệu trong app vẫn giữ nguyên.
- Mỗi Apple ID miễn phí cài được tối đa 3 app tự ký cùng lúc trên một máy.
- Apple giới hạn số app và số máy mới mà một Apple ID miễn phí ký được mỗi tuần. Nếu Xcode báo đã vượt giới hạn, chờ vài ngày rồi thử lại, hoặc dùng Apple ID khác.
- Muốn cài cho nhiều máy, không bị hạn 7 ngày và không cần cắm dây, cần tài khoản Apple Developer trả phí (99 USD/năm) để phát hành qua TestFlight.

## Chạy thử trên máy ảo (cho người phát triển)

Bản llama.cpp tải sẵn chỉ có cho iPhone thật. Để chạy trên máy ảo iPhone, dựng llama.cpp từ mã nguồn (khoảng 15 phút):
```bash
./setup.sh ~/Downloads/LoiBan.apk --simulator
```
Trên máy ảo, mô hình dịch chạy bằng CPU nên chậm hơn máy thật.
