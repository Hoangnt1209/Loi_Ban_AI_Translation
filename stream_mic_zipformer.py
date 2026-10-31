import sys
import os
import time
import queue
import sounddevice as sd
import numpy as np
import sherpa_onnx

sys.stdout.reconfigure(encoding='utf-8')

MODEL_DIR = 'sherpa-onnx-zipformer-vi-30M-int8-2026-02-09'

print("=" * 65)
print("🎙️ KHỞI TẠO HỆ THỐNG STREAMING ASR TIẾNG VIỆT (ZIPFORMER ONNX)")
print("=" * 65)

# 1. Khởi tạo Recognizer
encoder_path = os.path.join(MODEL_DIR, 'encoder.int8.onnx')
decoder_path = os.path.join(MODEL_DIR, 'decoder.onnx')
joiner_path = os.path.join(MODEL_DIR, 'joiner.int8.onnx')
tokens_path = os.path.join(MODEL_DIR, 'tokens.txt')

if not os.path.exists(encoder_path):
    print(f"❌ Không tìm thấy model tại {MODEL_DIR}")
    sys.exit(1)

print("[*] Đang tải mô hình Zipformer INT8 vào RAM...")
recognizer = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=encoder_path,
    decoder=decoder_path,
    joiner=joiner_path,
    tokens=tokens_path,
    num_threads=2,
    sample_rate=16000,
    feature_dim=80,
    decoding_method='greedy_search'
)
print("[✓] Mô hình Zipformer đã sẵn sàng!")

# 2. Cấu hình Microphone & Audio Queue
SAMPLE_RATE = 16000
BLOCK_DURATION_MS = 100  # Mỗi block 100ms
BLOCK_SIZE = int(SAMPLE_RATE * (BLOCK_DURATION_MS / 1000))
audio_queue = queue.Queue()

def audio_callback(indata, frames, time_info, status):
    if status:
        print(f"Lỗi audio: {status}", file=sys.stderr)
    audio_queue.put(indata.copy().flatten())

# Ngưỡng năng lượng để phát hiện tiếng nói (VAD đơn giản nhưng cực nhạy và nhẹ)
SILENCE_THRESHOLD = 0.005
SILENCE_DURATION_SEC = 0.7  # Im lặng 0.7s coi như dứt câu
DECODE_INTERVAL_SEC = 0.25   # Cứ 250ms giải mã 1 lần để tạo hiệu ứng streaming

speech_buffer = []
silence_frames = 0
is_speaking = False
last_decode_time = time.time()
last_text = ""

input_device = sd.query_devices(kind='input')
print(f"[*] Thiết bị thu âm: {input_device['name']}")
print("\n" + "=" * 65)
print("🚀 HỆ THỐNG ĐÃ SẴN SÀNG! HÃY NÓI VÀO MICRO CỦA BẠN")
print("👉 Bạn nói tới đâu, chữ sẽ bay ra màn hình tới đó theo thời gian thực.")
print("👉 Dừng nói 0.7s máy sẽ chốt câu. Bấm Ctrl+C để thoát.")
print("=" * 65 + "\n")

try:
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype='float32',
                         blocksize=BLOCK_SIZE, callback=audio_callback):
        while True:
            chunk = audio_queue.get()
            rms = np.sqrt(np.mean(chunk**2))

            if rms > SILENCE_THRESHOLD:
                if not is_speaking:
                    is_speaking = True
                    speech_buffer = []
                    last_text = ""
                speech_buffer.extend(chunk)
                silence_frames = 0
            else:
                if is_speaking:
                    speech_buffer.extend(chunk)
                    silence_frames += 1
                    # Khi im lặng đủ lâu -> Chốt câu
                    if (silence_frames * BLOCK_DURATION_MS / 1000) >= SILENCE_DURATION_SEC:
                        if len(speech_buffer) >= int(SAMPLE_RATE * 0.4): # Bỏ qua tiếng tặc lưỡi ngắn < 0.4s
                            stream = recognizer.create_stream()
                            stream.accept_waveform(SAMPLE_RATE, np.array(speech_buffer, dtype=np.float32))
                            recognizer.decode_stream(stream)
                            final_text = stream.result.text.strip()
                            if final_text:
                                sys.stdout.write(f"\r\033[K✅ [XONG]: {final_text}\n")
                                sys.stdout.flush()
                        is_speaking = False
                        speech_buffer = []
                        last_text = ""
                        continue

            # Hiệu ứng Streaming: Giải mã liên tục khi đang nói
            now = time.time()
            if is_speaking and (now - last_decode_time >= DECODE_INTERVAL_SEC) and len(speech_buffer) > 1600:
                last_decode_time = now
                stream = recognizer.create_stream()
                stream.accept_waveform(SAMPLE_RATE, np.array(speech_buffer, dtype=np.float32))
                recognizer.decode_stream(stream)
                current_text = stream.result.text.strip()
                if current_text and current_text != last_text:
                    last_text = current_text
                    sys.stdout.write(f"\r\033[K⏳ [Đang nói...]: {current_text}")
                    sys.stdout.flush()

except KeyboardInterrupt:
    print("\n\n[✓] Đã dừng thử nghiệm microphone.")
except Exception as e:
    print(f"\n❌ Lỗi: {e}")

