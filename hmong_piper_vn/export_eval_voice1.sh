#!/usr/bin/env bash
# Export checkpoints of a voice-1 run to ONNX and synthesize eval_sentences.txt at length_scale 1.0 and 1.15.
#   RUN=~/piper_runs/voice1_ft9h bash export_eval_voice1.sh 999 974 /path/epoch=1999-val_mel=0.4006.ckpt
#   (epoch numbers of $RUN checkpoints, or a .ckpt path; the tag is the epoch number from the file name)
# Output: $OUT/e<ep>.onnx(+.json), $OUT/e<ep>_<i>.wav (1.0), $OUT/e<ep>ls_<i>.wav (1.15).
# Then score: python eval_tts_mms.py --wav-dir $OUT e<ep> e<ep>ls
# CRLF after a Windows checkout:  tr -d '\r' < export_eval_voice1.sh | bash -s -- <epochs>
set -euo pipefail
HERE="${HERE:-/mnt/d/Data4Life/Loi_Ban_AI_Translation/hmong_piper_vn}"
RUN="${RUN:?set RUN to the run directory}"
OUT="${OUT:-$RUN/eval}"
mkdir -p "$OUT"
source "$HOME/venvs/piper1/bin/activate"
cd "$HOME/piper_build/piper1-gpl"
for ep in "$@"; do
  if [ -f "$ep" ]; then  # a .ckpt path (e.g. the previous run's best, as the baseline)
    CK="$ep"; ep=$(basename "$CK" | sed -E 's/^epoch=([0-9]+).*/\1/')
  else
    ep=$((10#$ep))
    CK=$(ls "$RUN"/lightning_logs/version_*/checkpoints/epoch="$ep"-*.ckpt | head -1)
  fi
  CUDA_VISIBLE_DEVICES= python3 -m piper.train.export_onnx --checkpoint "$CK" --output-file "$OUT/e$ep.onnx" 2>&1 | tail -1
  cp "$RUN/config.json" "$OUT/e$ep.onnx.json"
  i=0
  while IFS= read -r line; do
    i=$((i+1))
    echo "$line" | python3 -m piper -m "$OUT/e$ep.onnx" -f "$OUT/e${ep}_$i.wav"
    echo "$line" | python3 -m piper -m "$OUT/e$ep.onnx" --length-scale 1.15 -f "$OUT/e${ep}ls_$i.wav"
  done < <(tr -d '\r' < "$HERE/eval_sentences.txt")
done
ls "$OUT"
