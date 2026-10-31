#!/usr/bin/env bash
# ==============================================================================
# PIPELINE HUẤN LUYỆN PIPER TTS TIẾNG MÔNG VIỆT NAM (2 GIỌNG NAM: SPK 0 & SPK 1)
# Chạy trên WSL2 + GPU RTX 5070 Ti:
#   cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn
#   bash train_piper_vn.sh
# ==============================================================================
set -e

ROOT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$ROOT_DIR"
export PATH="$HOME/.local/bin:$PATH"

VENV="$HOME/venvs/piper_vn"
CKPT_URL="https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/en/en_GB/vctk/medium/epoch=545-step=1511328.ckpt"
BASE_CKPT="$ROOT_DIR/base_multispeaker_medium.ckpt"

echo "============================================================"
echo "🚀 1. CẬP NHẬT DỮ LIỆU TỪ PAKORN + VOV4 (CHỮ MÔNG VIỆT NAM)"
echo "============================================================"
python3 ../vov4_crawler/build_training_datasets.py

echo "============================================================"
echo "🛠️ 2. THIẾT LẬP MÔI TRƯỜNG PIPER TRAINING (WSL2 EXT4)"
echo "============================================================"
if [ ! -d "$VENV" ]; then
    uv venv --python 3.10 "$VENV"
    source "$VENV/bin/activate"
    uv pip install --upgrade pip setuptools wheel
    uv pip install --index-url https://download.pytorch.org/whl/cu128 torch torchaudio torchvision
    uv pip install cython numpy librosa onnx onnxruntime pytorch-lightning==1.9.5 torchmetrics==0.11.4 piper-phonemize
    if [ ! -d "$ROOT_DIR/piper_src" ]; then
        git clone --depth 1 https://github.com/rhasspy/piper.git "$ROOT_DIR/piper_src"
    fi
    cd "$ROOT_DIR/piper_src/src/python"
    bash build_monotonic_align.sh
    uv pip install -e . --no-build-isolation --no-deps
    cd "$ROOT_DIR"
else
    source "$VENV/bin/activate"
    python3 -c "import piper_phonemize" 2>/dev/null || uv pip install piper-phonemize
    if python3 -c "import numpy as np; assert hasattr(np, 'Inf')" 2>/dev/null; then
        :
    else
        uv pip install "numpy<2"
        cd "$ROOT_DIR/piper_src/src/python"
        rm -rf build piper_train/vits/monotonic_align/*.so piper_train/vits/monotonic_align/core.c
        bash build_monotonic_align.sh
        cd "$ROOT_DIR"
    fi
fi

# Tải checkpoint multi-speaker base 22.05kHz medium nếu chưa có
if [ ! -f "$BASE_CKPT" ]; then
    echo "[*] Tải Pretrained Multi-speaker Base Checkpoint (22.05kHz Medium)..."
    wget -c -O "$BASE_CKPT" "$CKPT_URL"
fi

echo "============================================================"
echo "⚙️ 3. TIỀN XỬ LÝ DATASET (MULTI-SPEAKER: 0=PAKORN, 1=VOV4_MALE)"
echo "============================================================"
# Đặt thư mục training_dir trên ổ Linux原生 ($HOME) để tốc độ đọc ghi nhanh gấp 10 lần /mnt/c
TRAIN_WORK_DIR="$HOME/piper_hmong_vn_work"
if [ ! -f "$TRAIN_WORK_DIR/dataset.jsonl" ]; then
    mkdir -p "$TRAIN_WORK_DIR"
    python3 -m piper_train.preprocess \
        --language hmn \
        --input-dir "$ROOT_DIR/dataset" \
        --output-dir "$TRAIN_WORK_DIR" \
        --dataset-format ljspeech \
        --phoneme-type text \
        --sample-rate 22050 \
        --max-workers 8
fi

# Đồng bộ config.json sang thư mục dự án
cp "$TRAIN_WORK_DIR/config.json" "$ROOT_DIR/hmong_male_vn.onnx.json"

echo "============================================================"
echo "🔥 4. BẮT ĐẦU FINE-TUNING TRÊN RTX 5070 Ti"
echo "============================================================"
# Tìm checkpoint mới nhất nếu đã train dở, nếu chưa thì dùng BASE_CKPT
LATEST_CKPT=$(find "$TRAIN_WORK_DIR/lightning_logs" -name "*.ckpt" 2>/dev/null | sort -V | tail -n 1 || true)
if [ -z "$LATEST_CKPT" ]; then
    RESUME_CKPT="$BASE_CKPT"
else
    RESUME_CKPT="$LATEST_CKPT"
fi
echo "[*] Resume từ checkpoint: $RESUME_CKPT"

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
    --resume_from_checkpoint "$RESUME_CKPT"

