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

export class ChatTab {
  constructor(containerElement) {
    this.container = containerElement;
    this.waveformCanvas = null;
    this.quickChips = null;
    this.pressStartTime = 0;
    this.isHolding = false;
    this.dockMode = 'collapsed'; // 'collapsed' | 'typing' | 'recording'
    this.isChipsOpen = false;

    this.renderShell();
    this.bindEvents();
    this.renderMessages(store.getState().messages);

    // Subscribe to state changes
    store.subscribe((state) => {
      this.updateDirectionUI(state.direction);
      this.renderMessages(state.messages);
      this.updateRecordingUI(state.recordingState);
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
        this.removeStreamingBubble();
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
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
    } else if (mode === 'recording') {
      const label = this.container.querySelector('#mic-status-label');
      if (label) label.textContent = 'Đang lắng nghe... Tự động gửi khi bạn dừng nói';
    } else {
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
        const text = textInput.value;
        textInput.value = '';
        this.setDockMode('collapsed');
        this.processTextInput(text);
      });
    }
  }

  createStreamingBubble(role, isOfficer) {
    this.removeStreamingBubble();
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (!chatScroll) return;

    const emptyState = chatScroll.querySelector('.empty-chat-state');
    if (emptyState) {
      emptyState.classList.add('hidden');
    }

    const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
    const isHmongTranslation = store.getState().direction === 'vi_to_hmong';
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
            <span class="streaming-badge-text">Đang lắng nghe...</span>
          </div>
        </div>

        <!-- Spoken input: begins as interim muted gray text with blinking cursor -->
        <div class="bubble-original interim-text" id="streaming-original-text">
          <span class="stream-content">Đang lắng nghe tiếng nói...</span><span class="streaming-cursor"></span>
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

  async processTextInput(text) {
    const cleanText = (text || '').trim();
    if (!cleanText) return;

    store.setState({ recordingState: 'processing' });
    const direction = store.getState().direction;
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

    try {
      await translatorService.translateStream(cleanText, direction, {
        onToken: (_token, currentFull) => {
          if (transEl) {
            const contentEl = transEl.querySelector('.stream-trans-content');
            if (contentEl) contentEl.textContent = currentFull;
            if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
          }
        },
        onComplete: (res) => {
          this.removeStreamingBubble();
          store.addMessage({
            role: role,
            original: res.original,
            translation: res.translation,
            errorMessage: res.errorMessage,
            isHmongTranslation: res.isHmongTranslation,
            source: res.source,
          });
          translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', cleanText);
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        },
        onError: (errRes) => {
          this.removeStreamingBubble();
          store.addMessage(errRes);
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        }
      });
    } catch (err) {
      console.error('Translation stream error:', err);
      this.removeStreamingBubble();
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    }
  }

  async handleRecognizedVoice(recognizedText) {
    if (!recognizedText || recognizedText.trim().length === 0) {
      this.removeStreamingBubble();
      store.setState({ recordingState: 'idle' });
      this.setDockMode('collapsed');
      return;
    }

    const cleanInput = recognizedText.trim();
    const direction = store.getState().direction;
    const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';
    const isOfficer = role === 'officer';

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

    try {
      await translatorService.translateStream(cleanInput, direction, {
        onToken: (_token, currentFull) => {
          if (transEl) {
            const contentEl = transEl.querySelector('.stream-trans-content');
            if (contentEl) contentEl.textContent = currentFull;
            if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
          }
        },
        onComplete: (res) => {
          this.removeStreamingBubble();
          store.addMessage({
            role: role,
            original: res.original,
            translation: res.translation,
            errorMessage: res.errorMessage,
            isHmongTranslation: res.isHmongTranslation,
            source: res.source,
          });
          translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', cleanInput);
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        },
        onError: (errRes) => {
          this.removeStreamingBubble();
          store.addMessage(errRes);
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        }
      });
    } catch (err) {
      console.error('Translation stream error:', err);
      this.removeStreamingBubble();
      store.setState({ recordingState: 'error' });
      setTimeout(() => {
        store.setState({ recordingState: 'idle' });
        this.setDockMode('collapsed');
      }, 2000);
    }
  }

  async startRecordingProcess() {
    if (store.getState().recordingState === 'recording') return;

    // Safety constraint: Starting a recording must pause any ongoing broadcast playback
    if (broadcastService.getState().isPlaying) {
      broadcastService.stop('MIC_RECORDING');
    }

    this.setDockMode('recording');
    store.setState({ recordingState: 'recording' });

    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;

    // 0. Initialize Live Streaming Bubble in Chat View immediately
    const direction = store.getState().direction;
    const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';
    const isOfficer = role === 'officer';
    this.createStreamingBubble(role, isOfficer);

    // 1. Hands-Free Web Speech API on Web browser with automatic silence detection
    if (!isRealAndroid && webSpeechService.isSupported) {
      const lang = direction === 'vi_to_hmong' ? 'vi-VN' : 'vi-VN';
      webSpeechService.start(
        lang,
        (interim, isInterim) => {
          const label = this.container.querySelector('#mic-status-label');
          if (label && interim) {
            label.textContent = `ðŸ—£ï¸ "${interim}"`;
          }
          this.updateStreamingSpoken(interim, isInterim !== false);
        },
        () => {
          // Auto-stop when speech finishes
          this.stopRecordingProcess();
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
        this.stopRecordingProcess();
      }
    );

    if (started === false && !webSpeechService.isListening) {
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
    this.removeStreamingBubble();
    await audioRecorder.cancel();
    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    if (!isRealAndroid && webSpeechService.isSupported) {
      try { webSpeechService.stop(); } catch (e) {}
    }
    if (this.waveformCanvas) {
      this.waveformCanvas.clear();
    }
    store.setState({ recordingState: 'idle' });
    this.setDockMode('collapsed');
  }

  async stopRecordingProcess() {
    if (store.getState().recordingState !== 'recording') return;

    store.setState({ recordingState: 'processing' });
    const label = this.container.querySelector('#mic-status-label');
    if (label) {
      label.innerHTML = `<span class="spinner-icon"></span><span>Đang dịch câu nói...</span>`;
    }

    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;

    let webSpeechPromise = null;
    if (!isRealAndroid && webSpeechService.isSupported) {
      webSpeechPromise = webSpeechService.stop();
    }

    const audioBlob = await audioRecorder.stop();
    if (this.waveformCanvas) {
      this.waveformCanvas.clear();
    }

    try {
      const direction = store.getState().direction;
      let recognizedText = '';
      if (webSpeechPromise) {
        recognizedText = await webSpeechPromise;
      }
      if (!recognizedText || recognizedText.trim().length === 0) {
        recognizedText = await translatorService.transcribe(audioBlob, direction);
      }

      if (!recognizedText || recognizedText.trim().length === 0) {
        console.warn('[!] Không nhận diện được âm thanh từ microphone');
        this.removeStreamingBubble();
        store.setState({ recordingState: 'error' });
        if (label) {
          label.textContent = 'Chưa nghe thấy tiếng nói, vui lòng thử lại';
        }
        setTimeout(() => {
          store.setState({ recordingState: 'idle' });
          this.setDockMode('collapsed');
        }, 1800);
        return;
      }

      await this.handleRecognizedVoice(recognizedText);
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

  updateRecordingUI(recordingState) {
    const label = this.container.querySelector('#mic-status-label');
    const micBtn = this.container.querySelector('#btn-main-mic');
    if (!label) return;

    label.className = 'mic-helper-text';

    switch (recordingState) {
      case 'recording':
        label.classList.add('recording');
        label.textContent = 'Đang lắng nghe... Tự động gửi khi bạn dừng nói';
        if (micBtn) micBtn.setAttribute('aria-label', STRINGS.recording.recording);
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
          ? '⚡ Đang nạp AI ngoại tuyến... (khoảng 2-3s)' 
          : STRINGS.recording.idle;
        if (micBtn) micBtn.setAttribute('aria-label', STRINGS.recording.idle);
        break;
    }
  }

  renderMessages(messages) {
    const chatScroll = this.container.querySelector('#chat-scroll-area');
    if (!chatScroll) return;

    if (!messages || messages.length === 0) {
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

    chatScroll.innerHTML = messages.map((m) => {
      const isOfficer = m.role === 'officer';
      const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
      const transColorClass = m.isHmongTranslation ? 'is-hmong' : 'is-vi';

      return `
        <article class="chat-row ${m.role}" data-id="${m.id}">
          <div class="bubble">
            <div class="bubble-head">
              <span class="bubble-role-tag">${roleLabel}</span>
              <div class="bubble-actions-group">
                <!-- Pin to Broadcast button -->
                ${m.isError ? '' : `<button class="btn-bubble-action btn-bubble-pin touch-target" data-vi="${this.escapeHtml(m.original)}" data-hmong="${this.escapeHtml(m.translation)}" title="${STRINGS.chat.pinToBroadcast}" aria-label="${STRINGS.chat.pinToBroadcast}">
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
            <div class="bubble-original">${this.escapeHtml(m.original)}</div>

            <!-- Translation (large, bold; Hmong in teal) -->
            ${m.isError
              ? `<div class="bubble-error-note" role="status">${this.escapeHtml(m.errorMessage || 'Chưa kết nối được bộ máy dịch. Hãy kiểm tra trạng thái AI trong Cài đặt.')}</div>`
              : `<div class="bubble-translation ${transColorClass}">${this.escapeHtml(m.translation)}</div>`}

            <!-- Bubble footer meta -->
            <div class="bubble-actions-row">
              <span class="bubble-footer-meta">${m.timestamp}</span>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Attach TTS audio listeners to speaker buttons
    chatScroll.querySelectorAll('.btn-bubble-play').forEach((btn) => {
      btn.addEventListener('click', async () => {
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

    // Auto-scroll to latest
    requestAnimationFrame(() => {
      chatScroll.scrollTop = chatScroll.scrollHeight;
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
