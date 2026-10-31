#!/bin/bash
set -e
source /home/adaptive/venvs/zipformer_vn/bin/activate
cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn

python train_zipformer_vn.py \
    --enable-musan False \
    --max-duration 120 \
    --num-workers 0 \
    --start-epoch 32 \
    --num-epochs 35 \
    --exp-dir /home/adaptive/zipformer_hmong_vn_work/exp 2>&1 | tee -a train_zipformer.log

