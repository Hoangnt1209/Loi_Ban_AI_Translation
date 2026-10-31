# -*- coding: utf-8 -*-
import os
import sys
import torch
import torchaudio
import sherpa_onnx
import soundfile as sf

sys.stdout.reconfigure(encoding='utf-8')

model_dir = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release"
recognizer = sherpa_onnx.OnlineRecognizer.from_transducer(
    tokens=os.path.join(model_dir, "tokens.txt"),
    encoder=os.path.join(model_dir, "encoder.int8.onnx"),
    decoder=os.path.join(model_dir, "decoder.int8.onnx"),
    joiner=os.path.join(model_dir, "joiner.int8.onnx"),
    num_threads=2,
    sample_rate=16000,
    feature_dim=80,
    decoding_method="greedy_search",
)

for f in ["debug_spk0_len1.0.wav", "debug_spk0_len1.3.wav", "debug_spk1_len1.0.wav", "debug_spk1_len1.3.wav"]:
    full_path = f"/mnt/c/Users/Admin/Documents/learn/voice_recognition/{f}"
    if not os.path.exists(full_path):
        continue
    
    data, sr = sf.read(full_path, dtype="float32")
    audio = torch.from_numpy(data)
    audio_16k = torchaudio.functional.resample(audio, sr, 16000).numpy()
    
    stream = recognizer.create_stream()
    stream.accept_waveform(16000, audio_16k)
    stream.input_finished()
    while recognizer.is_ready(stream):
        recognizer.decode_stream(stream)
    res = recognizer.get_result(stream)
    text = res.text if hasattr(res, "text") else str(res)
    print(f"{f}: {text}")
