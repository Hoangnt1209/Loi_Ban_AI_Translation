#!/usr/bin/env bash
# Train giọng 1 (người dẫn VOV4) bằng Piper bản mới (piper1-gpl), phoneme_type=text, warm-start từ vi_VN vais1000 medium.
# Chạy trong WSL (cần setup_piper1_env.sh trước):
#   bash train_voice1.sh smoke     # 8 bước trên CPU, kiểm tra quy trình
#   bash train_voice1.sh full      # train thật trên GPU (mặc định 2000 epoch, theo docs/TRAINING.md cho < ~5 giờ audio)
# File bị CRLF khi checkout trên Windows thì chạy:  tr -d '\r' < train_voice1.sh | bash -s -- full
set -euo pipefail
MODE="${1:-smoke}"
# HERE / DATA / BASE override qua biến môi trường (máy khác, hoặc fine-tune tiếp: BASE=<ckpt tốt nhất của run trước>)
HERE="${HERE:-/mnt/d/Data4Life/Loi_Ban_AI_Translation/hmong_piper_vn}"
DATA="${DATA:-$HERE/dataset_voice1}"
BASE="${BASE:-$HOME/piper_ckpt/vi_VN-vais1000-medium/base.ckpt}"
RUN="${RUN:-$HOME/piper_runs/voice1_$MODE}"
MAX_EPOCHS="${MAX_EPOCHS:-2000}"
BATCH="${BATCH:-16}"
# validation mỗi VAL_EVERY epoch; last.ckpt ghi mỗi 5 epoch (train_fit.py)
VAL_EVERY="${VAL_EVERY:-25}"

source "$HOME/venvs/piper1/bin/activate"
cd "$HOME/piper_build/piper1-gpl"
mkdir -p "$RUN"
[ "$MODE" = smoke ] && rm -rf "$RUN/cache" "$RUN/lightning_logs"
# Bảng ký hiệu riêng: bảng mặc định thiếu đ và dấu chữ Việt (dấu mũ bị bỏ -> "ô" thành "o")
[ -s "$RUN/phonemes.json" ] || python3 "$HERE/make_phoneme_map.py" "$DATA/metadata.csv" "$RUN/phonemes.json"

COMMON=(
  --data.phonemes_path "$RUN/phonemes.json"
  --data.voice_name "hmong_voice1"
  --data.csv_path "$DATA/metadata.csv"
  --data.audio_dir "$DATA/wav"
  --data.espeak_voice vi
  --data.phoneme_type text
  --data.cache_dir "$RUN/cache"
  --data.config_path "$RUN/config.json"
  --model.sample_rate 22050
  --trainer.default_root_dir "$RUN"
)

if [ "$MODE" = smoke ]; then
  python3 -m piper.train fit "${COMMON[@]}" \
    --model.warmstart_ckpt "$BASE" --model.mos_metric none \
    --data.batch_size 4 --data.num_workers 2 \
    --trainer.accelerator cpu --trainer.max_steps 8 --trainer.limit_val_batches 1
else
  LAST="$(ls -t "$RUN"/lightning_logs/version_*/checkpoints/last.ckpt 2>/dev/null | head -1 || true)"
  if [ -n "$LAST" ]; then
    echo "[*] Resume từ $LAST"
    START=(--ckpt_path "$LAST")
  else
    START=(--model.warmstart_ckpt "$BASE")
  fi
  # mos_metric none: UTMOS (torch.hub tải code từ GitHub) chấm theo tiếng Anh -> chọn checkpoint theo val_mel + nghe
  python3 "$HERE/train_fit.py" fit "${COMMON[@]}" "${START[@]}" --model.mos_metric none \
    --data.batch_size "$BATCH" --data.num_workers 4 --data.num_test_examples 10 \
    --trainer.accelerator gpu --trainer.devices 1 --trainer.precision 16-mixed \
    --trainer.max_epochs "$MAX_EPOCHS" --trainer.check_val_every_n_epoch "$VAL_EVERY"
fi
python3 -c "import json;d=json.load(open('$RUN/config.json'));print('config:',d['phoneme_type'],len(d['phoneme_id_map']),'ký hiệu')"
ls "$RUN"
