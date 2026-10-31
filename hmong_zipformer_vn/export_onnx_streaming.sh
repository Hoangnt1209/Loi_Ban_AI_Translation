#!/usr/bin/env bash
set -euo pipefail

EPOCH="${1:-35}"
AVG="${2:-5}"
EXP_DIR="/home/adaptive/zipformer_hmong_vn_work/exp"
OUT_DIR="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release"
TOKENS="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/tokens.txt"

mkdir -p "$OUT_DIR"

export PYTHONPATH="/home/adaptive/zipformer_hmong_vn_work/icefall:/home/adaptive/zipformer_hmong_vn_work/icefall/egs/librispeech/ASR/zipformer"

/home/adaptive/venvs/zipformer_vn/bin/python \
  /home/adaptive/zipformer_hmong_vn_work/icefall/egs/librispeech/ASR/zipformer/export-onnx-streaming.py \
  --tokens "$TOKENS" \
  --use-averaged-model 0 \
  --epoch "$EPOCH" \
  --avg "$AVG" \
  --exp-dir "$EXP_DIR" \
  --num-encoder-layers "2,2,3,4,3,2" \
  --downsampling-factor "1,2,4,8,4,2" \
  --feedforward-dim "512,768,1024,1536,1024,768" \
  --num-heads "4,4,4,8,4,4" \
  --encoder-dim "192,256,384,512,384,256" \
  --query-head-dim 32 \
  --value-head-dim 12 \
  --pos-head-dim 4 \
  --pos-dim 48 \
  --encoder-unmasked-dim "192,192,256,256,256,192" \
  --cnn-module-kernel "31,31,15,15,15,31" \
  --decoder-dim 512 \
  --joiner-dim 512 \
  --causal True \
  --chunk-size 16 \
  --left-context-frames 128 \
  --fp16 True

rm -f "$OUT_DIR"/*.onnx
cp -v "$EXP_DIR"/encoder-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128*.onnx "$OUT_DIR/"
cp -v "$EXP_DIR"/decoder-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128*.onnx "$OUT_DIR/"
cp -v "$EXP_DIR"/joiner-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128*.onnx "$OUT_DIR/"
cp -v "$EXP_DIR"/encoder-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128.int8.onnx "$OUT_DIR/encoder.int8.onnx"
cp -v "$EXP_DIR"/decoder-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128.int8.onnx "$OUT_DIR/decoder.int8.onnx"
cp -v "$EXP_DIR"/joiner-epoch-${EPOCH}-avg-${AVG}-chunk-16-left-128.int8.onnx "$OUT_DIR/joiner.int8.onnx"
cp -v "$TOKENS" "$OUT_DIR/tokens.txt"

echo "Exported Streaming Zipformer ONNX models to $OUT_DIR"
ls -lh "$OUT_DIR"

