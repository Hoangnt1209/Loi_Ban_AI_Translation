# Lời Bản

Lời Bản hỗ trợ giao tiếp ngoại tuyến Việt–Mông trong sinh hoạt, tiếp dân và công việc ở xã Nguyễn Huệ, Cao Bằng.

## Mô hình ngoại tuyến

- **ASR** dùng Zipformer. Gói thẩm định Mông dùng Zipformer V2 INT8. Giữ âm thanh và bản chép lời từ người nói mới để đánh giá riêng theo người.
- **Dịch** dùng **Sailor2-1B** đã tinh chỉnh Việt–Mông. Cấu hình ưu tiên `hmong-sailor2-1b-attention-merge-q8_0.gguf`. Ứng dụng còn có từ điển, mẫu dịch ngoại tuyến và bước kiểm tra số lượng, địa danh, phủ định trước khi phát lời dịch.
- **Đọc thành tiếng** ưu tiên bản thu khớp với câu đang hiển thị. Khi phải dùng giọng tổng hợp tiếng Việt, cách đọc bồi dùng ký hiệu thanh của Chữ Mông Việt Nam và chỉ mang tính gần đúng.

Gói Android dùng Sailor2 với `-PbundleSailorModel -PsailorCheckpoint=attention-merge` và mặc định kèm Zipformer V2 INT8. Giữ các tệp GGUF, ONNX và BPE tương ứng ở thư mục mô hình cục bộ. Để chạy đối chứng Zipformer V1, dùng `-PbundleZipformerV2=false`.

Khi thử trên máy ảo Android x86_64, thêm `-PsailorEmulatorJniDir=<thư-mục-jni>` vào lệnh build debug. Thư mục này chứa `x86_64/libllama-server.so` được biên dịch cho Android. Kiểm tra nhật ký có `Sailor2 /health confirmed ready` trước khi đánh giá câu cần mô hình dịch.

## Hệ chữ và nguồn dữ liệu

Giao diện, bảng thanh điệu, kịch bản thu âm và đích dịch dùng **Chữ Mông Việt Nam**. Hệ chữ ghi tám thanh, gồm các ký hiệu cuối âm tiết `k l r s v x z` và thanh không. Từ điển vẫn nhận một số đầu vào RPA có đối chiếu để dịch sang tiếng Việt. Những mục đó chỉ phục vụ nhận đầu vào và tra cứu. [Chương trình tiếng Mông của Bộ GD&ĐT](https://moet.gov.vn/content/vanban/Lists/VBPQ/Attachments/1372/CT%20Tieng%20Mong.pdf) · [Báo cáo mô hình Sailor2](https://arxiv.org/abs/2502.12982)

Pakorn là nguồn âm thanh song song Mông–Thái. Manifest đầu vào ASR hiện có 1.657 mục Pakorn, tổng cộng 4,57 giờ. Chuyển bản chép lời sang Chữ Mông Việt Nam bằng quy tắc chỉ đổi cách ghi chữ. Nguồn đó cần nhãn xuất xứ riêng khi so sánh với giọng Cao Bằng. Phương ngữ của người thu được ghi theo cách họ tự gọi nếu họ muốn cung cấp. Mục chưa biết được để trống. [Bộ dữ liệu Pakorn](https://huggingface.co/datasets/Pakorn2112/hmong-dataset-audio-v1)

Kết quả trên VOV4 và các câu kiểm thử có sẵn mô tả các mẫu đã đo. Độ chính xác nhận dạng giọng hội thoại ở Cao Bằng vẫn cần đo bằng bản thu thực địa đã duyệt. Bài tuyên truyền hướng đến cộng đồng cần bản Mông do người Mông duyệt và bản thu đọc đúng văn bản đó.

## Web thu âm

Mã nguồn web nằm ở `hmong_recording_kit/remote`. Người thu dùng mã hồ sơ riêng, có thể sửa chữ Mông, nghe lại trước khi gửi và thu tiếp đợt mới. Mã truy cập, hồ sơ, bản thu, kho dữ liệu và trọng số mô hình được quản lý bên ngoài Git.
