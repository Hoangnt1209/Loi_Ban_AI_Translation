/**
 * js/components/ChatTab.js
 * Renders Tab 1: Two-way Voice Interpretation between Officer and Villager.
 * Features collapsible conversation dock (collapsed when idle, expands when typing or speaking),
 * and 100% Hands-Free Voice Activity Detection (auto-sends when user stops speaking).
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { translatorService } from '../services/translatorService.js';
import { audioRecorder } from '../services/audioRecorder.js';
import { broadcastService } from '../services/broadcastService.js';
import { webSpeechService } from '../services/webSpeechService.js';
import { WaveformCanvas } from './WaveformCanvas.js';
import { QuickPhraseChips } from './Chips.js';

const MIC_OPENING = 'Đang mở micro…';

const VOICE_TRANSLATION_TIMEOUT_MS = 35000;
const CHAT_HISTORY_PAGE_SIZE = 32;

export class ChatTab {
  constructor(containerElement) {
    this.container = containerElement;
    this.waveformCanvas = null;
    this.quickChips = null;
    this.pressStartTime = 0;
    this.isHolding = false;
    this.dockMode = 'collapsed'; // 'collapsed' | 'typing' | 'recording'
    this.isChipsOpen = false;
    this.recordingReady = false;
    this.recordingTurn = null;
    this.visibleMessageCount = CHAT_HISTORY_PAGE_SIZE;

    this.renderShell();
    this.bindEvents();
    let { messages, direction, recordingState, contextMeta } = store.getState();
    this.renderMessages(messages);
    this.updateDirectionUI(direction);
    this.updateRecordingUI(recordingState);
    this.updateContextBar(store.getState());

    // Subscribe to state changes
    store.subscribe((state) => {
      if (state.direction !== direction) {
        direction = state.direction;
        this.updateDirectionUI(direction);
      }
      if (state.messages !== messages) {
        messages = state.messages;
        this.renderMessages(messages);
        this.updateContextBar(state);
      }
      if (state.contextMeta !== contextMeta) {
        contextMeta = state.contextMeta;
        this.updateContextBar(state);
      }
      if (state.recordingState !== recordingState) {
        recordingState = state.recordingState;
        this.updateRecordingUI(recordingState);
      }
    });

    // Native Android SpeechRecognizer Bridge Listeners
    window.addEventListener('speechState', (e) => {
      if (e.detail?.state === 'listening') {
        store.setState({ recordingState: 'recording' });
      } else if (e.detail?.state === 'processing') {
        store.setState({ recordingState: 'processing' });
      }
    });

    window.addEventListener('speechPartialResult', (e) => {
      const partial = e.detail?.text;
      if (partial && partial.trim().length > 0) {
        this.updateStreamingSpoken(partial.trim(), true);
      }
    });

    window.addEventListener('speechResult', async (e) => {
      const recognizedText = e.detail?.text;
      if (recognizedText && recognizedText.trim().length > 0) {
        store.setState({ recordingState: 'processing' });
        await this.handleRecognizedVoice(recognizedText.trim());
      } else {
        this.showUnrecognizedVoice(store.getState().direction);
      }
    });

    window.addEventListener('speechError', (e) => {
      console.warn('Native speech recognition error:', e.detail?.error);
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    });

    // Theo dõi khi AI Engine nạp xong ngầm để cập nhật trạng thái sẵn sàng
    if (typeof window.AndroidLlama !== 'undefined') {
      const checkAiInterval = setInterval(() => {
        if (typeof window.AndroidLlama.isAiReady === 'function' && window.AndroidLlama.isAiReady()) {
          clearInterval(checkAiInterval);
          store.syncContextSupportWithModel?.();
          const label = this.container.querySelector('#mic-status-label');
          if (label && store.getState().recordingState === 'idle') {
            label.textContent = STRINGS.recording.idle;
          }
        }
      }, 800);
    }
  }

  renderShell() {
    this.container.innerHTML = `
      <!-- a) Direction Switch Bar -->
      <section class="direction-bar" aria-label="Bộ chọn chiều phiên dịch">
        <div class="direction-control" role="group" aria-label="Chiều ngôn ngữ">
          <button class="dir-btn active" id="btn-dir-vi" type="button" aria-pressed="true">
            ${STRINGS.direction.viToHmong}
          </button>
          <button class="dir-btn" id="btn-dir-hmong" type="button" aria-pressed="false">
            ${STRINGS.direction.hmongToVi}
          </button>
        </div>
      </section>

      <!-- a2) Persistent Multi-Turn Context Status Bar -->
      <section class="context-bar" aria-label="Ngữ cảnh hội thoại">
        <button class="context-pill" id="btn-toggle-context" type="button" aria-pressed="false" title="${STRINGS.contextBar?.toggleTitle || ''}">
          <span class="context-pill-dot" aria-hidden="true"></span>
          <span class="context-pill-text" id="context-pill-text">${STRINGS.contextBar?.singleMode || 'Dịch câu đơn'}</span>
        </button>
        <button class="btn-new-session" id="btn-new-session" type="button" title="${STRINGS.contextBar?.newSessionTitle || ''}">
          ${STRINGS.contextBar?.newSession || 'Phiên mới'}
        </button>
      </section>

      <!-- b) Scrollable Chat Messages Area -->
      <main class="chat-scroll-area" id="chat-scroll-area" role="log" aria-live="polite">
        <!-- Messages rendered dynamically -->
      </main>

      <!-- c) Quick Phrase Chips Deck (Collapsible Drawer) -->
      <div id="quick-chips-drawer" class="quick-chips-drawer collapsed">
        <div id="quick-chips-slot"></div>
      </div>

      <!-- d) Unified Collapsible Conversation Dock -->
      <section class="conversation-dock mode-collapsed" id="conversation-dock" aria-label="Khu vực nhập và thu âm đàm thoại">
        
        <!-- 1. COLLAPSED BAR (IDLE STATE: Compact ~52px) -->
        <div class="dock-bar-collapsed" id="dock-bar-collapsed">
          <button type="button" class="btn-dock-quick" id="btn-toggle-chips" title="Mở danh sách mẫu câu nghiệp vụ nhanh" aria-label="Mẫu câu">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <path d="M9 18h6m-3-3v3M12 2a7 7 0 0 0-4.5 12.4c.7.6 1.5 1.6 1.5 2.6h6c0-1 .8-2 1.5-2.6A7 7 0 0 0 12 2z"/>
            </svg>
            <span class="dock-btn-label">Mẫu câu</span>
          </button>

          <div class="dock-input-trigger" id="dock-input-trigger" role="button" tabindex="0" title="Chạm để nhập câu văn bản">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true">
              <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/>
            </svg>
            <span class="dock-trigger-text">Nhập câu cần dịch...</span>
          </div>

          <button type="button" class="btn-dock-mic" id="btn-dock-mic" title="Chạm để nói - Tự động dịch khi ngưng nói" aria-label="Nói">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
              <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
            </svg>
            <span class="dock-btn-label">Nói</span>
          </button>
        </div>

        <!-- 2. EXPANDED TYPING FORM (TYPING STATE) -->
        <form class="dock-form-typing" id="chat-input-form" aria-label="Nhập câu hội thoại">
          <button type="button" class="btn-dock-collapse" id="btn-collapse-typing" title="Thu gọn" aria-label="Thu gọn ô nhập">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">
              <path d="M6 9l6 6 6-6"/>
            </svg>
          </button>
          
          <input type="text" id="chat-text-input" class="chat-text-field" placeholder="Nhập câu tiếng Việt hoặc Hmoob để dịch..." autocomplete="off">
          
          <button type="submit" id="btn-chat-send" class="btn-send-chat" aria-label="Gửi và Dịch">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </button>

          <button type="button" class="btn-switch-to-mic" id="btn-switch-to-mic" title="Chuyển sang ghi âm">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
              <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
            </svg>
          </button>
        </form>

        <!-- 3. EXPANDED RECORDING ZONE (REAL-TIME VOICE STATE) -->
        <div class="dock-zone-recording" id="dock-zone-recording" aria-label="Khu vực thu âm đàm thoại">
          <!-- Live Audio Waveform Canvas -->
          <div class="dock-waveform-wrap" id="waveform-wrap">
            <canvas id="waveform-canvas"></canvas>
          </div>

          <!-- Status row -->
          <div class="dock-mic-status-row">
            <span class="live-rec-dot" aria-hidden="true"></span>
            <span class="mic-helper-text" id="mic-status-label" role="status">
              Đang lắng nghe... Tự động gửi khi bạn dừng nói
            </span>
          </div>

          <!-- Main Recording Action Bar -->
          <div class="dock-recording-actions">
            <!-- Cancel Button -->
            <button type="button" class="btn-rec-action btn-rec-cancel" id="btn-cancel-recording" title="Hủy thu âm" aria-label="Hủy thu âm">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
              <span>Hủy</span>
            </button>

            <!-- Big Central Pulsing Mic (Tap to stop early if desired) -->
            <div class="mic-btn-wrapper">
              <button class="btn-central-mic recording" id="btn-main-mic" type="button"
                aria-label="Dừng sớm và Dịch"
                title="Chạm để dừng sớm (hoặc chỉ cần dừng nói để tự động gửi)">
                <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                  <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                  <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                </svg>
              </button>
            </div>
          </div>

          <div class="dock-rec-hint">Hệ thống sẽ tự động gửi dịch khi bạn ngưng nói (~1 giây)</div>
        </div>

      </section>
    `;

    // Initialize Waveform Canvas
    const canvasEl = this.container.querySelector('#waveform-canvas');
    this.waveformCanvas = new WaveformCanvas(canvasEl);

    // Initialize Quick Phrase Chips
    const chipsSlot = this.container.querySelector('#quick-chips-slot');
    this.quickChips = new QuickPhraseChips(chipsSlot);
  }

  setDockMode(mode) {
    this.dockMode = mode;
    const dock = this.container.querySelector('#conversation-dock');
    if (!dock) return;

    dock.classList.remove('mode-collapsed', 'mode-typing', 'mode-recording');
    dock.classList.add(`mode-${mode}`);

    if (mode === 'typing') {
      const textInput = this.container.querySelector('#chat-text-input');
      if (textInput) {
        setTimeout(() => textInput.focus(), 60);
      }
    } else if (mode === 'collapsed') {
      // mode-collapsed
      const textInput = this.container.querySelector('#chat-text-input');
      if (textInput) textInput.blur();
    }
  }

  toggleChipsDrawer(force) {
    const drawer = this.container.querySelector('#quick-chips-drawer');
    const btnChips = this.container.querySelector('#btn-toggle-chips');
    if (!drawer) return;

    if (typeof force === 'boolean') {
      this.isChipsOpen = force;
    } else {
      this.isChipsOpen = !this.isChipsOpen;
    }

    drawer.classList.toggle('collapsed', !this.isChipsOpen);
    if (btnChips) {
      btnChips.classList.toggle('active', this.isChipsOpen);
    }
  }

  bindEvents() {
    const btnVi = this.container.querySelector('#btn-dir-vi');
    const btnHmong = this.container.querySelector('#btn-dir-hmong');
    const btnToggleContext = this.container.querySelector('#btn-toggle-context');
    const btnNewSession = this.container.querySelector('#btn-new-session');
    const btnToggleChips = this.container.querySelector('#btn-toggle-chips');
    const inputTrigger = this.container.querySelector('#dock-input-trigger');
    const btnCollapseTyping = this.container.querySelector('#btn-collapse-typing');
    const btnSwitchToMic = this.container.querySelector('#btn-switch-to-mic');
    const btnDockMic = this.container.querySelector('#btn-dock-mic');
    const btnMainMic = this.container.querySelector('#btn-main-mic');
    const btnCancelRecording = this.container.querySelector('#btn-cancel-recording');

    // Direction switching
    btnVi.addEventListener('click', () => {
      store.setState({ direction: 'vi_to_hmong' });
    });

    btnHmong.addEventListener('click', () => {
      store.setState({ direction: 'hmong_to_vi' });
    });

    if (btnToggleContext) {
      btnToggleContext.addEventListener('click', () => {
        const cur = Boolean(store.getState().contextMeta?.contextEnabled);
        store.setContextEnabled?.(!cur);
      });
    }

    if (btnNewSession) {
      btnNewSession.addEventListener('click', () => {
        if (store.getState().recordingState !== 'idle') return;
        store.startNewContextSession?.();
      });
    }

    // Toggle Quick Phrase Chips Drawer
    if (btnToggleChips) {
      btnToggleChips.addEventListener('click', () => {
        this.toggleChipsDrawer();
      });
    }

    // Expand to typing mode when clicking placeholder trigger
    if (inputTrigger) {
      inputTrigger.addEventListener('click', () => {
        this.setDockMode('typing');
      });
      inputTrigger.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          this.setDockMode('typing');
        }
      });
    }

    // Collapse typing mode back to compact bar
    if (btnCollapseTyping) {
      btnCollapseTyping.addEventListener('click', () => {
        this.setDockMode('collapsed');
      });
    }

    // Switch from typing form to voice mode
    if (btnSwitchToMic) {
      btnSwitchToMic.addEventListener('click', () => {
        this.startRecordingProcess();
      });
    }

    // â”€â”€â”€ Recording Trigger in Collapsed Bar â”€â”€â”€
    if (btnDockMic) {
      btnDockMic.addEventListener('click', (e) => {
        e.preventDefault();
        this.startRecordingProcess();
      });
    }

    // â”€â”€â”€ Recording Actions in Expanded Recording Dock â”€â”€â”€
    if (btnMainMic) {
      btnMainMic.addEventListener('click', (e) => {
        e.preventDefault();
        // Optional tap to stop early
        this.stopRecordingProcess();
      });
    }

    if (btnCancelRecording) {
      btnCancelRecording.addEventListener('click', (e) => {
        e.preventDefault();
        this.cancelRecordingProcess();
      });
    }

    // Keyboard Space support on main mic button
    if (btnMainMic) {
      btnMainMic.addEventListener('keydown', (e) => {
        if (e.code === 'Space' || e.key === ' ') {
          e.preventDefault();
          this.stopRecordingProcess();
        }
      });
    }

    // Text Input Form Submission
    const inputForm = this.container.querySelector('#chat-input-form');
    const textInput = this.container.querySelector('#chat-text-input');
    if (inputForm && textInput) {
      inputForm.addEventListener('submit', (e) => {
        e.preventDefault();
        if (store.getState().recordingState !== 'idle') return;
        const text = textInput.value;
        textInput.value = '';
        this.setDockMode('collapsed');
        this.processTextInput(text);
      });
    }
  }

  createStreamingBubble(role, isOfficer, openingMic = false) {
    this.removeStreamingBubble();
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (!chatScroll) return;

    const emptyState = chatScroll.querySelector('.empty-chat-state');
    if (emptyState) {
      emptyState.classList.add('hidden');
    }

    const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
    const isHmongTranslation = isOfficer;
    const transColorClass = isHmongTranslation ? 'is-hmong' : 'is-vi';

    const row = document.createElement('article');
    row.className = `chat-row ${role} streaming-row`;
    row.id = 'streaming-chat-row';
    row.innerHTML = `
      <div class="bubble streaming">
        <div class="bubble-head">
          <span class="bubble-role-tag">${roleLabel}</span>
          <div class="streaming-live-badge" id="streaming-live-badge">
            <span class="streaming-pulse-dot"></span>
            <span class="streaming-badge-text">${openingMic ? MIC_OPENING : 'Đang lắng nghe...'}</span>
          </div>
        </div>

        <!-- Spoken input: begins as interim muted gray text with blinking cursor -->
        <div class="bubble-original interim-text" id="streaming-original-text">
          <span class="stream-content">${openingMic ? MIC_OPENING : 'Đang lắng nghe tiếng nói...'}</span><span class="streaming-cursor"></span>
        </div>

        <!-- Target translation: streams token-by-token at phone inference speed -->
        <div class="bubble-translation ${transColorClass} streaming-trans-text hidden" id="streaming-trans-text">
          <span class="stream-trans-content"></span><span class="streaming-cursor"></span>
        </div>

        <div class="bubble-actions-row">
          <span class="bubble-footer-meta" id="streaming-meta">Thời gian thực</span>
        </div>
      </div>
    `;
    chatScroll.appendChild(row);
    chatScroll.scrollTop = chatScroll.scrollHeight;
  }

  updateStreamingSpoken(text, isInterim = true) {
    const origEl = this.container.querySelector('#streaming-original-text');
    if (!origEl) return;
    const contentEl = origEl.querySelector('.stream-content');
    if (contentEl && text) {
      contentEl.textContent = text;
    }
    if (isInterim) {
      origEl.classList.remove('final-text');
      origEl.classList.add('interim-text');
      if (!origEl.querySelector('.streaming-cursor')) {
        const cursor = document.createElement('span');
        cursor.className = 'streaming-cursor';
        origEl.appendChild(cursor);
      }
    } else {
      origEl.classList.remove('interim-text');
      origEl.classList.add('final-text');
      const cursor = origEl.querySelector('.streaming-cursor');
      if (cursor) cursor.remove();
    }
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (chatScroll) {
      chatScroll.scrollTop = chatScroll.scrollHeight;
    }
  }

  removeStreamingBubble() {
    const row = this.container.querySelector('#streaming-chat-row');
    if (row) {
      row.remove();
    }
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    const messages = store.getState().messages;
    if (chatScroll && (!messages || messages.length === 0)) {
      const emptyState = chatScroll.querySelector('.empty-chat-state');
      if (emptyState) {
        emptyState.classList.remove('hidden');
      }
    }
  }

  async processTextInput(text, direction = store.getState().direction, revision = null) {
    const cleanText = (text || '').trim();
    const state = store.getState();
    if (!cleanText || state.recordingState !== 'idle') return;
    if (revision && !state.messages.some(message => message.id === revision.id)) return;

    store.setState({ recordingState: 'processing' });
    const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';
    const isOfficer = role === 'officer';

    this.createStreamingBubble(role, isOfficer);
    this.updateStreamingSpoken(cleanText, false);

    const badge = this.container.querySelector('#streaming-live-badge');
    if (badge) {
      badge.innerHTML = `<span class="streaming-pulse-dot"></span><span class="streaming-badge-text">Đang dịch AI...</span>`;
    }

    const transEl = this.container.querySelector('#streaming-trans-text');
    if (transEl) {
      transEl.classList.remove('hidden');
      transEl.innerHTML = `<span class="stream-trans-content"></span><span class="streaming-cursor"></span>`;
    }

    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;

    const finish = () => {
      store.setState({ recordingState: 'idle' });
      this.setDockMode('collapsed');
    };
    const showError = (error) => {
      this.removeStreamingBubble();
      if (!revision) store.addMessage({ ...error, role });
      finish();
      revision?.onError(error.errorMessage);
    };

    const contextHistory = typeof store.getActiveContextWindow === 'function'
      ? store.getActiveContextWindow(4, 250, 15 * 60 * 1000, revision?.id || null)
      : [];

    if (this._activeSpeechQueue) {
      this._activeSpeechQueue.cancel();
      this._activeSpeechQueue = null;
    }
    const speechLang = direction === 'vi_to_hmong' ? 'hmn' : 'vi-VN';
    const speechQueue = typeof translatorService.createStreamingSpeechQueue === 'function'
      ? translatorService.createStreamingSpeechQueue({ lang: speechLang, originalText: cleanText })
      : null;
    this._activeSpeechQueue = speechQueue;

    let pendingRenderText = null;
    let renderRafId = null;
    const scheduleStreamRender = (text) => {
      pendingRenderText = text;
      if (renderRafId !== null || !transEl) return;
      renderRafId = requestAnimationFrame(() => {
        renderRafId = null;
        if (pendingRenderText === null || !transEl) return;
        const contentEl = transEl.querySelector('.stream-trans-content');
        if (contentEl) contentEl.textContent = pendingRenderText;
        if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
      });
    };
    const cancelStreamRender = () => {
      if (renderRafId !== null) {
        cancelAnimationFrame(renderRafId);
        renderRafId = null;
      }
      pendingRenderText = null;
    };

    try {
      await translatorService.translateStream(cleanText, direction, {
        fromVoice: revision?.fromVoice === true,
        contextHistory,
        onToken: (token, currentFull) => {
          scheduleStreamRender(currentFull);
          if (speechQueue && token && currentFull) {
            speechQueue.feed(currentFull);
          }
        },
        onComplete: (res) => {
          cancelStreamRender();
          this.removeStreamingBubble();
          const message = {
            role: role,
            original: res.original,
            translation: res.translation,
            errorMessage: res.errorMessage,
            isHmongTranslation: res.isHmongTranslation,
            source: res.source,
          };
          let saved = true;
          if (revision) {
            saved = store.replaceMessage(revision.id, { ...message, voiceDirection: direction });
          } else {
            store.addMessage(message);
          }
          if (saved) {
            if (speechQueue) speechQueue.finish(res.translation);
            else translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', cleanText);
          } else if (speechQueue) {
            speechQueue.cancel();
          }
          finish();
          if (revision && saved) {
            requestAnimationFrame(() => {
              const row = this.container.querySelector(`.chat-row[data-id="${CSS.escape(revision.id)}"]`);
              row?.scrollIntoView({ block: 'nearest' });
              row?.querySelector('.btn-bubble-revise')?.focus({ preventScroll: true });
            });
          }
        },
        onError: (errRes) => {
          if (speechQueue) speechQueue.cancel();
          showError(errRes);
        },
      });
    } catch (err) {
      if (speechQueue) speechQueue.cancel();
      console.error('Translation stream error:', err);
      if (revision) {
        showError({});
        return;
      }
      this.removeStreamingBubble();
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    }
  }

  showUnrecognizedVoice(direction, errorMessage = 'Chưa nhận dạng được câu nói. Hãy đưa máy lại gần rồi nói lại.') {
    this.removeStreamingBubble();
    store.setState({ recordingState: 'idle' });
    this.setDockMode('collapsed');
    store.addMessage({
      original: '',
      translation: '',
      role: direction === 'vi_to_hmong' ? 'officer' : 'villager',
      voiceDirection: direction,
      source: 'unrecognized_voice',
      isError: true,
      errorMessage,
    });
  }

  async handleRecognizedVoice(recognizedText, needsReview = false, suggestion, nameNeedsReview = false,
    direction = store.getState().direction, recognitionError, vietnameseAlternative, verifiedDetails) {
    const cleanInput = recognizedText?.trim() || '';
    if (!cleanInput && !vietnameseAlternative) return this.showUnrecognizedVoice(direction, recognitionError);

    const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';
    const isOfficer = role === 'officer';
    if (needsReview || vietnameseAlternative) {
      this.removeStreamingBubble();
      store.addMessage({
        original: cleanInput,
        translation: '',
        role,
        voiceDirection: direction,
        suggestion,
        placeNeedsReview: nameNeedsReview === 'place',
        vietnameseAlternative,
        verifiedDetails,
        source: verifiedDetails?.length ? 'incomplete_voice_statement' : 'unverified_voice_transcript',
        isError: true,
        errorMessage: recognitionError || (nameNeedsReview === 'place'
          ? 'Chưa nghe rõ tên xóm. Hãy kiểm tra địa danh trong câu gốc hoặc nói lại.'
          : nameNeedsReview
            ? 'Chưa nghe rõ họ tên. Hãy kiểm tra họ tên trong câu gốc hoặc nói lại.'
            : 'Câu nói chưa được nhận dạng rõ. Bạn có thể sửa câu gốc hoặc nói lại.'),
      });
      store.setState({ recordingState: 'idle' });
      this.setDockMode('collapsed');
      return;
    }

    if (!this.container.querySelector('#streaming-chat-row')) {
      this.createStreamingBubble(role, isOfficer);
    }
    this.updateStreamingSpoken(cleanInput, false);

    const badge = this.container.querySelector('#streaming-live-badge');
    if (badge) {
      badge.innerHTML = `<span class="streaming-pulse-dot"></span><span class="streaming-badge-text">Đang dịch AI...</span>`;
    }

    const transEl = this.container.querySelector('#streaming-trans-text');
    if (transEl) {
      transEl.classList.remove('hidden');
      transEl.innerHTML = `<span class="stream-trans-content"></span><span class="streaming-cursor"></span>`;
    }

    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;

    let settled = false;
    let timeoutId;
    const controller = new AbortController();
    const showVoiceError = (error) => {
      if (settled) return;
      settled = true;
      this.removeStreamingBubble();
      store.addMessage({ ...error, original: cleanInput, role, voiceDirection: direction, suggestion: error.suggestion || suggestion });
      store.setState({ recordingState: 'idle' });
      this.setDockMode('collapsed');
    };
    const timeout = new Promise(resolve => {
      timeoutId = setTimeout(() => {
        showVoiceError(translatorService.voiceTimeoutResult(cleanInput, direction));
        controller.abort();
        resolve();
      }, VOICE_TRANSLATION_TIMEOUT_MS);
    });
    const contextHistory = typeof store.getActiveContextWindow === 'function'
      ? store.getActiveContextWindow(4, 250)
      : [];
    if (this._activeSpeechQueue) {
      this._activeSpeechQueue.cancel();
      this._activeSpeechQueue = null;
    }
    const speechLang = direction === 'vi_to_hmong' ? 'hmn' : 'vi-VN';
    const speechQueue = typeof translatorService.createStreamingSpeechQueue === 'function'
      ? translatorService.createStreamingSpeechQueue({ lang: speechLang, originalText: cleanInput })
      : null;
    this._activeSpeechQueue = speechQueue;
    let voiceRenderText = null;
    let voiceRenderRafId = null;
    const scheduleVoiceRender = (text) => {
      voiceRenderText = text;
      if (voiceRenderRafId !== null || !transEl) return;
      voiceRenderRafId = requestAnimationFrame(() => {
        voiceRenderRafId = null;
        if (voiceRenderText === null || settled || !transEl) return;
        const contentEl = transEl.querySelector('.stream-trans-content');
        if (contentEl) contentEl.textContent = voiceRenderText;
        if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
      });
    };
    const cancelVoiceRender = () => {
      if (voiceRenderRafId !== null) {
        cancelAnimationFrame(voiceRenderRafId);
        voiceRenderRafId = null;
      }
      voiceRenderText = null;
    };
    try {
      await Promise.race([timeout, translatorService.translateStream(cleanInput, direction, {
        fromVoice: true,
        contextHistory,
        signal: controller.signal,
        onToken: (token, currentFull) => {
          if (settled) return;
          scheduleVoiceRender(currentFull);
          if (speechQueue && token && currentFull) {
            speechQueue.feed(currentFull);
          }
        },
        onComplete: (res) => {
          if (settled) return;
          settled = true;
          cancelVoiceRender();
          this.removeStreamingBubble();
          store.addMessage({
            role: role,
            voiceDirection: direction,
            original: res.original,
            translation: res.translation,
            errorMessage: res.errorMessage,
            isHmongTranslation: res.isHmongTranslation,
            source: res.source,
          });
          if (speechQueue) speechQueue.finish(res.translation);
          else translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', cleanInput);
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        },
        onError: (errRes) => {
          if (speechQueue) speechQueue.cancel();
          showVoiceError(errRes);
        },
      })]);
    } catch (err) {
      if (speechQueue) speechQueue.cancel();
      console.error('Translation stream error:', err);
      this.removeStreamingBubble();
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    } finally {
      clearTimeout(timeoutId);
    }
  }

  async startRecordingProcess() {
    const { recordingState, direction } = store.getState();
    if (recordingState !== 'idle') return;
    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    const useWebSpeech = !isRealAndroid && direction === 'vi_to_hmong' && webSpeechService.isSupported;
    const turn = { direction, useWebSpeech };
    this.recordingTurn = turn;

    // Keep app playback out of the microphone capture.
    if (broadcastService.getState().isPlaying) {
      broadcastService.stop('MIC_RECORDING');
    } else {
      translatorService.stopSpeaking();
    }

    this.recordingReady = false;
    this.setDockMode('recording');
    store.setState({ recordingState: 'recording' });

    // 0. Initialize Live Streaming Bubble in Chat View immediately
    const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';
    const isOfficer = role === 'officer';
    this.createStreamingBubble(role, isOfficer, true);

    // 1. Hands-Free Web Speech API on Web browser with automatic silence detection
    if (useWebSpeech) {
      webSpeechService.start(
        'vi-VN',
        (interim, isInterim) => {
          if (this.recordingTurn !== turn) return;
          const label = this.container.querySelector('#mic-status-label');
          if (label && interim) {
            label.textContent = `ðŸ—£ï¸ "${interim}"`;
          }
          this.updateStreamingSpoken(interim, isInterim !== false);
        },
        () => {
          // Auto-stop when speech finishes
          if (this.recordingTurn === turn) this.stopRecordingProcess();
        }
      );
    }

    // 2. AudioRecorder PCM WAV capture with RMS VAD (Auto-stop when silence > 1.2s)
    const started = await audioRecorder.start(
      (freqData) => {
        if (this.waveformCanvas) {
          this.waveformCanvas.draw(freqData);
        }
      },
      () => {
        // Auto-stop when speech finishes
        if (this.recordingTurn === turn) this.stopRecordingProcess();
      },
      () => {
        if (this.recordingTurn !== turn) return;
        this.recordingReady = true;
        this.updateRecordingUI('recording');
        const badge = this.container.querySelector('#streaming-live-badge .streaming-badge-text');
        if (badge?.textContent === MIC_OPENING) badge.textContent = 'Đang lắng nghe...';
        const content = this.container.querySelector('#streaming-original-text .stream-content');
        if (content?.textContent === MIC_OPENING) content.textContent = 'Đang lắng nghe tiếng nói...';
      },
      async () => {
        if (this.recordingTurn !== turn) return;
        await this.cancelRecordingProcess();
        this.showUnrecognizedVoice(direction, 'Micro bị ngắt giữa chừng. Hãy kiểm tra micro rồi nói lại.');
      }
    );

    if (this.recordingTurn === turn && started === false && !(useWebSpeech && webSpeechService.isListening)) {
      this.recordingTurn = null;
      console.warn('[!] Không thể kích hoạt microphone');
      store.setState({ recordingState: 'error' });
      const label = this.container.querySelector('#mic-status-label');
      if (label) label.textContent = 'Lỗi truy cập microphone';
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    }
  }

  async cancelRecordingProcess() {
    if (!this.recordingTurn) return;
    const { useWebSpeech } = this.recordingTurn;
    this.recordingTurn = null;
    this.removeStreamingBubble();
    await audioRecorder.cancel();
    if (useWebSpeech) {
      try { webSpeechService.stop(); } catch (e) {}
    }
    if (this.waveformCanvas) {
      this.waveformCanvas.clear();
    }
    store.setState({ recordingState: 'idle' });
    this.setDockMode('collapsed');
  }

  async stopRecordingProcess() {
    if (!this.recordingTurn || store.getState().recordingState !== 'recording') return;
    const { direction, useWebSpeech } = this.recordingTurn;
    this.recordingTurn = null;

    store.setState({ recordingState: 'processing' });
    const label = this.container.querySelector('#mic-status-label');
    if (label) {
      label.innerHTML = `<span class="spinner-icon"></span><span>Đang dịch câu nói...</span>`;
    }

    try {
      const webSpeechPromise = useWebSpeech ? webSpeechService.stop() : null;
      const audioBlob = await audioRecorder.stop({ filterForMong: direction === 'hmong_to_vi' });
      this.waveformCanvas?.clear();
      let recognizedText = '';
      let needsReview = false;
      let suggestion;
      let nameNeedsReview = false;
      let recognitionError;
      let vietnameseAlternative;
      let verifiedDetails;
      if (webSpeechPromise) {
        recognizedText = await webSpeechPromise;
      }
      if (!audioBlob && !recognizedText?.trim()) {
        this.showUnrecognizedVoice(direction, 'Chưa thu đủ âm thanh. Hãy chờ micro sẵn sàng rồi nói lại cả câu.');
        return;
      }
      if (!recognizedText || recognizedText.trim().length === 0) {
        const result = await translatorService.transcribe(audioBlob, direction, {
          onWaiting: () => {
            if (label) label.textContent = 'Đang nạp bộ nhận dạng giọng nói…';
          },
        });
        recognizedText = result.text;
        needsReview = result.needsReview;
        suggestion = result.suggestion;
        nameNeedsReview = result.placeNeedsReview ? 'place' : result.nameNeedsReview;
        recognitionError = result.errorMessage;
        vietnameseAlternative = result.vietnameseAlternative;
        verifiedDetails = result.verifiedDetails;
      }

      if (!recognizedText?.trim() && !vietnameseAlternative) {
        this.showUnrecognizedVoice(direction, recognitionError);
        return;
      }

      await this.handleRecognizedVoice(recognizedText, needsReview, suggestion, nameNeedsReview, direction,
        recognitionError, vietnameseAlternative, verifiedDetails);
    } catch (err) {
      console.error('ASR / Translation error:', err);
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    }
  }

  updateDirectionUI(direction) {
    const btnVi = this.container.querySelector('#btn-dir-vi');
    const btnHmong = this.container.querySelector('#btn-dir-hmong');

    const isVi = direction === 'vi_to_hmong';
    if (btnVi) {
      btnVi.classList.toggle('active', isVi);
      btnVi.setAttribute('aria-pressed', isVi);
    }
    if (btnHmong) {
      btnHmong.classList.toggle('active', !isVi);
      btnHmong.setAttribute('aria-pressed', !isVi);
    }
  }

  updateContextBar(state) {
    const btnToggle = this.container.querySelector('#btn-toggle-context');
    const pillText = this.container.querySelector('#context-pill-text');
    if (!btnToggle || !pillText) return;
    const enabled = Boolean(state?.contextMeta?.contextEnabled);
    const activeCount = enabled && typeof store.getActiveContextWindow === 'function'
      ? store.getActiveContextWindow(4, 250).length
      : 0;
    btnToggle.classList.toggle('active', enabled);
    btnToggle.setAttribute('aria-pressed', String(enabled));
    const labels = STRINGS.contextBar || {};
    pillText.textContent = enabled
      ? `${labels.active || 'Ngữ cảnh'}: ${activeCount}/4 câu`
      : (labels.singleMode || 'Dịch câu đơn');
  }

  updateRecordingUI(recordingState) {
    const label = this.container.querySelector('#mic-status-label');
    const micBtn = this.container.querySelector('#btn-main-mic');
    const cancel = this.container.querySelector('#btn-cancel-recording');
    if (cancel) cancel.disabled = recordingState !== 'recording';
    if (!label) return;

    label.className = 'mic-helper-text';

    switch (recordingState) {
      case 'recording':
        label.classList.add('recording');
        label.textContent = this.recordingReady
          ? 'Micro đã sẵn sàng. Bạn có thể nói.'
          : MIC_OPENING;
        if (micBtn) micBtn.setAttribute('aria-label', label.textContent);
        break;

      case 'processing':
        label.classList.add('processing');
        label.innerHTML = `<span class="spinner-icon"></span><span>${STRINGS.recording.processing}</span>`;
        if (micBtn) micBtn.setAttribute('aria-label', STRINGS.recording.processing);
        break;

      case 'error':
        label.classList.add('error');
        label.textContent = STRINGS.recording.error;
        if (micBtn) micBtn.setAttribute('aria-label', STRINGS.recording.error);
        break;

      case 'idle':
      default:
        const isAiStarting = typeof window.AndroidLlama !== 'undefined' &&
                             typeof window.AndroidLlama.isAiReady === 'function' &&
                             !window.AndroidLlama.isAiReady();
        label.textContent = isAiStarting
          ? 'Đang nạp AI ngoại tuyến…'
          : STRINGS.recording.idle;
        if (micBtn) micBtn.setAttribute('aria-label', STRINGS.recording.idle);
        break;
    }
  }

  renderMessages(messages, preserveScroll = false) {
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (!chatScroll) return;
    const previousScrollOffset = preserveScroll ? chatScroll.scrollHeight - chatScroll.scrollTop : 0;

    if (!messages || messages.length === 0) {
      this.visibleMessageCount = CHAT_HISTORY_PAGE_SIZE;
      chatScroll.innerHTML = `
        <div class="empty-chat-state">
          <svg class="empty-chat-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
            <line x1="9" y1="9" x2="15" y2="9"></line>
            <line x1="9" y1="13" x2="13" y2="13"></line>
          </svg>
          <div class="empty-chat-text">${STRINGS.chat.emptyDesc}</div>
        </div>
      `;
      return;
    }

    const hiddenCount = Math.max(0, messages.length - this.visibleMessageCount);
    const earlier = hiddenCount > 0 ? `<button type="button" class="chat-history-earlier touch-target">
      Xem câu trước (${Math.min(CHAT_HISTORY_PAGE_SIZE, hiddenCount)})</button>` : '';
    chatScroll.innerHTML = earlier + messages.slice(hiddenCount).map((m) => {
      if (m.type === 'session_divider') {
        const divLabel = STRINGS.contextBar?.divider || 'Bắt đầu phiên hội thoại mới';
        return `<div class="chat-session-divider" data-id="${m.id}" role="separator"><span>${this.escapeHtml(divLabel)} (${this.escapeHtml(m.timestamp || '')})</span></div>`;
      }
      const isOfficer = m.role === 'officer';
      const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
      const transColorClass = m.isHmongTranslation ? 'is-hmong' : 'is-vi';
      const vietnameseAlternative = m.voiceDirection === 'hmong_to_vi' && m.vietnameseAlternative;
      const canReviseVoice = (m.original || vietnameseAlternative) &&
        ['vi_to_hmong', 'hmong_to_vi'].includes(m.voiceDirection);
      const canRetryVoice = ['unrecognized_voice', 'unverified_voice_transcript', 'incomplete_voice_statement',
        'voice_translation_timeout'].includes(m.source) &&
        ['vi_to_hmong', 'hmong_to_vi'].includes(m.voiceDirection);

      return `
        <article class="chat-row ${m.role}" data-id="${m.id}">
          <div class="bubble">
            <div class="bubble-head">
              <span class="bubble-role-tag">${roleLabel}</span>
              <div class="bubble-actions-group">
                <!-- Pin to Broadcast button -->
                ${m.isError ? '' : `<button class="btn-bubble-action btn-bubble-pin touch-target" data-vi="${this.escapeHtml(m.isHmongTranslation === false ? m.translation : m.original)}" data-hmong="${this.escapeHtml(m.isHmongTranslation === false ? m.original : m.translation)}" title="${STRINGS.chat.pinToBroadcast}" aria-label="${STRINGS.chat.pinToBroadcast}">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                    <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                  </svg>
                </button>`}

                <!-- Speaker audio button -->
                ${m.isError ? '' : `<button class="btn-bubble-play touch-target" data-text="${this.escapeHtml(m.translation)}" data-original="${this.escapeHtml(m.original)}" data-lang="${m.isHmongTranslation ? 'hmn' : 'vi-VN'}" aria-label="${STRINGS.chat.playSpeech}">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                    <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                    <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
                  </svg>
                </button>`}
              </div>
            </div>

            <!-- Original sentence (small, muted) -->
            ${m.original ? `<div class="bubble-original">${this.escapeHtml(m.original)}</div>` : ''}
            ${canReviseVoice ? `<form class="bubble-voice-revision" data-direction="${m.voiceDirection}" hidden>
              ${m.suggestion && !m.placeNeedsReview ? '<p>Gợi ý sửa câu nhận dạng. Hãy kiểm tra trước khi dịch.</p>' : ''}
              <input class="chat-text-field" name="original" type="text" value="${this.escapeHtml(m.placeNeedsReview ? m.original : m.suggestion || m.original)}" aria-label="Câu gốc nhận dạng" autocomplete="off" required>
              <p class="bubble-revision-error" role="status" hidden></p>
              <div class="bubble-voice-revision-actions">
                <button type="button" class="btn-bubble-cancel-revision">Hủy</button>
                <button type="submit">Dịch lại</button>
              </div>
            </form>` : ''}


            <!-- Translation (large, bold; Hmong in teal) -->
            ${m.isError
              ? `<div class="bubble-error-note" role="status">
                  ${this.escapeHtml(m.errorMessage || 'Chưa kết nối được bộ máy dịch. Hãy kiểm tra trạng thái AI trong Cài đặt.')}
                  ${m.verifiedSentences?.length ? '<p>Câu đã dịch được</p><ul>' +
                    m.verifiedSentences.map(({ original, translation }) =>
                      '<li>' + this.escapeHtml(original) + ' → ' + this.escapeHtml(translation) + '</li>').join('') +
                    '</ul>' : ''}
                  ${m.verifiedDetails?.length ? `<p>${m.source === 'incomplete_voice_statement' ? 'Phần đã dịch' : 'Cụm đọc được trong câu gốc'}</p><ul>${
                    m.verifiedDetails.map(item => `<li>${this.escapeHtml(item)}</li>`).join('')
                  }</ul>` : ''}
                </div>`
              : `<div class="bubble-translation ${transColorClass}">${this.escapeHtml(m.translation)}</div>`}

            <!-- Bubble footer meta -->
            <div class="bubble-actions-row">
              <span class="bubble-footer-meta">${m.timestamp}</span>
              ${canReviseVoice && m.original ? `<button type="button" class="btn-bubble-revise btn-bubble-revise-original" aria-expanded="false">Sửa câu gốc</button>` : ''}
              ${vietnameseAlternative ? `<button type="button" class="btn-bubble-revise btn-bubble-revise-vietnamese" aria-expanded="false" data-transcript="${this.escapeHtml(vietnameseAlternative)}">Kiểm tra câu tiếng Việt</button>` : ''}
              ${canRetryVoice ? `<button type="button" class="btn-bubble-revise btn-bubble-retry-recording" data-direction="${m.voiceDirection}">Nói lại</button>` : ''}

              ${m.isHmongTranslation && !m.isError
                ? `<button type="button" class="btn-bubble-verify" data-hmong="${this.escapeHtml(m.translation)}" title="Dịch ngược sang tiếng Việt để kiểm tra lại ý" style="font-size:11px;padding:2px 8px;border-radius:10px;border:1px solid rgba(13,148,136,0.35);background:rgba(13,148,136,0.08);color:#0f766e;cursor:pointer;margin-left:8px;">↩ Kiểm chứng</button>`
                : ''}
            </div>
            ${m.isHmongTranslation && !m.isError
              ? `<div class="bubble-backtrans-note" hidden style="margin-top:6px;padding:6px 8px;border-radius:8px;background:rgba(15,118,110,0.07);color:#115e59;font-size:12px;line-height:1.4;"></div>`
              : ''}
          </div>
        </article>
      `;
    }).join('');

    chatScroll.querySelector('.chat-history-earlier')?.addEventListener('click', () => {
      this.visibleMessageCount += CHAT_HISTORY_PAGE_SIZE;
      this.renderMessages(store.getState().messages, true);
      chatScroll.querySelector('.chat-history-earlier')?.focus({ preventScroll: true });
    });

    chatScroll.querySelectorAll('.btn-bubble-retry-recording').forEach((button) => {
      button.addEventListener('click', () => {
        if (store.getState().recordingState !== 'idle') return;
        store.setState({ direction: button.dataset.direction });
        this.startRecordingProcess();
      });
    });

    chatScroll.querySelectorAll('.bubble-voice-revision').forEach((form) => {
      const bubble = form.closest('.bubble');
      const originalButton = bubble.querySelector('.btn-bubble-revise-original');
      const vietnameseButton = bubble.querySelector('.btn-bubble-revise-vietnamese');
      const field = form.elements.namedItem('original');
      const error = form.querySelector('.bubble-revision-error');
      const id = form.closest('.chat-row').dataset.id;
      const originalDirection = form.dataset.direction;
      let activeButton;
      const close = () => {
        form.reset();
        error.hidden = true;
        form.hidden = true;
        activeButton?.setAttribute('aria-expanded', 'false');
        activeButton?.focus();
        activeButton = null;
      };

      const open = (button, direction, draft) => {
        if (store.getState().recordingState !== 'idle') return;
        if (!form.hidden && activeButton === button) {
          close();
          return;
        }
        activeButton?.setAttribute('aria-expanded', 'false');
        activeButton = button;
        form.dataset.direction = direction;
        field.value = draft;
        error.hidden = true;
        form.hidden = false;
        button.setAttribute('aria-expanded', 'true');
        field.focus();
      };
      originalButton?.addEventListener('click', () => open(originalButton, originalDirection, field.defaultValue));
      vietnameseButton?.addEventListener('click', () => open(
        vietnameseButton, 'vi_to_hmong', vietnameseButton.dataset.transcript));
      form.querySelector('.btn-bubble-cancel-revision').addEventListener('click', close);
      form.addEventListener('submit', (event) => {
        event.preventDefault();
        const text = field.value.trim();
        if (text && store.getState().recordingState === 'idle') {
          error.hidden = true;
          this.processTextInput(text, form.dataset.direction, {
            id,
            fromVoice: !!vietnameseButton && activeButton === vietnameseButton &&
              text === vietnameseButton.dataset.transcript,
            onError: (message) => {
              if (!form.isConnected) return;
              error.textContent = message || 'Chưa dịch được câu đã sửa. Bạn có thể thử lại.';
              error.hidden = false;
              field.focus();
            },
          });
        }
      });
    });

    // Attach TTS audio listeners to speaker buttons
    chatScroll.querySelectorAll('.btn-bubble-play').forEach((btn) => {
      btn.addEventListener('click', async () => {
        if (this._activeSpeechQueue) {
          this._activeSpeechQueue.cancel();
          this._activeSpeechQueue = null;
        }
        const text = btn.dataset.text;
        const original = btn.dataset.original;
        const lang = btn.dataset.lang;
        btn.classList.add('playing');
        await translatorService.speak(text, lang, original);
        btn.classList.remove('playing');
      });
    });

    // Attach Pin to Broadcast listeners
    chatScroll.querySelectorAll('.btn-bubble-pin').forEach((btn) => {
      btn.addEventListener('click', () => {
        const vi = btn.dataset.vi;
        const hmong = btn.dataset.hmong;
        const isVerified = hmong !== '[Hmoob – cần bổ sung]';
        broadcastService.setSentence({ vi, hmong, verified: isVerified });

        if (window.__monglinkApp) {
          window.__monglinkApp.switchTab('broadcast');
        }
      });
    });

    // Attach Back-Translation Verification listeners for Hmong bubbles
    chatScroll.querySelectorAll('.btn-bubble-verify').forEach((btn) => {
      btn.addEventListener('click', async () => {
        const bubble = btn.closest('.bubble');
        const noteEl = bubble ? bubble.querySelector('.bubble-backtrans-note') : null;
        const hmongText = btn.dataset.hmong;
        if (!noteEl || !hmongText) return;

        btn.disabled = true;
        noteEl.hidden = false;
        noteEl.textContent = 'Đang dịch ngược kiểm chứng...';
        try {
          const backRes = await translatorService.translate(hmongText, 'hmong_to_vi', { contextHistory: [] });
          if (backRes && !backRes.isError && backRes.translation) {
            noteEl.textContent = `↩ Dịch ngược: ${backRes.translation}`;
          } else {
            noteEl.textContent = backRes?.errorMessage || 'Không thể dịch ngược lúc này.';
          }
        } catch (err) {
          noteEl.textContent = 'Không thể dịch ngược lúc này.';
        } finally {
          btn.disabled = false;
        }
      });
    });

    requestAnimationFrame(() => {
      chatScroll.scrollTop = chatScroll.scrollHeight - previousScrollOffset;
    });
  }

  escapeHtml(str) {
    if (!str) return '';
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }
}
