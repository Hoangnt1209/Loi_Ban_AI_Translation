#!/usr/bin/env bash
set -euo pipefail
source /home/adaptive/venvs/zipformer_vn/bin/activate
cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn

export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2
export TORCH_CUDNN_V8_API_DISABLED=1
export CUDA_MODULE_LOADING=LAZY
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

BASE="/home/adaptive/zipformer_hmong_vn_work"
FBANK_V11="$BASE/fbank_v11_multispeaker"
EXP_V10="$BASE/exp_v10_conv"
EXP_V11="$BASE/exp_v11_multispeaker"
mkdir -p "$EXP_V11"

echo "=== [1/3] Building fbank_v11_multispeaker (V10 + VOV4 2025-2026 + Backlog Gold + Ultra-Clean Regional) ==="
python3 -u build_fbank_v11_multispeaker.py

echo "=== [2/3] Training ASR V11 Multi-Speaker (1 epoch from V10_soup50, lr=0.00018, MUSAN + V8 Field Aug) ==="
python3 -u train_zipformer_v2.py \
    --finetune-ckpt "$EXP_V10/epoch-99.pt" \
    --manifest-dir "$FBANK_V11" \
    --exp-dir "$EXP_V11" \
    --metrics-csv "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/metrics_v11_multispeaker.csv" \
    --enable-musan True \
    --musan-snr -2 15 \
    --enable-v8-field-aug \
    --max-duration 300 \
    --num-buckets 30 \
    --num-workers 2 \
    --start-epoch 1 \
    --num-epochs 1 \
    --base-lr 0.00018 \
    --lr-batches 6500 \
    --lr-epochs 3

echo "=== [3/3] Creating V11_soup50 (50% V11_ep1 + 50% V10_soup50) & Exporting ONNX INT8 ==="
python3 - <<'PY'
import torch
from pathlib import Path
exp10 = Path("/home/adaptive/zipformer_hmong_vn_work/exp_v10_conv")
exp11 = Path("/home/adaptive/zipformer_hmong_vn_work/exp_v11_multispeaker")
w10 = torch.load(exp10 / "epoch-99.pt", map_location="cpu", weights_only=False)["model"]
w11 = torch.load(exp11 / "epoch-1.pt", map_location="cpu", weights_only=False)["model"]
soup = {}
for k in w11:
    t11 = w11[k]
    if t11.is_floating_point():
        soup[k] = (0.5 * t11.float() + 0.5 * w10[k].float()).to(t11.dtype)
    else:
        soup[k] = t11
torch.save({"model": soup}, exp11 / "epoch-99.pt")
print("[✓] Saved V11_soup50 -> epoch-99.pt")
PY

ICE="/home/adaptive/zipformer_hmong_vn_work/icefall"
TOK="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/tokens.txt"
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="$ICE:$ICE/egs/librispeech/ASR/zipformer:${PYTHONPATH:-}"

for TAG_EP in "v11_ep1:1" "v11_soup50:99"; do
    TAG="${TAG_EP%%:*}"
    EP="${TAG_EP##*:}"
    OUT="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release_${TAG}"
    mkdir -p "$OUT"
    python3 "$ICE/egs/librispeech/ASR/zipformer/export-onnx-streaming.py" \
        --tokens "$TOK" \
        --use-averaged-model 0 \
        --epoch "$EP" \
        --avg 1 \
        --exp-dir "$EXP_V11" \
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
    cp -f "$EXP_V11/encoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/encoder.int8.onnx"
    cp -f "$EXP_V11/decoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/decoder.int8.onnx"
    cp -f "$EXP_V11/joiner-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/joiner.int8.onnx"
    cp -f "$TOK" "$OUT/tokens.txt"
    echo "[✓] Exported $OUT"
done
