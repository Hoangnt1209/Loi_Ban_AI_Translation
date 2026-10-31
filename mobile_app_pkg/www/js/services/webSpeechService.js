/**
 * js/services/webSpeechService.js
 * Speech Recognition service using Web Speech API (Chrome, Edge, Safari).
 * Enables voice recognition directly in browser environments when Android native Whisper is unavailable.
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
    this.resolvePromise = null;
  }

  start(lang = 'vi-VN', onInterim = null) {
    if (!this.isSupported) {
      console.warn('[WebSpeech] Trình duyệt không hỗ trợ Web Speech API.');
      return false;
    }

    try {
      if (this.isListening && this.recognition) {
        try { this.recognition.abort(); } catch (e) {}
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
        if (this.onResultCallback && this.currentTranscript) {
          this.onResultCallback(this.currentTranscript);
        }
      };

      this.recognition.onerror = (event) => {
        console.warn('[WebSpeech] Recognition error:', event.error);
      };

      this.recognition.onend = () => {
        this.isListening = false;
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
      }, 1200);
    });
  }
}

export const webSpeechService = new WebSpeechService();
