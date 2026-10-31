#!/usr/bin/env bash
# Chạy lệnh trong venv xử lý:  bash run.sh python process.py --limit 3
export PATH="$HOME/.local/bin:$PATH"
source "$HOME/venvs/vov4_proc/bin/activate"
cd "$(dirname "${BASH_SOURCE[0]}")"
export PYTHONUNBUFFERED=1
"$@"

