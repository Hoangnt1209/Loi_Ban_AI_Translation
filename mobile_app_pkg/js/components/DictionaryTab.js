/**
 * js/components/DictionaryTab.js
 * Cẩm nang tham khảo nghiệp vụ & Sổ tay học tiếng Mông (RPA).
 *
 * Designed as a comprehensive study & reference handbook for officers:
 * - Phonetic guides (phiên âm bồi chuẩn tiếng Việt)
 * - RPA Tone Rules (Bảng 8 thanh điệu tiếng Mông)
 * - Police situational examples & usage context
 * - Standalone audio practice
 * NOTE: Strictly separated from the AI translation engine.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { CORPUS_DATA, RPA_PHONETIC_GUIDE, normalizeSearchText } from '../data/corpus.js';
import { translatorService } from '../services/translatorService.js';
import { broadcastService } from '../services/broadcastService.js';

export class DictionaryTab {
  constructor(containerElement) {
    this.container = containerElement;
    this.activeView = 'vocab'; // 'vocab' | 'tones'
    this.expandedCards = new Set();
    this.voiceSampleIndex = 0;

    this.renderShell();
    this.bindEvents();
    this.renderContent();

    // Subscribe to state changes
    store.subscribe((state) => {
      this.updateCategoryPills(state.dictionaryFilter);
    });
  }

  renderShell() {
    this.container.innerHTML = `
      <!-- Educational & Reference Header Segmented Control -->
      <section class="dict-segmented-header" aria-label="Bộ chọn chế độ cẩm nang">
        <div class="segmented-pill-container" role="tablist">
          <button class="segmented-pill active" id="btn-mode-vocab" type="button" role="tab" aria-selected="true">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
            </svg>
            <span>Thuật ngữ (27)</span>
          </button>
          <button class="segmented-pill" id="btn-mode-tones" type="button" role="tab" aria-selected="false">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M9 18V5l12-2v13"></path>
              <circle cx="6" cy="18" r="3"></circle>
              <circle cx="18" cy="16" r="3"></circle>
            </svg>
            <span>8 Thanh điệu RPA</span>
          </button>
        </div>
      </section>

      <!-- Vocabulary View Container -->
      <section id="dict-vocab-view" class="dict-view-section">
        <div class="dict-search-header">
          <div class="search-input-box">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <circle cx="11" cy="11" r="8"></circle>
              <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
            <input type="search" class="dict-input-field" id="dict-search-input"
              placeholder="${STRINGS.dictionary.searchPlaceholder}"
              aria-label="${STRINGS.dictionary.searchPlaceholder}"
              autocomplete="off">
          </div>

          <div class="dict-categories-scroll" role="tablist">
            ${Object.entries(STRINGS.dictionary.categories).map(([key, name]) => `
              <button class="category-chip ${key === 'all' ? 'active' : ''}" data-cat="${key}" type="button" role="tab" aria-selected="${key === 'all'}">
                ${name}
              </button>
            `).join('')}
          </div>
        </div>

        <main class="dict-list-area" id="dict-cards-list" role="region" aria-label="Danh mục thuật ngữ"></main>
      </section>

      <!-- Polished Tone Rules View Container (Hidden by default) -->
      <section id="dict-tones-view" class="dict-view-section" style="display: none;">
        <div class="tones-back-row">
          <button id="btn-tones-return" class="tones-return-pill" type="button" aria-label="Quay lại danh sách từ điển">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <line x1="19" y1="12" x2="5" y2="12"></line>
              <polyline points="12 19 5 12 12 5"></polyline>
            </svg>
            <span>Quay lại 27 Thuật ngữ nghiệp vụ</span>
          </button>
        </div>

        <div class="tones-intro-banner">
          <div class="tones-banner-header">
            <span class="tones-bulb-icon">💡</span>
            <span class="tones-banner-title">Quy tắc 8 Thanh điệu chữ Mông RPA</span>
          </div>
          <p class="tones-banner-text">
            Chữ Hmong RPA không dùng dấu trên nguyên âm (như á, à, ả). Thay vào đó, <b>chữ cái phụ âm cuối cùng chính là ký hiệu thanh điệu</b> (trừ từ không có chữ cái cuối là thanh bằng ∅).
          </p>
        </div>
        <div class="tones-cards-scroll-container" id="tones-cards-list"></div>
      </section>
    `;
  }

  bindEvents() {
    const btnVocab = this.container.querySelector('#btn-mode-vocab');
    const btnTones = this.container.querySelector('#btn-mode-tones');
    const vocabView = this.container.querySelector('#dict-vocab-view');
    const tonesView = this.container.querySelector('#dict-tones-view');

    // Switch between Vocab and Tones safely preserving flex display
    const switchMode = (mode) => {
      this.activeView = mode;
      if (mode === 'vocab') {
        btnVocab.classList.add('active');
        btnVocab.setAttribute('aria-selected', 'true');
        btnTones.classList.remove('active');
        btnTones.setAttribute('aria-selected', 'false');
        vocabView.style.display = 'flex';
        tonesView.style.display = 'none';
        this.renderList();
      } else {
        btnTones.classList.add('active');
        btnTones.setAttribute('aria-selected', 'true');
        btnVocab.classList.remove('active');
        btnVocab.setAttribute('aria-selected', 'false');
        vocabView.style.display = 'none';
        tonesView.style.display = 'flex';
        this.renderToneGuide();
      }
    };

    btnVocab.addEventListener('click', () => switchMode('vocab'));
    btnTones.addEventListener('click', () => switchMode('tones'));

    const btnReturn = this.container.querySelector('#btn-tones-return');
    if (btnReturn) {
      btnReturn.addEventListener('click', () => switchMode('vocab'));
    }

    // Search input
    const input = this.container.querySelector('#dict-search-input');
    const catChips = this.container.querySelectorAll('.category-chip');

    input.addEventListener('input', (e) => {
      store.setState({ query: e.target.value.trim() });
      this.renderList();
    });

    catChips.forEach((chip) => {
      chip.addEventListener('click', () => {
        const cat = chip.dataset.cat;
        store.setState({ dictionaryFilter: cat });
        this.renderList();
      });
    });
  }

  renderContent() {
    this.renderList();
  }

  updateCategoryPills(activeCat) {
    this.container.querySelectorAll('.category-chip').forEach((chip) => {
      const isActive = chip.dataset.cat === activeCat;
      chip.classList.toggle('active', isActive);
      chip.setAttribute('aria-selected', isActive);
    });
  }

  getFilteredData() {
    const state = store.getState();
    const query = normalizeSearchText(state.query);
    const filter = state.dictionaryFilter;

    return CORPUS_DATA.filter((item) => {
      const matchCat = filter === 'all' || item.category === filter;
      if (!matchCat) return false;

      if (!query) return true;
      const matchVi = normalizeSearchText(item.vi).includes(query);
      const matchHmong = normalizeSearchText(item.hmong).includes(query);
      const matchPhonetic = item.phonetic ? normalizeSearchText(item.phonetic).includes(query) : false;
      return matchVi || matchHmong || matchPhonetic;
    });
  }

  renderList() {
    const listEl = this.container.querySelector('#dict-cards-list');
    const filtered = this.getFilteredData();

    if (filtered.length === 0) {
      listEl.innerHTML = `
        <div class="dict-empty-state">
          <div class="dict-empty-title">${STRINGS.dictionary.emptyTitle}</div>
          <div class="dict-empty-note">${STRINGS.dictionary.emptyNote}</div>
        </div>
      `;
      return;
    }

    listEl.innerHTML = filtered.map((item) => {
      const categoryName = STRINGS.dictionary.categories[item.category] || item.category || 'Khác';

      return `
        <article class="dict-card" data-id="${item.id}" tabindex="0" role="region">
          <div class="dict-card-main">
            <div class="dict-card-terms">
              <!-- Dòng 1: Câu tiếng Việt hoàn chỉnh -->
              <div class="dict-term-vi" style="font-size: 14.5px; font-weight: 800; color: #1E293B; line-height: 1.45;">
                ${this.escapeHtml(item.vi)}
              </div>

              <!-- Dòng 2: Câu chữ Mông RPA chuẩn -->
              <div class="dict-term-hmong" style="font-size: 13.5px; font-weight: 700; color: #0F766E; margin-top: 4px; line-height: 1.45;">
                ${this.escapeHtml(item.hmong)}
              </div>

              <!-- Dòng 3: Phiên âm đọc bồi chuẩn cho cả câu -->
              ${item.phonetic ? `
                <div class="dict-phonetic-badge" style="margin-top: 6px; padding: 4px 10px; background: #F1F5F9; border-radius: 8px; font-size: 12px; color: #475569; display: inline-flex; align-items: center; gap: 6px;">
                  <span class="phonetic-icon">📖</span>
                  <span>Đọc bồi: <b style="color: #9A3412;">${this.escapeHtml(item.phonetic)}</b></span>
                </div>
              ` : ''}

              <!-- Tag danh mục & Ngữ cảnh -->
              <div class="dict-meta-row" style="margin-top: 8px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span class="dict-tag-category" style="background: #FEF3C7; color: #92400E; font-size: 10.5px; font-weight: 800; padding: 2px 8px; border-radius: 6px;">
                  ${categoryName}
                </span>
                ${item.scenario ? `
                  <span class="dict-scenario-tag" style="font-size: 11px; color: #64748B;">
                    ${this.escapeHtml(item.scenario)}
                  </span>
                ` : ''}
              </div>
            </div>

            <!-- Nút Nghe phát âm & Ghim sang phát loa -->
            <div class="dict-card-actions">
              <button class="btn-card-audio touch-target" data-text="${this.escapeHtml(item.hmong)}" data-vi="${this.escapeHtml(item.vi)}" data-lang="hmn" title="Nghe phát âm tiếng Mông" aria-label="Nghe phát âm tiếng Mông">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
                  <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                  <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                </svg>
              </button>
              <button class="btn-card-pin touch-target" data-vi="${this.escapeHtml(item.vi)}" data-hmong="${this.escapeHtml(item.hmong)}" title="${STRINGS.dictionary.pinToBroadcast}" aria-label="${STRINGS.dictionary.pinToBroadcast}">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M16 3H8v2l2 2v5l-3 3v2h10v-2l-3-3V7l2-2V3z"></path>
                  <path d="M12 17v5"></path>
                </svg>
              </button>
            </div>
          </div>
        </article>
      `;
    }).join('');

    // Bind item events
    listEl.querySelectorAll('.btn-toggle-examples').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const id = btn.dataset.id;
        if (this.expandedCards.has(id)) {
          this.expandedCards.delete(id);
        } else {
          this.expandedCards.add(id);
        }
        this.renderList();
      });
    });

    // Audio button click
    listEl.querySelectorAll('.btn-card-audio').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const text = btn.dataset.text;
        const vi = btn.dataset.vi || '';
        const lang = btn.dataset.lang || 'hmn';
        btn.classList.add('playing');
        translatorService.speak(text, lang, vi).finally(() => {
          btn.classList.remove('playing');
        });
      });
    });

    // Pin to broadcast button click
    listEl.querySelectorAll('.btn-card-pin').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const vi = btn.dataset.vi;
        const hmong = btn.dataset.hmong;
        broadcastService.setSentence({ vi, hmong, isVerified: true, source: 'dict' });
        btn.style.color = 'var(--color-primary)';
        setTimeout(() => { btn.style.color = ''; }, 1200);
      });
    });
  }

  renderToneGuide() {
    const container = this.container.querySelector('#tones-cards-list');
    if (!container) return;

    container.innerHTML = RPA_PHONETIC_GUIDE.map((tone) => `
      <article class="tone-executive-card" data-tone="${this.escapeHtml(tone.toneLetter)}">
        
        <!-- Header row: Tone Badge, Title, Contour and Audio Button -->
        <div class="tone-card-header">
          <div class="tone-badge-and-title">
            <div class="tone-letter-capsule" style="width: 42px; height: 42px; min-width: 42px; max-width: 42px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: ${tone.accentColor || '#1E293B'}; color: #ffffff; font-size: 18px; font-weight: 900; flex-shrink: 0; box-shadow: 0 2px 6px rgba(0,0,0,0.12);">
              ${this.escapeHtml(tone.toneLetter)}
            </div>
            <div class="tone-titles-col">
              <div class="tone-name-heading">
                ${this.escapeHtml(tone.toneName)}
              </div>
              <div class="tone-pitch-row">
                <span class="tone-contour-icon">${tone.pitchIcon || '🎵'}</span>
                <span class="tone-contour-name">${this.escapeHtml(tone.pitchContour || '')}</span>
                <span class="tone-pitch-number-tag">Pitch ${this.escapeHtml(tone.pitchNumber || '')}</span>
              </div>
            </div>
          </div>


        </div>

        <!-- Description callout -->
        <div class="tone-description-box" style="border-left-color: ${tone.accentColor || '#B65E48'};">
          ${this.escapeHtml(tone.description)}
        </div>

        <!-- Structured Example Box -->
        <div class="tone-examples-table">
          <div class="tone-ex-line">
            <span class="tone-ex-field-tag">TỪ MẪU:</span>
            <div class="tone-ex-content">
              <strong class="tone-rpa-word">${this.escapeHtml(tone.sampleWord)}</strong>
              <span class="tone-phonetic-badge">🗣️ ${this.escapeHtml(tone.samplePhonetic)}</span>
              <span class="tone-meaning-text">(${this.escapeHtml(tone.meaning)})</span>
            </div>
          </div>
          <div class="tone-ex-line">
            <span class="tone-ex-field-tag">CÂU MẪU:</span>
            <div class="tone-ex-content">
              <span class="tone-sentence-hmong">${this.escapeHtml(tone.exampleSentence)}</span>
              <span class="tone-sentence-vi">➔ ${this.escapeHtml(tone.exampleMeaning)}</span>
            </div>
          </div>
        </div>

      </article>
    `).join('');


  }

  escapeHtml(str) {
    if (!str) return '';
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#039;');
  }
}
