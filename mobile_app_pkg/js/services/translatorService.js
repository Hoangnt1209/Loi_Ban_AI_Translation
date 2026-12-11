/**
 * js/services/translatorService.js
 * Translation, Speech Recognition, and Speech Synthesis Service.
 *
 * Powered directly by the on-device Sailor2-1B V4.1 Q8_0 Neural AI Engine (llama.cpp)
 * and Sherpa-ONNX Zipformer ASR — ZERO hardcoded sentence-translation rules or glossary crutches.
 *
 * TTS: Uses native Hmong audio pack for exact matches, Android native TTS for Vietnamese/Hmong fallback.
 */

import { settingsService } from './settingsService.js';

let nativeSpeechSequence = 0;

function playNativeAndWait(startPlayback, signal) {
  return new Promise((resolve) => {
    const id = `monglink-speech-${Date.now()}-${++nativeSpeechSequence}`;
    let settled = false;
    const finish = (status) => {
      if (settled) return;
      settled = true;
      clearTimeout(timeoutId);
      window.removeEventListener('nativeSpeechFinished', onFinished);
      signal.removeEventListener('abort', onAbort);
      resolve(status);
    };
    const onAbort = () => finish('cancelled');
    const onFinished = (event) => {
      if (event.detail?.id === id) finish(event.detail.status || 'played');
    };
    const timeoutId = setTimeout(() => finish('cancelled'), 120000);
    window.addEventListener('nativeSpeechFinished', onFinished);
    signal.addEventListener('abort', onAbort, { once: true });
    try {
      if (startPlayback(id) === false) finish('failed');
    } catch (err) {
      console.warn('[TTS] Native playback failed:', err);
      finish('failed');
    }
  });
}

// Native Hmong Audio Manifest (loaded from bundled audio pack)
let nativeAudioManifest = null;
let manifestLoading = null;

async function loadNativeAudioManifest() {
  if (nativeAudioManifest !== null) return nativeAudioManifest;
  if (manifestLoading) return manifestLoading;

  manifestLoading = (async () => {
    try {
      const jsonRes = await fetch('./audio/manifest.json');
      if (jsonRes.ok) {
        const rawList = await jsonRes.json();
        nativeAudioManifest = rawList.map((entry) => ({
          id: entry.id,
          text_vi: entry.vi || entry.text_vi || '',
          text_hmong: entry.hmong || entry.text_hmong || '',
          file: entry.filename || entry.file || '',
          duration: parseFloat(entry.duration) || 0,
        }));
        console.log(`[TTS] Loaded native audio manifest (JSON): ${nativeAudioManifest.length} entries`);
        return nativeAudioManifest;
      }
    } catch (err) {
      console.warn('[TTS] JSON manifest fetch failed, falling back to CSV:', err);
    }

    try {
      const res = await fetch('./audio/manifest.csv');
      if (!res.ok) {
        nativeAudioManifest = [];
        return nativeAudioManifest;
      }
      const text = await res.text();
      const lines = text.trim().split('\n');
      const entries = [];
      for (let i = 1; i < lines.length; i++) {
        const line = lines[i].trim().replace(/\r$/, '');
        if (!line) continue;
        const parts = line.match(/(?:^|,)("(?:[^"]|"")*"|[^,]*)/g)
          ?.map(p => p.replace(/^,/, '').replace(/^"(.*)"$/, '$1').replace(/""/g, '"')) || [];
        if (parts.length >= 4) {
          entries.push({
            id: parts[0],
            text_vi: parts[1],
            text_hmong: parts.length >= 5 ? parts[2] : '',
            file: parts.length >= 5 ? parts[3] : parts[2],
            duration: parseFloat(parts[parts.length - 1]) || 0,
          });
        }
      }
      nativeAudioManifest = entries;
      return nativeAudioManifest;
    } catch (err) {
      console.warn('[TTS] Failed to load audio manifest:', err);
      nativeAudioManifest = [];
      return nativeAudioManifest;
    }
  })();

  return manifestLoading;
}

function normalizeForAudioMatch(text) {
  return (text || '').normalize('NFC').trim().toLowerCase()
    .replace(/[.!]+$/u, '').replace(/\s+/g, ' ').trim();
}

function findNativeAudio(text, manifest, language) {
  const expected = normalizeForAudioMatch(text);
  if (!expected) return null;
  const field = language === 'hmn' ? 'text_hmong' : 'text_vi';
  return (manifest || []).find(entry => normalizeForAudioMatch(entry[field]) === expected) || null;
}

// Exact system prompt matched by HY-MT1.5-1.8B Hmong MVN training & evaluation
const MVN_SYSTEM_PROMPT =
  "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). " +
  "Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.";

/**
 * Normalize ALL-CAPS ASR text into natural sentence case while preserving common acronyms.
 */
function normalizeInputCase(str) {
  if (!str) return '';
  const trimmed = str.trim();
  if (trimmed === trimmed.toUpperCase() && trimmed.length > 2 && /\p{Lu}/u.test(trimmed)) {
    const words = trimmed.split(/\s+/);
    let s = words.map((w, idx) => {
      const low = w.toLowerCase();
      return idx === 0 ? low.charAt(0).toUpperCase() + low.slice(1) : low;
    }).join(' ');
    const acronyms = [
      ['ubnd', 'UBND'], ['cccd', 'CCCD'], ['vneid', 'VNeID'], ['otp', 'OTP'],
      ['qr', 'QR'], ['sim', 'SIM'], ['4g', '4G'], ['5g', '5G'],
      ['zalo', 'Zalo'], ['facebook', 'Facebook'],
    ];
    for (const [lowAc, properAc] of acronyms) {
      s = s.replace(new RegExp(`\\b${lowAc}\\b`, 'gi'), properAc);
    }
    s = s
      .replace(/(?<!\p{L})rồng rắn lên mây(?!\p{L})/giu, 'Rồng Rắn Lên Mây')
      .replace(/(?<!\p{L})lời bản(?!\p{L})/giu, 'Lời Bản');
    s = s.replace(/(\d)\s*độ\s+c(?=$|[\s,.;:!?])/gi, '$1 độ C');
    return s;
  }
  return trimmed;
}

const VI_SPOKEN_DIGITS = {
  'không': 0, 'linh': 0, 'lẻ': 0,
  'một': 1, 'mốt': 1,
  'hai': 2,
  'ba': 3,
  'bốn': 4, 'tư': 4,
  'năm': 5, 'lăm': 5, 'nhăm': 5,
  'sáu': 6,
  'bảy': 7, 'bẩy': 7,
  'tám': 8,
  'chín': 9,
};

function parseVietnameseNumberWords(phrase) {
  if (!phrase) return null;
  const cleaned = phrase.trim().toLowerCase().replace(/\s+/g, ' ');
  if (/^\d+(?:[.,]\d+)?$/.test(cleaned)) {
    const n = Number(cleaned.replace(/\./g, '').replace(',', '.'));
    return Number.isFinite(n) ? n : null;
  }
  const tokens = cleaned.split(' ');
  let total = 0;
  let block = 0;
  let cur = null;
  let lastScale = 0;
  let sawToken = false;

  for (let i = 0; i < tokens.length; i++) {
    const t = tokens[i];
    if (t in VI_SPOKEN_DIGITS) {
      if (t === 'linh' || t === 'lẻ') {
        if (cur !== null) { block += cur; cur = null; }
        sawToken = true;
      } else {
        if (cur !== null) block += cur;
        cur = VI_SPOKEN_DIGITS[t];
        sawToken = true;
      }
    } else if (t === 'mười') {
      if (cur !== null) block += cur;
      block += 10; cur = null; lastScale = 10; sawToken = true;
    } else if (t === 'mươi') {
      if (cur === null) return null;
      block += cur * 10; cur = null; lastScale = 10; sawToken = true;
    } else if (t === 'chục') {
      block += (cur !== null ? cur : 1) * 10; cur = null; lastScale = 10; sawToken = true;
    } else if (t === 'trăm') {
      if (cur === null) return null;
      block += cur * 100; cur = null; lastScale = 100; sawToken = true;
    } else if (t === 'nghìn' || t === 'ngàn') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000;
      block = 0; cur = null; lastScale = 1000; sawToken = true;
    } else if (t === 'triệu') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000000;
      block = 0; cur = null; lastScale = 1000000; sawToken = true;
    } else if (t === 'tỷ' || t === 'tỉ') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000000000;
      block = 0; cur = null; lastScale = 1000000000; sawToken = true;
    } else if (t === 'rưỡi') {
      if (lastScale >= 100) {
        total += 0.5 * lastScale;
      } else if (cur !== null || block > 0) {
        block += (cur !== null ? cur : 0) + 0.5;
        cur = null;
      } else {
        return null;
      }
      sawToken = true;
    } else {
      return null;
    }
  }
  if (!sawToken) return null;
  if (cur !== null) {
    if (tokens.length >= 2) {
      const prev = tokens[tokens.length - 2];
      if (prev === 'triệu') total += cur * 100000;
      else if (prev === 'tỷ' || prev === 'tỉ') total += cur * 100000000;
      else if (prev === 'trăm') block += cur * 10;
      else block += cur;
    } else {
      block += cur;
    }
  }
  return total + block;
}

function formatViDotsInt(num) {
  return String(Math.round(num)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

const VI_NUM_WORD = '(?:không|linh|lẻ|một|mốt|hai|ba|bốn|tư|năm|lăm|nhăm|sáu|bảy|bẩy|tám|chín|mười|mươi|chục|trăm|nghìn|ngàn|triệu|tỷ|tỉ|rưỡi)';
const VI_NUM_SEQ = `(?:${VI_NUM_WORD}(?:\\s+${VI_NUM_WORD})*)`;

/**
 * General deterministic normalization for spoken Vietnamese dates, currency, and temperatures.
 */
function normalizeSpokenVietnameseNumbers(text) {
  if (!text) return '';
  let out = text.trim();

  out = out
    .replace(/\bmã\s+ot[dtp](?=$|[\s,.;:!?])/gi, 'mã OTP')
    .replace(/\bcông\s+An(?=$|[\s,.;:!?])/g, 'công an');

  const dateRe = new RegExp(`\\bngày\\s+(?:mùng\\s+|mồng\\s+)?(\\d{1,2}|${VI_NUM_SEQ})\\s+tháng\\s+(\\d{1,2}|${VI_NUM_SEQ})(?=$|[\\s,.;:!?])`, 'gi');
  out = out.replace(dateRe, (full, dRaw, mRaw) => {
    const d = parseVietnameseNumberWords(dRaw);
    const m = parseVietnameseNumberWords(mRaw);
    if (d !== null && m !== null && Number.isInteger(d) && Number.isInteger(m) && d >= 1 && d <= 31 && m >= 1 && m <= 12) {
      return `ngày ${d} tháng ${m}`;
    }
    return full;
  });

  const currRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+đồng(?!(?:\\s+(?:ý|hồ|bào|chí|phục|bộ|tâm|thời|nghiệp|bằng|bọn|loạt|tháp|nai)|[a-zA-ZÀ-ỹ]))`, 'gi');
  out = out.replace(currRe, (full, numRaw) => {
    const val = parseVietnameseNumberWords(numRaw);
    if (val === null || val <= 0 || numRaw.trim().toLowerCase() === 'năm') return full;
    return `${formatViDotsInt(val)} đồng`;
  });

  const tempDecRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+phẩy\\s+(${VI_NUM_SEQ})\\s+độ(?:\\s*(c))?(?=$|[\\s,.;:!?])`, 'gi');
  out = out.replace(tempDecRe, (full, intRaw, fracRaw, cFlag) => {
    const iv = parseVietnameseNumberWords(intRaw);
    const fv = parseVietnameseNumberWords(fracRaw);
    if (iv !== null && fv !== null && iv >= 0 && iv <= 60 && fv >= 0 && fv <= 99) {
      return `${iv},${fv} độ${cFlag ? ' C' : ''}`;
    }
    return full;
  });

  const tempHalfRe = new RegExp(`(?<!\\S)(\\d{1,2}|${VI_NUM_SEQ})\\s+độ\\s+rưỡi(?:\\s*(c))?(?=$|[\\s,.;:!?])`, 'gi');
  out = out.replace(tempHalfRe, (full, intRaw, cFlag) => {
    const iv = parseVietnameseNumberWords(intRaw);
    if (iv !== null && iv >= 0 && iv <= 60) {
      return `${iv},5 độ${cFlag ? ' C' : ''}`;
    }
    return full;
  });

  const tempRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+độ(?:\\s*(c))?(?!\\s+(?:tuổi|lớn|cao|dài|dốc|rộng|sâu|khó))(?=$|[\\s,.;:!?])`, 'gi');
  out = out.replace(tempRe, (full, numRaw, cFlag) => {
    const val = parseVietnameseNumberWords(numRaw);
    if (val === null || val < -10 || val > 100) return full;
    if (val === 1 && !cFlag) return full;
    return `${Math.round(val)} độ${cFlag ? ' C' : ''}`;
  });

  return out;
}

/**
 * Sentence-aware chunking (default 42 words/chunk) so multi-sentence paragraphs
 * stay coherent without orphan-tail drift on 1B on-device inference.
 */
function splitIntoTranslationChunks(text, maxWords = 42) {
  const clean = (text || '').trim().replace(/\s+/g, ' ');
  if (!clean) return [];
  const sentences = clean.split(/(?<=[.!?;\n])\s+/).map(s => s.trim()).filter(Boolean);
  const chunks = [];
  const hardLimit = Math.max(maxWords + 6, 48);

  for (const sent of sentences) {
    const sentWords = sent.split(/\s+/);
    if (sentWords.length <= maxWords) {
      chunks.push(sent);
      continue;
    }
    const commaParts = sent.split(/,\s+/).map(p => p.trim()).filter(Boolean);
    let buf = '';
    for (const part of commaParts) {
      const candidate = buf ? `${buf}, ${part}` : part;
      if (candidate.split(/\s+/).length <= maxWords) {
        buf = candidate;
      } else {
        if (buf) chunks.push(buf);
        if (part.split(/\s+/).length <= hardLimit) {
          buf = part;
        } else {
          const words = part.split(/\s+/);
          for (let i = 0; i < words.length; i += maxWords) {
            chunks.push(words.slice(i, i + maxWords).join(' '));
          }
          buf = '';
        }
      }
    }
    if (buf) chunks.push(buf);
  }

  const merged = [];
  for (const ch of chunks) {
    if (merged.length > 0 && ch.split(/\s+/).length < 6) {
      const prev = merged[merged.length - 1];
      if (prev.split(/\s+/).length + ch.split(/\s+/).length <= hardLimit) {
        merged[merged.length - 1] = /[.!?;]$/.test(prev) ? `${prev} ${ch}` : `${prev}, ${ch}`;
        continue;
      }
    }
    merged.push(ch);
  }
  return merged.length > 0 ? merged : [clean];
}

const VI_DIACRITIC_RE = /[àáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]/i;
const EN_LEAK_STOPWORDS_RE = /\b(?:the|and|for|with|this|that|from|have|will|are|was|were|your|their|please|hello|thank|you|village|people|government|police)\b/gi;

function isLikelyEnglishLeak(text) {
  if (!text) return false;
  const words = text.trim().split(/\s+/);
  if (words.length < 4) return false;
  if (VI_DIACRITIC_RE.test(text)) return false;
  const matches = text.match(EN_LEAK_STOPWORDS_RE);
  return Boolean(matches && matches.length >= 2);
}

/**
 * Collapse degenerate consecutive n-gram loops (2-6 words repeated >= 3 times).
 */
function trimRepetitionLoop(text) {
  if (!text) return '';
  const words = text.trim().split(/\s+/);
  if (words.length < 6) return text.trim();

  for (let n = 6; n >= 2; n--) {
    let i = 0;
    const out = [];
    while (i < words.length) {
      if (i + 3 * n <= words.length) {
        const gram = words.slice(i, i + n).map(w => w.toLowerCase()).join(' ');
        let reps = 1;
        while (i + (reps + 1) * n <= words.length) {
          const nextGram = words.slice(i + reps * n, i + (reps + 1) * n).map(w => w.toLowerCase()).join(' ');
          if (nextGram === gram) reps++;
          else break;
        }
        if (reps >= 3) {
          out.push(...words.slice(i, i + n));
          i += reps * n;
          continue;
        }
      }
      out.push(words[i]);
      i++;
    }
    if (out.length < words.length) {
      return out.join(' ').trim();
    }
  }
  return text.trim();
}

function cleanLlamaTranslationOutput(raw) {
  if (!raw) return '';
  const cleaned = raw
    .replace(/<think>[\s\S]*?<\/think>/gi, ' ')
    .trim()
    .replace(/^(Dịch từ tiếng Việt sang tiếng Mông|Dịch từ tiếng Mông sang tiếng Việt|Dịch sang tiếng Mông|Dịch sang tiếng Việt|Bản dịch|Chữ Mông Việt Nam|MVN|Tiếng Mông RPA|Hmong RPA|Hmong|RPA|Translation):\s*/i, '')
    .replace(/[\u4e00-\u9fff\u0e00-\u0e7f]+/g, ' ')
    .trim();
  const lines = cleaned.split('\n').map(l => l.trim()).filter(Boolean);
  const firstLine = lines[0] || cleaned;
  return trimRepetitionLoop(firstLine.replace(/\s+/g, ' ').trim());
}

/**
 * Format PAT-001 speaker-tagged sliding-window conversation context (exact match with hygiene_v23.py).
 * Hard-capped at 4 turns and ~250 estimated tokens to protect Android -c 2048 budget.
 */
function formatContextBlock(contextHistory = []) {
  if (!Array.isArray(contextHistory) || contextHistory.length === 0) return '';
  const clean = [];
  for (const item of contextHistory) {
    if (!item) continue;
    const dir = item.direction === 'vi_to_hmong' || item.direction === 'vi_to_mvn' ? 'vi_to_hmong' : 'hmong_to_vi';
    const src = String(item.src || '').trim();
    const tgt = String(item.tgt || '').trim();
    if (!src || !tgt) continue;
    const role = item.role || (dir === 'vi_to_hmong' ? 'officer' : 'citizen');
    clean.push({ dir, role, src, tgt });
  }
  const win = clean.slice(-4);
  while (win.length > 0) {
    const approxToks = win.reduce(
      (sum, t) => sum + Math.ceil((t.src.split(/\s+/).length + t.tgt.split(/\s+/).length) * 1.45) + 12,
      0,
    );
    if (approxToks <= 250) break;
    win.shift();
  }
  if (win.length === 0) return '';
  const lines = ['Ngữ cảnh hội thoại gần nhất:'];
  for (const t of win) {
    const sp = t.role === 'officer' ? 'Cán bộ' : 'Bà con';
    if (t.dir === 'vi_to_hmong') {
      lines.push(`- ${sp} (VI): ${t.src} | MVN: ${t.tgt}`);
    } else {
      lines.push(`- ${sp} (MVN): ${t.src} | VI: ${t.tgt}`);
    }
  }
  return lines.join('\n');
}

/**
 * Build pure ChatML messages matching Hy-MT / V23 training (zero glossary hints).
 * When contextHistory is empty, emits the exact legacy standalone single-turn prompt.
 */
function buildQwenMessages(text, direction, strictViRetry = false, contextHistory = []) {
  const isViToHmong = direction === 'vi_to_hmong';
  let instruction = isViToHmong
    ? `Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\n${text}`
    : `Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n${text}`;
  const ctxBlock = formatContextBlock(contextHistory);
  if (ctxBlock) {
    instruction = `${ctxBlock}\n${instruction}`;
  }
  if (!isViToHmong && strictViRetry) {
    instruction += '\n(Chỉ trả lời bằng tiếng Việt có dấu, không dùng tiếng Anh.)';
  }
  return [
    { role: 'system', content: MVN_SYSTEM_PROMPT },
    { role: 'user', content: instruction },
  ];
}

function nativeTranslatorStarting() {
  const engine = globalThis.window?.AndroidLlama;
  return engine && !engine._isWebMock && typeof engine.isRunning === 'function' && !engine.isRunning();
}

function linkAbortSignal(signal, controller) {
  const abort = () => controller.abort();
  if (signal?.aborted) abort();
  else signal?.addEventListener('abort', abort, { once: true });
  return () => signal?.removeEventListener('abort', abort);
}

const STREAM_FIRST_TOKEN_TIMEOUT_MS = 25000;
const STREAM_INACTIVITY_TIMEOUT_MS = 15000;

async function waitForNativeTranslator(onWaiting = () => {}, signal) {
  if (!nativeTranslatorStarting()) return true;
  onWaiting();
  for (let attempt = 0; attempt < 50; attempt++) {
    if (signal?.aborted) return false;
    await new Promise(resolve => setTimeout(resolve, 500));
    if (!nativeTranslatorStarting()) return true;
  }
  return false;
}

async function waitForSpeechRecognizer(engine, direction, onWaiting) {
  const readState = () => engine.getSpeechRecognizerState?.(direction) ?? 'ready';
  let state = readState();
  if (state !== 'loading') return state;
  onWaiting?.();
  for (let attempt = 0; attempt < 50 && state === 'loading'; attempt++) {
    await new Promise(resolve => setTimeout(resolve, 500));
    state = readState();
  }
  return state;
}

let nativeAsrSequence = 0;

function requestNativeAsr(engine, audio, direction) {
  const id = 'asr-' + Date.now() + '-' + ++nativeAsrSequence;
  return new Promise((resolve, reject) => {
    const cleanup = () => {
      clearTimeout(timer);
      window.removeEventListener('nativeAsrFinished', onResult);
    };
    const onResult = ({ detail }) => {
      if (detail?.id !== id) return;
      cleanup();
      resolve(detail.result || {});
    };
    const timer = setTimeout(() => {
      cleanup();
      reject(Error('Native speech recognition timed out'));
    }, 30000);
    window.addEventListener('nativeAsrFinished', onResult);
    try {
      engine.transcribeWavAsync(id, audio, direction);
    } catch (error) {
      cleanup();
      reject(error);
    }
  });
}

function startupPendingResult(original, direction) {
  return {
    original,
    translation: '',
    isHmongTranslation: direction === 'vi_to_hmong',
    source: 'ai_starting',
    isError: true,
    errorMessage: 'Mô hình dịch ngoại tuyến đang được nạp. Hãy thử lại khi ứng dụng báo sẵn sàng.',
  };
}

export class TranslatorService {
  constructor() {
    loadNativeAudioManifest();
  }

  voiceTimeoutResult(original, direction) {
    return {
      original,
      translation: '',
      source: 'voice_translation_timeout',
      isError: true,
      isHmongTranslation: direction === 'vi_to_hmong',
      errorMessage: 'Dịch quá lâu. Bạn có thể sửa câu gốc hoặc nói lại.',
    };
  }

  blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onloadend = () => {
        const res = reader.result || '';
        resolve(res.includes(',') ? res.split(',')[1] : res);
      };
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }

  /**
   * Transcribe recorded audio blob using offline Sherpa-ONNX Zipformer ASR.
   */
  async transcribe(audioBlob, direction = 'vi_to_hmong', { onWaiting } = {}) {
    if (!audioBlob || audioBlob.size < 500) {
      return { text: '' };
    }

    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    if (isRealAndroid) {
      const engine = window.AndroidLlama;
      const asyncAsr = typeof engine.transcribeWavAsync === 'function';
      const state = await waitForSpeechRecognizer(engine, direction, onWaiting);
      if (state === 'loading') {
        return { text: '', errorMessage: 'Bộ nhận dạng giọng nói đang được nạp. Hãy nói lại khi ứng dụng báo sẵn sàng.' };
      }
      if (state === 'unavailable') {
        return { text: '', errorMessage: 'Bộ nhận dạng giọng nói chưa khởi động được. Bạn có thể nhập câu bằng bàn phím.' };
      }

      if (direction === 'hmong_to_vi' && (asyncAsr || typeof engine.transcribeHmongWav === 'function')) {
        try {
          const b64 = await this.blobToBase64(audioBlob);
          if (asyncAsr || typeof engine.transcribeHmongWavResult === 'function') {
            const raw = asyncAsr
              ? await requestNativeAsr(engine, b64, direction)
              : JSON.parse(engine.transcribeHmongWavResult(b64));
            const text = raw.text?.trim() || '';
            const out = { text };
            if (raw.needsReview === true) out.needsReview = true;
            if (raw.suggestion) out.suggestion = raw.suggestion;
            if (raw.nameNeedsReview === true) out.nameNeedsReview = true;
            if (raw.quantityNeedsReview === true) out.quantityNeedsReview = true;
            if (
              raw.needsReview &&
              !raw.suggestion &&
              typeof raw.uncertainWords === 'string' &&
              raw.uncertainWords.trim() &&
              text.includes(raw.uncertainWords)
            ) {
              out.errorMessage = `Chưa nghe rõ đoạn “${raw.uncertainWords}”. Hãy nhắc lại đoạn này hoặc sửa câu gốc.`;
            }
            return out;
          }
          const text = engine.transcribeHmongWav(b64)?.trim() || '';
          return { text };
        } catch (e) {
          console.warn('[!] Lỗi gọi Zipformer Hmong:', e);
        }
      } else if (direction === 'vi_to_hmong' && (asyncAsr || typeof engine.transcribeViWav === 'function')) {
        try {
          const b64 = await this.blobToBase64(audioBlob);
          const text = asyncAsr
            ? (await requestNativeAsr(engine, b64, direction)).text?.trim() || ''
            : engine.transcribeViWav(b64)?.trim() || '';
          return { text };
        } catch (e) {
          console.warn('[!] Lỗi gọi Zipformer Tiếng Việt:', e);
        }
      }
    } else if (window.AndroidLlama && window.AndroidLlama._isWebMock) {
      try {
        const b64 = await this.blobToBase64(audioBlob);
        const fn = direction === 'hmong_to_vi' ? window.AndroidLlama.transcribeHmongWav : window.AndroidLlama.transcribeViWav;
        const text = fn(b64)?.trim() || '';
        return { text };
      } catch (e) {}
    }

    return { text: '' };
  }

  stopSpeaking() {
    this.speechPlayback?.abort();
    this.stopLocalAudio?.();
    if (typeof window !== 'undefined' && typeof window.AndroidLlama?.stopSpeaking === 'function') {
      window.AndroidLlama.stopSpeaking();
    }
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  }

  async _requestChunkTranslation(chunkText, direction, strictViRetry = false, timeoutMs = 15000, signal, contextHistory = []) {
    if (signal?.aborted) return null;
    if (typeof window === 'undefined' || typeof window.AndroidLlama === 'undefined') {
      return null;
    }

    const lUrl = 'http://127.0.0.1:8080/v1/chat/completions';
    const wordCount = chunkText.trim().split(/\s+/).length;
    const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
    const messages = buildQwenMessages(chunkText, direction, strictViRetry, contextHistory);

    const controller = new AbortController();
    const unlink = linkAbortSignal(signal, controller);
    const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(lUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          messages,
          max_tokens: maxTokens,
          temperature: 0.0,
          repeat_penalty: strictViRetry ? 1.2 : 1.12,
        }),
        signal: controller.signal,
      });
      if (!res.ok) return null;
      const data = await res.json();
      const rawOutput = data?.choices?.[0]?.message?.content || '';
      const cleaned = cleanLlamaTranslationOutput(rawOutput);
      return cleaned ? { text: cleaned, source: 'native_on_device_ai' } : null;
    } finally {
      clearTimeout(timeoutId);
      unlink();
    }
  }

  /**
   * Translate text directly via on-device Hy-MT neural engine (zero hardcoded rules).
   */
  async translate(text, direction = 'vi_to_hmong', { contextHistory = [] } = {}) {
    const cleanInput = (text || '').trim();
    if (!cleanInput) {
      return { original: '', translation: '', isHmongTranslation: direction === 'vi_to_hmong', source: 'empty' };
    }

    const normalized = normalizeInputCase(cleanInput);
    const preparedInput = direction === 'vi_to_hmong'
      ? normalizeSpokenVietnameseNumbers(normalized)
      : normalized;

    if (!(await waitForNativeTranslator())) return startupPendingResult(cleanInput, direction);

    const chunks = splitIntoTranslationChunks(preparedInput, 42);
    if (typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined') {
      try {
        const translatedParts = [];
        for (let ci = 0; ci < chunks.length; ci++) {
          const chunk = chunks[ci];
          const chunkCtx = ci === 0 ? contextHistory : [];
          let chunkRes = await this._requestChunkTranslation(chunk, direction, false, 15000, undefined, chunkCtx);
          if (chunkRes && direction === 'hmong_to_vi' && isLikelyEnglishLeak(chunkRes.text)) {
            const retryRes = await this._requestChunkTranslation(chunk, direction, true, 15000, undefined, chunkCtx);
            if (retryRes?.text) chunkRes = retryRes;
          }
          if (!chunkRes?.text) {
            translatedParts.length = 0;
            break;
          }
          translatedParts.push(chunkRes.text);
        }
        if (translatedParts.length > 0) {
          const joined = trimRepetitionLoop(translatedParts.join(' ').replace(/\s+/g, ' ').trim());
          return {
            original: cleanInput,
            translation: joined,
            isHmongTranslation: direction === 'vi_to_hmong',
            source: 'native_on_device_ai',
          };
        }
      } catch (e) {
        console.warn('[translate] Neural engine error:', e);
      }
    }

    // Web preview fallback via bundled audio manifest
    if (typeof window !== 'undefined' && window.AndroidLlama?._isWebMock && nativeAudioManifest) {
      const sourceLanguage = direction === 'vi_to_hmong' ? 'vi' : 'hmn';
      const match = findNativeAudio(cleanInput, nativeAudioManifest, sourceLanguage);
      if (match) {
        const trans = direction === 'vi_to_hmong' ? (match.text_hmong || match.hmong) : (match.text_vi || match.vi);
        if (trans) {
          return {
            original: cleanInput,
            translation: trans,
            isHmongTranslation: direction === 'vi_to_hmong',
            source: 'web_preview_manifest',
          };
        }
      }
    }

    return {
      original: cleanInput,
      translation: '',
      errorMessage: 'Chưa kết nối được bộ máy dịch. Hãy kiểm tra trạng thái AI trong Cài đặt.',
      isHmongTranslation: direction === 'vi_to_hmong',
      source: 'ai_offline',
      isError: true,
    };
  }

  /**
   * Translate text with real-time SSE token streaming directly from on-device Hy-MT engine.
   */
  async translateStream(text, direction = 'vi_to_hmong', {
    onToken = () => {}, onComplete = () => {}, onError = () => {}, fromVoice = false, signal, contextHistory = [],
  } = {}) {
    if (signal?.aborted) return;
    const cleanInput = (text || '').trim();
    if (!cleanInput) {
      const res = { original: '', translation: '', isHmongTranslation: direction === 'vi_to_hmong', source: 'empty' };
      onComplete(res);
      return res;
    }

    const normalized = normalizeInputCase(cleanInput);
    const preparedInput = direction === 'vi_to_hmong'
      ? normalizeSpokenVietnameseNumbers(normalized)
      : normalized;

    const ready = await waitForNativeTranslator(() => onToken('', 'Đang nạp mô hình dịch ngoại tuyến…'), signal);
    if (signal?.aborted) return;
    if (!ready) {
      const result = startupPendingResult(cleanInput, direction);
      onError(result);
      return result;
    }

    const isRealAndroid = typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    const llamaServerUrls = (typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined')
      ? ['http://127.0.0.1:8080/v1/chat/completions']
      : [];

    const chunks = splitIntoTranslationChunks(preparedInput, 42);
    let hadStreamResponse = false;

    for (const lUrl of llamaServerUrls) {
      const maxAttempts = 25;
      let allChunksFailed = false;
      const completedChunks = [];

      for (let ci = 0; ci < chunks.length; ci++) {
        const chunk = chunks[ci];
        if (signal?.aborted) return;
        const prefix = completedChunks.length > 0 ? `${completedChunks.join(' ')} ` : '';
        const wordCount = chunk.trim().split(/\s+/).length;
        const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
        const chunkCtx = ci === 0 ? contextHistory : [];
        const messages = buildQwenMessages(chunk, direction, false, chunkCtx);

        let chunkResult = '';
        let streamBudgetExpired = false;
        let firstTokenTimedOut = false;
        let attempts = 0;

        while (!chunkResult && attempts < maxAttempts) {
          attempts++;
          const controller = new AbortController();
          const unlink = linkAbortSignal(signal, controller);
          const voiceLimit = fromVoice ? setTimeout(() => {
            streamBudgetExpired = true;
            controller.abort();
          }, 30000) : null;
          let timeoutId = setTimeout(() => {
            firstTokenTimedOut = true;
            controller.abort();
          }, STREAM_FIRST_TOKEN_TIMEOUT_MS);
          const resetInactivityTimeout = () => {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => controller.abort(), STREAM_INACTIVITY_TIMEOUT_MS);
          };
          let receivedResponse = false;

          try {
            const res = await fetch(lUrl, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                messages,
                max_tokens: maxTokens,
                temperature: 0.0,
                repeat_penalty: 1.12,
                stream: true,
              }),
              signal: controller.signal,
            });
            receivedResponse = true;

            if (res.status === 503 && nativeTranslatorStarting() && attempts < maxAttempts) {
              clearTimeout(timeoutId);
              controller.abort();
              await new Promise(resolve => setTimeout(resolve, 500));
              continue;
            }

            if (res.ok && res.body) {
              hadStreamResponse = true;
              const reader = res.body.getReader();
              const decoder = new TextDecoder('utf-8');
              let buffer = '';
              let fullOutput = '';
              let streamCompleted = false;

              while (!streamCompleted) {
                const { done, value } = await reader.read();
                if (done) break;
                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop();

                for (const line of lines) {
                  const trimmed = line.trim();
                  if (!trimmed || !trimmed.startsWith('data:')) continue;
                  if (trimmed === 'data: [DONE]') {
                    streamCompleted = true;
                    break;
                  }
                  try {
                    const json = JSON.parse(trimmed.slice(5).trim());
                    const content = json.choices?.[0]?.delta?.content;
                    if (content) {
                      resetInactivityTimeout();
                      fullOutput += content;
                      const display = cleanLlamaTranslationOutput(fullOutput);
                      if (display) {
                        onToken(content, `${prefix}${display}`.trim());
                      }
                    }
                  } catch (e) {}
                }
              }
              clearTimeout(timeoutId);
              if (!streamCompleted) break;
              reader.cancel().catch(() => {});
              chunkResult = cleanLlamaTranslationOutput(fullOutput);
              break;
            }
            break;
          } catch (e) {
            if (signal?.aborted) return;
            clearTimeout(timeoutId);
            if (nativeTranslatorStarting() && !receivedResponse && !controller.signal.aborted && attempts < maxAttempts) {
              onToken('', `${prefix}⚡ Đang nạp mô hình AI... sẽ dịch ngay`);
              await new Promise(r => setTimeout(r, 500));
              continue;
            }
            console.warn('[translateStream] Native SSE failed or unavailable:', e);
            break;
          } finally {
            clearTimeout(timeoutId);
            clearTimeout(voiceLimit);
            unlink();
          }
        }

        if (signal?.aborted) return;
        if (streamBudgetExpired || (isRealAndroid && firstTokenTimedOut)) {
          const result = fromVoice ? this.voiceTimeoutResult(cleanInput, direction) : {
            original: cleanInput,
            translation: '',
            source: 'translation_timeout',
            isError: true,
            isHmongTranslation: direction === 'vi_to_hmong',
            errorMessage: 'Dịch quá lâu. Hãy thử nhập lại thành các câu ngắn hơn.',
          };
          onError(result);
          return result;
        }

        if (!chunkResult && isRealAndroid) {
          onToken('', prefix.trim());
          try {
            const fallback = await this._requestChunkTranslation(chunk, direction, false, 15000, signal, chunkCtx);
            if (signal?.aborted) return;
            chunkResult = fallback?.text || '';
          } catch (e) {
            if (signal?.aborted) return;
          }
        }

        if (!chunkResult) {
          allChunksFailed = true;
          break;
        }

        if (direction === 'hmong_to_vi' && isLikelyEnglishLeak(chunkResult)) {
          try {
            const retryRes = await this._requestChunkTranslation(chunk, direction, true, 15000, signal, chunkCtx);
            if (retryRes?.text) chunkResult = retryRes.text;
          } catch (e) {}
        }

        if (signal?.aborted) return;
        completedChunks.push(chunkResult);
        onToken('', completedChunks.join(' ').trim());
      }

      if (!allChunksFailed && completedChunks.length > 0) {
        const finalJoined = trimRepetitionLoop(completedChunks.join(' ').replace(/\s+/g, ' ').trim());
        if (finalJoined) {
          const result = {
            original: cleanInput,
            translation: finalJoined,
            isHmongTranslation: direction === 'vi_to_hmong',
            source: 'native_on_device_ai',
          };
          onComplete(result);
          return result;
        }
      }
    }

    if (!isRealAndroid) {
      try {
        const standardRes = await this.translate(cleanInput, direction, { contextHistory });
        if (signal?.aborted) return;
        if (!standardRes.isError && standardRes.translation) {
          onToken(standardRes.translation, standardRes.translation);
          if (signal?.aborted) return;
          onComplete(standardRes);
          return standardRes;
        }
      } catch (e) {}
    }

    const nativeEngine = globalThis.window?.AndroidLlama;
    const isAiStarting = typeof nativeEngine?.isAiReady === 'function' && !nativeEngine.isAiReady();
    const errMsg = isAiStarting
      ? 'Mô hình AI đang được nạp vào máy, vui lòng đợi trong giây lát...'
      : hadStreamResponse
        ? 'Bản dịch chưa hoàn tất. Hãy thử nói hoặc nhập lại thành các câu ngắn hơn.'
        : 'Chưa kết nối được bộ máy dịch. Hãy kiểm tra trạng thái AI trong Cài đặt.';

    const errRes = {
      original: cleanInput,
      translation: '',
      errorMessage: errMsg,
      isHmongTranslation: direction === 'vi_to_hmong',
      source: 'ai_offline',
      isError: true,
    };
    onError(errRes);
    return errRes;
  }

  async speak(text, lang = 'vi-VN', originalText = '', customRate = null, options = {}) {
    if (this.speechPlayback) this.stopSpeaking();
    const playback = new AbortController();
    this.speechPlayback = playback;
    try {
      await this.playSpeech(text, lang, originalText, customRate, playback.signal, options);
    } finally {
      if (this.speechPlayback === playback) this.speechPlayback = null;
    }
  }

  async playSpeech(text, lang, originalText, customRate, signal, options = {}) {
    const settings = settingsService.getSettings();
    const rate = customRate !== null ? customRate : (settings.speechRate || 0.85);
    const hasAndroid = typeof window.AndroidLlama !== 'undefined';

    if (lang === 'hmn' && !options?.skipManifest) {
      const manifest = await loadNativeAudioManifest();
      if (signal.aborted) return;
      const whole = findNativeAudio(text, manifest, lang);
      const sentences = whole ? [text] : (text || '').trim().split(/(?<=[.!?])\s+/u);
      const matches = whole ? [whole] : sentences.map(sentence => findNativeAudio(sentence, manifest, lang));
      if (matches.every(Boolean)) {
        let index = 0;
        for (; index < matches.length; index++) {
          const path = `audio/${matches[index].file}`;
          const status = hasAndroid && typeof window.AndroidLlama.playNativeAudioFile === 'function'
            ? await playNativeAndWait(id => window.AndroidLlama.playNativeAudioFile(path, id), signal)
            : 'failed';
          if (status === 'cancelled' || signal.aborted) return;
          if (status === 'played' || await this.playLocalAudio(`./${path}`, rate)) continue;
          break;
        }
        if (signal.aborted || index === matches.length) return;
        text = sentences.slice(index).join(' ');
      }
    }

    if (hasAndroid && typeof window.AndroidLlama.speakNative === 'function') {
      const shortTail = Boolean(options?.shortTail);
      const callNative = (nativeText, nativeLang, r, p, id) => (
        typeof window.AndroidLlama.speakNativeStreaming === 'function'
          ? window.AndroidLlama.speakNativeStreaming(nativeText, nativeLang, r, p, id, shortTail)
          : window.AndroidLlama.speakNative(nativeText, nativeLang, r, p, id)
      );
      if (lang === 'hmn') {
        const hmnStatus = await playNativeAndWait(
          (id) => callNative(text, 'hmn', rate, 1.0, id),
          signal,
        );
        if (hmnStatus !== 'failed' || signal.aborted) return;
      }
      const nativeText = lang === 'hmn' ? this.approximateMvnSpeech(text) : text;
      const rateForNative = lang === 'hmn' ? 0.90 * rate : rate;
      const pitchForNative = lang === 'hmn' ? 0.92 : 1.0;
      const status = await playNativeAndWait(
        (id) => callNative(nativeText, 'vi', rateForNative, pitchForNative, id),
        signal,
      );
      if (status !== 'failed' || signal.aborted) return;
    }

    return new Promise((resolve) => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const voices = window.speechSynthesis.getVoices();
        const vietnameseVoice = voices.find((voice) => /^vi(?:[-_]|$)/i.test(voice.lang)) || voices[0] || null;
        const speechText = (lang === 'hmn') ? this.approximateMvnSpeech(text) : text;
        const utterance = new SpeechSynthesisUtterance(speechText);
        if (vietnameseVoice) utterance.voice = vietnameseVoice;
        utterance.lang = vietnameseVoice?.lang || 'vi-VN';
        utterance.rate = (lang === 'hmn') ? 0.90 * rate : rate;
        utterance.pitch = (lang === 'hmn') ? 0.92 : 1.0;
        const finish = () => {
          signal.removeEventListener('abort', finish);
          resolve();
        };
        utterance.onend = finish;
        utterance.onerror = finish;
        signal.addEventListener('abort', finish, { once: true });
        window.speechSynthesis.speak(utterance);
      } else {
        resolve();
      }
    });
  }

  /**
   * Approximate Chữ Mông Việt Nam phonetics for Vietnamese TTS fallback.
   */
  approximateMvnSpeech(hmongText) {
    if (!hmongText) return '';
    const cleanText = hmongText.normalize('NFC').replace(/\[.*?\]:?/gu, '');
    const vietnameseTone = /[áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]/iu;
    const loans = new Set([
      'công', 'an', 'xã', 'thẻ', 'căn', 'cước', 'ứng', 'dụng', 'biên', 'bản', 'sổ', 'hộ', 'khẩu',
      'pháp', 'luật', 'nhà', 'nước', 'quy', 'định', 'thông', 'tin', 'cá', 'nhân',
      'giấy', 'khai', 'sinh', 'tạm', 'trú', 'vắng', 'thường', 'sạt', 'lở', 'mạng', 'xe', 'đơn', 'thủ', 'tục',
    ]);
    const acronyms = { vneid: 'vê en ai đi', cccd: 'căn cước công dân', cmnd: 'chứng minh nhân dân', chip: 'chíp' };
    const toneMarks = { z: '\u0301', x: '\u0300', r: '\u0301', v: '\u0309', k: '\u0323', l: '\u0303', s: '\u0323' };
    const onsets = { ts: 'tr', q: 'c', x: 's', z: 'd', c: 'ch' };

    return cleanText.replace(/\p{L}[\p{L}\p{M}]*/gu, (word) => {
      const lower = word.toLowerCase();
      if (Object.hasOwn(acronyms, lower)) return acronyms[lower];
      if (loans.has(lower) || vietnameseTone.test(lower)) return word;
      const end = lower.at(-1);
      const stem = Object.hasOwn(toneMarks, end) ? lower.slice(0, -1) : lower;
      const syllable = stem.replace(/^(ts|q|x|z|c)(?=[aeiouyăâêôơư])/u, onset => onsets[onset]);
      if (stem === lower) return syllable;
      return syllable.replace(
        /([aeiouyăâêôơư])([^aeiouyăâêôơư]*)$/u,
        (_, vowel, coda) => (vowel + toneMarks[end]).normalize('NFC') + coda,
      );
    });
  }

  playLocalAudio(url, playbackRate = 1.0) {
    this.stopLocalAudio?.();
    return new Promise((resolve) => {
      const audio = new Audio(url);
      const finish = (played) => {
        if (this.stopLocalAudio === stop) this.stopLocalAudio = null;
        resolve(played);
      };
      const stop = () => {
        audio.pause();
        finish(false);
      };
      this.stopLocalAudio = stop;
      audio.playbackRate = playbackRate;
      audio.onended = () => finish(true);
      audio.onerror = () => finish(false);
      audio.play().catch(() => finish(false));
    });
  }
}

const SPEAK_ABBREV_RE = /\b(?:tp|mr|mrs|ms|dr|ths|ts|pgs|gs|số|st)\.$/iu;
const HMN_CLAUSE_STARTERS_2 = new Set([
  'hnuz no', 'tâuz cig', 'tas cik', 'côx puôk', 'côx tưz', 'côx njo', 'taz sik',
  'tsi cxoz', 'tsi tâu', 'tsik tâu', 'cur chơư', 'cur xar', 'cur tsuv', 'nhoz jông',
  'uô tsâus', 'pox nhuôs', 'canr bôv', 'thov côx', 'zos muôx', 'zos tsi',
]);
const HMN_CLAUSE_STARTERS_1 = new Set(['thov']);
const VI_CLAUSE_STARTERS_2 = new Set([
  'hôm nay', 'ngày mai', 'sáng nay', 'bạn đã', 'bác đã', 'anh đã', 'chị đã',
  'bà con', 'tôi mời', 'chúng tôi', 'vui lòng', 'đề nghị', 'nhưng mà',
  'tuy nhiên', 'không được', 'xin mời', 'cảm ơn', 'xin chào', 'nếu chưa', 'nếu có',
]);
const VI_CLAUSE_STARTERS_1 = new Set([]);

const FIRST_CHUNK_WORDS = 6;
const FIRST_CHUNK_WORDS_READY = 8;
const NATURAL_FIRST_SPLIT_STARTERS = new Set([
  'cur', 'côx', 'pêz', 'lơưr', 'nưk', 'mak', 'thiêz', 'chiê', 'txos', 'ntơưv', 'thâuv', 'hnuz', 'cux', 'lok',
  'tôi', 'bạn', 'anh', 'chị', 'bà', 'ông', 'hôm', 'thì', 'để', 'và', 'nhưng', 'khi', 'nếu', 'về', 'nên',
]);

/**
 * Incrementally extract speakable sentence/clause chunks from streaming translation text.
 * Handles BOTH 1-sentence turns (emitted intact on isFinal=true) and multi-sentence outputs
 * (with explicit punctuation OR unpunctuated ASR run-ons).
 */
function extractSpeakableChunks(fullText, consumedOffset = 0, lang = 'hmn', isFinal = false, isFirstChunk = false) {
  const src = String(fullText || '');
  let offset = Math.max(0, Math.min(consumedOffset || 0, src.length));
  const chunks = [];
  let firstFlag = Boolean(isFirstChunk);

  while (offset < src.length) {
    while (offset < src.length && /\s/.test(src[offset])) offset++;
    if (offset >= src.length) break;

    const rem = src.slice(offset);
    if (isFinal) {
      const tail = rem.trim();
      if (tail) chunks.push(tail);
      offset = src.length;
      break;
    }

    let splitLen = -1;
    const sentRe = /[.?!]+(?=\s+)/g;
    let m;
    while ((m = sentRe.exec(rem)) !== null) {
      const endIdx = m.index + m[0].length;
      const cand = rem.slice(0, endIdx).trim();
      const candWords = cand.split(/\s+/).filter(Boolean);
      if (candWords.length >= 2 && !SPEAK_ABBREV_RE.test(cand)) {
        splitLen = endIdx;
        break;
      }
    }

    if (splitLen < 0) {
      // Zero-Rebuffering Early Flush: require >= 5 words before comma on chunk 1 (~1.6-2.2s audio cushion)
      // so short greetings like "Nhoz jông côx," never finish playing before chunk 2 is synthesized;
      // use >= 6 words on chunk 2+ so subsequent clauses stay compact and hit RAM pre-synth cache (wait=0ms).
      const minBeforeComma = firstFlag ? 5 : 6;
      const minAfterComma = 2;
      const clauseRe = /[,;:]+(?=\s+)/g;
      while ((m = clauseRe.exec(rem)) !== null) {
        const endIdx = m.index + m[0].length;
        const cand = rem.slice(0, endIdx).trim();
        const after = rem.slice(endIdx).trim();
        const candWords = cand.split(/\s+/).filter(Boolean);
        const afterWords = after.split(/\s+/).filter(Boolean);
        if (candWords.length >= minBeforeComma && afterWords.length >= minAfterComma) {
          splitLen = endIdx;
          break;
        }
      }
    }

    if (splitLen < 0 && firstFlag) {
      // First piece without punctuation (voice run-ons): once 8 words are complete, prefer splitting right
      // before a natural clause/phrase starter (words 4..7) so Piper VITS doesn't break mid-noun-phrase;
      // fall back to the first 6 words if no starter appears, keeping low onset latency.
      const lastSpace = rem.lastIndexOf(' ');
      const words = lastSpace > 0 ? [...rem.slice(0, lastSpace).matchAll(/\S+/g)] : [];
      if (words.length >= FIRST_CHUNK_WORDS_READY) {
        let cutIdx = FIRST_CHUNK_WORDS - 1;
        for (let i = 4; i <= Math.min(7, words.length - 2); i++) {
          if (NATURAL_FIRST_SPLIT_STARTERS.has(words[i][0].toLowerCase())) {
            cutIdx = i - 1;
            break;
          }
        }
        const w = words[cutIdx];
        splitLen = w.index + w[0].length;
      }
    }
    if (splitLen < 0) {
      const lastSpace = rem.lastIndexOf(' ');
      if (lastSpace > 0) {
        const completePart = rem.slice(0, lastSpace);
        const wordSpans = [];
        const wRe = /\S+/g;
        let wm;
        while ((wm = wRe.exec(completePart)) !== null) {
          wordSpans.push({ word: wm[0].toLowerCase(), start: wm.index, end: wm.index + wm[0].length });
        }
        if (wordSpans.length >= 15) {
          const isHmn = lang === 'hmn';
          const s2 = isHmn ? HMN_CLAUSE_STARTERS_2 : VI_CLAUSE_STARTERS_2;
          const s1 = isHmn ? HMN_CLAUSE_STARTERS_1 : VI_CLAUSE_STARTERS_1;
          for (let i = 8; i <= wordSpans.length - 4; i++) {
            const pair = `${wordSpans[i].word} ${wordSpans[i + 1].word}`;
            if (s2.has(pair) || s1.has(wordSpans[i].word)) {
              splitLen = wordSpans[i - 1].end;
              break;
            }
          }
          if (splitLen < 0 && wordSpans.length >= 20) {
            splitLen = wordSpans[14].end;
          }
        }
      }
    }

    if (splitLen > 0) {
      const piece = rem.slice(0, splitLen).trim();
      if (piece) {
        chunks.push(piece);
        firstFlag = false;
      }
      offset += splitLen;
    } else {
      break;
    }
  }

  return { chunks, nextOffset: offset };
}

class StreamingSpeechQueue {
  constructor(speakFn, stopFn, { lang = 'hmn', originalText = '', preSynthFn = null } = {}) {
    this.speakFn = speakFn;
    this.stopFn = stopFn;
    this.preSynthFn = preSynthFn;
    this.lang = lang;
    this.originalText = originalText;
    this.consumedOffset = 0;
    this.emittedCount = 0;
    this.queue = [];
    this.draining = false;
    this.cancelled = false;
    this.finished = false;
    this._preSynthed = null;
    this._donePromise = null;
  }

  feed(currentFull) {
    if (this.cancelled || !currentFull || String(currentFull).startsWith('⚡')) return;
    const isFirstChunk = this.emittedCount === 0;
    const { chunks, nextOffset } = extractSpeakableChunks(currentFull, this.consumedOffset, this.lang, false, isFirstChunk);
    this.consumedOffset = nextOffset;
    if (chunks.length > 0) {
      for (const ch of chunks) {
        this.emittedCount++;
        this.queue.push({ text: ch, isSingleFull: false, shortTail: true });
      }
      this._schedulePreSynth();
      this._kick();
    }
  }

  finish(finalText) {
    if (this.cancelled) return Promise.resolve();
    this.finished = true;
    const { chunks, nextOffset } = extractSpeakableChunks(finalText, this.consumedOffset, this.lang, true, this.emittedCount === 0);
    this.consumedOffset = nextOffset;
    if (chunks.length > 0) {
      const isSingleFull = this.emittedCount === 0 && chunks.length === 1;
      for (let i = 0; i < chunks.length; i++) {
        this.emittedCount++;
        const isLast = i === chunks.length - 1;
        this.queue.push({ text: chunks[i], isSingleFull, shortTail: !isLast });
      }
      this._schedulePreSynth();
      this._kick();
    }
    return this._donePromise || Promise.resolve();
  }

  cancel() {
    this.cancelled = true;
    this.queue.length = 0;
    this._preSynthed = null;
    try { this.stopFn?.(); } catch (_e) {}
  }

  _schedulePreSynth() {
    if (this.cancelled || !this.draining || !this.preSynthFn || this.queue.length === 0) return;
    if (!this._preSynthedSet) this._preSynthedSet = new WeakSet();
    for (const item of this.queue) {
      if (!item || !item.text || this._preSynthedSet.has(item)) continue;
      this._preSynthedSet.add(item);
      try {
        this.preSynthFn(item.text, this.lang, { shortTail: Boolean(item.shortTail) });
      } catch (_e) {}
    }
  }

  _kick() {
    if (this.draining || this.cancelled) return;
    this.draining = true;
    this._donePromise = (async () => {
      try {
        while (!this.cancelled && this.queue.length > 0) {
          const item = this.queue.shift();
          if (!item || !item.text) continue;
          // While this chunk plays out loud, pre-synthesize the next queued chunk in background (0ms gap!)
          this._schedulePreSynth();
          const origForManifest = item.isSingleFull ? this.originalText : '';
          await this.speakFn(item.text, this.lang, origForManifest, null, {
            skipManifest: !item.isSingleFull,
            shortTail: Boolean(item.shortTail),
          });
        }
      } finally {
        this.draining = false;
      }
    })();
  }
}

export {
  MVN_SYSTEM_PROMPT,
  normalizeInputCase,
  normalizeSpokenVietnameseNumbers,
  splitIntoTranslationChunks,
  extractSpeakableChunks,
  StreamingSpeechQueue,
  isLikelyEnglishLeak,
  trimRepetitionLoop,
  cleanLlamaTranslationOutput,
  formatContextBlock,
  buildQwenMessages,
};
export const translatorService = new TranslatorService();
translatorService.preSynthesize = (text, lang = 'vi-VN', { shortTail = false } = {}) => {
  const settings = settingsService.getSettings();
  const rate = settings.speechRate || 0.85;
  if (typeof window !== 'undefined' && typeof window.AndroidLlama?.preSynthesizeNative === 'function') {
    window.AndroidLlama.preSynthesizeNative(text, lang === 'hmn' ? 'hmn' : 'vi', rate, Boolean(shortTail));
  }
};
translatorService.createStreamingSpeechQueue = (opts) => new StreamingSpeechQueue(
  (text, lang, orig, rate, options) => translatorService.speak(text, lang, orig, rate, options),
  () => translatorService.stopSpeaking(),
  {
    ...opts,
    preSynthFn: (text, lang, options) => translatorService.preSynthesize(text, lang, options),
  },
);
