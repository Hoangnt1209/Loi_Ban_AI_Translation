#!/bin/bash
set -e
source /home/adaptive/venvs/piper_vn/bin/activate
cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn

TRAIN_WORK_DIR="/home/adaptive/piper_hmong_vn_work"
RESUME_CKPT="/home/adaptive/piper_hmong_vn_work/lightning_logs/version_8/checkpoints/epoch=679-step=1545498.ckpt"

echo "=== KHỞI ĐỘNG TRAIN VITS TTS TRÊN RTX 5070 Ti ==="
echo "Resume từ: $RESUME_CKPT"

python3 -m piper_train \
    --dataset-dir "$TRAIN_WORK_DIR" \
    --accelerator gpu \
    --devices 1 \
    --batch-size 16 \
    --validation-split 0.02 \
    --num-test-examples 0 \
    --max_epochs 1800 \
    --checkpoint-epochs 5 \
    --precision 16 \
    --resume_from_checkpoint "$RESUME_CKPT" 2>&1 | tee -a train_piper.log

