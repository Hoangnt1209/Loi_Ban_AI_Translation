#!/usr/bin/env bash
# ==============================================================================
# PIPELINE HUẤN LUYỆN STREAMING ZIPFORMER ASR TIẾNG MÔNG VIỆT NAM
# Chạy trực tiếp trên WSL2 + GPU RTX 5070 Ti:
#   cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn
#   bash train_zipformer_vn.sh
# ==============================================================================
set -e

ROOT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$ROOT_DIR"
export PATH="$HOME/.local/bin:$PATH"

VENV="$HOME/venvs/zipformer_vn"
WORK_DIR="$HOME/zipformer_hmong_vn_work"
ICEFALL_DIR="$WORK_DIR/icefall"
PRETRAINED_PT="$WORK_DIR/pretrained_streaming.pt"
# Pretrained Streaming Zipformer checkpoint chuẩn của k2-fsa/icefall
PRETRAINED_URL="https://huggingface.co/Zengwei/icefall-asr-librispeech-streaming-zipformer-2023-05-17/resolve/main/exp/pretrained.pt"

echo "============================================================"
echo "🚀 1. ĐÓNG GÓI DỮ LIỆU ĐA GIỌNG (PAKORN NAM + VOV4 NAM/NỮ)"
echo "============================================================"
python3 ../vov4_crawler/build_training_datasets.py

echo "============================================================"
echo "🛠️ 2. THIẾT LẬP MÔI TRƯỜNG K2 + LHOTSE + ICEFALL (WSL2)"
echo "============================================================"
mkdir -p "$WORK_DIR"
if [ ! -d "$VENV" ]; then
    uv venv --python 3.11 "$VENV"
    source "$VENV/bin/activate"
    uv pip install --upgrade pip setuptools wheel
    # Cài đặt PyTorch 2.4 + CUDA 12.1 để tương thích hoàn toàn với prebuilt binary wheel của k2-fsa
    uv pip install torch==2.4.0 torchaudio==2.4.0 --index-url https://download.pytorch.org/whl/cu121
    uv pip install k2==1.24.4.dev20240725+cuda12.1.torch2.4.0 -f https://k2-fsa.github.io/k2/cuda.html
    uv pip install lhotse sentencepiece soundfile librosa onnx onnxruntime kaldifeat-linux-x64 || true
    uv pip install kaldialign tensorboard typeguard
else
    source "$VENV/bin/activate"
fi

if [ ! -d "$ICEFALL_DIR" ]; then
    git clone --depth 1 https://github.com/k2-fsa/icefall.git "$ICEFALL_DIR"
    uv pip install -r "$ICEFALL_DIR/requirements.txt"
fi
export PYTHONPATH="$ICEFALL_DIR:$PYTHONPATH"

if [ ! -f "$PRETRAINED_PT" ]; then
    echo "[*] Tải Pretrained Streaming Zipformer checkpoint..."
    wget -c -O "$PRETRAINED_PT" "$PRETRAINED_URL"
fi

echo "============================================================"
echo "⚙️ 3. TẠO BPE 300 TOKENS & 80-DIM FBANK (SPEED PERTURB 3X)"
echo "============================================================"
python3 "$ROOT_DIR/prepare_asr_data.py"

echo "============================================================"
echo "🔥 4. FINE-TUNE STREAMING ZIPFORMER TRÊN RTX 5070 Ti"
echo "============================================================"
EXP_DIR="$WORK_DIR/exp_streaming_hmong_vn"
cd "$ICEFALL_DIR/egs/librispeech/ASR"

python3 ./zipformer/finetune.py \
    --world-size 1 \
    --num-epochs 45 \
    --start-epoch 1 \
    --use-fp16 1 \
    --causal 1 \
    --chunk-size "16,32,64,-1" \
    --left-context-frames "64,128,256,-1" \
    --do-finetune 1 \
    --use-mux 0 \
    --init-modules "encoder" \
    --finetune-ckpt "$PRETRAINED_PT" \
    --bpe-model "$ROOT_DIR/data/lang_bpe_300/bpe.model" \
    --exp-dir "$EXP_DIR" \
    --manifest-dir "$ROOT_DIR/data/fbank" \
    --base-lr 0.0025 \
    --max-duration 350

echo "============================================================"
echo "📦 5. XUẤT BỘ 3 FILE STREAMING ONNX CHO APP MONGLINK"
echo "============================================================"
python3 ./zipformer/export-onnx-streaming.py \
    --tokens "$ROOT_DIR/data/lang_bpe_300/tokens.txt" \
    --use-averaged-model 1 \
    --epoch 45 \
    --avg 10 \
    --exp-dir "$EXP_DIR" \
    --chunk-size 16 \
    --left-context-frames 128

mkdir -p "$ROOT_DIR/onnx_release"
cp "$EXP_DIR"/*.onnx "$ROOT_DIR/onnx_release/"
cp "$ROOT_DIR/data/lang_bpe_300/tokens.txt" "$ROOT_DIR/onnx_release/"
cp "$ROOT_DIR/data/lang_bpe_300/bpe.model" "$ROOT_DIR/onnx_release/"
echo "[✓] HOÀN TẤT! Bộ model Streaming Zipformer ONNX nằm tại: $ROOT_DIR/onnx_release/"

