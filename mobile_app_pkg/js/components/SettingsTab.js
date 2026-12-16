/**
 * js/components/SettingsTab.js
 * Tab 4: Comprehensive Application Settings with Live Previews & Accessibility Controls.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { settingsService } from '../services/settingsService.js';
import { broadcastService } from '../services/broadcastService.js';
import { translatorService } from '../services/translatorService.js';

export class SettingsTab {
  constructor(containerElement) {
    this.container = containerElement;
    this.render();
    this.bindEvents();
  }

  render() {
    const s = settingsService.getSettings();
    const rateLabel = settingsService.getSpeechRateLabel(s.speechRate);
    const rateValue = Number(s.speechRate).toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    this.container.innerHTML = `
      <div class="settings-viewport">

        <!-- 1. Giọng đọc & Tốc độ -->
        <section class="settings-card" aria-labelledby="head-speech">
          <h2 class="settings-group-title" id="head-speech">${STRINGS.settings.groupSpeech}</h2>
          
          <div class="setting-item-col">
            <div class="setting-slider-header">
              <span class="setting-label">${STRINGS.settings.speechRateLabel}</span>
              <span class="setting-val-badge" id="speech-rate-display">
                ${rateLabel} · ${rateValue}×
              </span>
            </div>
            <input type="range" class="setting-range-slider" id="slider-speech-rate"
              min="0.6" max="1.2" step="0.05" value="${s.speechRate}"
              aria-label="${STRINGS.settings.speechRateLabel}">
          </div>

          <button class="btn-test-speech touch-target" id="btn-test-speech" type="button">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
              <path d="M15.54 8.46a5 5 0 0 1 0 7.07M19.07 4.93a10 10 0 0 1 0 14.14"></path>
            </svg>
            <span>${STRINGS.settings.testSpeechBtn}</span>
          </button>
          <p class="visually-hidden" id="test-speech-note" role="status" aria-live="polite"></p>
        </section>

        <!-- 2. Cỡ chữ & Live Preview -->
        <section class="settings-card" aria-labelledby="head-font">
          <h2 class="settings-group-title" id="head-font">${STRINGS.settings.groupFont}</h2>

          <div class="font-scale-control" role="group" aria-label="${STRINGS.settings.groupFont}">
            <button class="font-btn ${s.fontScale === 'sm' ? 'active' : ''}" data-scale="sm" type="button">
              ${STRINGS.settings.fontSm}
            </button>
            <button class="font-btn ${s.fontScale === 'md' ? 'active' : ''}" data-scale="md" type="button">
              ${STRINGS.settings.fontMd}
            </button>
            <button class="font-btn ${s.fontScale === 'lg' ? 'active' : ''}" data-scale="lg" type="button">
              ${STRINGS.settings.fontLg}
            </button>
            <button class="font-btn ${s.fontScale === 'xl' ? 'active' : ''}" data-scale="xl" type="button">
              ${STRINGS.settings.fontXl}
            </button>
          </div>

          <!-- Live Preview Card -->
          <div class="font-live-preview-box">
            <div class="preview-box-label">${STRINGS.settings.previewTitle}</div>
            
            <!-- Sample chat bubble -->
            <div class="chat-row officer" style="margin-bottom: 8px;">
              <div class="bubble" style="width: 100%;">
                <div class="bubble-original">${STRINGS.settings.previewBubbleOriginal}</div>
                <div class="bubble-translation is-hmong">${STRINGS.settings.previewBubbleTranslation}</div>
              </div>
            </div>

            <!-- Sample dictionary card -->
            <div class="dict-card" style="cursor: default; pointer-events: none;">
              <div class="dict-term-vi">${STRINGS.settings.previewDictVi}</div>
              <div class="dict-term-hmong">${STRINGS.settings.previewDictHmong}</div>
            </div>
          </div>
        </section>

        <!-- 3. Hiển thị & Nguồn điện -->
        <section class="settings-card" aria-labelledby="head-display">
          <h2 class="settings-group-title" id="head-display">${STRINGS.settings.groupDisplay}</h2>

          <label class="toggle-setting-row" for="chk-contrast">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.highContrastLabel}</span>
              <span class="setting-desc">${STRINGS.settings.highContrastDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-contrast" ${s.highContrast ? 'checked' : ''}>
            <span class="toggle-switch-slider"></span>
          </label>

          <label class="toggle-setting-row" for="chk-wakelock">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.wakeLockLabel}</span>
              <span class="setting-desc">${STRINGS.settings.wakeLockDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-wakelock" ${s.keepScreenOn ? 'checked' : ''}>
            <span class="toggle-switch-slider"></span>
          </label>
        </section>

        <!-- 4. Thao tác & Phản hồi -->
        <section class="settings-card" aria-labelledby="head-behavior">
          <h2 class="settings-group-title" id="head-behavior">${STRINGS.settings.groupBehavior}</h2>

          <label class="toggle-setting-row" for="chk-haptics">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.hapticsLabel}</span>
              <span class="setting-desc">${STRINGS.settings.hapticsDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-haptics" ${s.haptics ? 'checked' : ''}>
            <span class="toggle-switch-slider"></span>
          </label>
        </section>

        <!-- 5. Gói ngôn ngữ dân tộc · Kiến trúc Bundle -->
        <section class="settings-card" aria-labelledby="head-bundles">
          <h2 class="settings-group-title" id="head-bundles">Gói ngôn ngữ dân tộc · Kiến trúc 3 lớp</h2>

          <div class="bundle-arch-strip">
            <div class="bundle-layer-pill">
              <span class="bundle-layer-tag">Lớp 1 · Nền Việt</span>
              <span class="bundle-layer-val" id="bundle-base-vi">Streaming Zipformer · 6.000h</span>
            </div>
            <div class="bundle-layer-pill">
              <span class="bundle-layer-tag">Lớp 2 · Core NMT</span>
              <span class="bundle-layer-val" id="bundle-core-nmt">Hy-MT3-1.8B · Q5_K_M</span>
            </div>
          </div>

          <div class="bundle-list" id="bundle-installed-list"></div>

          <button class="btn-data-action touch-target" id="btn-scan-bundles" type="button">
            Quét gói ngôn ngữ .zip ngoại tuyến · Download/LoiBan
          </button>
          <div class="bundle-scan-note" id="bundle-scan-note" role="status" aria-live="polite">
            Chép tệp gói .zip vào thư mục Download/LoiBan/bundles để cài đặt không cần mạng · tự kiểm tra SHA-256.
          </div>
          <div class="bundle-list" id="bundle-local-zips"></div>

          <div class="bundle-roadmap-label">Lộ trình đợt 1 · 8 ngôn ngữ chủ lực</div>
          <div class="bundle-roadmap-chips">
            <span class="bundle-chip ready">Tiếng Mông · Sẵn sàng</span>
            <span class="bundle-chip">Tày–Nùng</span>
            <span class="bundle-chip">Thái</span>
            <span class="bundle-chip">Mường</span>
            <span class="bundle-chip">Khmer</span>
            <span class="bundle-chip">Ê Đê</span>
            <span class="bundle-chip">Gia Rai</span>
            <span class="bundle-chip">Dao</span>
          </div>
        </section>

        <!-- 6. Dữ liệu thiết bị -->
        <section class="settings-card" aria-labelledby="head-data">
          <h2 class="settings-group-title" id="head-data">${STRINGS.settings.groupData}</h2>

          <div class="data-actions-col">
            <button class="btn-data-action touch-target" id="btn-clear-chat-settings" type="button">
              ${STRINGS.settings.clearChatBtn}
            </button>
            <button class="btn-data-action touch-target" id="btn-clear-bc-settings" type="button">
              ${STRINGS.settings.clearBroadcastBtn}
            </button>
            <button class="btn-data-action danger touch-target" id="btn-reset-settings" type="button">
              ${STRINGS.settings.resetSettingsBtn}
            </button>
          </div>
        </section>

        <!-- 7. Giới thiệu ứng dụng -->
        <section class="settings-card about-card" aria-labelledby="head-about">
          <h2 class="settings-group-title" id="head-about">${STRINGS.settings.groupAbout}</h2>
          <div class="about-app-name">${STRINGS.settings.aboutApp}</div>
          <div class="about-version">${STRINGS.settings.aboutVersion}</div>
          <div class="about-offline-note">${STRINGS.settings.aboutOfflineNote}</div>
        </section>

      </div>

      <!-- Action Confirmation Modals -->
      <div class="modal-overlay" id="modal-settings-confirm">
        <div class="modal-dialog">
          <h2 class="modal-dialog-title" id="modal-settings-title">Xác nhận</h2>
          <p class="modal-dialog-desc" id="modal-settings-desc">Nội dung</p>
          <div class="modal-actions-row">
            <button class="btn-modal-cancel touch-target" id="btn-settings-cancel" type="button">
              ${STRINGS.modal.cancel}
            </button>
            <button class="btn-modal-confirm-danger touch-target" id="btn-settings-confirm" type="button">
              Thực hiện
            </button>
          </div>
        </div>
      </div>
    `;
  }

  bindEvents() {
    const slider = this.container.querySelector('#slider-speech-rate');
    const rateDisplay = this.container.querySelector('#speech-rate-display');
    const testSpeechBtn = this.container.querySelector('#btn-test-speech');
    const fontBtns = this.container.querySelectorAll('[data-scale]');
    const contrastChk = this.container.querySelector('#chk-contrast');
    const wakeChk = this.container.querySelector('#chk-wakelock');
    const hapticsChk = this.container.querySelector('#chk-haptics');
    const clearChatBtn = this.container.querySelector('#btn-clear-chat-settings');
    const clearBcBtn = this.container.querySelector('#btn-clear-bc-settings');
    const resetBtn = this.container.querySelector('#btn-reset-settings');

    // Speech rate live update
    slider.addEventListener('input', (e) => {
      const val = parseFloat(e.target.value);
      const label = settingsService.getSpeechRateLabel(val);
      rateDisplay.textContent = `${label} · ${val.toLocaleString('vi-VN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}×`;
      settingsService.saveSettings({ speechRate: val });
    });

    // Test speech playback
    testSpeechBtn.addEventListener('click', async () => {
      const speechNote = this.container.querySelector('#test-speech-note');
      if (!window.AndroidLlama) {
        const browserVoice = window.speechSynthesis?.getVoices().find((voice) =>
          /^vi(?:[-_]|$)/i.test(voice.lang)
        );
        if (!browserVoice) {
          speechNote.textContent = 'Trình duyệt chưa có giọng tiếng Việt. Cài thêm giọng tiếng Việt hoặc thử nút này trong APK Android.';
          return;
        }
        speechNote.textContent = `Bản web đang dùng giọng: ${browserVoice.name}.`;
      }
      testSpeechBtn.disabled = true;
      await translatorService.speak(STRINGS.settings.testSpeechSample, 'vi-VN');
      testSpeechBtn.disabled = false;
    });

    // Font scale 4-step segmented control
    fontBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const scale = btn.dataset.scale;
        fontBtns.forEach(b => b.classList.toggle('active', b === btn));
        settingsService.saveSettings({ fontScale: scale });
      });
    });

    // High contrast toggle
    contrastChk.addEventListener('change', (e) => {
      settingsService.saveSettings({ highContrast: e.target.checked });
    });

    // Wake lock toggle
    wakeChk.addEventListener('change', (e) => {
      settingsService.saveSettings({ keepScreenOn: e.target.checked });
      if (broadcastService.getState().isPlaying) {
        if (e.target.checked) broadcastService.acquireWakeLock();
        else broadcastService.releaseWakeLock();
        broadcastService.notify();
      }
    });

    // Haptics toggle
    hapticsChk.addEventListener('change', (e) => {
      settingsService.saveSettings({ haptics: e.target.checked });
    });

    // Native AI Model Rescan Button
    const rescanBtn = this.container.querySelector('#btn-rescan-model');
    if (rescanBtn) {
      rescanBtn.addEventListener('click', () => {
        if (window.AndroidLlama && window.AndroidLlama.rescan) {
          window.AndroidLlama.rescan();
          rescanBtn.textContent = '⏳ Đang quét...';
          setTimeout(() => { rescanBtn.textContent = '🔄 Quét lại Download'; }, 2000);
        } else {
          alert('Trạng thái mô hình ngoại tuyến chỉ có trên ứng dụng Android.');
        }
      });
    }

    // Native Storage Permission Request Button
    const permBtn = this.container.querySelector('#btn-request-storage-perm');
    if (permBtn) {
      permBtn.addEventListener('click', () => {
        if (window.AndroidLlama && window.AndroidLlama.openPermissionSettings) {
          window.AndroidLlama.openPermissionSettings();
        } else {
          alert('Chức năng này dùng trên điện thoại Android để mở mục Cài đặt quyền bộ nhớ.');
        }
      });
    }

    // Live AI Engine Status Polling
    this.pollEngineStatus();
    this.renderBundlesPanel();

    const scanBundlesBtn = this.container.querySelector('#btn-scan-bundles');
    if (scanBundlesBtn) {
      scanBundlesBtn.addEventListener('click', () => this.scanLocalBundles());
    }

    // Data clear triggers
    clearChatBtn.addEventListener('click', () => {
      this.showConfirmDialog(
        STRINGS.modal.clearTitle,
        STRINGS.modal.clearDesc,
        () => store.clearMessages()
      );
    });

    clearBcBtn.addEventListener('click', () => {
      this.showConfirmDialog(
        STRINGS.modal.clearBroadcastTitle,
        STRINGS.modal.clearBroadcastDesc,
        () => broadcastService.clearHistory()
      );
    });

    resetBtn.addEventListener('click', () => {
      this.showConfirmDialog(
        STRINGS.modal.resetSettingsTitle,
        STRINGS.modal.resetSettingsDesc,
        () => {
          settingsService.resetDefaults();
          this.render();
          this.bindEvents();
        }
      );
    });
  }

  showConfirmDialog(title, desc, onConfirm) {
    const modal = this.container.querySelector('#modal-settings-confirm');
    const titleEl = modal.querySelector('#modal-settings-title');
    const descEl = modal.querySelector('#modal-settings-desc');
    const cancelBtn = modal.querySelector('#btn-settings-cancel');
    const confirmBtn = modal.querySelector('#btn-settings-confirm');

    titleEl.textContent = title;
    descEl.textContent = desc;
    modal.classList.add('open');

    const handleCancel = () => {
      modal.classList.remove('open');
      cleanup();
    };

    const handleConfirm = () => {
      modal.classList.remove('open');
      cleanup();
      if (onConfirm) onConfirm();
    };

    const cleanup = () => {
      cancelBtn.removeEventListener('click', handleCancel);
      confirmBtn.removeEventListener('click', handleConfirm);
    };

    cancelBtn.addEventListener('click', handleCancel);
    confirmBtn.addEventListener('click', handleConfirm);
  }

  pollEngineStatus() {
    if (this.pollIntervalId) {
      clearInterval(this.pollIntervalId);
      this.pollIntervalId = null;
    }

    const updateUI = () => {
      const badge = this.container.querySelector('#ai-engine-status-badge');
      const text = this.container.querySelector('#ai-engine-status-text');
      if (!badge || !text) return;

      if (window.AndroidLlama) {
        const isReady = window.AndroidLlama.isAiReady
          ? window.AndroidLlama.isAiReady()
          : (window.AndroidLlama.isRunning ? window.AndroidLlama.isRunning() : false);
        const status = window.AndroidLlama.getAiOverallStatus
          ? window.AndroidLlama.getAiOverallStatus()
          : (window.AndroidLlama.getStatus ? window.AndroidLlama.getStatus() : 'Đang xử lý');
        text.textContent = status;
        if (isReady) {
          badge.textContent = '🟢 Đang chạy';
          badge.style.background = '#DCFCE7';
          badge.style.color = '#166534';
        } else if (status.includes('tìm thấy') || status.includes('Vui lòng') || status.includes('Lỗi')) {
          badge.textContent = '🔴 Cần kiểm tra';
          badge.style.background = '#FEE2E2';
          badge.style.color = '#991B1B';
        } else {
          badge.textContent = '🟡 Đang khởi tạo';
          badge.style.background = '#FEF3C7';
          badge.style.color = '#92400E';
        }
      } else {
        badge.textContent = 'Chỉ có trên Android';
        badge.style.background = 'var(--bg)';
        badge.style.color = 'var(--muted)';
        text.textContent = 'AI chạy hoàn toàn trên mô hình đã tích hợp trong ứng dụng Android.';
      }
    };

    updateUI();
    this.pollIntervalId = setInterval(updateUI, 2500);
  }

  renderBundlesPanel() {
    const listEl = this.container.querySelector('#bundle-installed-list');
    if (!listEl) return;

    let data = {
      active_bundle_id: 'hmn_vn_builtin',
      core_nmt: 'Hy-MT3-1.8B · Q5_K_M · 1,21 GB',
      base_vi_asr: 'Streaming Zipformer Việt · 6.000h',
      installed: [
        {
          bundle_id: 'hmn_vn_builtin',
          display_name: 'Tiếng Mông · Bản tích hợp sẵn',
          version: 'built-in',
          size_mb: 131.3,
          builtin: true,
          verified: true,
          active: true,
        },
      ],
    };

    if (window.AndroidLlama && typeof window.AndroidLlama.getBundlesInfo === 'function') {
      try {
        data = JSON.parse(window.AndroidLlama.getBundlesInfo());
      } catch (_) {}
    }

    const viEl = this.container.querySelector('#bundle-base-vi');
    const nmtEl = this.container.querySelector('#bundle-core-nmt');
    if (viEl && data.base_vi_asr) viEl.textContent = data.base_vi_asr;
    if (nmtEl && data.core_nmt) nmtEl.textContent = data.core_nmt;

    listEl.innerHTML = '';
    (data.installed || []).forEach((b) => {
      const row = document.createElement('div');
      row.className = `bundle-item-row${b.active ? ' is-active' : ''}`;

      const info = document.createElement('div');
      info.className = 'bundle-item-info';
      const title = document.createElement('div');
      title.className = 'bundle-item-name';
      title.textContent = b.display_name || b.bundle_id;
      const meta = document.createElement('div');
      meta.className = 'bundle-item-meta';
      const sizeStr = Number(b.size_mb || 0).toLocaleString('vi-VN', { maximumFractionDigits: 1 });
      meta.textContent = `${sizeStr} MB · ${b.version || '1.0.0'} · SHA-256 hợp lệ`;
      info.appendChild(title);
      info.appendChild(meta);

      const actions = document.createElement('div');
      actions.className = 'bundle-item-actions';
      if (b.active) {
        const pill = document.createElement('span');
        pill.className = 'bundle-badge-active';
        pill.textContent = 'Đang dùng';
        actions.appendChild(pill);
      } else {
        const btnAct = document.createElement('button');
        btnAct.type = 'button';
        btnAct.className = 'bundle-btn-sm';
        btnAct.textContent = 'Kích hoạt';
        btnAct.addEventListener('click', () => {
          if (window.AndroidLlama && typeof window.AndroidLlama.activateBundle === 'function') {
            window.AndroidLlama.activateBundle(b.bundle_id);
            this.renderBundlesPanel();
          }
        });
        actions.appendChild(btnAct);
      }
      if (!b.builtin) {
        const btnDel = document.createElement('button');
        btnDel.type = 'button';
        btnDel.className = 'bundle-btn-sm danger';
        btnDel.textContent = 'Xóa';
        btnDel.addEventListener('click', () => {
          this.showConfirmDialog(
            'Xóa gói ngôn ngữ',
            `Gỡ bỏ gói ${b.display_name || b.bundle_id} khỏi bộ nhớ thiết bị?`,
            () => {
              if (window.AndroidLlama && typeof window.AndroidLlama.deleteBundle === 'function') {
                window.AndroidLlama.deleteBundle(b.bundle_id);
                this.renderBundlesPanel();
              }
            }
          );
        });
        actions.appendChild(btnDel);
      }

      row.appendChild(info);
      row.appendChild(actions);
      listEl.appendChild(row);
    });
  }

  scanLocalBundles() {
    const noteEl = this.container.querySelector('#bundle-scan-note');
    const zipsEl = this.container.querySelector('#bundle-local-zips');
    if (!noteEl || !zipsEl) return;
    if (!window.AndroidLlama || typeof window.AndroidLlama.scanLocalBundleZips !== 'function') {
      noteEl.textContent = 'Tính năng quét và cài gói .zip ngoại tuyến hoạt động trên ứng dụng Android.';
      return;
    }
    try {
      const zips = JSON.parse(window.AndroidLlama.scanLocalBundleZips());
      zipsEl.innerHTML = '';
      if (!zips.length) {
        noteEl.textContent = 'Chưa thấy gói .zip nào trong Download/LoiBan/bundles.';
        return;
      }
      noteEl.textContent = `Tìm thấy ${zips.length} gói ngôn ngữ ngoại tuyến sẵn sàng cài đặt:`;
      zips.forEach((z) => {
        const row = document.createElement('div');
        row.className = 'bundle-item-row';
        const info = document.createElement('div');
        info.className = 'bundle-item-info';
        const nameEl = document.createElement('div');
        nameEl.className = 'bundle-item-name';
        nameEl.textContent = z.name;
        const metaEl = document.createElement('div');
        metaEl.className = 'bundle-item-meta';
        metaEl.textContent = `${Number(z.size_mb || 0).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} MB · Ngoại tuyến`;
        info.appendChild(nameEl);
        info.appendChild(metaEl);

        const btnInst = document.createElement('button');
        btnInst.type = 'button';
        btnInst.className = 'bundle-btn-sm';
        btnInst.textContent = 'Cài đặt';
        btnInst.addEventListener('click', () => {
          btnInst.disabled = true;
          btnInst.textContent = 'Đang xác thực...';
          try {
            const res = JSON.parse(window.AndroidLlama.installLocalBundle(z.path));
            noteEl.textContent = res.message || (res.ok ? 'Cài đặt thành công.' : 'Cài đặt thất bại.');
            if (res.ok) {
              zipsEl.innerHTML = '';
              this.renderBundlesPanel();
            } else {
              btnInst.disabled = false;
              btnInst.textContent = 'Cài đặt';
            }
          } catch (err) {
            noteEl.textContent = 'Lỗi khi cài gói: ' + String(err);
            btnInst.disabled = false;
            btnInst.textContent = 'Cài đặt';
          }
        });
        row.appendChild(info);
        row.appendChild(btnInst);
        zipsEl.appendChild(row);
      });
    } catch (err) {
      noteEl.textContent = 'Không thể đọc danh sách gói ngoại tuyến: ' + String(err);
    }
  }
}
