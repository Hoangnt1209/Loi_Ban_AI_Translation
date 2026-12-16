# Tổng Quan Tài Liệu Nghiên Cứu Liên Quan (Related Work Survey · 2020–2026)

Tổng hợp có chọn lọc các công trình nền tảng và cập nhật 2024–2026 theo **5 trụ cột** tương ứng với Section II của bài báo IJCNN 2027, chỉ rõ **khoảng trống nghiên cứu (Research Gap)** mà bài báo của chúng ta giải quyết.

---

## Trụ Cột 1 · Phân Loại & Nền Tảng Dịch Máy Ngôn Ngữ Cực Ít Tài Nguyên

1. **Joshi et al. (ACL 2020)** — *"The State and Fate of Linguistic Diversity and Inclusion in the NLP World"*:
   - Đề xuất phân tầng **Class 0 (*The Left-Behinds*) → Class 5 (*The Winners*)**. Ngôn ngữ có `0` Wikipedia và gần như `0` dữ liệu số công khai thuộc **Class 0** — đúng vị trí của chữ Mông Việt Nam (`MVN 206-CP`).
2. **Ranathunga et al. (ACM Computing Surveys, 2023)** — *"Neural Machine Translation for Low-Resource Languages: A Survey"*:
   - Chuẩn hóa ngưỡng định lượng: **`< 500k` cặp câu = Low-Resource NMT**, **`< 100k` cặp câu = Extremely Low-Resource NMT**. Khẳng định việc kết hợp chuyển giao đa ngôn ngữ + dữ liệu tổng hợp là hướng chủ đạo nhưng cực nhạy cảm với nhiễu nhãn.
3. **Costa-jussà et al. / NLLB Team (2022)** — *"No Language Left Behind (NLLB-200)"* & **Kudugunta et al. (NeurIPS 2023)** — *"MADLAD-400"*:
   - Mở rộng dịch máy lên 200–400 ngôn ngữ, nhưng **chỉ hỗ trợ 1 biến thể chữ phổ biến trên web** (ví dụ `Hmong RPA` hải ngoại), bỏ trống hoàn toàn các hệ chữ chính thống cấp quốc gia/giáo dục như `MVN 206-CP`, và mô hình nặng (`600M–54B` encoder-decoder) khó tối ưu hội thoại nhiều lượt ngoại tuyến trên điện thoại.

---

## Trụ Cột 2 · Dữ Liệu Tổng Hợp, Lọc Nhiễu & Chống Ảo Giác Trong Low-Resource NMT (2024–2026)

1. **Sennrich et al. (ACL 2016)** — *"Improving Neural Machine Translation Models with Monolingual Data"* (Back-Translation nền tảng) & **Edunov et al. (EMNLP 2018)** (Tagged/Noisy Back-Translation).
2. **Scaling Low-Resource MT via Synthetic Data Generation with LLMs (EMNLP / SynOPUS, 2024–2025)**:
   - Chứng minh LLM tạo dữ liệu tổng hợp (ở mức câu/tài liệu hoặc qua ngôn ngữ cầu nối) giúp tăng điểm mạnh cho ngôn ngữ ít tài nguyên ngay cả khi còn nhiễu.
   - **Hạn chế**: Tập trung vào ngôn ngữ đã có sự hiện diện web trong LLM lớn; chưa xử lý hiện tượng **False-Friend Semantic Poisoning** khi LLM "tưởng tượng" nghĩa cho một hệ chữ `Class 0` chưa từng có mặt đầy đủ trong dữ liệu tiền huấn luyện.
3. **LLM-Driven Quality Filtering cho Low-Resource Parallel Text (EMNLP, 2024–2025)**:
   - Dùng LLM gán nhãn chất lượng để huấn luyện bộ lọc nhỏ (`n-gram` / neural QE) thay cho luật cứng.
   - **Hạn chế**: Bộ lọc dựa trên độ trôi chảy (perplexity / n-gram) **bó tay trước lỗi từ giả nghĩa** (từ đúng chính tả, tần suất cao nhưng sai nghĩa ngữ cảnh).
4. **de Gibert et al. (NoDaLiDa / Baltic-HLT 2025)** — *"Mind the Gap: Diverse NMT Models for Resource-Constrained Environments"* (`2025.nodalida-1.21`):
   - Nghiên cứu nén và đa dạng hóa mô hình NMT cho môi trường hạn chế tài nguyên.
5. **Velayuthan, De Silva & Ranathunga (LoResMT 2025)** — *"Encoder-Aware Sequence-Level Knowledge Distillation for Low-Resource Neural Machine Translation"* (`2025.loresmt-1.15`):
   - Cải thiện Sequence-Level KD cho NMT ít tài nguyên bằng căn chỉnh tầng encoder, nhưng vẫn tập trung vào kiến trúc encoder-decoder đối xứng đơn chính tả chứ chưa giải quyết bài toán **chưng cất bất đối xứng xuyên hệ chính tả (`Cross-Orthography`)** cho decoder-only LLM `1,8B` chạy ngoại tuyến.
6. **Hallucination-Focused Preference Optimization (2025)**:
   - Xây tập cặp sở thích để giảm ảo giác khi fine-tune dịch máy.
   - **Hạn chế**: Nhạy cảm với kích thước mô hình nhỏ (`1,8B`) và batch nhỏ trong miền cực ít tài nguyên (dễ gây sụp đổ phân phối — như ta quan sát thực tế trên `CPO`).
5. **Dịch Máy Cho Các Ngôn Ngữ Dân Tộc Thiểu Số Việt Nam (`VLSP`, `ACL/PACLIC`, `OpenReview` 2023–2025)**:
   - Các nghiên cứu của VAST, ĐH Bách Khoa TP.HCM (*ViKhoMT* cho K'Ho, Tày, Ba Na, Mường) nhấn mạnh **Typology-Aware Data Augmentation** và chuyển giao từ `M2M100` / `mBART`.
   - **Hạn chế**: Chưa giải bài toán **mô hình LLM `1,8B` chạy 100% ngoại tuyến trên điện thoại**, chưa giải quyết **bất đối xứng đa hệ chữ** và chưa có giao thức kiểm toán mù **2-Agent Adversarial Audit**.

---

## Trụ Cột 3 · Ngôn Ngữ Đa Hệ Chữ (*Digraphic / Multi-Script*) & Bối Cảnh Tiếng Mông Việt Nam

1. **Nghiên cứu đa hệ chữ & chuyển tự trong NMT**:
   - Các bài toán song tự (*digraphia*: Punjabi Gurmukhi/Shahmukhi, Kurdish Latin/Arabic, Serbian Cyrillic/Latin) thường cố **dịch chuyển tự hai chiều hoặc dạy model sinh cả 2 hệ chữ**, dễ gây lẫn chữ (*script mixing*) trên mô hình dung lượng nhỏ.
   - **Điểm mới của ta**: Đề xuất **Asymmetric Multi-Script Distillation (`completion_only_loss`)** — tách bạch hoàn toàn *Input Comprehension* (đa hệ chữ + nhiễu ASR) với *Output Generation* (thống nhất 100% theo chuẩn pháp quy / TTS 1:1) kèm kiểm toán chống rò rỉ ngược xuyên hệ chữ.
2. **Cơ sở ngôn ngữ học & xã hội học tiếng Mông Việt Nam (để chứng minh bài toán có thật, không tự chế)**:
   - Nghị định `206-CP` (1961) & Thông tư `34/2020/TT-BGDĐT` quy định chuẩn chữ Mông Việt Nam (`MVN`).
   - Khảo sát 53 dân tộc thiểu số (Ủy ban Dân tộc & UN Women): chỉ `24,2%` nam và `13,9%` nữ người Mông biết đọc chữ dân tộc (`~76–86%` phụ thuộc giọng nói).
   - Nghiên cứu điền dã Cao Bằng (`Trần Trí Dõi 2020`; `Nguyễn Văn Hiệp 2024`): phân cực rõ giữa cộng đồng dùng `RPA` (Hmong Daw) và hệ thống phát thanh/hành chính dùng `MVN 206-CP` (Mông Hoa Sa Pa).

---

## Trụ Cột 4 · Trộn Trọng Số (*Model Merging*) vs. Tối Ưu Sở Thích (*DPO / CPO*)

1. **Wortsman et al. (ICML 2022)** — *"Model Soups: Averaging Weights of Multiple Fine-Tuned Models Improves Accuracy Without Increasing Inference Time"*.
2. **Wortsman et al. (CVPR 2022)** — *"Robust Fine-Tuning of Zero-Shot Models (WiSE-FT)"* — nội suy trọng số giữ đồng thời năng lực tổng quát và độ chính xác miền đích.
3. **Yadav et al. (NeurIPS 2023)** — *"TIES-Merging"* & **Ilharco et al. (ICLR 2023)** — *"Task Arithmetic"*.
4. **Rafailov et al. (NeurIPS 2023)** — *"Direct Preference Optimization (DPO)"* & **Xu et al. (ICML 2024)** — *"Contrastive Preference Optimization (CPO)"*.
5. **Xu hướng 2024–2026 về Model Merging cho Low-Resource LLM (`1,8B–2B`)**:
   - Ghép checkpoint CPT (giàu từ vựng/ngữ pháp ngôn ngữ hiếm) với checkpoint SFT giúp giữ sự ổn định mà không cần huấn luyện lại toàn phần. Bài báo của ta bổ sung **bằng chứng đối chứng trực tiếp giữa `Same-Basin Weight Merging` và `CPO` trên `1,8B`** trên 8 bộ test chuẩn + 2 bộ Auditor mù.

---

## Trụ Cột 5 · Lượng Tử Hóa Ngoại Tuyến (`GGUF / imatrix`) Cho Dịch Máy Cạnh

1. **Dettmers et al. (2022–2023)** (`LLM.int8()`, `QLoRA`), **Frantar et al. (ICLR 2023)** (`GPTQ`), **Lin et al. (MLSys 2024)** (`AWQ`).
2. **Nghiên cứu 2025–2026 về PTQ trên Dịch Máy Ít Tài Nguyên (`arXiv`)**:
   - Chỉ ra lượng tử hóa 4-bit làm **suy giảm chất lượng không đồng đều**, nặng hơn nhiều trên ngôn ngữ ít tài nguyên, và định dạng **`GGUF`** ổn định nhất trên thiết bị hạn chế tài nguyên.
   - **Khoảng trống ta lấp đầy**: Chưa có công trình nào chỉ ra & lượng hóa **Template-Mismatch Calibration Collapse trong `llama-imatrix`** — chứng minh hiệu chuẩn bằng văn bản thô gây sụt tới **`-7,7 chrF++`** trên truy vấn nghiệp vụ so với hiệu chuẩn theo đúng mẫu chat template của mô hình.

---

## Bảng Đối Chiếu Khoảng Trống Nghiên Cứu (*Research Gap Matrix*)

| Nhóm công trình trước đây | Lọc *False-Friend* tổng hợp (Concordance) | Đa hệ chữ bất đối xứng (`0%` rò chữ đích) | Trộn trọng số cùng lưu vực vs. CPO (`1,8B`) | Hiệu chuẩn `imatrix` đúng Chat Template | Chạy 100% ngoại tuyến trên Android |
| :--- | :---: | :---: | :---: | :---: | :---: |
| NLLB-200 / MADLAD-400 | ✗ | ✗ | ✗ | ✗ | ✗ |
| SynOPUS / LLM Synthetic MT (2024–25) | △ *(chỉ PPL/QE)* | ✗ | ✗ | ✗ | ✗ |
| ViKhoMT / VN Minority NMT (2023–25) | ✗ | ✗ | ✗ | ✗ | ✗ |
| Low-Resource PTQ & Merging (2025–26) | ✗ | ✗ | ✓ | △ *(chưa xét template)* | ✓ |
| **Bài báo của chúng ta (IJCNN 2027)** | **✓** | **✓** | **✓** | **✓** | **✓** |
