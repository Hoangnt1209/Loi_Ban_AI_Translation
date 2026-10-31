/**
 * js/components/MiniPlayerBar.js
 * Persistent mini player bar visible above the bottom navigation on ALL tabs
 * when a broadcast is actively playing, allowing instant stop or view.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';
import { broadcastService } from '../services/broadcastService.js';

export class MiniPlayerBar {
  constructor(containerElement) {
    this.container = containerElement;
    this.render();
    this.bindEvents();

    broadcastService.subscribe((state) => {
      this.update(state);
    });
  }

  render() {
    this.container.className = 'mini-player-bar';
    this.container.innerHTML = `
      <div class="mini-player-info" id="mini-player-clickable" role="button" tabindex="0" title="Nhấn để mở thẻ Phát loa">
        <svg class="mini-speaker-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
          <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
        </svg>
        <div class="mini-player-text-col">
          <span class="mini-player-title">${STRINGS.miniPlayer.playingTitle}</span>
          <span class="mini-player-sentence" id="mini-sentence-text">...</span>
        </div>
      </div>

      <button class="btn-mini-stop touch-target" id="btn-mini-stop" type="button" aria-label="${STRINGS.miniPlayer.stopBtn}">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <rect x="4" y="4" width="16" height="16" rx="2"></rect>
        </svg>
        <span>${STRINGS.miniPlayer.stopBtn}</span>
      </button>
    `;
  }

  bindEvents() {
    const stopBtn = this.container.querySelector('#btn-mini-stop');
    const clickable = this.container.querySelector('#mini-player-clickable');

    stopBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      broadcastService.stop('USER_MINI_BAR');
    });

    clickable.addEventListener('click', () => {
      if (window.__monglinkApp) {
        window.__monglinkApp.switchTab('broadcast');
      }
    });
  }

  update(state) {
    if (state.isPlaying && state.currentSentence) {
      this.container.classList.add('visible');
      const textEl = this.container.querySelector('#mini-sentence-text');
      textEl.textContent = state.currentSentence.hmong || state.currentSentence.vi;
    } else {
      this.container.classList.remove('visible');
    }
  }
}
