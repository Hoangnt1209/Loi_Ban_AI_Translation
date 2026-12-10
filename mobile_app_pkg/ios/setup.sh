#!/bin/bash
# Fetches what the iOS app needs but git does not hold (both folders are in .gitignore):
#   vendor/  llama.cpp, sherpa-onnx and onnxruntime frameworks for iOS (pinned, checksummed)
#   models/  the four models, taken from the Android release APK so both apps ship the same files
#
# usage: ./setup.sh <path/to/LoiBan.apk> [--simulator]
#   --simulator  also build llama.cpp from source so the app runs in the iPhone simulator (~15 min)
set -euo pipefail
cd "$(dirname "$0")"

LLAMA_TAG=b13132
SHERPA_VER=1.13.8  # 2.0.x garbles the Vietnamese zipformer (same as the web server: 1.13.8)
SHERPA_SHA=6b8e769cb153343270fdccbe92e3b3db0d1c421d67fa0989ab01fdf5b2fcf2de
ORT_VER=1.28.2

APK="${1:-}"
[ -f "$APK" ] || { echo "usage: $0 <path/to/LoiBan.apk> [--simulator]"; exit 1; }

fetch() {  # url dest-dir [sha256]
  local tmp; tmp=$(mktemp -d)
  curl -fsSL -o "$tmp/f.zip" "$1"
  if [ -n "${3:-}" ]; then echo "$3  $tmp/f.zip" | shasum -a 256 -c -; fi
  mkdir -p "$2" && unzip -q -o "$tmp/f.zip" -d "$2" && rm -rf "$tmp"
}

if [ ! -d vendor/sherpa/sherpa-onnx.xcframework ]; then
  fetch "https://github.com/k2-fsa/sherpa-onnx/releases/download/xcframework/sherpa-onnx-v${SHERPA_VER}-ios-static.xcframework.zip" vendor/sherpa "$SHERPA_SHA"
fi
if [ ! -d vendor/ort/onnxruntime.xcframework ]; then
  fetch "https://github.com/csukuangfj/onnxruntime-libs/releases/download/v${ORT_VER}/onnxruntime-ios-static-xcframework-${ORT_VER}.xcframework.zip" vendor/ort
fi
if [ "${2:-}" = "--simulator" ]; then
  rm -rf vendor/src/llama.cpp
  git clone -q --depth 1 --branch "$LLAMA_TAG" https://github.com/ggml-org/llama.cpp.git vendor/src/llama.cpp
  (cd vendor/src/llama.cpp && ./build-xcframework.sh ios-sim ios-device)
  rm -rf vendor/llama && mkdir -p vendor/llama && cp -R vendor/src/llama.cpp/build-apple/llama.xcframework vendor/llama/
elif [ ! -d vendor/llama/llama.xcframework ]; then
  fetch "https://github.com/ggml-org/llama.cpp/releases/download/${LLAMA_TAG}/llama-${LLAMA_TAG}-xcframework.zip" vendor/llama
  mv vendor/llama/build-apple/llama.xcframework vendor/llama/ && rm -rf vendor/llama/build-apple
fi

# Models: same files as the APK (assets/models/*.gguf, zipformer, zipformer_vi, vits); files the iOS app
# does not use (espeak data, fp32 duplicates, RNN-LM) are left out to keep the app smaller.
tmp=$(mktemp -d)
unzip -q -o "$APK" 'assets/models/*.gguf' 'assets/zipformer/*' 'assets/zipformer_vi/*' 'assets/vits/*' -d "$tmp"
rm -rf models && mkdir -p models/llm models/zipformer models/zipformer_vi models/vits
cp "$tmp"/assets/models/hmong-hy-mt3-*.gguf models/llm/
cp "$tmp"/assets/zipformer/{encoder.int8.onnx,decoder.int8.onnx,joiner.int8.onnx,tokens.txt} models/zipformer/
cp "$tmp"/assets/zipformer_vi/{encoder.onnx,decoder.onnx,joiner.onnx,tokens.txt} models/zipformer_vi/
cp "$tmp"/assets/vits/{model.onnx,tokens.txt} models/vits/
for f in models/*/tokens.txt; do tr -d '\r' < "$f" > "$f.tmp" && mv "$f.tmp" "$f"; done
rm -rf "$tmp"
ls -lR models | grep -v '^total'
echo "Done. Open LoiBan.xcodeproj in Xcode."
