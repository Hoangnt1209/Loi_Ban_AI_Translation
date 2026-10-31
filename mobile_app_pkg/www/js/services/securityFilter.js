/**
 * js/services/securityFilter.js
 * Detects law-enforcement and public-safety keywords in input text
 */

import { normalizeSearchText } from '../data/corpus.js';

export const SECURITY_KEYWORDS = [
  'Vũ khí',
  'Ma túy',
  'Vượt biên',
  'Trộm cắp',
  'Súng kíp',
];

// Normalized keywords for fast matching
const NORMALIZED_KEYWORDS = SECURITY_KEYWORDS.map(kw => ({
  original: kw,
  normalized: normalizeSearchText(kw),
}));

/**
 * Checks a piece of text for any security-sensitive keywords.
 * Returns an array of detected keyword strings (or empty array).
 */
export function detectSecurityKeywords(text) {
  if (!text || typeof text !== 'string') return [];

  const normInput = normalizeSearchText(text);
  const matched = [];

  for (const item of NORMALIZED_KEYWORDS) {
    if (normInput.includes(item.normalized)) {
      matched.push(item.original);
    }
  }

  return matched;
}
