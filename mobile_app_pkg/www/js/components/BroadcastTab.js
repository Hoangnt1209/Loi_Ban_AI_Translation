/**
 * js/components/BroadcastTab.js
 * Tab 3: Hands-free Loudspeaker Broadcast for Village Propaganda & Announcements.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { broadcastService } from '../services/broadcastService.js';
import { settingsService } from '../services/settingsService.js';
import { BROADCAST_PRESETS } from '../data/broadcastPhrases.js';
import { BottomSheet } from './BottomSheet.js';

export class BroadcastTab {
  constructor(containerElement) {
    this.container = containerElement;
    this.bottomSheet = null;
    this.isFullScreen = false;

    // Set default initial sentence
    if (!broadcastService.getState().currentSentence) {
      broadcastService.setSentence(BROADCAST_PRESETS[0]);
    }

    this.render();
    this.bindEvents();

    broadcastService.subscribe((state) => {
      this.updateState(state);
    });
  }

  render() {
    this.container.innerHTML = `
      <div class="broadcast-viewport">
        <div class="wake-lock-status" id="bc-wake-status" role="status" hidden>
          <span class="wake-lock-status-dot" aria-hidden="true"></span>
          <span>Màn hình đang được giữ sáng khi phát loa</span>
        </div>

        <!-- a) Selected Sentence Picker Card -->
        <article class="broadcast-sentence-card">
          <div class="picker-head-row">
            <span class="picker-badge">${STRINGS.broadcast.cardTitle}</span>
            <button class="btn-change-sentence touch-target" id="btn-change-sentence" type="button">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="23 4 23 10 17 10"></polyline>
                <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
              </svg>
              <span>${STRINGS.broadcast.changeSentenceBtn}</span>
            </button>
          </div>

          <div class="picker-vi-text" id="bc-view-vi">...</div>
          <div class="picker-hmong-text" id="bc-view-hmong">...</div>

          <div class="picker-unverified-alert" id="bc-unverified-warning" style="display: none;">
            ⚠️ ${STRINGS.broadcast.unverifiedWarning}
          </div>
        </article>

        <!-- b) Repeat Controls -->
        <section class="broadcast-controls-card">
          <!-- Language Selection Control -->
          <div class="control-row">
            <span class="control-label">Ngôn ngữ phát</span>
            <div class="segmented-control" role="group" aria-label="Ngôn ngữ phát">
              <button class="seg-btn active" data-lang="hmn" type="button">Tiếng Mông (Hmoob)</button>
              <button class="seg-btn" data-lang="vi" type="button">Tiếng Việt</button>
            </div>
          </div>

          <!-- Repeat Count Segmented Control -->
          <div class="control-row">
            <span class="control-label">${STRINGS.broadcast.repeatLabel}</span>
            <div class="segmented-control" role="group" aria-label="${STRINGS.broadcast.repeatLabel}">
              <button class="seg-btn" data-repeat="1" type="button">1</button>
              <button class="seg-btn active" data-repeat="3" type="button">3</button>
              <button class="seg-btn" data-repeat="5" type="button">5</button>
              <button class="seg-btn" data-repeat="10" type="button">10</button>
              <button class="seg-btn" data-repeat="-1" type="button">${STRINGS.broadcast.repeatInfinite}</button>
            </div>
          </div>

          <!-- Interval Gap Segmented Control -->
          <div class="control-row">
            <span class="control-label">${STRINGS.broadcast.intervalLabel}</span>
            <div class="segmented-control" role="group" aria-label="${STRINGS.broadcast.intervalLabel}">
              <button class="seg-btn" data-gap="2" type="button">2s</button>
              <button class="seg-btn active" data-gap="5" type="button">5s</button>
              <button class="seg-btn" data-gap="10" type="button">10s</button>
              <button class="seg-btn" data-gap="30" type="button">30s</button>
            </div>
          </div>
          <!-- Speed Rate Slider Row (Thanh kéo chỉnh tốc độ đọc) -->
          <div class="control-row-speed-slider" style="margin-top: 10px; padding: 4px 0;">
            <div class="setting-slider-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
              <span class="control-label" style="font-weight: 700; color: var(--navy); font-size: 13px;">Tốc độ giọng đọc</span>
              <span class="setting-val-badge" id="bc-speed-display" style="font-size: 12px; font-weight: 800; color: var(--teal); background-color: var(--teal-light); padding: 2px 8px; border-radius: 999px;">0,85× (Chuẩn)</span>
            </div>
            <input
              class="setting-range-slider touch-target"
              id="slider-bc-speed"
              type="range"
              min="0.60"
              max="1.40"
              step="0.05"
              value="0.85"
              aria-label="Tốc độ giọng đọc phát loa"
              style="width: 100%; accent-color: var(--teal); cursor: pointer; margin: 4px 0 2px;"
            />
            <div style="display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); padding: 0 2px;">
              <span>0.60× (Chậm)</span>
              <span>0.85× (Chuẩn)</span>
              <span>1.00×</span>
              <span>1.40× (Nhanh)</span>
            </div>
          </div>
        </section>

        <!-- c) Huge 96px Primary Broadcast Button -->
        <div class="broadcast-hero-cta">
          <button class="btn-huge-broadcast" id="btn-toggle-broadcast" type="button">
            <span class="cta-primary-text" id="bc-cta-text">${STRINGS.broadcast.btnPlay}</span>
            <span class="cta-status-sub" id="bc-status-sub">Sẵn sàng phát</span>
          </button>
          <div class="bc-timeout-warning" id="bc-timeout-note" style="display: none;">
            ℹ️ ${STRINGS.broadcast.timeoutNotice}
          </div>
        </div>

        <!-- Fullscreen Mode Trigger -->
        <button class="btn-open-fullscreen touch-target" id="btn-fullscreen-trigger" type="button">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="15 3 21 3 21 9"></polyline>
            <polyline points="9 21 3 21 3 15"></polyline>
            <line x1="21" y1="3" x2="14" y2="10"></line>
            <line x1="3" y1="21" x2="10" y2="14"></line>
          </svg>
          <span>${STRINGS.broadcast.fullScreenBtn}</span>
        </button>

        <!-- f) Collapsible Broadcast Log -->
        <details class="broadcast-history-details">
          <summary class="history-summary-head">
            <span>${STRINGS.broadcast.historyTitle}</span>
          </summary>
          <div class="history-log-actions" style="display:flex;justify-content:flex-end;padding:6px 12px 0;">
            <button class="btn-clear-bc-log" id="btn-clear-bc-log" type="button">${STRINGS.broadcast.clearHistoryBtn}</button>
          </div>
          <div class="history-log-items" id="bc-history-list">
            <!-- Log injected -->
          </div>
        </details>

      </div>

      <!-- Bottom Sheet Slot for Sentence Picker -->
      <div id="bottom-sheet-slot"></div>
      <!-- Full-screen Broadcast Modal -->
      <div class="fullscreen-broadcast-modal" id="bc-fullscreen-modal">
        <div class="fs-top-bar" style="display: flex; justify-content: space-between; align-items: center; width: 100%;">
          <button class="btn-exit-fullscreen touch-target" id="btn-exit-fullscreen" type="button" aria-label="${STRINGS.broadcast.exitFullScreen}">
            ✕ ${STRINGS.broadcast.exitFullScreen}
          </button>
          <span class="fs-lang-badge" id="fs-lang-badge" style="font-size: 12px; font-weight: 700; color: #f0bd82; background: rgba(255,255,255,0.1); padding: 4px 10px; border-radius: 999px;">Phát loa vùng cao</span>
        </div>

        <div class="fs-content-col">
          <div class="fs-vi-text" id="fs-view-vi">...</div>
          <div class="fs-hmong-text" id="fs-view-hmong">...</div>
          <div class="fs-status-label" id="fs-status-label">...</div>
        </div>

        <div class="fs-bottom-controls" style="width: 100%; display: flex; flex-direction: column; gap: 12px;">
          <!-- Speed Slider in Fullscreen -->
          <div style="background: rgba(255,255,255,0.08); padding: 10px 14px; border-radius: 14px; border: 1px solid rgba(255,255,255,0.12);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
              <span style="font-size: 12px; color: #cbd5e1; font-weight: 600;">Tốc độ đọc phát loa</span>
              <span id="fs-speed-display" style="font-size: 12px; font-weight: 800; color: #f0bd82;">0.85×</span>
            </div>
            <input type="range" id="slider-fs-speed" min="0.60" max="1.40" step="0.05" value="0.85" style="width: 100%; accent-color: #b65e48; cursor: pointer;">
          </div>

          <button class="btn-fs-huge-stop" id="btn-fs-huge-stop" type="button">
            ${STRINGS.broadcast.btnPlay}
          </button>
        </div>
      </div>
    `;

    // Initialize bottom sheet
    const sheetSlot = this.container.querySelector('#bottom-sheet-slot');
    this.bottomSheet = new BottomSheet(sheetSlot);

    this.updateState(broadcastService.getState());
  }

  bindEvents() {
    const changeBtn = this.container.querySelector('#btn-change-sentence');
    const toggleBtn = this.container.querySelector('#btn-toggle-broadcast');
    const settingsLink = this.container.querySelector('#btn-goto-settings');
    const fsTrigger = this.container.querySelector('#btn-fullscreen-trigger');
    const fsClose = this.container.querySelector('#btn-exit-fullscreen');
    const fsStop = this.container.querySelector('#btn-fs-huge-stop');
    const clearLogBtn = this.container.querySelector('#btn-clear-bc-log');

    changeBtn.addEventListener('click', () => {
      this.bottomSheet.open();
    });

    toggleBtn.addEventListener('click', () => {
      const state = broadcastService.getState();
      if (state.isPlaying) {
        broadcastService.stop('USER_TOGGLE');
      } else {
        try {
          broadcastService.start();
        } catch (e) {
          alert(STRINGS.broadcast.unverifiedWarning);
        }
      }
    });

    if (settingsLink) {
      settingsLink.addEventListener('click', () => {
        if (window.__monglinkApp) {
          window.__monglinkApp.switchTab('settings');
        }
      });
    }

    // Speed selection segmented control (chỉnh riêng phát loa)
    this.container.querySelectorAll('[data-speed]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const speed = parseFloat(btn.dataset.speed);
        broadcastService.setSpeechRate(speed);
        this.container.querySelectorAll('[data-speed]').forEach(b => b.classList.toggle('active', b === btn));
      });
    });

    // Language selection segmented control
    this.container.querySelectorAll('[data-lang]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const lang = btn.dataset.lang;
        broadcastService.setBroadcastLang(lang);
        this.container.querySelectorAll('[data-lang]').forEach(b => b.classList.toggle('active', b === btn));
      });
    });

    // Repeat count segmented control
    this.container.querySelectorAll('[data-repeat]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const count = parseInt(btn.dataset.repeat, 10);
        broadcastService.setRepeatCount(count);
        this.container.querySelectorAll('[data-repeat]').forEach(b => b.classList.toggle('active', b === btn));
      });
    });

    // Gap seconds segmented control
    this.container.querySelectorAll('[data-gap]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const gap = parseInt(btn.dataset.gap, 10);
        broadcastService.setGapSeconds(gap);
        this.container.querySelectorAll('[data-gap]').forEach(b => b.classList.toggle('active', b === btn));
      });
    });

    // Full screen
    fsTrigger.addEventListener('click', () => {
      this.openFullScreen();
    });
        // Fullscreen Exit
    fsClose.addEventListener('click', () => {
      this.closeFullScreen();
    });

    // Fullscreen Start/Stop Toggle (stays in fullscreen)
    if (fsStop) {
      fsStop.addEventListener('click', () => {
        const state = broadcastService.getState();
        if (state.isPlaying) {
          broadcastService.stop('FS_STOP');
        } else {
          try {
            broadcastService.start();
          } catch (e) {
            alert(STRINGS.broadcast.unverifiedWarning);
          }
        }
      });
    }

    // Speed Slider in Broadcast Tab
    const speedSlider = this.container.querySelector('#slider-bc-speed');
    const speedDisplay = this.container.querySelector('#bc-speed-display');
    const fsSpeedSlider = this.container.querySelector('#slider-fs-speed');
    const fsSpeedDisplay = this.container.querySelector('#fs-speed-display');

    if (speedSlider) {
      speedSlider.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value);
        broadcastService.setSpeechRate(val);
        if (fsSpeedSlider) fsSpeedSlider.value = val;
        const txt = `${val.toFixed(2)}×`;
        if (speedDisplay) speedDisplay.textContent = txt;
        if (fsSpeedDisplay) fsSpeedDisplay.textContent = txt;
      });
    }

    if (fsSpeedSlider) {
      fsSpeedSlider.addEventListener('input', (e) => {
        const val = parseFloat(e.target.value);
        broadcastService.setSpeechRate(val);
        if (speedSlider) speedSlider.value = val;
        const txt = `${val.toFixed(2)}×`;
        if (speedDisplay) speedDisplay.textContent = txt;
        if (fsSpeedDisplay) fsSpeedDisplay.textContent = txt;
      });
    }

    clearLogBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      broadcastService.clearHistory();
    });
  }

  openFullScreen() {
    const modal = this.container.querySelector('#bc-fullscreen-modal');
    modal.classList.add('open');
    this.isFullScreen = true;
    this.updateFullScreenContent(broadcastService.getState());
  }

  closeFullScreen() {
    const modal = this.container.querySelector('#bc-fullscreen-modal');
    modal.classList.remove('open');
    this.isFullScreen = false;
  }

  updateState(state) {
    const viEl = this.container.querySelector('#bc-view-vi');
    const hmongEl = this.container.querySelector('#bc-view-hmong');
    const unverifiedWarn = this.container.querySelector('#bc-unverified-warning');
    const toggleBtn = this.container.querySelector('#btn-toggle-broadcast');
    const ctaText = this.container.querySelector('#bc-cta-text');
    const statusSub = this.container.querySelector('#bc-status-sub');
    const timeoutNote = this.container.querySelector('#bc-timeout-note');
    const speedNote = this.container.querySelector('#bc-speed-note');
    const wakeStatus = this.container.querySelector('#bc-wake-status');
    const historyList = this.container.querySelector('#bc-history-list');
    // Update speed slider
    const speedSlider = this.container.querySelector('#slider-bc-speed');
    const speedDisplay = this.container.querySelector('#bc-speed-display');
    const currentRate = state.speechRate || settingsService.getSettings().speechRate || 0.85;
    if (speedSlider && Math.abs(parseFloat(speedSlider.value) - currentRate) > 0.02) {
      speedSlider.value = currentRate;
    }
    if (speedDisplay) {
      speedDisplay.textContent = `${Number(currentRate).toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}×`;
    }
    if (wakeStatus) wakeStatus.hidden = !(state.isPlaying && settingsService.getSettings().keepScreenOn);

    // Update language segmented control
    if (state.broadcastLang) {
      this.container.querySelectorAll('[data-lang]').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.lang === state.broadcastLang);
      });
    }

    // Sentence rendering
    if (state.currentSentence) {
      viEl.textContent = state.currentSentence.vi;
      hmongEl.textContent = state.currentSentence.hmong;

      const isUnverified = state.currentSentence.verified === false;
      unverifiedWarn.style.display = isUnverified ? 'block' : 'none';

      if (isUnverified) {
        if (toggleBtn) toggleBtn.disabled = true;
        if (toggleBtn) toggleBtn.classList.add('disabled');
      } else {
        if (toggleBtn) toggleBtn.disabled = false;
        if (toggleBtn) toggleBtn.classList.remove('disabled');
      }
    } else {
      viEl.textContent = STRINGS.broadcast.emptySentence;
      hmongEl.textContent = '';
      if (toggleBtn) toggleBtn.disabled = true;
    }

    // Button & Status
    if (state.isPlaying) {
      toggleBtn.classList.add('playing');
      ctaText.textContent = STRINGS.broadcast.btnStop;

      if (state.isSpeaking) {
        if (state.repeatCount === -1) {
          statusSub.textContent = STRINGS.broadcast.statusPlayingInfinite(state.currentIteration);
        } else {
          statusSub.textContent = STRINGS.broadcast.statusPlaying(state.currentIteration, state.repeatCount);
        }
      } else if (state.countdown > 0) {
        statusSub.textContent = STRINGS.broadcast.statusWaiting(state.countdown);
      }

      timeoutNote.style.display = state.repeatCount === -1 ? 'block' : 'none';
    } else {
      toggleBtn.classList.remove('playing');
      ctaText.textContent = STRINGS.broadcast.btnPlay;
      statusSub.textContent = 'Sẵn sàng phát';
      timeoutNote.style.display = 'none';
    }

    // Render history log
    if (historyList) {
      if (state.history.length === 0) {
        historyList.innerHTML = `<div style="color: var(--muted); padding: 8px 0; font-size: 13px;">${STRINGS.broadcast.emptyHistory}</div>`;
      } else {
        historyList.innerHTML = state.history.map(item => `
          <div class="bc-history-item">
            <div class="bc-hist-head">
              <span class="bc-hist-time">${item.time}</span>
              <span class="bc-hist-count">Đã phát ${item.playedTimes} lần</span>
            </div>
            <div class="bc-hist-text">${item.sentenceHmong}</div>
          </div>
        `).join('');
      }
    }

    if (this.isFullScreen) {
      this.updateFullScreenContent(state);
    }
  }

    updateFullScreenContent(state) {
    const fsVi = this.container.querySelector('#fs-view-vi');
    const fsHmong = this.container.querySelector('#fs-view-hmong');
    const fsStatus = this.container.querySelector('#fs-status-label');
    const fsStop = this.container.querySelector('#btn-fs-huge-stop');
    const fsSpeedSlider = this.container.querySelector('#slider-fs-speed');
    const fsSpeedDisplay = this.container.querySelector('#fs-speed-display');

    if (state.currentSentence) {
      if (fsVi) fsVi.textContent = state.currentSentence.vi;
      if (fsHmong) fsHmong.textContent = state.currentSentence.hmong;
    }

    const currentRate = state.speechRate || settingsService.getSettings().speechRate || 0.85;
    if (fsSpeedSlider && Math.abs(parseFloat(fsSpeedSlider.value) - currentRate) > 0.02) {
      fsSpeedSlider.value = currentRate;
    }
    if (fsSpeedDisplay) {
      fsSpeedDisplay.textContent = `${Number(currentRate).toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}×`;
    }

    if (state.isPlaying) {
      if (fsStop) {
        fsStop.textContent = STRINGS.broadcast.btnStop;
        fsStop.style.backgroundColor = '#a84739';
        fsStop.style.color = '#FFFFFF';
      }
      if (state.isSpeaking) {
        if (fsStatus) {
          fsStatus.textContent = state.repeatCount === -1
            ? STRINGS.broadcast.statusPlayingInfinite(state.currentIteration)
            : STRINGS.broadcast.statusPlaying(state.currentIteration, state.repeatCount);
          fsStatus.style.background = 'rgba(22, 140, 131, 0.4)';
          fsStatus.style.color = '#FFFFFF';
        }
      } else if (state.countdown > 0) {
        if (fsStatus) {
          fsStatus.textContent = STRINGS.broadcast.statusWaiting(state.countdown);
          fsStatus.style.background = 'rgba(233, 162, 59, 0.3)';
          fsStatus.style.color = '#FEF3C7';
        }
      }
    } else {
      if (fsStop) {
        fsStop.textContent = STRINGS.broadcast.btnPlay;
        fsStop.style.backgroundColor = 'var(--teal)';
        fsStop.style.color = '#FFFFFF';
      }
      if (fsStatus) {
        fsStatus.textContent = '⏸️ Đã dừng phát · Sẵn sàng';
        fsStatus.style.background = 'rgba(255, 255, 255, 0.15)';
        fsStatus.style.color = '#E2E8F0';
      }
    }
  }
}
