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

export function resampleForRecognition(samples, sampleRate) {
  if (sampleRate <= 16000) return resampleAudio(samples, sampleRate);

  // Apply the low-pass filter before reducing the sample rate to keep
  // frequencies above the speech model's Nyquist limit from folding back.
  const radius = Math.max(31, Math.round(31 * sampleRate / 48000));
  const cutoff = 2 * 7300 / sampleRate;
  const taps = new Float32Array(2 * radius + 1);
  let gain = 0;
  for (let i = 0; i < taps.length; i++) {
    const offset = i - radius;
    const sinc = offset === 0 ? cutoff : Math.sin(Math.PI * cutoff * offset) / (Math.PI * offset);
    taps[i] = sinc * (0.54 + 0.46 * Math.cos(Math.PI * offset / radius));
    gain += taps[i];
  }

  const ratio = sampleRate / 16000;
  const output = new Float32Array(Math.round(samples.length / ratio));
  if (Number.isInteger(ratio)) {
    // At an integer ratio, every output is centered on a recorded sample.
    // Skip interpolation and read the original buffer, with zero extension at the edges.
    for (let i = 0; i < output.length; i++) {
      const left = i * ratio - radius;
      const firstTap = Math.max(0, -left);
      const lastTap = Math.min(taps.length, samples.length - left);
      let filtered = 0;
      for (let tap = firstTap; tap < lastTap; tap++) {
        filtered += taps[tap] * samples[left + tap];
      }
      output[i] = filtered / gain;
    }
    return output;
  }

  const padded = new Float32Array(samples.length + taps.length);
  padded.set(samples, radius);
  for (let i = 0; i < output.length; i++) {
    const position = i * ratio;
    const left = Math.floor(position);
    const weight = position - left;
    let filtered = 0;
    for (let tap = 0; tap < taps.length; tap++) {
      const first = padded[left + tap];
      filtered += taps[tap] * (first + (padded[left + tap + 1] - first) * weight);
    }
    output[i] = filtered / gain;
  }
  return output;
}

function writePcm16(view, offset, samples) {
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset + i * 2, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
  }
}

function endpointFrame(samples, sampleRate) {
  const resampled = resampleAudio(samples, sampleRate);
  const pcm = new DataView(new ArrayBuffer(resampled.length * 2));
  writePcm16(pcm, 0, resampled);
  return btoa(String.fromCharCode(...new Uint8Array(pcm.buffer)));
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
  writePcm16(view, 44, samples);

  return new Blob([view], { type: 'audio/wav' });
}

export class AudioRecorder {
  constructor() {
    this.mediaStream = null;
    this.onTrackEnded = null;
    this.audioContext = null;
    this.analyser = null;
    this.sourceNode = null;
    this.processorNode = null;
    this.finishCaptureFlush = null;
    this.silenceGain = null;
    this.animationFrameId = null;
    this.isRecording = false;
    this.isStopping = false;
    this.pcmChunks = [];
    this.startPromise = null;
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
        for (const track of this.mediaStream.getTracks()) {
          if (this.onTrackEnded) track.removeEventListener('ended', this.onTrackEnded);
          track.stop();
        }
      } catch (e) {}
      this.mediaStream = null;
    }
    this.onTrackEnded = null;
  }

  cleanupNodes() {
    if (this.sourceNode) {
      try { this.sourceNode.disconnect(); } catch (e) {}
      this.sourceNode = null;
    }
    if (this.processorNode) {
      this.processorNode.port?.close();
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

  async start(onDataCallback, onAutoStop = null, onReady = null, onInterrupted = null) {
    if (this.isRecording || this.isStopping) return this.isRecording ? this.startPromise : false;
    this.isRecording = true;
    this.pcmChunks = [];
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
            echoCancellation: false,
            noiseSuppression: false,
            autoGainControl: true,
          },
        });

        // If cancel/stop was called while awaiting getUserMedia
        if (!this.isRecording) {
          this.cleanupStream();
          return false;
        }
        if (onInterrupted) {
          const tracks = this.mediaStream.getTracks();
          this.onTrackEnded = () => {
            if (this.isRecording) onInterrupted();
          };
          for (const track of tracks) track.addEventListener('ended', this.onTrackEnded, { once: true });
          if (tracks.some(track => track.readyState === 'ended')) {
            this.onTrackEnded();
            return false;
          }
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

        // 2. Capture PCM on the audio rendering thread when available.
        const native = window.AndroidLlama;
        let useNativeVad = Boolean(this.onAutoStopCallback &&
          typeof native?.detectSpeechEndpoint === 'function' &&
          native.beginSpeechEndpointDetection?.());
        let leadSamples = 0;
        let quietLead = true;
        let capturedSamples = 0;
        let firstSpeechSample = 0;
        let lastSpeechSample = 0;
        let lastAudibleSample = 0;
        const autoStop = () => {
          const callback = this.onAutoStopCallback;
          this.onAutoStopCallback = null;
          callback?.();
        };
        const capture = input => {
          if (!this.isRecording && !this.isStopping) return;
          this.pcmChunks.push(new Float32Array(input));
          if (!this.isRecording) return;
          if (this.pcmChunks.length === 1) onReady?.();
          if (!this.onAutoStopCallback) return;
          let sum = 0;
          for (let i = 0; i < input.length; i++) {
            sum += input[i] * input[i];
          }
          const rms = Math.sqrt(sum / input.length);

          capturedSamples += input.length;
          const sampleRate = this.audioContext.sampleRate;
          if (leadSamples < sampleRate * 0.16) {
            leadSamples += input.length;
            quietLead &&= rms < 0.004;
          }
          if (rms >= 0.004) lastAudibleSample = capturedSamples;
          if (rms > 0.018) {
            if (!firstSpeechSample) firstSpeechSample = capturedSamples;
            lastSpeechSample = capturedSamples;
          }

          if (useNativeVad) {
            const endpoint = native.detectSpeechEndpoint(endpointFrame(input, sampleRate));
            if (endpoint === 1) {
              console.log('[VAD] Bộ phát hiện lời nói ngoại tuyến đã dừng thu.');
              autoStop();
              return;
            }
            useNativeVad = endpoint >= 0;
          }

          // A short reply such as “Có” may be shorter than the native detector's
          // minimum duration. Use levels for it only between very quiet margins.
          const quietShortReply = quietLead && lastSpeechSample - firstSpeechSample < sampleRate * 0.55 &&
            capturedSamples - lastAudibleSample > sampleRate * 1.2;
          if (firstSpeechSample && capturedSamples - lastSpeechSample > sampleRate * 1.2 &&
              (!useNativeVad || quietShortReply)) {
            console.log('[VAD] Phát hiện ngưng nói theo mức âm lượng, tự động gửi dịch.');
            autoStop();
          }
        };

        if (this.audioContext.audioWorklet && typeof AudioWorkletNode === 'function') {
          try {
            await this.audioContext.audioWorklet.addModule(new URL('js/audio-capture-worklet.js', document.baseURI));
            if (!this.isRecording) return false;
            this.processorNode = new AudioWorkletNode(this.audioContext, 'monglink-capture', {
              channelCount: 1, channelCountMode: 'explicit',
            });
            this.processorNode.port.onmessage = ({ data }) => {
              if (data === null) this.finishCaptureFlush?.();
              else capture(data);
            };
          } catch (error) {
            console.warn('AudioWorklet unavailable, using PCM capture fallback', error);
          }
        }
        if (!this.isRecording) return false;
        if (!this.processorNode) {
          this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1);
          this.processorNode.onaudioprocess = event => capture(event.inputBuffer.getChannelData(0));
        }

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

  async stop({ filterForMong = false } = {}) {
    if (!this.isRecording) return null;
    this.isRecording = false;
    this.isStopping = true;
    this.onAutoStopCallback = null;
    this.triggerHaptic();

    if (this.startPromise) {
      try { await this.startPromise; } catch (e) {}
      this.startPromise = null;
    }

    const port = this.processorNode?.port;
    if (port) {
      await new Promise(resolve => {
        const timer = setTimeout(() => this.finishCaptureFlush?.(), 250);
        this.finishCaptureFlush = () => {
          clearTimeout(timer);
          this.finishCaptureFlush = null;
          resolve();
        };
        port.postMessage(null);
      });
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
    this.isStopping = false;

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
    if (totalSamples < currentSampleRate * 0.075) {
      console.warn('[!] AudioRecorder: Dữ liệu âm thanh ngắn hơn 75 ms');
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
    const resampled = filterForMong
      ? resampleForRecognition(fullBuffer, currentSampleRate)
      : resampleAudio(fullBuffer, currentSampleRate);

    // Encode to real standard WAV Blob
    const wavBlob = encodeWavBlob(resampled, 16000);
    console.log(`[✓] AudioRecorder: Tạo WAV Blob 16kHz mono thành công (${wavBlob.size} bytes)`);
    return wavBlob;
  }
}

export const audioRecorder = new AudioRecorder();
