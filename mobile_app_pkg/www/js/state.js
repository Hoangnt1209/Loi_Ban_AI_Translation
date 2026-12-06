/**
 * js/state.js
 * Tiny pub/sub state store for MôngLink with 4 tabs, settings, and broadcast state.
 */

import { settingsService } from './services/settingsService.js';
import { broadcastService } from './services/broadcastService.js';

const STORAGE_KEY = 'monglink.history.v2';

class Store {
  constructor() {
    this.state = {
      currentTab: 'chat', // 'chat' | 'dictionary' | 'broadcast' | 'settings'
      direction: 'vi_to_hmong', // 'vi_to_hmong' | 'hmong_to_vi'
      messages: this.loadPersistedMessages(),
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

    this.notify();
  }

  addMessage(msg) {
    const newMessages = [...this.state.messages, {
      id: 'msg_' + Date.now() + '_' + Math.random().toString(36).substr(2, 4),
      timestamp: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
      ...msg,
    }];
    this.setState({ messages: newMessages });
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
    this.setState({ messages: [] });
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
