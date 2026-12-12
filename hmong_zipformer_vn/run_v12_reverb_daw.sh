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
FBANK_V12="$BASE/fbank_v12_reverb_daw"
EXP_V11="$BASE/exp_v11_multispeaker"
EXP_V12="$BASE/exp_v12_reverb_daw"
mkdir -p "$EXP_V12"

echo "=== [1/3] Building fbank_v12_reverb_daw ==="
python3 -u build_fbank_v12_reverb_daw.py

echo "=== [2/3] Training ASR V12 Reverb+Daw Polish (1 epoch from V11_soup50, lr=0.00010, Heavy-Reverb + V8 Field + MUSAN) ==="
python3 -u train_zipformer_v2.py \
    --finetune-ckpt "$EXP_V11/epoch-99.pt" \
    --manifest-dir "$FBANK_V12" \
    --exp-dir "$EXP_V12" \
    --metrics-csv "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/metrics_v12_reverb_daw.csv" \
    --enable-musan True \
    --musan-snr -2 15 \
    --enable-heavy-reverb-aug \
    --enable-v8-field-aug \
    --max-duration 300 \
    --num-buckets 30 \
    --num-workers 2 \
    --start-epoch 1 \
    --num-epochs 1 \
    --base-lr 0.00010 \
    --lr-batches 6500 \
    --lr-epochs 3

echo "=== [3/3] Creating V12_soup50 (50% V12_ep1 + 50% V11_soup50) & Exporting ONNX INT8 ==="
python3 - <<'PY'
import torch
from pathlib import Path
exp11 = Path("/home/adaptive/zipformer_hmong_vn_work/exp_v11_multispeaker")
exp12 = Path("/home/adaptive/zipformer_hmong_vn_work/exp_v12_reverb_daw")
w11 = torch.load(exp11 / "epoch-99.pt", map_location="cpu", weights_only=False)["model"]
w12 = torch.load(exp12 / "epoch-1.pt", map_location="cpu", weights_only=False)["model"]
soup = {}
for k in w12:
    t12 = w12[k]
    if t12.is_floating_point():
        soup[k] = (0.5 * t12.float() + 0.5 * w11[k].float()).to(t12.dtype)
    else:
        soup[k] = t12
torch.save({"model": soup}, exp12 / "epoch-99.pt")
print("[✓] Saved V12_soup50 -> epoch-99.pt")
PY

ICE="/home/adaptive/zipformer_hmong_vn_work/icefall"
TOK="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/tokens.txt"
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="$ICE:$ICE/egs/librispeech/ASR/zipformer:${PYTHONPATH:-}"

for TAG_EP in "v12_ep1:1" "v12_soup50:99"; do
    TAG="${TAG_EP%%:*}"
    EP="${TAG_EP##*:}"
    OUT="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release_${TAG}"
    mkdir -p "$OUT"
    python3 "$ICE/egs/librispeech/ASR/zipformer/export-onnx-streaming.py" \
        --tokens "$TOK" --use-averaged-model 0 --epoch "$EP" --avg 1 \
        --exp-dir "$EXP_V12" \
        --num-encoder-layers "2,2,3,4,3,2" --downsampling-factor "1,2,4,8,4,2" \
        --feedforward-dim "512,768,1024,1536,1024,768" --num-heads "4,4,4,8,4,4" \
        --encoder-dim "192,256,384,512,384,256" --query-head-dim 32 --value-head-dim 12 \
        --pos-head-dim 4 --pos-dim 48 --encoder-unmasked-dim "192,192,256,256,256,192" \
        --cnn-module-kernel "31,31,15,15,15,31" --decoder-dim 512 --joiner-dim 512 \
        --causal True --chunk-size 16 --left-context-frames 128 --fp16 True
    cp -f "$EXP_V12/encoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/encoder.int8.onnx"
    cp -f "$EXP_V12/decoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/decoder.int8.onnx"
    cp -f "$EXP_V12/joiner-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/joiner.int8.onnx"
    cp -f "$TOK" "$OUT/tokens.txt"
    echo "[✓] Exported $OUT"
done
