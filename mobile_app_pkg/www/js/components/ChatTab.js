/**
 * js/components/ChatTab.js
 * Renders Tab 1: Two-way Voice Interpretation between Officer and Villager.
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
    this.isToggleMode = false;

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

    window.addEventListener('speechResult', async (e) => {
      const recognizedText = e.detail?.text;
      if (recognizedText && recognizedText.trim().length > 0) {
        store.setState({ recordingState: 'processing' });
        await this.handleRecognizedVoice(recognizedText.trim());
      } else {
        store.setState({ recordingState: 'idle' });
      }
    });

    window.addEventListener('speechError', (e) => {
      console.warn('Native speech recognition error:', e.detail?.error);
      store.setState({ recordingState: 'error' });
      setTimeout(() => store.setState({ recordingState: 'idle' }), 2000);
    });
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

      <!-- Alert Banner Slot -->
      <!-- c) Scrollable Chat Messages Area -->
      <main class="chat-scroll-area" id="chat-scroll-area" role="log" aria-live="polite">
        <!-- Messages rendered dynamically -->
      </main>

      <!-- d) Quick Phrase Chips Deck -->
      <div id="quick-chips-slot"></div>

      <!-- Text Input Bar (Direct Typing / Testing) -->
      <form class="chat-input-bar" id="chat-input-form" aria-label="Nhập câu hội thoại">
        <input type="text" id="chat-text-input" class="chat-text-field" placeholder="Nhập câu tiếng Việt hoặc Hmoob để dịch & phát loa..." autocomplete="off">
        <button type="submit" id="btn-chat-send" class="btn-send-chat" aria-label="Gửi và Dịch">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
            <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
          </svg>
        </button>
      </form>

      <!-- e) Recording Zone (Fixed above tab bar) -->
      <section class="recording-dock" aria-label="Khu vực thu âm đàm thoại">
        <!-- Waveform Canvas -->
        <div class="waveform-container" id="waveform-wrap">
          <canvas id="waveform-canvas"></canvas>
        </div>

        <!-- Helper Text / Status -->
        <div class="mic-helper-text" id="mic-status-label" role="status">
          ${STRINGS.recording.idle}
        </div>

        <!-- Central 86px Mic Button -->
        <div class="mic-btn-wrapper">
          <button class="btn-central-mic" id="btn-main-mic" type="button"
            aria-label="${STRINGS.recording.idle}"
            title="Nhấn giữ để nói (hoặc nhấn phím Cách khi chọn nút này)">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
              <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
            </svg>
          </button>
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

  bindEvents() {
    const btnVi = this.container.querySelector('#btn-dir-vi');
    const btnHmong = this.container.querySelector('#btn-dir-hmong');
    const micBtn = this.container.querySelector('#btn-main-mic');

    // Direction switching
    btnVi.addEventListener('click', () => {
      store.setState({ direction: 'vi_to_hmong' });
    });

    btnHmong.addEventListener('click', () => {
      store.setState({ direction: 'hmong_to_vi' });
    });

    // ─── Recording Interactions (Press & Hold + Tap Toggle + Keyboard) ───

    // Pointer Events for Press & Hold
    micBtn.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      this.pressStartTime = Date.now();
      this.isHolding = true;
      micBtn.setPointerCapture(e.pointerId);
      this.startRecordingProcess();
    });

    micBtn.addEventListener('pointerup', (e) => {
      e.preventDefault();
      try { micBtn.releasePointerCapture(e.pointerId); } catch (err) {}
      const duration = Date.now() - this.pressStartTime;

      if (this.isHolding) {
        this.isHolding = false;
        // If released within 280ms, interpret as tap-toggle mode
        if (duration < 280) {
          if (!this.isToggleMode) {
            this.isToggleMode = true; // keep recording until next tap
            return;
          } else {
            this.isToggleMode = false;
            this.stopRecordingProcess();
            return;
          }
        } else {
          this.isToggleMode = false;
          this.stopRecordingProcess();
        }
      }
    });

    micBtn.addEventListener('pointercancel', () => {
      if (this.isHolding) {
        this.isHolding = false;
        this.isToggleMode = false;
        this.stopRecordingProcess();
      }
    });

    // Keyboard Accessibility (Space key toggles recording when focused)
    micBtn.addEventListener('keydown', (e) => {
      if (e.code === 'Space' || e.key === ' ') {
        e.preventDefault();
        const current = store.getState().recordingState;
        if (current === 'idle') {
          this.startRecordingProcess();
        } else if (current === 'recording') {
          this.stopRecordingProcess();
        }
      }
    });

    // Text Input Form (Type any sentence to translate & speak)
    const inputForm = this.container.querySelector('#chat-input-form');
    const textInput = this.container.querySelector('#chat-text-input');
    if (inputForm && textInput) {
      inputForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = textInput.value;
        textInput.value = '';
        this.processTextInput(text);
      });
    }
  }

  async processTextInput(text) {
    const cleanText = (text || '').trim();
    if (!cleanText) return;

    store.setState({ recordingState: 'processing' });
    try {
      const direction = store.getState().direction;
      const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';

      // 2. Real AI Translation
      const res = await translatorService.translate(cleanText, direction);

      // 3. Add to chat & handle error vs success
      if (res.isError) {
        store.addMessage({
          role: role,
          original: res.original,
          translation: res.translation,
          errorMessage: res.errorMessage,
          isHmongTranslation: res.isHmongTranslation,
          source: res.source || 'ai_offline',
          isError: true,
        });
      } else {
        store.addMessage({
          role: role,
          original: res.original,
          translation: res.translation,
          errorMessage: res.errorMessage,
          isHmongTranslation: res.isHmongTranslation,
          source: res.source,
        });
        // 4. Auto speak neural voice output CHỈ khi suy luận AI thành công thật sự
        translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', cleanText);
      }

      store.setState({ recordingState: 'idle' });
    } catch (err) {
      console.error('Translation error:', err);
      store.setState({ recordingState: 'error' });
      setTimeout(() => store.setState({ recordingState: 'idle' }), 2000);
    }
  }

  async handleRecognizedVoice(recognizedText) {
    if (!recognizedText || recognizedText.trim().length === 0) {
      store.setState({ recordingState: 'idle' });
      return;
    }

    try {
      const direction = store.getState().direction;
      const role = direction === 'vi_to_hmong' ? 'officer' : 'villager';

      // 2. Real AI Translate
      const res = await translatorService.translate(recognizedText, direction);

      // 3. Append message to chat & handle error vs success
      if (res.isError) {
        store.addMessage({
          role: role,
          original: res.original,
          translation: res.translation,
          errorMessage: res.errorMessage,
          isHmongTranslation: res.isHmongTranslation,
          source: res.source || 'ai_offline',
          isError: true,
        });
      } else {
        store.addMessage({
          role: role,
          original: res.original,
          translation: res.translation,
          errorMessage: res.errorMessage,
          isHmongTranslation: res.isHmongTranslation,
          source: res.source,
        });
        // 4. Auto speak neural voice output CHỈ khi suy luận AI thành công thật sự
        translatorService.speak(res.translation, res.isHmongTranslation ? 'hmn' : 'vi-VN', recognizedText);
      }

      store.setState({ recordingState: 'idle' });
    } catch (err) {
      console.error('Translation error:', err);
      store.setState({ recordingState: 'error' });
      setTimeout(() => store.setState({ recordingState: 'idle' }), 2000);
    }
  }

  async startRecordingProcess() {
    if (store.getState().recordingState === 'recording') return;

    // Safety constraint: Starting a recording must pause any ongoing broadcast playback
    if (broadcastService.getState().isPlaying) {
      broadcastService.stop('MIC_RECORDING');
    }

    // Thu âm WAV để đưa vào Whisper Model (Tiny cho tiếng Việt, Large cho tiếng Mông)
    store.setState({ recordingState: 'recording' });

    // Kích hoạt Web Speech API nếu chạy trên trình duyệt web
    if (!window.AndroidLlama && webSpeechService.isSupported) {
      const direction = store.getState().direction;
      const lang = direction === 'vi_to_hmong' ? 'vi-VN' : 'vi-VN';
      webSpeechService.start(lang, (interim) => {
        const label = this.container.querySelector('#mic-status-label');
        if (label && interim) {
          label.textContent = interim;
        }
      });
    }

    await audioRecorder.start((freqData) => {
      if (this.waveformCanvas) {
        this.waveformCanvas.draw(freqData);
      }
    });
  }

  async stopRecordingProcess() {
    if (store.getState().recordingState !== 'recording') return;

    store.setState({ recordingState: 'processing' });

    // Thu thập kết quả từ Web Speech API nếu đang chạy trên web
    let webSpeechPromise = null;
    if (!window.AndroidLlama && webSpeechService.isSupported) {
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
        store.setState({ recordingState: 'error' });
        setTimeout(() => store.setState({ recordingState: 'idle' }), 2000);
        return;
      }

      await this.handleRecognizedVoice(recognizedText);
    } catch (err) {
      console.error('ASR / Translation error:', err);
      store.setState({ recordingState: 'error' });
      setTimeout(() => store.setState({ recordingState: 'idle' }), 2000);
    }
  }

  updateDirectionUI(direction) {
    const btnVi = this.container.querySelector('#btn-dir-vi');
    const btnHmong = this.container.querySelector('#btn-dir-hmong');

    const isVi = direction === 'vi_to_hmong';
    btnVi.classList.toggle('active', isVi);
    btnVi.setAttribute('aria-pressed', isVi);

    btnHmong.classList.toggle('active', !isVi);
    btnHmong.setAttribute('aria-pressed', !isVi);
  }

  updateRecordingUI(recordingState) {
    const micBtn = this.container.querySelector('#btn-main-mic');
    const label = this.container.querySelector('#mic-status-label');
    const waveWrap = this.container.querySelector('#waveform-wrap');

    micBtn.className = 'btn-central-mic';
    label.className = 'mic-helper-text';
    waveWrap.classList.remove('active');

    switch (recordingState) {
      case 'recording':
        micBtn.classList.add('recording');
        label.classList.add('recording');
        label.textContent = STRINGS.recording.recording;
        waveWrap.classList.add('active');
        micBtn.setAttribute('aria-label', STRINGS.recording.recording);
        break;

      case 'processing':
        label.classList.add('processing');
        label.innerHTML = `<span class="spinner-icon"></span><span>${STRINGS.recording.processing}</span>`;
        micBtn.setAttribute('aria-label', STRINGS.recording.processing);
        break;

      case 'error':
        label.classList.add('error');
        label.textContent = STRINGS.recording.error;
        micBtn.setAttribute('aria-label', STRINGS.recording.error);
        break;

      case 'idle':
      default:
        label.textContent = STRINGS.recording.idle;
        micBtn.setAttribute('aria-label', STRINGS.recording.idle);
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
      const sourceLabel = m.source === 'corpus' ? STRINGS.chat.sourceCorpus : STRINGS.chat.sourceAuto;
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
              ? `<div class="bubble-error-note" role="status">${this.escapeHtml(m.errorMessage || '\u0043h\u01b0a k\u1ebft n\u1ed1i \u0111\u01b0\u1ee3c b\u1ed9 m\u00e1y d\u1ecbch. H\u00e3y ki\u1ec3m tra tr\u1ea1ng th\u00e1i AI trong C\u00e0i \u0111\u1eb7t.')}</div>`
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
