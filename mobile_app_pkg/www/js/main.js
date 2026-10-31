/**
 * js/main.js
 * Application bootstrap, top bar, 4-tab navigation management, MiniPlayerBar, Service Worker registration.
 */

import { STRINGS } from './strings.js';
import { store } from './state.js';
import { ChatTab } from './components/ChatTab.js';
import { DictionaryTab } from './components/DictionaryTab.js';
import { BroadcastTab } from './components/BroadcastTab.js';
import { SettingsTab } from './components/SettingsTab.js';
import { MiniPlayerBar } from './components/MiniPlayerBar.js';

class App {
  constructor() {
    this.chatTab = null;
    this.dictTab = null;
    this.broadcastTab = null;
    this.settingsTab = null;
    this.miniPlayer = null;

    this.init();
  }

  init() {
    try {
      this.renderHeader();
      this.renderTabs();
      this.renderMiniPlayer();
      this.renderBottomNav();
      this.renderClearModal();
      this.bindGlobalEvents();
      this.registerServiceWorker();
      this.switchTab('chat');
    } catch (e) {
      console.error('[App Init Error]', e);
    } finally {
      this.dismissBootstrapScreen();
    }
  }

  dismissBootstrapScreen() {
    const screen = document.getElementById('app-bootstrap-screen');
    if (!screen) return;
    requestAnimationFrame(() => {
      screen.classList.add('is-hidden');
      screen.setAttribute('aria-hidden', 'true');
      setTimeout(() => screen.remove(), 280);
    });
  }

  renderHeader() {
    const headerEl = document.getElementById('app-header');
    headerEl.className = 'app-header';
    headerEl.innerHTML = `
      <div class="header-brand">
        <img src="logo_loi_ban.png" class="header-app-logo" alt="Lời Bản">
        <span class="header-title">${STRINGS.appTitle || STRINGS.app?.name || 'Lời Bản'}</span>
      </div>
      <div class="header-actions">
        <div class="sponsor-brand-logo" title="Nhà tài trợ Data for Life" aria-label="Nhà tài trợ Data for Life"></div>
      </div>
    `;
  }

  renderTabs() {
    const chatContainer = document.getElementById('tab-chat-content');
    const dictContainer = document.getElementById('tab-dict-content');
    const broadcastContainer = document.getElementById('tab-broadcast-content');
    const settingsContainer = document.getElementById('tab-settings-content');

    this.chatTab = new ChatTab(chatContainer);
    this.dictTab = new DictionaryTab(dictContainer);
    this.broadcastTab = new BroadcastTab(broadcastContainer);
    this.settingsTab = new SettingsTab(settingsContainer);

  }

  renderMiniPlayer() {
    const miniSlot = document.getElementById('mini-player-slot');
    this.miniPlayer = new MiniPlayerBar(miniSlot);
  }

  renderBottomNav() {
    const navEl = document.getElementById('bottom-nav');
    navEl.className = 'bottom-nav four-tabs';
    navEl.setAttribute('role', 'tablist');
    navEl.setAttribute('aria-label', 'Điều hướng chức năng 4 thẻ');

    navEl.innerHTML = `
      <!-- Tab 1: Hội thoại (Mic icon) -->
      <button class="nav-item active touch-target" id="nav-btn-chat" type="button" role="tab" aria-selected="true" aria-controls="tab-chat-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"></path>
          <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
          <line x1="12" y1="19" x2="12" y2="22"></line>
        </svg>
        <span>${STRINGS.tabs.chat}</span>
      </button>

      <!-- Tab 2: Từ điển (Book icon) -->
      <button class="nav-item touch-target" id="nav-btn-dict" type="button" role="tab" aria-selected="false" aria-controls="tab-dict-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
        </svg>
        <span>${STRINGS.tabs.dictionary}</span>
      </button>

      <!-- Tab 3: Phát loa (Megaphone icon) -->
      <button class="nav-item touch-target" id="nav-btn-broadcast" type="button" role="tab" aria-selected="false" aria-controls="tab-broadcast-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
          <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
        </svg>
        <span>${STRINGS.tabs.broadcast}</span>
      </button>

      <!-- Tab 4: Cài đặt (Sliders icon) -->
      <button class="nav-item touch-target" id="nav-btn-settings" type="button" role="tab" aria-selected="false" aria-controls="tab-settings-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <line x1="4" y1="21" x2="4" y2="14"></line>
          <line x1="4" y1="10" x2="4" y2="3"></line>
          <line x1="12" y1="21" x2="12" y2="12"></line>
          <line x1="12" y1="8" x2="12" y2="3"></line>
          <line x1="20" y1="21" x2="20" y2="16"></line>
          <line x1="20" y1="12" x2="20" y2="3"></line>
          <line x1="1" y1="14" x2="7" y2="14"></line>
          <line x1="9" y1="8" x2="15" y2="8"></line>
          <line x1="17" y1="16" x2="23" y2="16"></line>
        </svg>
        <span>${STRINGS.tabs.settings}</span>
      </button>
    `;

    document.getElementById('nav-btn-chat').addEventListener('click', () => this.switchTab('chat'));
    document.getElementById('nav-btn-dict').addEventListener('click', () => this.switchTab('dictionary'));
    document.getElementById('nav-btn-broadcast').addEventListener('click', () => this.switchTab('broadcast'));
    document.getElementById('nav-btn-settings').addEventListener('click', () => this.switchTab('settings'));
  }

  switchTab(tabKey) {
    store.setState({ currentTab: tabKey });

    const tabs = {
      chat: { container: document.getElementById('tab-chat-content'), btn: document.getElementById('nav-btn-chat') },
      dictionary: { container: document.getElementById('tab-dict-content'), btn: document.getElementById('nav-btn-dict') },
      broadcast: { container: document.getElementById('tab-broadcast-content'), btn: document.getElementById('nav-btn-broadcast') },
      settings: { container: document.getElementById('tab-settings-content'), btn: document.getElementById('nav-btn-settings') },
    };

    Object.keys(tabs).forEach((key) => {
      const isCurrent = key === tabKey;
      const item = tabs[key];
      if (item && item.container && item.btn) {
        item.container.classList.toggle('active', isCurrent);
        item.btn.classList.toggle('active', isCurrent);
        item.btn.setAttribute('aria-selected', isCurrent);
      }
    });
  }

  renderClearModal() {
    const modalEl = document.getElementById('modal-clear-history');
    modalEl.className = 'modal-overlay';
    modalEl.setAttribute('role', 'dialog');
    modalEl.setAttribute('aria-modal', 'true');
    modalEl.setAttribute('aria-labelledby', 'modal-clear-title');

    modalEl.innerHTML = `
      <div class="modal-dialog">
        <h2 class="modal-dialog-title" id="modal-clear-title">${STRINGS.modal.clearTitle}</h2>
        <p class="modal-dialog-desc">${STRINGS.modal.clearDesc}</p>
        <div class="modal-actions-row">
          <button class="btn-modal-cancel touch-target" id="btn-cancel-clear" type="button">
            ${STRINGS.modal.cancel}
          </button>
          <button class="btn-modal-confirm-danger touch-target" id="btn-confirm-clear" type="button">
            ${STRINGS.modal.confirmClear}
          </button>
        </div>
      </div>
    `;

    document.getElementById('btn-cancel-clear').addEventListener('click', () => this.closeModal());
    document.getElementById('btn-confirm-clear').addEventListener('click', () => {
      store.clearMessages();
      this.closeModal();
    });

    // Close on backdrop click
    modalEl.addEventListener('click', (e) => {
      if (e.target === modalEl) this.closeModal();
    });
  }

  openModal() {
    const modalEl = document.getElementById('modal-clear-history');
    modalEl.classList.add('open');
  }

  closeModal() {
    const modalEl = document.getElementById('modal-clear-history');
    modalEl.classList.remove('open');
  }

  bindGlobalEvents() {
    // Handle Escape key to close modal
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        this.closeModal();
      }
    });
  }

  registerServiceWorker() {
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('./sw.js')
          .then((reg) => {
            console.log('[MôngLink PWA] Service Worker registered:', reg.scope);
          })
          .catch((err) => {
            console.warn('[MôngLink PWA] Service Worker registration failed:', err);
          });
      });
    }
  }
}

// Bootstrap once DOM is ready
function startApp() {
  if (!window.__monglinkApp) {
    window.__monglinkApp = new App();
  }
}
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', startApp);
} else {
  startApp();
}
