#!/usr/bin/env bash
# Tạo môi trường xử lý audio (WSL2 + GPU). Chạy:  bash setup_env.sh
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"
export PATH="$HOME/.local/bin:$PATH"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
# venv đặt trong home WSL (ext4) cho nhanh, không để trên /mnt/c
VENV="$HOME/venvs/vov4_proc"
uv venv --python 3.11 "$VENV"
source "$VENV/bin/activate"
uv pip install --index-url https://download.pytorch.org/whl/cu128 torch torchaudio
uv pip install demucs soundfile numpy scipy tqdm ctc-segmentation unidecode requests beautifulsoup4 mutagen transformers
python - <<'EOF'
import torch, torchaudio, soundfile
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), "torchaudio", torchaudio.__version__)
print("soundfile formats has MP3:", "MP3" in soundfile.available_formats())
EOF
echo "OK -> source $VENV/bin/activate"
