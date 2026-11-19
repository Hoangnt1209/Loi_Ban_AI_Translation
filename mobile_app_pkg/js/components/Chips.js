/**
 * js/components/Chips.js
 * Renders quick phrases chips and filter chips.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { translatorService } from '../services/translatorService.js';

export class QuickPhraseChips {
  constructor(containerElement) {
    this.container = containerElement;
    this.activeCategory = 'chao_hoi';
    this.render();
  }

  render() {
    const categories = STRINGS.quickPhraseCategories || [
      { id: 'chao_hoi', label: 'Chào hỏi', phrases: STRINGS.quickPhrases || [] }
    ];
    const currentCat = categories.find((c) => c.id === this.activeCategory) || categories[0] || { phrases: [] };

    this.container.className = 'quick-chips-wrapper';
    this.container.innerHTML = `
      <div class="quick-chips-header">
        <span class="quick-chips-title">CÂU GIAO TIẾP NHANH</span>
      </div>
      <div class="quick-category-scroll" role="tablist" aria-label="Nhóm tình huống nghiệp vụ">
        ${categories.map((cat) => `
          <button class="chip-category-btn ${cat.id === this.activeCategory ? 'active' : ''}" 
                  type="button" 
                  role="tab" 
                  aria-selected="${cat.id === this.activeCategory}" 
                  data-cat="${cat.id}">
            ${cat.label}
          </button>
        `).join('')}
      </div>
      <div class="quick-phrases-scroll" role="region" aria-label="Mẫu câu thường dùng">
        ${(currentCat.phrases || []).map((phrase, idx) => `
          <button class="chip-quick-phrase" data-cat="${currentCat.id}" data-idx="${idx}" type="button" title="${phrase.vi}">
            ${phrase.vi}
          </button>
        `).join('')}
      </div>
    `;

    // Category button click handler
    this.container.querySelectorAll('.chip-category-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const catId = btn.dataset.cat;
        if (catId && catId !== this.activeCategory) {
          this.activeCategory = catId;
          this.render();
        }
      });
    });

    // Phrase chip click handler
    this.container.querySelectorAll('.chip-quick-phrase').forEach((btn) => {
      btn.addEventListener('click', () => {
        const catId = btn.dataset.cat;
        const idx = parseInt(btn.dataset.idx, 10);
        const categories = STRINGS.quickPhraseCategories || [];
        const cat = categories.find((c) => c.id === catId);
        const item = cat?.phrases?.[idx] || STRINGS.quickPhrases?.[idx];
        if (!item) return;

        // Tapping a chip inserts that phrase as an officer message and its translation instantly
        store.addMessage({
          role: 'officer',
          original: item.vi,
          translation: item.hmong,
          isHmongTranslation: true,
          source: 'corpus',
        });

        // Tự động phát voice tiếng Mông ra loa ngay lập tức
        translatorService.speak(item.hmong, 'hmn', item.vi);

        // Đóng ngăn kéo mẫu câu để nhường chỗ hiển thị câu thoại
        const drawer = document.getElementById('quick-chips-drawer');
        const btnToggle = document.getElementById('btn-toggle-chips');
        if (drawer) drawer.classList.add('collapsed');
        if (btnToggle) btnToggle.classList.remove('active');
      });
    });
  }
}
