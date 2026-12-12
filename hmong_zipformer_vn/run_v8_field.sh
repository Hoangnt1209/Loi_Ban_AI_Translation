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
FBANK_V8="$BASE/fbank_v8"
EXP_V7="$BASE/exp_v7_reverb"
EXP_V8="$BASE/exp_v8_field"
INIT_V8="$EXP_V8/zipformer_v7_avg12_init.pt"
mkdir -p "$EXP_V8"

if [ ! -f "$INIT_V8" ]; then
    echo "=== [ASR V8 Field+VTLN] Averaging exp_v7_reverb epochs 1 & 2 -> $INIT_V8 ==="
    python3 - <<'PY'
import torch
from pathlib import Path
exp7 = Path("/home/adaptive/zipformer_hmong_vn_work/exp_v7_reverb")
ckpts = [torch.load(exp7 / f"epoch-{e}.pt", map_location="cpu", weights_only=False)["model"] for e in (1, 2)]
avg = {}
for k in ckpts[0]:
    t0 = ckpts[0][k]
    if t0.is_floating_point():
        avg[k] = sum(c[k].float() for c in ckpts).div(len(ckpts)).to(t0.dtype)
    else:
        avg[k] = t0
torch.save({"model": avg}, "/home/adaptive/zipformer_hmong_vn_work/exp_v8_field/zipformer_v7_avg12_init.pt")
print("[✓] Saved V7_avg12 init checkpoint for ASR V8")
PY
fi

NUM_EPOCHS="${1:-2}"
SMOKE="${2:-0}"

echo "=== [ASR V8 Field+VTLN] Running ${NUM_EPOCHS} epochs (base_lr=0.00035, MUSAN -2..15dB, VTLN+ComboHell) ==="
python3 -u train_zipformer_v2.py \
    --finetune-ckpt "$INIT_V8" \
    --manifest-dir "$FBANK_V8" \
    --exp-dir "$EXP_V8" \
    --metrics-csv "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/metrics_v8_field.csv" \
    --enable-musan True \
    --musan-snr -2 15 \
    --enable-v8-field-aug \
    --max-duration 300 \
    --num-buckets 30 \
    --num-workers 2 \
    --start-epoch 1 \
    --num-epochs "$NUM_EPOCHS" \
    --base-lr 0.00035 \
    --lr-batches 6000 \
    --lr-epochs 3 \
    --max-batches-smoke "$SMOKE"
