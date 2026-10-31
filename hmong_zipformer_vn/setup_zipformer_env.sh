#!/usr/bin/env bash
set -e
export PATH="$HOME/.local/bin:$PATH"
VENV="$HOME/venvs/zipformer_vn"
WORK_DIR="$HOME/zipformer_hmong_vn_work"
mkdir -p "$WORK_DIR"
if [ ! -d "$VENV" ]; then
    uv venv --python 3.10 "$VENV"
fi
source "$VENV/bin/activate"
uv pip install --index-url https://download.pytorch.org/whl/cu128 torch torchaudio
uv pip install lhotse sentencepiece soundfile librosa onnx onnxruntime kaldialign tensorboard typeguard
if [ ! -d "$WORK_DIR/icefall" ]; then
    git clone --depth 1 https://github.com/k2-fsa/icefall.git "$WORK_DIR/icefall"
fi
PRETRAINED_PT="$WORK_DIR/pretrained_streaming.pt"
PRETRAINED_URL="https://huggingface.co/Zengwei/icefall-asr-librispeech-streaming-zipformer-2023-05-17/resolve/main/exp/pretrained.pt"
if [ ! -f "$PRETRAINED_PT" ]; then
    wget -c -O "$PRETRAINED_PT" "$PRETRAINED_URL"
fi
echo "[✓] Setup zipformer_vn venv, icefall, and pretrained_streaming.pt done!"

