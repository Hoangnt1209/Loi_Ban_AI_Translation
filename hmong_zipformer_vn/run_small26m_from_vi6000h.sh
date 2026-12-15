#!/usr/bin/env bash
set -euo pipefail
source /home/adaptive/venvs/zipformer_vn/bin/activate
cd /mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn

export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2
export TORCH_CUDNN_V8_API_DISABLED=1
export CUDA_MODULE_LOADING=LAZY
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

BASE="/home/adaptive/zipformer_hmong_vn_work"
FBANK_V12="$BASE/fbank_v12_reverb_daw"
EXP_SM="$BASE/exp_small26m_vi6000h"
rm -rf "$EXP_SM"
mkdir -p "$EXP_SM"

echo "=== [1/3] Training Hmong Zipformer2-Small 23M (Transfer from Zipformer-30M-6000h, 4 epochs, max-dur=280) ==="
python3 -u train_zipformer_v2.py     --finetune-ckpt "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/pretrained_vi6000h_small.pt"     --manifest-dir "$FBANK_V12"     --exp-dir "$EXP_SM"     --metrics-csv "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/metrics_small26m_vi6000h.csv"     --num-encoder-layers "2,2,2,2,2,2"     --encoder-dim "192,256,256,256,256,256"     --feedforward-dim "512,768,768,768,768,768"     --encoder-unmasked-dim "192,192,192,192,192,192"     --enable-musan True     --musan-snr -2 15     --enable-heavy-reverb-aug     --enable-v8-field-aug     --max-duration 280     --num-buckets 30     --num-workers 2     --start-epoch 1     --num-epochs 4     --base-lr 0.0006     --lr-batches 10000     --lr-epochs 3     --skip-best-checkpoint-copies

echo "=== [2/3] Weight-Averaging Epochs 2, 3, 4 -> epoch-99.pt ==="
python3 - <<'PY'
import torch
from pathlib import Path
exp = Path("/home/adaptive/zipformer_hmong_vn_work/exp_small26m_vi6000h")
ckpts = [torch.load(exp / f"epoch-{e}.pt", map_location="cpu", weights_only=False)["model"] for e in (2, 3, 4)]
avg = {}
for k, v0 in ckpts[0].items():
    if v0.is_floating_point():
        avg[k] = (sum(c[k].float() for c in ckpts) / len(ckpts)).to(v0.dtype)
    else:
        avg[k] = ckpts[-1][k]
torch.save({"model": avg}, exp / "epoch-99.pt")
print("[✓] Saved Small23M avg(2,3,4) -> epoch-99.pt")
PY

echo "=== [3/3] Exporting Hmong Zipformer2-Small 23M ONNX INT8 ==="
ICE="/home/adaptive/zipformer_hmong_vn_work/icefall"
TOK="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/tokens.txt"
export CUDA_VISIBLE_DEVICES=""
export PYTHONPATH="$ICE:$ICE/egs/librispeech/ASR/zipformer:${PYTHONPATH:-}"

for TAG_EP in "small23m_ep4:4" "small23m_avg3:99"; do
    TAG="${TAG_EP%%:*}"
    EP="${TAG_EP##*:}"
    OUT="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release_${TAG}"
    mkdir -p "$OUT"
    python3 "$ICE/egs/librispeech/ASR/zipformer/export-onnx-streaming.py"         --tokens "$TOK" --use-averaged-model 0 --epoch "$EP" --avg 1         --exp-dir "$EXP_SM"         --num-encoder-layers "2,2,2,2,2,2" --downsampling-factor "1,2,4,8,4,2"         --feedforward-dim "512,768,768,768,768,768" --num-heads "4,4,4,8,4,4"         --encoder-dim "192,256,256,256,256,256" --query-head-dim 32 --value-head-dim 12         --pos-head-dim 4 --pos-dim 48 --encoder-unmasked-dim "192,192,192,192,192,192"         --cnn-module-kernel "31,31,15,15,15,31" --decoder-dim 512 --joiner-dim 512         --causal True --chunk-size 16 --left-context-frames 128 --fp16 True
    cp -f "$EXP_SM/encoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/encoder.int8.onnx"
    cp -f "$EXP_SM/decoder-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/decoder.int8.onnx"
    cp -f "$EXP_SM/joiner-epoch-${EP}-avg-1-chunk-16-left-128.int8.onnx" "$OUT/joiner.int8.onnx"
    cp -f "$TOK" "$OUT/tokens.txt"
    ls -lh "$OUT"
    echo "[✓] Exported $OUT"
done
