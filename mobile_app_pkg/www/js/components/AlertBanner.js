/**
 * js/components/AlertBanner.js
 * Renders the collapsible security warning banner.
 */

import { STRINGS } from '../strings.js';
import { store } from '../state.js';

export class AlertBanner {
  constructor(containerElement) {
    this.container = containerElement;
    this.init();
  }

  init() {
    this.container.className = 'alert-banner';
    this.container.setAttribute('role', 'alert');
    this.container.innerHTML = `
      <div class="alert-content">
        <svg class="alert-icon" width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z"/>
        </svg>
        <span class="alert-text-message"></span>
      </div>
      <button class="btn-dismiss-alert touch-target" aria-label="${STRINGS.alert.dismiss}">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <line x1="18" y1="6" x2="6" y2="18"></line>
          <line x1="6" y1="6" x2="18" y2="18"></line>
        </svg>
      </button>
    `;

    this.textEl = this.container.querySelector('.alert-text-message');
    this.dismissBtn = this.container.querySelector('.btn-dismiss-alert');

    this.dismissBtn.addEventListener('click', () => {
      this.hide();
      store.setState({ activeAlert: null });
    });

    store.subscribe((state) => {
      if (state.activeAlert) {
        this.show(state.activeAlert);
      } else {
        this.hide();
      }
    });
  }

  show(keyword) {
    this.textEl.textContent = `${STRINGS.alert.securityPrefix} “${keyword}”`;
    this.container.classList.add('visible');
  }

  hide() {
    this.container.classList.remove('visible');
  }
}
