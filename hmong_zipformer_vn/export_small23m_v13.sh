#!/usr/bin/env bash
set -euo pipefail
source /home/adaptive/venvs/zipformer_vn/bin/activate
ICE="/home/adaptive/zipformer_hmong_vn_work/icefall"
TMP="/home/adaptive/zipformer_hmong_vn_work/tmp_small23m_v13_export"
SRC="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/kaggle_out_small23m_v13/small23m_v13_avg3_fp16.pt"
OUT="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release_small23m_v13"
TOK="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/tokens.txt"
mkdir -p "$TMP" "$OUT"

python3 - <<'PY'
import torch
ckpt = torch.load("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/kaggle_out_small23m_v13/small23m_v13_avg3_fp16.pt", map_location="cpu", weights_only=False)
sd = {k: (v.float() if v.is_floating_point() else v) for k, v in ckpt["model"].items()}
torch.save({"model": sd}, "/home/adaptive/zipformer_hmong_vn_work/tmp_small23m_v13_export/epoch-99.pt")
print("[✓] Upcast small23m_v13_avg3_fp16.pt -> FP32 epoch-99.pt for clean INT8 ONNX export")
PY

export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="$ICE:$ICE/egs/librispeech/ASR/zipformer:${PYTHONPATH:-}"
python3 "$ICE/egs/librispeech/ASR/zipformer/export-onnx-streaming.py"     --tokens "$TOK" --use-averaged-model 0 --epoch 99 --avg 1     --exp-dir "$TMP"     --num-encoder-layers "2,2,2,2,2,2" --downsampling-factor "1,2,4,8,4,2"     --feedforward-dim "512,768,768,768,768,768" --num-heads "4,4,4,8,4,4"     --encoder-dim "192,256,256,256,256,256" --query-head-dim 32 --value-head-dim 12     --pos-head-dim 4 --pos-dim 48 --encoder-unmasked-dim "192,192,192,192,192,192"     --cnn-module-kernel "31,31,15,15,15,31" --decoder-dim 512 --joiner-dim 512     --causal True --chunk-size 16 --left-context-frames 128 --fp16 False

cp -f "$TMP/encoder-epoch-99-avg-1-chunk-16-left-128.int8.onnx" "$OUT/encoder.int8.onnx"
cp -f "$TMP/decoder-epoch-99-avg-1-chunk-16-left-128.int8.onnx" "$OUT/decoder.int8.onnx"
cp -f "$TMP/joiner-epoch-99-avg-1-chunk-16-left-128.int8.onnx" "$OUT/joiner.int8.onnx"
cp -f "$TOK" "$OUT/tokens.txt"
rm -rf "$TMP"
ls -lh "$OUT"
