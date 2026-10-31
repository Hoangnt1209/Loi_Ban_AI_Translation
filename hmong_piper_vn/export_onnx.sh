#!/usr/bin/env bash
# Xuất checkpoint Piper mới nhất sang file ONNX và sinh thử 4 câu tiếng Mông (Speaker 0 & Speaker 1)
set -e
ROOT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
source "$HOME/venvs/piper_vn/bin/activate"
TRAIN_WORK_DIR="$HOME/piper_hmong_vn_work"

CKPT="${1:-$(find "$TRAIN_WORK_DIR/lightning_logs" -name "*.ckpt" | sort -V | tail -n 1)}"
if [ -z "$CKPT" ]; then
    echo "[!] Chưa có checkpoint nào trong $TRAIN_WORK_DIR/lightning_logs"
    exit 1
fi

OUT_ONNX="$ROOT_DIR/hmong_male_vn.onnx"
echo "[*] Xuất $CKPT -> $OUT_ONNX"
python3 -m piper_train.export_onnx "$CKPT" "$OUT_ONNX"
cp "$TRAIN_WORK_DIR/config.json" "$OUT_ONNX.json"
echo "[✓] Hoàn tất: $OUT_ONNX và $OUT_ONNX.json"

