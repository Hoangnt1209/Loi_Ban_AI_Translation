/**
 * js/services/broadcastService.js
 * Pure business logic for the Loudspeaker (Phát loa) repetition loop,
 * interval timers, Screen Wake Lock API, 30-min auto-stop, and history logging.
 * NO DOM references in this file.
 */

import { translatorService } from './translatorService.js';
import { settingsService } from './settingsService.js';

const BROADCAST_LOG_KEY = 'monglink.broadcasts.v1';
const MAX_CONTINUOUS_MS = 30 * 60 * 1000; // 30 minutes auto-stop

export class BroadcastService {
  constructor() {
    this.isPlaying = false;
    this.isPaused = false;
    this.currentSentence = null;
    this.repeatCount = 3; // 1 | 3 | 5 | 10 | -1 (infinite)
    this.gapSeconds = 5;
    this.speechRate = 0.85; // 2 | 5 | 10 | 30
    this.broadcastLang = 'hmn'; // 'hmn' (Tiếng Mông) | 'vi' (Tiếng Việt)
    this.currentIteration = 0;
    this.countdown = 0;
    this.isSpeaking = false;
    this.timerId = null;
    this.countdownInterval = null;
    this.continuousTimerId = null;
    this.wakeLock = null;
    this.playSession = 0;
    this.listeners = new Set();
    this.history = this.loadHistory();
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible' && this.isPlaying && settingsService.getSettings().keepScreenOn) {
        this.acquireWakeLock();
      }
    });
  }

  loadHistory() {
    try {
      const saved = localStorage.getItem(BROADCAST_LOG_KEY);
      if (saved) return JSON.parse(saved);
    } catch (e) {}
    return [];
  }

  saveHistory(item) {
    this.history.unshift(item);
    if (this.history.length > 10) this.history.pop();
    try {
      localStorage.setItem(BROADCAST_LOG_KEY, JSON.stringify(this.history));
    } catch (e) {}
  }

  clearHistory() {
    this.history = [];
    try {
      localStorage.removeItem(BROADCAST_LOG_KEY);
    } catch (e) {}
    this.notify();
  }

  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  notify() {
    const state = this.getState();
    for (const fn of this.listeners) {
      try { fn(state); } catch (e) {}
    }
  }

  getState() {
    return {
      isPlaying: this.isPlaying,
      isSpeaking: this.isSpeaking,
      currentSentence: this.currentSentence,
      repeatCount: this.repeatCount,
      gapSeconds: this.gapSeconds,
      speechRate: this.speechRate,
      broadcastLang: this.broadcastLang,
      currentIteration: this.currentIteration,
      countdown: this.countdown,
      history: this.history,
    };
  }

  setBroadcastLang(lang) {
    this.broadcastLang = lang;
    this.notify();
  }

  setSentence(sentence) {
    this.currentSentence = sentence;
    this.notify();
  }

  setRepeatCount(count) {
    this.repeatCount = count;
    this.notify();
  }

  setGapSeconds(sec) {
    this.gapSeconds = sec;
    this.notify();
  }

  setSpeechRate(rate) {
    this.speechRate = parseFloat(rate);
    this.notify();
  }

  async acquireWakeLock() {
    const settings = settingsService.getSettings();
    if (!settings.keepScreenOn || !this.isPlaying) return;

    if (window.AndroidLlama && typeof window.AndroidLlama.setKeepScreenOn === 'function') {
      window.AndroidLlama.setKeepScreenOn(true);
    }

    if (this.wakeLock && !this.wakeLock.released) return;
    if (typeof navigator !== 'undefined' && 'wakeLock' in navigator && document.visibilityState === 'visible') {
      try {
        const wakeLock = await navigator.wakeLock.request('screen');
        if (!this.isPlaying || !settingsService.getSettings().keepScreenOn) {
          await wakeLock.release();
          return;
        }
        this.wakeLock = wakeLock;
        wakeLock.addEventListener('release', () => {
          if (this.wakeLock === wakeLock) this.wakeLock = null;
        }, { once: true });
      } catch (err) {
        console.warn('Wake Lock request failed:', err);
      }
    }
  }

  async releaseWakeLock() {
    if (window.AndroidLlama && typeof window.AndroidLlama.setKeepScreenOn === 'function') {
      window.AndroidLlama.setKeepScreenOn(false);
    }
    if (this.wakeLock) {
      try {
        await this.wakeLock.release();
        this.wakeLock = null;
      } catch (e) {}
    }
  }

  async start() {
    if (this.isPlaying) return;
    if (!this.currentSentence) return;
    if (this.currentSentence.verified === false) {
      throw new Error('UNVERIFIED_HMONG');
    }

    this.isPlaying = true;
    const session = ++this.playSession;
    this.currentIteration = 0;
    this.countdown = 0;
    await this.acquireWakeLock();
    if (!this.isPlaying || session !== this.playSession) return;

    // 30-minute safety limit for continuous broadcast
    if (this.repeatCount === -1) {
      this.continuousTimerId = setTimeout(() => {
        this.stop('TIMEOUT_30MIN');
      }, MAX_CONTINUOUS_MS);
    }

    this.notify();
    this.runLoop(session);
  }

  async runLoop(session = this.playSession) {
    if (!this.isPlaying || session !== this.playSession) return;

    this.currentIteration++;
    this.isSpeaking = true;
    this.countdown = 0;
    this.notify();

    // Play speech
    try {
      if (this.broadcastLang === 'vi') {
        await translatorService.speak(this.currentSentence.vi, 'vi-VN', this.currentSentence.vi, this.speechRate);
      } else {
        await translatorService.speak(this.currentSentence.hmong, 'hmn', this.currentSentence.vi, this.speechRate);
      }
    } catch (e) {
      console.warn('TTS broadcast error:', e);
    }

    this.isSpeaking = false;
    this.notify();

    if (!this.isPlaying || session !== this.playSession) return;

    // Check if reached max count
    if (this.repeatCount !== -1 && this.currentIteration >= this.repeatCount) {
      this.finish();
      return;
    }

    // Countdown during the gap interval
    this.countdown = this.gapSeconds;
    this.notify();

    this.countdownInterval = setInterval(() => {
      if (!this.isPlaying || session !== this.playSession) {
        clearInterval(this.countdownInterval);
        return;
      }
      this.countdown--;
      this.notify();
      if (this.countdown <= 0) {
        clearInterval(this.countdownInterval);
        this.countdownInterval = null;
        this.runLoop(session);
      }
    }, 1000);
  }

  stop(reason = 'MANUAL') {
    if (!this.isPlaying) return;

    this.isPlaying = false;
    this.playSession++;
    this.isSpeaking = false;
    this.countdown = 0;

    // Ngắt âm thanh đang phát ngay lập tức trên mọi kênh phần cứng/loa
    try {
      translatorService.stopSpeaking();
    } catch (e) {
      console.warn('Lỗi dừng âm thanh khi stop broadcast:', e);
    }

    if (this.countdownInterval) {
      clearInterval(this.countdownInterval);
      this.countdownInterval = null;
    }

    if (this.continuousTimerId) {
      clearTimeout(this.continuousTimerId);
      this.continuousTimerId = null;
    }

    this.releaseWakeLock();

    // Log broadcast record
    if (this.currentSentence && this.currentIteration > 0) {
      this.saveHistory({
        id: 'bc_log_' + Date.now(),
        sentenceVi: this.currentSentence.vi,
        sentenceHmong: this.currentSentence.hmong,
        playedTimes: this.currentIteration,
        time: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
        reason: reason,
      });
    }

    this.notify();
  }

  finish() {
    this.stop('COMPLETED');
  }
}

export const broadcastService = new BroadcastService();
