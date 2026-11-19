/**
 * js/services/webSpeechService.js
 * Speech Recognition service using Web Speech API (Chrome, Edge, Safari).
 * Enables voice recognition directly in browser environments with automatic Voice Activity Detection (VAD).
 */

export class WebSpeechService {
  constructor() {
    const SpeechRec = typeof window !== 'undefined'
      ? (window.SpeechRecognition || window.webkitSpeechRecognition)
      : null;
    this.isSupported = !!SpeechRec;
    this.recognition = null;
    this.currentTranscript = '';
    this.isListening = false;
    this.onResultCallback = null;
    this.onAutoStopCallback = null;
    this.resolvePromise = null;
    this.autoStopTimer = null;
  }

  start(lang = 'vi-VN', onInterim = null, onAutoStop = null) {
    if (!this.isSupported) {
      console.warn('[WebSpeech] Trình duyệt không hỗ trợ Web Speech API.');
      return false;
    }

    try {
      if (this.isListening && this.recognition) {
        try { this.recognition.abort(); } catch (e) {}
      }
      if (this.autoStopTimer) {
        clearTimeout(this.autoStopTimer);
        this.autoStopTimer = null;
      }

      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      this.recognition = new SpeechRec();
      this.recognition.lang = lang;
      this.recognition.continuous = true;
      this.recognition.interimResults = true;
      this.recognition.maxAlternatives = 1;
      this.currentTranscript = '';
      this.isListening = true;
      this.onResultCallback = onInterim;
      this.onAutoStopCallback = onAutoStop;

      this.recognition.onresult = (event) => {
        let interim = '';
        let final = '';
        for (let i = 0; i < event.results.length; i++) {
          const transcript = event.results[i][0].transcript;
          if (event.results[i].isFinal) {
            final += transcript + ' ';
          } else {
            interim += transcript;
          }
        }
        this.currentTranscript = (final + interim).trim();
        console.log('[WebSpeech] Transcript:', this.currentTranscript);
        const hasInterim = interim.length > 0 || !event.results[event.results.length - 1]?.isFinal;
        if (this.onResultCallback && this.currentTranscript) {
          this.onResultCallback(this.currentTranscript, hasInterim);
        }

        // Auto-stop after 1.1s of silence once a transcript is received
        if (this.currentTranscript && this.currentTranscript.length > 0 && this.onAutoStopCallback) {
          if (this.autoStopTimer) clearTimeout(this.autoStopTimer);
          this.autoStopTimer = setTimeout(() => {
            if (this.isListening && this.onAutoStopCallback) {
              console.log('[WebSpeech VAD] Phát hiện ngưng nói (1.1s im lặng), tự động gửi dịch!');
              const cb = this.onAutoStopCallback;
              this.onAutoStopCallback = null;
              cb(this.currentTranscript);
            }
          }, 1100);
        }
      };

      this.recognition.onerror = (event) => {
        console.warn('[WebSpeech] Recognition error:', event.error);
      };

      this.recognition.onend = () => {
        this.isListening = false;
        if (this.autoStopTimer) {
          clearTimeout(this.autoStopTimer);
          this.autoStopTimer = null;
        }
        if (this.resolvePromise) {
          const res = this.resolvePromise;
          this.resolvePromise = null;
          res(this.currentTranscript);
        }
      };

      this.recognition.start();
      console.log('[WebSpeech] Đang lắng nghe nhận diện giọng nói Web API:', lang);
      return true;
    } catch (err) {
      console.warn('[WebSpeech] Khởi chạy thất bại:', err);
      this.isListening = false;
      return false;
    }
  }

  stop() {
    return new Promise((resolve) => {
      if (this.autoStopTimer) {
        clearTimeout(this.autoStopTimer);
        this.autoStopTimer = null;
      }
      if (!this.isListening || !this.recognition) {
        resolve(this.currentTranscript);
        return;
      }
      this.resolvePromise = resolve;
      try {
        this.recognition.stop();
      } catch (e) {
        resolve(this.currentTranscript);
      }
      setTimeout(() => {
        if (this.resolvePromise) {
          const res = this.resolvePromise;
          this.resolvePromise = null;
          res(this.currentTranscript);
        }
      }, 1000);
    });
  }
}

export const webSpeechService = new WebSpeechService();

