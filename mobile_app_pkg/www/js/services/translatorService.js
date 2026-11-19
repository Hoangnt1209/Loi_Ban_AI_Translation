/**
 * js/services/translatorService.js
 * Translation, Speech Recognition, and Speech Synthesis Service.
 *
 * Connected strictly to the Neural AI Engine (Zipformer & Qwen2.5-1.5B Lời Bản).
 * NOTE: The dictionary/corpus is strictly reserved for user study and reference,
 * and is NEVER used to fake or hardcode translations here.
 *
 * TTS: Uses native Hmong audio pack for Hmong speech, Android TTS for Vietnamese.
 */

import { settingsService } from './settingsService.js';

let nativeSpeechSequence = 0;

function playNativeAndWait(startPlayback) {
  return new Promise((resolve) => {
    const id = `loiban-speech-${Date.now()}-${++nativeSpeechSequence}`;
    let settled = false;
    const finish = (played) => {
      if (settled) return;
      settled = true;
      clearTimeout(timeoutId);
      window.removeEventListener('nativeSpeechFinished', onFinished);
      resolve(played);
    };
    const onFinished = (event) => {
      if (event.detail?.id === id) finish(true);
    };
    const timeoutId = setTimeout(() => finish(true), 120000);
    window.addEventListener('nativeSpeechFinished', onFinished);
    try {
      if (startPlayback(id) === false) finish(false);
    } catch (err) {
      console.warn('[TTS] Native playback failed:', err);
      finish(false);
    }
  });
}

// Native Hmong Audio Manifest (loaded from bundled audio pack)
let nativeAudioManifest = null;
let manifestLoading = null;

/**
 * Load native_hmong_audio_pack manifest.json / manifest.csv from bundled assets
 */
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
        console.warn('[TTS] manifest.csv not found, native audio pack not available');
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
      console.log(`[TTS] Loaded native audio manifest (CSV): ${entries.length} entries`);
      return nativeAudioManifest;
    } catch (err) {
      console.warn('[TTS] Failed to load audio manifest:', err);
      nativeAudioManifest = [];
      return nativeAudioManifest;
    }
  })();

  return manifestLoading;
}

function normalizeForAudioMatch(str) {
  if (!str) return '';
  return str
    .toLowerCase()
    .replace(/[.,!?;:"'()\[\]{}\/\\-]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/**
 * Find best matching native audio file for given text (checks Hmong, Vietnamese, and strict length ratio)
 */
function findNativeAudio(text, manifest) {
  if (!manifest || manifest.length === 0 || !text) return null;
  const clean = normalizeForAudioMatch(text);
  if (!clean) return null;

  // 1. Exact match on Hmong text first
  for (const entry of manifest) {
    const hmong = entry.text_hmong || entry.hmong;
    if (hmong) {
      const hmongNorm = normalizeForAudioMatch(hmong);
      if (hmongNorm === clean) return entry;
      const firstOpt = normalizeForAudioMatch(hmong.split('/')[0]);
      if (firstOpt === clean) return entry;
    }
  }

  // 2. Exact match on Vietnamese text
  for (const entry of manifest) {
    const vi = entry.text_vi || entry.vi;
    if (vi) {
      const viNorm = normalizeForAudioMatch(vi);
      if (viNorm === clean) return entry;
      const firstOptVi = normalizeForAudioMatch(vi.split('/')[0]);
      if (firstOptVi === clean) return entry;
    }
  }

  // 3. Strict Near / Substring match (ONLY if length ratio >= 0.85)
  for (const entry of manifest) {
    const hmong = entry.text_hmong || entry.hmong;
    if (hmong) {
      const hmongNorm = normalizeForAudioMatch(hmong);
      if (hmongNorm.length > 5 && clean.length > 5) {
        const ratio = Math.min(hmongNorm.length, clean.length) / Math.max(hmongNorm.length, clean.length);
        if (ratio >= 0.85 && (clean.includes(hmongNorm) || hmongNorm.includes(clean))) {
          return entry;
        }
      }
    }
    const vi = entry.text_vi || entry.vi;
    if (vi) {
      const viNorm = normalizeForAudioMatch(vi);
      if (viNorm.length > 5 && clean.length > 5) {
        const ratio = Math.min(viNorm.length, clean.length) / Math.max(viNorm.length, clean.length);
        if (ratio >= 0.85 && (clean.includes(viNorm) || viNorm.includes(clean))) {
          return entry;
        }
      }
    }
  }

  return null;
}

export class TranslatorService {
  constructor() {
    // Pre-load native audio manifest on creation
    loadNativeAudioManifest();
  }

  blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onloadend = () => {
        const res = reader.result || '';
        const base64 = res.includes(',') ? res.split(',')[1] : res;
        resolve(base64);
      };
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }

  /**
   * Transcribe recorded audio blob into text using Sherpa-ONNX Zipformer ASR
   */
  async transcribe(audioBlob, direction = 'vi_to_hmong') {
    if (!audioBlob || audioBlob.size < 500) {
      console.warn('[!] transcribe: File ghi âm rỗng hoặc quá nhỏ');
      return '';
    }

    // 1. Chạy Native Zipformer ASR trên Android khi thiết bị có sẵn engine:
    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    if (isRealAndroid) {
      if (direction === 'hmong_to_vi' && typeof window.AndroidLlama.transcribeHmongWav === 'function') {
        try {
          console.log('[*] Đang gọi Native Streaming Zipformer ASR Chữ Mông VN offline trên thiết bị...');
          const b64 = await this.blobToBase64(audioBlob);
          const text = window.AndroidLlama.transcribeHmongWav(b64);
          if (text && text.trim().length > 0) {
            console.log('[✓] Zipformer Hmong Native nhận diện:', text);
            return text.trim();
          }
        } catch (e) {
          console.warn('[!] Lỗi gọi Zipformer Hmong:', e);
        }
      } else if (direction === 'vi_to_hmong' && typeof window.AndroidLlama.transcribeViWav === 'function') {
        try {
          console.log('[*] Đang gọi Native Zipformer ASR Tiếng Việt 30M INT8 offline trên thiết bị...');
          const b64 = await this.blobToBase64(audioBlob);
          const text = window.AndroidLlama.transcribeViWav(b64);
          if (text && text.trim().length > 0) {
            console.log('[✓] Zipformer Tiếng Việt Native nhận diện:', text);
            return text.trim();
          }
        } catch (e) {
          console.warn('[!] Lỗi gọi Zipformer Tiếng Việt:', e);
        }
      }
    } else if (window.AndroidLlama && window.AndroidLlama._isWebMock) {
      try {
        const b64 = await this.blobToBase64(audioBlob);
        const fn = direction === 'hmong_to_vi' ? window.AndroidLlama.transcribeHmongWav : window.AndroidLlama.transcribeViWav;
        const text = fn(b64);
        if (text && text.trim().length > 0) return text.trim();
      } catch (e) {}
    }

    return '';
  }

  /**
   * Dừng phát âm thanh ngay lập tức trên mọi kênh (Native MediaPlayer, Native TTS, Web Speech)
   */
  stopSpeaking() {
    const hasAndroid = typeof window.AndroidLlama !== 'undefined';
    if (hasAndroid && typeof window.AndroidLlama.stopSpeaking === 'function') {
      window.AndroidLlama.stopSpeaking();
    }
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  }

  /**
   * Translate text between Vietnamese and Hmong using Neural AI Engine (Qwen2.5-1.5B Lời Bản)
   * Does NOT query the dictionary corpus.
   */
  async translate(text, direction = 'vi_to_hmong') {
    const cleanInput = text.trim();
    if (!cleanInput) {
      return { original: '', translation: '', isHmongTranslation: direction === 'vi_to_hmong', source: 'empty' };
    }

    // Use only the on-device model through the loopback interface.
    const llamaServerUrls = typeof window.AndroidLlama !== 'undefined'
      ? ['http://127.0.0.1:8080/v1/chat/completions']
      : [];

    const instruction = direction === 'vi_to_hmong'
      ? 'Dịch câu tiếng Việt sau sang tiếng Mông Hmoob RPA chuẩn xác, giữ nguyên tên riêng:'
      : 'Dịch câu tiếng Mông Hmoob RPA sau sang tiếng Việt chính xác, tự nhiên:';

    for (const lUrl of llamaServerUrls) {
      try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 8000);

        const res = await fetch(lUrl, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            messages: [
              { role: 'user', content: `${instruction}\n${cleanInput}` }
            ],
            max_tokens: 64,
            temperature: 0.0,
          }),
          signal: controller.signal,
        });
        clearTimeout(timeoutId);

        if (res.ok) {
          const data = await res.json();
          let rawOutput = data?.choices?.[0]?.message?.content || '';
          rawOutput = rawOutput.replace(/^(Tiếng Mông RPA|Hmong RPA|Hmong|RPA|Translation):\s*/i, '').trim();
          const firstLine = rawOutput.split('\n')[0].trim();
          const cleanTranslation = firstLine || rawOutput;

          return {
            original: cleanInput,
            translation: cleanTranslation,
            isHmongTranslation: direction === 'vi_to_hmong',
            source: 'native_on_device_ai',
          };
        }
      } catch (e) {
        // Continue
      }
    }

    // If AI Engine is unreachable, return a transparent status message.
    // NEVER fake translation by pulling words out of the dictionary.
    return {
      original: cleanInput,
      translation: '',
      errorMessage: '\u0043h\u01b0a k\u1ebft n\u1ed1i \u0111\u01b0\u1ee3c b\u1ed9 m\u00e1y d\u1ecbch. H\u00e3y ki\u1ec3m tra tr\u1ea1ng th\u00e1i AI trong C\u00e0i \u0111\u1eb7t.',
      isHmongTranslation: direction === 'vi_to_hmong',
      source: 'ai_offline',
      isError: true,
    };
  }

  /**
   * Audio Synthesizer (TTS)
   * Priority:
   * 1. Cached Base64 WAV from server
   * 2. Native Hmong audio pack (for Hmong content — real human voice recordings)
   * 3. Android Web Speech API (for Vietnamese — works offline with downloaded language pack)
   * 4. Tone generator fallback
   */
  /**
   * Audio Synthesizer (TTS)
   * Priority:
   * 1. Android Native Bridge MediaPlayer (for 278 real human voice WAV recordings)
   * 2. Android Native Bridge TextToSpeech (for Vietnamese and Hmong phonetic synthesis)
   * 3. Browser fallback (speechSynthesis & HTML5 Audio)
   */
  async speak(text, lang = 'vi-VN', originalText = '', customRate = null) {
    const settings = settingsService.getSettings();
    const rate = customRate !== null ? customRate : (settings.speechRate || 0.85);
    const hasAndroid = typeof window.AndroidLlama !== 'undefined';

    console.log(`[TTS] speak() called: lang="${lang}", text="${text}", originalText="${originalText}"`);

            // 1. Try bundled Hmong audio phrases (real voice recordings).
    const manifest = await loadNativeAudioManifest();
    if (manifest && manifest.length > 0) {
      let matchEntry = null;
      if (originalText && originalText.trim()) {
        matchEntry = findNativeAudio(originalText.trim(), manifest);
      }
      if (!matchEntry && text && text.trim()) {
        matchEntry = findNativeAudio(text.trim(), manifest);
      }
      if (matchEntry) {
        const audioFile = matchEntry.file || matchEntry.filename;
        console.log(`[TTS] ✓ Khớp audio bản địa: ${audioFile} cho câu "${originalText || text}"`);
        if (hasAndroid && typeof window.AndroidLlama.playNativeAudioFile === 'function') {
          const success = await playNativeAndWait((id) =>
            window.AndroidLlama.playNativeAudioFile(`audio/${audioFile}`, id)
          );
          if (success) return;
        }
        return this.playLocalAudio(`./audio/${audioFile}`, rate);
      }
    }

    // 2. Android native on-device speech synthesis.
    if (hasAndroid && typeof window.AndroidLlama.speakNative === 'function') {
      let nativeText = text;
      let rateForNative = rate;
      let pitchForNative = 1.0;
      if (lang === 'hmn') {
        nativeText = this.hmongRpaToPhonetic(text);
        rateForNative = 0.90 * rate;
        pitchForNative = 0.92;
        console.log(`[TTS] Android Native TTS phát âm tiếng Mông qua âm vị: "${nativeText}"`);
      } else {
        console.log(`[TTS] Android Native TTS phát âm tiếng Việt: "${text}"`);
      }
      const played = await playNativeAndWait((id) =>
        window.AndroidLlama.speakNative(nativeText, 'vi', rateForNative, pitchForNative, id)
      );
      if (played) return;
    }

    // 3. Browser speech fallback for local preview.
    return new Promise((resolve) => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const voices = window.speechSynthesis.getVoices();
        const vietnameseVoice = voices.find((voice) =>
          /^vi(?:[-_]|$)/i.test(voice.lang)
        ) || voices[0] || null;
        
        const speechText = (lang === 'hmn') ? this.hmongRpaToPhonetic(text) : text;
        const utterance = new SpeechSynthesisUtterance(speechText);
        if (vietnameseVoice) {
          utterance.voice = vietnameseVoice;
        }
        utterance.lang = vietnameseVoice?.lang || 'vi-VN';
        utterance.rate = (lang === 'hmn') ? 0.90 * rate : rate;
        utterance.pitch = (lang === 'hmn') ? 0.92 : 1.0;
        utterance.onend = () => resolve();
        utterance.onerror = () => resolve();
        window.speechSynthesis.speak(utterance);
      } else {
        resolve();
      }
    });
  }

    /**
   * Convert Hmong text to phonetic Vietnamese syllables for natural voice synthesis.
   * SMART CODE-SWITCHING: Preserves Vietnamese loan words, administrative terms, and acronyms
   * intact so they sound crystal clear, while converting Hmong words to natural phonetics.
   */
  hmongRpaToPhonetic(hmongText) {
    if (!hmongText) return '';
    const cleanText = hmongText.replace(/\[.*?\]:?/g, '');
    const words = cleanText.split(/\s+/);

    const VI_TONAL_CHARS = /[áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵđ]/i;

    const KNOWN_VI_WORDS = new Set([
      'công', 'an', 'xã', 'thẻ', 'căn', 'cước', 'ứng', 'dụng', 'biên', 'bản', 'sổ', 'hộ', 'khẩu',
      'pháp', 'luật', 'nhà', 'nước', 'nguyễn', 'huệ', 'quy', 'định', 'thông', 'tin', 'cá', 'nhân',
      'giấy', 'khai', 'sinh', 'tạm', 'trú', 'vắng', 'thường', 'vũ', 'khí', 'pháo', 'nổ', 'sạt', 'lở',
      'mạng', 'xe', 'đơn', 'thủ', 'tục', 'hợp', 'tác', 'phối', 'thay', 'thế', 'kiểm', 'tra', 'phụ',
      'trách', 'việc', 'bảo', 'đảm', 'toàn', 'dân'
    ]);

    const SPECIAL_EXPANSIONS = {
      'vneid': 'vê en ai đi',
      'cccd': 'căn cước công dân',
      'cmnd': 'chứng minh nhân dân',
      'chip': 'chíp'
    };

    const DIRECT_MVN_PHONETIC = {
      'nhox': 'nhò', 'zôngx': 'dôông', 'pêx': 'pê', 'xênhv': 'xệnh', 'pêz': 'pế', 'zos': 'dò',
      'cox': 'cọ', 'tsêr': 'trê', 'nênhs': 'nềnh', 'cev': 'cọ', 'faz': 'fá', 'uô': 'uô',
      'tsâuk': 'trau', 'tsuv': 'trũ', 'muôx': 'muô', 'cêr': 'cê', 'roob': 'rông', 'đêx': 'đế',
      'tuz': 'tú', 'khej': 'khẻ', 'hauv': 'hảu', 'xov': 'xố', 'tông': 'tông', 'ntơưr': 'đơư',
      'yug': 'dụ', 'mênhuôr': 'mên-nhuô', 'menhuôr': 'mên-nhuô', 'jêx': 'dế', 'jok': 'dọ',
      'muk': 'mù', 'tuôx': 'tuô', 'tshuaj': 'truả', 'yêx': 'yéng', 'têz': 'tế', 'zais': 'dài',
      'nyiaz': 'nhị', 'khangz': 'khòng', 'txoj': 'trỏi', 'cai': 'cai', 'qhia': 'khiả',
      'chav': 'trã', 'zis': 'dì', 'paz': 'pá'
    };

    const VOCAB_MAP = {
      "nyob": "nhó", "zoo": "dôông", "txiv": "chí", "ntxawm": "chầm", "nej": "nê", "peb": "pê",
      "yog": "yò", "tub": "tú", "ceev": "chế", "xwm": "sừ", "xam": "xạm", "tuaj": "tuả",
      "xyuas": "xuà", "tsev": "trẽ", "neeg": "nèng", "khiav": "khiả", "hauj": "hảu", "lwm": "lừm",
      "nom": "nom", "tswv": "trứ", "pej": "pê", "xeem": "xèng", "kwv": "cứ", "tij": "tỉ",
      "haiv": "hải", "ntawv": "đơư", "qhia": "khiả", "tus": "tu", "kheej": "khểnh", "phau": "phâu",
      "sau": "sao", "npe": "mpe", "ib": "íp", "ntus": "tù", "xov": "xố", "ntiv": "đí", "tes": "tè",
      "nias": "nià", "yees": "dèng", "duab": "đuá", "cai": "cai", "luam": "luàm", "txoj": "trỏi",
      "ua": "uô", "txhaum": "thầm", "phem": "phèm", "sab": "sáp", "nyiag": "nhị", "khoom": "khòng",
      "yeeb": "yéng", "tshuaj": "truả", "muag": "mụa", "quav": "quã", "phom": "phò", "kws": "cừ",
      "xuas": "suà", "muab": "muá", "rau": "rau", "hla": "hla", "ciam": "chiàm", "teb": "tè",
      "tsis": "trì", "raws": "rầu", "zais": "dài", "dag": "đạ", "ntxias": "trìa", "haus": "hàu",
      "cawv": "cầu", "tsav": "trá", "tsheb": "trép", "kaus": "cầu", "mom": "mom", "hlau": "lau",
      "koj": "cỏ", "zaum": "dâu", "ncaj": "trả", "saib": "sải", "koob": "công", "plaub": "pláu",
      "hau": "hâu", "kho": "kho", "kom": "com", "thiaj": "thiả", "xoo": "xông", "xis": "xì",
      "iav": "iả", "tshuab": "tshuá", "ntes": "đè", "hnub": "nú", "yug": "dụ", "puas": "puà",
      "nraim": "nại", "ces": "chè", "ntawm": "đầm", "qhov": "khố", "no": "no", "zos": "dò",
      "txawv": "trầu", "chaws": "chầu", "leev": "lế", "twg": "từ", "mus": "mù", "suav": "suá",
      "deb": "đè", "tsoom": "trông", "fwv": "phừ", "txwv": "trừ", "pub": "pú", "siv": "sĩ",
      "tua": "tuô", "tsiaj": "triả", "vim": "vị", "txaus": "trầu", "ntshai": "trải", "heev": "hế",
      "nqa": "cá", "nplua": "pluà", "tseem": "trèng", "tau": "tau", "qhuas": "khuà"
    };

    const TONE_MAP = {
      'a': { b: 'á', j: 'ả', m: 'à', d: 'à', v: 'ã', s: 'à', g: 'ạ', '': 'a' },
      'e': { b: 'é', j: 'ẻ', m: 'è', d: 'è', v: 'ẽ', s: 'è', g: 'ẹ', '': 'e' },
      'i': { b: 'í', j: 'ỉ', m: 'ì', d: 'ì', v: 'ĩ', s: 'ì', g: 'ị', '': 'i' },
      'o': { b: 'ó', j: 'ỏ', m: 'ò', d: 'ò', v: 'õ', s: 'ò', g: 'ọ', '': 'o' },
      'u': { b: 'ú', j: 'ủ', m: 'ù', d: 'ù', v: 'ũ', s: 'ù', g: 'ụ', '': 'u' },
      'ư': { b: 'ứ', j: 'ử', m: 'ừ', d: 'ừ', v: 'ữ', s: 'ừ', g: 'ự', '': 'ư' },
      'â': { b: 'ấ', j: 'ẩ', m: 'ầ', d: 'ầ', v: 'ẫ', s: 'ầ', g: 'ậ', '': 'â' },
      'ê': { b: 'ế', j: 'ể', m: 'ề', d: 'ề', v: 'ễ', s: 'ề', g: 'ệ', '': 'ê' },
      'ô': { b: 'ố', j: 'ổ', m: 'ồ', d: 'ồ', v: 'ỗ', s: 'ồ', g: 'ộ', '': 'ô' },
    };

    const phoneticWords = [];

    for (let rawWord of words) {
      if (!rawWord) continue;
      let punct = '';
      while (rawWord && /[,.!?;:]/.test(rawWord[rawWord.length - 1])) {
        punct = rawWord[rawWord.length - 1] + punct;
        rawWord = rawWord.slice(0, -1);
      }
      const clean = rawWord.toLowerCase();
      if (!clean) continue;

      // 1. Tech acronyms expansion
      if (SPECIAL_EXPANSIONS[clean]) {
        phoneticWords.push(SPECIAL_EXPANSIONS[clean] + punct);
        continue;
      }

      // 2. Pure Vietnamese words: PRESERVE EXACTLY
      if (KNOWN_VI_WORDS.has(clean) || VI_TONAL_CHARS.test(clean)) {
        phoneticWords.push(rawWord + punct);
        continue;
      }

      // 3. Direct MVN words
      if (DIRECT_MVN_PHONETIC[clean]) {
        phoneticWords.push(DIRECT_MVN_PHONETIC[clean] + punct);
        continue;
      }

      // 4. RPA Vocab Map
      if (VOCAB_MAP[clean]) {
        phoneticWords.push(VOCAB_MAP[clean] + punct);
        continue;
      }

      // 5. General RPA syllable transform
      const tones = ['b', 'j', 'm', 'd', 'v', 's', 'g'];
      const lastChar = clean[clean.length - 1];
      const hasTone = clean.length > 1 && tones.includes(lastChar);
      const tone = hasTone ? lastChar : '';
      let stem = hasTone ? clean.slice(0, -1) : clean;

      if (stem.startsWith("txh")) stem = "th" + stem.slice(3);
      else if (stem.startsWith("tx")) stem = "ch" + stem.slice(2);
      else if (stem.startsWith("tsh")) stem = "tr" + stem.slice(3);
      else if (stem.startsWith("ts")) stem = "tr" + stem.slice(2);
      else if (stem.startsWith("ny")) stem = "nh" + stem.slice(2);
      else if (stem.startsWith("hl")) stem = "l" + stem.slice(2);
      else if (stem.startsWith("hm")) stem = "m" + stem.slice(2);
      else if (stem.startsWith("hn")) stem = "n" + stem.slice(2);
      else if (stem.startsWith("qh")) stem = "kh" + stem.slice(2);
      else if (stem.startsWith("q")) stem = "c" + stem.slice(1);
      else if (stem.startsWith("x")) stem = "s" + stem.slice(1);
      else if (stem.startsWith("z")) stem = "d" + stem.slice(1);
      else if (stem.startsWith("c")) stem = "ch" + stem.slice(1);

      stem = stem.replace(/aw/g, "âu").replace(/oo/g, "ông").replace(/ee/g, "êng").replace(/w/g, "ư");

      if (tone) {
        for (let i = stem.length - 1; i >= 0; i--) {
          const ch = stem[i];
          if (TONE_MAP[ch]) {
            const tonedChar = TONE_MAP[ch][tone] || ch;
            stem = stem.slice(0, i) + tonedChar + stem.slice(i + 1);
            break;
          }
        }
      }

      phoneticWords.push(stem + punct);
    }

    return phoneticWords.join(' ');
  }

  /**
   * Play a local audio file (from bundled assets)
   */
  playLocalAudio(url, playbackRate = 1.0) {
    return new Promise((resolve) => {
      try {
        const audio = new Audio(url);
        audio.playbackRate = playbackRate;
        audio.onended = () => resolve();
        audio.onerror = (e) => {
          console.warn('[TTS] Local audio error:', url, e);
          resolve();
        };
        audio.play().catch((e) => {
          console.warn('[TTS] Auto-play prevented:', e);
          resolve();
        });
      } catch (err) {
        resolve();
      }
    });
  }

}

export const translatorService = new TranslatorService();
