# 🔊 VITS Piper TTS — Tổng Hợp Giọng Nói Tiếng Mông Việt Nam (22.05 kHz)

Mô hình tổng hợp tiếng nói (**Text-to-Speech**) cho tiếng Mông theo hệ âm vị Chữ Mông Việt Nam (MVN), hỗ trợ đa người nói (2 giọng nam: **Pakorn** & **Phát thanh viên VOV4**) ở tần số lấy mẫu `22,050 Hz`.

---

## 1. Kiến Trúc & Thiết Lập Huấn Luyện

- **Kiến trúc**: VITS (Variational Autoencoder + Multi-Period/Multi-Scale Discriminator + Monotonic Alignment Search)
- **Pretrained gốc**: `base_multispeaker_medium.ckpt` (`epoch=545-step=1511328.ckpt`, VCTK 22.05 kHz Medium)
- **Tập dữ liệu**: `1,928` cặp âm thanh – văn bản (`dataset/metadata.csv`), trong đó có `949` mẫu giọng phát thanh viên VOV4 Đài Tiếng nói Việt Nam (`dataset_vov4_pure/metadata.csv`) và giọng nam Pakorn.
- **Siêu tham số**: `batch_size=16`, `precision=16`, `c_kl=1.0`, `c_mel=45`, `betas=(0.8, 0.99)`, huấn luyện trên GPU `RTX 5070 Ti` qua WSL2.

---

## 2. Tiến Trình Hội Tụ Huấn Luyện

Trích xuất từ chuỗi log huấn luyện (`lightning_logs/version_6` ➔ `version_8`, `metrics.csv`, tổng cộng `149` lần đánh giá validation từ Epoch 546 tới Epoch 684):

| Giai đoạn (Epoch) | Step | `loss_gen_all` | `loss_disc_all` | `val_loss` | Ghi chú |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **Epoch 546** | `755,786` | `46.41` | `1.65` | `48.06` | Khởi đầu thích nghi tiếng Mông |
| **Epoch 550** | `756,278` | `42.84` | `1.96` | `44.80` | Giảm mạnh loss generator |
| **Epoch 653** | `769,680` | `38.93` | `1.85` | **`40.79`** | **Best Validation Loss** |
| **Epoch 677** | `772,512` | `40.04` | `1.90` | `41.94` | |
| **Epoch 680** | `772,866` | `39.83` | `1.90` | `41.72` | Mốc lưu `epoch=679-step=1545498.ckpt` |
| **Epoch 681** | `772,984` | `40.61` | `1.91` | `42.53` | |
| **Epoch 684** | `773,249` | **`37.80`** | **`1.89`** | — | Bước huấn luyện cuối cùng |

---

## 3. Đánh Giá Chỉ Số Âm Học (Acoustic Evaluation)

Sau khi xuất checkpoint `epoch=679-step=1545498.ckpt` sang ONNX (`hmong_male_vn.onnx`, dung lượng `77,275,239` bytes ~ `77.28 MB`, kèm `hmong_male_vn.onnx.json`), script `evaluate_checkpoint.py` đã sinh thử 6 mẫu trên 2 giọng nam và đo các thông số thực tế (`eval_samples/*.wav` & `preview_tts.html`):

| Speaker | Câu kiểm thử (Chữ Mông Việt Nam) | Thời lượng | Peak | RMS | Tần số cơ bản $F_0$ | File mẫu |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Speaker 0 (Pakorn)** | `Nôngx mênhx zuôr tsuv pâuz hnuz nhôngl haz trâu saz uô nênhx.` | `2.18s` | `0.82` | `0.159` | `119.5 Hz` (Nam) | `eval_samples/spk0_pakorn_male_cau_1.wav` |
| **Speaker 0 (Pakorn)** | `Đảng haz Nhà nước tưz muôx ntâu chính sách paz pêz mênhx cxưx H'Môngz.` | `3.05s` | `0.82` | `0.157` | `130.9 Hz` (Nam) | `eval_samples/spk0_pakorn_male_cau_2.wav` |
| **Speaker 0 (Pakorn)** | `Pêz tênhv Lai Châu muôx ntâu têz chơưsênhz mênhx cxưx nhoz uô kê.` | `2.60s` | `0.82` | `0.160` | `129.7 Hz` (Nam) | `eval_samples/spk0_pakorn_male_cau_3.wav` |
| **Speaker 1 (VOV4)** | `Nôngx mênhx zuôr tsuv pâuz hnuz nhôngl haz trâu saz uô nênhx.` | `3.18s` | `0.75` | `0.141` | `118.9 Hz` (Nam) | `eval_samples/spk1_vov4_male_cau_1.wav` |
| **Speaker 1 (VOV4)** | `Đảng haz Nhà nước tưz muôx ntâu chính sách paz pêz mênhx cxưx H'Môngz.` | `3.87s` | `0.91` | `0.165` | `104.0 Hz` (Nam) | `eval_samples/spk1_vov4_male_cau_2.wav` |
| **Speaker 1 (VOV4)** | `Pêz tênhv Lai Châu muôx ntâu têz chơưsênhz mênhx cxưx nhoz uô kê.` | `2.86s` | `0.81` | `0.145` | `108.9 Hz` (Nam) | `eval_samples/spk1_vov4_male_cau_3.wav` |

### Nhận xét chất lượng:
- Cả hai giọng nói đều ổn định hoàn toàn trong dải tần số cơ bản $F_0$ giọng nam (`104.0 Hz – 130.9 Hz`), không bị vỡ âm (`Peak 0.75 – 0.91 < 1.0`), mức năng lượng âm lượng đồng đều (`RMS 0.141 – 0.165`).
- Có thể mở trực tiếp file [preview_tts.html](preview_tts.html) bằng trình duyệt để nghe lại 6 mẫu kiểm thử.
- Bộ 61 file âm thanh nghiệp vụ phát thanh chuẩn hóa từ mô hình này được đóng gói vào ứng dụng **Lời Bản** (`mobile_app_pkg/www/audio/`).
