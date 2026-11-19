# 🎙️ Streaming Zipformer ASR — Chữ Mông Việt Nam (MVN)

Mô hình nhận dạng giọng nói tiếng Mông Việt Nam thời gian thực (**Streaming Zipformer2 Transducer**) tối ưu chạy ngoại tuyến trên thiết bị Android thông qua thư viện **Sherpa-ONNX**.

---

## 1. Kiến trúc & Thông số Huấn luyện

- **Kiến trúc**: Zipformer2 Transducer (`k2` / `icefall`, causal streaming)
- **Tổng số tham số**: `65,700,731` (~65.7M)
- **Bộ từ vựng BPE**: `300` tokens chuẩn Chữ Mông Việt Nam (`data/lang_bpe_300/tokens.txt`, `blank_id=0`)
- **Cấu hình Streaming**: `chunk_size=16`, `left_context_frames=128`, `causal=True`
- **Phần cứng huấn luyện**: `NVIDIA GeForce RTX 5070 Ti` (`cuda:0`)
- **Chuyển giao & Tăng cường**: Khởi tạo chuyển giao `832/839` tensor từ `pretrained_streaming.pt` (chỉnh lớp vocab từ `500 -> 300`), áp dụng **SpecAugment** (`Time warp factor = 80`, `Num frame mask = 10`) trên `6,423` mẫu trong manifest (`dataset/manifests.jsonl`).

---

## 2. Tiến Trình Huấn Luyện & Kết Quả qua 35 Epochs

Dữ liệu trích xuất trực tiếp từ nhật ký huấn luyện (`train_zipformer.log`, `batch 1075` cuối mỗi epoch):

| Epoch | Train Total Loss | Simple Loss | Pruned Loss | Val Loss | Greedy WER | Greedy CER | Đánh giá |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | `0.8603` | `0.9619` | `0.3796` | `0.7802` | `40.92%` | `24.10%` | Epoch khởi đầu |
| **2** | — | — | — | `0.6180` | `31.78%` | `20.75%` | Giảm nhanh -9.14% WER |
| **3** | — | — | — | `0.5763` | `30.17%` | `20.86%` | |
| **4** | — | — | — | `0.4727` | `26.50%` | `17.76%` | |
| **5** | `0.2441` | `0.2414` | `0.1234` | **`0.3526`** | `25.43%` | `17.73%` | **Best Validation Loss** |
| **10** | `0.1170` | `0.1035` | `0.0652` | `0.3842` | `24.17%` | `16.37%` | |
| **11** | — | — | — | `0.3769` | `22.76%` | `15.98%` | |
| **18** | `0.0684` | `0.0572` | `0.0397` | `0.4259` | `22.16%` | `15.43%` | |
| **22** | `0.0571` | `0.0463` | `0.0340` | `0.4388` | **`21.50%`** | **`14.90%`** | **Best Greedy WER & CER** |
| **31** | `0.0455` | `0.0367` | `0.0271` | `0.4609` | **`21.50%`** | `15.22%` | Đạt lại WER thấp nhất |
| **35** | **`0.0399`** | **`0.0323`** | **`0.0237`** | `0.4719` | `21.76%` | `15.39%` | Checkpoint cuối (`epoch-35-avg-5`) |

---

## 3. Mẫu Dự Đoán Thực Tế trên Tập Validation (Epoch 35)

Trích xuất nguyên văn từ log kết thúc Epoch 35:

- **Mẫu 1**:
  - **REF**: `xav cok njo ntsiê txor zav đhau los taz sis cok pêz saiz cok muôx nqis saiz iz hmôngv tshiêz râu zav tok ntêx no râu pêz hmôngz uôs nhoz txhuô txhuô têz chơưs nhoz râu khov tưr los xix`
  - **HYP**: `xav cok tsis zor thik jov tsêv nênhr cok pêz sơưv cok muôz nqi cok iz kho cxov râu cox luz pêz hmôngz tsêv nhoz râu têz chơưs tưr nhoz râu khov tưr los`
- **Mẫu 2**:
  - **REF**: `luz têz chơưs thiz plâuz zor têz chơưs sri lanka nhoz râu hâuv iz puô sha jâuk pêz xing muôx câuk plâuz txhiêz sha puô txâus lơưv tus cxênhx ntxiv râu luz têz chơưs thiz tsiz zor têz chơưs nhiv pôngx`
  - **HYP**: `tsưx ntơưk luz têz chơưs thiz plâuz zor têz chơưs seri lênhr caak nhoz râu hâuv iz puô lênhx pêx xênhk ntơưl muôx câuk plâuz txhiêz sha puô txâus lơưv tus cxênhx ntxiv râu luz têz chơưs thiz tsiz zor têz chơưs nhiv pôngx`
- **Mẫu 3 (Code-switching)**:
  - **REF**: `đepartment of homeland security nhoz râu têz chơưs amelikas tus no zor senator rand paul zor hâuv xênhv centucky xov xưk tâu tshax tơưk ntxiv`
  - **HYP**: `nhoz râu ntơưk đepartment of homeland security nhoz râu têz chơưs meskas tus no zor senatorrainbol zor senator nhoz râu hâuv luz xênhv cantarkey xov xưk tshiêz ntxiv tiês`

---

## 4. Thông Số Bộ File Triển Khai ONNX (`onnx_release/`)

Sau khi huấn luyện, mô hình được trung bình hóa trọng số 5 epoch cuối (`epoch-35-avg-5-chunk-16-left-128`) và lượng tử hóa **INT8** để đóng gói vào Android APK (`mobile_app_pkg/android/app/src/main/assets/zipformer/`):

| Thành phần | FP32 | FP16 | INT8 (Android APK) |
| :--- | :---: | :---: | :---: |
| `encoder` | `261.02 MB` | `131.41 MB` | **`70.49 MB` (`67.22 MiB`)** |
| `decoder` | `1.68 MB` | `843.7 KB` | **`438.3 KB` (`428.0 KiB`)** |
| `joiner` | `616.1 KB` | `308.8 KB` | **`156.2 KB` (`152.6 KiB`)** |
| `tokens.txt` | `2.69 KB` | `2.69 KB` | **`2.69 KB` (300 tokens)** |

*(Tổng dung lượng bộ nhận diện tiếng Mông INT8 khi đóng gói vào APK là ~`67.8 MiB`)*.
