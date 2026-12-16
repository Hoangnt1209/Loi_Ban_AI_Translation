# Cookbook Xây Dựng Hệ Thống Edge AI Dịch Giọng Nói Đa Ngôn Ngữ Cho 54 Dân Tộc Việt Nam

Tài liệu kỹ thuật thực chiến đúc kết từ toàn bộ quá trình xây dựng **Lời Bản** — trợ lý phiên dịch giọng nói hai chiều **Tiếng Việt ⇄ Tiếng Mông** chạy **100% ngoại tuyến trên Android** (`Top 30 · Data for Life 2026`). Toàn bộ quy chuẩn, cấu hình và bẫy kỹ thuật trong Cookbook này được kiểm chứng bằng số đo thực tế và thiết kế để **nhân bản nhanh sang mọi ngôn ngữ dân tộc thiểu số Việt Nam** theo kiến trúc **Core nhẹ + Language Bundle tải theo nhu cầu**.

---

## Mục Lục
1. [Kiến Trúc Hệ Thống Đa Dân Tộc Theo Mô Hình Bundle](#1-kiến-trúc-hệ-thống-đa-dân-tộc-theo-mô-hình-bundle)
2. [Kỹ Thuật Dữ Liệu Ngôn Ngữ Ít Tài Nguyên & Kiểm Toán 0% Rò Rỉ](#2-kỹ-thuật-dữ-liệu-ngôn-ngữ-ít-tài-nguyên--kiểm-toán-0-rò-rỉ)
3. [Công Thức Huấn Luyện Streaming Edge ASR Gọn Nhẹ · ~26 MB INT8](#3-công-thức-huấn-luyện-streaming-edge-asr-gọn-nhẹ--26-mb-int8)
4. [Công Thức Dịch Máy Ngoại Tuyến & LoRA Bundle · Hy-MT3-1.8B](#4-công-thức-dịch-máy-ngoại-tuyến--lora-bundle--hy-mt3-18b)
5. [Công Thức Tổng Hợp Giọng Nói Tức Thì & Streaming TTS · Piper VITS](#5-công-thức-tổng-hợp-giọng-nói-tức-thì--streaming-tts--piper-vits)
6. [Chuẩn Kiểm Thử Đa Auditor & Cổng Duyệt Phát Hành · Go/No-Go](#6-chuẩn-kiểm-thử-đa-auditor--cổng-duyệt-phát-hành--gono-go)
7. [Vận Hành Huấn Luyện 0đ Điện Năng Trên Kaggle GPU T4 x2](#7-vận-hành-huấn-luyện-0đ-điện-năng-trên-kaggle-gpu-t4-x2)

---

## 1. Kiến Trúc Hệ Thống Đa Dân Tộc Theo Mô Hình Bundle

### 1.1. Tách 3 Lớp Để Không Phình Dung Lượng App
Nếu đóng gói độc lập từng dân tộc theo kiểu cũ (`1,21 GB LLM + 68 MB ASR + 60 MB TTS`), 53 ngôn ngữ dân tộc thiểu số sẽ phình lên tới **~70 GB**. Kiến trúc chuẩn cho ứng dụng đa dân tộc phải tách rõ **3 lớp độc lập**:

| Lớp đóng gói | Thành phần bên trong | Dung lượng đo thực tế | Cơ chế tải & cập nhật |
| :--- | :--- | :---: | :--- |
| **Lớp 1 · Base App** | UI Capacitor PWA · `sherpa-onnx` · `llama-server` · **ASR Việt INT8 `27,60 MB`** · **TTS Việt** | **`~65–80 MB`** | Phát hành trực tiếp trên Google Play / App Store · dưới ngưỡng `150 MB` |
| **Lớp 2 · Core NMT Backbone** | 1 mô hình nền **`Hy-MT3-1.8B Q5_K_M`** duy nhất dùng chung mọi ngôn ngữ | **`1,21 GB`** | Tải 1 lần duy nhất sau khi cài app · kiểm tra `SHA-256` · hỗ trợ tải tiếp khi rớt mạng |
| **Lớp 3 · Ethnic Language Bundle** | `Streaming Zipformer2-Small 23M INT8` `25,94 MB` + `Piper VITS` + `GGUF LoRA Adapter` + Sổ tay & Loa tuyên truyền | **`74,70 MB` ZIP · TTS FP32** · mục tiêu **`~45 MB`** với TTS nén | Đóng gói và kiểm chứng tự động `SHA-256` bằng [pack_language_bundle.py](file:///c:/Users/Admin/Documents/learn/voice_recognition/scripts/pack_language_bundle.py) · tải hoặc gỡ độc lập theo dân tộc |

### 1.2. Cấu Trúc Chuẩn Của Một Language Bundle (`manifest.json`)
Mỗi gói ngôn ngữ lưu trên CDN / Play Asset Delivery là 1 tệp nén có kiểm chứng toàn vẹn `SHA-256` trước khi giải nén vào `filesDir/bundles/<lang_code>/`:

```json
{
  "bundle_id": "hmn_vn_caobang",
  "display_name": "Tiếng Mông · Chuẩn Việt Nam",
  "language_family": "hmong_mien",
  "version": "1.0.0",
  "min_core_version": "1.0.0",
  "artifacts": {
    "asr_encoder": { "path": "asr/encoder.int8.onnx", "sha256": "...", "bytes": 21500000 },
    "asr_decoder": { "path": "asr/decoder.int8.onnx", "sha256": "...", "bytes": 430000 },
    "asr_joiner":  { "path": "asr/joiner.int8.onnx",  "sha256": "...", "bytes": 150000 },
    "asr_tokens":  { "path": "asr/tokens.txt",        "sha256": "...", "bytes": 4200 },
    "nmt_lora":    { "path": "nmt/adapter.gguf",      "sha256": "...", "bytes": 20000000 },
    "tts_model":   { "path": "tts/voice.onnx",        "sha256": "...", "bytes": 20000000 },
    "tts_tokens":  { "path": "tts/tokens.txt",        "sha256": "...", "bytes": 2000 },
    "phrasebook":  { "path": "content/phrases.json",  "sha256": "...", "bytes": 120000 }
  }
}
```

### 1.3. Lộ Trình Mở Rộng 54 Dân Tộc Theo 5 Ngữ Hệ (Thực Chiến)
54 dân tộc Việt Nam thuộc **5 ngữ hệ** (Nam Á · Thái–Kađai · H'Mông–Miền · Nam Đảo · Hán–Tạng). Không nên dàn trải 54 ngôn ngữ ngay từ ngày đầu mà triển khai theo **3 đợt**:

1. **Đợt 1 · Top 8 Ngôn Ngữ Chủ Lực (phủ >75% đồng bào dân tộc thiểu số, đã có phát thanh VOV4 / VTV5)**:
   - **Mông** (đã hoàn thiện làm mẫu chuẩn) · **Tày–Nùng** · **Thái** · **Mường** · **Khmer** · **Ê Đê** · **Gia Rai** · **Dao**.
   - Tái sử dụng 100% pipeline crawl phát thanh + căn gióng tự động `MMS-300M` + kiểm toán dữ liệu.
2. **Đợt 2 · Nhóm Ngôn Ngữ Chung Ngữ Hệ (10–15 ngôn ngữ tiếp theo)**:
   - Dùng **Acoustic Encoder chia sẻ theo ngữ hệ** (ví dụ nhóm Thái–Tày–Nùng–Giáy–Lào, nhóm Ê Đê–Gia Rai–Chăm–Ra Glai, nhóm Ba Na–Xơ Đăng–Hrê–Cơ Tu) để ngôn ngữ chỉ có 5–10 giờ audio vẫn đạt WER thấp.
3. **Đợt 3 · Nhóm Rất Ít Dữ Liệu (`< 5.000` người nói, chưa có chữ viết phổ thông)**:
   - Tập trung thu âm cộng đồng theo bộ **500 câu nghiệp vụ lõi** (y tế · hành chính · khẩn cấp · đời sống), ưu tiên **chế độ Sổ tay giọng nói + Retrieval / Speech-to-Speech** thay vì ép sinh văn bản tự do.

---

## 2. Kỹ Thuật Dữ Liệu Ngôn Ngữ Ít Tài Nguyên & Kiểm Toán 0% Rò Rỉ

### 2.1. Quy Trình 4 Tầng Tạo Kho Dữ Liệu Sạch
1. **Thu thập đa nguồn**: Phát thanh chính thống (`VOV4`, `VTV5`, đài tỉnh) lấy văn bản chuẩn + truyền hình địa phương / phỏng vấn thực địa lấy giọng đời thường tự nhiên.
2. **Căn gióng tự động có ngưỡng chặt**: Dùng `MMS-300M` forced alignment cắt câu ngắn `2–12 giây`, chỉ nhận đoạn có điểm khớp **`score >= 0,88`**, loại bỏ nhạc nền, tiếng quảng cáo và đoạn đọc chồng.
3. **Khai thác giọng đời thường bằng Xác Thực 3 Tầng (Triple-Verification)**:
   - Với audio thực địa không có phụ đề chuẩn (như clip phỏng vấn/hội thoại trên YouTube): chạy `ASR` → dịch bằng `NMT` sang tiếng Việt → đối chiếu ngữ nghĩa với bản dịch tiếng Việt gốc của người bản địa. Chỉ giữ các clip khớp ngữ nghĩa thật sự (`0%` nhiễu lệch câu).
4. **Nguyên Tắc Vàng "1 Lõi Quốc Gia — Đầu Vào Đa Phương Ngữ, Đầu Ra Thống Nhất"**:
   - **Đầu ra thống nhất 1 chuẩn quốc gia** (`ASR → NMT Việt→Dân tộc → TTS`) để mô hình 1,8B không bị phân mảnh trọng số và `Piper VITS` phát âm chuẩn 1:1 theo chữ viết chính thống.
   - **Đầu vào đa phương ngữ & đa hệ chữ**: ở chiều `Dân tộc → Việt`, gộp giọng thực địa xuyên vùng miền (ví dụ đã mở rộng thành công **`+6,85 giờ` âm thanh sạch · `0%` rò rỉ** gồm `1.139` clip Mông Trắng công khai và `2.814` clip hội thoại/phát thanh địa phương qua **10 tỉnh** bằng lọc đồng thuận 2 kiến trúc `WER_AB <= 0,08`) cùng dữ liệu chữ cộng đồng đặt `completion_only_loss=True` để hệ chữ phụ không bao giờ rò sang đầu ra.

### 2.2. Nguyên Tắc Cứng Về Kiểm Toán Dữ Liệu (BẮT BUỘC)
- **Giao thức 2 Agent độc lập**: Không bao giờ tin script tự tạo dữ liệu tự kiểm toán chính mình. Mọi tập train mới phải qua một **Auditor độc lập** kiểm tra rò rỉ (`exact`, `containment`, `5-gram`, `Jaccard >= 0,80` VÀ **quy đổi ngược hệ chữ phụ về hệ chữ chuẩn** trước khi so leak) + soi ngẫu nhiên tối thiểu `60` mẫu thực tế.
- **Cấm tổng hợp từ vựng đoán mò (False-Friend Guard)**: Trước khi dùng bất kỳ từ nội dung nào của ngôn ngữ dân tộc trong dữ liệu bổ sung, **bắt buộc tra đối chiếu song song (concordance)** trong kho phát thanh chính thống để tránh nhầm từ đồng âm/giả nghĩa.
- **Bảo toàn số liệu 100%**: Chuẩn hóa dấu chấm ngăn cách hàng nghìn trước khi so sánh tập chữ số giữa nguồn và đích; loại bỏ ngay mọi cặp lệch dù chỉ 1 chữ số (CCCD · số điện thoại · tiền tệ · ngày tháng).

---

## 3. Công Thức Huấn Luyện Streaming Edge ASR Gọn Nhẹ · ~26 MB INT8

### 3.1. Vì Sao Chọn `Streaming Zipformer2-Small 23M` Thay Vì Bản Large 68 MB
So sánh đo trực tiếp trên cùng bài toán nhận dạng giọng nói offline di động:
- **Họ kiến trúc**: `Streaming Zipformer2 Transducer` (`sherpa-onnx`, chunk `320 ms`) nhanh hơn `Whisper` / `MMS-300M` / `Wav2Vec2` từ **8–20×** trên CPU Android và **không bị ảo giác lặp chữ** trên khoảng lặng.
- **Cỡ kiến trúc tối ưu cho Bundle**: Dùng cấu hình **Small 12 tầng** (`num_encoder_layers = 2,2,2,2,2,2`, `encoder_dim = 192,256,256,256,256,256`, `feedforward_dim = 512,768,768,768,768,768`, **`23,3M` tham số**) thay vì Large 16 tầng (`65,5M` tham số):
  - Dung lượng `encoder.int8.onnx` giảm từ **`67,2 MB`** xuống còn **`~20–23 MB`** (**nhẹ gấp ~3×**).
  - Giảm mạnh băng thông RAM và tránh tranh chấp L2/L3 cache với `llama-server` đang chạy song song trên điện thoại.

### 3.2. Công Thức Transfer Learning Từ 6.000 Giờ Tiếng Việt Sang Mọi Dân Tộc
Phát hiện kỹ thuật cốt lõi giúp mở rộng nhanh sang 54 dân tộc:
- Checkpoint công khai **`hynt/Zipformer-30M-RNNT-Streaming-6000h`** (huấn luyện trên 6.000 giờ tiếng Việt đa vùng miền, micro điện thoại, tiếng ồn ngoài trời) có đúng kiến trúc 12 tầng trên.
- Khi chuyển `jit_script_chunk_16_left_128.pt` sang định dạng `icefall` (chuẩn hóa tiền tố `encoder.encoder.` → `encoder.`), **`632/639` tensor encoder · conv · attention · joiner khớp 100% chính xác**, chỉ cần khởi tạo lại `7` tensor đầu từ vựng theo BPE-300 của ngôn ngữ dân tộc đích (và giữ nguyên hàng `<blk>` số 0!).
- Nhờ kế thừa đặc trưng âm học thanh điệu & khử nhiễu micro điện thoại từ 6.000 giờ tiếng Việt, ngôn ngữ dân tộc ít dữ liệu hội tụ nhanh và bắt giọng đời thường tốt hơn hẳn train từ đầu.

### 3.3. Tăng Cường Dữ Liệu Thực Địa & Quy Tắc Giải Mã Di Động
- **Bổ sung câu mở đầu ngắn (`1–4` từ)**: Kho phát thanh thường thiếu câu giao tiếp ngắn (`<= 4` từ chiếm `< 1%`). Luôn bổ sung `1.000+` clip hội thoại ngắn đa cao độ + khoảng lặng đầu ngắn để tránh trượt chữ ở 1–2 từ đầu.
- **Tăng cường môi trường thực địa**: `MUSAN SNR [-2, 15] dB` + mô phỏng micro điện thoại `8 kHz` + âm lượng nhỏ `-28 dB` + vang phòng `RT60 ~ 0,65s` (bọc trong `torch.amp.autocast("cuda", enabled=False)` và `clamp(min=1e-7)` để tránh NaN FP16) + biến đổi tốc độ & VTLN.
- **Giải mã sạch trên Android**:
  - **Không dùng RNN-LM rời · Không dùng file hotword**: giải mã thuần với `blank_penalty = 0,0` cho **`0/10` ảo giác khoảng lặng** và tốc độ nhanh nhất.
  - **Số luồng ONNX tối ưu (`num_threads = 1–2`)**: Trên chunk streaming nhỏ `160 ms`, đặt `num_threads = 4` gây chậm hơn **~25–30%** do chi phí đồng bộ luồng và tranh nhân CPU với `llama-server`.
  - **Streaming thật ngay lúc nói**: Nối `beginLiveAsr → feedLiveAsrPcm → finishLiveAsr` trực tiếp từ luồng thu âm WebView để chữ hiện theo thời gian thực và chốt câu trong **`~40–60 ms`** sau khi ngừng nói (chỉ fallback giải mã WAV toàn phần khi kết quả rỗng hoặc quá ngắn).

### 3.4. Bảng Đối Đầu Thực Tế · Phòng Thu VOV4 vs Giọng Người Dân Thật

> **Minh bạch nguồn đo**: Tốc độ `RTF` và `chunk ms` trong bảng dưới được đo trên **CPU máy tính để bàn** (không phải CPU điện thoại ARM — dùng để so sánh tỷ lệ chênh lệch giữa hai mô hình). `Clean113` (`CaoBang76` + `Market37`) là **phát thanh viên VOV4 đọc tin trong phòng thu**, còn `Opening12` là **giọng tổng hợp Piper VITS** — tuyệt đối không được lấy điểm phòng thu để suy ra hiệu năng trên người dân nói ngoài đời.

Kết quả đo chuẩn trên cả nhóm phòng thu lẫn nhóm **giọng người dân thật ngoài phòng thu VOV4** (`0` hotword · `blank_penalty = 0,0`):

| Nhóm đánh giá & nguồn giọng | `Streaming Zipformer2-Large` · `67,79 MB` | `Streaming Zipformer2-Small 23M` · `25,94 MB` (Full `153h` · Kaggle 10 ep) | Nhận định trung thực |
| :--- | :---: | :---: | :--- |
| **Tốc độ PC CPU · `1T` RTF / chunk avg** | `0,0299` · `8,68 ms` | **`0,0245` · `7,12 ms`** | Bản Small **nhẹ hơn `2,61×`** · **nhanh hơn `22%`** |
| **Tốc độ PC CPU · `4T` RTF / chunk avg** | `0,0388` · `11,22 ms` | **`0,0200` · `5,77 ms`** | Bản Small **nhanh hơn `94%`** · nhanh hơn cả ASR Việt |
| **Phòng thu VOV4 · `Clean113` WER / CER** | **`8,28%` / `6,03%`** | `12,30%` / `8,46%` *(giảm `-6,27%` so với bản 28h!)* | Tiềm cận sát bản Large dù nhỏ hơn `2,61×` |
| **Phát thanh tỉnh · `BaoSonLa 28` WER / CER** | **`18,23%` / `14,35%`** | `22,74%` / `15,61%` *(giảm `-8,13%` so với bản 28h!)* | CER chỉ còn cách bản Large `1,26%` |
| **Nhiễu nặng · `Heavy-Reverb RT60=0,65s` WER** | `27,08%` | **`27,03%`** | **Chính thức vượt bản Large!** |
| **Micro điện thoại · `Phone-Mic` / `Quiet -28dB`** | **`10,99%` / `8,28%`** | `14,50%` / `11,79%` *(giảm `~6,2%` so với bản 28h!)* | Cải thiện mạnh trên âm nhỏ & băng thông 8 kHz |
| **Tổng hợp VITS · `Opening12` WER** | `14,89%` | **`0,00%`** | **Tuyệt đối 12/12 câu chào ngắn!** |
| **Khoảng lặng · `Silence10` ảo giác** | `1 / 10` | **`0 / 10`** | **Tuyệt đối sạch** |
| **Giọng thật ngoài hệ · `PakornHmongDaw50` WER** | `64,23%` | **`43,07%`** | **Bản Small vượt trội `-21,16%` WER** trên giọng Mông Trắng thật |
| **Giọng đời thường · `ThaiKami80` Rỗng** | `0 / 80` · `5,44` từ/câu | **`0 / 80` · `5,42` từ/câu** | Không rớt câu trên hội thoại đời thường |
| **Thực địa Cao Bằng · `ban-thu` rỗng (`71` wav)** | `3 / 71` rỗng | `3 / 71` rỗng · `12,61` từ/câu | Người dân Cao Bằng tự diễn đạt theo tiếng địa phương nên không chấm cứng nguyên văn Mông Hoa |

### 3.5. Công Thức 4 Đòn Bẩy Low-Resource Đưa `Small 23M` Tiệm Cận `Zipformer Việt`
Để thu hẹp khoảng cách giữa một ngôn ngữ ít tài nguyên với mô hình `Zipformer Việt 6.000 giờ`, không thể chỉ lặp lại tập phát thanh phòng thu mà bắt buộc kết hợp đủ **4 đòn bẩy**:
1. **Huấn luyện toàn kho `Full-Corpus` trên Kaggle (`120h+` chuẩn + đa phương ngữ)**: Nén `FLAC` toàn bộ dữ liệu phát thanh và địa phương (chỉ ~`5–8 GB`, nhỏ hơn nhiều giới hạn `100 GB` của Private Dataset Kaggle) để bản `Small 23M` đạt cùng độ chính xác phòng thu như bản Large nhưng vẫn giữ kích thước `~26 MB`.
2. **Noisy Student Self-Training trên `50–100 giờ` giọng đời thường không cần phụ đề**: Crawl vlog bản làng, phỏng vấn bà con, phiên chợ vùng cao → dùng **đồng thuận đa Teacher** (`Large + Small`) lọc câu khớp cao (`WER_AB <= 0,12`, `0%` rò rỉ kiểm thử) → cho `Small 23M` học lại dưới nhiễu micro điện thoại & tiếng ồn thật.
3. **Nhân ảo đa dạng người nói (`Speaker & Acoustic Augmentation`)**: Kết hợp `Speed Perturb (0,9 · 1,0 · 1,1)` + `VTLP` biến đổi đặc trưng thanh quản + mô phỏng dải tần micro điện thoại `8 kHz` + vang phòng `RT60 ~ 0,65s` + đệm khoảng lặng ngắn đầu câu cho lời chào `1–3` từ.
4. **Cặp đôi `Small 23M ASR` + `NMT Chống Nhiễu ASR`**: Huấn luyện `Hy-MT3-1.8B` chịu lỗi lệch 1 ký tự thanh điệu của chính `Small 23M` để bản dịch tiếng Việt đầu ra đạt độ chính xác thực dụng cao nhất.

### 3.6. Tối Ưu ASR Tiếng Việt Trong Base App Sang True Streaming INT8
- **Kết quả đo thực tế**: Giảm dung lượng `zipformer_vi` từ **`48,46 MB` FP16** xuống **`27,60 MB` INT8** (**tiết kiệm `43%` dung lượng Base App**), đồng thời tăng tốc suy luận **`+42–46%`** đạt **`2T RTF = 0,0209`** và giữ nguyên **100% kết quả phiên âm tiếng Việt giống hệt bản FP16**.
- **Bẫy kỹ thuật bắt buộc tránh**: Không chạy `onnxruntime.quantization.quantize_dynamic` trực tiếp trên tệp `encoder.onnx` FP16 (sẽ báo lỗi kiểu `tensor(float16)` trong nút `DynamicQuantizeLinear`). Luôn xuất lại đồ thị Streaming ONNX Float32 từ checkpoint gốc `pretrained_vi6000h_small.pt` rồi mới lượng tử hóa sang `INT8`.

---

## 4. Công Thức Dịch Máy Ngoại Tuyến & LoRA Bundle · Hy-MT3-1.8B

### 4.1. Huấn Luyện Sạch & Chịu Lỗi ASR Thực Địa
- **Mô hình nền khuyến nghị**: **`Hy-MT3-1.8B`** (hoặc dòng `HY-MT 1.8B`) — vượt trội hoàn toàn các mô hình đa năng cùng cỡ (`Qwen2.5-3B`, `Sailor2-1B`) trên bài toán dịch ngôn ngữ ít tài nguyên.
- **Quy trình huấn luyện chuẩn**: `CPT sạch → Full SFT (completion_only_loss=True) → Same-Basin Weight Soup` (trộn trọng số FP32 từ các mô hình cùng gốc CPT). Tránh DPO/CPO batch nhỏ dễ làm hỏng cấu trúc ngôn ngữ.
- **Bổ sung áo giáp chống lỗi ASR xuyên phương ngữ**:
  - Như thực nghiệm xuyên phương ngữ (`Mông Hoa` vs `Mông Trắng Lào/Cao Bằng`), ASR thường lệch đúng **1 ký tự thanh điệu cuối từ** hoặc mất toàn bộ dấu câu.
  - Luôn huấn luyện chiều `Dân tộc → Việt` thêm dữ liệu không dấu câu (phục hồi `. ?` tự nhiên) và các cặp mô phỏng lệch 1 thanh điệu ASR để nghĩa tiếng Việt vẫn giữ nguyên chính xác.
- **Mở rộng 54 dân tộc bằng `GGUF LoRA`**:
  - Giữ cố định 1 tệp `Hy-MT3-1.8B Q5_K_M` (`1,21 GB`) làm Core.
  - Huấn luyện LoRA rank `r = 16–32` cho từng ngôn ngữ dân tộc rồi xuất sang định dạng `GGUF LoRA` (`~15–25 MB`) bằng `convert_lora_to_gguf.py` của `llama.cpp` để nạp nóng theo Bundle đang chọn.

### 4.2. Lượng Tử Hóa & Tối Ưu Tốc Độ Trên Android
- **Định dạng vàng**: **`imatrix Q5_K_M`** — giữ gần nguyên độ chính xác của BF16 (chênh `< 0,2 chrF++`) nhưng chạy nhanh và gọn hơn `Q8_0`.
- **Bẫy chết người khi tạo imatrix**: Bắt buộc hiệu chuẩn `imatrix` bằng **đúng mẫu chat template thực tế của mô hình** (dùng văn bản thô sẽ làm tụt `7–8 chrF++` trên câu nghiệp vụ!).
- **Ép chuẩn EOS token sau khi lượng tử hóa**: Luôn chạy `gguf_set_metadata.py <out.gguf> tokenizer.ggml.eos_token_id 120020 --force` để tránh sinh vô tận.
- **Tối ưu CPU di động**:
  - Đóng gói file `.gguf` trong APK ở chế độ **`STORED` (không nén)** để nạp thẳng bằng `mmap` không tốn RAM copy.
  - Tự nhận diện CPU: dùng `6` nhân (`--cpu-mask 0xfc`) trên SoC toàn nhân lớn và `4` nhân (`0xf0`) trên SoC big.LITTLE truyền thống, luôn chừa 2 nhân rảnh cho ASR/TTS & WebView.
  - Chặn xung đột DOM: gom cập nhật giao diện khi stream token vào `requestAnimationFrame` để trình duyệt không cướp CPU của `llama-server`.

---

## 5. Công Thức Tổng Hợp Giọng Nói Tức Thì & Streaming TTS · Piper VITS

### 5.1. Quy Tắc Bắt Buộc Cho Ngôn Ngữ Có Dấu Thanh
- **Kiến trúc**: **`Piper VITS`** `22,05 kHz` (`sherpa-onnx`, không phụ thuộc eSpeak, `RTF ~ 0,023` — tổng hợp 5 giây thoại trong `~115 ms`!).
- **Bẫy Unicode NFD (CỰC KỲ QUAN TRỌNG)**: Với tiếng Việt và các ngôn ngữ dân tộc dùng chữ Quốc ngữ / Latinh có dấu thanh (Mông, Tày, Thái, Ê Đê, Ba Na...), **bắt buộc chuẩn hóa chuỗi đầu vào sang Unicode `NFD` + chữ thường** trước khi đưa vào `Piper VITS`. Truyền chuỗi `NFC` sẽ làm rơi toàn bộ nguyên âm có dấu phụ và tăng gấp đôi tỷ lệ lỗi phát âm (`CER 13% → 35%`).
- **Fine-tune an toàn**: Khi tinh chỉnh thêm giọng mới hoặc đánh bóng từ checkpoint tốt, chỉ dùng micro-LR (`2e-5`) và giữ nguyên cắt khoảng lặng gốc, kết hợp trộn trọng số (checkpoint soup) với `noiseScale = 0,50`, `noiseScaleW = 0,65`.

### 5.2. Streaming TTS Không Khựng Giữa Câu
- **Không chờ LLM dịch xong toàn bộ đoạn văn mới đọc**: Kết nối trực tiếp luồng SSE token từ `llama-server` vào hàng đợi `StreamingSpeechQueue`.
- **Tách mệnh đề thông minh**: Chỉ ngắt câu tại dấu kết câu `. ? !`, dấu phẩy sau `>= 6–7` từ, hoặc ranh giới mệnh đề tự nhiên khi câu dài không dấu (`>= 15` từ) — **tuyệt đối không cắt cứng 5–6 từ** kẻo chặt ngang tên riêng và tạo tiếng khựng/thở.
- **Tổng hợp trước (Pre-Synth) & Warm-up**:
  - Warm-up 1 từ ngắn ngay sau `init()` để xóa độ trễ cold-start lượt đầu (`305 ms → 115 ms`).
  - Trong khi `AudioTrack` đang phát mệnh đề `N`, luồng nền tổng hợp sẵn mệnh đề `N+1` vào bộ đệm xoay vòng (`ConcurrentLinkedQueue`, tối đa 8 mục) → chuyển tiếp mượt gần như `0 ms`.
- **Chuẩn hóa số & viết tắt (`Verbalizer`)**: Biên dịch sẵn toàn bộ `Pattern` regex tĩnh (`static final`) để đọc tự nhiên số điện thoại theo nhóm `4-3-3`, CCCD `3-3-3-3`, biển số xe, tiền tệ (`VNĐ` → `đồng`) và từ viết tắt (`VNeID`, `OTP`, `QR`).

---

## 6. Chuẩn Kiểm Thử Đa Auditor & Cổng Duyệt Phát Hành · Go/No-Go

Mọi Bundle ngôn ngữ mới trước khi phát hành ra hiện trường phải vượt qua **đủ 4 cổng kiểm định tự động**:

### Cổng 1 · Kiểm Toán Dữ Liệu (`0%` Rò Rỉ)
- `0` mẫu trùng / chồng lấn với toàn bộ các tập đánh giá (cả sau khi quy đổi giữa các hệ chữ).
- `0` ký tự ngoại lai (CJK, Thái, Lào, tiếng Anh lạc chỗ), `0` lỗi lặp chữ `3×`, `100%` khớp chữ số.

### Cổng 2 · Bộ Benchmark Edge ASR (10 Hạng Mục)
Chạy qua [eval_edge_asr_benchmark.py](file:///c:/Users/Admin/Documents/learn/voice_recognition/evaluation/eval_edge_asr_benchmark.py):
- **Gọn & nhanh**: Bundle ASR INT8 `<= 25 MB` · `RTF <= 0,05` (`1–2` luồng) · `p95 chunk <= 15 ms`.
- **Chính xác & sạch**: `Clean WER <= 10%` · `Phone-Mic WER <= 15%` · `Silence/WhiteNoise = 0/10` ảo giác · `Empty rate = 0%` trên lời nói thật.
- **Xuyên phương ngữ**: Có ít nhất 1 tập test ngoài hệ sinh thái train (như `PakornHmongDaw50`) đo cả `WER` lẫn `CER`.

### Cổng 3 · Bộ Benchmark Dịch Máy Đa Auditor (0% Thiên Vị)
- Đánh giá trên tập chuẩn nhiều miền (tin tức · hành chính · đời sống · hội thoại nhiều lượt) **CỘNG THÊM** tối thiểu **2 bộ stress-test mù do 2 Auditor độc lập thiết kế** (như `Adversarial80` và `Auditor2_60`).
- Tiêu chí bắt buộc: **`100%` bảo toàn chữ số** · **`0` rò rỉ hệ chữ phụ ở chiều đích** · **`0` ký tự ngoại lai** · giữ ổn định điểm trung bình trên toàn bộ các bộ kiểm thử.

### Cổng 4 · Kiểm Định Tích Hợp Android & E2E Giọng Thật
- Đo **E2E Speech → ASR → NMT** trên clip giọng người bản địa thật (không chỉ đo riêng từng mô hình).
- Vượt qua toàn bộ unit test JS + Gradle `testDebugUnitTest assembleDebug`.
- Kiểm định nhị phân APK/Bundle: `MD5/SHA-256` khớp 100% · tệp GGUF lưu dạng `STORED` · `EOS` metadata đúng · `0` tệp hotword/LM thừa.

---

## 7. Vận Hành Huấn Luyện 0đ Điện Năng Trên Kaggle GPU T4 x2

Để mở rộng sang nhiều dân tộc mà không đốt tiền điện trên GPU máy nhà (`RTX 5070 Ti`), chia rõ tải tính toán theo nguyên tắc **Cloud miễn phí train nặng · Máy nhà chỉ kiểm thử & đóng gói**:

| Tác vụ | Chạy ở đâu | Lý do & quy cách |
| :--- | :---: | :--- |
| **Train NMT LoRA Bundle · `~20 MB` GGUF** | **Kaggle `GPU T4 x2`** | Dataset chỉ `5–20 MB`, 1 dân tộc train + xuất `GGUF LoRA` trong ~30–60 phút miễn phí ([train_nmt_lora_kaggle.py](file:///c:/Users/Admin/Documents/learn/voice_recognition/kaggle_workers/nmt_lora_kaggle/train_nmt_lora_kaggle.py)) |
| **Train ASR `Zipformer2-Small 23M` nhiều epoch** | **Kaggle `GPU T4 x2`** | Nén audio `FLAC` (`~2 GB`) vào Private Dataset, sao chép song song 16 luồng sang `/kaggle/tmp`, xuất thẳng checkpoint + ONNX INT8 ([train_asr_small23m_kaggle.py](file:///c:/Users/Admin/Documents/learn/voice_recognition/kaggle_workers/asr_small23m_kaggle/train_asr_small23m_kaggle.py)) |
| **Train TTS `Piper VITS` giọng dân tộc** | **Kaggle `GPU T4 x2`** | Audio `100–500 MB`, chạy hàng trăm epoch xuyên đêm không tốn điện máy nhà |
| **Crawl dữ liệu · Benchmark 10 bộ · Đóng gói Bundle** | **Máy nhà · 1–5 phút** | Nhanh, tương tác trực tiếp với điện thoại qua `adb` |

### 7.1. Công Thức Thực Chiến Vượt Lỗi Môi Trường Kaggle `Python 3.13 + PyTorch 2.11`
Đã kiểm chứng thực tế qua 6 epoch liên tục trên Kaggle `GPU T4 x2` (`val_loss 0,365 → 0,168` · `0 NaN`):
1. **Không cài wheel `k2` biên dịch sẵn**: `PyTorch 2.11+cu130` trên `Python 3.13` chưa có wheel `k2` tương thích. Dùng **pure-PyTorch `k2` shim + `kaldialign` fallback** và vá `icefall/model.py` gọi trực tiếp `torchaudio.functional.rnnt_loss`.
2. **Vá tương thích `Lhotse 2.0`**: Vá `"sampler": None` trong `icefall/checkpoint.py` để tránh lỗi `DynamicBucketingSampler.state_dict()` khi lưu checkpoint cuối epoch 1.
3. **Chống nghẽn I/O trên GCS FUSE `/kaggle/input`**: Đọc trực tiếp hàng chục nghìn tệp âm thanh từ `/kaggle/input` mất tới ~54 phút. Sao chép song song **16 luồng (`ThreadPoolExecutor`)** vào SSD NVMe `/kaggle/tmp` rút xuống chỉ còn **~5 phút**, và nhớ xử lý việc Kaggle tự động giải nén tệp `.tar`.
4. **Cài đủ gói phụ thuộc ngay bước đầu (`t = 15s`)**: `sentencepiece`, `lhotse`, `onnx`, `onnxruntime`, `onnxscript`, `soundfile`, `pypinyin`, `tensorboard`, `typeguard`, `dill`, `num2words`; luôn chạy kiểm tra pre-flight import ở giây thứ 15 trước khi trích xuất đặc trưng fbank.
5. **Xuất ONNX an toàn không cần `onnxmltools`**: Truyền `--fp16 False` khi gọi `export-onnx-streaming.py`, chỉ xuất Float32 rồi lượng tử hóa `INT8` bằng `onnxruntime`.
6. **Tiết kiệm tài nguyên khi theo dõi job**: Kaggle đã ngừng `P100`, mặc định dùng `GPU T4 x2` (hàng chờ ~4–6 phút khi gắn dataset lớn). Chỉ kiểm tra trạng thái mỗi **3–4 phút** khi `QUEUED` và **20–30 phút** khi `RUNNING`.

### 7.2. Lệnh Vận Hành Tự Động Qua Kaggle CLI
```powershell
# 1. Đẩy gói dữ liệu sạch lên Private Dataset (giới hạn tới 100 GB/dataset)
kaggle datasets create -p <thu_muc_pack> -r tar

# 2. Đẩy job chạy nền 100% tự động trên GPU Kaggle (tối đa 12h/phiên · 30h/tuần miễn phí)
kaggle kernels push -p kaggle_workers\asr_small23m_kaggle
kaggle kernels push -p kaggle_workers\nmt_lora_kaggle

# 3. Theo dõi trạng thái & kéo thẳng model (.onnx / .gguf) về máy
kaggle kernels status hoangnt1209/loiban-asr-small23m-multidialect
kaggle kernels output hoangnt1209/loiban-asr-small23m-multidialect -p hmong_zipformer_vn\kaggle_out_small23m
```

