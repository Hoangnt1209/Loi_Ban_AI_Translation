# Lời Bản — Phiên Bản Chính Thức (Train, Soup, Eval & Run Thô)

Chỉ cần dùng đúng **4 bước chuẩn** bên dưới cho mọi đợt train và đánh giá mới (0 hardcode, 0 hotwords, 0 leak test):

## 1. Sinh dữ liệu & Kiểm định độc lập (bắt buộc `VERDICT: PASS`)
```powershell
python -X utf8 -u qwen25_hmong_mvn_package\g4_v25\build_v29_final_data.py
python -X utf8 -u qwen25_hmong_mvn_package\g4_v25\audit_v29_final.py
```

## 2. Train Full SFT & xuất GGUF imatrix (Colab A100 / G4 Blackwell)
- Script chính thức: `qwen25_hmong_mvn_package/g4_v25/train_v25_colab.py`
- Luôn train sạch từ **`V23-CPT` (`model-005.safetensors`)** với `--strict-base-check --quants Q4_K_M,Q5_K_M`.

## 3. Hòa trọng số cùng gốc (Same-Basin Weight Soup) & chốt `EOS = 120020`
```powershell
python -X utf8 qwen25_hmong_mvn_package\g4_v25\soup_hy_mt3_v26_v23.py `
  --model-a <path_to_new_model.safetensors> `
  --model-b monglink_v23\v23_apex_soup50_hf `
  --alpha 0.35 `
  --out monglink_v23\v29_v23_soup35_hf

# Sau khi convert_hf_to_gguf.py & llama-quantize.exe (Q5_K_M):
python $env:TEMP\monglink-llama-cpp-converter\gguf-py\gguf\scripts\gguf_set_metadata.py <out.gguf> tokenizer.ggml.eos_token_id 120020 --force
```

## 4. Chạy dịch thô & Chấm đủ 8 bộ test (`748` câu chưa từng thấy)
```powershell
# A. Test thô tương tác (gõ câu trực tiếp, hỗ trợ /v2m và /m2v kể cả RPA):
python -X utf8 evaluation\run_quick_translate.py --gguf monglink_v23\hmong-hy-mt3-1.8b-v28_v23_lin35_lora-imatrix-q5_k_m.gguf

# B. Dịch 1 câu nhanh:
python -X utf8 evaluation\run_quick_translate.py --text "Bà con không bấm vào đường link lạ trên Zalo."

# C. Chấm đủ 8 bộ test (748 câu) + tự in bảng điểm AVG8:
powershell -ExecutionPolicy Bypass -File evaluation\run_official_eval.ps1 `
  -Tag v29_soup35_q5km `
  -Gguf monglink_v23\hmong-hy-mt3-1.8b-v29_v23_soup35-imatrix-q5_k_m.gguf

# D. So sánh nhiều phiên bản cùng lúc:
python -X utf8 evaluation\score_8suites.py v28_v23_lin35_q5km v28_v23_lin35_lora_q5km v29_soup35_q5km
```
