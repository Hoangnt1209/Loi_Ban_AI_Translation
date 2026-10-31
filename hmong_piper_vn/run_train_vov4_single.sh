#!/usr/bin/env bash
set -e
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
source /home/adaptive/venvs/piper_vn/bin/activate && python3 -m piper_train --dataset-dir /home/adaptive/piper_vov4_work --accelerator gpu --devices 1 --batch-size 8 --validation-split 0.02 --num-test-examples 0 --max_epochs 3000 --checkpoint-epochs 5 --precision 16 --resume_from_checkpoint /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/base_single_speaker_medium.ckpt
