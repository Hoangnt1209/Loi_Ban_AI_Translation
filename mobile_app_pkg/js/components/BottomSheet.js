import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { broadcastService } from '../services/broadcastService.js';
import { BROADCAST_PRESETS } from '../data/broadcastPhrases.js';
import { CORPUS_DATA } from '../data/corpus.js';

const CATEGORY_LABELS = {
  an_toan: 'An toàn',
  chao_hoi: 'Chào hỏi',
  cam_on: 'Cảm ơn',
  phong_chong_ma_tuy: 'Phòng chống ma túy',
  giao_nop_vu_khi: 'Vận động giao nộp vũ khí',
  cu_tru_vneid: 'Cư trú & VNeID',
  canh_giac_toi_pham: 'Phòng chống tội phạm',
  phong_chay: 'Phòng cháy',
  hoi_thoai: 'Hội thoại',
  tu_dien: 'Từ điển',
  phap_luat: 'Pháp luật',
};

function normalizeSearch(value) {
  return String(value || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('vi-VN')
    .trim();
}

export class BottomSheet {
  constructor(overlayElement) {
    this.overlay = overlayElement;
    this.trigger = overlayElement.parentElement?.parentElement?.querySelector('#btn-change-sentence');
    this.activeSource = 'preset';
    this.activeCategory = 'all';
    this.searchQuery = '';
    this.items = [];
    this.filteredItems = [];
    this.render();
    this.bindEvents();
  }

  render() {
    this.overlay.className = 'bottom-sheet-overlay';
    this.overlay.innerHTML = `
      <section class="bottom-sheet-dialog" role="dialog" aria-modal="true" aria-labelledby="sheet-title">
        <div class="bottom-sheet-handle" aria-hidden="true"></div>
        <header class="bottom-sheet-head">
          <div class="sheet-title-group">
            <h2 class="bottom-sheet-title" id="sheet-title">Chọn câu phát loa</h2>
            <span class="sheet-result-count" id="sheet-result-count" aria-live="polite"></span>
          </div>
          <button class="btn-sheet-close touch-target" id="btn-close-sheet" type="button" aria-label="Đóng danh sách câu">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">
              <path d="m18 6-12 12M6 6l12 12"></path>
            </svg>
          </button>
        </header>

        <div class="sheet-tabs-row" role="tablist" aria-label="Nguồn câu">
          <button class="sheet-tab-btn active" data-source="preset" type="button" role="tab" aria-label="Câu mẫu" aria-selected="true">Câu mẫu</button>
          <button class="sheet-tab-btn" data-source="chat" type="button" role="tab" aria-label="Hội thoại" aria-selected="false">Hội thoại</button>
          <button class="sheet-tab-btn" data-source="dict" type="button" role="tab" aria-label="Từ điển" aria-selected="false">Từ điển</button>
        </div>

        <div class="sheet-search-wrap">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <circle cx="11" cy="11" r="7"></circle><path d="m20 20-4-4"></path>
          </svg>
          <input id="sheet-search" class="sheet-search-input" type="search" autocomplete="off" placeholder="Tìm câu tiếng Việt hoặc tiếng Mông...">
          <button type="button" id="btn-clear-sheet-search" class="btn-clear-search" style="display: none;" aria-label="Xóa tìm kiếm">✕</button>
        </div>

        <div class="sheet-category-row" id="sheet-category-filter" aria-label="Lọc theo chủ đề"></div>
        <div class="sheet-items-scroll" id="sheet-items-list" role="listbox" aria-label="Câu có thể chọn"></div>
      </section>
    `;
  }

  bindEvents() {
    this.overlay.querySelector('#btn-close-sheet').addEventListener('click', () => this.close());

    this.overlay.addEventListener('click', (event) => {
      if (event.target === this.overlay) this.close();
      const option = event.target.closest('[data-idx]');
      if (!option || !this.overlay.contains(option)) return;
      const selected = this.filteredItems[Number(option.dataset.idx)];
      if (selected) {
        broadcastService.setSentence(selected);
        this.close();
      }
    });

    const searchInput = this.overlay.querySelector('#sheet-search');
    const clearBtn = this.overlay.querySelector('#btn-clear-sheet-search');

    searchInput.addEventListener('input', (event) => {
      this.searchQuery = event.target.value;
      if (clearBtn) {
        clearBtn.style.display = this.searchQuery ? 'flex' : 'none';
      }
      this.renderItems();
    });

    if (clearBtn) {
      clearBtn.addEventListener('click', () => {
        this.searchQuery = '';
        searchInput.value = '';
        clearBtn.style.display = 'none';
        searchInput.focus();
        this.renderItems();
      });
    }

    this.overlay.querySelector('#sheet-category-filter').addEventListener('click', (event) => {
      const button = event.target.closest('[data-category]');
      if (!button) return;
      this.activeCategory = button.dataset.category;
      this.renderItems();
    });

    this.overlay.querySelectorAll('.sheet-tab-btn').forEach((button) => {
      button.addEventListener('click', () => {
        this.activeSource = button.dataset.source;
        this.activeCategory = 'all';
        this.overlay.querySelectorAll('.sheet-tab-btn').forEach((tab) => {
          const active = tab === button;
          tab.classList.toggle('active', active);
          tab.setAttribute('aria-selected', String(active));
        });
        this.populateItems();
      });
    });

    window.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && this.overlay.classList.contains('open')) this.close();
    });
  }

  open() {
    this.activeSource = 'preset';
    this.activeCategory = 'all';
    this.searchQuery = '';
    const searchInput = this.overlay.querySelector('#sheet-search');
    if (searchInput) searchInput.value = '';
    const clearBtn = this.overlay.querySelector('#btn-clear-sheet-search');
    if (clearBtn) clearBtn.style.display = 'none';

    this.overlay.querySelectorAll('.sheet-tab-btn').forEach((tab) => {
      const active = tab.dataset.source === 'preset';
      tab.classList.toggle('active', active);
      tab.setAttribute('aria-selected', String(active));
    });
    this.overlay.classList.add('open');
    this.populateItems();
  }

  close() {
    this.overlay.classList.remove('open');
    this.trigger?.focus({ preventScroll: true });
  }

  populateItems() {
    if (this.activeSource === 'preset') {
      this.items = BROADCAST_PRESETS.map((item) => ({ ...item }));
    } else if (this.activeSource === 'chat') {
      this.items = store.getState().messages.filter((message) => !message.isError).map((message) => ({
        id: message.id,
        category: 'hoi_thoai',
        vi: message.isHmongTranslation === false ? message.translation : message.original,
        hmong: message.isHmongTranslation === false ? message.original : message.translation,
        verified: !message.isError && message.translation !== '[Hmoob – cần bổ sung]',
        badge: message.source === 'corpus' ? 'Từ cẩm nang' : 'Hội thoại',
      }));
    } else {
      this.items = CORPUS_DATA.map((item) => ({
        id: item.id,
        category: item.category || 'tu_dien',
        vi: item.vi,
        hmong: item.hmong,
        verified: !item.needsReview,
        badge: item.needsReview ? 'Chờ kiểm duyệt' : 'Đã kiểm duyệt',
      }));
    }
    this.renderItems();
  }

  renderItems() {
    const categoryEl = this.overlay.querySelector('#sheet-category-filter');
    const countEl = this.overlay.querySelector('#sheet-result-count');
    const listEl = this.overlay.querySelector('#sheet-items-list');
    const categories = [...new Set(this.items.map((item) => item.category).filter(Boolean))];
    categoryEl.innerHTML = categories.length > 1
      ? `<button class="sheet-category-chip ${this.activeCategory === 'all' ? 'active' : ''}" data-category="all" type="button">Tất cả</button>${categories.map((category) => `<button class="sheet-category-chip ${this.activeCategory === category ? 'active' : ''}" data-category="${this.escapeHtml(category)}" type="button">${this.escapeHtml(CATEGORY_LABELS[category] || category.replace(/_/g, ' '))}</button>`).join('')}`
      : '';

    const query = normalizeSearch(this.searchQuery);
    this.filteredItems = this.items.filter((item) => {
      const haystack = normalizeSearch(`${item.vi || ''} ${item.hmong || ''}`);
      return (!query || haystack.includes(query)) && (this.activeCategory === 'all' || item.category === this.activeCategory);
    });

    const total = this.filteredItems.length;
    countEl.textContent = total > 100 ? `${total} câu (hiển thị 100)` : `${total} câu`;
    if (!total) {
      listEl.innerHTML = '<div class="sheet-empty-state"><strong>Không tìm thấy câu phù hợp</strong><span>Thử chọn mục "Tất cả" hoặc nhập từ khóa khác.</span></div>';
      return;
    }

    listEl.innerHTML = this.filteredItems.slice(0, 100).map((item, index) => `
      <button class="sheet-sentence-card ${item.verified ? '' : 'is-unverified'}" data-idx="${index}" type="button" role="option" aria-selected="false">
        <div class="sheet-card-header">
          <span class="sheet-badge ${item.verified ? 'badge-verified' : 'badge-unverified'}">
            ${this.escapeHtml(item.badge || (item.verified ? 'Đã kiểm duyệt' : 'Chờ kiểm duyệt'))}
          </span>
          <span class="sheet-select-hint">Chọn câu ➔</span>
        </div>
        <div class="sheet-vi-text">${this.escapeHtml(item.vi)}</div>
        <div class="sheet-hmong-text">${this.escapeHtml(item.hmong)}</div>
      </button>
    `).join('');
  }

  escapeHtml(value) {
    return String(value || '').replace(/[&<>"']/g, (char) => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
    })[char]);
  }
}
