/**
 * js/services/settingsService.js
 * Manages global user settings, persistence, and live DOM updates.
 */

const SETTINGS_KEY = 'monglink.settings.v1';

export const FONT_SCALE_MAP = {
  sm: 0.9,
  md: 1.0,
  lg: 1.2,
  xl: 1.4,
};

export const DEFAULT_SETTINGS = {
  speechRate: 0.85,
  fontScale: 'md',
  highContrast: false,
  haptics: true,
  keepScreenOn: true,
};

export class SettingsService {
  constructor() {
    this.settings = this.loadSettings();
    this.applySettingsToDOM(this.settings);
  }

  loadSettings() {
    try {
      const saved = localStorage.getItem(SETTINGS_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        delete parsed.aiServerUrl;
        return { ...DEFAULT_SETTINGS, ...parsed };
      }
    } catch (e) {
      console.warn('Could not read settings from localStorage:', e);
    }
    return { ...DEFAULT_SETTINGS };
  }

  saveSettings(updates) {
    this.settings = { ...this.settings, ...updates };
    try {
      localStorage.setItem(SETTINGS_KEY, JSON.stringify(this.settings));
    } catch (e) {
      console.warn('Could not save settings to localStorage:', e);
    }
    this.applySettingsToDOM(this.settings);
    return this.settings;
  }

  resetDefaults() {
    this.settings = { ...DEFAULT_SETTINGS };
    try {
      localStorage.removeItem(SETTINGS_KEY);
    } catch (e) {}
    this.applySettingsToDOM(this.settings);
    return this.settings;
  }

  getSettings() {
    return this.settings;
  }

  applySettingsToDOM(settings) {
    const scale = FONT_SCALE_MAP[settings.fontScale] || 1.0;
    document.documentElement.style.setProperty('--font-scale', scale);

    if (settings.highContrast) {
      document.documentElement.setAttribute('data-theme', 'contrast');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
  }

  getSpeechRateLabel(rate) {
    if (rate <= 0.7) return 'Chậm';
    if (rate <= 0.95) return 'Vừa';
    return 'Nhanh';
  }
}

export const settingsService = new SettingsService();
