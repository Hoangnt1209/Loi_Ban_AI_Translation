# -*- coding: utf-8 -*-
"""
test_zipformer_onnx.py
Kiểm tra nhận dạng giọng nói Streaming Zipformer INT8 ONNX trên tập kiểm thử Chữ Mông Việt Nam
sử dụng thư viện sherpa-onnx.
"""

import os
import sys
import torch
import torchaudio
from lhotse import CutSet
import sherpa_onnx

def main():
    print("=== TEST NHẬN DẠNG STREAMING ZIPFORMER INT8 ONNX ===")
    
    # 1. Khởi tạo recognizer từ sherpa-onnx
    model_dir = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/onnx_release"
    encoder = os.path.join(model_dir, "encoder.int8.onnx")
    decoder = os.path.join(model_dir, "decoder.int8.onnx")
    joiner = os.path.join(model_dir, "joiner.int8.onnx")
    tokens = os.path.join(model_dir, "tokens.txt")
    
    print(f"Loading encoder: {encoder}")
    print(f"Loading decoder: {decoder}")
    print(f"Loading joiner:  {joiner}")
    print(f"Loading tokens:  {tokens}")
    
    recognizer = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=tokens,
        encoder=encoder,
        decoder=decoder,
        joiner=joiner,
        num_threads=2,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="greedy_search",
    )
    print("Recognizer loaded successfully!\n")
    
    # 2. Đọc 4 mẫu kiểm thử từ valid_cuts
    valid_cuts_path = "/home/adaptive/zipformer_hmong_vn_work/fbank/cuts_DEV.jsonl.gz"
    print(f"Loading test cuts from: {valid_cuts_path}")
    cuts = CutSet.from_file(valid_cuts_path)
    
    test_dir = "/home/adaptive/zipformer_hmong_vn_work/test_audio"
    os.makedirs(test_dir, exist_ok=True)
    
    count = 0
    for cut in cuts:
        if count >= 4:
            break
            
        # Lấy audio và ground truth text
        text = cut.supervisions[0].text if cut.supervisions else ""
        if not text:
            continue
            
        count += 1
        wav_path = os.path.join(test_dir, f"sample_{count}.wav")
        import soundfile as sf
        audio = cut.load_audio()
        if audio.ndim == 2:
            audio_data = audio[0]
        else:
            audio_data = audio
        sf.write(wav_path, audio_data, 16000)
        
        # Nhận dạng streaming
        stream = recognizer.create_stream()
        samples, sr = sf.read(wav_path, dtype="float32")
        
        # Giả lập streaming theo từng chunk (chunk size = 0.1s)
        chunk_size = int(sr * 0.1)
        for i in range(0, len(samples), chunk_size):
            chunk = samples[i : i + chunk_size]
            stream.accept_waveform(sr, chunk)
            while recognizer.is_ready(stream):
                recognizer.decode_stream(stream)
                
        # Flush
        stream.input_finished()
        while recognizer.is_ready(stream):
            recognizer.decode_stream(stream)
            
        result = recognizer.get_result(stream)
        hyp_text = result.text.strip() if hasattr(result, "text") else str(result).strip()
        
        print(f"--- MẪU KIỂM THỬ THỰC TẾ #{count} ---")
        print(f"Thời lượng audio: {len(samples)/sr:.2f} giây")
        print(f"GỐC (REF):  {text}")
        print(f"NHẬN (HYP): {hyp_text}")
        print("-" * 50)

if __name__ == "__main__":
    main()
