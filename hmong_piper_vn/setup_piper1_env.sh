#!/usr/bin/env bash
# Môi trường train Piper bản mới (OHF-Voice/piper1-gpl) trong WSL2 + GPU (RTX 50xx cần torch cu128).
# Chạy trong WSL:  bash setup_piper1_env.sh   (nếu file bị CRLF: tr -d '\r' < setup_piper1_env.sh | bash)
set -e
export PATH="$HOME/.local/bin:$PATH"
BUILD="$HOME/piper_build"
VENV="$HOME/venvs/piper1"
CKPT_DIR="$HOME/piper_ckpt/vi_VN-vais1000-medium"

command -v cmake >/dev/null && command -v ninja >/dev/null || {
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq build-essential cmake ninja-build
}
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh

mkdir -p "$BUILD"
[ -d "$BUILD/piper1-gpl" ] || git clone --depth 1 https://github.com/OHF-Voice/piper1-gpl.git "$BUILD/piper1-gpl"

[ -d "$VENV" ] || uv venv --python 3.11 "$VENV"
source "$VENV/bin/activate"
uv pip install --index-url https://download.pytorch.org/whl/cu128 torch torchaudio
cd "$BUILD/piper1-gpl"
uv pip install -e '.[train]'
uv pip install pip setuptools wheel cython scikit-build
bash ./build_monotonic_align.sh
python3 setup.py build_ext --inplace

# Checkpoint gốc tiếng Việt (giọng 1 người, medium, 22.05 kHz, CC BY 4.0)
mkdir -p "$CKPT_DIR"
B="https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/vi/vi_VN/vais1000/medium"
[ -s "$CKPT_DIR/base.ckpt" ] || wget -q -c -O "$CKPT_DIR/base.ckpt" "$B/epoch=1499-step=90000.ckpt"
wget -q -O "$CKPT_DIR/config.json" "$B/config.json"
wget -q -O "$CKPT_DIR/MODEL_CARD" "$B/MODEL_CARD"

python3 - <<'EOF'
import torch, piper.train
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")
EOF
ls -la "$CKPT_DIR"
echo "OK -> source $VENV/bin/activate"
