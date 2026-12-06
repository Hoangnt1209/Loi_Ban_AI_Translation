/**
 * js/state.js
 * Tiny pub/sub state store for MôngLink with 4 tabs, settings, and broadcast state.
 */

import { settingsService } from './services/settingsService.js';
import { broadcastService } from './services/broadcastService.js';

const STORAGE_KEY = 'monglink.history.v2';
const CONTEXT_META_KEY = 'monglink.context.v1';
const DEFAULT_CONTEXT_IDLE_MS = 15 * 60 * 1000;

function isMultiTurnModelLoaded() {
  try {
    const modelPath = globalThis.window?.AndroidLlama?.getModelPath?.() || '';
    return /(?:v23|hy-mt3|multiturn)/i.test(String(modelPath));
  } catch (e) {
    return false;
  }
}

function estimateContextTurnTokens(src, tgt) {
  const words = String(src || '').trim().split(/\s+/).filter(Boolean).length
    + String(tgt || '').trim().split(/\s+/).filter(Boolean).length;
  return Math.ceil(words * 1.45) + 12;
}

export class Store {
  constructor() {
    this.state = {
      currentTab: 'chat', // 'chat' | 'dictionary' | 'broadcast' | 'settings'
      direction: 'vi_to_hmong', // 'vi_to_hmong' | 'hmong_to_vi'
      messages: this.loadPersistedMessages(),
      contextMeta: this.loadContextMeta(),
      recordingState: 'idle', // 'idle' | 'recording' | 'processing' | 'error'
      dictionaryFilter: 'all',
      query: '',
      settings: settingsService.getSettings(),
      broadcast: broadcastService.getState(),
    };

    this.listeners = new Set();

    // Listen to broadcast service updates
    broadcastService.subscribe((bState) => {
      this.setState({ broadcast: bState });
    });
  }

  loadContextMeta() {
    const now = Date.now();
    const fallback = {
      contextEnabled: isMultiTurnModelLoaded(),
      contextUserOverride: false,
      contextStartId: null,
      lastTurnAt: 0,
      sessionStartedAt: now,
    };
    try {
      const saved = localStorage.getItem(CONTEXT_META_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        const userOverride = Boolean(parsed.contextUserOverride);
        return {
          ...fallback,
          ...parsed,
          contextUserOverride: userOverride,
          contextEnabled: userOverride ? Boolean(parsed.contextEnabled) : (isMultiTurnModelLoaded() || Boolean(parsed.contextEnabled)),
        };
      }
    } catch (e) {
      console.warn('Could not read contextMeta from localStorage:', e);
    }
    return fallback;
  }

  persistContextMeta() {
    try {
      localStorage.setItem(CONTEXT_META_KEY, JSON.stringify(this.state.contextMeta));
    } catch (e) {
      console.warn('Could not save contextMeta to localStorage:', e);
    }
  }

  loadPersistedMessages() {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        return JSON.parse(saved);
      }
    } catch (e) {
      console.warn('Could not read from localStorage:', e);
    }
    return [
      {
        id: 'msg_init',
        timestamp: '08:30',
        role: 'officer',
        original: 'Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.',
        translation: 'Nhox zôngx pêx xênhv, pêz zos công an xã Nguyễn Huệ.',
        isHmongTranslation: true,
        source: 'corpus',
      },
    ];
  }

  persistMessages() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state.messages));
    } catch (e) {
      console.warn('Could not save to localStorage:', e);
    }
  }

  getState() {
    return this.state;
  }

  setState(updates) {
    this.state = { ...this.state, ...updates };

    if ('messages' in updates) {
      this.persistMessages();
    }
    if ('contextMeta' in updates) {
      this.persistContextMeta();
    }

    this.notify();
  }

  syncContextSupportWithModel() {
    const meta = this.state.contextMeta || this.loadContextMeta();
    if (!meta.contextUserOverride && !meta.contextEnabled && isMultiTurnModelLoaded()) {
      this.setState({
        contextMeta: { ...meta, contextEnabled: true },
      });
    }
  }

  setContextEnabled(enabled) {
    const meta = this.state.contextMeta || this.loadContextMeta();
    this.setState({
      contextMeta: {
        ...meta,
        contextEnabled: Boolean(enabled),
        contextUserOverride: true,
      },
    });
  }

  startNewContextSession() {
    const now = Date.now();
    const meta = this.state.contextMeta || this.loadContextMeta();
    const messages = [...this.state.messages];
    const lastMsg = messages[messages.length - 1];
    let boundaryId = lastMsg ? lastMsg.id : null;

    // Insert subtle divider only if there is at least one real turn since the last boundary
    const hasRecentTurns = this.getActiveContextWindow(4, 250, 0).length > 0
      || (lastMsg && lastMsg.type !== 'session_divider' && lastMsg.id !== 'msg_init' && lastMsg.id !== meta.contextStartId);
    if (hasRecentTurns && (!lastMsg || lastMsg.type !== 'session_divider')) {
      const dividerMsg = {
        id: 'div_' + now + '_' + Math.random().toString(36).slice(2, 6),
        type: 'session_divider',
        role: 'system',
        timestamp: new Date(now).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
        original: '',
        translation: '',
        source: 'session_divider',
      };
      messages.push(dividerMsg);
      boundaryId = dividerMsg.id;
    }

    this.setState({
      messages,
      contextMeta: {
        ...meta,
        contextStartId: boundaryId,
        sessionStartedAt: now,
        lastTurnAt: now,
      },
    });
  }

  getActiveContextWindow(
    maxTurns = 4,
    maxApproxTokens = 250,
    idleExpireMs = DEFAULT_CONTEXT_IDLE_MS,
    beforeMessageId = null,
    now = Date.now(),
  ) {
    const meta = this.state.contextMeta;
    if (!meta || !meta.contextEnabled) return [];
    if (idleExpireMs > 0 && meta.lastTurnAt > 0 && (now - meta.lastTurnAt) > idleExpireMs) {
      return [];
    }

    let pool = this.state.messages || [];
    if (beforeMessageId) {
      const revIdx = pool.findIndex(m => m.id === beforeMessageId);
      pool = revIdx >= 0 ? pool.slice(0, revIdx) : pool;
    }

    if (meta.contextStartId) {
      const startIdx = pool.findIndex(m => m.id === meta.contextStartId);
      if (startIdx >= 0) {
        pool = pool.slice(startIdx + 1);
      }
    }

    const turns = [];
    for (const m of pool) {
      if (!m || m.id === 'msg_init' || m.isError || m.type === 'session_divider' || m.source === 'corpus') {
        continue;
      }
      const src = String(m.original || '').trim();
      const tgt = String(m.translation || '').trim();
      if (!src || !tgt) continue;
      turns.push({
        direction: m.isHmongTranslation ? 'vi_to_hmong' : 'hmong_to_vi',
        role: m.role === 'officer' ? 'officer' : 'citizen',
        src,
        tgt,
      });
    }

    const windowTurns = turns.slice(-Math.max(0, maxTurns));
    while (windowTurns.length > 0) {
      const totalToks = windowTurns.reduce((sum, t) => sum + estimateContextTurnTokens(t.src, t.tgt), 0);
      if (totalToks <= maxApproxTokens) break;
      windowTurns.shift();
    }
    return windowTurns;
  }

  addMessage(msg) {
    const now = Date.now();
    const created = {
      id: 'msg_' + now + '_' + Math.random().toString(36).substr(2, 4),
      timestamp: new Date(now).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
      ...msg,
    };
    const newMessages = [...this.state.messages, created];
    const updates = { messages: newMessages };
    if (!created.isError && created.type !== 'session_divider' && created.source !== 'corpus') {
      updates.contextMeta = {
        ...(this.state.contextMeta || this.loadContextMeta()),
        lastTurnAt: now,
      };
    }
    this.setState(updates);
  }

  replaceMessage(id, message) {
    const index = this.state.messages.findIndex(entry => entry.id === id);
    if (index < 0) return false;
    const messages = [...this.state.messages];
    messages[index] = { ...message, id, timestamp: messages[index].timestamp };
    this.setState({ messages });
    return true;
  }

  clearMessages() {
    const now = Date.now();
    const meta = this.state.contextMeta || this.loadContextMeta();
    this.setState({
      messages: [],
      contextMeta: {
        ...meta,
        contextStartId: null,
        lastTurnAt: 0,
        sessionStartedAt: now,
      },
    });
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch (e) {}
  }

  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }

  notify() {
    for (const listener of this.listeners) {
      try {
        listener(this.state);
      } catch (err) {
        console.error('Error in state listener:', err);
      }
    }
  }
}

export const store = new Store();
