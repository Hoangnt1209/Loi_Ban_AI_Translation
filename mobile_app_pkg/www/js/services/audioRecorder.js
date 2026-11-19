import { settingsService } from './settingsService.js';

/**
 * js/services/audioRecorder.js
 * Captures real microphone stream via Web Audio API,
 * animates waveform via AnalyserNode,
 * and encodes pure 16kHz mono 16-bit PCM WAV for Whisper AI / Zipformer backend.
 * Includes Voice Activity Detection (VAD) for automatic hands-free completion.
 */

function writeString(view, offset, string) {
  for (let i = 0; i < string.length; i++) {
    view.setUint8(offset + i, string.charCodeAt(i));
  }
}

function resampleAudio(audioBuffer, fromSampleRate, toSampleRate = 16000) {
  if (fromSampleRate === toSampleRate) return audioBuffer;
  const ratio = fromSampleRate / toSampleRate;
  const newLength = Math.round(audioBuffer.length / ratio);
  const result = new Float32Array(newLength);
  for (let i = 0; i < newLength; i++) {
    const originalIndex = i * ratio;
    const index1 = Math.floor(originalIndex);
    const index2 = Math.min(index1 + 1, audioBuffer.length - 1);
    const weight = originalIndex - index1;
    result[i] = audioBuffer[index1] * (1 - weight) + audioBuffer[index2] * weight;
  }
  return result;
}

function encodeWavBlob(samples, sampleRate = 16000) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);

  // RIFF header
  writeString(view, 0, 'RIFF');
  view.setUint32(4, 36 + samples.length * 2, true);
  writeString(view, 8, 'WAVE');

  // fmt chunk
  writeString(view, 12, 'fmt ');
  view.setUint32(16, 16, true);          // SubChunk1Size (16 for PCM)
  view.setUint16(20, 1, true);           // AudioFormat (1 = PCM)
  view.setUint16(22, 1, true);           // NumChannels (1 = Mono)
  view.setUint32(24, sampleRate, true);  // SampleRate
  view.setUint32(28, sampleRate * 2, true); // ByteRate (SampleRate * NumChannels * BitsPerSample/8)
  view.setUint16(32, 2, true);           // BlockAlign (NumChannels * BitsPerSample/8)
  view.setUint16(34, 16, true);          // BitsPerSample (16 bits)

  // data chunk
  writeString(view, 36, 'data');
  view.setUint32(40, samples.length * 2, true);

  // PCM data conversion
  let offset = 44;
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
    offset += 2;
  }

  return new Blob([view], { type: 'audio/wav' });
}

export class AudioRecorder {
  constructor() {
    this.mediaStream = null;
    this.audioContext = null;
    this.analyser = null;
    this.sourceNode = null;
    this.processorNode = null;
    this.silenceGain = null;
    this.animationFrameId = null;
    this.isRecording = false;
    this.pcmChunks = [];
    this.startPromise = null;
    this.startTime = 0;
    this.hasSpoken = false;
    this.lastSpeechTime = 0;
    this.onAutoStopCallback = null;
  }

  triggerHaptic() {
    if (!settingsService.getSettings().haptics) return;
    if (typeof navigator !== 'undefined' && 'vibrate' in navigator) {
      try {
        navigator.vibrate(30);
      } catch (e) {}
    }
  }

  cleanupStream() {
    if (this.mediaStream) {
      try {
        this.mediaStream.getTracks().forEach((t) => t.stop());
      } catch (e) {}
      this.mediaStream = null;
    }
  }

  cleanupNodes() {
    if (this.sourceNode) {
      try { this.sourceNode.disconnect(); } catch (e) {}
      this.sourceNode = null;
    }
    if (this.processorNode) {
      try { this.processorNode.disconnect(); } catch (e) {}
      this.processorNode = null;
    }
    if (this.silenceGain) {
      try { this.silenceGain.disconnect(); } catch (e) {}
      this.silenceGain = null;
    }
    if (this.analyser) {
      try { this.analyser.disconnect(); } catch (e) {}
      this.analyser = null;
    }
  }

  async start(onDataCallback, onAutoStop = null) {
    if (this.isRecording) return this.startPromise;
    this.isRecording = true;
    this.pcmChunks = [];
    this.startTime = Date.now();
    this.hasSpoken = false;
    this.lastSpeechTime = Date.now();
    this.onAutoStopCallback = onAutoStop;
    this.triggerHaptic();

    this.startPromise = (async () => {
      try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
          console.warn('[AudioRecorder] getUserMedia is not supported');
          this.isRecording = false;
          return false;
        }

        this.mediaStream = await navigator.mediaDevices.getUserMedia({
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
          },
        });

        // If cancel/stop was called while awaiting getUserMedia
        if (!this.isRecording) {
          this.cleanupStream();
          return false;
        }

        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        this.audioContext = new AudioCtx();
        if (this.audioContext.state === 'suspended') {
          await this.audioContext.resume();
        }

        // 1. Analyser Node for live visual waveforms
        this.analyser = this.audioContext.createAnalyser();
        this.analyser.fftSize = 64;

        this.sourceNode = this.audioContext.createMediaStreamSource(this.mediaStream);
        this.sourceNode.connect(this.analyser);

        // 2. Real PCM recording using ScriptProcessorNode
        // universally supported in Edge, Chrome, Safari, Android
        this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1);
        this.processorNode.onaudioprocess = (e) => {
          if (!this.isRecording) return;
          const input = e.inputBuffer.getChannelData(0);
          this.pcmChunks.push(new Float32Array(input));

          // 3. Real-time Voice Activity Detection (VAD)
          let sum = 0;
          for (let i = 0; i < input.length; i++) {
            sum += input[i] * input[i];
          }
          const rms = Math.sqrt(sum / input.length);

          const now = Date.now();
          if (rms > 0.018) {
            this.hasSpoken = true;
            this.lastSpeechTime = now;
          } else if (this.hasSpoken && (now - this.lastSpeechTime > 1200)) {
            // User paused for > 1.2 seconds after speaking
            if (this.onAutoStopCallback && this.isRecording) {
              console.log('[VAD] Phát hiện ngưng nói (1.2s im lặng), tự động gửi dịch!');
              const cb = this.onAutoStopCallback;
              this.onAutoStopCallback = null;
              cb();
            }
          }
        };

        // Connect through silent gain to destination to keep processor alive
        this.silenceGain = this.audioContext.createGain();
        this.silenceGain.gain.value = 0.0;
        this.sourceNode.connect(this.processorNode);
        this.processorNode.connect(this.silenceGain);
        this.silenceGain.connect(this.audioContext.destination);

        const bufferLength = this.analyser.frequencyBinCount;
        const dataArray = new Uint8Array(bufferLength);

        const sample = () => {
          if (!this.isRecording) return;
          this.analyser.getByteFrequencyData(dataArray);
          if (onDataCallback) {
            onDataCallback(dataArray);
          }
          this.animationFrameId = requestAnimationFrame(sample);
        };

        sample();
        console.log('[*] AudioRecorder: Đang thu âm microphone thật, AudioContext SR =', this.audioContext.sampleRate);
        return true;
      } catch (err) {
        console.warn('Microphone permission denied or unavailable:', err);
        this.isRecording = false;
        this.cleanupNodes();
        this.cleanupStream();
        return false;
      }
    })();

    return this.startPromise;
  }

  async cancel() {
    if (!this.isRecording) return;
    this.isRecording = false;
    this.onAutoStopCallback = null;
    this.triggerHaptic();

    if (this.startPromise) {
      try { await this.startPromise; } catch (e) {}
      this.startPromise = null;
    }
    if (this.animationFrameId) {
      cancelAnimationFrame(this.animationFrameId);
      this.animationFrameId = null;
    }
    this.cleanupNodes();
    if (this.audioContext && this.audioContext.state !== 'closed') {
      try { await this.audioContext.close(); } catch (e) {}
      this.audioContext = null;
    }
    this.cleanupStream();
    this.pcmChunks = [];
  }

  async stop() {
    if (!this.isRecording) return null;
    this.isRecording = false;
    this.onAutoStopCallback = null;
    this.triggerHaptic();

    if (this.startPromise) {
      try { await this.startPromise; } catch (e) {}
      this.startPromise = null;
    }

    // Ensure at least 350ms to allow sound buffers to collect
    const elapsed = Date.now() - this.startTime;
    if (elapsed < 350) {
      await new Promise((r) => setTimeout(r, 350 - elapsed));
    }

    if (this.animationFrameId) {
      cancelAnimationFrame(this.animationFrameId);
      this.animationFrameId = null;
    }

    this.cleanupNodes();

    const currentSampleRate = this.audioContext ? this.audioContext.sampleRate : 44100;
    if (this.audioContext && this.audioContext.state !== 'closed') {
      try { await this.audioContext.close(); } catch (e) {}
      this.audioContext = null;
    }

    this.cleanupStream();

    // Process recorded PCM
    if (this.pcmChunks.length === 0) {
      console.warn('[!] AudioRecorder: Không thu nhận được mẫu âm thanh nào');
      return null;
    }

    // Flatten all chunks into single Float32Array
    let totalSamples = 0;
    for (let c of this.pcmChunks) {
      totalSamples += c.length;
    }
    if (totalSamples < 1200) {
      console.warn('[!] AudioRecorder: Dữ liệu âm thanh quá ngắn (< 1200 samples)');
      return null;
    }

    const fullBuffer = new Float32Array(totalSamples);
    let offset = 0;
    for (let c of this.pcmChunks) {
      fullBuffer.set(c, offset);
      offset += c.length;
    }

    console.log(`[*] AudioRecorder: Thu được ${fullBuffer.length} samples (${(fullBuffer.length / currentSampleRate).toFixed(2)}s)`);

    // Resample to 16,000 Hz for Zipformer / Whisper AI
    const resampled = resampleAudio(fullBuffer, currentSampleRate, 16000);

    // Encode to real standard WAV Blob
    const wavBlob = encodeWavBlob(resampled, 16000);
    console.log(`[✓] AudioRecorder: Tạo WAV Blob 16kHz mono thành công (${wavBlob.size} bytes)`);
    return wavBlob;
  }
}

export const audioRecorder = new AudioRecorder();
