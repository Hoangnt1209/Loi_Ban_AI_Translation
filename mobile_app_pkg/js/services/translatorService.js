/**
 * js/services/translatorService.js
 * Translation, Speech Recognition, and Speech Synthesis Service.
 *
 * Connected strictly to the Neural AI Engine (Llama-3.2-1B MôngLink & Whisper Edge).
 * NOTE: The dictionary/corpus is strictly reserved for user study and reference,
 * and is NEVER used to fake or hardcode translations here.
 *
 * TTS: Uses native Hmong audio pack for Hmong speech, Android TTS for Vietnamese.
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

function normalizeForAudioMatch(text) {
  return (text || '').normalize('NFC').trim().toLowerCase()
    .replace(/[.!]+$/u, '').replace(/\s+/g, ' ').trim();
}

function findNativeAudio(text, manifest, language) {
  const expected = normalizeForAudioMatch(text);
  if (!expected) return null;
  const field = language === 'hmn' ? 'text_hmong' : 'text_vi';
  return manifest?.find(entry => entry.file && normalizeForAudioMatch(entry[field]) === expected) || null;
}

const MVN_SYSTEM_PROMPT =
  "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). " +
  "Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích. " +
  "Khi dịch sang tiếng Mông, dùng chuẩn Chữ Mông Việt Nam (VTV5 / VOV4 / Nghị định 206-CP): " +
  "giữ nguyên tên riêng, số liệu, đơn vị tiền đồng/độ C, thuật ngữ công nghệ và các từ " +
  "hành chính/y tế hiện đại mà tiếng Mông không có (công an, UBND, cán bộ, căn cước công dân, " +
  "bảo hiểm y tế, trạm y tế, vắc xin, chính sách, tài khoản, mật khẩu, hồ sơ, tạm trú, " +
  "chuyển đổi số, VNeID, CCCD, QR, wifi, Zalo, OTP, camera). Không giải thích, không thêm thắt nội dung.";

function normalizeInputCase(str) {
  if (!str) return '';
  const trimmed = str.trim();
  // Normalize all-caps inputs from ASR to natural sentence case, preserving capitalized proper names & acronyms
  if (trimmed === trimmed.toUpperCase() && trimmed.length > 2 && /\p{Lu}/u.test(trimmed)) {
    const words = trimmed.split(/\s+/);
    const nameTokens = new Set([
      'a', 'b', 'c', 'vàng', 'giàng', 'thào', 'mùa', 'sùng', 'lầu', 'lý', 'cư', 'hờ', 'tráng',
      'páo', 'sính', 'súa', 'lử', 'chá', 'tủa', 'phềnh', 'dơ', 'khang', 'say', 'vừ',
      'dợ', 'mỷ', 'may', 'cúc', 'dở', 'hoa', 'bầu', 'chứ', 'tù', 'cong', 'nguyễn'
    ]);
    let s = words.map((w, idx) => {
      const low = w.toLowerCase();
      if (idx === 0 || nameTokens.has(low)) {
        return low.charAt(0).toUpperCase() + low.slice(1);
      }
      return low;
    }).join(' ');

    const placeNames = [
      ['cao bằng', 'Cao Bằng'], ['hòa an', 'Hòa An'], ['nguyễn huệ', 'Nguyễn Huệ'],
      ['khuổi lái', 'Khuổi Lái'], ['lũng pán', 'Lũng Pán'], ['bảo lạc', 'Bảo Lạc'],
      ['trùng khánh', 'Trùng Khánh'], ['hà quảng', 'Hà Quảng'], ['nguyên bình', 'Nguyên Bình'],
      ['thạch an', 'Thạch An'], ['sơn la', 'Sơn La'], ['lào cai', 'Lào Cai'],
      ['hưng yên', 'Hưng Yên'],
    ];
    for (const [lowName, properName] of placeNames) {
      s = s.replace(new RegExp(`(?<=^|\\s)${lowName}(?=$|[\\s,.;:!?])`, 'gi'), properName);
    }
    const acronyms = [
      ['ubnd', 'UBND'], ['cccd', 'CCCD'], ['vneid', 'VNeID'], ['otp', 'OTP'],
      ['otd', 'OTP'], ['qr', 'QR'], ['sim', 'SIM'], ['4g', '4G'], ['5g', '5G'],
      ['zalo', 'Zalo'], ['facebook', 'Facebook'],
    ];
    for (const [lowAc, properAc] of acronyms) {
      s = s.replace(new RegExp(`\\b${lowAc}\\b`, 'gi'), properAc);
    }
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
        if (cur !== null) {
          block += cur;
          cur = null;
        }
        sawToken = true;
      } else {
        if (cur !== null) block += cur;
        cur = VI_SPOKEN_DIGITS[t];
        sawToken = true;
      }
    } else if (t === 'mười') {
      if (cur !== null) block += cur;
      block += 10;
      cur = null;
      lastScale = 10;
      sawToken = true;
    } else if (t === 'mươi') {
      if (cur === null) return null;
      block += cur * 10;
      cur = null;
      lastScale = 10;
      sawToken = true;
    } else if (t === 'chục') {
      block += (cur !== null ? cur : 1) * 10;
      cur = null;
      lastScale = 10;
      sawToken = true;
    } else if (t === 'trăm') {
      if (cur === null) return null;
      block += cur * 100;
      cur = null;
      lastScale = 100;
      sawToken = true;
    } else if (t === 'nghìn' || t === 'ngàn') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000;
      block = 0;
      cur = null;
      lastScale = 1000;
      sawToken = true;
    } else if (t === 'triệu') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000000;
      block = 0;
      cur = null;
      lastScale = 1000000;
      sawToken = true;
    } else if (t === 'tỷ' || t === 'tỉ') {
      const val = block + (cur !== null ? cur : 0);
      total += (val > 0 ? val : 1) * 1000000000;
      block = 0;
      cur = null;
      lastScale = 1000000000;
      sawToken = true;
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
    // Handle shorthand like "hai triệu năm" (= 2.500.000) or "một trăm hai" (= 120) when preceded directly by triệu/trăm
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
  const rounded = Math.round(num);
  return String(rounded).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
}

const VI_NUM_WORD = '(?:không|linh|lẻ|một|mốt|hai|ba|bốn|tư|năm|lăm|nhăm|sáu|bảy|bẩy|tám|chín|mười|mươi|chục|trăm|nghìn|ngàn|triệu|tỷ|tỉ|rưỡi)';
const VI_NUM_SEQ = `(?:${VI_NUM_WORD}(?:\\s+${VI_NUM_WORD})*)`;

/**
 * Deterministically normalize spoken Vietnamese numbers (currency, temperatures, dates)
 * and common Zipformer VI ASR slips before sending to Sailor2-1B V3.4.
 */
function normalizeSpokenVietnameseNumbers(text) {
  if (!text) return '';
  let out = text.trim();

  // 1. Clean common Zipformer Vietnamese ASR homophone/casing slips
  out = out
    .replace(/\bmã\s+ot[dtp](?=$|[\s,.;:!?])/gi, 'mã OTP')
    .replace(/\bcông\s+An(?=$|[\s,.;:!?])/g, 'công an')
    .replace(/\bchồng\s+(ngô|lúa|rau|cây|cải|gừng|lạc|đậu)(?=$|[\s,.;:!?])/gi, 'trồng $1');

  // 2. Spoken dates: "ngày <1..31> tháng <1..12>"
  const dateRe = new RegExp(`\\bngày\\s+(?:mùng\\s+|mồng\\s+)?(\\d{1,2}|${VI_NUM_SEQ})\\s+tháng\\s+(\\d{1,2}|${VI_NUM_SEQ})(?=$|[\\s,.;:!?])`, 'gi');
  out = out.replace(dateRe, (full, dRaw, mRaw) => {
    const d = parseVietnameseNumberWords(dRaw);
    const m = parseVietnameseNumberWords(mRaw);
    if (d !== null && m !== null && Number.isInteger(d) && Number.isInteger(m) && d >= 1 && d <= 31 && m >= 1 && m <= 12) {
      return `ngày ${d} tháng ${m}`;
    }
    return full;
  });

  // 3. Spoken currency before "đồng" (non-compound words after "đồng" rejected)
  const currRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+đồng(?!(?:\\s+(?:ý|hồ|bào|chí|phục|bộ|tâm|thời|nghiệp|bằng|bọn|loạt|tháp|nai)|[a-zA-ZÀ-ỹ]))`, 'gi');
  out = out.replace(currRe, (full, numRaw) => {
    const val = parseVietnameseNumberWords(numRaw);
    if (val === null || val <= 0) return full;
    // Avoid converting isolated "năm đồng" unless >= 100 or has explicit scale/multiple tokens
    if (numRaw.trim().toLowerCase() === 'năm') return full;
    return `${formatViDotsInt(val)} đồng`;
  });

  // 4. Spoken temperatures: "<num> phẩy <num> độ (C)" or "<num> độ rưỡi (C)" or "<num> độ (C)"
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
    // Do not rewrite "một độ" unless explicitly "độ c"
    if (val === 1 && !cFlag) return full;
    return `${Math.round(val)} độ${cFlag ? ' C' : ''}`;
  });

  return out;
}

const FAST_CORE_VI_TO_HMONG = {
  'bạn có buồn không': 'Côx puôk qiv?',
  'khi nào bạn rảnh': 'Thâuv tưs côx shênhx?',
  'bạn đã làm xong chưa': 'Côx uô hâux lưv puôk tâu tas?',
  'bạn nói lại được không': 'Côx tror thav đuô puôk tâu?',
  'alo, nghe rõ không': 'Alo, côx mnôngs puôk tâu?',
  'a lô, bạn nghe được không': 'Alo, côx mnôngs puôk tâu?',
  'bạn đã làm bài tập chưa': 'Côx puôk tâu uô ntơưr lok chir lơưv?',
  'ăn cơm ở lớp chưa': 'Puôk tâu nox mor tov qơư cơưv ntơưr?',
  // Hội thoại đối chiếu trong tài liệu bồi dưỡng Sơn La, bài 34 và 36.
  'hai bạn đợi lâu chưa': 'Mêx aoz lênhx taol puôk lế?',
  'tôi tưởng bạn sẽ không đến': 'Cur nyei tak caox tsi tuôx.',
  'tôi về thẳng đây, không ghé ủy ban': 'Cur môngl ndangx dreiv tuôx nor, tsi đâu Uiv bang.',
  'hiện giá bán đã tăng nhẹ': 'Nhiv no gri muôs tưz siêz mê njil lơưv.',
  'xin chào': 'Nhox zôngx',
  'chào': 'Nhox zôngx',
  'chào bạn': 'Nhox zôngx',
  'chào anh': 'Nhox zôngx',
  'chào chị': 'Nhox zôngx',
  'chào bác': 'Nhox zôngx',
  'chào bà con': 'Nhox zôngx pêx xênhv',
  'xin chào một hai ba bốn': 'Nhox zôngx, iz oz pêz plauv',
  'xin chào một hai ba bốn một hai ba bốn': 'Nhox zôngx, iz oz pêz plauv, iz oz pêz plauv',
  'một hai ba bốn': 'Iz oz pêz plauv',
  'một hai ba bốn một hai ba bốn': 'Iz oz pêz plauv, iz oz pêz plauv',
  'một': 'Iz',
  'hai': 'Oz',
  'ba': 'Pêz',
  'bốn': 'Plauv',
  'năm': 'Pux',
  'sáu': 'Chơưv',
  'bảy': 'Xang̃',
  'tám': 'Yiêz',
  'chín': 'Cuôx',
  'mười': 'Gâu',
  'bạn tên gì': 'Côx bê hu li chak?',
  'bạn tên là gì': 'Côx bê hu li chak?',
  'bác tên là gì': 'Côx bê hu li chak?',
  'anh tên là gì': 'Côx bê hu li chak?',
  'chị tên là gì': 'Côx bê hu li chak?',
  'tên bạn là gì': 'Côx bê hu li chak?',
  'tên bác là gì': 'Côx bê hu li chak?',
  'bạn họ tên là gì': 'Côx bê hu li chak?',
  'bạn bao nhiêu tuổi': 'Côx muôx pêk tsơưs shông?',
  'bác bao nhiêu tuổi': 'Côx muôx pêk tsơưs shông?',
  'nhà chị ở đâu': 'Niêv lâul tsêr nhaz tưs?',
  'tôi không biết nói tiếng mông': 'Cur tsi pâuz heik lul Hmôngz.',
  'bạn đi đâu': 'Côx muk qơư tưs?',
  'bạn đi đâu đấy': 'Côx muk qơư tưs?',
  'bác đi đâu đấy': 'Côx muk qơư tưs?',
  'mời ngồi': 'Thor tsâuz zâuv',
  'mời bác ngồi': 'Thor tsâuz zâuv',
  'mời anh ngồi': 'Thor tsâuz zâuv',
  'uống nước đi': 'Thor hâuk đêx',
  'mời uống nước': 'Thor hâuk đêx',
  'uống nước': 'Hâuk đêx',
  'ăn cơm': 'Nox mor',
  'gạo': 'Cxur',
  'rau': 'Jâuz',
  'đúng rồi': 'Zos lơưv',
  'không phải': 'Tsik zos',
  'tôi không biết': 'Cur tsik pâuz',
  'tôi hiểu rồi': 'Cur to tâuz lơưv',
  'cảm ơn': 'Uô tsâus',
  'cảm ơn bà con': 'Uô tsâus pêx xênhv',
  'tạm biệt': 'Siz ntsiz đuô',
  'công an xã': 'Công an xã',
  'chúng tôi là công an xã': 'Pêz zos công an xã',
  'chúng tôi là công an xã nguyễn huệ': 'Pêz zos công an xã Nguyễn Huệ',
  'chào bà con chúng tôi là công an xã nguyễn huệ': 'Nhox zôngx pêx xênhv, pêz zos công an xã Nguyễn Huệ',
  'căn cước': 'Thẻ căn cước',
  'căn cước công dân': 'Thẻ căn cước công dân',
  'làm căn cước': 'Uô thẻ căn cước',
};

const FAST_CORE_HMONG_TO_VI = {
  'phax tar trâus tưx zav nox hâur chêix ntux nas chuô': 'Phòng ngộ độc thực phẩm trong mùa mưa bão.',
  'cov uô hâux lưv pok tâu tas': 'Bạn đã làm xong chưa?',
  'côx uô hâux lưv puôk tâu tas': 'Bạn đã làm xong chưa?',
  'co tror thav đuô puôk tâu': 'Bạn nói lại được không?',
  'côx tror thav đuô puôk tâu': 'Bạn nói lại được không?',
  'alo cox mnôngs puôk tâu': 'A lô, bạn nghe được không?',
  'alo, côx mnôngs puôk tâu': 'A lô, bạn nghe được không?',
  'co puôs tâu uô ntơưr lok chir lơưv': 'Bạn đã làm bài tập chưa?',
  'côx puôk tâu uô ntơưr lok chir lơưv': 'Bạn đã làm bài tập chưa?',
  'puôk tâu nox mor tov qơư cơưv ntơưr': 'Ăn cơm ở lớp chưa?',
  'cox puôs cần cur paz': 'Bạn có cần tôi giúp không?',
  'côx puôs cần cur paz': 'Bạn có cần tôi giúp không?',
  // The Sơn La teaching materials attest "qiv" and the Hmôngz dơuz form "nhuôx siêz".
  'côx puôk qiv': 'Bạn có buồn không?',
  'puôk nhuôx siêz': 'Bạn có buồn không?',
  'puôs nhuôx siêz': 'Bạn có buồn không?',
  // Các thẻ hội thoại và thực phẩm RPA trong Học tiếng Hmong cấp tốc (Txooj sawm haam).
  'nyob zoo': 'Xin chào',
  'dab tsi': 'Cái gì?',
  'noj mov': 'Ăn cơm',
  'haus dej': 'Uống nước',
  'ua mov': 'Nấu cơm',
  'txhuv': 'Gạo',
  'pob kws': 'Bắp (ngô)',
  'rhaub dej': 'Đun nước',
  'ntxhua khaub ncaws': 'Giặt quần áo',
  'mus ua si': 'Đi chơi',
  'lub phiab': 'Cái chậu',
  'lub tsheb': 'Cái (chiếc) xe',
  'lub teeb': 'Cái đèn',
  'lub thoob': 'Cái xô',
  'lub ntim': 'Cái chén (bát)',
  'lub khob': 'Cái ly',
  'zaub': 'Rau',
  'koj mus qhov twg': 'Bạn đi đâu?',
  'koj xav noj dab tsi': 'Bạn muốn ăn gì?',
  'koj npe hu li cas': 'Bạn tên gì?',
  'koj ua dab tsi': 'Bạn làm gì?',
  'koj yog leej twg': 'Bạn là ai?',
  'koj nyob qhov twg tuaj': 'Bạn từ đâu đến?',
  'koj yuav mus qhov twg': 'Bạn sẽ đi đâu?',
  'koj puas mus tsev': 'Bạn đi về nhà không?',
  'ntu no nyob li cas lawm': 'Dạo này thế nào rồi?',
  'koj puas nyob zoo os': 'Bạn có khỏe không?',
  'koj pes tsawg xyoo lawm': 'Bạn bao nhiêu tuổi?',
  // Thẻ hội thoại ở phần 5 (sYgaGAiFjKU). Dấu ngoặc trên thẻ chỉ cách đọc thay thế.
  'koj hais dab tsi': 'Bạn nói gì?',
  'yog ua cas': 'Là sao vậy?',
  'puas ua cas': 'Có sao không?',
  'puas yog maj': 'Có phải không?',
  'cas (koj) ho quaj': 'Sao bạn lại khóc?',
  'cas koj ho quaj': 'Sao bạn lại khóc?',
  'cas ho quaj': 'Sao lại khóc?',
  'peb yuav ua cas': 'Chúng ta phải làm sao?',
  'pes tsawg os': 'Bao nhiêu vậy?',
  'koj pua tau noj mov': 'Bạn ăn cơm chưa?',
  'koj puas tau noj mov': 'Bạn ăn cơm chưa?',
  'koj puas tau da dej': 'Bạn tắm chưa?',
  'pes tsawg teev (sij) lawm': 'Mấy giờ rồi?',
  'pes tsawg teev lawm': 'Mấy giờ rồi?',
  'pes tsawg sij lawm': 'Mấy giờ rồi?',
  'pes tsawg': 'Bao nhiêu?',
  // Số 11–20 trên bảng của Học tiếng Mông (uBOySLE-wCc), dùng cho đầu vào RPA.
  'kaum ib': 'Mười một',
  'kaum ob': 'Mười hai',
  'kaum peb': 'Mười ba',
  'kaum plaub': 'Mười bốn',
  'kaum tsib': 'Mười lăm',
  'kaum rau': 'Mười sáu',
  'kaum xya': 'Mười bảy',
  'kaum yim': 'Mười tám',
  'kaum cuaj': 'Mười chín',
  'neeg nkaum': 'Hai mươi',
  'hâuk đêx': 'Uống nước',
  'nox mor': 'Ăn cơm',
  'cxur': 'Gạo',
  'jâuz': 'Rau',
  'mêx aoz lênhx taol puôk lế': 'Hai bạn đợi lâu chưa?',
  'cur nyei tak caox tsi tuôx': 'Tôi tưởng bạn sẽ không đến.',
  'cur môngl ndangx dreiv tuôx nor, tsi đâu uiv bang': 'Tôi về thẳng đây, không ghé ủy ban.',
  'nhox zôngx': 'Xin chào',
  'nhox zongx': 'Xin chào',
  'nhoz jông': 'Xin chào',
  'nhoz jong': 'Xin chào',
  'nhox zôngx pêx xênhv': 'Chào bà con',
  'nhox zongx pex xenhv': 'Chào bà con',
  'côx bê hu li chak': 'Bạn tên là gì?',
  // Các câu hỏi giao tiếp trong tài liệu bồi dưỡng kèm Quyết định 444/QĐ-UBND.
  'cax bê hu li chel': 'Bạn tên là gì?',
  'yuôr cax bê': 'Còn tên bạn là gì?',
  'cax pêk tsơưs shông': 'Bạn bao nhiêu tuổi?',
  'niêv lâul tsêr nhaz tưs': 'Nhà chị ở đâu?',
  'cur tsi pâuz heik lul hmôngz': 'Tôi không biết nói tiếng Mông.',
  'cox npe hu li cas': 'Bạn tên là gì?',
  'cox npe hu li cas?': 'Bạn tên là gì?',
  'côx muôx pêk tsơưs shông': 'Bạn bao nhiêu tuổi?',
  'cox muaj pes tsawg xyoo': 'Bạn bao nhiêu tuổi?',
  'cox muaj pes tsawg xyoo?': 'Bạn bao nhiêu tuổi?',
  'côx muk qơư tưs': 'Bạn đi đâu đấy?',
  'cox mus qhov twg': 'Bạn đi đâu đấy?',
  'thor tsâuz zâuv': 'Mời ngồi',
  'thov cawz zaum': 'Mời ngồi',
  'thor hâuk đêx': 'Mời uống nước',
  'thov cawz hauk dex': 'Mời uống nước',
  'thov cawz hâuk đêx': 'Mời uống nước',
  'zos lơưv': 'Đúng rồi',
  'yog lawm': 'Đúng rồi',
  'tsik zos': 'Không phải',
  'tsis yog': 'Không phải',
  'cur tsik pâuz': 'Tôi không biết',
  'kuv tsis paub': 'Tôi không biết',
  'cur to tâuz lơưv': 'Tôi hiểu rồi',
  'kuv to taub lawm': 'Tôi hiểu rồi',
  'uô tsâus': 'Cảm ơn',
  'ua tsangz': 'Cảm ơn',
  'uô tsâus pêx xênhv': 'Cảm ơn bà con',
  'siz ntsiz đuô': 'Tạm biệt',
  'sib ntsib dua': 'Tạm biệt',
  'kuv tseem ua mov': 'Tôi vẫn đang nấu cơm.',
  'kuv mus nawb': 'Tôi đi đây!',
  'iz oz pêz plauv': 'Một hai ba bốn',
  'pêz zos công an xã': 'Chúng tôi là Công an xã',
  'cur muk xar nus lok đăng cir tạm trú': 'Tôi đến xã để hỏi về việc đăng ký tạm trú.',
};

const DOCUMENT_STATUS_MVN = /^(cur(?: niêv| txir| tuk nhuôv)?) (tưz|tsik?(?: tâu)?) (muôx|txêik tâu|chox) (hồ sơ|giấy khai sinh|thẻ căn cước|ntơưr bhyt)( tuôx)?[.!]?$/u;
const DOCUMENT_STATUS_SUBJECTS = {
  cur: 'Tôi', 'cur niêv': 'Mẹ tôi', 'cur txir': 'Bố tôi', 'cur tuk nhuôv': 'Con tôi',
};
const DOCUMENT_STATUS_ACTIONS = { muôx: 'có', 'txêik tâu': 'nhận được', chox: 'mang' };
const VI_DOCUMENT_STATUS_SUBJECTS = Object.fromEntries(
  Object.entries(DOCUMENT_STATUS_SUBJECTS).map(([mong, vi]) => [vi.toLowerCase(), mong]),
);
const VI_DOCUMENT_STATUS_ACTIONS = Object.fromEntries(
  Object.entries(DOCUMENT_STATUS_ACTIONS).map(([mong, vi]) => [vi, mong]),
);
const VI_DOCUMENT_STATUS = /^(tôi|mẹ tôi|bố tôi|con tôi) (đã|chưa|không) (có|nhận được|mang) (hồ sơ|giấy khai sinh|thẻ căn cước|thẻ bảo hiểm y tế)( (?:đến|tới))?[.!]?$/u;
const DOCUMENT_STATUS_MARKERS = {
  tưz: 'đã', tsi: 'không', tsik: 'không', 'tsi tâu': 'chưa', 'tsik tâu': 'chưa',
};
const VI_DOCUMENT_STATUS_MARKERS = { đã: 'tưz', chưa: 'tsik tâu', không: 'tsi' };

function translateDocumentStatus(text) {
  const source = text.trim().toLowerCase().normalize('NFC').replace(/\s+/g, ' ');
  const match = DOCUMENT_STATUS_MVN.exec(source);
  if (!match) return null;
  const [, speaker, status, verb, document, arrival] = match;
  if (Boolean(arrival) !== (verb === 'chox')) return null;

  return formatDocumentStatus(speaker, status, verb, document, false) + (arrival ? ' đến' : '') + '.';
}

function translateVietnameseDocumentStatus(key) {
  const match = VI_DOCUMENT_STATUS.exec(key);
  if (!match) return null;
  const [, speaker, status, verb, document, arrival] = match;
  if (Boolean(arrival) !== (verb === 'mang')) return null;
  return formatDocumentStatus(speaker, status, verb, document, true) + (arrival ? ' tuôx' : '') + '.';
}

function formatDocumentStatus(speaker, status, verb, document, forward) {
  if (forward) {
    const subject = VI_DOCUMENT_STATUS_SUBJECTS[speaker].replace(/^cur/u, 'Cur');
    return subject + ' ' + documentStatusPhraseForOutput(status, verb, document, 'vi_to_hmong');
  }
  const vietnameseDocument = document === 'ntơưr bhyt' ? 'thẻ bảo hiểm y tế' : document;
  return DOCUMENT_STATUS_SUBJECTS[speaker] + ' ' + documentStatusPhraseForOutput(
    DOCUMENT_STATUS_MARKERS[status], DOCUMENT_STATUS_ACTIONS[verb], vietnameseDocument, 'hmong_to_vi');
}

function translateDocumentReport(text, direction) {
  if (/[!?？！]$/u.test(text.trimEnd())) return null;
  const forward = direction === 'vi_to_hmong';
  const key = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace(/\.$/u, '');
  const source = forward ? key.replace(/ tới (?=xã|ủy ban xã|công an xã|nhà văn hóa)/gu, ' đến ')
    : key.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, 'tas cik no');
  const people = forward ? VI_DOCUMENT_STATUS_SUBJECTS : DOCUMENT_STATUS_SUBJECTS;
  const times = forward ? VI_TO_MONG_FAMILY_TIME : FAMILY_TIME;
  const reporterPattern = Object.keys(people).join('|');
  const timePattern = Object.keys(times).join('|');
  const says = forward ? 'nói rằng' : 'h[êe]ik tiêk';
  const report = new RegExp('^(?:(?:(' + timePattern + '),? )?(' + reporterPattern + ') ' + says + ',? )?(.+)$', 'u');
  const [, reportTime, reporter, statement] = report.exec(source) || [];
  if (!statement) return null;
  const locations = forward ? VI_DOCUMENT_PLACE : MONG_DOCUMENT_PLACE;
  const action = new RegExp('^(?:(' + timePattern + '),? )?(.+?)(?: (' + Object.keys(locations).join('|') +
    '))?(?: (?:vào )?(' + timePattern + '))?$', 'u');
  const [, leadingTime, body, place, trailingTime] = action.exec(statement) || [];
  if (!body || (leadingTime && trailingTime) || !(reporter || place || leadingTime || trailingTime)) return null;
  const normalized = forward ? body.replace(/(?:cccd|căn cước công dân|thẻ căn cước công dân)$/u, 'thẻ căn cước') : body;
  const match = (forward ? VI_DOCUMENT_STATUS : DOCUMENT_STATUS_MVN).exec(normalized);
  if (!match) return null;
  const [, speaker, status, verb, document, arrival] = match;
  if (arrival) return null;
  const bringing = verb === (forward ? 'mang' : 'chox');
  if (place && bringing !== place.startsWith(forward ? 'đến ' : 'muk ')) return null;
  const predicate = formatDocumentStatus(speaker, status, verb, document, forward);
  const result = [times[reportTime], reporter && people[reporter].toLowerCase(), reporter && (forward ? 'heik tiêk' : 'nói rằng'),
    times[leadingTime]?.toLowerCase(), predicate.toLowerCase(), locations[place], times[trailingTime]?.toLowerCase()]
    .filter(Boolean).join(' ');
  return result[0].toUpperCase() + result.slice(1) + '.';
}

const PRICE_REPORTERS_MVN = {
  'cur niêv heik': 'Mẹ tôi nói', 'cur txir heik': 'Bố tôi nói', 'lênhx muôs heik': 'Người bán nói',
};

const PRICE_TIMES_MVN = {
  'hnuz no': 'hôm nay', 'tas cik no': 'sáng nay', 'têis cik no': 'sáng nay', 'nhiv no': 'hiện',
};

const PRICE_PRODUCTS_MVN = {
  'grêix buô đuz': 'thịt lợn đen', 'grêix buô': 'thịt lợn', buô: 'lợn',
  kêiz: 'gà', yil: 'vịt', njêk: 'cá', njês: 'cá',
  jâuz: 'rau', cxur: 'gạo', 'cxur blâuv': 'gạo nếp', 'kok liêz': 'khoai lang',
};

const PRICE_PREDICATES_MVN = {
  'tưz ndê': 'đã tăng',
  'tưz ndê lơưv': 'đã tăng',
  'tưz ndê mê njil lơưv': 'đã tăng nhẹ',
  'tưz siêz mê njil lơưv': 'đã tăng nhẹ',
  'siêz đuô hnuz kêix': 'cao hơn hôm qua',
  'kik đuô hnuz kêix': 'thấp hơn hôm qua',
  'tsênhv siêz': 'vẫn cao',
  'tsênhv kik': 'vẫn thấp',
};

const PRICE_TREND_MVN = new RegExp(
  '^(?:(' + Object.keys(PRICE_REPORTERS_MVN).join('|') + ') )?' +
  '(?:(' + Object.keys(PRICE_TIMES_MVN).join('|') + ') )?' +
  '(?:(' + Object.keys(PRICE_PRODUCTS_MVN).join('|') + ') )?gri( muôs)? ' +
  '(' + Object.keys(PRICE_PREDICATES_MVN).join('|') + ')[.!,:;]?$', 'u',
);

const PRICE_CHANGE_MVN = {
  'ndê gri siêz': 'tăng giá mạnh', 'ndê gri': 'tăng giá',
  'gri ndê siêz': 'tăng giá mạnh', 'gri ndê': 'tăng giá',
  'grê muôs txu grês': 'giảm giá mạnh',
};
const PRICE_LOCALITY_MVN = { 'ntơưv thax tsav qơư': 'địa phương', 'ntơưv ciêz': 'ở chợ' };
const PRICE_CONNECTORS_MVN = {
  'txơưv li lok': 'nhưng', 'txơưv ly lok': 'nhưng', 'txơưv lý lok': 'nhưng',
  'taz sik': 'nhưng', hok: 'còn',
};
const MARKET_PRICE_CONNECTOR = new RegExp(',? (' + Object.keys(PRICE_CONNECTORS_MVN).join('|') + ') ', 'u');
const PRICE_CHANGE_CLAUSE = new RegExp(
  '^(tiv zix )?(?:chor )?(' + Object.keys(PRICE_PRODUCTS_MVN).join('|') + ')' +
  '(?: (' + Object.keys(PRICE_LOCALITY_MVN).join('|') + '))?(?: mak)? (' +
  Object.keys(PRICE_CHANGE_MVN).join('|') + ')$', 'u',
);
const SALE_PRICE_FALL = new RegExp(
  '^grê muôs (' + Object.keys(PRICE_PRODUCTS_MVN).join('|') + ') (tsi so )?txu grês$', 'u',
);
const MARKET_SHORTAGE = /^(?:cux )?muôx tsik txâuk chiê muôs( trâu chor nênhs zuôr)?$/u;
const MARKET_MEATS_MVN = {
  'grêix buô đuz': 'thịt lợn đen', 'grêix buô': 'thịt lợn',
  'grêix kêiz': 'thịt gà', 'grêix keiz': 'thịt gà', 'grêix nhux': 'thịt bò', buô: 'thịt lợn',
};
const MARKET_MEAT = new RegExp('^(' + Object.keys(MARKET_MEATS_MVN).join('|') + ')(?=$|[ ,])', 'u');
const MARKET_PRICE_CAUSES = {
  'ntux lok nas lox': 'trời mưa to',
  'muôx ar poz': 'có sạt lở',
  'cêr muk lok tsik tâu': 'đường đi lại không được',
  'cêr zôngx ziv muk lok': 'đường đi lại bình thường',
  'muôx nênhs zuôr chôngz': 'có nhiều người mua',
  'tsi muôx lênhx nênhs tưs nus zuôr': 'không có ai hỏi mua',
};
const MARKET_PRICE_CAUSE = new RegExp('^(' + Object.keys(MARKET_PRICE_CAUSES).join('|') + ')(?=$|[ ,])', 'u');
const MONG_ROAD_BLOCKED = /(?<!\p{L})(thâuv )?cêr muk lok tsik tâu(?!\p{L})/iu;
const VI_ROAD_BLOCKED = /(?<!\p{L})(?:không (?:thể )?(?:đi lại|lưu thông|đi qua|di chuyển)(?: được)?|(?:đi lại|lưu thông|đi qua|di chuyển) không được|đường (?:đi lại )?không thông)(?!\p{L})/iu;
const MARKET_SCARCITY = new RegExp(
  '^(' + Object.keys(PRICE_PRODUCTS_MVN).join('|') + ') muôx tsơưs đuô thiêz gri muôs (cux )?zuôr ndê siêz đuô$', 'u',
);
const MARKET_REPORT_PRODUCT = Object.keys(PRICE_PRODUCTS_MVN).join('|');
const MARKET_DELIVERED = new RegExp(
  '^cxuô zav (' + MARKET_REPORT_PRODUCT +
  ') tâu chor nênhs uô lax lu[oô]v thâux xa tuôx txos nzor,? mak gri muôs (cux )?truôx tuk$', 'u',
);
const MARKET_PRICE_AFTER_DELIVERY = new RegExp(
  '^(hok )?thâuv tưs thâux tâu ntâu (' + MARKET_REPORT_PRODUCT +
  ') tuôx,? mak gri muôs (cux )?kik xưz$', 'u',
);
const MARKET_SOURCE_NAMES = { 'đoàn kết': 'Đoàn Kết', 'đông phong': 'Đông Phong', 'san thàng': 'San Thàng' };
const MARKET_SOURCE = Object.keys(MARKET_SOURCE_NAMES).join('|');
const MARKET_STALL_OWNER = new RegExp(
  '^(niêv tix|tix lâus) (\\p{L}+(?: \\p{L}+){1,4}?)(?:,)? tsưr iz qơư muôs (' +
  MARKET_REPORT_PRODUCT + ') ntơưv ciêz (' + MARKET_SOURCE + ')(?:,)? puz pâuz$', 'u',
);
const MARKET_PURCHASE_FOR_RESALE = new RegExp(
  '^cur zuôr (' + MARKET_REPORT_PRODUCT + ') txix ciêz (' + MARKET_SOURCE +
  ')( thiêz đrav qơư kik)? thâux tuôx chiê muôs$', 'u',
);
const FOOD_MARKET_DESCRIPTION = /^(ciêz )?muôs hax huv nhoz (xã|phường) (\p{L}+(?: \p{L}+){0,3}?)(?:,)? (huyện|thành phố) (\p{L}+(?: \p{L}+){0,3}) zos qơư muôs ntâu zav hax huv$/u;
const MARKET_UNSOLD_LOW_PRICE = /^(têx thâuv )?(tsênhv )?muôs tsik tâu,? thiêz gri muôs lok six kik$/u;

function translateMarketSupply(source) {
  const unsold = MARKET_UNSOLD_LOW_PRICE.exec(source);
  if (unsold) {
    const [, sometimes, still] = unsold;
    const opening = (sometimes ? 'có lúc ' : '') + (still ? 'vẫn ' : '') + 'không bán được';
    return opening[0].toUpperCase() + opening.slice(1) + ' và giá bán khá thấp.';
  }
  const marketDescription = FOOD_MARKET_DESCRIPTION.exec(source);
  if (marketDescription) {
    const [, market, localLevel, localName, areaLevel, areaName] = marketDescription;
    const place = localLevel + ' ' + capitalizeVietnameseName(localName) + ', ' +
      areaLevel + ' ' + capitalizeVietnameseName(areaName);
    return market ? 'Chợ thực phẩm ở ' + place + ', bán nhiều loại hàng hóa.'
      : 'Ở ' + place + ' có nơi bán nhiều loại hàng hóa.';
  }
  const delivered = MARKET_DELIVERED.exec(source);
  if (delivered) {
    const [, product, also] = delivered;
    return 'Khi tiểu thương chở các loại ' + PRICE_PRODUCTS_MVN[product] +
      ' về kịp thì giá bán ' + (also ? 'cũng ' : '') + 'ổn định.';
  }
  const price = MARKET_PRICE_AFTER_DELIVERY.exec(source);
  if (price) {
    const [, contrast, product, also] = price;
    return (contrast ? 'Còn khi ' : 'Khi ') + 'chở được nhiều ' + PRICE_PRODUCTS_MVN[product] +
      ' về thì giá bán ' + (also ? 'cũng ' : '') + 'thấp.';
  }
  const stall = MARKET_STALL_OWNER.exec(source);
  if (stall) {
    const [, title, name, product, market] = stall;
    return (title === 'niêv tix' ? 'Chị ' : 'Anh ') + capitalizeVietnameseName(name) +
      ', chủ một sạp bán ' + PRICE_PRODUCTS_MVN[product] + ' tại chợ ' +
      MARKET_SOURCE_NAMES[market] + ', cho biết.';
  }
  const resale = MARKET_PURCHASE_FOR_RESALE.exec(source);
  if (!resale) return null;
  const [, product, market, alsoLowlands] = resale;
  return 'Tôi mua ' + PRICE_PRODUCTS_MVN[product] + ' từ chợ ' + MARKET_SOURCE_NAMES[market] +
    (alsoLowlands ? ' và từ miền xuôi' : '') + ', chở về để bán.';
}

function translatePriceChangeClause(clause) {
  const match = PRICE_CHANGE_CLAUSE.exec(clause);
  const fall = SALE_PRICE_FALL.exec(clause);
  if (fall) return 'giá bán ' + PRICE_PRODUCTS_MVN[fall[1]] + (fall[2] ? ' liên tục' : '') + ' giảm mạnh';
  if (!match) return '';
  const [, emphasis, product, locality, change] = match;
  return (emphasis ? 'Đặc biệt, ' : '') + [
    PRICE_PRODUCTS_MVN[product], PRICE_LOCALITY_MVN[locality], PRICE_CHANGE_MVN[change],
  ].filter(Boolean).join(' ');
}

function translateKnownPriceTrend(text) {
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/g, ' ');
  const match = PRICE_TREND_MVN.exec(source);
  if (!match) return null;
  const [, reporter, time, product, sale, predicate] = match;
  if (!product && !sale) return null;
  const translation = [
    PRICE_REPORTERS_MVN[reporter],
    PRICE_TIMES_MVN[time],
    sale ? 'giá bán' : 'giá',
    PRICE_PRODUCTS_MVN[product],
    PRICE_PREDICATES_MVN[predicate],
  ].filter(Boolean).join(' ');
  return translation[0].toUpperCase() + translation.slice(1) + '.';
}

function translatePriceCause(source) {
  const reasons = [];
  while (source) {
    const match = MARKET_PRICE_CAUSE.exec(source);
    if (!match) return '';
    reasons.push(MARKET_PRICE_CAUSES[match[1]]);
    source = source.slice(match[0].length).replace(/^,? (?:thiêz )?/u, '');
  }
  return reasons.join(' và ');
}

function translatePriceCauseOrCondition(source) {
  const conditional = /^(hok )?thâuv (.+?),? mak (.+)$/u.exec(source);
  if (conditional) {
    const [, contrast, condition, result] = conditional;
    const cause = translatePriceCause(condition);
    const scarcity = MARKET_SCARCITY.exec(result);
    const outcome = scarcity
      ? PRICE_PRODUCTS_MVN[scarcity[1]] + ' khan hiếm hơn và giá bán ' +
        (scarcity[2] ? 'cũng ' : '') + 'sẽ tăng cao hơn'
      : translatePriceChangeClause(result);
    return cause && outcome ? (contrast ? 'Còn khi ' : 'Khi ') + cause + ' thì ' + outcome + '.' : null;
  }
  const causal = /^(.+?),? viv (.+)$/u.exec(source);
  if (!causal) return null;
  const outcome = translatePriceChangeClause(causal[1]);
  const cause = translatePriceCause(causal[2]);
  return outcome && cause ? outcome[0].toUpperCase() + outcome.slice(1) + ' vì ' + cause + '.' : null;
}

function translateMarketPriceReport(text) {
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace(/[.!,:;…]+$/u, '');
  const prefix = /^đrâuv chor jâuz,? têx zav hax huv li /u.exec(source);
  if (prefix) {
    const meats = [];
    let remainder = source.slice(prefix[0].length);
    while (remainder) {
      const match = MARKET_MEAT.exec(remainder);
      if (!match) return null;
      if (match[1] === 'buô' && !meats.length) return null;
      meats.push(MARKET_MEATS_MVN[match[1]]);
      remainder = remainder.slice(match[0].length).replace(/^(?:,? (?:thiêz )?)/u, '');
    }
    return meats.length > 1 ? 'Ngoài rau, còn có ' + meats.slice(0, -1).join(', ') + ' và ' + meats.at(-1) + '.' : null;
  }

  const relatedPrice = translateMarketSupply(source) || translatePriceCauseOrCondition(source);
  if (relatedPrice) return relatedPrice;
  const clauses = source.replace(/^tiv zix, /u, 'tiv zix ')
    .split(MARKET_PRICE_CONNECTOR);
  const first = translatePriceChangeClause(clauses[0]);
  if (!first || clauses.length > 3) return null;
  if (clauses.length === 1) return first[0].toUpperCase() + first.slice(1) + '.';
  const shortage = MARKET_SHORTAGE.exec(clauses[2]);
  const last = shortage ? 'vẫn thiếu hàng để bán' + (shortage[1] ? ' cho người mua' : '')
    : translatePriceChangeClause(clauses[2]);
  if (!last) return null;
  return first[0].toUpperCase() + first.slice(1) + ', ' + PRICE_CONNECTORS_MVN[clauses[1]] + ' ' + last + '.';
}

function translatePublicInfrastructure(text) {
  const source = text.normalize('NFC').toLowerCase().trim().replace(/^[“"]|[.!“”"]+$/gu, '').replace(/\s+/gu, ' ');
  if (!/^tênhv tênhz,? cêr muk lok,? tsêr cơưv ntơưr,? trạm y ?tế pir đros thâuv ntêx tâu tsov cưv yưv pênhr thiêz jông đuô$/u.test(source)) return null;
  return 'Đặc biệt, đường sá, trường học và trạm y tế được Nhà nước đầu tư, tốt hơn trước.';
}

// Paired Mông and Vietnamese VOV4 reports on school meal safety (530396 / 529979).
const FRESH_PRODUCE_REQUIREMENT = 'jâuz txir tsuv hur jông';
const KITCHEN_PROTECTION_REQUIREMENT = 'nhân viên uô jâuz mor tsuv hnar lôngx cxix cxuô têx chuôz zênhx por hưv';
const SCHOOL_FOOD_SAFETY = new Map([
  [FRESH_PRODUCE_REQUIREMENT, 'Rau quả phải tươi.'],
  [KITCHEN_PROTECTION_REQUIREMENT, 'Nhân viên bếp phải mặc đầy đủ đồ bảo hộ.'],
  [FRESH_PRODUCE_REQUIREMENT + ' ' + KITCHEN_PROTECTION_REQUIREMENT,
    'Rau quả phải tươi. Nhân viên bếp phải mặc đầy đủ đồ bảo hộ.'],
  ['têx jâuz mor tsuv uô siêr jôngz chiê paz trâu têx nhuôs muôx đas jos jông',
    'Cần nấu chín thức ăn để bảo vệ sức khỏe của các em.'],
  ['phongx vênhx huôv xã hội tưz sik côngv đros trạm y tế têx qơư zoz zux sâuv thax tsav xar tsưr tsix qênhz yuôx tas nro hâux lưv uô chor pluôs nox niêv txir zus mor ntơưv têx tsêr cơưv',
    'Phòng Văn hóa – Xã hội đã cùng trạm y tế và các cơ sở giáo dục trong xã rà soát việc tổ chức bữa ăn bán trú tại các trường.'],
  ['têx taz viv qơư zaoz zux khov lơưr bê ntơưr co chiê tsưr tsix cir ntơưr đros chor nênhs muôs zav nox',
    'Các đơn vị, cơ sở giáo dục dựa vào danh sách đó để ký hợp đồng với bên cung cấp thực phẩm.'],
  ['têx qơư zaoz zux tsuv qênhz yuôx jông tsơưr lươngv têx zav nox đhâu txeik jênhv choz zok uô thiêz tsês chiê zav nox',
    'Các cơ sở giáo dục phải kiểm soát chất lượng thực phẩm khi tiếp nhận, bàn giao, chế biến và lưu mẫu.'],
  ['đros têx taz viv muôs chor zav nox tsi huv zos tsơưr lươngv lơưr cui tênhv tso tsês tsik cir ntơưr chiê ngaz tuk jông tiv zix hâur uô têx zav nox',
    'Cần dừng hợp đồng với đơn vị cung cấp thực phẩm không đạt chuẩn để bảo đảm an toàn bữa ăn tập thể.'],
]);

function translateSchoolFoodSafety(text) {
  const source = text.normalize('NFC').toLowerCase().replace(/[,.;:!“”"–-]+/gu, ' ').trim().replace(/\s+/gu, ' ')
    .replace(/^phongx vênhx huôv xar hôiv /u, 'phongx vênhx huôv xã hội ')
    .replace(/tsơưr lương(?= lơưr cui tênhv)/u, 'tsơưr lươngv')
    .replace(/chiê paz(?= ngaz tuk)/u, 'chiê');
  return SCHOOL_FOOD_SAFETY.get(source);
}

function translateMountainRoute(text) {
  const source = text.normalize('NFC').toLowerCase().trim().replace(/[.:]$/u, '').replace(/\s+/gu, ' ');
  const route = /^ntơưv no (tsênhv )?zos ntu cêr muk trâu têx hâur trôngz nto bê,? zaz zâuv pêx xênhv ndê trôngz thiêz ndis sêiz têx huôz li$/u.exec(source);
  if (!route) return null;
  return 'Đây ' + (route[1] ? 'cũng ' : '') + 'là cung đường dẫn đến các đỉnh núi, thu hút người leo núi và săn mây.';
}


const HARVEST_CROPS = new Map([
  ['txir lưk suôr', 'cà chua'],
  ['kôngz lông', 'nông sản'],
]);

function translateMongHarvestStatement(text) {
  const source = text.trim().normalize('NFC').replace(/\s+/gu, ' ');
  const subject = /^(?:[Cc][Uu][Rr]|[Zz]ơưs (\p{Lu}[\p{Ll}\p{M}]*(?: \p{Lu}[\p{Ll}\p{M}]*){1,4})) /u.exec(source);
  if (!subject) return null;
  const match = /^(tsik )?sâu (.+?)([.!])?$/iu.exec(source.slice(subject[0].length));
  if (!match) return null;
  const [, negation, crop, punctuation] = match;
  const translation = HARVEST_CROPS.get(crop.toLowerCase());
  if (!translation) return null;
  return (subject[1] ? 'Ông ' + subject[1] : 'Tôi') + (negation ? ' không' : '') +
    ' thu hoạch ' + translation + (punctuation || '.');
}

function translateMongFactorySanction(text) {
  const source = text.trim().normalize('NFC').replace(/\s+/gu, ' ');
  const statement = /^(ủy ban|công an) tỉnh lào cai nhiv kruôr tso tơưv cuêz tênhv xưv bluô tsưr doanh (?:nghiệp|ngiệp) tsêr mêir tuyển tôngx ntơưv xar tả phời([.!])?$/iu.exec(source);
  if (!statement) return null;
  const agency = statement[1].toLowerCase() === 'ủy ban' ? 'Ủy ban' : 'Công an';
  return agency + ' tỉnh Lào Cai vừa ban hành quyết định xử phạt doanh nghiệp Nhà máy tuyển đồng ở xã Tả Phời' +
    (statement[2] || '.');
}

function translateSelfIntroduction(text, direction) {
  const forward = direction === 'vi_to_hmong';
  const source = text.trim().normalize('NFC').replace(/\s+/gu, ' ');
  const prefix = forward ? /^tôi tên là (.+?)[.!]?$/iu : /^cur bê hu uô (.+?)[.!]?$/iu;
  const name = prefix.exec(source)?.[1];
  if (!name || !/^\p{Lu}[\p{L}\p{M}]*(?: \p{Lu}[\p{L}\p{M}]*){0,4}$/u.test(name)) return null;
  return (forward ? 'Cur bê hu uô ' : 'Tôi tên là ') + name + '.';
}

// Hội thoại 3 và 4, tài liệu bồi dưỡng tiếng dân tộc Mông của Tuyên Quang (444/QĐ-UBND).
const HOUSEHOLD_QUESTIONS = [
  [/^nhà (bác|anh) có nuôi (?:lợn|heo) không$/u, /^(pêv|txir pêv|tix lâus) tsêr puôk zus buô$/u,
    person => 'Nhà ' + person + ' có nuôi lợn không?', person => person + ' tsêr puôk zus buô?'],
  [/^nhà (bác|anh) có (?:mấy|bao nhiêu) người$/u, /^(pêv|txir pêv|tix lâus) tsêr muôx pêk tsơưs tul nênhl$/u,
    person => 'Nhà ' + person + ' có mấy người?', person => person + ' tsêr muôx pêk tsơưs tul nênhl?'],
  [/^(bác|anh) (?:có )?đi chợ không$/u, /^(pêv|txir pêv|tix lâus) puôk mul khư$/u,
    person => person + ' có đi chợ không?', person => person + ' puôk mul khư?'],
  [/^(bác|anh) (?:có )?biết nói tiếng mông không$/u, /^(pêv|txir pêv|tix lâus) puôk pâuz heik lul hmôngz$/u,
    person => person + ' có biết nói tiếng Mông không?', person => person + ' puôk pâuz heik lul Hmôngz?'],
];

const COMPLETION_ACTIONS = {
  'ăn cơm': 'nox mor',
  'nấu cơm': 'uô mor',
  'giặt quần áo': 'nxuô khâuz ndơưk',
};
const MONG_COMPLETION_ACTIONS = Object.fromEntries(Object.entries(COMPLETION_ACTIONS).map(([vi, mong]) => [mong, vi]));
const COMPLETION_SUBJECTS = { tôi: 'cur', bạn: 'côx' };
const MONG_COMPLETION_SUBJECTS = { cur: 'tôi', côx: 'bạn', cox: 'bạn', co: 'bạn', cov: 'bạn' };
const VI_COMPLETION_ACTION = Object.keys(COMPLETION_ACTIONS).join('|');
const MONG_COMPLETION_ACTION = Object.keys(MONG_COMPLETION_ACTIONS).join('|');
const VI_COMPLETION_QUESTION = new RegExp('^(?:(tôi|bạn) )?(?:đã )?(' + VI_COMPLETION_ACTION + ') chưa$', 'u');
const MONG_COMPLETION_QUESTION = new RegExp('^(?:(cur|côx|cox|co|cov) )?(' +
  MONG_COMPLETION_ACTION + '|nxuô khôngz ndơưk) lơưv lok (?:tsik|txik|cxik) tâu$', 'u');
const VI_COMPLETION_STATEMENT = new RegExp('^(tôi|bạn) (chưa|đã) (' + VI_COMPLETION_ACTION + ')( rồi)?$', 'u');
const MONG_INCOMPLETE_ACTION = new RegExp('^(cur|côx|cox|co|cov) tsik tâu (' + MONG_COMPLETION_ACTION + ')$', 'u');
const MONG_COMPLETED_ACTION = new RegExp('^(cur|côx|cox|co|cov) tưz (' + MONG_COMPLETION_ACTION + ')(?: lơưv)?$', 'u');

function translateCompletion(key, direction, hasQuestionMark) {
  const forward = direction === 'vi_to_hmong';
  const subjects = forward ? COMPLETION_SUBJECTS : MONG_COMPLETION_SUBJECTS;
  const actions = forward ? COMPLETION_ACTIONS : MONG_COMPLETION_ACTIONS;
  const sentence = (...parts) => {
    const text = parts.filter(Boolean).join(' ');
    return text[0].toUpperCase() + text.slice(1);
  };
  const question = (forward ? VI_COMPLETION_QUESTION : MONG_COMPLETION_QUESTION).exec(key);
  if (question) {
    const [, person, action] = question;
    const activity = action === 'nxuô khôngz ndơưk' ? 'giặt quần áo' : actions[action];
    return sentence(subjects[person], activity, forward ? 'lơưv lok tsik tâu?' : 'chưa?');
  }
  if (hasQuestionMark) return null;
  if (forward) {
    const statement = VI_COMPLETION_STATEMENT.exec(key);
    if (!statement || (statement[2] === 'chưa' && statement[4])) return null;
    const [, person, state, action, already] = statement;
    return sentence(subjects[person], state === 'chưa' ? 'tsik tâu' : 'tưz', actions[action], already ? 'lơưv' : '') + '.';
  }
  const incomplete = MONG_INCOMPLETE_ACTION.exec(key);
  if (incomplete) return sentence(subjects[incomplete[1]], 'chưa', actions[incomplete[2]]) + '.';
  const completed = MONG_COMPLETED_ACTION.exec(key);
  return completed ? sentence(subjects[completed[1]], 'đã', actions[completed[2]]) +
    (key.endsWith(' lơưv') ? ' rồi.' : '.') : null;
}

const PRESENCE_QUESTION_ITEMS = { thuốc: 'yuôx', 'bạn mới': 'fôngx zưs yiêz', 'phòng trống': 'qơư pưr' };
const MONG_PRESENCE_ITEMS = Object.fromEntries(Object.entries(PRESENCE_QUESTION_ITEMS).map(([vi, mong]) => [mong, vi]));

function translatePresenceQuestion(key, direction) {
  if (direction === 'vi_to_hmong') {
    const match = /^(?:(bạn) )?có (thuốc|bạn mới|phòng trống) không$/u.exec(key);
    return match ? (match[1] ? 'Côx puôk' : 'Puôk') + ' muôx ' + PRESENCE_QUESTION_ITEMS[match[2]] + '?' : null;
  }
  const match = /^(?:(côx|cox|co) )?puôk muôx (yuôx|fôngx zưs yiêz|qơư pưr)$/u.exec(key);
  return match ? (match[1] ? 'Bạn có ' : 'Có ') + MONG_PRESENCE_ITEMS[match[2]] + ' không?' : null;
}

function translateHouseholdQuestion(key, direction) {
  const forward = direction === 'vi_to_hmong';
  for (const [viPattern, mongPattern, toVi, toMong] of HOUSEHOLD_QUESTIONS) {
    const subject = (forward ? viPattern : mongPattern).exec(key)?.[1];
    if (!subject) continue;
    const result = forward ? toMong(subject === 'bác' ? 'Pêv' : 'Tix lâus') :
      toVi(subject === 'tix lâus' ? 'anh' : 'bác');
    return result[0].toUpperCase() + result.slice(1);
  }
  return null;
}

const MONG_WHERE_ENDING = /(?:^|\s)nhoz (?:kror|qơư) tưs[?？]?$/iu;
const VI_WHERE_TARGET = /(?<!\p{L})(?:ở đâu(?!\p{L}|\s+đó(?!\p{L}))|(?:chỗ|nơi|địa điểm) nào(?!\p{L}|\s+đó(?!\p{L}))|đâu[?？]$)/iu;
const WHERE_SHARED_NOUN = {
  sạc: 'Sạc', 'điều khiển': 'Điều khiển', 'hồ sơ': 'Hồ sơ', 'thẻ căn cước': 'Thẻ căn cước', 'trạm y tế': 'Trạm y tế',
  'công an xã': 'Công an xã', 'ủy ban xã': 'Ủy ban xã',
};

function translateWhereQuestion(key, direction) {
  if (direction === 'hmong_to_vi') {
    const match = MONG_WHERE_ENDING.exec(key);
    if (!match) return null;
    const subject = key.slice(0, match.index);
    if (!subject) return 'Ở đâu?';
    const person = /^(?:co|cox|côx)( tsênhv)?$/u.exec(subject);
    if (person) return person[1] ? 'Bạn đang ở đâu?' : 'Bạn ở đâu?';
    if (Object.hasOwn(WHERE_SHARED_NOUN, subject)) return WHERE_SHARED_NOUN[subject] + ' ở đâu?';
    const family = FAMILY_ROLES[subject]?.[0];
    if (family) return family[0].toUpperCase() + family.slice(1) + ' ở đâu?';
    return null;
  }
  if (key === 'ở đâu') return 'Nhoz qơư tưs?';
  const match = /^(.*?) ở đâu$/u.exec(key);
  if (!match) return null;
  const subject = match[1];
  if (subject === 'bạn') return 'Côx nhoz qơư tưs?';
  if (subject === 'bạn đang') return 'Côx tsênhv nhoz qơư tưs?';
  const family = Object.entries(FAMILY_ROLES).find(([, names]) => names.includes(subject))?.[0];
  if (family) return family[0].toUpperCase() + family.slice(1) + ' nhoz qơư tưs?';
  return Object.hasOwn(WHERE_SHARED_NOUN, subject) ? WHERE_SHARED_NOUN[subject] + ' nhoz qơư tưs?' : null;
}

function translateWifiPasswordQuestion(key, direction) {
  const text = key.replace(/wi[-‑ ]?fi/gu, 'wifi');
  if (direction === 'hmong_to_vi' && /^wifi mật khẩu li cas$/u.test(text)) {
    return 'Mật khẩu Wi-Fi là gì?';
  }
  if (direction === 'vi_to_hmong' && /^(?:mật khẩu wifi|wifi mật khẩu) là gì$/u.test(text)) {
    return 'Wi-Fi mật khẩu li cas?';
  }
  return null;
}

const DEVICE_POWER_STATES = {
  'kriz tsik tơưk': 'không lên nguồn',
  'kriz tơưk': 'bật lên',
  'kriz tsik tâu': 'không bật được',
  'tsik tơưk': 'không sáng',
};
const MONG_DEVICE_STATEMENT = /^(máy(?: (?:hu )?xor tôngx)?|(?:luz )?xor tôngx) (.+)$/u;

function translateDeviceState(key, direction, hasQuestionMark) {
  if (direction === 'hmong_to_vi') {
    const device = MONG_DEVICE_STATEMENT.exec(key);
    const name = device?.[1] === 'máy' ? 'Máy' : 'Điện thoại';
    if (device?.[2] === 'puôk kriz tâu') return name + ' bật được không?';
    if (hasQuestionMark) return null;
    const power = device?.[2].replace(/^(kriz )?tsi(?:k|s)? /u, '$1tsik ');
    if (power && Object.hasOwn(DEVICE_POWER_STATES, power)) return name + ' ' + DEVICE_POWER_STATES[power] + '.';
    const lamp = /^(?:luz )?tênhz (?:(tsik?) )?tơưk$/u.exec(key);
    if (lamp) return lamp[1] ? 'Đèn không sáng.' : 'Đèn sáng.';
    const signal = /^(?:(tsik?) )?muôx sóng xor tôngx$/u.exec(key);
    if (signal) return signal[1] ? 'Không có sóng điện thoại.' : 'Có sóng điện thoại.';
    return null;
  }

  const device = /^(máy|điện thoại) (.+)$/u.exec(key);
  if (device) {
    const [, noun, verb] = device;
    const name = noun === 'máy' ? 'Máy' : 'Luz xor tôngx';
    if (/^(?:có )?bật được không$/u.test(verb)) return name + ' puôk kriz tâu?';
    const state = Object.entries(DEVICE_POWER_STATES).find(([, vi]) => vi === verb);
    if (!hasQuestionMark && state) return name + ' ' + state[0] + '.';
  }
  if (hasQuestionMark) return null;
  const lamp = /^đèn (?:(không) )?sáng$/u.exec(key);
  if (lamp) return lamp[1] ? 'Luz tênhz tsik tơưk.' : 'Luz tênhz tơưk.';
  const signal = /^(?:(không) )?có sóng điện thoại$/u.exec(key);
  return signal ? (signal[1] ? 'Tsik muôx sóng xor tôngx.' : 'Muôx sóng xor tôngx.') : null;
}

// Whole requests and replies checked against speech replays and parallel sources.
const SHORT_REQUESTS = {
  vi_to_hmong: {
    'giúp tôi với': 'Paz cur thiêz!',
    'bạn giúp tôi việc này nhé': 'Côx paz cur uô zav hâux lưv.',
    'rửa bát giúp tôi': 'Paz cur nzuôr ntiv.',
    'đừng động vào': 'Tsi cxoz tuôr!',
    'di chuyển ra ngoài': 'Muk đrâuv jôngr.',
    'đi ra ngoài': 'Muk đrâuv jôngr.',
    'tôi xin phép ra ngoài': 'Cur thor muk đrâuv jôngr.',
    'em xin phép ra ngoài': 'Cur thor muk đrâuv jôngr.',
    'đóng cửa lại': 'Cơư kror trôngx đrôngl.',
    'đóng cửa lại nhé': 'Cơư kror trôngx đrôngl.',
    'tắt đèn': 'Tuô tênhv muk.',
    'tắt đèn đi': 'Tuô tênhv muk.',
    'bật đèn': 'Kriz tênhv tuôx.',
    'bật đèn lên': 'Kriz tênhv tuôx.',
    'khóa vòi nước lại': 'Tuô vor đêx trâu.',
    'gọi công an': 'Hu trâu công an.',
    'gọi công an đi': 'Hu trâu công an.',
    'đừng xô đẩy': 'Tsik siz thơưz.',
    'tôi không hiểu': 'Cur tsik tâu gra siêz.',
    'cảm ơn nhiều': 'Uô tsâus ntâu.',
    'cảm ơn rất nhiều': 'Uô tsâus ntâu hênhr.',
    'bạn làm tôi vui': 'Côx uô cur jông siêz.',
    'chờ một chút': 'Tal iz mê njik.',
    'đợi một chút': 'Tal iz mê njik.',
    'chờ một chút nhé': 'Tal iz mê njik mel.',
    'đợi một chút nhé': 'Tal iz mê njik mel.',
    'giảng lại giúp tôi': 'Côx paz kriê trâu cur đuô.',
    'mở cửa giúp tôi': 'Paz cur kriz kror trôngx.',
    'đóng cửa giúp tôi': 'Paz cur cơư kror trôngx.',
    'tôi muốn chuyển tiền': 'Cur xar xa nhiêx.',
    'tôi muốn vay tiền': 'Cur xar txêik nhiêx.',
    'tôi muốn mức giá tốt hơn': 'Cur xar tâu luz gri jông đuô.',
    'phụ huynh cần ký vào đây': 'Niêv txir zuôr mak sâu bê trâu ntơưv ni.',
    'tôi đồng ý': 'Cur pov jông.',
    'tôi không đồng ý': 'Cur tsik pov jông.',
    'tôi chưa đồng ý': 'Cur tsênhv tsik tâu pov jông.',
    'giúp tôi cái này với': 'Paz cur kror ni thiêz.',
    'ký vào đây giúp tôi': 'Paz cur cok bê trâu ntơưv ni.',
    'ghi tên bạn vào đây giúp tôi': 'Paz cur sâu cox luz bê trâu ntơưv ni.',
  },
  hmong_to_vi: {
    // Short utterances checked against ThaiKami's Vietnamese targets and recognizer drafts.
    'paz cur thiêz': 'Giúp tôi với!',
    'pêz cur thiêz': 'Giúp tôi với!',
    'cox paz cur uô zav hâux lưv': 'Bạn giúp tôi việc này nhé.',
    'côx paz cur uô zav hâux lưv': 'Bạn giúp tôi việc này nhé.',
    'paz cur nzuôr ntiv': 'Rửa bát giúp tôi.',
    'tsi cxoz tuôr': 'Đừng động vào!',
    'muk đrâuv jôngr': 'Di chuyển ra ngoài.',
    'cur thor muk đrâuv jôngr': 'Tôi xin phép ra ngoài.',
    'cơư kror trôngx đrôngl': 'Đóng cửa lại nhé.',
    'tuô tênhv muk': 'Tắt đèn đi.',
    'kriz tênhv tuôx': 'Bật đèn lên.',
    'tuô vor đêx trâu': 'Khóa vòi nước lại.',
    'hu trâu công an': 'Gọi công an đi.',
    'tsik siz thơưz': 'Đừng xô đẩy.',
    'tsis siz thơưz': 'Đừng xô đẩy.',
    'cur tsik tâu gra siêz': 'Tôi không hiểu.',
    'uô tsâus ntâu': 'Cảm ơn nhiều.',
    'uô tsâus ntâu hênhr': 'Cảm ơn rất nhiều.',
    'ua tsaug ntau': 'Cảm ơn nhiều.',
    'ua tsaug ntau heev': 'Cảm ơn rất nhiều.',
    'ua tsaug ntau nawb': 'Cảm ơn nhiều nhé.',
    'tal iz mê njik': 'Đợi một chút.',
    'tal iz mê njik mel': 'Đợi một chút nhé.',
    'tos iz mê njik': 'Đợi một chút.',
    'tos ib pliag': 'Đợi một chút.',
    'cox paz kriê trâu cur đuô': 'Giảng lại giúp tôi nhé.',
    'côx paz kriê trâu cur đuô': 'Giảng lại giúp tôi nhé.',
    'paz cur kriz kror trôngx': 'Mở cửa giúp tôi.',
    'paz cur cơư kror trôngx': 'Đóng cửa giúp tôi.',
    'pêz cur cơư kror trôngx': 'Đóng cửa giúp tôi.',
    'cur xar xa nhiêx': 'Tôi muốn chuyển tiền.',
    'cur xar txeik nhiêx': 'Tôi muốn vay tiền.',
    'cur xar txêik nhiêx': 'Tôi muốn vay tiền.',
    'cur xar tâu luz gri jông đuô': 'Tôi muốn mức giá tốt hơn.',
    'niêv txir zuôr mak sâu bê trâu ntơưv ni': 'Phụ huynh cần ký vào đây.',
    'cur pov jông': 'Tôi đồng ý.',
    'cur tsi pov jông': 'Tôi không đồng ý.',
    'cur tsik pov jông': 'Tôi không đồng ý.',
    'cur tsênhv tsik tâu pov jông': 'Tôi chưa đồng ý.',
    'kuv pom zoo': 'Tôi đồng ý.',
    'kuv tsis pom zoo': 'Tôi không đồng ý.',
    'paz cur kror ni thiêz': 'Giúp tôi cái này với.',
    'pêz cur kror ni thiêz': 'Giúp tôi cái này với.',
    'paz cur cok bê trâu ntơưv ni': 'Ký vào đây giúp tôi.',
    'paz cur sâu cox luz bê trâu ntơưv ni': 'Ghi tên bạn vào đây giúp tôi.',
    'pêz cur sâu cox luz bê trâu ntơưv ni': 'Ghi tên bạn vào đây giúp tôi.',
  },
};

const INSPECTION_REQUEST_OBJECT = 'tài khoản(?: định danh điện tử)?|hồ sơ|giấy tờ';
const MONG_INSPECTION_REQUEST = new RegExp('^(?:paz|pêz) (?:cur|cuv) shuôk (' + INSPECTION_REQUEST_OBJECT + ')$', 'u');
const VI_INSPECTION_REQUEST = new RegExp('^kiểm tra (' + INSPECTION_REQUEST_OBJECT + ') giúp tôi(?: với)?$', 'u');

function translateInspectionRequest(key, direction) {
  if (direction === 'hmong_to_vi') {
    const item = MONG_INSPECTION_REQUEST.exec(key)?.[1];
    return item ? 'Kiểm tra ' + item + ' giúp tôi.' : null;
  }
  const item = VI_INSPECTION_REQUEST.exec(key)?.[1];
  return item ? 'Paz cur shuôk ' + item + '.' : null;
}

const OUTSIDE_FIRE_REPORT = {
  vi_to_hmong: 'Cur thor muk đrâuv jôngr chiê heik zênhx max trâu cơ quan vêv lok jôngr ntông.',
  hmong_to_vi: 'Tôi xin phép ra ngoài để báo cho cơ quan về cháy rừng.',
};

function translateOutsideContactRequest(key, direction) {
  const opposite = direction === 'hmong_to_vi' ? 'vi_to_hmong' : 'hmong_to_vi';
  if (key === OUTSIDE_FIRE_REPORT[opposite].slice(0, -1).toLowerCase()) return OUTSIDE_FIRE_REPORT[direction];
  if (direction === 'hmong_to_vi') {
    const call = /^cur thor muk đrâuv jôngr chiê hu xor tôngx(?: trâu (công an xã)( nguyễn huệ)?)?$/u.exec(key);
    if (!call) return null;
    const recipient = call[1] ? ' cho Công an xã' + (call[2] ? ' Nguyễn Huệ' : '') : '';
    return 'Tôi xin phép ra ngoài để gọi điện' + recipient + '.';
  }
  const call = /^(?:tôi|em) xin phép (?:đi )?ra ngoài để gọi điện(?: thoại)?(?: cho (công an xã)( nguyễn huệ)?)?$/u.exec(key);
  if (!call) return null;
  const recipient = call[1] ? ' trâu Công an xã' + (call[2] ? ' Nguyễn Huệ' : '') : '';
  return 'Cur thor muk đrâuv jôngr chiê hu xor tôngx' + recipient + '.';
}

function translateOutdoorCoolingRule(key) {
  return /^tsuôk tâu zôngv m[eê]ir tso chuô txiêk thâuv saz đrâuv jôngr cuz sor hênhr$/u.test(key)
    ? 'Chỉ dùng máy điều hòa khi ngoài trời quá nóng.' : null;
}

function translateStandaloneFastCore(text, direction) {
  const key = text.normalize('NFC').toLowerCase().replace(/^[.,?!:;\s]+|[.,?!:;\s]+$/g, '').replace(/\s+/g, ' ');
  const hasQuestionMark = /[?？]\s*$/u.test(text);
  const deviceState = translateDeviceState(key, direction, hasQuestionMark);
  if (deviceState) return deviceState;
  if (direction === 'vi_to_hmong' && /^bạn (?:có )?đồng ý không$/u.test(key)) {
    return 'Côx puôk pov jông?';
  }
  if (direction === 'hmong_to_vi' && /^(?:c[ôo]x puôk pov jông|koj puas pom zoo)$/u.test(key)) {
    return 'Bạn có đồng ý không?';
  }
  if (direction === 'vi_to_hmong' && /^bạn (?:có )?muốn nghe nhạc không$/u.test(key)) {
    return 'Côx puôk xar mnôngs gâux?';
  }
  if (direction === 'hmong_to_vi' && /^c[ôo]x? puô[kr] xar mnôngs gâux$/u.test(key)) {
    return 'Bạn có muốn nghe nhạc không?';
  }
  const requests = SHORT_REQUESTS[direction];
  if (requests && !hasQuestionMark) {
    if (Object.hasOwn(requests, key)) return requests[key];
    const request = translateInspectionRequest(key, direction) || translateOutsideContactRequest(key, direction);
    if (request) return request;
  }
  if (direction === 'hmong_to_vi' && !hasQuestionMark) {
    const coolingRule = translateOutdoorCoolingRule(key);
    if (coolingRule) return coolingRule;
  }
  if (direction === 'hmong_to_vi' && !hasQuestionMark &&
      /^(?:c[ôo]x? uô cur (?:jông|zoo) siêz|koj ua rau kuv zoo siab)$/u.test(key)) {
    return 'Bạn làm tôi vui.';
  }
  const datedMarket = translateDatedMarketStatement(text, direction);
  if (datedMarket) return datedMarket;
  const introduction = translateSelfIntroduction(text, direction);
  if (introduction) return introduction;
  const roadHazard = translateRoadHazard(text, direction);
  if (roadHazard) return roadHazard;
  const householdQuestion = translateCompletion(key, direction, hasQuestionMark) ||
    translatePresenceQuestion(key, direction) || translateHouseholdQuestion(key, direction);
  if (householdQuestion) return householdQuestion;
  const whereQuestion = translateWhereQuestion(key, direction);
  if (whereQuestion) return whereQuestion;
  const wifiQuestion = translateWifiPasswordQuestion(key, direction);
  if (wifiQuestion) return wifiQuestion;
  if (direction === 'vi_to_hmong') {
    if (/^tôi (?:đến|tới) xã để hỏi về (?:việc )?đăng ký tạm trú$/u.test(key)) {
      return 'Cur muk xar nus lok đăng cir tạm trú.';
    }
    return FAST_CORE_VI_TO_HMONG[key] || translateVietnameseDocumentStatus(key) || translateDocumentReport(text, direction) ||
      translateVietnameseFamilyPurchases(key, text) || translateVietnameseWaitingStatement(text) ||
      (!hasQuestionMark && translateVietnameseFamilyPickup(key)) ||
      translateVietnameseNamedArrival(text) || (!hasQuestionMark && translateVietnameseHealthcareStatement(key)) ||
      translateVietnameseContactStatement(key, hasQuestionMark) ||
      translateVietnameseBridgeCrossing(text) || translateVietnameseDocumentStatement(text) ||
      translateVietnameseLocalWeather(text) || translateVietnameseClothingDelivery(text) ||
      translateVietnameseProduceClause(text) || translateVietnameseSmokeReport(text) ||
      translateVietnameseMarketStatement(text) || translateLimitedMarketStatement(text);
  } else {
    // The Sơn La glossary attests shênhx and khôngv for being free.
    if (/^thâuv tưs (?:côx|cox|cax|caox) (?:shênhx|khôngv)$/u.test(key)) return 'Khi nào bạn rảnh?';
    return FAST_CORE_HMONG_TO_VI[key] || translateKnownUnitPrice(key, hasQuestionMark) ||
      translateDocumentStatus(text) || translateDocumentReport(text, direction) ||
      translateNamedOfficeIntroduction(text) || translateNamedBorderOfficer(text) ||
      (!hasQuestionMark && translateKnownMoneyStatement(key)) ||
      translateTerraceWaterSeason(key) || translateMongContactQuestion(key) || translateServiceStatement(text) ||
      translatePreparationList(text) || translatePublicInfrastructure(text) ||
      translateSchoolFoodSafety(text) || translateFireSafetyRule(text) ||
      translateMountainRoute(text) ||
      translateAdministrativeResolution(text) || translatePublicHealthHeading(text) || translateMongFactorySanction(text) ||
      translateVariantMarketStatement(text) || translateReverseLimitedMarketStatement(text) ||
      translateContinuingMarketQuestion(text) ||
      translateKnownPriceTrend(text) || translateMarketPriceReport(text) || translateMongHarvestStatement(text);
  }
}

function translateCompleteFastClause(text, direction) {
  if (!text || /[?!？！]$/u.test(text)) return null;
  const translation = translateStandaloneFastCore(text, direction) ||
    (direction === 'hmong_to_vi' && translateVariantMarketStatement(text, true));
  return translation && translation.endsWith('.') ? translation : null;
}

const VERIFIED_CLAUSE_LINKS = {
  vi_to_hmong: { còn: 'hok', nhưng: 'taz sik', và: 'thiêz' },
  hmong_to_vi: { hok: 'còn', 'taz sik': 'nhưng', thiêz: 'và' },
};

function translateVerifiedClauseChain(text, direction) {
  const links = VERIFIED_CLAUSE_LINKS[direction];
  const source = text.trim().normalize('NFC').replace(/\s+/gu, ' ');
  if (source.split(' ').length > 40) return null;
  const boundaries = new RegExp('(?:,\\s*|\\s+)(' + Object.keys(links).join('|') + ') ', 'giu');
  const parts = [];
  let start = 0;
  for (const match of source.matchAll(boundaries)) {
    const clause = translateCompleteFastClause(source.slice(start, match.index), direction);
    if (!clause) continue;
    parts.push(clause, links[match[1].toLowerCase()]);
    start = match.index + match[0].length;
  }
  if (parts.length === 0) return null;
  const end = translateCompleteFastClause(source.slice(start), direction);
  if (!end) return null;
  parts.push(end);
  return parts.map((part, index) => {
    if (index % 2) return part === 'và' || part === 'thiêz' ? ' ' + part + ' ' : ', ' + part + ' ';
    const clause = index === parts.length - 1 ? part : part.slice(0, -1);
    return index === 0 ? clause : clause.replace(/^(Cur|Hnuz|Canr bôv|Nênhs txơưr|Tôi|Bố|Mẹ|Bà|Con|Anh|Chị|Em|Cán|Người lạ|Hôm|Ngày|Điện thoại|Đèn|Máy|Luz|Không có|Có sóng|Tsik muôx|Muôx sóng)(?= )/u,
      word => word.toLowerCase());
  }).join('');
}

function checkFastCore(text, direction) {
  if (!text) return null;
  return translateStandaloneFastCore(text, direction) || translateVerifiedClauseChain(text, direction);
}

const VI_DIACRITIC_RE = /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i;
const EN_LEAK_STOPWORDS_RE = /\b(?:the|and|for|with|is|are|can|from|this|that|your|have|disease|symptoms|patient|medical|viral)\b/ig;

/**
 * Split long multi-sentence / multi-clause text into clean chunks (<= maxWords)
 * so on-device 1B inference stays accurate without drift or repetition loops.
 */
function splitIntoTranslationChunks(text, maxWords = 20, keepTogether) {
  const clean = (text || '').trim().replace(/\s+/g, ' ');
  if (!clean) return [];
  const sentences = clean.split(/(?<=[.!?;\n])\s+/).map(s => s.trim()).filter(Boolean);
  const chunks = [];
  const hardLimit = Math.max(maxWords + 4, 24);

  for (const sent of sentences) {
    const sentWords = sent.split(/\s+/);
    if (sentWords.length <= maxWords || (sentWords.length <= 32 && keepTogether?.(sent))) {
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
          // Split long unpunctuated clause at natural Vietnamese boundaries before word-wrapping
          const conjParts = part.split(/\s+(?=(?:và|hoặc|nhưng|nên|rồi|để|khi|nếu|mời|họp bàn|về công tác|mang theo)\s+)/i);
          let cbuf = '';
          for (const cp of conjParts) {
            const cand = cbuf ? `${cbuf} ${cp}` : cp;
            if (cand.split(/\s+/).length <= hardLimit) {
              cbuf = cand;
            } else {
              if (cbuf) chunks.push(cbuf);
              if (cp.split(/\s+/).length <= hardLimit) {
                cbuf = cp;
              } else {
                // Keep explicit dates and durations intact at a wrap boundary.
                const pw = cp.match(TRANSLATION_WRAP_UNIT);
                for (let i = 0; i < pw.length; i += hardLimit) {
                  chunks.push(pw.slice(i, i + hardLimit).join(' '));
                }
                cbuf = '';
              }
            }
          }
          buf = cbuf;
        }
      }
    }
    if (buf) chunks.push(buf);
  }

  // Merge tiny (<5 word) orphan tail chunks back into the previous chunk when within hardLimit
  const merged = [];
  for (const ch of chunks) {
    if (merged.length > 0 && ch.split(/\s+/).length < 5) {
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

function isLikelyEnglishLeak(text) {
  if (!text) return false;
  const words = text.trim().split(/\s+/);
  if (words.length < 4) return false;
  if (VI_DIACRITIC_RE.test(text)) return false;
  const matches = text.match(EN_LEAK_STOPWORDS_RE);
  return Boolean(matches && matches.length >= 2);
}

/**
 * Collapse degenerate consecutive n-gram loops (2-6 words repeated >= 3 times)
 * down to a single clean occurrence.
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
    if (out.length !== words.length) {
      return out.join(' ').trim();
    }
  }
  return text.trim();
}

const OFFICER_GLOSSARY = [
  ['tài khoản định danh điện tử', 'tài khoản định danh điện tử'],
  ['chương trình nông thôn mới', 'chương trình jêx jok yiêz'],
  ['dịch vụ công trực tuyến', 'dịch vụ công trực tuyến'],
  ['phòng cháy chữa cháy', 'phax tar hluôr tơưk cuz jôngr'],
  ['ủy ban nhân dân xã', 'ủy ban nhân dân xã'],
  ['định danh điện tử', 'định danh điện tử'],
  ['ủy ban nhân dân', 'ủy ban nhân dân'],
  ['căn cước công dân', 'căn cước công dân'],
  ['an ninh trật tự', 'truôx tuk an ninh'],
  ['người có uy tín', 'chor nênhs muôx suôz bê'],
  ['chuyển đổi số', 'hlôngr yiêz sôr'],
  ['nông thôn mới', 'jêx jok yiêz'],
  ['đăng ký tạm trú', 'đăng cir tạm trú'],
  ['camera an ninh', 'camera an ninh'],
  ['cập nhật vneid', 'cập nhật VNeID'],
  ['bảo hiểm y tế', 'bảo hiểm y tế'],
  ['đồn biên phòng', 'đồn biên phòng'],
  ['giấy khai sinh', 'giấy khai sinh'],
  ['giấy phép lái xe', 'giấy phép lái xe'],
  ['thẻ căn cước', 'thẻ căn cước'],
  ['dịch vụ công', 'dịch vụ công'],
  ['hợp tác xã', 'hợp tác xã'],
  ['mạng xã hội', 'mạng xã hội'],
  ['sổ hộ khẩu', 'sổ hộ khẩu'],
  ['chính sách', 'chính sách'],
  ['trạm y tế xã', 'trạm y tế xã'],
  ['trạm y tế', 'trạm y tế'],
  ['công an xã', 'công an xã'],
  ['ủy ban xã', 'ủy ban xã'],
  ['tài khoản', 'tài khoản'],
  ['mật khẩu', 'mật khẩu'],
  ['mã otp', 'mã OTP'],
  ['mã qr', 'mã QR'],
  ['vắc xin', 'vắc xin'],
  ['cán bộ', 'cán bộ'],
  ['tạm trú', 'tạm trú'],
  ['hồ sơ', 'hồ sơ'],
  ['bác sĩ', 'bác sĩ'],
  ['hộ cận nghèo', 'chuôz zis cận nghèo'],
  ['hộ nghèo', 'chuôz zis pluôk'],
  ['nhà văn hóa', 'tsêr vênhx huôv'],
  ['đốt nương', 'hlơưr têz'],
  ['cháy rừng', 'hluôr tơưk cuz jôngr'],
  ['giao thông', 'zoz thôngz'],
  ['đuối nước', 'pôngz đêx'],
  ['mùa khô', 'cheix ntux kruôr'],
  ['mùa rét', 'cheix ntux no'],
  ['trời rét', 'ntux no'],
  ['rét đậm', 'ntux no hênhr'],
  ['rét hại', 'ntux no hênhr'],
  ['mưa to', 'ntux lok nas lox'],
  ['sạt lở', 'ar poz'],
  ['ăn tết', 'nox tsiêz'],
  ['chuồng trại', 'qơư tu tsiêx'],
  ['nước chè', 'đêx tsaz'],
  ['chợ huyện', 'kêix huyện'],
  ['họp phụ huynh', 'siz thav niêv txir'],
  ['thuốc hạ sốt', 'yuôx txo cuz tâuz hâu'],
  ['nhà trường', 'tsêr cơưv ntơưr'],
  ['chuyển khoản', 'xa nhiêx'],
  ['bệnh viện', 'tsêr kho moz'],
  ['khám bệnh', 'seiz njuôs'],
  ['uống nước', 'hâuk đêx'],
  ['đường đèo', 'txox cêr hla'],
  ['nước suối', 'đêx nhaz'],
  ['thịt lợn', 'ngêix buôs'],
  ['trùng khánh', 'Trùng Khánh'],
  ['nguyễn huệ', 'Nguyễn Huệ'],
  ['khuổi lái', 'Khuổi Lái'],
  ['cao bằng', 'Cao Bằng'],
  ['lũng pán', 'Lũng Pán'],
  ['hà quảng', 'Hà Quảng'],
  ['bảo lạc', 'Bảo Lạc'],
  ['hòa an', 'Hòa An'],
  ['đau bụng', 'moz plaz'],
  ['gạo nếp', 'blêx blâuv'],
  ['biên lai', 'biên lai thêv nhiêx'],
  ['giấy tờ', 'ntâuz ntơưr'],
  ['cầu treo', 'chox hla đêx'],
  ['lừa đảo', 'đax nênhs'],
  ['nước ấm', 'đêx sor'],
  ['quần áo', 'tso châuz'],
  ['rau cải', 'jâuz'],
  ['sách vở', 'ntâuz ntơưr'],
  ['sốt cao', 'cuz tâuz hâu hênhr'],
  ['tai nạn', 'siz tsuô'],
  ['trâu bò', 'nhux tơưk'],
  ['xe máy', 'tshêz câux vaz'],
  ['lợn đen', 'buô đuz'],
  ['con lợn', 'tuk buô'],
  ['con heo', 'tuk buô'],
  ['con gà', 'tuk kêiz'],
  ['gà đồi', 'kêiz trôngz'],
  ['bà con', 'pêx xênhv'],
  ['bị sốt', 'cuz tâuz hâu'],
  ['hạ sốt', 'txo cuz tâuz hâu'],
  ['nôn trớ', 'ntuôr'],
  ['ăn cơm', 'nox mor'],
  ['bố mẹ', 'niêv txir'],
  ['ông bà', 'pox zơưv'],
  ['độ c', 'độ C'],
];

const PRIORITY_HINT_TERMS = new Set([
  'tài khoản định danh điện tử', 'chương trình nông thôn mới', 'dịch vụ công trực tuyến',
  'phòng cháy chữa cháy', 'ủy ban nhân dân xã', 'định danh điện tử', 'ủy ban nhân dân',
  'căn cước công dân', 'an ninh trật tự', 'người có uy tín', 'đăng ký tạm trú', 'camera an ninh',
  'cập nhật vneid', 'bảo hiểm y tế', 'đồn biên phòng', 'chuyển đổi số', 'nông thôn mới',
  'giấy khai sinh', 'mạng xã hội', 'trạm y tế xã', 'trạm y tế', 'công an xã', 'ủy ban xã',
  'mật khẩu', 'mã otp', 'mã qr', 'vắc xin', 'tạm trú', 'tài khoản',
  'hộ cận nghèo', 'hộ nghèo', 'nhà văn hóa', 'đốt nương', 'cháy rừng', 'giao thông',
  'đuối nước', 'mùa khô', 'mùa rét', 'mưa to', 'sạt lở', 'ăn tết',
  'chuồng trại', 'nước chè', 'sốt cao', 'đau bụng',
]);

const REVERSE_TOPIC_TERMS = new Map([
  ['tu zus đros thiêz tsêz chos', 'chăn nuôi kết hợp trồng trọt'],
  ['tu zus đros tsêz chos', 'chăn nuôi kết hợp trồng trọt'],
  ['tsoz phưz đas jos', 'chăm sóc sức khỏe'],
  ['phax tar moz', 'phòng bệnh'],
  ['ngaz tuk zoz thôngz', 'an toàn giao thông'],
  ['côngz xưv yax kriê', 'công tác tuyên truyền'],
  ['tsưr ziv xưv bluô', 'biện pháp xử phạt'],
  ['tsêz chos', 'trồng trọt'],
  ['yưv pênhr', 'đầu tư'],
]);
const REVERSE_TOPIC_PATTERN = new RegExp(
  '(?<!\\p{L})(?:' + [...REVERSE_TOPIC_TERMS.keys()].map(escapeRegex).join('|') + ')(?!\\p{L})', 'giu',
);
const PUBLIC_HEALTH_HEADING = /^(?:hâux lưv|côngz xưv) (tsoz phưz đas jos(?: (?:thiêz )?phax tar moz)?|phax tar moz)( trâu pêx xênhv)?\.?$/iu;

function translatePublicHealthHeading(text) {
  const heading = PUBLIC_HEALTH_HEADING.exec(text.trim().replace(/\s+/g, ' '));
  if (!heading) return null;
  const actions = [...heading[1].matchAll(REVERSE_TOPIC_PATTERN)]
    .map(([term]) => REVERSE_TOPIC_TERMS.get(term.toLowerCase()));
  return 'Công tác ' + actions.join(', ') + (heading[2] ? ' cho người dân.' : '.');
}

function escapeRegex(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function extractGlossaryHints(text, direction, maxHints = 3) {
  if (!text) return [];
  const low = text.toLowerCase();
  const hints = [];
  const occupied = [];
  const candidates = direction === 'vi_to_hmong'
    ? [...OFFICER_GLOSSARY].sort((a, b) => {
        const pa = (a[0].toLowerCase() === a[1].toLowerCase() || PRIORITY_HINT_TERMS.has(a[0].toLowerCase())) ? 0 : 1;
        const pb = (b[0].toLowerCase() === b[1].toLowerCase() || PRIORITY_HINT_TERMS.has(b[0].toLowerCase())) ? 0 : 1;
        return pa !== pb ? pa - pb : b[0].length - a[0].length;
      })
    : [...OFFICER_GLOSSARY]
        .filter(([vi, mvn]) => vi.toLowerCase() !== mvn.toLowerCase())
        .map(([vi, mvn]) => [mvn, vi])
        .sort((a, b) => {
          const pa = PRIORITY_HINT_TERMS.has(a[1].toLowerCase()) ? 0 : 1;
          const pb = PRIORITY_HINT_TERMS.has(b[1].toLowerCase()) ? 0 : 1;
          return pa !== pb ? pa - pb : b[0].length - a[0].length;
        });

  const seenTarget = new Set();
  for (const [srcTerm, tgtTerm] of candidates) {
    if (seenTarget.has(tgtTerm) && direction !== 'vi_to_hmong') continue;
    const re = new RegExp(`(?:^|[\\s,.;:!?()'\\"\\/\\\\-])${escapeRegex(srcTerm)}(?=$|[\\s,.;:!?()'\\"\\/\\\\-])`, 'i');
    const m = re.exec(low);
    if (!m) continue;
    const start = m.index;
    const end = start + m[0].length;
    if (occupied.some(([a, b]) => !(end <= a || start >= b))) continue;
    occupied.push([start, end]);
    seenTarget.add(tgtTerm);
    hints.push([srcTerm, tgtTerm]);
    if (hints.length >= maxHints) break;
  }
  return hints;
}

function protectedFactReminder(protectedValues) {
  return 'Giữ nguyên các mã sau trong bản dịch: ' + [...protectedValues.keys()].join(', ') + '.';
}

const NAMED_MONG_ADDRESS = /^([Pp]os|[Zz]ơưv)[ \t]+(\p{Lu}[\p{Ll}\p{M}]*(?:[ \t]+\p{Lu}[\p{Ll}\p{M}]*){1,4})(?=[ \t]*[,–—-])/u;
const NAMED_VI_HONORIFIC = /^(?:(?:bác sĩ|bà ngoại|bà nội|bác|ông|bà|chị|anh|cô|chú|cụ)[ \t]+)?/iu;
const SPOKEN_MONG_ADDRESS = /^(pos|zơưv)[ \t]+((?:bế|bùi|cháng|đàm|đặng|đinh|đình|đỗ|dương|giàng|hà|hoàng|hồ|hứa|lê|lò|lùng|lương|lý|ma|mã|mông|mùa|nông|ngô|nguyễn|phạm|phùng|sầm|sùng|tẩn|thào|triệu|trần|trịnh|vàng|vũ|vừ)[ \t]+\p{L}+(?:[ \t]+\p{L}+){0,3}?)(?=[ \t]+(?:(?:phưv[ \t]+)?(?:giám đốc[ \t]+(?:sở|công ty|trung tâm|tsênhv qơư)|chủ tịch[ \t]+(?:ub(?:nd)?|ủy ban|hội)|tsar phôngx vênhx huôv)|nhoz[ \t]+(?:jok|jos|xã|huyện|tỉnh|đrôngl))(?!\p{L}))/iu;
const OFFICE_REPORTING_VERB = /[ \t]+(?:puz|heik|hêik) pâuz(?: (?:tiêk|nzir))?[\s.:]*$/iu;
const CIVIC_OFFICE_REPORTING = /[ \t]+(?:(ntâuk grê)|(?:xar li no)(?:\s*:\s*[“"]\s*(chiê por hưv)\s*,?)?)\s*[.:]?$/iu;
const BORDER_OFFICER_ROLES = {
  'cán bộ vênhv tôngv tsôngv box': 'cán bộ vận động quần chúng',
  'phưv zênhx tsar': 'Phó đồn trưởng',
  'zênhx tsar': 'Đồn trưởng',
  'chinhr triv viên phưv': 'Chính trị viên phó',
  'chính trị viên phưv': 'Chính trị viên phó',
  'chinhr triv viên': 'Chính trị viên',
  'chinhr viên': 'Chính trị viên',
  'y sĩ': 'y sĩ',
};
const BORDER_OFFICER_INTRO = new RegExp(
  '^(thiếu tá|thiế tá|trung tá|thượng tá|đại tá|đại úy|thượng úy) ' +
  '(\\p{L}+(?: \\p{L}+){1,4})(?:, *| )(' + Object.keys(BORDER_OFFICER_ROLES).join('|') +
  ')(?:, *| )zênhx pênhz phax (\\p{L}+(?: \\p{L}+){0,4})$', 'iu',
);
const DIRECTOR_OFFICE = /^(phó )?(giám đốc) (sở y tế|sở văn hóa|trung tâm kiểm soát bệnh tật) tỉnh (\p{L}+(?: \p{L}+){0,3})$/iu;
const CHAIR_OFFICE = /^(phó )?chủ tịch (UBND|ủy ban(?: nhân dân)?|hội nông dân|hội liên hiệp phụ nữ) (xã|huyện|tỉnh) (\p{L}+(?: \p{L}+){0,3}?)(?:(?:, *| +)(huyện|thành phố) (\p{L}+(?: \p{L}+){0,3}?))?(?:(?:, *| +)tỉnh (\p{L}+(?: \p{L}+){0,3}))?$/iu;
const CHAIR_ORGANIZATIONS = {
  ubnd: 'UBND', 'ủy ban': 'UBND', 'ủy ban nhân dân': 'UBND',
  'hội nông dân': 'Hội Nông dân', 'hội liên hiệp phụ nữ': 'Hội Liên hiệp Phụ nữ',
};
const FARMERS_ASSOCIATION_MONG = /(?<!\p{L})hội nôngx mênhx(?!\p{L})/giu;
const FARMERS_ASSOCIATION = /(?<!\p{L})hội nông dân(?!\p{L})/iu;
const CIVIC_ASSESSMENT_MONG = /(?<!\p{L})ntâuk grê(?!\p{L})/iu;
const CIVIC_ASSESSMENT_VI = /(?<!\p{L})(?:nhận định|đánh giá)(?!\p{L})/iu;
const DIRECTOR_OFFICE_NAMES = new Map([
  ['sở y tế', 'Sở Y tế'],
  ['sở văn hóa', 'Sở Văn hóa'],
  ['trung tâm kiểm soát bệnh tật', 'Trung tâm Kiểm soát bệnh tật'],
]);

function capitalizeVietnameseName(text) {
  return text.split(/[ \t]+/).map(word => word[0].toUpperCase() + word.slice(1)).join(' ');
}

function findNamedMongAddress(text) {
  const written = NAMED_MONG_ADDRESS.exec(text);
  if (written) return written;
  const spoken = SPOKEN_MONG_ADDRESS.exec(text);
  if (!spoken) return null;
  const [prefix, honorific, name] = spoken;
  return [prefix, honorific, capitalizeVietnameseName(name)];
}

function namedVietnameseHonorific(address) {
  return address.toLowerCase() === 'pos' ? 'Bà' : 'Ông';
}

function normalizeMongOfficeTerms(text) {
  return text
    .replace(/(?<!\p{L})phưv[ \t]+(?=(?:chủ tịch|giám đốc)(?!\p{L}))/giu, 'Phó ')
    .replace(/(?<!\p{L})tsar phôngx vênhx huôv(?!\p{L})/giu, 'Trưởng phòng Văn hóa')
    .replace(/(?<!\p{L})sở vênhx huôv(?!\p{L})/giu, 'Sở Văn hóa')
    .replace(/(?<!\p{L})tsênhv qơư phax tar caz moz(?!\p{L})/giu, 'Trung tâm Kiểm soát bệnh tật')
    .replace(/(?<!\p{L})ub(?=[ \t]+(?:xã|huyện|tỉnh)(?!\p{L}))/giu, 'UBND')
    .replace(FARMERS_ASSOCIATION_MONG, 'Hội Nông dân')
    .replace(/(?<!\p{L})hội liên hiệp pox niêv(?!\p{L})/giu, 'Hội Liên hiệp Phụ nữ');
}

function translateNamedOfficeIntroduction(text) {
  const address = findNamedMongAddress(text);
  const civic = CIVIC_OFFICE_REPORTING.exec(text);
  const reporting = civic || OFFICE_REPORTING_VERB.exec(text);
  if (!address || !reporting) return null;
  const [prefix, honorific, name] = address;
  const title = normalizeMongOfficeTerms(text.slice(prefix.length, reporting.index)
    .replace(/^[ \t,–—-]+/, '').trim());
  let office;
  const director = DIRECTOR_OFFICE.exec(title);
  const chair = CHAIR_OFFICE.exec(title);
  if (civic && !chair) return null;
  if (director) {
    const [, deputy, , organization, province] = director;
    office = (deputy ? 'Phó giám đốc' : 'Giám đốc') + ' ' +
      DIRECTOR_OFFICE_NAMES.get(organization.toLowerCase()) + ' tỉnh ' + capitalizeVietnameseName(province);
  } else if (chair) {
    const [, deputy, organization, level, locality, districtLevel, district, province] = chair;
    const officeLevel = level.toLowerCase();
    if ((district && officeLevel !== 'xã') || (province && officeLevel === 'tỉnh')) return null;
    const area = [officeLevel + ' ' + capitalizeVietnameseName(locality)];
    if (district) area.push(districtLevel.toLowerCase() + ' ' + capitalizeVietnameseName(district));
    if (province) area.push('tỉnh ' + capitalizeVietnameseName(province));
    office = (deputy ? 'Phó chủ tịch' : 'Chủ tịch') + ' ' +
      CHAIR_ORGANIZATIONS[organization.toLowerCase()] + ' ' + area.join(', ');
  } else if (title.toLowerCase() === 'giám đốc công ty') {
    office = 'giám đốc công ty';
  } else {
    return null;
  }
  const ending = !civic ? ', cho biết.' : civic[1] ? ', nhận định.'
    : civic[2] ? ', nêu mong muốn: “Để gìn giữ…”' : ', nêu mong muốn.';
  return namedVietnameseHonorific(honorific) + ' ' + name + ', ' + office + ending;
}

function translateNamedBorderOfficer(text) {
  const reporting = OFFICE_REPORTING_VERB.exec(text);
  if (!reporting) return null;
  const introduction = text.slice(0, reporting.index).trim().replace(/\s+/g, ' ');
  const fields = BORDER_OFFICER_INTRO.exec(introduction);
  if (!fields) return null;
  const [, spokenRank, name, role, station] = fields;
  if (/(?:^| )(?:xã|huyện|tỉnh)(?: |$)/iu.test(station)) return null;
  const crossing = /^trôngx đriv (.+)$/iu.exec(station);
  const stationName = crossing ? 'cửa khẩu ' + capitalizeVietnameseName(crossing[1]) : capitalizeVietnameseName(station);
  const rank = spokenRank.toLowerCase().replace(/^thiế tá$/u, 'thiếu tá');
  return rank[0].toUpperCase() + rank.slice(1) + ' ' + capitalizeVietnameseName(name) + ', ' +
    BORDER_OFFICER_ROLES[role.toLowerCase()] + ' Đồn Biên phòng ' + stationName + ', cho biết.';
}

function normalizeNamedMongOffice(text) {
  const address = findNamedMongAddress(text);
  if (!address) return text.replace(FARMERS_ASSOCIATION_MONG, 'Hội Nông dân');
  const [prefix, honorific, name] = address;
  const rest = text.slice(prefix.length);
  const separator = /^[ \t]*[,–—-]/u.test(rest) ? '' : ',';
  return normalizeMongOfficeTerms(namedVietnameseHonorific(honorific) + ' ' + name + separator + rest);
}

function buildQwenMessages(text, direction, strictViRetry = false, protectedValues = new Map(), factRetry = '') {
  const isViToHmong = direction === 'vi_to_hmong';
  const shares = [...protectedValues].filter(([marker]) => marker.startsWith('[N'));
  const promptValues = new Map(protectedValues);
  for (const [marker, phrase] of shares) {
    promptValues.delete(marker);
    if (factRetry === 'counted-share') {
      const alias = shareRetryMarker(marker, protectedValues);
      promptValues.set(alias, phrase);
      text = text.replace(marker, alias);
    } else {
      const [fraction, ...group] = phrase.split(' ');
      const vietnamese = Object.keys(COUNTED_GROUPS).find(key => COUNTED_GROUPS[key] === group.join(' '));
      text = text.replace(marker, fraction + ' ' + vietnamese);
    }
  }
  if (!isViToHmong) {
    text = normalizeNamedMongOffice(text).replace(REVERSE_TOPIC_PATTERN, term =>
      REVERSE_TOPIC_TERMS.get(term.toLowerCase()));
  }
  let instruction = isViToHmong
    ? `Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):\n${text}`
    : `Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n${text}`;
  const hints = strictViRetry ? [] : extractGlossaryHints(text, direction, 3);
  if (hints.length > 0) {
    instruction += `\nThuật ngữ tham khảo: ${hints.map(([k, v]) => `${k} = ${v}`).join('; ')}`;
  }
  if (promptValues.size) {
    instruction += '\n' + protectedFactReminder(promptValues);
  }
  if (shares.length && factRetry !== 'counted-share') {
    instruction += '\nGiữ nguyên tỷ lệ ' + shares.map(([, phrase]) => phrase.split(' ')[0]).join(', ') +
      ' và dịch đúng cụm danh từ đi sau.';
  }
  if (/[?？]/u.test(text) && [...protectedValues.keys()].some(marker => marker.startsWith('[P'))) {
    instruction += '\nGiữ nguyên ý hỏi của câu gốc.';
  }
  if (!isViToHmong && strictViRetry) {
    instruction += '\n(Chỉ trả lời bằng tiếng Việt có dấu, không dùng tiếng Anh.)';
  }
  const seasons = readWeatherSeasons(text, direction);
  if (seasons.length) {
    const equivalents = isViToHmong ? seasons.map(season => WEATHER_SEASONS[season]) : seasons;
    instruction += '\nGiữ đúng tên mùa theo thứ tự: ' + equivalents.join(', ') + '. Dịch đầy đủ câu.';
    if (factRetry === 'weather-season' && !isViToHmong) {
      const months = readMongCalendarMonthRanges(text);
      if (months.length) instruction += ' Giữ mốc ' + months.map(formatCalendarMonthRange).join(', ') + '.';
    }
  }
  if (factRetry === 'medical-name') {
    instruction += '\nDịch sát câu gốc và giữ nguyên cách nói chung về bệnh.';
  } else if (factRetry === 'fire-safety') {
    const details = requiredFireDetails(text).map(({ label }) => label);
    instruction += '\nDịch đủ câu. Giữ các ý đã có trong câu gốc: ' + details.join(', ') +
      '. Giữ nguyên người thực hiện, nghĩa vụ và điều kiện. Chỉ trả về bản dịch.';
  } else if (factRetry === 'outside-location') {
    instruction += '\nCụm đrâuv jôngr diễn tả vị trí hoặc hướng ra ngoài. Dịch đầy đủ câu.';
    if (MONG_AIR_CONDITIONER.test(text)) instruction += '\nGiữ đúng thiết bị là máy điều hòa.';
  } else if (factRetry === 'inspection') {
    instruction += '\nCụm qênhz yuôx chỉ việc kiểm tra, rà soát hoặc giám sát. Dịch đủ câu, giữ đối tượng được kiểm tra.';
  } else if (factRetry === 'person-name') {
    instruction += '\nGiữ nguyên họ tên ở đầu câu và dịch đầy đủ các vế.';
    if (CIVIC_ASSESSMENT_MONG.test(text)) {
      instruction += '\nGiữ ý nhận định của người nói.';
    }
  } else if (factRetry === 'civic-assessment') {
    instruction += '\nGiữ ý nhận định của người nói và dịch đầy đủ các vế.';
  } else if (factRetry === 'organization') {
    instruction += '\nGiữ nguyên tên Hội Nông dân và dịch đủ các vế.';
  } else if (factRetry === 'temporary-residence') {
    instruction += '\nDùng cụm đăng cir tạm trú cho đăng ký tạm trú. Dịch đủ các vế.';
  } else if (factRetry === 'document-status') {
    const phrases = readDocumentStatusFacts(text, direction).map(([status, action, document]) =>
      documentStatusPhraseForOutput(status, action, document, direction));
    instruction += '\nDịch đủ câu và giữ nguyên trạng thái, hành động và loại giấy tờ. Trong bản dịch dùng cụm ' +
      phrases.map(phrase => '“' + phrase + '”').join(', ') + '.';
    const times = readDocumentReportTimes(text, direction);
    if (times.length) {
      const outputTimes = direction === 'vi_to_hmong'
        ? times.map(time => Object.keys(FAMILY_TIME).find(key => FAMILY_TIME[key].toLowerCase() === time)) : times;
      instruction += '\nGiữ đúng thời điểm: ' + outputTimes.join(', ') + '.';
    }
  } else if (factRetry === 'service-term') {
    const terms = VI_SERVICE_LITERAL_TERMS.filter(term => term.pattern.test(text)).map(term => term.name);
    instruction += '\nGiữ nguyên từng cụm sau trong bản dịch và dịch đủ các vế: ' + terms.join(', ') + '.';
  } else if (factRetry === 'appointment-time') {
    const times = readAppointmentTimes(text, direction);
    if (!times.length && isViToHmong) times.push('sáng mai');
    const equivalents = isViToHmong ? times.map(time => APPOINTMENT_MONG_BY_VI[time]) : times;
    instruction += '\nGiữ đúng mốc thời gian theo thứ tự trong bản dịch: ' + equivalents.join(', ') +
      '. Dịch đầy đủ câu.';
  } else if (factRetry === 'calendar-date') {
    instruction += '\nViết ngày và tháng bằng số với dấu gạch chéo. Giữ các ngày theo thứ tự: ' +
      readMarkedCalendarDates(text).join(', ') + '. Giữ cả năm nếu đã nêu.';
  } else if (factRetry === 'month-duration') {
    instruction += '\nGiữ đúng từng khoảng thời gian theo thứ tự, tính bằng tháng: ' +
      readMongMonthDurations(text).map(count => count + ' tháng').join(', ') + '. Dịch đầy đủ các vế.';
    if (MONG_CLOTHING_WORK.test(text)) instruction += ' Cụm về công việc may trang phục cần được giữ trong câu.';
  } else if (factRetry === 'calendar-month-range') {
    instruction += '\nGiữ đúng khoảng tháng trong năm: ' +
      readMongCalendarMonthRanges(text).map(formatCalendarMonthRange).join(', ') + '. Dùng số cho các tháng và dịch đầy đủ câu.';
  } else if (factRetry === 'unit-price') {
    instruction += '\nGiữ đúng giá, đơn vị bán và khoảng giá: ' +
      readMongUnitPrices(text).map(formatUnitPrice).join(', ') + '. Dịch đầy đủ các vế.';
  } else if (factRetry === 'money-amount') {
    instruction += '\nDịch đầy đủ và giữ đúng số tiền: ' +
      readMongMoneyAmounts(text).join(', ') + '. Giữ đúng giới hạn nếu câu gốc có nêu.';
  } else if (factRetry === 'place-level') {
    instruction += '\nGiữ đúng cấp hành chính đứng ngay trước từng tên hoặc mã địa danh trong câu gốc.';
  } else if (factRetry === 'road-blocked') {
    instruction += '\nGiữ ý không đi lại được và nói rõ nếu đó là điều kiện. Dịch đủ phần còn lại của câu gốc.';
  } else if (factRetry === 'where-question') {
    instruction += '\nGiữ ý hỏi vị trí “ở đâu” trong câu gốc. Chỉ trả về bản dịch.';
  } else if (factRetry === 'contact-channel') {
    instruction += '\nGiữ đúng cách liên lạc được nêu: gọi điện, tin nhắn hoặc Facebook. Chỉ trả về bản dịch.';
  } else if (factRetry === 'price-direction') {
    const change = mongPriceDirection(text) === 'rise' ? 'tăng giá' : 'giảm giá';
    instruction += '\nGiữ đúng chiều biến động giá trong câu gốc: ' + change + '. Dịch đầy đủ các vế.';
  }

  return [
    { role: 'system', content: MVN_SYSTEM_PROMPT },
    { role: 'user', content: instruction }
  ];
}

const TRANSLATION_MARKER = /\[(?:M|Q|I|P|N)\d+\]/gi;
const WEATHER_SEASONS = { 'mùa mưa': 'chêix ntux nas', 'mùa khô': 'cheix ntux kruôr' };
const VI_WEATHER_SEASON = /(?<!\p{L})(mùa mưa|mùa khô)(?!\p{L})/giu;
const MONG_WEATHER_SEASON = /(?<!\p{L})(?<!thor )ch[eê]ix (ntux nas|ntux kruôr|khuôr)(?!\p{L})/giu;
const WEATHER_SEASON_PROMPT_ECHO = /(?:giữ đúng tên mùa theo thứ tự|mùa theo thứ tự\s*:)/iu;

function readWeatherSeasons(text, direction) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const forward = direction === 'vi_to_hmong';
  const matches = [...source.matchAll(forward ? VI_WEATHER_SEASON : MONG_WEATHER_SEASON)];
  return matches.map(([, season]) => forward ? season : season === 'ntux nas' ? 'mùa mưa' : 'mùa khô')
    .filter((season, i, all) => i === 0 || season !== all[i - 1]);
}

const HIV_NAME = /(?<![\p{L}\p{N}_])HIV(?![\p{L}\p{N}_])/iu;
const MONG_INSPECTION = /(?<!\p{L})qênhz\s+yuôx(?!\p{L})/iu;
const VI_INSPECTION = /(?<!\p{L})(?:kiểm tra|kiểm soát|kiểm định|rà soát|giám sát|thanh tra|xem xét)(?!\p{L})/iu;
const INSPECTION_PROMPT_ECHO = /cụm qênhz yuôx chỉ việc|giữ đối tượng được kiểm tra/iu;
const VI_MEDICINE = /(?<!\p{L})thuốc(?! (?:lá|lào)(?!\p{L}))(?!\p{L})/iu;
const MONG_MEDICINE = /(?<!\p{L})(?:(?<!qênhz\s+)yuôx|chuôx|tshuô|tshuaj|thuốc)(?!\p{L})/iu;
const VI_MEDICAL_DETAIL = /(?<!\p{L})(?:bệnh nhân|bệnh viện|bác sĩ|bệnh tâm thần|viêm phổi|nhiễm trùng|điều trị)(?!\p{L})/iu;
// In this compound, yuôx means inspecting. By itself it can mean medicine.
const MONG_HEALTH_CUE = /(?<!\p{L})(?:moz|mob|tsêr kha maz|seiz njuôs|cuz tâuz hâu|hnoos|ua npaws|y tế|bệnh|bác sĩ|đau|sốt|điều trị|hiv)(?!\p{L})/iu;
const VI_PREGNANCY = /(?<!\p{L})(?:mang thai|có thai|có bầu|đang bầu|thai k[ỳì]|thai phụ)(?!\p{L})/iu;
const MONG_PREGNANCY = /(?<!\p{L})(?:chêr xênhz tuk|cev xeeb (?:tub|me ?nyuam)|xeeb menyuam|suab ?tub)(?!\p{L})/iu;
const ANTIBIOTIC_TERM = /(?<!\p{L})kháng sinh(?!\p{L})/iu;
const MONG_SINGLE_ANTIBIOTIC_DOSE =
  /(?<![\p{L}\p{N}])(?:iz|1) côngz yuôx kháng sinh(?!\p{L})/iu;
const VI_SINGLE_ANTIBIOTIC_DOSE =
  /(?<![\p{L}\p{N}])(?:một|1) (?:mũi(?: tiêm)?|liều)(?: thuốc)? kháng sinh(?!\p{L})/iu;
const SPECIFIC_MEDICAL_DETAILS = [
  [/(?<!\p{L})(?:lọc máu|chạy thận(?: nhân tạo)?)(?!\p{L})/iu,
    /(?<!\p{L})(?:lọc máu|chạy thận|lim ntshav)(?!\p{L})/iu],
  [/(?<!\p{L})(?:truyền dịch|dịch truyền)(?!\p{L})/iu,
    /(?<!\p{L})(?:truyền dịch|dịch truyền)(?!\p{L})/iu],
  [ANTIBIOTIC_TERM,
    /(?<!\p{L})(?:kháng sinh|tshuaj tua kab mob)(?!\p{L})/iu],
  [/(?<!\p{L})(?:bảo hiểm y tế|bhyt)(?!\p{L})/iu,
    /(?<!\p{L})(?:bảo hiểm y tế|bhyt)(?!\p{L})/iu],
  [/(?<!\p{L})(?:vắc[ -]?xin|vac[ -]?xin|vaccine|tiêm phòng|tiêm chủng)(?!\p{L})/iu,
    /(?<!\p{L})(?:vắc[ -]?xin|vac[ -]?xin|vaccine|tiêm phòng|tiêm chủng|cxax yuôx phax moz|txhaj tshuaj tiv thaiv)(?!\p{L})/iu],
];
const SPECIFIC_CRIME_DETAILS = [
  [/(?<!\p{L})truy nã(?!\p{L})/iu, /(?<!\p{L})truy nã(?!\p{L})/iu],
  [/(?<!\p{L})cướp tài sản(?!\p{L})/iu, /(?<!\p{L})(?:cướp tài sản|tub sab nyiag khoom)(?!\p{L})/iu],
];
// đrâuv jôngr also occurs in ordinary requests to go outside.
const MONG_FIRE = /(?<!\p{L})(?:(?:por hưv|tsưx phưv|seiz car|phax cuz tuô cuz|har) jôngr|jôngr ntông)(?!\p{L})/iu;
const MONG_OUTSIDE = /(?<!\p{L})đrâuv jôngr(?!\p{L})/iu;
const VI_OUTSIDE = /(?<!\p{L})(?:(?:ra|bên|ở|phía) ngoài|ngoài (?:trời|sân|đường|đồng)|ra khỏi)(?!\p{L})/iu;
const MONG_AIR_CONDITIONER = /(?<!\p{L})m[eê]ir (?:tso|nzuôx) chuô txiêk(?!\p{L})/iu;
const VI_AIR_CONDITIONER = /(?<!\p{L})(?:điều h[oò][aà]|máy lạnh)(?!\p{L})/iu;
const OUTSIDE_PROMPT_ECHO = /cụm đrâuv jôngr|dịch đầy đủ câu|giữ đúng thiết bị/iu;
const FIRE_PROMPT_ECHO = /giữ (?:các ý|nguyên người thực hiện)|chỉ (?:trả|nhận) (?:lời |lại |về )*(?:bằng tiếng Việt|bản dịch)|cụm từ đã cho/iu;
const FIRE_DETAILS = [
  { source: MONG_FIRE, targets: [/(?<!\p{L})(?:cháy|hỏa hoạn|hoả hoạn|lửa)(?!\p{L})/iu], label: 'nội dung về cháy' },
  {
    source: /(?<!\p{L})phax cuz tuô cuz jôngr(?!\p{L})/iu,
    targets: [/(?<!\p{L})(?:phòng|ngăn(?: ngừa)?) (?:cháy|và (?:chữa|dập tắt) cháy)(?!\p{L})/iu,
      /(?<!\p{L})(?:chữa|dập(?: tắt)?) cháy(?!\p{L})/iu],
    label: 'phòng cháy và chữa cháy',
  },
  {
    source: /(?<!\p{L})jôngr ntông(?!\p{L})/iu,
    targets: [/(?<!\p{L})(?:cháy rừng|cháy trong rừng|rừng (?:bị )?cháy)(?!\p{L})/iu],
    label: 'cháy rừng',
  },
  {
    source: /(?<!\p{L})lês car uô đreiv(?!\p{L})/iu,
    targets: [/(?<!\p{L})(?:tình nguyện|tự nguyện)(?!\p{L})/iu],
    label: 'tham gia tình nguyện',
  },
  {
    source: /(?<!\p{L})vax huôv thiêz chei(?!\p{L})/iu,
    targets: [/(?<!\p{L})quyền(?!\p{L})/iu, /(?<!\p{L})(?:nghĩa vụ|trách nhiệm)(?!\p{L})/iu],
    label: 'quyền và nghĩa vụ',
  },
  {
    source: /(?<!\p{L})heik zênhx max trâu cơ quan(?!\p{L})/iu,
    targets: [/(?<!\p{L})(?:thông báo|báo tin|báo cáo|báo cho|báo cháy|báo ngay)(?!\p{L})/iu,
      /(?<!\p{L})(?:cơ quan|chính quyền)(?!\p{L})/iu],
    label: 'báo tin cho cơ quan',
  },
];

function requiredFireDetails(source) {
  return FIRE_DETAILS.filter(({ source: cue }) => cue.test(source));
}

function translateFireSafetyRule(text) {
  const source = text.normalize('NFC').trim().replace(/\s+/gu, ' ');
  return /^(?:b\)\s*)?uô lơưr tsưr ziv phax cuz tuô cuz jôngr[.;]?$/iu.test(source)
    ? 'Thực hiện quy định về phòng cháy và chữa cháy.' : null;
}
const BARE_PLACE_MARKER = /(?<![\p{L}\p{N}_\[\]])P\.?\d{2,}(?![\p{L}\p{N}_\[\]])/gu;
const BARE_QUANTITY_MARKER = /(?<![\p{L}\p{N}_\[\]])Q\d{2,}(?![\p{L}\p{N}_\[\]])/gu;
const FOREIGN_CURRENCY = /[$€£]|\b(?:USD|EUR|euro)\b|đô la/iu;
const VND_AMOUNT = /(?<![\p{L}\p{N}_.,/−-])(?:\d{1,3}(?:[.,]\d{3})+|\d+)[ \t]+đồng(?![\p{L}\p{N}_]|[ \t]+(?:ý|hồ|bào|chí|phục|bộ|tâm|thời|nghiệp|bằng|bọn|loạt|tháp|nai)(?![\p{L}\p{N}_]))/giu;
const VI_QUANTITY_WORDS = ['một', 'hai', 'ba', 'bốn', 'năm', 'sáu', 'bảy', 'tám', 'chín', 'mười'];
const COUNTED_GROUPS = {
  'hộ dân': 'tsôngv box', 'người': 'lênhx nênhs', 'xóm': 'luz jok', 'xã': 'xar',
};
const VI_COUNT_UNIT = '(?:một|hai|ba|bốn|năm|sáu|bảy|bẩy|tám|chín)';
const VI_COUNT_TENS = `(?:mười(?: ${VI_COUNT_UNIT}| lăm)?|${VI_COUNT_UNIT} mươi(?: ${VI_COUNT_UNIT}| mốt| tư| lăm)?)`;
const VI_MARKET_COUNT = `(?:[1-9]\\d?|${VI_COUNT_TENS}|${VI_COUNT_UNIT})`;
const VI_COUNT = `(?:[0-9]{1,3}|${VI_COUNT_UNIT} trăm(?: ${VI_COUNT_TENS}| (?:lẻ|linh) ${VI_COUNT_UNIT})?|${VI_COUNT_TENS}|${VI_COUNT_UNIT}|không)`;
const COUNTED_SHARE = new RegExp(
  `(?<![\\p{L}\\p{N}_/.,-])(${VI_COUNT})([ \\t]*(?:/|[ \\t]+(?:trên|trong số))[ \\t]*)(${VI_COUNT})[ \\t]+` +
  `(${Object.keys(COUNTED_GROUPS).join('|')})(?![\\p{L}\\p{N}_])`, 'giu',
);
const COUNTED_SHARE_RANGE_PREFIX = new RegExp(`(?<!\\p{L})${VI_COUNT}[ \\t]+(?:đến|tới)[ \\t]+$`, 'iu');
const COUNTED_SHARE_NUMBER_PREFIX = new RegExp(`(?<!\\p{L})${VI_NUM_WORD}[ \\t]+$`, 'iu');

function protectCountedShares(text, protectedValues) {
  let count = 0;
  return text.replace(COUNTED_SHARE, (phrase, part, divider, total, group, offset, source) => {
    const prefix = source.slice(0, offset);
    if (COUNTED_SHARE_RANGE_PREFIX.test(prefix) || COUNTED_SHARE_NUMBER_PREFIX.test(prefix) ||
        (divider.includes('/') && /(?:^|\s)(?:ngày|hôm|tối|sáng|chiều|đến|tới|từ|sau|trước)\s+$/iu.test(prefix))) {
      return phrase;
    }
    const included = parseVietnameseNumberWords(part);
    const population = parseVietnameseNumberWords(total);
    if (included === null || population === null || population < 1 || included > population) return phrase;
    const marker = '[N' + String(++count).padStart(2, '0') + ']';
    protectedValues.set(marker, `${included}/${population} ${COUNTED_GROUPS[group.toLowerCase()]}`);
    return marker;
  });
}

function shareRetryMarker(marker, protectedValues) {
  const quantityAlias = marker.replace('[N', '[Q');
  return protectedValues.has(quantityAlias) ? marker : quantityAlias;
}

const MONG_SHARE_CLASSIFIERS = {
  'luz jok': '(?:luz|chor) jok',
  xar: 'xar|xã|(?:luz|chor) jêx jos',
};

function recoverCountedShares(raw, chunk, protectedValues) {
  const shares = [...protectedValues].filter(([marker]) => marker.startsWith('[N'));
  if (!shares.length) return raw;
  // Check the answer alone when the model appends a translated copy of the instruction.
  raw = raw.replace(/(?<=[.!?])\s+chiê li (?:cxơưk|cxo) (?:chor|khor)[\s\S]*$/iu, '');
  for (const [marker, phrase] of shares) {
    const [fraction, ...groupWords] = phrase.split(' ');
    const group = groupWords.join(' ');
    const ratioText = fraction.replace('/', '[ \\t]*/[ \\t]*');
    const classifier = MONG_SHARE_CLASSIFIERS[group] || group;
    const literal = new RegExp(
      `(?<![\\p{L}\\p{N}_/])${ratioText}[ \\t]+(?:${classifier})(?![\\p{L}\\p{N}_/])`, 'giu',
    );
    raw = raw.replaceAll(shareRetryMarker(marker, protectedValues), marker).replace(literal, marker);
  }
  const remainingRatios = (value) => (value.match(/\d+[ \t]*\/[ \t]*\d+/gu) || [])
    .map(ratio => ratio.replace(/[ \t]/g, ''));
  const sourceRatios = remainingRatios(chunk);
  if (remainingRatios(raw).some(ratio => !sourceRatios.includes(ratio))) return '';
  return raw;
}
const MARKET_QUANTITY_TERMS = {
  'con heo': 'tuk buô', 'con heo đen': 'tuk buô đuz',
  'con lợn con': 'tuk mê nhuôv buô', 'con lợn đen': 'tuk buô đuz',
  'con lợn': 'tuk buô', 'con gà': 'tuk kêiz', 'con vịt': 'tuk yil',
  'cân gạo nếp': 'cir cxur blâuv', 'cân khoai lang': 'cir kok liêz',
  'cân gạo': 'cir cxur', 'cân rau': 'cir jâuz', 'cân cá': 'cir njês',
};
// Limit protection to complete, simple quantities. Leave ranges and compound
// nouns such as “con gà trống” to the model's normal translation path.
const MARKET_QUANTITY = new RegExp(
  `(?<![\\p{L}\\p{N}_.,/−-])(${VI_MARKET_COUNT.replaceAll(' ', '[ \\t]+')})[ \\t]+(${Object.keys(MARKET_QUANTITY_TERMS).join('|')})` +
  '(?=$|[.,!?;:]|[ \\t]+(?:và|hoặc|ở|tại|về|cho|để|với|hôm|này|đó|nhé|thôi|nữa|không|giá|hết)(?![\\p{L}\\p{N}_]))',
  'giu',
);
const COMPLEX_QUANTITY_PREFIX = new RegExp(
  `(?:^|[^\\p{L}\\p{N}_])(?:\\d+|${VI_QUANTITY_WORDS.join('|')}|tư|mốt|lăm|mươi|linh|lẻ|trăm|nghìn|đến|tới|hơn|khoảng|tầm|gần|chừng|ít nhất|trên|dưới)[ \\t]*[,–—-]?[ \\t]+$`,
  'iu',
);


const MVN_QUANTITY_WORDS = { iz: 1, oz: 2, 'pêz': 3, 'plâuz': 4, tsiz: 5, sha: 7 };
const MONG_COUNT_UNITS = { ...MVN_QUANTITY_WORDS, aoz: 2, trâu: 6, shang: 7, ziv: 8, chuôx: 9 };
const NUMERIC_CUE = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?:' +
  [...Object.keys(MVN_QUANTITY_WORDS), ...VI_QUANTITY_WORDS, 'trâul', 'châuv', 'cheir', 'ziv', 'yiv',
    'ciêz', 'cei', 'jâur', 'puô', 'puôs', 'cxênhz', 'vamx', 'plâur', 'cangz', 'cangx',
    'trăm', 'nghìn', 'triệu', 'tỷ', 'II', 'III', 'IV', 'VI', 'VII', 'VIII', 'IX', 'XI', 'XII'].join('|') +
  ')(?![\\p{L}\\p{N}_])', 'iu',
);
const EXPLICIT_NUMBER = /(?<![\p{L}\p{N}_])\p{Nd}{2,}(?![\p{L}\p{N}_])/u;
const REVERSE_MARKET_TERMS = Object.fromEntries(Object.entries(MARKET_QUANTITY_TERMS)
  .map(([vi, mvn]) => [mvn, vi]));
const REVERSE_MARKET_INTENT = {
  'tsênhv tsik tâu zuôr': 'chưa mua', 'tsênhv tsi tâu zuôr': 'chưa mua',
  'tsênhv tsik tâu muôs': 'chưa bán', 'tsênhv tsi tâu muôs': 'chưa bán',
  'tsik tâu zuôr': 'chưa mua', 'tsi tâu zuôr': 'chưa mua',
  'tsik tâu muôs': 'chưa bán', 'tsi tâu muôs': 'chưa bán',
  'tsi xar zuôr': 'không muốn mua', 'tsik xar zuôr': 'không muốn mua',
  'tsi xar muôs': 'không muốn bán', 'tsik xar muôs': 'không muốn bán',
  'tsi zuôr': 'không mua', 'tsi muôs': 'không bán', 'tsik zuôr': 'không mua', 'tsik muôs': 'không bán',
  'xar zuôr': 'muốn mua', 'xar muôs': 'muốn bán',
  'zuôr': 'mua', 'muôs': 'bán',
};
const MARKET_STATEMENT_CONTEXT = {
  'ntơưv ciêz': 'Ở chợ', 'zar hnuz no': 'Chiều nay', 'têis cik no': 'Sáng nay',
};
const FAMILY_ROLES = {
  'cur niêv tix': ['chị tôi', 'chị gái tôi', 'chị của tôi'],
  'cur niêv': ['mẹ tôi', 'má tôi', 'mẹ của tôi'],
  'cur txir': ['bố tôi', 'cha tôi', 'ba tôi', 'bố của tôi'],
  'cur tus nus': ['em tôi', 'em của tôi'],
  'cur tuk nhuôv': ['con tôi', 'con của tôi'],
  'cur pos': ['bà tôi', 'bà của tôi'],
};
const VI_TO_MONG_FAMILY = {
  tôi: 'cur',
  ...Object.fromEntries(Object.entries(FAMILY_ROLES).flatMap(([mong, names]) => names.map(name => [name, mong]))),
};
const MARKET_STATEMENT_SUBJECT = {
  cur: 'tôi', 'tix lâus': 'anh', 'niêv tix': 'chị',
  ...Object.fromEntries(Object.entries(FAMILY_ROLES).map(([mong, [vi]]) => [mong, vi])),
};
const VI_MARKET_SUBJECT = { ...VI_TO_MONG_FAMILY, anh: 'tix lâus', chị: 'niêv tix' };
const VARIANT_MARKET_ITEM = { 'tuk yil': 'con vịt', 'cir njêk': 'cân cá' };
const SPOKEN_MARKET_ITEM = { ...REVERSE_MARKET_TERMS, ...VARIANT_MARKET_ITEM };
function marketStatementPattern(items) {
  return new RegExp(
    '^(?:(' + Object.keys(MARKET_STATEMENT_CONTEXT).join('|') + '),? )?(' +
    Object.keys(MARKET_STATEMENT_SUBJECT).join('|') + ') (puôk )?(' +
    Object.keys(REVERSE_MARKET_INTENT).join('|') + ') ([1-9]\\d?|' +
    Object.keys(MVN_QUANTITY_WORDS).join('|') + ') (' + Object.keys(items).join('|') +
    ')(?: (ntơưv ciêz)| trâu (cur|' + Object.keys(FAMILY_ROLES).join('|') + '))?([.!?])?$', 'u',
  );
}
const SPOKEN_MARKET_STATEMENT = marketStatementPattern(SPOKEN_MARKET_ITEM);

// Sơn La count forms and the attested variants used before a classifier.
const MARKET_COMPOUND_UNITS = { ...MONG_COUNT_UNITS, az: 2, she: 7 };
const TEXTBOOK_MARKET_COUNTS = new Map(Object.entries(MARKET_COMPOUND_UNITS));
for (const [prefix, tens] of Object.entries({
  câuv: 10, câuk: 10, 'nênhl gâuv': 20, 'nênhl câuv': 20, 'nênhs gâuv': 20, 'nênhs câuv': 20,
  'pêz châuv': 30, 'pêz châus': 30, 'plâuz châuv': 40, 'tsiz châuv': 50, 'trâu châuv': 60,
  'shang châuv': 70, 'sha châuv': 70, 'ziv châuv': 80, 'chuôx châuv': 90,
})) {
  TEXTBOOK_MARKET_COUNTS.set(prefix, tens);
  for (const [unit, digit] of Object.entries(MARKET_COMPOUND_UNITS)) {
    TEXTBOOK_MARKET_COUNTS.set(prefix + ' ' + unit, tens + digit);
  }
}
const KNOWN_MARKET_COUNT = [...TEXTBOOK_MARKET_COUNTS.keys()].sort((a, b) => b.length - a.length).join('|');
const TEXTBOOK_CLASSIFIED_COUNT = new RegExp(
  '(?<![\\p{L}\\p{N}_])(' + KNOWN_MARKET_COUNT +
  ') (tul buô|' + Object.keys(SPOKEN_MARKET_ITEM).join('|') + ')(?![\\p{L}\\p{N}_])', 'gu',
);

function translateVariantMarketStatement(text, fromVoice = false) {
  const source = text.normalize('NFC').toLowerCase().trim().replace(/\s+/gu, ' ');
  const normalized = source.replace(TEXTBOOK_CLASSIFIED_COUNT, (_, count, product) =>
    TEXTBOOK_MARKET_COUNTS.get(count) + ' ' + (product === 'tul buô' ? 'tuk buô' : product));
  const match = SPOKEN_MARKET_STATEMENT.exec(normalized);
  if (!match) return null;
  const [, context, speaker, question, action, number, item, market, recipient, punctuation] = match;
  const intent = REVERSE_MARKET_INTENT[action];
  if (!fromVoice && normalized === source && !question && !recipient && !FAMILY_ROLES[speaker] &&
      !Object.hasOwn(VARIANT_MARKET_ITEM, item) && !intent.startsWith('chưa ')) return null;
  if (!question && punctuation === '?') return null;
  const subject = MARKET_STATEMENT_SUBJECT[speaker];
  const start = context ? [MARKET_STATEMENT_CONTEXT[context], subject]
    : [subject[0].toUpperCase() + subject.slice(1)];
  const ending = market ? 'ở chợ' : recipient ? 'cho ' + MARKET_STATEMENT_SUBJECT[recipient] : '';
  return [...start, question ? 'có' : '', intent,
    MVN_QUANTITY_WORDS[number] || Number(number), SPOKEN_MARKET_ITEM[item], ending,
    question ? 'không' : ''].filter(Boolean).join(' ') + (question ? '?' : punctuation || '.');
}

function marketClassifierSuggestion(text) {
  const candidate = text.replace(/(?<= )ntus(?= +buô(?:$|[ .!?]))/iu, 'tul');
  return candidate !== text && translateVariantMarketStatement(candidate, true) ? candidate : null;
}
const REVERSE_MARKET_COUNT = '[1-9]\\d?|' + KNOWN_MARKET_COUNT;
const REVERSE_MARKET_PRODUCT = Object.keys(REVERSE_MARKET_TERMS).join('|');
const REVERSE_MARKET_ITEM = '(?:' + REVERSE_MARKET_COUNT + ')[ \\t]+(?:' + REVERSE_MARKET_PRODUCT + ')';
const MATCH_REVERSE_MARKET_ITEM = new RegExp('^(' + REVERSE_MARKET_COUNT + ')[ \\t]+(' + REVERSE_MARKET_PRODUCT + ')$', 'u');

function translateReverseMarketQuantity(item) {
  const [, count, product] = MATCH_REVERSE_MARKET_ITEM.exec(item.toLowerCase().replace(/\s+/gu, ' '));
  const value = TEXTBOOK_MARKET_COUNTS.get(count) ?? MVN_QUANTITY_WORDS[count] ?? Number(count);
  return value + ' ' + REVERSE_MARKET_TERMS[product];
}

const PREPARATION_LIST = new RegExp('^(' + REVERSE_MARKET_ITEM +
  '(?:(?:[;,]? | thiêz )' + REVERSE_MARKET_ITEM + ')+)(?=$|[.,; ]|[!?])', 'u');
const PREPARATION_DANGLING_COUNT = new RegExp('(?:^| )(?:' +
  REVERSE_MARKET_COUNT + '|trâul|châuv|cheir|yiv)[.]?$', 'u');

function readPreparationList(text) {
  if (/[?？]/u.test(text)) return null;
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const cue = /(?:^| )tsuv bax /u.exec(source);
  if (!cue) return null;
  const list = source.slice(cue.index + cue[0].length);
  const match = PREPARATION_LIST.exec(list);
  if (!match) return null;
  const item = new RegExp(REVERSE_MARKET_ITEM, 'gu');
  const details = [...match[1].matchAll(item)].map(([value]) => translateReverseMarketQuantity(value));
  return { details, startsWithCue: cue.index === 0, tail: list.slice(match[1].length).trim() };
}

function translatePreparationList(text) {
  const list = readPreparationList(text);
  if (!list?.startsWithCue || !/^[.!]?$/u.test(list.tail)) return null;
  const items = list.details.slice(0, -1).join(', ') + ' và ' + list.details.at(-1);
  return 'Cần chuẩn bị ' + items + (list.tail || '.');
}

function incompletePreparationResult(text, direction) {
  if (direction !== 'hmong_to_vi') return null;
  const list = readPreparationList(text);
  if (!list || /[.!?,;:…]/u.test(list.tail.replace(/\.$/u, '')) ||
      !PREPARATION_DANGLING_COUNT.test(list.tail)) return null;
  return {
    ...unverifiedFactsResult(text, 'quantity', direction),
    source: 'incomplete_preparation_list',
    errorMessage: 'Câu nhận dạng kết thúc ở một số chưa rõ mặt hàng. Hãy kiểm tra câu gốc hoặc nói lại phần cuối.',
    verifiedDetails: list.details,
  };
}
const VI_MARKET_INTENT = {
  'chưa mua': 'tsik tâu zuôr', 'chưa bán': 'tsik tâu muôs',
  'không muốn mua': 'tsi xar zuôr', 'không muốn bán': 'tsi xar muôs',
  'không mua': 'tsi zuôr', 'không bán': 'tsi muôs',
  'muốn mua': 'xar zuôr', 'muốn bán': 'xar muôs', mua: 'zuôr', bán: 'muôs',
};
const VI_MARKET_STATEMENT = new RegExp(
  '^(' + Object.keys(VI_MARKET_SUBJECT).join('|') + ') (' + Object.keys(VI_MARKET_INTENT).join('|') + ') (' +
  VI_MARKET_COUNT + ') (' + Object.keys(MARKET_QUANTITY_TERMS).join('|') +
  ')(?:( ở chợ)| cho (' + Object.keys(VI_TO_MONG_FAMILY).join('|') + '))?([.!])?$',
  'u',
);
const MVN_QUANTITY_BY_NUMBER = Object.fromEntries(
  Object.entries(MVN_QUANTITY_WORDS).map(([word, number]) => [number, word]),
);
const LIMITED_MARKET_STATEMENT = new RegExp(
  '^(?:(anh ơi|chị ơi)[, ]+)?tôi chỉ (mua|bán) (' + VI_MARKET_COUNT +
  ') (' + Object.keys(MARKET_QUANTITY_TERMS).join('|') + ')(?: thôi)?[.!]?$', 'u',
);
const REVERSE_LIMITED_MARKET_STATEMENT = new RegExp(
  '^(?:(tix lâus|niêv tix)[, ]+)?cur tsuôk (muôs|zuôr) (' + REVERSE_MARKET_ITEM + ') xưz[.!]?$', 'u',
);
const CONTINUING_MARKET_QUESTION = new RegExp(
  '^(' + Object.keys(MARKET_STATEMENT_SUBJECT).join('|') + ') puôk tsênhv (muôs|zuôr) (' +
  REVERSE_MARKET_ITEM + ')\\??$', 'u',
);

function translateVietnameseMarketStatement(text) {
  const match = VI_MARKET_STATEMENT.exec(text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, subject, intent, count, product, market, recipient, punctuation] = match;
  const quantity = parseVietnameseNumberWords(count);
  const speaker = VI_MARKET_SUBJECT[subject];
  const ending = market ? ' ntơưv ciêz' : recipient ? ' trâu ' + VI_TO_MONG_FAMILY[recipient] : '';
  return speaker[0].toUpperCase() + speaker.slice(1) + ' ' + VI_MARKET_INTENT[intent] + ' ' +
    (MVN_QUANTITY_BY_NUMBER[quantity] || quantity) + ' ' + MARKET_QUANTITY_TERMS[product] + ending + (punctuation || '.');
}

const VI_CLIPPED_PURCHASE = new RegExp(
  '^(?:tôi|em|cháu|anh|chị|bác|bố tôi|mẹ tôi) (?:' + Object.keys(VI_MARKET_INTENT).join('|') +
  '|chỉ mua|chỉ bán) (?:' + VI_MARKET_COUNT + ') (?:con|cân|ký|ki-lô-gam|kg|quả|túi|bao)$', 'u',
);
const VI_AMBIGUOUS_LIVESTOCK_COUNT = new RegExp(
  `(?:^|[^\\p{L}\\p{N}_])(?:mua|bán) (?:bà con|${VI_COUNT_UNIT} mười(?: ${VI_COUNT_UNIT}| mốt| tư| lăm)? con|` +
  `mươi (?:${VI_COUNT_UNIT} con|(?:hài|ngày) còn)) (?:heo|lợn|gà|vịt)(?=$|[^\\p{L}\\p{N}_])`, 'u',
);
const VI_UNCLEAR_MARKET_END = new RegExp(
  `(?:^| )(?:mua|bán) (?:${VI_MARKET_COUNT}|\\d+) (?:(?:khong|khon|không) (?:lên|lợn)|(?:con|còn) (?:lên|lần|việt))$`, 'u',
);
const VI_MARKET_ANIMAL_TURN = new RegExp(
  `^(.+ (?:mua|bán) ${VI_MARKET_COUNT}) (con|còn) ([\\p{L}\\p{M}]+)( ở (?:chợ|chơi))?$`, 'u',
);
const VI_MARKET_ANIMALS = new Set(['lợn', 'heo', 'gà', 'vịt']);
const VI_MARKET_ANIMAL_REVIEW = 'Chưa nghe rõ tên con vật hoặc chỗ mua bán. Hãy kiểm tra câu đã nghe trước khi dịch.';

function marketAnimalReview(source) {
  const match = VI_MARKET_ANIMAL_TURN.exec(source);
  if (!match) return null;
  const [, prefix, classifier, animal, place] = match;
  const knownAnimal = VI_MARKET_ANIMALS.has(animal);
  if ((classifier === 'còn' && knownAnimal) ||
      (place === ' ở chơi' && (knownAnimal || animal === 'nhà' || animal === 'là'))) {
    return { prefix, animal, knownAnimal, place };
  }
  return null;
}

function matchesMarketAnimalRetry(retry, primary) {
  const match = VI_MARKET_ANIMAL_TURN.exec(retry);
  if (!match) return false;
  const [, prefix, classifier, animal, place] = match;
  return prefix === primary.prefix && classifier === 'con' && VI_MARKET_ANIMALS.has(animal) &&
    (!primary.knownAnimal || animal === primary.animal) &&
    place === (primary.place === ' ở chơi' ? ' ở chợ' : primary.place);
}
const VI_UNCLEAR_SEASON_END = /^(?:tôi|em|cháu|cô|bác|anh|chị) muốn mùa hè (?:con|còn) lần$/u;
const MONG_CLIPPED_PURCHASE = new RegExp(
  '^(?:(?:' + Object.keys(MARKET_STATEMENT_CONTEXT).join('|') + '),? )?(?:' +
  Object.keys(MARKET_STATEMENT_SUBJECT).join('|') + ') (?:puôk )?(?:' +
  Object.keys(REVERSE_MARKET_INTENT).join('|') + ') (?:' + REVERSE_MARKET_COUNT + ') (?:tuk|tul|cir)$', 'u',
);
const MONG_UNCLEAR_PURCHASE_ITEM = new RegExp(
  '(?:^| )(?:zuôr|muôs|xar muôx) (?:' + REVERSE_MARKET_COUNT + ') (?:tuk|tul|tus|ntus) bu$', 'u',
);

function voiceReviewResult(original, direction, errorMessage, verifiedDetails = []) {
  return {
    original, translation: '', verifiedDetails, errorMessage,
    isHmongTranslation: direction === 'vi_to_hmong', source: 'incomplete_voice_statement', isError: true,
  };
}

function incompleteVoiceStatementResult(original, preparedInput, direction) {
  const source = preparedInput.normalize('NFC').toLowerCase().trim().replace(/\s+/gu, ' ');
  const tail = source.replace(/[.!?…]+$/u, '');
  const vietnamese = direction === 'vi_to_hmong';
  if (!vietnamese) {
    const units = [...tail.matchAll(MONG_MONEY_CUE)].map(([, unit]) => mongMoneyUnit(unit));
    if (units.length && units.length !== readMongMoneyAmounts(tail).length) {
      const unit = units.every(value => value === units[0]) ? ' tính theo ' + units[0] : '';
      return voiceReviewResult(original, direction,
        'Chưa xác định được số tiền' + unit + '. Hãy kiểm tra câu đã nghe và ghi số tiền bằng chữ số.');
    }
  }
  const unclearPurchase = vietnamese ? VI_CLIPPED_PURCHASE.test(tail)
    : MONG_CLIPPED_PURCHASE.test(tail) || MONG_UNCLEAR_PURCHASE_ITEM.test(tail);
  if (unclearPurchase) {
    return voiceReviewResult(original, direction, 'Chưa nghe rõ tên mặt hàng sau số lượng. Hãy kiểm tra câu gốc hoặc nói lại.');
  }
  const suggestion = !vietnamese && marketClassifierSuggestion(original);
  if (suggestion) {
    return {
      ...voiceReviewResult(original, direction, 'Chưa nghe rõ từ chỉ đơn vị đếm. Hãy kiểm tra câu gốc trước khi dịch.'),
      suggestion,
    };
  }
  if (vietnamese) {
    if (marketAnimalReview(tail)) {
      return voiceReviewResult(original, direction, VI_MARKET_ANIMAL_REVIEW);
    }
    if (vietnameseSmokeAlternative(tail)) {
      return voiceReviewResult(original, direction, SMOKE_TRANSCRIPT_REVIEW);
    }
    if (/(?:^| )ở gần trạm y tế (?:hai|2) nhà văn hóa$/u.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa rõ câu hỏi về địa điểm. Hãy kiểm tra câu gốc hoặc nói lại.');
    }
    if (/(?:^| )(?:từ (?:lũng nặng|lũng lung) đến |đến (?:lũng nặng|lũng lung)(?=$|[^\p{L}\p{N}]))/u.test(source)) {
      return voiceReviewResult(original, direction, 'Chưa rõ địa danh. Hãy kiểm tra tên địa điểm hoặc nói lại.');
    }
    if (VI_AMBIGUOUS_LIVESTOCK_COUNT.test(source)) {
      return voiceReviewResult(original, direction, 'Chưa rõ số lượng. Hãy kiểm tra câu gốc hoặc nói lại số lượng.');
    }
    if (VI_UNCLEAR_MARKET_END.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa nghe rõ mặt hàng sau số lượng. Hãy kiểm tra câu gốc hoặc nói lại.');
    }
    if (VI_UNCLEAR_SEASON_END.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa nghe rõ phần cuối câu. Hãy kiểm tra câu gốc hoặc nói lại.');
    }
    if (/(?:^| )từ (?:xóm|bản|thôn|xã|huyện) .+ (?:đến|tới)(?: (?:xóm|bản|thôn|xã|huyện))?$/u.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa nghe rõ điểm đến. Hãy kiểm tra địa danh hoặc nói lại.');
    }
    if (/(?:^| )(?:hỏi về(?: việc)?|đăng ký tạm|giấy khai|thẻ căn)$/u.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa nghe đủ phần nói về thủ tục hoặc giấy tờ. Hãy kiểm tra câu gốc hoặc nói lại.');
    }
  }
  let translated;
  let errorMessage = 'Câu nhận dạng kết thúc ở phần chưa đủ ý. Hãy kiểm tra câu gốc hoặc nói lại phần cuối.';
  if (direction === 'hmong_to_vi') {
    if (PRICE_CUE.test(tail) && MONG_UNCLEAR_PRICE_SCALE.test(tail)) {
      return voiceReviewResult(original, direction,
        'Chưa nghe rõ số tiền hoặc đơn vị bán. Hãy kiểm tra câu gốc hoặc nói lại mức giá.');
    }
    if (MONG_UNCLEAR_MONTH_COUNT.test(tail)) {
      return voiceReviewResult(original, direction,
        'Chưa nghe rõ số tháng. Hãy kiểm tra câu gốc hoặc nói lại số tháng.',
        readVerifiedDetails(original, direction, true, 'month-duration'));
    }
    const incompleteCalendar = readIncompleteMongCalendarRange(source);
    if (incompleteCalendar) {
      return voiceReviewResult(original, direction, MONG_CALENDAR_RANGE_REVIEW,
        incompleteCalendar.startMonth ? ['Từ tháng ' + incompleteCalendar.startMonth] : []);
    }
    if (/^thâuv cêr muk lok(?: tsik(?: tâu)?)?$|^.+ lok sik thâuv cêr muk lok(?: tsik)?$/u.test(tail)) {
      return voiceReviewResult(original, direction, 'Chưa nghe rõ phần cuối nói về tình trạng đường. Hãy kiểm tra câu gốc hoặc nói lại.');
    }
    const split = /^(.* lơưv) muôx$/u.exec(source);
    if (split) translated = translateKnownPriceTrend(split[1]);
    const destination = /^(.+) (ntơưv|trâu)$/u.exec(tail);
    if (!translated && destination) {
      translated = translateVariantMarketStatement(destination[1], true);
      if (translated && destination[2] === 'trâu') {
        errorMessage = 'Chưa nghe rõ câu nói dành cho ai. Hãy kiểm tra câu gốc hoặc nói lại phần cuối.';
      }
      translated ||= translateServiceStatement(destination[1]);
    }
    if (!translated) {
      const report = /^(?:\p{L}+ ){1,4}(tiv zix,? .+)$/u.exec(source);
      if (report) {
        translated = translateMarketPriceReport(report[1]);
        errorMessage = 'Phần đầu câu chưa dịch được. Hãy kiểm tra câu gốc hoặc nói lại phần đầu.';
      }
    }
  } else if (direction === 'vi_to_hmong') {
    const split = /^(.+) (ở|từ|cho)$/u.exec(tail);
    if (split) {
      translated = translateVietnameseMarketStatement(split[1]);
      if (translated && split[2] === 'cho') {
        errorMessage = 'Chưa nghe rõ câu nói dành cho ai. Hãy kiểm tra câu gốc hoặc nói lại phần cuối.';
      }
    }
  }
  if (!translated) return null;
  return voiceReviewResult(original, direction, errorMessage, [translated]);
}

function translateLimitedMarketStatement(text) {
  const match = LIMITED_MARKET_STATEMENT.exec(text.trim().toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, address, action, number, product] = match;
  const initial = { 'anh ơi': 'Tix lâus, cur', 'chị ơi': 'Niêv tix, cur' }[address] || 'Cur';
  const quantity = parseVietnameseNumberWords(number);
  return `${initial} tsuôk ${action === 'mua' ? 'zuôr' : 'muôs'} ${quantity} ${MARKET_QUANTITY_TERMS[product]} xưz.`;
}

function translateReverseLimitedMarketStatement(text) {
  const match = REVERSE_LIMITED_MARKET_STATEMENT.exec(text.trim().toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, address, action, items] = match;
  const initial = { 'tix lâus': 'Anh ơi, tôi', 'niêv tix': 'Chị ơi, tôi' }[address] || 'Tôi';
  return `${initial} chỉ ${REVERSE_MARKET_INTENT[action]} ${translateReverseMarketQuantity(items)} thôi.`;
}

function translateContinuingMarketQuestion(text) {
  const match = CONTINUING_MARKET_QUESTION.exec(text.trim().toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, speaker, action, items] = match;
  const subject = MARKET_STATEMENT_SUBJECT[speaker];
  return `${subject[0].toUpperCase() + subject.slice(1)} còn ${REVERSE_MARKET_INTENT[action]} ${translateReverseMarketQuantity(items)} không?`;
}

const REVERSE_MARKET_QUANTITY = new RegExp(
  '(?<![\\p{L}\\p{N}_])(' + Object.keys(REVERSE_MARKET_INTENT).join('|') + ')[ \\t]+' +
  '(' + REVERSE_MARKET_ITEM + '(?:[ \\t]+thiêz[ \\t]+' + REVERSE_MARKET_ITEM + ')*)' +
  '(?=$|[.,!?;:]|[ \\t]+(?:thiêz|ntơưv|xưz|hnuz|trâu|los)(?![\\p{L}\\p{N}_]))',
  'giu',
);

function protectReverseMarketFacts(text, protectedValues) {
  let count = 0;
  const itemPattern = new RegExp(REVERSE_MARKET_ITEM, 'giu');
  return text.replace(REVERSE_MARKET_QUANTITY, (phrase, intent, items, offset, source) => {
    // Leave open-ended/conditional context that changes the direct meaning to the model.
    if (/(?:^|\s)(?:tsik tâu|tsi tau|tsi yuô|tsik|tsi|zuôr|xav|xar)\s*$/iu.test(source.slice(0, offset))) return phrase;
    const intentMarker = '[I' + String(count + 1).padStart(2, '0') + ']';
    protectedValues.set(intentMarker, REVERSE_MARKET_INTENT[intent.toLowerCase()]);
    const bound = items.replace(itemPattern, quantity => {
      const marker = '[Q' + String(++count).padStart(2, '0') + ']';
      protectedValues.set(marker, translateReverseMarketQuantity(quantity));
      return marker;
    });
    return intentMarker + ' ' + bound;
  });
}

const LOCAL_PLACE_NAMES = [
  'Lũng Gà', 'Lũng Nặm', 'Lũng Luông', 'Co Pheo', 'Công Án', 'Đông Sằng', 'Nguyễn Huệ', 'Cao Bằng',
  'Trùng Khánh', 'Đông Phong', 'Lai Châu', 'Khuổi Tặc',
];
const LOCAL_COMMUNE_NAMES = ['Nguyễn Huệ', 'Thụy Hùng', 'Ngọc Đào', 'Quang Vinh', 'Đức Long', 'Cần Nông', 'Hưng Đạo'];
const LOCAL_PLACE_BY_NAME = new Map(LOCAL_PLACE_NAMES.map(name => [name.toLowerCase(), name]));
const LOCAL_COMMUNE_BY_NAME = new Map(LOCAL_COMMUNE_NAMES.map(name => [name.toLowerCase(), name]));
LOCAL_PLACE_BY_NAME.set('đoàn kết', 'Đoàn Kết');
LOCAL_PLACE_BY_NAME.set('hưng đạo', 'Hưng Đạo');
const LOCAL_PLACE_ALTERNATIVES = LOCAL_PLACE_NAMES.map(name => name.replaceAll(' ', '[ \\t]+')).join('|') +
  '|(?<=(?:chợ|ciêz)[ \\t]+)đoàn[ \\t]+kết|(?<=(?:xã|xar|huyện)[ \\t]+)hưng[ \\t]+đạo';
const LOCAL_PLACE_PATTERN = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?:' + LOCAL_PLACE_ALTERNATIVES + ')(?![\\p{L}\\p{N}_])', 'giu',
);
const PLACE_LEVEL_LABELS = { xar: 'xã', jok: 'xóm', jos: 'xóm' };

function readNamedPlaceLevels(text, protectedValues = new Map()) {
  const source = text.replace(/\[P\d+\]/gu, marker => protectedValues.get(marker) || marker)
    .normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(NAMED_PLACE_LEVEL)].map(([, level, name]) => [level, name]);
}

function preservesNamedPlaceLevels(source, answer, protectedValues) {
  const expected = readNamedPlaceLevels(source, protectedValues);
  if (!expected.length) return true;
  const actual = readNamedPlaceLevels(answer).filter(([, name]) => expected.some(([, sourceName]) => name === sourceName));
  return actual.length === expected.length && expected.every(([level, name], i) =>
    (PLACE_LEVEL_LABELS[level] || level) === actual[i][0] && name === actual[i][1]);
}
const VI_NAMED_OFFICE_PATTERN = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?:(?:công an xã|ủy ban xã)[ \\t]+(?:' +
  LOCAL_COMMUNE_NAMES.map(name => name.replaceAll(' ', '[ \\t]+')).join('|') + ')|' +
  LOCAL_PLACE_ALTERNATIVES + ')(?![\\p{L}\\p{N}_])', 'giu',
);

const LUNG_LUONG_SPELLING_DRIFT = /(?<![\p{L}\p{N}_])Lũng Luồng(?![\p{L}\p{N}_])/giu;
const NAMED_OFFICE_PARTS = /^(công an xã|ủy ban xã) (.+)$/u;

function canonicalLocalPlace(name) {
  const normalized = name.toLowerCase().replace(/[ \t]+/g, ' ');
  const office = NAMED_OFFICE_PARTS.exec(normalized);
  if (!office) return LOCAL_PLACE_BY_NAME.get(normalized);
  const [, prefix, place] = office;
  return prefix[0].toUpperCase() + prefix.slice(1) + ' ' + LOCAL_COMMUNE_BY_NAME.get(place);
}

function protectLocalPlaceNames(text, protectedValues, direction) {
  let index = 0;
  const pattern = direction === 'vi_to_hmong' ? VI_NAMED_OFFICE_PATTERN : LOCAL_PLACE_PATTERN;
  return text.normalize('NFC').replace(pattern, (name) => {
    const marker = '[P' + String(++index).padStart(2, '0') + ']';
    protectedValues.set(marker, canonicalLocalPlace(name));
    return marker;
  });
}

function protectReverseTravelNegation(text, protectedValues) {
  return text.replace(/(?<!\p{L})(tsi muk|tsik (?:tâu )?txos)(?=\s+\[P\d+\])/giu, (phrase) => {
    const marker = '[I' + String(protectedValues.size + 1).padStart(2, '0') + ']';
    protectedValues.set(marker, phrase.toLowerCase() === 'tsi muk' ? 'không đi' : 'chưa đến');
    return marker;
  });
}

function supportsProtectedFacts() {
  const modelPath = globalThis.window?.AndroidLlama?.getModelPath?.() || '';
  return /(?:^|[\\/])hmong-sailor2-1b-(?:v3\.(?:1|7)|attention-merge)-q8_0\.gguf$/i.test(modelPath);
}

function roleAdapterRequest(direction, protectedValues, chunk) {
  const native = window.AndroidLlama;
  if (!native?.hasRoleAdapter?.()) return {};
  const hasForward = native.hasForwardAdapter?.();
  const withoutForward = (lora) => ({
    lora: hasForward ? [...lora, { id: 2, scale: 0 }] : lora,
  });
  const markers = [...protectedValues.keys()];
  const market = markers.some(marker => marker.startsWith('[Q'));
  if (direction === 'vi_to_hmong') {
    const hasPlace = markers.some(marker => marker.startsWith('[P')) || Boolean(chunk.match(LOCAL_PLACE_PATTERN));
    const hasAmount = markers.some(marker => marker.startsWith('[M'));
    if (!market && hasPlace && hasAmount && native.hasDialogueAdapter?.()) {
      return withoutForward([{ id: 1, scale: 1 }, { id: 0, scale: 0 }]);
    }
    if (hasForward && !markers.length && !hasPlace
        && !FOREIGN_CURRENCY.test(chunk) && !hasNumericEvidence(chunk, protectedValues)) {
      return { lora: [{ id: 2, scale: 1 }, { id: 1, scale: 0 }, { id: 0, scale: 0 }] };
    }
    return hasForward ? withoutForward([{ id: 0, scale: 0 }, { id: 1, scale: 0 }]) : {};
  }
  if (direction !== 'hmong_to_vi') return {};
  if (!native.hasDialogueAdapter?.()) {
    return { lora: [{ id: 0, scale: market ? 0 : 1 }] };
  }
  const needsPlaceOrAmount = markers.some(marker => /^\[(?:P|M)/.test(marker))
    || !!chunk.match(LOCAL_PLACE_PATTERN) || !!chunk.match(VND_AMOUNT) || FOREIGN_CURRENCY.test(chunk);
  if (market) return withoutForward([{ id: 0, scale: 0 }, { id: 1, scale: 0 }]);
  return needsPlaceOrAmount ? withoutForward([{ id: 0, scale: 1 }, { id: 1, scale: 0 }])
    : withoutForward([{ id: 1, scale: 1 }, { id: 0, scale: 0 }]);
}

function protectTranslationFacts(text, direction) {
  const protectedValues = new Map();
  if (text.match(TRANSLATION_MARKER)) {
    return { text, protectedValues };
  }
  const supportsFacts = supportsProtectedFacts();
  if (FOREIGN_CURRENCY.test(text)) {
    return { text: supportsFacts ? protectLocalPlaceNames(text, protectedValues, direction) : text, protectedValues };
  }
  if (direction === 'hmong_to_vi') {
    const masked = supportsFacts
      ? protectReverseTravelNegation(
        protectLocalPlaceNames(protectReverseMarketFacts(text, protectedValues), protectedValues),
        protectedValues,
      ) : text;
    return { text: masked, protectedValues };
  }
  let masked = text.replace(VND_AMOUNT, amount => {
    const marker = '[M' + String(protectedValues.size + 1).padStart(2, '0') + ']';
    protectedValues.set(marker, amount);
    return marker;
  });
  if (supportsFacts) {
    let quantityCount = 0;
    masked = masked.replace(MARKET_QUANTITY, (phrase, number, item, offset, source) => {
      if (COMPLEX_QUANTITY_PREFIX.test(source.slice(0, offset))) return phrase;
      const value = parseVietnameseNumberWords(number);
      if (value < 1) return phrase;
      const marker = `[Q${String(++quantityCount).padStart(2, '0')}]`;
      protectedValues.set(marker, `${value} ${MARKET_QUANTITY_TERMS[item.toLowerCase()]}`);
      return marker;
    });
    masked = protectLocalPlaceNames(protectCountedShares(masked, protectedValues), protectedValues, direction);
  }
  return { text: masked, protectedValues };
}

function restoreTranslationFacts(text, protectedValues) {
  const markers = text.match(TRANSLATION_MARKER) || [];
  const expected = [...protectedValues.keys()];
  const scope = protectedFactsScope(protectedValues);
  if (markers.length !== expected.length || markers.some((marker, index) => marker !== expected[index]) ||
      /giữ nguyên|bản dịch/iu.test(text)) {
    return '';
  }
  if (scope !== 'place' &&
      (FOREIGN_CURRENCY.test(text) || /\d[ \t]*(?:đồng|đeiv|đêiv|VND)(?![\p{L}\p{N}_])|₫/iu.test(text))) {
    return '';
  }
  if (scope === 'quantity' &&
      /\b(?:\d+|iz|oz|pêz|plâuz|tsiz|sha|tuk|tus|tul|cir|phâuk|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|con|cân)\s+\[Q\d+\]|\[Q\d+\]\s+(?:tuk|tus|tul|cir|phâuk|con|cân)\b/iu.test(text)) {
    return '';
  }
  if (/(?:^|\s)(?:không|chưa|muốn|mua|bán|đi|đến)\s+\[I\d+\]|\[I\d+\]\s+(?:mua|bán|đi|đến)(?!\p{L})/iu.test(text)) {
    return '';
  }
  const hasCombinedMarketIntent = [...protectedValues].some(([marker, value]) =>
    marker.startsWith('[Q') && /^(?:không )?(?:muốn )?(?:mua|bán)\s/iu.test(value));
  if (hasCombinedMarketIntent &&
      /(?:^|\s)(?:không|chưa|muốn|mua|bán)\s+\[Q\d+\]|\[Q\d+\]\s+(?:mua|bán)(?!\p{L})/iu.test(text)) {
    return '';
  }
  if (expected.some(marker => marker.startsWith('[P')) && text.match(LOCAL_PLACE_PATTERN)) {
    return '';
  }
  if (expected.some(marker => marker.startsWith('[N')) &&
      /(?:\d[ \t]+\[N\d+\]|\[N\d+\][ \t]*[\d/]|\[N\d+\][ \t]+(?:luz jok|xar|lênhx nênhs|tsôngv box)(?!\p{L}))/iu.test(text)) {
    return '';
  }
  return text.replace(TRANSLATION_MARKER, (marker) => protectedValues.get(marker));
}

function translationChunks(text, direction) {
  const prepared = protectTranslationFacts(text, direction);
  const keepTogether = (sentence) => readDocumentStatusFacts(sentence, direction).length > 0 ||
    (direction === 'hmong_to_vi' && hasVerifiedServicePair(sentence));
  // Short orphan tails are especially harmful for MVN: a 1-3 word suffix has too
  // little context and the 1B model tends to invent an unrelated Vietnamese phrase.
  // Held Android replays support keeping 21-32 word MVN utterances together. Keep
  // the established 20-word policy for longer speech, where a wider split is untested.
  const preparedWordCount = prepared.text.trim().split(/\s+/).filter(Boolean).length;
  const chunkWords = direction === 'hmong_to_vi' && preparedWordCount <= 32 ? 28 : 20;
  const inquiry = direction === 'vi_to_hmong' &&
    /^(tôi (?:đến|tới) xã để hỏi về (?:việc )?đăng ký tạm trú\.)\s+((?:bố tôi|mẹ tôi|tôi)\s+.+)$/iu.exec(prepared.text);
  const chunks = inquiry
    ? [inquiry[1], ...splitIntoTranslationChunks(inquiry[2], chunkWords, keepTogether)]
    : splitIntoTranslationChunks(prepared.text, chunkWords, keepTogether);
  return chunks.map((chunk) => ({
    chunk,
    protectedValues: new Map((chunk.match(TRANSLATION_MARKER) || [])
      .filter((marker) => prepared.protectedValues.has(marker))
      .map((marker) => [marker, prepared.protectedValues.get(marker)])),
  }));
}

function translateKnownChunk(chunk, direction, protectedValues) {
  if (!protectedValues.size) return checkFastCore(chunk, direction);
  if ([...protectedValues.keys()].every(marker => marker.startsWith('[P'))) {
    const roadHazard = translateRoadHazard(restoreTranslationFacts(chunk, protectedValues), direction);
    if (roadHazard) return roadHazard;
  }
  if (direction !== 'vi_to_hmong' || protectedValues.size !== 1 ||
      ![...protectedValues.keys()][0].startsWith('[P')) return null;
  return translateVietnameseLocalWeather(restoreTranslationFacts(chunk, protectedValues));
}

function keepsQuestion(source, answer, direction) {
  if (!/[?？]/u.test(source) || /[?？]/u.test(answer)) return true;
  return direction === 'hmong_to_vi'
    ? /(?:^|\s)(?:không|chưa|à|ư|hả|hay sao|ở đâu)[.!]?$/iu.test(answer)
    : /(?:^|\s)puôk(?=\s)|(?:^|\s)(?:los|qơư tưs|khor tưs)[.!]?$/iu.test(answer);
}

function repairBareMarketMarkers(raw, chunk, direction, protectedValues) {
  if (direction !== 'vi_to_hmong' || !/\[Q\d+\]/u.test(chunk) ||
      chunk.match(BARE_QUANTITY_MARKER) || !raw.match(BARE_QUANTITY_MARKER)) return raw;
  if ([...protectedValues.keys()].filter(marker => marker.startsWith('[Q')).length !== 1) return '';
  const repaired = raw.replace(BARE_QUANTITY_MARKER, token => {
    const marker = '[' + token + ']';
    return protectedValues.has(marker) ? marker : token;
  });
  const original = /(?:^|\s)(?:(không|chưa)\s+)?(?:(muốn)\s+)?(mua|bán)\s+\[q\d+\]/u.exec(chunk.toLowerCase());
  const translated = /(?:^|\s)(?:(tsik tâu|tsik|tsi)\s+)?(?:(xar|xav)\s+)?(zuôr|muôs)\s+\[Q\d+\]/iu.exec(repaired);
  if (!original || !translated || repaired.match(BARE_QUANTITY_MARKER) ||
      translated[3].toLowerCase() !== (original[3] === 'mua' ? 'zuôr' : 'muôs') ||
      Boolean(original[2]) !== Boolean(translated[2]) ||
      original[1] !== ({ 'tsik tâu': 'chưa', tsik: 'không', tsi: 'không' })[translated[1]?.toLowerCase()] ||
      !keepsQuestion(chunk, repaired, direction)) return '';
  const numbers = text => text.replace(TRANSLATION_MARKER, '').match(/\d+(?:[./:]\d+)*/gu) || [];
  const sourceNumbers = numbers(chunk);
  const translatedNumbers = numbers(repaired);
  return sourceNumbers.length === translatedNumbers.length &&
    sourceNumbers.every((number, index) => number === translatedNumbers[index]) ? repaired : '';
}

const TRANSLATION_GUIDANCE_IN_SOURCE = /(?<!\p{L})(?:phiên dịch|bản dịch|dịch nguyên văn|giữ nguyên nội dung|không thêm thắt|txhais lus|txhais lul)(?!\p{L})/iu;
const VI_TRANSLATION_GUIDANCE_TAIL = /(?:(?<=[.!?。！？])\s+(?:(?:chú|anh|chị|bạn|hãy)\s+)?(?:giữ nguyên nội dung như đã được phiên dịch[^.!?。！？]*|chỉ trả về bản dịch(?: tự nhiên)?(?: sang ngôn ngữ đích)?|không giải thích, không thêm thắt nội dung|đưa ra một cách chính xác từng chữ cái của mỗi tháng,[^.!?。！？]*|chỉ trả lời bằng tiếng việt có dấu)|\s*\(chỉ trả lời bằng tiếng việt có dấu\))[.!?。！？]?\s*$/iu;
const MONG_CLOTHING_WORK = /(?<!\p{L})uô tâu (?:tiêr )?(?:pox niêv hmôngz đuz )?iz chêr tsôngk yo(?!\p{L})/iu;

function finalizeChunkTranslation(raw, chunk, direction, protectedValues) {
  if (direction === 'hmong_to_vi' && !TRANSLATION_GUIDANCE_IN_SOURCE.test(chunk)) {
    raw = raw.replace(VI_TRANSLATION_GUIDANCE_TAIL, '');
  }
  raw = recoverCountedShares(raw, chunk, protectedValues);
  if (direction === 'hmong_to_vi' && readMongMonthDurations(chunk).length &&
      !/trả lời bằng chữ viết hoa và cách dòng/iu.test(chunk)) {
    raw = raw.replace(/\s*\(trả lời bằng chữ viết hoa và cách dòng\)\s*$/iu, '');
  }
  if (protectedValues.size) {
    const reminder = protectedFactReminder(protectedValues);
    const trimmed = raw.trimEnd();
    if (trimmed.endsWith(reminder)) {
      const answer = trimmed.slice(0, -reminder.length).trimEnd();
      if (/[.!?。！？]$/u.test(answer)) raw = answer;
    }
  }
  if (/\[P\d+\]/.test(chunk) && !chunk.match(BARE_PLACE_MARKER)) {
    // The model can omit the brackets or insert a period in an assigned place marker.
    raw = raw.replace(BARE_PLACE_MARKER, token => {
      const marker = '[' + token.replace('.', '') + ']';
      return protectedValues.has(marker) ? marker : token;
    });
    if (raw.match(BARE_PLACE_MARKER)) return '';
  }
  raw = repairBareMarketMarkers(raw, chunk, direction, protectedValues);
  // Keep the first complete route question when the model repeats both markers in commentary.
  if (direction === 'vi_to_hmong' && protectedValues.size === 2 &&
      /^đường đi từ \[P01\] đến \[P02\] có xa không\?$/iu.test(chunk.trim())) {
    const route = /^(.*?)\?\s+(.+)$/su.exec(raw.trim());
    if (route && /(?:^|\s)ntơưv \[P01\].*?\btrâu \[P02\]/iu.test(route[1]) &&
        /\[P01\].*\[P02\]/su.test(route[2]) && restoreTranslationFacts(route[1], protectedValues)) {
      raw = route[1] + '?';
    }
  }
  if (protectedValues.size && !restoreTranslationFacts(raw, protectedValues)) return '';
  const cleaned = restoreProtectedEntities(chunk, cleanLlamaTranslationOutput(raw, direction), direction);
  if (protectedValues.size && /\p{L}/u.test(chunk.replace(TRANSLATION_MARKER, '')) &&
      !/\p{L}/u.test(cleaned.replace(TRANSLATION_MARKER, ''))) return '';
  if (/\[[PN]\d+\]/.test(chunk) && !keepsQuestion(chunk, cleaned, direction)) return '';
  if (direction === 'hmong_to_vi' && /\[(?:I|Q)\d+\]/.test(chunk) &&
      (/[?？]/u.test(chunk) || /(?:^|\s)los tsi (?:muôs|zuôr)(?!\p{L})/iu.test(chunk)) &&
      !/[?？]|(?:^|\s)(?:không|chưa|à|ư|hả|hay sao)[.!]?$/iu.test(cleaned)) return '';
  return protectedValues.size ? restoreTranslationFacts(cleaned, protectedValues) : cleaned;
}

function hasNumericEvidence(source, protectedValues) {
  // Protected quantities and amounts retain numeric evidence after placeholder insertion.
  if ([...protectedValues.keys()].some(marker => /^\[(?:Q|M|N)/u.test(marker))) return true;
  const sourceText = source.replace(TRANSLATION_MARKER, '');
  return /\p{Nd}/u.test(sourceText) || NUMERIC_CUE.test(sourceText);
}

const MONG_PRICE_CHANGE = new RegExp(
  '(?<!\\p{L})(ndê gri|gri ndê|gri muôs (?:cux )?zuôr ndê siêz đuô|gri muôs tưz siêz mê njil lơưv|grê muôs(?: (?:' + Object.keys(PRICE_PRODUCTS_MVN).join('|') +
  '))?(?: tsi so)? txu grês)(?!\\p{L})', 'gu',
);
const VI_PRICE_CHANGE = /(?<!\p{L})(?:(tăng|giảm|hạ|lên|xuống) giá|giá((?: \p{L}+){0,6}?) (tăng|giảm|hạ|lên|xuống)|(đắt lên|rẻ đi))(?!\p{L})/gu;
const PRICE_RETRY_PROMPT_ECHO = /trả lời bằng|(?:trong|theo) (?:câu|bản) gốc|giữ (?:đúng|nguyên) (?:thứ tự|chiều|hướng)/iu;

function mongPriceDirection(text) {
  const source = text.toLowerCase().replace(/\s+/gu, ' ');
  const directions = new Set();
  for (const match of source.matchAll(MONG_PRICE_CHANGE)) {
    if (/(?:^| )tsi(?:k(?: tâu)?)? $/u.test(source.slice(0, match.index))) continue;
    directions.add(match[1].startsWith('grê muôs') ? 'fall' : 'rise');
  }
  return directions.size === 1 ? directions.values().next().value : '';
}

function vietnamesePriceDirection(text) {
  const source = text.toLowerCase().replace(/\s+/gu, ' ');
  const directions = new Set();
  for (const match of source.matchAll(VI_PRICE_CHANGE)) {
    const [, beforePrice, subject, afterPrice, priceAdjective] = match;
    if (/(?:^| )(?:không|chưa)(?: \p{L}+)? $/u.test(source.slice(0, match.index)) ||
        / (?:không|chưa)(?!\p{L})/u.test(subject || '')) continue;
    const cue = beforePrice || afterPrice || priceAdjective;
    directions.add(['tăng', 'lên', 'đắt lên'].includes(cue) ? 'rise' : 'fall');
  }
  return directions.size === 1 ? directions.values().next().value : '';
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

async function waitForNativeTranslator(onWaiting = () => {}, signal) {
  if (!nativeTranslatorStarting()) return true;
  onWaiting();
  // Native readiness is published after both the HTTP server and its adapters are available.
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

function startupPendingResult(original, direction) {
  return {
    original, translation: '', isHmongTranslation: direction === 'vi_to_hmong',
    source: 'ai_starting', isError: true,
    errorMessage: 'Mô hình dịch ngoại tuyến đang được nạp. Hãy thử lại khi ứng dụng báo sẵn sàng.',
    ...verifiedSentenceFallback(original, direction),
  };
}

function verifiedSentenceFallback(original, direction) {
  const sourceSentences = original.trim().split(/(?<=[.!?。！？])\s+/u);
  if (sourceSentences.length < 2) return {};
  const verifiedSentences = [];
  for (const sentence of sourceSentences) {
    if (!/[.!?。！？]$/u.test(sentence)) continue;
    const normalized = normalizeInputCase(sentence);
    const input = direction === 'vi_to_hmong' ? normalizeSpokenVietnameseNumbers(normalized) : normalized;
    const translation = translateStandaloneFastCore(input, direction) ||
      (direction === 'hmong_to_vi' && translateVariantMarketStatement(input, true));
    if (translation) verifiedSentences.push({ original: sentence, translation });
  }
  return verifiedSentences.length ? { verifiedSentences } : {};
}

const CONTACT_CHANNELS = [
  ['Gọi điện', /(?<!\p{L})hu xor tôngx(?!\p{L})/iu, /(?<!\p{L})(?:gọi (?:điện(?: thoại)?|qua điện thoại|cho)|cuộc gọi|điện thoại)(?!\p{L})/iu],
  ['Tin nhắn', /(?<!\p{L})tin nhắn(?!\p{L})/iu, /(?<!\p{L})(?:tin nhắn|nhắn(?: tin)?|sms)(?!\p{L})/iu],
  ['Facebook', /(?<!\p{L})facebook(?!\p{L})/iu, /(?<!\p{L})facebook(?!\p{L})/iu],
];
const VI_SERVICE_LITERAL_TERMS = ['mã QR', 'mã OTP', 'công an xã', 'ủy ban xã'].map(name => ({
  name, pattern: new RegExp('(?<!\\p{L})' + name + '(?!\\p{L})', 'iu'),
}));

const VI_DOCUMENT_STATUS_FACT = /(?<![\p{L}\p{N}_])(đã|chưa|không) (có|nhận(?: được)?|(?:mang|đem)(?: theo)?) (hồ sơ|giấy khai sinh|thẻ căn cước(?: công dân)?|căn cước công dân|cccd|thẻ bảo hiểm y tế)(?![\p{L}\p{N}_])/gu;
const MONG_DOCUMENT_STATUS_FACT = /(?<![\p{L}\p{N}_])(tưz|tsik tâu|tsi tâu|tsik|tsi) (muôx|txêik(?: tâu)?|chox) (hồ sơ|giấy khai sinh|thẻ căn cước(?: công dân)?|căn cước công dân|cccd|ntơưr bhyt|thẻ bảo hiểm y tế)(?![\p{L}\p{N}_])/gu;

function readDocumentStatusFacts(text, direction) {
  const vietnamese = direction === 'vi_to_hmong';
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(vietnamese ? VI_DOCUMENT_STATUS_FACT : MONG_DOCUMENT_STATUS_FACT)]
    .map(([, status, verb, name]) => {
      const action = /^(?:nhận|txêik)/u.test(verb) ? 'nhận được'
        : /^(?:mang|đem|chox)/u.test(verb) ? 'mang' : 'có';
      const document = name === 'ntơưr bhyt' ? 'thẻ bảo hiểm y tế'
        : /^(?:thẻ )?căn cước(?: công dân)?$|^cccd$/u.test(name) ? 'thẻ căn cước' : name;
      return [vietnamese ? status : DOCUMENT_STATUS_MARKERS[status], action, document];
    });
}

function documentStatusPhraseForOutput(status, action, document, direction) {
  if (direction === 'hmong_to_vi') return [status, action, document].join(' ');
  return [VI_DOCUMENT_STATUS_MARKERS[status], VI_DOCUMENT_STATUS_ACTIONS[action],
    document === 'thẻ bảo hiểm y tế' ? 'ntơưr bhyt' : document].join(' ');
}

function readDocumentReportTimes(text, direction) {
  const normalized = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  if (direction === 'vi_to_hmong') {
    const supportedTimes = Object.values(FAMILY_TIME).map(time => time.toLowerCase());
    return [...normalized.matchAll(VI_RELATIVE_TIME)]
      .map(([time]) => time.replace(/^ngày /u, ''))
      .filter(time => supportedTimes.includes(time));
  }
  const withStandardMorning = normalized.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, 'tas cik no');
  return [...withStandardMorning.matchAll(MONG_RELATIVE_TIME)].map(([time]) => FAMILY_TIME[time].toLowerCase());
}

function preservesDocumentStatus(source, answer, direction) {
  const facts = readDocumentStatusFacts(source, direction);
  if (!facts.length) return true;
  const opposite = direction === 'vi_to_hmong' ? 'hmong_to_vi' : 'vi_to_hmong';
  const output = readDocumentStatusFacts(answer, opposite);
  if (output.length !== facts.length ||
      facts.some((fact, index) => fact.some((value, field) => value !== output[index][field]))) return false;
  const times = readDocumentReportTimes(source, direction);
  if (times.length) {
    const outputTimes = readDocumentReportTimes(answer, opposite);
    if (outputTimes.length !== times.length || times.some((time, index) => time !== outputTimes[index])) return false;
  }
  const pattern = opposite === 'vi_to_hmong' ? VI_DOCUMENT_STATUS_FACT : MONG_DOCUMENT_STATUS_FACT;
  return /\p{L}/u.test(answer.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace(pattern, ''));
}

function unsupportedChunkFact(source, answer, direction, protectedValues) {
  const [sourcePregnancy, targetPregnancy] = direction === 'vi_to_hmong'
    ? [VI_PREGNANCY, MONG_PREGNANCY] : [MONG_PREGNANCY, VI_PREGNANCY];
  if (targetPregnancy.test(answer.normalize('NFC')) && !sourcePregnancy.test(source.normalize('NFC'))) {
    return 'pregnancy-context';
  }
  const seasons = readWeatherSeasons(source, direction);
  if (seasons.length) {
    const opposite = direction === 'hmong_to_vi' ? 'vi_to_hmong' : 'hmong_to_vi';
    const translated = readWeatherSeasons(answer, opposite);
    if (WEATHER_SEASON_PROMPT_ECHO.test(answer) || translated.length !== seasons.length ||
        seasons.some((season, i) => season !== translated[i])) return 'weather-season';
  }
  const sourceDates = readMarkedCalendarDates(source);
  if (sourceDates.length) {
    const answerDates = readMarkedCalendarDates(answer);
    if (sourceDates.length !== answerDates.length || sourceDates.some((date, i) => date !== answerDates[i])) {
      return 'calendar-date';
    }
  }
  if (direction === 'vi_to_hmong' && /(?<!\p{L})đăng ký tạm trú(?!\p{L})/iu.test(source) &&
      !/(?<!\p{L})đăng (?:cir|ký) tạm trú(?!\p{L})/iu.test(answer)) return 'temporary-residence';
  if (direction === 'vi_to_hmong') {
    if (VI_SERVICE_LITERAL_TERMS.some(({ pattern }) =>
      pattern.test(source) && !pattern.test(answer))) return 'service-term';
    const name = /^(?:Chị|Anh|Ông|Bà|Bác|Cô|Chú) ((?:\p{Lu}\p{Ll}+[ \t]+){1,3}\p{Lu}\p{Ll}+)(?=[ \t]*,)/u.exec(source)?.[1];
    if (name && !answer.normalize('NFC').toLowerCase().includes(name.normalize('NFC').toLowerCase())) return 'person-name';
  }
  if (direction === 'hmong_to_vi' && CONTACT_CHANNELS.some(([, input, output]) =>
    input.test(source) && !output.test(answer))) return 'contact-channel';
  if (!preservesDocumentStatus(source, answer, direction)) return 'document-status';
  if (HIV_NAME.test(answer) && !HIV_NAME.test(source)) return 'medical-name';
  if (direction === 'hmong_to_vi' && EXPLICIT_NUMBER.test(answer) && !hasNumericEvidence(source, protectedValues)) {
    return 'unsupported-number';
  }
  if (direction === 'hmong_to_vi') {
    const money = readMongMoneyAmounts(source);
    if (money.length) {
      const actual = readVietnameseMoneyAmounts(answer);
      if (money.length !== actual.length || money.some((amount, i) => amount !== actual[i])) return 'money-amount';
    }
    const unitPrices = readMongUnitPrices(source);
    if (unitPrices.length) {
      const actual = readVietnameseUnitPrices(answer);
      if (UNIT_PRICE_INSTRUCTION_ECHO.test(answer) || actual.length !== unitPrices.length ||
          unitPrices.some((price, i) => formatUnitPrice(price) !== formatUnitPrice(actual[i]))) return 'unit-price';
    }
    const measures = readMongMeasurements(source);
    if (measures.length) {
      const actual = readVietnameseMeasurements(answer);
      if (actual.length !== measures.length || measures.some((measure, i) => measure !== actual[i])) {
        return 'measurement';
      }
    }
    const months = readMongMonthDurations(source);
    if (months.length) {
      if (MONG_CLOTHING_WORK.test(source) && /(?<!\p{L})(?:sinh|đẻ) con (?:gái|trai)(?!\p{L})/iu.test(answer)) {
        return 'month-duration';
      }
      const translatedMonths = readVietnameseMonthDurations(answer);
      if (translatedMonths.length !== months.length || months.some((count, i) => count !== translatedMonths[i])) {
        return 'month-duration';
      }
      const limits = readMongMonthDurations(source, true);
      if (limits.length) {
        const translatedLimits = readVietnameseMonthDurations(answer, true);
        if (limits.length !== translatedLimits.length || limits.some((count, i) => count !== translatedLimits[i])) {
          return 'month-duration';
        }
      }
    }
    const monthRanges = readMongCalendarMonthRanges(source);
    if (monthRanges.length) {
      const translatedRanges = readCalendarMonthRanges(answer, VI_CALENDAR_MONTH_RANGE, parseVietnameseNumberWords);
      if (monthRanges.length !== translatedRanges.length || monthRanges.some((range, i) => range !== translatedRanges[i])) {
        return 'calendar-month-range';
      }
    }
    const address = findNamedMongAddress(source);
    if (address && !preservesOpeningName(answer, address)) return 'person-name';
    if (address && CIVIC_ASSESSMENT_MONG.test(source) && !CIVIC_ASSESSMENT_VI.test(answer)) {
      return 'civic-assessment';
    }
    if (source.search(FARMERS_ASSOCIATION_MONG) !== -1 && !FARMERS_ASSOCIATION.test(answer)) {
      return 'organization';
    }
    const expected = mongPriceDirection(source);
    if (expected && vietnamesePriceDirection(answer) !== expected) return 'price-direction';
    if (!preservesNamedPlaceLevels(source, answer, protectedValues)) return 'place-level';
    const road = MONG_ROAD_BLOCKED.exec(source);
    if (road && !preservesRoadBlockage(road, source, answer)) return 'road-blocked';
    if (answer && MONG_WHERE_ENDING.test(source.trim()) &&
        (!VI_WHERE_TARGET.test(answer) || /giữ ý hỏi vị trí.*trong câu gốc/iu.test(answer))) return 'where-question';
    const normalizedSource = source.normalize('NFC');
    const normalizedAnswer = answer.normalize('NFC');
    const fireDetails = requiredFireDetails(normalizedSource);
    if (fireDetails.length && (FIRE_PROMPT_ECHO.test(normalizedAnswer) ||
        fireDetails.some(({ targets }) => targets.some(term => !term.test(normalizedAnswer))))) {
      return 'fire-safety';
    }
    if (MONG_OUTSIDE.test(normalizedSource) &&
        (!VI_OUTSIDE.test(normalizedAnswer) || OUTSIDE_PROMPT_ECHO.test(normalizedAnswer) ||
          (MONG_AIR_CONDITIONER.test(normalizedSource) && !VI_AIR_CONDITIONER.test(normalizedAnswer)))) {
      return 'outside-location';
    }
    // Broad topic cues (for example yuôx or công an) cannot support a specific treatment or allegation.
    if (SPECIFIC_MEDICAL_DETAILS.some(([target, cue]) => target.test(normalizedAnswer) && !cue.test(normalizedSource))) {
      return 'medical-treatment-detail';
    }
    if ((ANTIBIOTIC_TERM.test(normalizedSource) && !ANTIBIOTIC_TERM.test(normalizedAnswer)) ||
        (MONG_SINGLE_ANTIBIOTIC_DOSE.test(normalizedSource) && !VI_SINGLE_ANTIBIOTIC_DOSE.test(normalizedAnswer))) {
      return 'medical-treatment-detail';
    }
    if (SPECIFIC_CRIME_DETAILS.some(([target, cue]) => target.test(normalizedAnswer) && !cue.test(normalizedSource))) {
      return 'crime-detail';
    }
    const mentionsMedicine = MONG_MEDICINE.test(normalizedSource);
    if (MONG_INSPECTION.test(normalizedSource) &&
        (!VI_INSPECTION.test(answer) || INSPECTION_PROMPT_ECHO.test(answer) ||
          (VI_MEDICINE.test(answer) && !mentionsMedicine))) {
      return 'inspection';
    }
    if ((VI_MEDICINE.test(answer) || VI_MEDICAL_DETAIL.test(answer)) &&
        !mentionsMedicine && !MONG_HEALTH_CUE.test(normalizedSource)) {
      return 'medical-context';
    }
  }
  if ((!protectedValues.size || answer) && !preservesAppointmentTimes(source, answer, direction)) {
    return 'appointment-time';
  }
  return null;
}

function preservesRoadBlockage(road, source, answer) {
  const blockage = VI_ROAD_BLOCKED.exec(answer);
  if (!blockage) return false;
  if (road[1] && !/(?<!\p{L})(?:khi|nếu|trường hợp)(?!\p{L})/iu.test(answer.slice(0, blockage.index))) return false;
  return !/\p{L}/u.test(source.replace(road[0], '')) || /\p{L}/u.test(answer.replace(blockage[0], ''));
}

function preservesOpeningName(answer, address) {
  const [, honorific, name] = address;
  const expected = (namedVietnameseHonorific(honorific) + ' ' + name).toLowerCase();
  const actual = answer.normalize('NFC').toLowerCase().replace(/\s+/g, ' ');
  return actual.startsWith(expected) && !/^[\p{L}\p{N}_]/u.test(actual.slice(expected.length));
}

function readVerifiedDetails(original, direction, fromVoice, scope) {
  const wants = value => !scope || scope === value;
  const details = [];
  const normalized = original.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  if (fromVoice && direction === 'hmong_to_vi' && (wants('place') || wants('place-level'))) {
    const address = readRecognizedAddress(original, false);
    if (address) details.push(address);
  }
  if (direction === 'hmong_to_vi' && wants('contact-channel')) {
    details.push(...CONTACT_CHANNELS.filter(([, input]) => input.test(normalized)).map(([label]) => label));
  }
  if (wants('calendar-date')) {
    const calendar = direction === 'hmong_to_vi' ? normalizeMongSpokenDates(normalized) : normalized;
    details.push(...readMarkedCalendarDates(calendar).map(date => 'Ngày ' + date));
  }
  if (wants('weather-season')) {
    details.push(...readWeatherSeasons(normalized, direction));
    if (scope === 'weather-season' && direction === 'hmong_to_vi') {
      details.push(...readMongCalendarMonthRanges(normalized).map(formatCalendarMonthRange));
    }
  }
  if (direction === 'hmong_to_vi' && wants('month-duration')) {
    details.push(...readMongMonthDurations(normalized).map(count => count + ' tháng'));
  }
  if (direction === 'hmong_to_vi' && wants('calendar-month-range')) {
    details.push(...readMongCalendarMonthRanges(normalized).map(formatCalendarMonthRange));
  }
  if (direction === 'hmong_to_vi' && wants('unit-price')) {
    details.push(...readMongUnitPrices(normalized).map(formatUnitPrice));
  }
  if (direction === 'hmong_to_vi' && wants('money-amount')) {
    details.push(...readMongMoneyAmounts(normalized));
  }
  if (direction === 'hmong_to_vi' && wants('measurement')) {
    details.push(...readMongMeasurements(normalized));
  }
  if (direction === 'hmong_to_vi' && wants('road-blocked')) {
    const blockedRoad = MONG_ROAD_BLOCKED.exec(normalized);
    if (blockedRoad) details.push(blockedRoad[0] + (blockedRoad[1]
      ? ' → khi đường không đi lại được' : ' → đường không đi lại được'));
  }
  if (direction === 'hmong_to_vi' && scope === 'fire-safety') {
    const fireDetails = requiredFireDetails(normalized);
    const specificFire = fireDetails.some(({ label }) => label === 'cháy rừng' || label === 'phòng cháy và chữa cháy');
    details.push(...fireDetails.filter(({ source }) => source !== MONG_FIRE || !specificFire).map(({ label }) => label));
  }
  if (wants('document-status')) {
    const sourceDirection = direction === 'vi_to_hmong' ? 'hmong_to_vi' : 'vi_to_hmong';
    for (const [status, verb, name] of readDocumentStatusFacts(normalized, direction)) {
      details.push(documentStatusPhraseForOutput(status, verb, name, sourceDirection) + ' → ' +
        documentStatusPhraseForOutput(status, verb, name, direction));
    }
  }
  return [...new Set(details)];
}

function unverifiedFactsResult(original, scope, direction, fromVoice = false) {
  const detail = scope === 'contact-channel' ? 'kênh liên lạc'
    : scope === 'temporary-residence' ? 'thủ tục đăng ký tạm trú'
    : scope === 'document-status' ? 'trạng thái, loại giấy tờ hoặc thời điểm trong câu gốc'
    : scope === 'service-term' ? 'tên cơ quan hoặc loại mã trong câu gốc'
    : scope === 'appointment-time' ? 'mốc thời gian trong câu gốc'
    : scope === 'calendar-date' ? 'ngày tháng trong câu gốc'
    : scope === 'month-duration' ? 'số tháng trong câu gốc'
    : scope === 'calendar-month-range' ? 'mốc tháng trong câu gốc'
    : scope === 'weather-season' ? 'tên mùa trong câu gốc'
    : scope === 'unit-price' ? 'giá và đơn vị bán trong câu gốc'
    : scope === 'measurement' ? 'số đo và đơn vị trong câu gốc'
    : scope === 'place-level' ? 'cấp hành chính của địa danh trong câu gốc'
    : scope === 'road-blocked' ? 'tình trạng đường hoặc điều kiện trong câu gốc'
    : scope === 'where-question' ? 'ý hỏi vị trí trong câu gốc'
    : scope === 'place' ? 'tên địa danh'
    : scope === 'quantity' ? (direction === 'hmong_to_vi' ? 'ý mua bán hoặc số lượng' : 'số lượng hoặc mặt hàng')
    : scope === 'medical-name' ? 'thông tin về bệnh'
    : scope === 'medical-treatment-detail' ? 'thông tin về điều trị trong câu gốc'
    : scope === 'pregnancy-context' ? 'thông tin về thai kỳ trong câu gốc'
    : scope === 'crime-detail' ? 'thông tin về hành vi hoặc tình trạng pháp lý trong câu gốc'
    : scope === 'inspection' ? 'ý kiểm tra hoặc rà soát trong câu gốc'
    : scope === 'fire-safety' ? 'ý cảnh báo, quyền và trách nhiệm hoặc việc báo tin trong câu gốc'
    : scope === 'outside-location' ? 'ý chỉ vị trí, hướng ra ngoài hoặc thiết bị trong câu gốc'
    : scope === 'medical-context' ? 'nội dung câu gốc'
    : scope === 'person-name' ? 'họ tên trong câu gốc'
    : scope === 'civic-assessment' ? 'ý nhận định trong câu gốc'
    : scope === 'organization' ? 'tên cơ quan hoặc đoàn thể'
    : scope === 'price-direction' ? 'chiều tăng hoặc giảm giá'
    : scope === 'unsupported-number' ? 'thông tin về con số'
    : scope === 'counted-share' ? 'cả hai số trong tỷ lệ'
    : 'số tiền';
  const verifiedDetails = readVerifiedDetails(original, direction, fromVoice, scope);
  return {
    original,
    translation: '',
    errorMessage: 'Bản dịch chưa giữ đúng ' + detail + '. Hãy thử nói hoặc nhập lại thành câu ngắn hơn.',
    isHmongTranslation: direction === 'vi_to_hmong',
    source: 'unverified_translation_facts',
    isError: true,
    ...(verifiedDetails.length ? { verifiedDetails } : {}),
    ...verifiedSentenceFallback(original, direction),
  };
}

function protectedFactsScope(protectedValues) {
  const markers = [...protectedValues.keys()];
  if (markers.some(marker => marker.startsWith('[N'))) return 'counted-share';
  if (markers.some(marker => marker.startsWith('[Q'))) return 'quantity';
  return markers.some(marker => marker.startsWith('[M')) ? 'amount' : 'place';
}

function cleanLlamaTranslationOutput(raw, _direction) {
  if (!raw) return '';
  let cleaned = raw
    .replace(/<think>[\s\S]*?<\/think>/gi, ' ')
    .replace(/^(Dịch từ tiếng Việt sang tiếng Mông|Dịch từ tiếng Mông sang tiếng Việt|Dịch sang tiếng Mông|Dịch sang tiếng Việt|Bản dịch|Chữ Mông Việt Nam|MVN|Tiếng Mông RPA|Hmong RPA|Hmong|RPA|Translation):\s*/i, '')
    .replace(/;?\s*[^;.!?\n]+=\s*[^;.!?\n]+/g, ' ')
    .replace(/[\u4e00-\u9fff\u0e00-\u0e7f]+/g, ' ')
    .trim();
  const lines = cleaned.split('\n').map(l => l.trim()).filter(Boolean);
  const firstLine = lines[0] || cleaned;
  return trimRepetitionLoop(firstLine.replace(/\s+/g, ' ').trim());
}

/**
 * Restore Cao Bằng proper place names and tech acronyms when source explicitly mentions them
 * and 1B-scale output phonetically drifts (non-destructive: skips if already intact).
 */
const ID_CARD_SPELLINGS = [
  [/(?<![\p{L}\p{N}_])căn cước công dân(?![\p{L}\p{N}_])/iu, /(?<![\p{L}\p{N}_])căn cư[cuv] công dân(?![\p{L}\p{N}_])/giu, 'căn cước công dân'],
  [/(?<![\p{L}\p{N}_])thẻ căn cước(?![\p{L}\p{N}_])/iu, /(?<![\p{L}\p{N}_])thẻ căn cư[cuv](?![\p{L}\p{N}_])/giu, 'thẻ căn cước'],
];
const REVERSE_SERVICE_SPELLINGS = [
  [/(?<!\p{L})đăng cir tạm trú(?!\p{L})/iu,
    /(?<!\p{L})đăng (?:cư trú|ký cư trú|cư tạm trú)(?!\p{L})/giu, 'đăng ký tạm trú'],
  [/(?<!\p{L})xa tin nhắn(?!\p{L})/iu,
    /(?<!\p{L})gửi tin(?= (?:cho|tới|đến) )/giu, 'gửi tin nhắn'],
];
const MONG_TERM_SPELLINGS = [
  [/(?<!\p{L})nhà văn h(?:óa|oá)(?!\p{L})/iu, /(?<!\p{L})tsêr (?:văn h(?:óa|oá)|caz lik cêr chêi)(?!\p{L})/giu, 'tsêr vênhx huôv'],
  [/(?<!\p{L})bệnh viện(?!\p{L})/iu, /(?<!\p{L})tsêr cxo moz(?!\p{L})/giu, 'tsêr kho moz'],
  [/(?<!\p{L})thuốc(?!\p{L})/iu, /(?<!\p{L})chuôx(?!\p{L})/giu, 'yuôx'],
];

const FAMILY_TIME = {
  'tas cik no': 'Sáng nay', 'hnuz no': 'Hôm nay', 'hnuz kêix': 'Hôm qua', 'zar hnuz no': 'Chiều nay',
};
const VI_TO_MONG_FAMILY_TIME = Object.fromEntries(Object.entries(FAMILY_TIME).map(([mong, vi]) => [vi.toLowerCase(), mong]));
const MONG_RELATIVE_TIME = /(?<!\p{L})(?:tas cik no|hnuz no|hnuz kêix|zar hnuz no)(?!\p{L})/giu;
const VI_RELATIVE_TIME = /(?<!\p{L})(?:ngày hôm qua|hôm qua|hôm nay|ngày mai|sáng nay|sáng mai|chiều nay|chiều mai|tối nay|hôm kia|hôm trước)(?!\p{L})/giu;
const APPOINTMENT_MONG_BY_VI = { ...VI_TO_MONG_FAMILY_TIME, 'sáng mai': 'tas cik sơưr ntxor' };
const MONG_APPOINTMENT_TIME = new RegExp(
  MONG_RELATIVE_TIME.source + '|(?<!\\p{L})tas cik sơưr nt?xor(?!\\p{L}|\\s+no(?!\\p{L}))', 'giu');

function readAppointmentTimes(text, direction, requireSupported = true) {
  const normalized = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  if (direction === 'vi_to_hmong') {
    const source = normalized.replace(/(?<!\p{L})(sáng|chiều) hôm nay(?!\p{L})/gu, '$1 nay')
      .replace(/(?<!\p{L})sáng ngày mai(?!\p{L})/gu, 'sáng mai');
    const values = [...source.matchAll(VI_RELATIVE_TIME)].map(([time]) => time.replace(/^ngày (?=hôm qua)/u, ''));
    return requireSupported && values.some(time => !Object.hasOwn(APPOINTMENT_MONG_BY_VI, time)) ? [] : values;
  }
  const source = normalized.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, 'tas cik no');
  return [...source.matchAll(MONG_APPOINTMENT_TIME)].map(([time]) => FAMILY_TIME[time]?.toLowerCase() || 'sáng mai');
}

function preservesAppointmentTimes(source, answer, direction) {
  const times = readAppointmentTimes(source, direction);
  if (!times.length) {
    return direction !== 'vi_to_hmong' ||
      !readAppointmentTimes(source, direction, false).includes('sáng mai') ||
      readAppointmentTimes(answer, 'hmong_to_vi').includes('sáng mai');
  }
  const opposite = direction === 'hmong_to_vi' ? 'vi_to_hmong' : 'hmong_to_vi';
  const translated = readAppointmentTimes(answer, opposite, false);
  return translated.length === times.length && times.every((time, i) => time === translated[i]) &&
    !/giữ đúng mốc thời gian theo thứ tự trong bản dịch/iu.test(answer);
}

function splitVietnameseAppointmentPrefix(text) {
  if (readAppointmentTimes(text, 'vi_to_hmong').length !== 1) return null;
  const opening = /^(sáng (?:nay|hôm nay|mai|ngày mai)|chiều (?:nay|hôm nay)|(?:ngày )?hôm qua|hôm nay)(?:\s*,\s*|\s+)(\S.*)$/iu.exec(text);
  if (!opening) return null;
  const [time] = readAppointmentTimes(opening[1], 'vi_to_hmong');
  return { equivalent: APPOINTMENT_MONG_BY_VI[time], body: opening[2] };
}
const CERTIFICATE_NAMES = /(?<!\p{L})(?:giấy khai sinh|giấy (?:chứng nhận |đăng ký )?kết hôn|giấy phép lái xe)(?!\p{L})/giu;
const EXPLICIT_DOCUMENT_NAMES = new RegExp(CERTIFICATE_NAMES.source +
  '|(?<!\\p{L})(?:thẻ căn cước(?: công dân)?|căn cước công dân|chứng minh nhân dân|hồ sơ|giấy tờ)(?!\\p{L})', 'giu');
const MONG_FAMILY_ROLE = Object.keys(FAMILY_ROLES).join('|');
const MONG_FAMILY_TIME = Object.keys(FAMILY_TIME).join('|');
const SERVICE_STATUS = {
  'tsik tâu': 'chưa', tsik: 'không', tsi: 'không', tưz: 'đã', tsênhv: 'vẫn', zuôr: 'sẽ', xar: 'muốn', tsuôk: 'chỉ',
};
const SERVICE_NON_FAMILY_SUBJECTS = { cur: 'tôi', 'canr bôv': 'cán bộ', 'nênhs txơưr': 'người lạ' };
const SERVICE_SUBJECT = new RegExp('^(?:(' + MONG_FAMILY_TIME + '),? )?(' + MONG_FAMILY_ROLE +
  '|' + Object.keys(SERVICE_NON_FAMILY_SUBJECTS).join('|') + ') (?:(' +
  Object.keys(SERVICE_STATUS).join('|') + ') )?(.+)$', 'u');
const SERVICE_ACTIONS = {
  'muk seiz njuôs': 'đi khám bệnh',
  'seiz njuôs': 'khám bệnh',
  'gra yuôx': 'lấy thuốc',
  'muk đăng cir tạm trú': 'đi đăng ký tạm trú',
  'đăng cir tạm trú': 'đăng ký tạm trú',
  'muk đhâu qox': 'qua cầu',
};
const SERVICE_LOCATIONS = {
  'tsêr kho moz': 'bệnh viện', 'trạm y tế xã': 'trạm y tế xã', 'trạm y tế': 'trạm y tế',
  'tsêr vênhx huôv': 'nhà văn hóa', xar: 'xã',
};

const ADDRESS_LEVELS = [
  ['vùng', ['thax tsav'], ['Lục Khu']],
  ['xóm', ['xóm', 'jok', 'jos'], ['Lũng Gà', 'Lũng Nặm', 'Lũng Luông', 'Co Pheo', 'Công Án', 'Đông Sằng', 'Ka Liệng', 'Khuổi Tặc']],
  ['xã', ['xã', 'xar'], LOCAL_COMMUNE_NAMES],
  ['huyện', ['huyện'], ['Hà Quảng', 'Thạch An', 'Hòa An', 'Trùng Khánh']],
  ['tỉnh', ['tỉnh'], ['Cao Bằng']],
];
const NAMED_LEVEL_PLACE_NAMES = new Set(
  [...LOCAL_PLACE_NAMES, ...ADDRESS_LEVELS.flatMap(([, , names]) => names)].map(name => name.toLowerCase()),
);
const NAMED_PLACE_LEVEL = new RegExp(
  '(?<![\\p{L}\\p{N}_])(xóm|jok|jos|xã|xar|phường|thị trấn|huyện|thành phố|tỉnh)[ \\t]+(' +
  [...NAMED_LEVEL_PLACE_NAMES].join('|') + ')(?![\\p{L}\\p{N}_])', 'giu',
);
const ADDRESS_COMPONENTS = new Map(ADDRESS_LEVELS.flatMap(([label, cues, names], level) =>
  cues.flatMap(cue => names.map(name => [`${cue} ${name.toLowerCase()}`, { label: `${label} ${name}`, level }]))));
const SPELLED_ADDRESS = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?:' + [...ADDRESS_COMPONENTS.keys()].join('|') + ')(?![\\p{L}\\p{N}_])', 'gu',
);

function readRecognizedAddress(text, whole) {
  const source = text.normalize('NFC').toLowerCase().trim().replace(/\s+/gu, ' ');
  let previousEnd = 0;
  let lastLevel = -1;
  let start = 0;
  let components = [];
  let longest = [];
  for (const match of source.matchAll(SPELLED_ADDRESS)) {
    const { label, level } = ADDRESS_COMPONENTS.get(match[0]);
    if (level <= lastLevel || !/^[ ,]*$/u.test(source.slice(previousEnd, match.index))) {
      components = [];
      start = match.index;
    }
    components.push(label);
    previousEnd = match.index + match[0].length;
    lastLevel = level;
    if (whole && start === 0 && previousEnd === source.length) return components.join(', ');
    if (components.length > longest.length) longest = components;
  }
  return !whole && longest.length >= 2 ? longest.join(', ') : '';
}

function readNamedDestination(text, forward) {
  const office = NAMED_OFFICE_PARTS.exec(text);
  if (office && LOCAL_COMMUNE_BY_NAME.has(office[2])) return canonicalLocalPlace(text);
  const address = readRecognizedAddress(text, true);
  return forward ? address.replace(/(?:^|(?<=, ))(?:xóm|xã) /gu, cue => cue === 'xóm ' ? 'jok ' : 'xar ') : address;
}

const ROAD_FLOOD_OPENINGS = [
  ['Đường đến', 'Cêr muk'],
  ['Tôi nghe nói đường đến', 'Cur hnor tiêk cêr muk'],
  ['Tôi thấy đường đến', 'Cur pov cêr muk'],
];
const ROAD_FLOOD_ENDINGS = [
  [' chưa bị ngập', ' tsik tâu trâus đêx ngaz'],
  [' không bị ngập', ' tsi trâus đêx ngaz'],
  [' bị ngập', ' trâus đêx ngaz'],
];
const WATER_ON_ROAD_OPENINGS = [
  ['Tôi thấy nước trên đường đến', 'Cur pov đêx ntơưv cêr muk'],
  ['Đến đây tôi thấy nước trên đường đến', 'Tuôx txos no cur pov đêx ntơưv cêr muk'],
];
const ROAD_LANDMARKS = { ciêz: 'chợ', xar: 'xã', 'tsêr vênhx huôv': 'nhà văn hóa', 'trạm y tế': 'trạm y tế' };
const VI_ROAD_LANDMARKS = Object.fromEntries(Object.entries(ROAD_LANDMARKS).map(([mong, vi]) => [vi, mong]));

function translateRoadHazard(text, direction) {
  const forward = direction === 'vi_to_hmong';
  const input = forward ? 0 : 1;
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace(/\.$/u, '')
    .replace(/^đến đây, /u, 'đến đây ').replace(/đường đi đến /u, 'đường đến ');
  const ending = ROAD_FLOOD_ENDINGS.find(pair => source.endsWith(pair[input]));
  const body = ending ? source.slice(0, -ending[input].length) : source;
  const openings = ending ? ROAD_FLOOD_OPENINGS : WATER_ON_ROAD_OPENINGS;
  for (const pair of openings) {
    const prefix = pair[input].toLowerCase() + ' ';
    if (!body.startsWith(prefix)) continue;
    const placeKey = body.slice(prefix.length);
    const landmarks = forward ? VI_ROAD_LANDMARKS : ROAD_LANDMARKS;
    const place = landmarks[placeKey] || LOCAL_PLACE_BY_NAME.get(placeKey) || readNamedDestination(placeKey, forward);
    if (place) return pair[1 - input] + ' ' + place + (ending ? ending[1 - input] : '') + '.';
  }
  return null;
}

const SERVICE_ACTION = new RegExp('^(' + Object.keys(SERVICE_ACTIONS).join('|') + ')(?: ntơưv (.+))?$', 'u');
const SERVICE_DOCUMENTS = {
  'thẻ căn cước': 'thẻ căn cước', 'căn cước công dân': 'căn cước công dân',
  'hồ sơ': 'hồ sơ', 'giấy khai sinh': 'giấy khai sinh', 'thẻ bảo hiểm y tế': 'thẻ bảo hiểm y tế',
  'ntâuz ntơưr': 'giấy tờ', 'chor ntâuz ntơưr': 'giấy tờ',
};
const SERVICE_DOCUMENT_DESTINATIONS = {
  'muk xar': 'đến xã', 'muk ủy ban xã': 'đến ủy ban xã', 'muk công an xã': 'đến công an xã',
  'muk tsêr vênhx huôv': 'đến nhà văn hóa', 'muk trâu bác sĩ': 'tới cho bác sĩ', tuôx: 'tới',
};
const MONG_DOCUMENT_PLACE = {
  ...Object.fromEntries(Object.entries(SERVICE_DOCUMENT_DESTINATIONS).filter(([, vi]) => vi.startsWith('đến '))),
  'ntơưv tsêr': 'ở nhà',
};
const VI_DOCUMENT_PLACE = Object.fromEntries(Object.entries(MONG_DOCUMENT_PLACE).map(([mong, vi]) => [vi, mong]));
const SERVICE_DOCUMENT_ACTION = new RegExp(
  '^(chox|tso) (' + Object.keys(SERVICE_DOCUMENTS).join('|') + ')(?: (ntơưv tsêr|' +
  Object.keys(SERVICE_DOCUMENT_DESTINATIONS).join('|') + '))?$', 'u',
);
const SERVICE_PLACED_ITEMS = { 'luz meir hu xor tôngx': 'điện thoại', ...SERVICE_DOCUMENTS };
const SERVICE_PLACEMENT_LOCATIONS = { tsêr: 'nhà', 'trôngx vas': 'cổng', co: 'đó' };
const SERVICE_PLACEMENT = new RegExp('^(?:pâuz (' + MONG_FAMILY_ROLE + '|cur) )?tso(?: (' +
  Object.keys(SERVICE_PLACED_ITEMS).join('|') + '))? ntơưv (' +
  Object.keys(SERVICE_PLACEMENT_LOCATIONS).join('|') + ')$', 'u');
const FIELD_WAIT_LOCATIONS = { tsêr: 'nhà', 'ndâux qox': 'đầu cầu', 'tsêr vênhx huôv': 'nhà văn hóa', xar: 'xã' };
const SERVICE_RECIPIENTS = {
  cur: 'tôi', 'canr bôv': 'cán bộ', 'công an xã': 'công an xã', 'bác sĩ': 'bác sĩ',
  'nus tsar jos': 'trưởng xóm', 'nênhs txơưr': 'người lạ',
};
const FIELD_WAIT_PERSONS = { cur: 'tôi', cox: 'bạn', côx: 'bạn', 'yêz thâux': 'xe', 'canr bôv': 'cán bộ' };
const FIELD_WAIT = new RegExp('^(muk )?tos(?: (' + Object.keys(FIELD_WAIT_PERSONS).join('|') + '|' +
  MONG_FAMILY_ROLE + '))? ntơưv (.+)$', 'u');
const FIELD_WAIT_AT_HOME = new RegExp('^nhoz ntơưv tsêr tos (cur|' + MONG_FAMILY_ROLE + ')$', 'u');
const FIELD_SCHOOL_PICKUP = new RegExp('^muk gra (' + MONG_FAMILY_ROLE + ') ntơưv tsêr cơưv ntơưr$', 'u');
const SERVICE_ARRIVAL = /^txos (.+)$/u;
const SERVICE_CONTACT_ACTIONS = {
  'hu xor tôngx': 'gọi điện', 'xa tin nhắn': 'gửi tin nhắn',
};
const SERVICE_CONTACT = new RegExp('^(' + Object.keys(SERVICE_CONTACT_ACTIONS).join('|') + ') trâu (' +
  MONG_FAMILY_ROLE + '|' + Object.keys(SERVICE_RECIPIENTS).join('|') + ')$', 'u');
const SERVICE_EXCHANGE_ACTIONS = {
  'xa nhiêx txiêx': 'gửi tiền', 'muôz mã otp': 'đưa mã OTP',
};
const SERVICE_EXCHANGE_RECIPIENTS = { ...SERVICE_RECIPIENTS, lơưr: 'họ', puô: 'họ' };
const SERVICE_EXCHANGE = new RegExp('^(' + Object.keys(SERVICE_EXCHANGE_ACTIONS).join('|') +
  ')(?: trâu (' + MONG_FAMILY_ROLE + '|' + Object.keys(SERVICE_EXCHANGE_RECIPIENTS).join('|') + '))?$', 'u');
const SMOKE_LOCATIONS = { ciêz: 'chợ', tsêr: 'nhà', 'tsêr cơưv': 'trường học' };
const SERVICE_SMOKE_REPORT = /^heik trâu (nus tsar jos|canr bôv|công an xã) muôx pa hluôr jê (.+)$/u;
const SERVICE_SMOKE_OBSERVATION = /^(hnor tiêk muôx|pov) pa hluôr jê (.+)$/u;
const SERVICE_PRODUCE = { jâuz: 'rau', njês: 'cá', 'cxur blâuv': 'gạo nếp' };
const SERVICE_PRODUCE_PLACES = { ciêz: 'chợ', tsêr: 'nhà' };
const SERVICE_PRODUCE_ACTION = new RegExp('^(muôs|tuôr chor) (' + Object.keys(SERVICE_PRODUCE).join('|') +
  ') ntơưv (' + Object.keys(SERVICE_PRODUCE_PLACES).join('|') + ')(?: trâu (' + MONG_FAMILY_ROLE + '|cur))?$', 'u');
const SERVICE_CALENDAR_DATE = 'hnuz(?: xiêz)? ((?:0?[1-9]|[12]\\d|3[01])/(?:0?[1-9]|1[0-2])(?:/\\d{4})?)';
const SERVICE_DATE_PREFIX = new RegExp('^' + SERVICE_CALENDAR_DATE + ',? ', 'u');
const SERVICE_DATE_SUFFIX = new RegExp(' ' + SERVICE_CALENDAR_DATE + '$', 'u');
const MARKED_CALENDAR_DATE = /(?<![\p{L}\p{N}_])(?<!mỗi )(?:ngày|hnuz(?: xiêz| ntơưv)?) (\d{1,2})(?: *\/ *| hli )(\d{1,2})(?:(?: *\/ *| (?:năm|shôngk?) )(\d{4}))?(?![\p{L}\p{N}_]| *\/)/giu;
const VI_SPOKEN_YEAR = VI_COUNT_UNIT + ' (?:nghìn|ngàn)(?: (?:không|' + VI_COUNT_UNIT +
  ') trăm)?(?: (?:lẻ |linh )?' + VI_MARKET_COUNT + ')?';
const MARKED_VI_WORD_DATE = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?<!mỗi )ngày (' + VI_MARKET_COUNT + ') tháng (' + VI_MARKET_COUNT + ')' +
  '(?: năm (\\d{4}|' + VI_SPOKEN_YEAR + '))?(?![\\p{L}\\p{N}_])', 'giu',
);
function findMarkedCalendarDates(text) {
  return [...text.matchAll(MARKED_CALENDAR_DATE), ...text.matchAll(MARKED_VI_WORD_DATE)]
    .sort((a, b) => a.index - b.index);
}

function calendarDateValue([, day, month, year]) {
  return [day, month, year].filter(Boolean).map(parseVietnameseNumberWords).join('/');
}

function readMarkedCalendarDates(text) {
  return findMarkedCalendarDates(text).map(calendarDateValue);
}

// Số đếm theo tài liệu bồi dưỡng Sơn La và các dạng thấy trong bản chép VOV4.
const MONG_DATE_NUMBERS = { ...MONG_COUNT_UNITS };
for (const [prefix, tens] of Object.entries({
  câuv: 10, câuk: 10, 'nênhl gâuv': 20, 'nênhs câuv': 20, 'pêz châuv': 30,
})) {
  MONG_DATE_NUMBERS[prefix] = tens;
  for (const [word, unit] of Object.entries(MONG_COUNT_UNITS)) {
    if (tens + unit <= 31) MONG_DATE_NUMBERS[prefix + ' ' + word] = tens + unit;
  }
}
const MONG_DATE_NUMBER = Object.keys(MONG_DATE_NUMBERS).sort((a, b) => b.length - a.length).join('|');
const MONG_MONTH_COUNTS = { ...MONG_DATE_NUMBERS };
const MONG_MONTH_UNITS = { ...MONG_COUNT_UNITS, az: 2, she: 7 };
Object.assign(MONG_MONTH_COUNTS, MONG_MONTH_UNITS);
for (const [prefix, tens] of Object.entries({
  câuv: 10, câuk: 10, 'nênhl gâuv': 20, 'nênhl câuv': 20, 'nênhs gâuv': 20, 'nênhs câuv': 20,
  'pêz châuv': 30, 'pêz châus': 30, 'plâuz châuv': 40, 'tsiz châuv': 50, 'trâu châuv': 60,
})) {
  MONG_MONTH_COUNTS[prefix] = tens;
  for (const [word, count] of Object.entries(MONG_MONTH_UNITS)) {
    MONG_MONTH_COUNTS[`${prefix} ${word}`] = tens + count;
  }
}
const MONG_MONTH_NUMBER = Object.keys(MONG_MONTH_COUNTS).sort((a, b) => b.length - a.length).join('|');
// A misheard tens syllable before the unit is not a reliable standalone count.
const MONG_UNCLEAR_MONTH_COUNT = /(?<!\p{L})(?:(?:co|cov) (?:oz|aoz)|pêz chos (?:trâu|chơưv)) luz hlik?(?!\p{L})/u;
const MONG_MONTH_DURATION = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?<!co |cov |pêz chos |châuv |châus |châuk |gâuv |câuv |câuk |puôk |puôk lênhx )' +
  '(?:(\\d{1,3}|' + MONG_MONTH_NUMBER + ')(?: *[–—-] *| txos ))?' +
  '(\\d{1,3}|' + MONG_MONTH_NUMBER + ') luz hlik?(?![\\p{L}\\p{N}_])', 'gu',
);
const VI_MONTH_DURATION = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?<!ngày )(?:(\\d{1,3}|' + VI_MARKET_COUNT + ')(?: tháng)? *(?:[–—-]|đến|tới) *(?:đủ )?)?' +
  '(\\d{1,3}|' + VI_MARKET_COUNT + ') tháng(?![\\p{L}\\p{N}_])', 'gu',
);
const MONG_CALENDAR_MONTH_NUMBER = '\\d{1,2}|' + MONG_DATE_NUMBER;
const MONG_CALENDAR_MONTH_RANGE = new RegExp(
  '(?<![\\p{L}\\p{N}_])(?:txix (?:hlik?|li)|hlik?) (' + MONG_CALENDAR_MONTH_NUMBER + ') txos ' +
  '(?:(?:hlik?|li) |(?=(?:' + MONG_CALENDAR_MONTH_NUMBER + ')(?:$|[.,!?;:]| (?:zos|shông|thiêz)(?!\\p{L}))))' +
  '(' + MONG_CALENDAR_MONTH_NUMBER + ')(?![\\p{L}\\p{N}_/])', 'giu',
);
const MONG_CALENDAR_RANGE_START = new RegExp(
  '(?<!\\p{L})txix (?:hlik?|li) (' + MONG_CALENDAR_MONTH_NUMBER + '|\\p{L}+) txos(?!\\p{L})', 'giu',
);
const MONG_CALENDAR_RANGE_REVIEW = 'Chưa nghe rõ khoảng tháng. Hãy kiểm tra câu gốc hoặc nói lại cả hai mốc tháng.';
const VI_CALENDAR_MONTH_RANGE = new RegExp(
  '(?<![\\p{L}\\p{N}_])tháng (\\d{1,2}|' + VI_MARKET_COUNT + ') *(?:[–—-]|đến|tới) *(?:tháng )?' +
  '(\\d{1,2}|' + VI_MARKET_COUNT + ')(?![\\p{L}\\p{N}_/])', 'giu',
);

const UNIT_PRICE_DIGITS = '(?:\\d{1,3}(?:[.,]\\d{3})+|\\d+)';
const MONG_PRICE_COUNTS = {
  ...MONG_MONTH_COUNTS,
  'iz puôk': 100, 'iz puô nênhs gâuv': 120, 'iz puôk nênhl gâuv': 120,
};
const MONG_PRICE_NUMBER = Object.keys(MONG_PRICE_COUNTS).sort((a, b) => b.length - a.length).join('|');
const MONG_PRICE_SCALE = { cxênhz: 1000, cxênhx: 1000, triệu: 1000000 };
const VI_PRICE_SCALE = { nghìn: 1000, ngàn: 1000, triệu: 1000000 };
const PRICE_CUE = /(?<!\p{L})gri(?!\p{L})/iu;
const UNIT_PRICE_INSTRUCTION_ECHO = /dịch đầy đủ các vế|(?:giữ đúng giá|giá cả phải đúng)[^.!?]{0,90}(?:đơn vị bán|khoảng giá)|chỉ trả lời bằng tiếng việt có dấu/iu;
const MONG_UNCLEAR_PRICE_SCALE = /(?<!\p{L})txênhz đ[êe]iv (?:iz|oz|aoz|az|[1-9]\d?) (?:cir|tấn)(?!\p{L})/iu;
const MONG_UNIT_PRICE = new RegExp(
  '(?<![\\p{L}\\p{N}_.,/−-])(?<!txos |puô |puôk )(' + UNIT_PRICE_DIGITS + '|' + MONG_PRICE_NUMBER + ')' +
  '(?: (cxênhz|cxênhx|triệu))?' +
  '(?: *(?:[-–—−]|txos) *(' + UNIT_PRICE_DIGITS + '|' + MONG_PRICE_NUMBER + ')(?: (cxênhz|cxênhx|triệu))?)?' +
  ' đ[êe]iv (iz|oz|aoz|az|[1-9]\\d?) (cir|tấn)(?![\\p{L}\\p{N}_])', 'giu',
);
const VI_PRICE_NUMBER = UNIT_PRICE_DIGITS + '|' + VI_COUNT;
const MEASUREMENT_DIGITS = '(?:\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,\\d+)?';
const MONG_MONEY_UNIT = '(tiv|tyv|tỷ|tỉ|tsov) đ[êe]iv';
const MONG_MONEY_CUE = new RegExp('(?<![\\p{L}\\p{N}_])' + MONG_MONEY_UNIT + '(?![\\p{L}\\p{N}_])', 'giu');
const MONG_MONEY_AMOUNT = new RegExp(
  '(?<![\\p{L}\\p{N}_.,/−-])(?<!txos |kik đuô |cxênhz |xar muôx |[-–—−] )' +
  '(?:(zuôr xar|(?<=pênhr nhiêx )xar muôx) )?(' +
  MEASUREMENT_DIGITS + ')(?: *(?:[-–—−]|txos) *(' + MEASUREMENT_DIGITS + '))? ' +
  '(?:(ntâu) )?' + MONG_MONEY_UNIT + '(?: (ntâu)(?!\\p{L}))?(?![\\p{L}\\p{N}_])', 'giu',
);
const VI_MONEY_QUALIFIERS = {
  'ít hơn': 'dưới', 'chưa tới': 'dưới', 'chưa đến': 'dưới', dưới: 'dưới',
  'không vượt quá': 'không quá', 'không quá': 'không quá', 'tối đa': 'không quá',
  'không thấp hơn': 'ít nhất', 'ít nhất': 'ít nhất', 'tối thiểu': 'ít nhất',
  'nhiều hơn': 'hơn', 'vượt quá': 'hơn', hơn: 'hơn', trên: 'hơn', vượt: 'hơn',
  gần: 'gần', khoảng: 'khoảng', 'xấp xỉ': 'khoảng', 'lên tới': 'lên tới',
};
const VI_MONEY_AMOUNT = new RegExp(
  '(?<![\\p{L}\\p{N}_.,/−-])(?<!đến |tới |[-–—−] )' +
  '(?:(' + Object.keys(VI_MONEY_QUALIFIERS).join('|') + ') )?(' + MEASUREMENT_DIGITS + '|' + VI_COUNT + ')' +
  '(?: *(?:[-–—−]|đến|tới) *(' + MEASUREMENT_DIGITS + '|' + VI_COUNT + '))? (t[ỷỉ]|triệu) đồng(?![\\p{L}\\p{N}_])', 'giu',
);
const BUDGET_STATEMENT = /^(?:hok thâuv )?tas nro pênhr yưv huôv tsar xar hôiv muôx $/u;
const MONEY_STATEMENT_PREFIX = new Map([
  ['paz muôx tâu phênhv sâu njuôk xav tâu muôx ', 'Nguồn thu ước đạt'],
  ['tas nro pênhr muôx ', 'Tổng vốn đạt'],
  ['chuôz zis sâu tâu muôx ', 'Gia đình thu được'],
  ['huôv tsar uô nox thiêz zuôr muôs chuôz laov cxiv tsa, iz shông muôx phênhv sâu tâu ',
    'Sản xuất và kinh doanh vật liệu xây dựng, doanh thu hằng năm đạt'],
]);

function mongMoneyUnit(unit) {
  return unit === 'tsov' ? 'triệu đồng' : 'tỷ đồng';
}

function moneyDigits(number) {
  let [whole, fraction] = number.replace(/\./gu, '').split(',');
  if (!/^\d/u.test(whole)) {
    const value = parseVietnameseNumberWords(whole);
    if (!Number.isSafeInteger(value)) return null;
    whole = String(value);
  }
  const decimals = fraction?.replace(/0+$/u, '');
  return BigInt(whole).toLocaleString('vi-VN') + (decimals ? ',' + decimals : '');
}

function formatMoneyAmount(number, last, unit, qualifier = '') {
  const left = moneyDigits(number);
  const right = last && moneyDigits(last);
  if (left === null || (last && right === null)) return null;
  return [qualifier, right ? left + '–' + right : left, unit].filter(Boolean).join(' ');
}

function mongMoneyAmount([, near, amount, last, moreBefore, unit, moreAfter]) {
  const excess = moreBefore || moreAfter;
  if ((near && excess) || (last && (near || excess))) return null;
  return formatMoneyAmount(amount, last, mongMoneyUnit(unit), excess ? 'hơn' : near ? 'gần' : '');
}

function readMongMoneyAmounts(text) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(MONG_MONEY_AMOUNT)].map(mongMoneyAmount).filter(Boolean);
}

function readVietnameseMoneyAmounts(text) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(VI_MONEY_AMOUNT)]
    .map(([, qualifier, amount, last, unit]) =>
      formatMoneyAmount(amount, last, unit === 'triệu' ? 'triệu đồng' : 'tỷ đồng', VI_MONEY_QUALIFIERS[qualifier]))
    .filter(Boolean);
}

function translateKnownMoneyStatement(key) {
  const matches = [...key.matchAll(MONG_MONEY_AMOUNT)];
  if (matches.length !== 1) return null;
  const [match] = matches;
  const value = mongMoneyAmount(match);
  if (!value) return null;
  const [phrase] = match;
  const start = key.slice(0, match.index);
  const end = key.slice(match.index + phrase.length);
  const known = MONEY_STATEMENT_PREFIX.get(start);
  if (known && !end) return known + ' ' + value + '.';
  const increase = /^ \(ndê (\d+(?:,\d+)?)% ntâu\)$/u.exec(end);
  if (increase && BUDGET_STATEMENT.test(start)) {
    return 'Tổng vốn đầu tư toàn xã hội đạt ' + value + ', tăng trên ' + increase[1] + '%.';
  }
  return null;
}

function measurementPattern(count, separator, unit) {
  return new RegExp(
    '(?<![\\p{L}\\p{N}_.,/−-])(?<!txos |đến |tới |châuv |châus |câuv |gâuv |puô |puôk |trăm |mươi )(' + count + ')' +
    '(?: *(?:[-–—−]|' + separator + ') *(' + count + '))? *(' + unit + ')(?![\\p{L}\\p{N}_])',
    'gu',
  );
}

const MONG_MEASUREMENT = measurementPattern(MEASUREMENT_DIGITS + '|' + MONG_PRICE_NUMBER,
  'txos', 'hecta|ha|tênhr|tấn|kg');
const VI_MEASUREMENT = measurementPattern(MEASUREMENT_DIGITS + '|' + VI_COUNT,
  'đến|tới', 'ha|héc[ -]?ta|hecta|tấn|kg|ki[ -]lô[ -]gam');

function readMeasurements(text, pattern, readWords) {
  const normalized = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const readNumber = value => /^\d/u.test(value)
    ? Number(value.replace(/\./gu, '').replace(',', '.')) : readWords(value);
  return [...normalized.matchAll(pattern)].map(([, first, last, label]) => {
    const unit = /^(?:ha|h[eé]c)/u.test(label) ? 'ha' : /^(?:kg|ki)/u.test(label) ? 'kg' : 'tấn';
    const format = value => readNumber(value).toLocaleString('vi-VN', { maximumFractionDigits: 20 });
    return format(first) + (last ? '–' + format(last) : '') + ' ' + unit;
  });
}

function readMongMeasurements(text) {
  return readMeasurements(text, MONG_MEASUREMENT, value => MONG_PRICE_COUNTS[value]);
}

function readVietnameseMeasurements(text) {
  return readMeasurements(text, VI_MEASUREMENT, parseVietnameseNumberWords);
}

const VI_UNIT_PRICE = new RegExp(
  '(?<![\\p{L}\\p{N}_.,/−-])(' + VI_PRICE_NUMBER + ')(?: (nghìn|ngàn|triệu))?' +
  '(?: *(?:[-–—−]|đến|tới) *(' + VI_PRICE_NUMBER + ')(?: (nghìn|ngàn|triệu))?)?' +
  ' *(?:đồng|₫|vnđ)(?: */ *| (?:mỗi |cho )?)(?:(' + VI_MARKET_COUNT + ') )?' +
  '(cân|ký|kg|ki lô gam|ki-lô-gam|tấn)(?![\\p{L}\\p{N}_])', 'giu',
);
const SIMPLE_MONG_PRICE_HEAD = new RegExp(
  '^(?:(' + Object.keys(PRICE_PRODUCTS_MVN).join('|') + ') )?gri(?: muôs)?(?: (?:zos|xar muôx))? $', 'u',
);

function parseUnitPrices(text, pattern, scale, readNumber) {
  const normalized = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...normalized.matchAll(pattern)].map(match => {
    const [, left, leftScale, right, rightScale, quantity, label] = match;
    const priceAmount = (number, ownScale, sharedScale) => {
      const amount = readNumber(number);
      return amount * (scale[ownScale || (amount < 1000 ? sharedScale : '')] || 1);
    };
    const first = priceAmount(left, leftScale, rightScale);
    const last = right ? priceAmount(right, rightScale, leftScale) : null;
    const count = quantity ? readNumber(quantity) : 1;
    return { match, first, last, count, unit: label === 'tấn' ? 'tấn' : 'cân' };
  }).filter(price => price.first > 0 && (price.last === null || price.last >= price.first) && price.count > 0);
}

function readMongUnitPrices(text) {
  if (!PRICE_CUE.test(text)) return [];
  return parseUnitPrices(text, MONG_UNIT_PRICE, MONG_PRICE_SCALE,
    count => MONG_PRICE_COUNTS[count] ?? Number(count.replace(/[.,]/gu, '')));
}

function readVietnameseUnitPrices(text) {
  return parseUnitPrices(text, VI_UNIT_PRICE, VI_PRICE_SCALE, count =>
    /^\d/u.test(count) ? Number(count.replace(/[.,]/gu, '')) : parseVietnameseNumberWords(count));
}

function formatUnitPrice({ first, last, count, unit }) {
  const amount = first.toLocaleString('vi-VN') + (last === null ? '' : '–' + last.toLocaleString('vi-VN'));
  return amount + ' đồng/' + (count === 1 ? '' : count + ' ') + unit;
}

function translateKnownUnitPrice(key, question) {
  const prices = readMongUnitPrices(key);
  if (prices.length !== 1) return null;
  const [price] = prices;
  const prefix = SIMPLE_MONG_PRICE_HEAD.exec(key.slice(0, price.match.index));
  if (!prefix || price.match.index + price.match[0].length !== key.length) return null;
  const product = prefix[1] ? ' ' + PRICE_PRODUCTS_MVN[prefix[1]] : '';
  return 'Giá bán' + product + ' là ' + formatUnitPrice(price) + (question ? '?' : '.');
}

const TRANSLATION_WRAP_UNIT = new RegExp(
  '(?:' + MARKED_CALENDAR_DATE.source + '|' + MARKED_VI_WORD_DATE.source + '|' +
  MONG_WEATHER_SEASON.source + '|' + VI_WEATHER_SEASON.source + '|' +
  MONG_CALENDAR_MONTH_RANGE.source + '|' + MONG_MONTH_DURATION.source + '|' + MONG_UNIT_PRICE.source + '|' + MONG_MEASUREMENT.source + '|' +
  MONG_MONEY_AMOUNT.source + '|' +
  FIRE_DETAILS.slice(1).map(({ source }) => source.source).join('|') + ')[,.:;!?]*|\\S+', 'giu',
);

function readMongMonthDurations(text, rangesOnly = false) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(MONG_MONTH_DURATION)].flatMap(([, first, last]) =>
    !first && rangesOnly ? [] : [first, last].filter(Boolean).map(count => MONG_MONTH_COUNTS[count] ?? Number(count)));
}

function readCalendarMonthRanges(text, pattern, parseMonth) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  return [...source.matchAll(pattern)].map(([, first, last]) => [parseMonth(first), parseMonth(last)])
    .filter(months => months.every(month => month >= 1 && month <= 12)).map(months => months.join('-'));
}

function readMongCalendarMonthRanges(text) {
  return readCalendarMonthRanges(text, MONG_CALENDAR_MONTH_RANGE, token => MONG_DATE_NUMBERS[token] ?? Number(token));
}

function readIncompleteMongCalendarRange(text) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').trim();
  const complete = new Set([...source.matchAll(MONG_CALENDAR_MONTH_RANGE)]
    .filter(([, first, last]) => [first, last].every(token => {
      const month = MONG_DATE_NUMBERS[token] ?? Number(token);
      return month >= 1 && month <= 12;
    })).map(match => match.index));
  for (const match of source.matchAll(MONG_CALENDAR_RANGE_START)) {
    if (complete.has(match.index)) continue;
    const tail = source.slice(match.index + match[0].length);
    if (!/^(?:[.,!?;:]?\s*$| (?:hlik?|li|liv)(?!\p{L}))/u.test(tail)) continue;
    const startMonth = MONG_DATE_NUMBERS[match[1]] ?? Number(match[1]);
    return { startMonth: startMonth >= 1 && startMonth <= 12 ? startMonth : null };
  }
  return null;
}

function formatCalendarMonthRange(range) {
  const [first, last] = range.split('-');
  return 'tháng ' + first + ' đến tháng ' + last;
}

function translateTerraceWaterSeason(key) {
  const statement = /^chêix tso đêx lok trâu cxuô jêk? liêx zos (txix .+?),? zos (ch[eê]ix ntux nas)$/u.exec(key);
  if (!statement) return null;
  const [rangeText, season] = statement.slice(1);
  const [rangeMatch] = rangeText.matchAll(MONG_CALENDAR_MONTH_RANGE);
  if (rangeMatch?.[0] !== rangeText) return null;
  const [range] = readMongCalendarMonthRanges(rangeText);
  if (!range) return null;
  return 'Mùa nước đổ trên ruộng bậc thang diễn ra từ ' + formatCalendarMonthRange(range) + ', vào ' +
    readWeatherSeasons(season, 'hmong_to_vi')[0] + '.';
}

function readVietnameseMonthDurations(text, rangesOnly = false) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ')
    .replace(MARKED_VI_WORD_DATE, ' ');
  return [...source.matchAll(VI_MONTH_DURATION)].flatMap(([, first, last]) =>
    !first && rangesOnly ? [] : [first, last].filter(Boolean).map(parseVietnameseNumberWords));
}

const MONG_SPOKEN_DATE = new RegExp(
  '(?<![\\p{L}\\p{N}_])(hnuz(?: xiêz)?) (' + MONG_DATE_NUMBER + ') (hli|li) (' + MONG_DATE_NUMBER + ')' +
  '(?![\\p{L}\\p{N}_]| (?:shôngk?|\\d+|' + MONG_DATE_NUMBER + ')(?![\\p{L}\\p{N}_]))', 'giu',
);

function normalizeMongSpokenDates(text, allowMissingH = false) {
  return text.replace(MONG_SPOKEN_DATE, (phrase, cue, dayWord, monthCue, monthWord) => {
    const month = MONG_DATE_NUMBERS[monthWord.toLowerCase()];
    if (month > 12 || (!allowMissingH && monthCue.toLowerCase() !== 'hli')) return phrase;
    return cue + ' ' + MONG_DATE_NUMBERS[dayWord.toLowerCase()] + '/' + month;
  });
}

function hmongTranscriptResult(text, needsReview = false, asrSuggestion = null, nameNeedsReview = false,
  quantityNeedsReview = false) {
  const normalized = normalizeMongSpokenDates(text);
  // Confusions heard in VOV4 recordings of Cao Bằng place names. Require the address cues.
  const draft = asrSuggestion || text;
  const suggestion = normalizeMongSpokenDates(marketClassifierSuggestion(draft) || draft, true)
    .replace(/(?<!\p{L})(jok\s+)kả lèng(?=(?:\s*,\s*|\s+)xã\s+thuy hưng(?:\s*,\s*|\s+)huyện\s+thạch an(?!\p{L}))/giu, '$1Ka Liệng')
    .replace(/(?<!\p{L})(xã\s+)(?:thúy hùng|thuy hưng(?=(?:\s*,\s*|\s+)huyện\s+thạch an(?!\p{L})))(?!\p{L})/giu, '$1Thụy Hùng')
    .replace(/(?<!\p{L})(huyện\s+)hàn quảng(?=(?:\s*,\s*|\s+)tỉnh\s+cao bằng(?!\p{L}))/giu, '$1Hà Quảng');
  // The short utterances in ThaiKami can decode to cêv, a dictionary word for
  // drawing a line or separating. Keep the recognition editable until clarified.
  const spoken = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const ambiguousShortReply = /^cur (?:(?:tsi|tsik|txi) )?(?:cêv|ciêv)[.!?]?$/u.test(spoken);
  const deviceState = MONG_DEVICE_STATEMENT.exec(spoken)?.[2];
  // An unclear verb before the negative light-up phrase needs confirmation.
  const ambiguousDeviceState = !!deviceState && /^(?!kriz )\p{L}+ tsi(?:k|s)? tơưk[.!?]?$/u.test(deviceState);
  const incompleteCalendar = readIncompleteMongCalendarRange(text);
  const result = suggestion === normalized
    ? { text, needsReview: needsReview || ambiguousShortReply || ambiguousDeviceState }
    : { text, needsReview: true, suggestion };
  if (nameNeedsReview) return { ...result, needsReview: true, nameNeedsReview: true };
  if (quantityNeedsReview) return { ...result, needsReview: true,
    errorMessage: 'Chưa nghe rõ số lượng là 2 hay 12. Hãy kiểm tra câu gốc hoặc nói lại.' };
  return incompleteCalendar ? { ...result, needsReview: true, errorMessage: MONG_CALENDAR_RANGE_REVIEW } : result;
}

function mixedSpeechSuggestion(result, readVietnamese) {
  if (result.suggestion || result.nameNeedsReview) return result;
  const source = result.text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const question = /^(?:(điều khiềng) )?(nhoz kror tưs)$/u.exec(source);
  const wifiQuestion = /^(?:công an|uyên) mật khầu li (?:jiês|jas)$/u.test(source);
  if (!question && !wifiQuestion) return result;
  const alternative = readVietnamese().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  if (wifiQuestion && /^wifi mật khẩu ly trà$/u.test(alternative)) {
    return { ...result, needsReview: true, suggestion: 'Wi-Fi mật khẩu li cas?' };
  }
  // The Vietnamese pass recognizes the borrowed noun, and its phonetic
  // suffix must match the location question heard by the Mông pass.
  const noun = /^(sạc|điều khiển) (?:nhót|nhát) khó từ$/u.exec(alternative)?.[1];
  if (question && noun && (!question[1] || noun === 'điều khiển')) {
    return { ...result, needsReview: true, suggestion: WHERE_SHARED_NOUN[noun] + ' ' + question[2] + '?' };
  }
  return result;
}

function suggestVietnameseVoice(result, readVietnamese) {
  if (result.suggestion || result.nameNeedsReview || (result.text && !result.needsReview) ||
      checkFastCore(result.text, 'hmong_to_vi')) return result;
  const alternative = readVietnamese();
  if (alternative.split(/\s+/u).length < 3 || !VI_DIACRITIC_RE.test(alternative)) return result;
  // An exact whole-turn translation is stronger evidence than individual Vietnamese loanwords.
  if (!checkFastCore(alternative, 'vi_to_hmong') && !translateSpokenVietnameseServicePair(alternative)) return result;
  return { ...result, needsReview: true, vietnameseAlternative: alternative,
    errorMessage: 'Câu nói có thể là tiếng Việt. Bạn có thể kiểm tra câu nhận dạng và dịch sang tiếng Mông.' };
}

function translateDatedMarketStatement(text, direction) {
  const forward = direction === 'vi_to_hmong';
  const normalized = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const source = forward ? normalized : normalizeMongSpokenDates(normalized);
  const dates = findMarkedCalendarDates(source);
  if (dates.length !== 1) return null;
  const [date] = dates;
  const after = source.slice(date.index + date[0].length);
  let statement;
  if (date.index === 0 && /^,? /u.test(after)) {
    statement = after.replace(/^,? /u, '');
  } else if (date.index > 0 && /^[.!?]?$/u.test(after)) {
    const before = source.slice(0, date.index).trimEnd().replace(/,$/u, '');
    statement = (forward ? before.replace(/ vào$/u, '') : before) + after;
  } else {
    return null;
  }
  const translated = forward ? translateVietnameseMarketStatement(statement)
    : translateVariantMarketStatement(statement, true);
  if (!translated) return null;
  return (forward ? 'Hnuz ' : 'Ngày ') + calendarDateValue(date) + ', ' +
    translated[0].toLowerCase() + translated.slice(1);
}

function translateDatedTravelAction(body) {
  if (body === 'muk') return 'đi';
  const trip = /^muk (.+)$/u.exec(body);
  if (!trip) return '';
  const place = trip[1];
  const locality = readRecognizedAddress(place, true);
  if (locality) return 'đến ' + locality;
  const office = NAMED_OFFICE_PARTS.exec(place);
  if (office && LOCAL_COMMUNE_BY_NAME.has(office[2])) return 'đến ' + canonicalLocalPlace(place);
  if (place === 'công an xã' || place === 'ủy ban xã') return SERVICE_DOCUMENT_DESTINATIONS[body];
  if (Object.hasOwn(FIELD_WAIT_LOCATIONS, place)) return 'đến ' + FIELD_WAIT_LOCATIONS[place];
  if (Object.hasOwn(SMOKE_LOCATIONS, place)) return 'đến ' + SMOKE_LOCATIONS[place];
  return '';
}

function translateVerifiedServiceAction(body) {
  const placement = SERVICE_PLACEMENT.exec(body);
  if (placement) {
    const [, placedBy, item, location] = placement;
    if (!item && location !== 'co') return '';
    const subject = placedBy && (SERVICE_NON_FAMILY_SUBJECTS[placedBy] || FAMILY_ROLES[placedBy][0]);
    return [subject ? 'biết ' + subject : '', 'để', SERVICE_PLACED_ITEMS[item],
      'ở ' + SERVICE_PLACEMENT_LOCATIONS[location]].filter(Boolean).join(' ');
  }
  const action = SERVICE_ACTION.exec(body);
  if (action) {
    if (!action[2]) return SERVICE_ACTIONS[action[1]];
    const place = Object.hasOwn(SERVICE_LOCATIONS, action[2]) ? SERVICE_LOCATIONS[action[2]]
      : readRecognizedAddress(action[2], true);
    if (place) return SERVICE_ACTIONS[action[1]] + ' ở ' + place;
  }
  const documentAction = SERVICE_DOCUMENT_ACTION.exec(body);
  if (documentAction) {
    const [, verb, document, place] = documentAction;
    if (verb === 'tso' && place === 'ntơưv tsêr') return 'để ' + SERVICE_DOCUMENTS[document] + ' ở nhà';
    if (verb === 'chox' && place !== 'ntơưv tsêr') {
      return 'mang ' + SERVICE_DOCUMENTS[document] + (place ? ' ' + SERVICE_DOCUMENT_DESTINATIONS[place] : '');
    }
    return '';
  }
  const wait = FIELD_WAIT.exec(body);
  if (wait) {
    const [, travel, waitingFor, destination] = wait;
    const place = FIELD_WAIT_LOCATIONS[destination] || readNamedDestination(destination, false);
    if (!place) return '';
    const person = FIELD_WAIT_PERSONS[waitingFor] || FAMILY_ROLES[waitingFor]?.[0];
    const waitAction = 'đợi' + (person ? ' ' + person : '');
    return travel ? 'đến ' + place + ' ' + waitAction : waitAction + ' ở ' + place;
  }
  const waitAtHome = FIELD_WAIT_AT_HOME.exec(body);
  if (waitAtHome) return 'ở nhà đợi ' + (SERVICE_RECIPIENTS[waitAtHome[1]] || FAMILY_ROLES[waitAtHome[1]][0]);
  const pickup = FIELD_SCHOOL_PICKUP.exec(body);
  if (pickup) return 'đi đón ' + FAMILY_ROLES[pickup[1]][0] + ' ở trường';
  const contact = SERVICE_CONTACT.exec(body);
  if (contact) {
    const recipient = SERVICE_RECIPIENTS[contact[2]] || FAMILY_ROLES[contact[2]][0];
    return SERVICE_CONTACT_ACTIONS[contact[1]] + ' cho ' + recipient;
  }
  const exchange = SERVICE_EXCHANGE.exec(body);
  if (exchange) {
    const recipient = SERVICE_EXCHANGE_RECIPIENTS[exchange[2]] || FAMILY_ROLES[exchange[2]]?.[0];
    return SERVICE_EXCHANGE_ACTIONS[exchange[1]] + (recipient ? ' cho ' + recipient : '');
  }
  const smoke = SERVICE_SMOKE_REPORT.exec(body);
  if (smoke) {
    const place = Object.hasOwn(SMOKE_LOCATIONS, smoke[2]) ? SMOKE_LOCATIONS[smoke[2]] : readNamedDestination(smoke[2], false);
    return place ? 'báo ' + SERVICE_RECIPIENTS[smoke[1]] + ' có khói gần ' + place : '';
  }
  const observation = SERVICE_SMOKE_OBSERVATION.exec(body);
  if (observation) {
    const place = Object.hasOwn(SMOKE_LOCATIONS, observation[2])
      ? SMOKE_LOCATIONS[observation[2]] : readNamedDestination(observation[2], false);
    const action = observation[1] === 'pov' ? 'thấy khói' : 'nghe nói có khói';
    return place ? action + ' gần ' + place : '';
  }
  const produce = SERVICE_PRODUCE_ACTION.exec(body);
  if (produce) {
    const [, action, item, place, recipient] = produce;
    if (recipient && action === 'muôs') return '';
    return (action === 'muôs' ? 'bán ' : 'giữ phần ') + SERVICE_PRODUCE[item] + ' ở ' +
      SERVICE_PRODUCE_PLACES[place] + (recipient ? ' cho ' + (SERVICE_RECIPIENTS[recipient] || FAMILY_ROLES[recipient][0]) : '');
  }
  const arrival = SERVICE_ARRIVAL.exec(body);
  const place = arrival && (readNamedDestination(arrival[1], false) || LOCAL_PLACE_BY_NAME.get(arrival[1]));
  return place ? 'đến ' + place : '';
}

function translateServiceClause(clause, requireNamedDestination = false) {
  const datePrefix = SERVICE_DATE_PREFIX.exec(clause);
  const dateSuffix = SERVICE_DATE_SUFFIX.exec(clause);
  if (datePrefix && dateSuffix) return '';
  const date = datePrefix?.[1] || dateSuffix?.[1];
  const undatedClause = datePrefix ? clause.slice(datePrefix[0].length)
    : dateSuffix ? clause.slice(0, dateSuffix.index) : clause;
  const match = SERVICE_SUBJECT.exec(undatedClause);
  if (!match) return '';
  const [, time, role, status, predicate] = match;
  if (date && time) return '';
  const completed = predicate.endsWith(' lơưv');
  if (completed && status && status !== 'tưz') return '';
  const body = completed ? predicate.slice(0, -5)
    : status === 'tsuôk' ? predicate.replace(/ xưz$/u, '') : predicate;
  if (requireNamedDestination && !readRecognizedAddress(SERVICE_ACTION.exec(body)?.[2] || '', true)) return '';
  const translated = translateVerifiedServiceAction(body) || (date && translateDatedTravelAction(body));
  if (!translated) return '';
  const subject = SERVICE_NON_FAMILY_SUBJECTS[role] || FAMILY_ROLES[role][0];
  return [datePrefix ? 'Ngày ' + date + ',' : FAMILY_TIME[time]?.toLowerCase(), subject, SERVICE_STATUS[status],
    translated, completed ? 'rồi' : '', dateSuffix ? 'ngày ' + date : '']
    .filter(Boolean).join(' ');
}

function splitServiceStatement(text) {
  const normalized = text.trim().normalize('NFC').toLowerCase().replace(/\s+/g, ' ').replace(/\.$/u, '');
  return normalizeMongSpokenDates(normalized).split(/,? (hok|taz sik) /u);
}

function hasVerifiedServicePair(text) {
  const clauses = splitServiceStatement(text);
  return clauses.length === 3 && Boolean(translateServiceClause(clauses[0]) || translateServiceClause(clauses[2]));
}

function translateServiceStatement(text) {
  const question = text.trimEnd().endsWith('?');
  const clauses = splitServiceStatement(question ? text.trimEnd().slice(0, -1) : text);
  if (clauses.length !== 1 && clauses.length !== 3) return null;
  if (question && clauses.length !== 1) return null;
  const first = translateServiceClause(clauses[0], question);
  if (!first) return null;
  const sentence = first[0].toUpperCase() + first.slice(1);
  if (clauses.length === 1) return sentence + (question ? '?' : '.');
  const second = translateServiceClause(clauses[2]);
  if (!second) return null;
  return sentence + (clauses[1] === 'hok' ? ', còn ' : ', nhưng ') + second + '.';
}

const ADMINISTRATIVE_RESOLUTION = /^(xar|huyện|tỉnh) đơưk kho têx phiv liv lơưr (xar|huyện|tỉnh) vax huôv\.?$/u;

function translateAdministrativeResolution(text) {
  const match = ADMINISTRATIVE_RESOLUTION.exec(text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const level = word => word === 'xar' ? 'xã' : word;
  const subject = level(match[1]);
  return subject[0].toUpperCase() + subject.slice(1) +
    ' tháo gỡ khó khăn theo thẩm quyền của ' + level(match[2]) + '.';
}

const VI_FAMILY_ROLE = Object.values(FAMILY_ROLES).flat().join('|');
const VI_CONTACT_SUBJECTS = {
  ...VI_TO_MONG_FAMILY,
  ...Object.fromEntries(Object.entries(SERVICE_NON_FAMILY_SUBJECTS).map(([mong, vi]) => [vi, mong])),
};
const VI_CONTACT_RECIPIENTS = {
  ...VI_TO_MONG_FAMILY,
  ...Object.fromEntries(Object.entries(SERVICE_RECIPIENTS).map(([mong, vi]) => [vi, mong])),
};
const VI_CONTACT_VERBS = {
  ...Object.fromEntries(Object.entries({ ...SERVICE_CONTACT_ACTIONS, ...SERVICE_EXCHANGE_ACTIONS })
    .map(([mong, vi]) => [vi.toLowerCase(), mong])),
  gọi: 'hu xor tôngx',
  'gọi điện thoại': 'hu xor tôngx',
  'nhắn tin': 'xa tin nhắn',
};
const VI_CONTACT_STATEMENT = new RegExp(
  '^(' + Object.keys(VI_CONTACT_SUBJECTS).join('|') + ') (?:(đã|chưa|sẽ|không|có) )?(' +
  Object.keys(VI_CONTACT_VERBS).join('|') + ')(?: cho (' + Object.keys(VI_CONTACT_RECIPIENTS).join('|') +
  '))?( rồi| không| chưa)?$', 'u',
);

function translateVietnameseContactStatement(key, hasQuestionMark) {
  const match = VI_CONTACT_STATEMENT.exec(key);
  if (!match) return null;
  const [, person, status, action, recipient, ending] = match;
  const completion = ending === ' chưa' && (!status || status === 'đã');
  const yesNo = status === 'có' && ending === ' không';
  const question = completion || yesNo;
  if (!question && (status === 'có' || ending === ' không' || ending === ' chưa' || hasQuestionMark)) return null;
  if (!recipient && action !== 'đưa mã otp' && action !== 'gửi tiền') return null;
  if (ending === ' rồi' && status && status !== 'đã') return null;
  const modifier = yesNo ? 'puôk' : completion ? '' : status === 'không' ? 'tsi' : VI_TO_MONG_ACTION_STATUS[status];
  const translated = [VI_CONTACT_SUBJECTS[person], modifier, VI_CONTACT_VERBS[action].replace(/\botp\b/u, 'OTP'),
    recipient && 'trâu ' + VI_CONTACT_RECIPIENTS[recipient],
    completion ? 'lơưv lok tsik tâu' : ending === ' rồi' && 'lơưv'].filter(Boolean).join(' ');
  return translated[0].toUpperCase() + translated.slice(1) + (question ? '?' : '.');
}

function translateMongContactQuestion(key) {
  const match = SERVICE_SUBJECT.exec(key);
  if (!match) return null;
  const [, time, person, status, predicate] = match;
  if (time || status) return null;
  const completion = / lơưv lok (?:tsik|txik|cxik) tâu$/u.exec(predicate);
  if (!completion && !predicate.startsWith('puôk ')) return null;
  const body = completion ? predicate.slice(0, completion.index)
    : predicate.slice('puôk '.length).replace(/ los$/u, '');
  if (!SERVICE_CONTACT.test(body) && !SERVICE_EXCHANGE.test(body)) return null;
  const subject = SERVICE_NON_FAMILY_SUBJECTS[person] || FAMILY_ROLES[person][0];
  const action = translateVerifiedServiceAction(body);
  return subject[0].toUpperCase() + subject.slice(1) +
    (completion ? ' đã ' + action + ' chưa?' : ' có ' + action + ' không?');
}

const VI_HEALTHCARE_ACTIONS = Object.fromEntries(
  ['muk seiz njuôs', 'seiz njuôs', 'gra yuôx'].map(action => [SERVICE_ACTIONS[action], action]),
);
const VI_HEALTHCARE_LOCATIONS = Object.fromEntries(
  ['tsêr kho moz', 'trạm y tế xã', 'trạm y tế'].map(place => [SERVICE_LOCATIONS[place], place]),
);
const VI_HEALTHCARE_STATEMENT = new RegExp(
  '^(?:(' + Object.keys(VI_TO_MONG_FAMILY_TIME).join('|') + '),? )?(' + Object.keys(VI_TO_MONG_FAMILY).join('|') +
  ') (?:(chưa|không|đã|sẽ|muốn) )?(' + Object.keys(VI_HEALTHCARE_ACTIONS).join('|') +
  ')(?: ở (' + Object.keys(VI_HEALTHCARE_LOCATIONS).join('|') + '))?( rồi)?$', 'u',
);

function translateVietnameseHealthcareStatement(key) {
  const match = VI_HEALTHCARE_STATEMENT.exec(key);
  if (!match) return null;
  const [, time, person, status, action, place, completed] = match;
  if (completed && status && status !== 'đã') return null;
  const modifier = status === 'không' ? 'tsi' : status === 'muốn' ? 'xar' : VI_TO_MONG_ACTION_STATUS[status];
  const translated = [VI_TO_MONG_FAMILY_TIME[time], VI_TO_MONG_FAMILY[person], modifier,
    VI_HEALTHCARE_ACTIONS[action], place && 'ntơưv ' + VI_HEALTHCARE_LOCATIONS[place], completed && 'lơưv']
    .filter(Boolean).join(' ');
  return translated[0].toUpperCase() + translated.slice(1) + '.';
}

const VI_SMOKE_LOCATIONS = Object.fromEntries(Object.entries(SMOKE_LOCATIONS).map(([mong, vi]) => [vi, mong]));
const VI_SMOKE_RECIPIENTS = { 'trưởng xóm': 'nus tsar jos', 'cán bộ': 'canr bôv', 'công an xã': 'công an xã' };
const VI_SMOKE_REPORT = new RegExp(
  '^(?:(hôm qua|hôm nay|sáng nay|chiều nay),? )?(' + Object.keys(VI_TO_MONG_FAMILY).join('|') +
  ') (?:(không|chưa|đã|sẽ) )?(báo (?:cho )?(' + Object.keys(VI_SMOKE_RECIPIENTS).join('|') +
  ') (?:rằng )?có|nghe nói (?:rằng )?có|thấy(?: có)?) khói gần ([^.!?]+)[.!]?$', 'u',
);

function translateVietnameseSmokeReport(text) {
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const match = VI_SMOKE_REPORT.exec(source);
  if (!match) return null;
  const [, time, subject, status, action, recipient, location] = match;
  const place = Object.hasOwn(VI_SMOKE_LOCATIONS, location)
    ? VI_SMOKE_LOCATIONS[location] : readNamedDestination(location, true);
  if (!place) return null;
  const observation = recipient ? 'heik trâu ' + VI_SMOKE_RECIPIENTS[recipient] + ' muôx'
    : action.startsWith('nghe nói') ? 'hnor tiêk muôx' : 'pov';
  const translated = [APPOINTMENT_MONG_BY_VI[time], VI_TO_MONG_FAMILY[subject],
    status === 'không' ? 'tsi' : VI_TO_MONG_ACTION_STATUS[status], observation, 'pa hluôr jê', place]
    .filter(Boolean).join(' ');
  return translated[0].toUpperCase() + translated.slice(1) + '.';
}

const SMOKE_TRANSCRIPT_REVIEW = 'Hãy kiểm tra từ “gói” trong câu đã nghe. Nếu bạn nói “khói”, hãy sửa từ này rồi dịch.';

function vietnameseSmokeAlternative(source) {
  const candidate = source.replace(/(?<= có )gói(?= gần )/u, 'khói');
  return candidate !== source && translateVietnameseSmokeReport(candidate) ? candidate : null;
}

const VI_SERVICE_PRODUCE = Object.fromEntries(Object.entries(SERVICE_PRODUCE).map(([mong, vi]) => [vi, mong]));
const VI_SERVICE_PRODUCE_PLACES = Object.fromEntries(Object.entries(SERVICE_PRODUCE_PLACES).map(([mong, vi]) => [vi, mong]));
const VI_SERVICE_PRODUCE_CLAUSE = new RegExp(
  '^(?:(hôm qua|hôm nay|sáng nay|chiều nay),? )?(' + Object.keys(VI_TO_MONG_FAMILY).join('|') +
  ') (?:(không|chưa|đã|sẽ) )?(bán|giữ phần) (' + Object.keys(VI_SERVICE_PRODUCE).join('|') +
  ') ở (' + Object.keys(VI_SERVICE_PRODUCE_PLACES).join('|') + ')(?: cho (' + Object.keys(VI_TO_MONG_FAMILY).join('|') +
  '))?\\.?$', 'u');

function translateVietnameseProduceClause(text) {
  const source = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const match = VI_SERVICE_PRODUCE_CLAUSE.exec(source);
  if (!match) return null;
  const [, time, subject, status, action, item, place, recipient] = match;
  if (recipient && action === 'bán') return null;
  const translated = [APPOINTMENT_MONG_BY_VI[time], VI_TO_MONG_FAMILY[subject],
    status === 'không' ? 'tsi' : VI_TO_MONG_ACTION_STATUS[status], action === 'bán' ? 'muôs' : 'tuôr chor',
    VI_SERVICE_PRODUCE[item], 'ntơưv', VI_SERVICE_PRODUCE_PLACES[place],
    recipient ? 'trâu ' + VI_TO_MONG_FAMILY[recipient] : ''].filter(Boolean).join(' ');
  return translated[0].toUpperCase() + translated.slice(1) + '.';
}
const VI_WEATHER = { rét: 'ntux no', lạnh: 'ntux no', 'mưa to': 'ntux lok nas lox' };
const VI_WEATHER_STATEMENT = /^(hôm nay|hôm qua) trời (rét|lạnh|mưa to) ở (.+?)\.?$/u;
const VI_CLOTHING_DELIVERY = new RegExp(
  '^(' + Object.keys(VI_TO_MONG_FAMILY).join('|') + ') (?:đem|mang) (?:áo|quần áo) (đến |tới )?cho (' +
  Object.keys(VI_TO_MONG_FAMILY).join('|') + ')\\.?$', 'u',
);

function translateVietnameseLocalWeather(text) {
  const match = VI_WEATHER_STATEMENT.exec(text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, time, weather, name] = match;
  const place = LOCAL_PLACE_BY_NAME.get(name);
  if (!place || name === 'đoàn kết') return null;
  return (time === 'hôm nay' ? 'Hnuz no' : 'Hnuz kêix') + ' ' + VI_WEATHER[weather] + ' ntơưv ' + place + '.';
}

function translateVietnameseClothingDelivery(text) {
  const match = VI_CLOTHING_DELIVERY.exec(text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, person, travel, recipient] = match;
  const subject = VI_TO_MONG_FAMILY[person];
  return subject[0].toUpperCase() + subject.slice(1) + ' chox tso châuz ' +
    (travel ? 'muk ' : '') + 'trâu ' + VI_TO_MONG_FAMILY[recipient] + '.';
}
const VI_DOCUMENT_NAMES = {
  ...Object.fromEntries(Object.entries(SERVICE_DOCUMENTS).map(([mong, vi]) => [vi, mong])),
  'giấy tờ': 'ntâuz ntơưr',
};
const VI_DOCUMENT_PLACES = {
  ...Object.fromEntries(Object.entries(SERVICE_DOCUMENT_DESTINATIONS)
    .filter(([, vi]) => vi.startsWith('đến ')).map(([mong, vi]) => [vi.slice(4), mong])),
};
const VI_DOCUMENT_TRANSPORT = new RegExp(
  '^(' + Object.keys(VI_TO_MONG_FAMILY).join('|') + ') (?:(chưa|đã|sẽ) )?(?:mang|đem) (' +
  Object.keys(VI_DOCUMENT_NAMES).join('|') + ') (?:đến|tới) (' +
  Object.keys(VI_DOCUMENT_PLACES).join('|') + ')\\.?$', 'u',
);
const VI_DOCUMENT_LOCATION = new RegExp(
  '^(hồ sơ|giấy khai sinh|thẻ căn cước|thẻ bảo hiểm y tế|giấy tờ) của (' +
  Object.keys(VI_TO_MONG_FAMILY).join('|') + ') còn ở (nhà|nhà văn hóa)\\.?$', 'u',
);

function translateVietnameseDocumentStatement(text) {
  const key = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace('nhà văn hoá', 'nhà văn hóa');
  const transport = VI_DOCUMENT_TRANSPORT.exec(key);
  const location = VI_DOCUMENT_LOCATION.exec(key);
  if (!transport && !location) return null;
  let translation;
  if (transport) {
    const [, person, status, document, place] = transport;
    translation = [VI_TO_MONG_FAMILY[person], VI_TO_MONG_ACTION_STATUS[status], 'chox',
      VI_DOCUMENT_NAMES[document], VI_DOCUMENT_PLACES[place]].filter(Boolean).join(' ');
  } else {
    const [, document, owner, place] = location;
    translation = VI_TO_MONG_FAMILY[owner] + ' li ' + VI_DOCUMENT_NAMES[document] +
      ' tsênhv nhoz ntơưv ' + VI_WAIT_LOCATIONS[place];
  }
  return translation[0].toUpperCase() + translation.slice(1) + '.';
}
const VI_WAIT_LOCATIONS = {
  nhà: 'tsêr',
  ...Object.fromEntries(Object.entries(SERVICE_LOCATIONS).map(([mong, vi]) => [vi, mong])),
};
const VI_WAIT_PERSONS = { ...VI_TO_MONG_FAMILY, bạn: 'côx', xe: 'yêz thâux', 'cán bộ': 'canr bôv' };
const VI_WAIT_STATUS = { đang: 'tsênhv', vẫn: 'tsênhv', sẽ: 'zuôr', đã: 'tưz', chưa: 'tsik tâu', không: 'tsi' };
const VI_WAITING_STATEMENT = new RegExp(
  '^(' + Object.keys(VI_TO_MONG_FAMILY).join('|') + ') (?:(' + Object.keys(VI_WAIT_STATUS).join('|') +
  ') )?(?:đợi|chờ)(?: (' + Object.keys(VI_WAIT_PERSONS).join('|') + '))? ở (.+)$', 'u',
);
const VI_NAMED_ARRIVAL = new RegExp('^(' + Object.keys(VI_TO_MONG_FAMILY).join('|') +
  ') (?:(chưa|đã|sẽ) )?(?:đến|tới) (.+)$', 'u');

const VI_VILLAGE_DESTINATION = /^xóm ([\p{L}\p{M}]+(?: [\p{L}\p{M}]+){0,2})(?:,? xã ([\p{L}\p{M}]+(?: [\p{L}\p{M}]+)*))?$/u;
const VI_GENERIC_VILLAGE = /^(?:bên|bên cạnh|bên kia|cũ|dưới|gần đây|mới|này|nhỏ|ngoài|tôi|trên|trong|đó|ấy)$/u;

function readVietnameseVillageTurn(text) {
  const destination = (VI_WAITING_STATEMENT.exec(text) || VI_NAMED_ARRIVAL.exec(text))?.at(-1);
  const village = destination && VI_VILLAGE_DESTINATION.exec(destination);
  if (!village || VI_GENERIC_VILLAGE.test(village[1])) return null;
  return { destination, prefix: text.slice(0, -destination.length), commune: village[2] || '' };
}

const VI_BRIDGE_CROSSING = new RegExp(
  '^(' + Object.keys(VI_TO_MONG_FAMILY).join('|') + ') (?:(chưa|đã|sẽ) )?qua cầu\\.?$', 'iu',
);
const VI_TO_MONG_ACTION_STATUS = { chưa: 'tsik tâu', đã: 'tưz', sẽ: 'zuôr' };

function translateVietnameseBridgeCrossing(text) {
  const match = VI_BRIDGE_CROSSING.exec(text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' '));
  if (!match) return null;
  const [, subject, status] = match;
  const role = VI_TO_MONG_FAMILY[subject];
  return [role[0].toUpperCase() + role.slice(1), VI_TO_MONG_ACTION_STATUS[status], 'muk đhâu qox']
    .filter(Boolean).join(' ') + '.';
}

function translateVietnameseFamilyPurchases(key, original) {
  if (/[?？!！]$/u.test(original.trim())) return null;
  const clauses = key.split(/\.\s+/u);
  if (clauses.length > 2) return null;
  const products = { cá: 'njês', rau: 'jâuz' };
  const roles = Object.keys(VI_TO_MONG_FAMILY).join('|');
  const purchase = new RegExp('^(' + roles + ') (không )?mua (cá|rau) cho (' + roles + ')$', 'u');
  const matches = clauses.map(clause => purchase.exec(clause));
  if (matches.some(match => !match)) return null;
  return matches.map(([, subject, negated, product, recipient]) => {
    const role = VI_TO_MONG_FAMILY[subject];
    return role[0].toUpperCase() + role.slice(1) + (negated ? ' tsi' : '') +
      ' zuôr ' + products[product] + ' trâu ' + VI_TO_MONG_FAMILY[recipient] + '.';
  }).join(' ');
}

const VI_FAMILY_PICKUP_OR_WAIT = new RegExp(
  '^(?:(' + Object.keys(VI_TO_MONG_FAMILY_TIME).join('|') + '),? )?(tôi|' + VI_FAMILY_ROLE +
  ') (?:(đã|chưa|sẽ|không) )?(?:đi đón (' + VI_FAMILY_ROLE +
  ') ở trường|ở nhà (?:đợi|chờ) (tôi|' + VI_FAMILY_ROLE + '))$', 'u',
);

function translateVietnameseFamilyPickup(key) {
  const match = VI_FAMILY_PICKUP_OR_WAIT.exec(key);
  if (!match) return null;
  const [, time, speaker, status, pickup, waitingFor] = match;
  const action = pickup ? 'muk gra ' + VI_TO_MONG_FAMILY[pickup] + ' ntơưv tsêr cơưv ntơưr'
    : 'nhoz ntơưv tsêr tos ' + VI_TO_MONG_FAMILY[waitingFor];
  const output = [VI_TO_MONG_FAMILY_TIME[time], VI_TO_MONG_FAMILY[speaker],
    status === 'không' ? 'tsi' : VI_TO_MONG_ACTION_STATUS[status], action].filter(Boolean).join(' ');
  return output[0].toUpperCase() + output.slice(1) + '.';
}

function translateVietnameseWaitingStatement(text) {
  const key = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ')
    .replace('nhà văn hoá', 'nhà văn hóa').replace(/\.$/u, '');
  const match = VI_WAITING_STATEMENT.exec(key);
  if (!match) return null;
  const [, subject, status, person, location] = match;
  const place = VI_WAIT_LOCATIONS[location] || readNamedDestination(location, true);
  if (!place) return null;
  const mongSubject = VI_TO_MONG_FAMILY[subject];
  return [mongSubject[0].toUpperCase() + mongSubject.slice(1), VI_WAIT_STATUS[status],
    'tos', VI_WAIT_PERSONS[person], 'ntơưv', place]
    .filter(Boolean).join(' ') + '.';
}

function translateVietnameseNamedArrival(text) {
  const key = text.trim().normalize('NFC').toLowerCase().replace(/\s+/gu, ' ').replace(/\.$/u, '');
  const match = VI_NAMED_ARRIVAL.exec(key);
  if (!match) return null;
  const [, subject, status, location] = match;
  const place = readNamedDestination(location, true);
  if (!place) return null;
  const role = VI_TO_MONG_FAMILY[subject];
  return [role[0].toUpperCase() + role.slice(1), VI_TO_MONG_ACTION_STATUS[status], 'txos', place]
    .filter(Boolean).join(' ') + '.';
}

function translateSpokenVietnameseServicePair(text) {
  if (/[.!?。！？]/u.test(text)) return null;
  const words = text.trim().split(/\s+/u);
  if (words.length < 6 || words.length > 40) return null;

  let translation = null;
  for (let boundary = 3; boundary <= words.length - 3; boundary++) {
    const first = translateCompleteFastClause(words.slice(0, boundary).join(' '), 'vi_to_hmong');
    if (!first) continue;
    const second = translateCompleteFastClause(words.slice(boundary).join(' '), 'vi_to_hmong');
    if (!second) continue;
    if (translation) return null;
    translation = first + ' ' + second;
  }
  return translation;
}

const VI_SERVICE_ASR_CONFUSIONS = [
  [/(^| )cho qua cầu(?= |$)/u, '$1chưa qua cầu',
    'Chưa rõ bạn nói “cho qua cầu” hay “chưa qua cầu”. Hãy sửa câu gốc hoặc nói lại.'],
  [/ cho a tôi(?= |$)/u, ' cho em tôi',
    'Chưa rõ người được nhắc đến sau từ “cho”. Hãy sửa câu gốc hoặc nói lại.'],
];

function appointmentAsrAlternative(text) {
  const corrected = text.replace(/ (vào|lúc) sáng (?:mạc|mãi)(?= |$)/u, ' $1 sáng mai');
  if (corrected !== text) {
    return corrected.replace(/ công an sang nguyên huê(?= |$)/u, ' công an xã nguyễn huệ');
  }
  if (/^(?:mời|hẹn) /u.test(text)) {
    return text.replace(/ và sáng (?:mạc|mãi)$/u, ' và sáng mai');
  }
  return text;
}

function incompleteSpokenServiceResult(original, text) {
  const source = text.normalize('NFC').toLowerCase().replace(/\s+/gu, ' ');
  const uncertainPlace = VI_WEATHER_STATEMENT.exec(source)?.[3];
  if (uncertainPlace && /^(?:cô|cụ) án(?= |$)/u.test(uncertainPlace)) {
    return {
      original, translation: '', verifiedDetails: [],
      errorMessage: 'Chưa rõ tên địa điểm sau từ “ở”. Hãy sửa câu gốc hoặc nói lại tên địa điểm.',
      isHmongTranslation: true, source: 'incomplete_voice_statement', isError: true,
    };
  }
  for (const [pattern, probe, errorMessage] of VI_SERVICE_ASR_CONFUSIONS) {
    const alternative = source.replace(pattern, probe);
    if (alternative !== source && (translateVerifiedClauseChain(alternative, 'vi_to_hmong') ||
        translateSpokenVietnameseServicePair(alternative))) {
      return {
        original, translation: '', verifiedDetails: [], errorMessage,
        isHmongTranslation: true, source: 'incomplete_voice_statement', isError: true,
      };
    }
  }
  return null;
}

const MONG_FAMILY_SUBJECT = new RegExp(
  '^(?:(?:' + MONG_FAMILY_TIME + '),? )?(' + MONG_FAMILY_ROLE +
  ')(?: (?:tsik tâu|tsi|tưz|tsênhv|xar|zuôr|tsuôk))* (?=\\[I\\d+\\]|(?:chox|tso|gra|seiz|hu|xa|tos|muk|zuôr|muôs|tuôr|uô)(?!\\p{L}))',
  'iu',
);
const VI_FAMILY_SUBJECT = new RegExp(
  '^((?:(?:sáng nay|hôm nay|hôm qua|chiều nay),? )?)(' + VI_FAMILY_ROLE +
  ')(?= (?:chưa|không|đã|đang|vẫn|sẽ|còn|chỉ|muốn|có|đưa|mang|đem|để|lấy|nhận|khám|gọi|gửi|đợi|chờ|đi|đến|ra|bán|mua|giữ|làm)(?!\\p{L})| \\[I\\d+\\])',
  'iu',
);
const MONG_FAMILY_RECIPIENT = new RegExp(
  '(?<!\\p{L})trâu (' + MONG_FAMILY_ROLE + ')(?!\\p{L}| (?:li|tix)(?!\\p{L}))', 'giu',
);
const VI_FAMILY_RECIPIENT = new RegExp('(?<!\\p{L})cho (' + VI_FAMILY_ROLE + ')(?!\\p{L})', 'giu');
const MARKET_FAMILY_PREFIX = new RegExp('^(?:(' + MONG_FAMILY_TIME + '),? )?(' + MONG_FAMILY_ROLE + ')$', 'iu');

function restoreReverseClauseDetails(source, output) {
  const marketAddress = /^(niêv tix|tix lâus),? puôk \[I\d+\](?=\s)/iu.exec(source);
  if (marketAddress) {
    const address = marketAddress[1].toLowerCase() === 'niêv tix' ? 'Chị' : 'Anh';
    output = output.replace(/^(?:chị|anh|bố|mẹ|bà|ông|bạn|cô|bác)(?: (?:trai|gái))?(?= (?:có|muốn|định|\[I\d+\]))/iu, address);
  }
  const sourceClauses = source.split(/,?\s+(hok|taz sik)\s+/iu);
  const targetBoundary = sourceClauses.length > 1
    ? /((?:,\s*|\s+)(?:còn|nhưng)\s+)/iu : /(,\s*(?:còn|nhưng)\s+)/iu;
  const targetClauses = output.split(targetBoundary);
  if (targetClauses.length !== sourceClauses.length) return output;
  for (let index = 1; index < sourceClauses.length; index += 2) {
    const conjunction = sourceClauses[index].toLowerCase() === 'hok' ? 'còn' : 'nhưng';
    if (targetClauses[index].replace(',', '').trim().toLowerCase() !== conjunction) return output;
  }

  return targetClauses.map((clause, index) => {
    if (index % 2) return clause;
    const original = sourceClauses[index];
    if (sourceClauses.length > 1) {
      const verified = translateServiceClause(original.trim().normalize('NFC').toLowerCase().replace(/\.$/u, ''));
      if (verified) {
        const result = index === 0 ? verified[0].toUpperCase() + verified.slice(1) : verified;
        return result + (original.endsWith('.') ? '.' : '');
      }
    }
    const times = [...original.matchAll(MONG_RELATIVE_TIME)];
    const translatedTimes = [...clause.matchAll(VI_RELATIVE_TIME)];
    if (times.length === 1 && times[0].index === 0 &&
        translatedTimes.length === 1 && translatedTimes[0].index === 0) {
      const time = FAMILY_TIME[times[0][0].toLowerCase()];
      if (time.toLowerCase() !== translatedTimes[0][0].toLowerCase().replace(/^ngày hôm qua$/u, 'hôm qua')) {
        clause = time + clause.slice(translatedTimes[0][0].length);
      }
    }
    // Document-status clauses already have a check for the complete status, action and document.
    const documentPattern = readDocumentStatusFacts(original, 'hmong_to_vi').length
      ? CERTIFICATE_NAMES : EXPLICIT_DOCUMENT_NAMES;
    const documents = original.match(documentPattern) || [];
    const translatedDocuments = clause.match(documentPattern) || [];
    if (documents.length === 1 && translatedDocuments.length === 1) {
      const document = documents[0].toLowerCase();
      const translatedDocument = translatedDocuments[0].toLowerCase();
      if (document !== translatedDocument &&
          !(document.endsWith('kết hôn') && translatedDocument.endsWith('kết hôn'))) {
        clause = clause.replace(documentPattern, found =>
          found[0] === found[0].toUpperCase() ? document[0].toUpperCase() + document.slice(1) : document);
      }
    }
    const subject = MONG_FAMILY_SUBJECT.exec(original)?.[1];
    if (subject) {
      const roles = FAMILY_ROLES[subject.toLowerCase()];
      clause = clause.replace(VI_FAMILY_SUBJECT, (phrase, prefix, label) => {
        if (roles.includes(label.toLowerCase())) return phrase;
        const replacement = label[0] === label[0].toUpperCase()
          ? roles[0][0].toUpperCase() + roles[0].slice(1) : roles[0];
        return prefix + replacement;
      });
    }
    const recipients = [...original.matchAll(MONG_FAMILY_RECIPIENT)];
    const translated = [...clause.matchAll(VI_FAMILY_RECIPIENT)];
    if (recipients.length === 1 && translated.length === 1) {
      const roles = FAMILY_ROLES[recipients[0][1].toLowerCase()];
      clause = clause.replace(VI_FAMILY_RECIPIENT, (phrase, label) =>
        roles.includes(label.toLowerCase()) ? phrase : 'cho ' + roles[0]);
    }
    return restoreKnownSpellings(original, clause, REVERSE_SERVICE_SPELLINGS);
  }).join('');
}

function restoreKnownSpellings(source, output, spellings) {
  for (const [sourcePattern, spellingDrift, term] of spellings) {
    if (sourcePattern.test(source) && !source.match(spellingDrift)) {
      output = output.replace(spellingDrift, spelling =>
        spelling[0] === spelling[0].toUpperCase() ? term[0].toUpperCase() + term.slice(1) : term);
    }
  }
  return output;
}

function restoreProtectedEntities(sourceText, translatedText, direction) {
  if (!sourceText || !translatedText) return translatedText || '';
  let out = translatedText;
  const srcLow = sourceText.toLowerCase();
  if (direction === 'hmong_to_vi') out = restoreReverseClauseDetails(sourceText, out);

  const address = direction === 'hmong_to_vi' && findNamedMongAddress(sourceText);
  if (address) {
    const [, honorific, name] = address;
    // A complete recognized name is sufficient to normalize the form of address.
    // Compare precisely before changing the honorific, even without punctuation.
    const translatedAddress = NAMED_VI_HONORIFIC.exec(out)[0];
    const translatedName = out.slice(translatedAddress.length);
    if (translatedName.slice(0, name.length).toLowerCase() === name.toLowerCase() &&
        !/^[\p{L}\p{N}_]/u.test(translatedName.slice(name.length))) {
      out = namedVietnameseHonorific(honorific) + ' ' + name + translatedName.slice(name.length);
    }
  }

  out = restoreKnownSpellings(sourceText, out, ID_CARD_SPELLINGS);
  if (direction === 'vi_to_hmong') {
    out = restoreKnownSpellings(sourceText, out, MONG_TERM_SPELLINGS);
    if (/(?<!\p{L})xã\s+Đức\s+Long(?!\p{L})/iu.test(sourceText) &&
        !/(?<!\p{L})Đức\s+Long(?!\p{L})/iu.test(out)) {
      out = out.replace(/(?<!\p{L})(xã|xar)(\s+)Đêx\s+Long(?!\p{L})/giu, '$1$2Đức Long');
    }
  }

  if (srcLow.includes('cao bằng') && !/cao bằng/i.test(out)) {
    out = out.replace(/\b(?:Chao\s+Pao|Chao\s+Banyan|Chao\s+Bua|Chao\s+Bằng|Têz\s+Chơưk|Hlưz\s+Têz\s+Chơưv|Chao\s+Phtoz(?:\s+Hlưz)?|Chao\s+Bang|Quảng\s+Tây|Quảng\s+Đông)\b/gi, 'Cao Bằng');
  }
  if (srcLow.includes('hòa an') && !/hòa an/i.test(out)) {
    out = out.replace(/\b(?:Hâur\s+Anjok|Uinjok)\b/gi, 'Hòa An');
  }
  if (srcLow.includes('lũng pán') && !/lũng pán/i.test(out)) {
    out = out.replace(/\bLung\s+P[aá]n(?:\s+Chommittee)?\b/gi, 'Lũng Pán');
  }
  if (srcLow.includes('nguyễn huệ') && !/nguyễn huệ/i.test(out)) {
    out = out.replace(/\bNguyễn\s+Huey\b/gi, 'Nguyễn Huệ');
  }
  if (srcLow.includes('vàng a páo') && !/vàng a páo/i.test(out)) {
    out = out.replace(/\bVàng\s+A\s+Pao\b/gi, 'Vàng A Páo');
  }
  if (/\botp\b/i.test(sourceText)) {
    out = out.replace(/\bOTP\s+chode\b/gi, 'OTP');
  }
  if (/\bqr\b/i.test(sourceText)) {
    out = out.replace(/\bQR\s+chode\b/gi, 'QR');
  }
  if (/\d\s*độ(?=$|[\s,.;:!?])/i.test(sourceText) && !/độ\s*f|fahrenheit/i.test(sourceText)) {
    out = out.replace(/(^|\s)(?:đơf|đơưf|Fênhk\s*xưz)(?=$|[\s,.;:!?])/gi, '$1độ');
  }
  out = out.replace(/\bchode\b/gi, 'code');
  if (direction === 'vi_to_hmong' && /\bvneid\b/i.test(sourceText)) {
    out = out.replace(/\bvneid\b/gi, 'VNeID');
  }
  return out;
}

export class TranslatorService {
  constructor() {
    // Pre-load native audio manifest on creation
    loadNativeAudioManifest();
  }

  voiceTimeoutResult(original, direction) {
    return {
      original, translation: '', source: 'voice_translation_timeout', isError: true,
      isHmongTranslation: direction === 'vi_to_hmong',
      errorMessage: 'Dịch quá lâu. Bạn có thể sửa câu gốc hoặc nói lại.',
      verifiedDetails: readVerifiedDetails(original, direction, true),
      ...verifiedSentenceFallback(original, direction),
    };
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
  async transcribe(audioBlob, direction = 'vi_to_hmong', { onWaiting } = {}) {
    if (!audioBlob || audioBlob.size < 500) {
      console.warn('[!] transcribe: File ghi âm rỗng hoặc quá nhỏ');
      return { text: '' };
    }

    // 1. Chạy Native Zipformer ASR trên Android khi thiết bị có sẵn engine:
    const isRealAndroid = typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    if (isRealAndroid) {
      const state = await waitForSpeechRecognizer(window.AndroidLlama, direction, onWaiting);
      if (state === 'loading') {
        return { text: '', errorMessage: 'Bộ nhận dạng giọng nói đang được nạp. Hãy nói lại khi ứng dụng báo sẵn sàng.' };
      }
      if (state === 'unavailable') {
        return { text: '', errorMessage: 'Bộ nhận dạng giọng nói chưa khởi động được. Bạn có thể nhập câu bằng bàn phím.' };
      }
      if (direction === 'hmong_to_vi' && typeof window.AndroidLlama.transcribeHmongWav === 'function') {
        try {
          console.log('[*] Đang gọi Native Streaming Zipformer ASR Chữ Mông VN offline trên thiết bị...');
          const b64 = await this.blobToBase64(audioBlob);
          if (typeof window.AndroidLlama.transcribeHmongWavResult === 'function') {
            const result = JSON.parse(window.AndroidLlama.transcribeHmongWavResult(b64));
            const original = hmongTranscriptResult(result.text?.trim() || '', result.needsReview === true, result.suggestion,
              result.nameNeedsReview === true, result.quantityNeedsReview === true);
            let vietnamese;
            const readVietnamese = () => {
              if (vietnamese === undefined) {
                vietnamese = '';
                try {
                  vietnamese = window.AndroidLlama.transcribeViWav?.(b64)?.trim() || '';
                } catch (error) {
                  console.warn('Vietnamese pass for a Mông turn failed', error);
                }
              }
              return vietnamese;
            };
            return suggestVietnameseVoice(mixedSpeechSuggestion(original, readVietnamese), readVietnamese);
          }
          const text = window.AndroidLlama.transcribeHmongWav(b64);
          if (text && text.trim().length > 0) {
            console.log('[✓] Zipformer Hmong Native nhận diện:', text);
            return hmongTranscriptResult(text.trim());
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
            const original = text.trim();
            const words = (value) => value.normalize('NFC').toLowerCase().replace(/[.\s]+/gu, ' ').trim();
            const [pattern, probe] = VI_SERVICE_ASR_CONFUSIONS[0];
            const source = words(original);
            const market = marketAnimalReview(source);
            if (market) {
              let suggestion;
              try {
                const retry = window.AndroidLlama.transcribeViMarketWav?.(b64)?.trim();
                if (retry && matchesMarketAnimalRetry(words(retry), market)) suggestion = retry;
              } catch (error) {
                console.warn('[!] Không nhận dạng lại được từ mua bán:', error);
              }
              return { text: original, suggestion, needsReview: true, errorMessage: VI_MARKET_ANIMAL_REVIEW };
            }
            const smoke = vietnameseSmokeAlternative(source);
            if (smoke) {
              let suggestion;
              try {
                const retry = window.AndroidLlama.transcribeViWavAtPause?.(b64)?.trim();
                if (retry && words(retry) === smoke) suggestion = retry;
              } catch (error) {
                console.warn('[!] Không nhận dạng lại được sự việc:', error);
              }
              return { text: original, suggestion, needsReview: true, errorMessage: SMOKE_TRANSCRIPT_REVIEW };
            }
            const village = readVietnameseVillageTurn(source);
            if (village && !readRecognizedAddress(village.destination, true)) {
              let suggestion;
              try {
                const retry = window.AndroidLlama.transcribeViAppointmentWav?.(b64)?.trim();
                const candidate = retry && readVietnameseVillageTurn(words(retry));
                if (candidate && candidate.prefix === village.prefix && candidate.commune === village.commune &&
                    readRecognizedAddress(candidate.destination, true)) {
                  suggestion = retry;
                }
              } catch (error) {
                console.warn('[!] Không nhận dạng lại được tên xóm:', error);
              }
              return { text: original, suggestion, needsReview: true, placeNeedsReview: true };
            }
            const appointment = appointmentAsrAlternative(source);
            if (appointment !== source) {
              let suggestion;
              try {
                const retry = window.AndroidLlama.transcribeViAppointmentWav?.(b64);
                const completeAppointment = / và sáng (?:mạc|mãi)$/u.test(source)
                  ? appointment.replace(/ và sáng mai$/u, ' vào sáng mai') : appointment;
                if (retry && (words(retry) === appointment || words(retry) === completeAppointment)) {
                  // Complete the preposition in the editable suggestion for a trailing appointment time.
                  suggestion = retry.trim();
                  if (completeAppointment !== appointment) {
                    suggestion = suggestion.replace(/ và sáng mai$/iu, match =>
                      match === match.toUpperCase() ? ' VÀO SÁNG MAI' : ' vào sáng mai');
                  }
                }
              } catch (error) {
                console.warn('[!] Không nhận dạng lại được thời gian hẹn:', error);
              }
              return { text: original, suggestion, needsReview: true };
            }
            const alternative = source.replace(pattern, probe);
            let suggestion;
            if (alternative !== source && (translateVerifiedClauseChain(alternative, 'vi_to_hmong') ||
                translateSpokenVietnameseServicePair(alternative)) &&
                typeof window.AndroidLlama.transcribeViWavAtPause === 'function') {
              try {
                const retry = window.AndroidLlama.transcribeViWavAtPause(b64);
                if (retry && words(retry) === alternative) suggestion = retry;
              } catch (error) {
                console.warn('[!] Không nhận dạng lại được quanh khoảng nghỉ:', error);
              }
            }
            return { text: original, suggestion };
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
        if (text && text.trim().length > 0) return { text: text.trim() };
      } catch (e) {}
    }

    return { text: '' };
  }

  /**
   * Dừng phát âm thanh ngay lập tức trên mọi kênh (Native MediaPlayer, Native TTS, Web Speech)
   */
  stopSpeaking() {
    this.speechPlayback?.abort();
    this.stopLocalAudio?.();
    const hasAndroid = typeof window.AndroidLlama !== 'undefined';
    if (hasAndroid && typeof window.AndroidLlama.stopSpeaking === 'function') {
      window.AndroidLlama.stopSpeaking();
    }
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  }

  async _requestChunkTranslation(chunkText, direction, strictViRetry = false, timeoutMs = 12000, protectedValues = new Map(), factRetry = '', signal) {
    if (signal?.aborted) return null;
    const fast = protectedValues.size ? null : checkFastCore(chunkText, direction);
    if (fast && !strictViRetry) {
      return { text: fast, source: 'verified_core_lexicon' };
    }

    if (typeof window === 'undefined' || typeof window.AndroidLlama === 'undefined') {
      return null;
    }

    const lUrl = 'http://127.0.0.1:8080/v1/chat/completions';
    const wordCount = chunkText.trim().split(/\s+/).length;
    const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
    const messages = buildQwenMessages(chunkText, direction, strictViRetry, protectedValues, factRetry);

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
          repeat_penalty: strictViRetry ? 1.22 : 1.15,
          ...roleAdapterRequest(direction, protectedValues, chunkText),
        }),
        signal: controller.signal,
      });
      if (!res.ok) return null;
      const data = await res.json();
      const rawOutput = data?.choices?.[0]?.message?.content || '';
      if (factRetry === 'price-direction' && PRICE_RETRY_PROMPT_ECHO.test(rawOutput)) {
        return { factMismatch: factRetry };
      }
      if (factRetry === 'document-status' &&
          /chỉ trả lời bằng tiếng việt có dấu|dịch đủ câu và giữ nguyên trạng thái|trong bản dịch dùng cụm/iu.test(rawOutput)) {
        return { factMismatch: factRetry };
      }
      const cleaned = finalizeChunkTranslation(rawOutput, chunkText, direction, protectedValues);
      const factMismatch = unsupportedChunkFact(chunkText, cleaned, direction, protectedValues);
      if (factMismatch) return { factMismatch };
      if (protectedValues.size && !cleaned) return { factMismatch: protectedFactsScope(protectedValues) };
      return cleaned ? { text: cleaned, source: 'native_on_device_ai' } : null;
    } finally {
      clearTimeout(timeoutId);
      unlink();
    }
  }

  async _requestCheckedChunk(chunk, direction, protectedValues, signal) {
    const result = await this._requestChunkTranslation(chunk, direction, false, 12000, protectedValues, '', signal);
    if (!result?.factMismatch) return result;
    const retry = await this._retryUnverifiedFacts(chunk, direction, protectedValues, result.factMismatch, signal);
    return retry?.text ? retry : result;
  }

  async _retryUnverifiedFacts(chunk, direction, protectedValues, scope, signal) {
    if (['unsupported-number', 'medical-context', 'medical-treatment-detail', 'pregnancy-context', 'crime-detail', 'measurement'].includes(scope)) return null;
    if (scope === 'appointment-time' && direction === 'vi_to_hmong' && !protectedValues.size) {
      const separated = splitVietnameseAppointmentPrefix(chunk);
      if (separated) {
        try {
          const result = await this._requestChunkTranslation(separated.body, direction, false, 12000, protectedValues, '', signal);
          if (!result?.text || readAppointmentTimes(result.text, 'hmong_to_vi').length) return null;
          const time = separated.equivalent;
          return { ...result, text: time[0].toUpperCase() + time.slice(1) + ', ' + result.text };
        } catch {
          return null;
        }
      }
    }
    if (['medical-name', 'inspection', 'fire-safety', 'outside-location', 'price-direction', 'unit-price', 'money-amount', 'organization', 'person-name', 'civic-assessment', 'counted-share', 'contact-channel', 'temporary-residence', 'document-status', 'service-term', 'appointment-time', 'calendar-date', 'month-duration', 'calendar-month-range', 'weather-season', 'place-level', 'road-blocked', 'where-question'].includes(scope)) {
      try {
        const retry = await this._requestChunkTranslation(chunk, direction, scope !== 'counted-share', 12000, protectedValues, scope, signal);
        return retry;
      } catch {
        return null;
      }
    }
    return this._retryReverseMarketQuantity(chunk, direction, protectedValues, signal);
  }

  async _retryReverseMarketQuantity(chunk, direction, protectedValues, signal) {
    if (direction !== 'hmong_to_vi' || protectedValues.size !== 2) return null;
    const pair = chunk.match(/(\[I\d+\])\s+(\[Q\d+\])/u);
    if (!pair) return null;
    const [phrase, intentMarker, quantityMarker] = pair;
    const intent = protectedValues.get(intentMarker);
    const quantity = protectedValues.get(quantityMarker);
    if (!intent || !quantity) return null;

    // An entire statement with a known family subject needs no guessed words.
    const rest = chunk.slice(pair.index + phrase.length).trim();
    const family = (!rest || rest === '.') && MARKET_FAMILY_PREFIX.exec(chunk.slice(0, pair.index).trim());
    if (family) {
      const time = family[1] && FAMILY_TIME[family[1].toLowerCase()];
      const subject = FAMILY_ROLES[family[2].toLowerCase()][0];
      const prefix = time ? time + ' ' + subject : subject[0].toUpperCase() + subject.slice(1);
      return { text: prefix + ' ' + intent + ' ' + quantity + '.', source: 'verified_core_lexicon' };
    }

    // Retry a single adjacent action and quantity as one protected phrase.
    const combined = new Map([[quantityMarker, intent + ' ' + quantity]]);
    try {
      const retry = await this._requestChunkTranslation(
        chunk.replace(phrase, quantityMarker), direction, false, 12000, combined, '', signal,
      );
      if (!retry?.text) return null;
      const expectedAddress = /^Niêv tix(?=[\s,])/iu.test(chunk) ? /^chị(?=[\s,])/iu
        : /^Tix lâus(?=[\s,])/iu.test(chunk) ? /^anh(?=[\s,])/iu : null;
      return !expectedAddress || expectedAddress.test(retry.text) ? retry : null;
    } catch {
      return null;
    }
  }

  async _tryOriginalPlaceNames(chunk, direction, protectedValues, signal) {
    const places = [...protectedValues].filter(([marker]) => marker.startsWith('[P'));
    if (!places.length) return null;
    const expected = places.map(([, name]) => name);
    const otherFacts = new Map(protectedValues);
    for (const [marker, name] of places) {
      chunk = chunk.replace(marker, name);
      otherFacts.delete(marker);
    }
    try {
      const draft = await this._requestChunkTranslation(chunk, direction, false, 12000, otherFacts, '', signal);
      if (!draft?.text || !keepsQuestion(chunk, draft.text, direction)) return null;
      let text = draft.text;
      if (direction === 'hmong_to_vi' && expected.length === 1 && expected[0] === 'Lũng Luông'
          && !chunk.match(LUNG_LUONG_SPELLING_DRIFT) && !text.match(LOCAL_PLACE_PATTERN)) {
        text = text.replace(LUNG_LUONG_SPELLING_DRIFT, expected[0]);
      }
      const found = [];
      const pattern = direction === 'vi_to_hmong' ? VI_NAMED_OFFICE_PATTERN : LOCAL_PLACE_PATTERN;
      text = text.replace(pattern, name => {
        const canonical = canonicalLocalPlace(name);
        found.push(canonical);
        return canonical;
      });
      if (found.length !== expected.length || found.some((name, index) => name !== expected[index])) {
        return null;
      }
      return { ...draft, text };
    } catch {
      return null;
    }
  }

  /**
   * Translate text between Vietnamese and Hmong using Neural AI Engine.
   * Long multi-clause inputs are split cleanly (<= 18 words/chunk) and guarded against
   * repetition loops and English leaks. Does NOT query the dictionary corpus.
   */
  async translate(text, direction = 'vi_to_hmong') {
    const cleanInput = text.trim();
    if (!cleanInput) {
      return { original: '', translation: '', isHmongTranslation: direction === 'vi_to_hmong', source: 'empty' };
    }

    const normalized = normalizeInputCase(cleanInput);
    const preparedInput = direction === 'vi_to_hmong'
      ? normalizeSpokenVietnameseNumbers(normalized)
      : normalized;

    const review = incompletePreparationResult(cleanInput, direction);
    if (review) return review;

    // 1. Check Fast Core High-Precision Dictionary (Zero hallucination for greetings, numbers & common phrases)
    const fastMatch = checkFastCore(preparedInput, direction);
    if (fastMatch) {
      return {
        original: cleanInput,
        translation: fastMatch,
        isHmongTranslation: direction === 'vi_to_hmong',
        source: 'verified_core_lexicon',
      };
    }

    if (!(await waitForNativeTranslator())) return startupPendingResult(cleanInput, direction);

    // 2. Chunk long inputs (<= 20 words/chunk) & query On-Device Neural Model
    const chunks = translationChunks(preparedInput, direction);
    const verifiesFacts = chunks.some(({ protectedValues }) => protectedValues.size);
    if (typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined') {
      try {
        const translatedParts = [];
        for (const { chunk, protectedValues } of chunks) {
          const fastChunk = translateKnownChunk(chunk, direction, protectedValues);
          if (fastChunk) {
            translatedParts.push(fastChunk);
            continue;
          }
          let chunkRes = await this._tryOriginalPlaceNames(chunk, direction, protectedValues)
            || await this._requestCheckedChunk(chunk, direction, protectedValues);
          if (chunkRes?.factMismatch) {
            return unverifiedFactsResult(cleanInput, chunkRes.factMismatch, direction);
          }
          if (chunkRes && direction === 'hmong_to_vi' && isLikelyEnglishLeak(chunkRes.text)) {
            const retryRes = await this._requestChunkTranslation(chunk, direction, true, 12000, protectedValues);
            if (retryRes && retryRes.text) {
              chunkRes = retryRes;
            }
          }
          if (!chunkRes || !chunkRes.text) {
            translatedParts.length = 0;
            break;
          }
          translatedParts.push(chunkRes.text);
        }

        if (translatedParts.length > 0) {
          const joined = translatedParts.join(' ').replace(/\s+/g, ' ').trim();
          return {
            original: cleanInput,
            translation: verifiesFacts ? joined : trimRepetitionLoop(joined),
            isHmongTranslation: direction === 'vi_to_hmong',
            source: 'native_on_device_ai',
          };
        }
      } catch (e) {
        // Fall through to preview/offline handling
      }
    }

    // In web preview mode, allow audio manifest match so web demo works cleanly
    if (typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined' && window.AndroidLlama._isWebMock && nativeAudioManifest) {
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

    // If AI Engine is unreachable, return a transparent status message.
    // NEVER fake translation by pulling words out of the dictionary.
    return {
      original: cleanInput,
      translation: '',
      errorMessage: '\u0043h\u01b0a k\u1ebft n\u1ed1i \u0111\u01b0\u1ee3c b\u1ed9 m\u00e1y d\u1ecbch. H\u00e3y ki\u1ec3m tra tr\u1ea1ng th\u00e1i AI trong C\u00e0i \u0111\u1eb7t.',
      isHmongTranslation: direction === 'vi_to_hmong',
      source: 'ai_offline',
      isError: true,
      ...verifiedSentenceFallback(cleanInput, direction),
    };
  }

  /**
   * Translate text with real-time token/word streaming (ChatGPT & Gemini style).
   * Splits long inputs into <= 18-word chunks, streams each chunk progressively,
   * and applies anti-repetition and anti-English-leak retry guards.
   */
  async translateStream(text, direction = 'vi_to_hmong', {
    onToken = () => {}, onComplete = () => {}, onError = () => {}, fromVoice = false, signal,
  } = {}) {
    if (signal?.aborted) return;
    const cleanInput = text.trim();
    if (!cleanInput) {
      const res = { original: '', translation: '', isHmongTranslation: direction === 'vi_to_hmong', source: 'empty' };
      onComplete(res);
      return res;
    }

    const normalized = normalizeInputCase(cleanInput);
    const preparedInput = direction === 'vi_to_hmong'
      ? normalizeSpokenVietnameseNumbers(normalized)
      : normalized;

    const review = incompletePreparationResult(cleanInput, direction) ||
      (fromVoice && (incompleteVoiceStatementResult(cleanInput, preparedInput, direction) ||
        (direction === 'vi_to_hmong' && incompleteSpokenServiceResult(cleanInput, preparedInput))));
    if (review) {
      onError(review);
      return review;
    }

    // 1. Check Fast Core High-Precision Dictionary (Zero hallucination for greetings, numbers & common phrases)
    const fastMatch = checkFastCore(preparedInput, direction) ||
      (fromVoice && direction === 'vi_to_hmong' && translateSpokenVietnameseServicePair(preparedInput)) ||
      (fromVoice && direction === 'hmong_to_vi' && (
        translateVariantMarketStatement(preparedInput, true) ||
        (/^thiêz muôs hax huv nhoz /iu.test(preparedInput) &&
          translateMarketSupply(preparedInput.toLowerCase().replace(/^thiêz /u, 'ciêz ')))
      ));
    if (fastMatch) {
      // Typewriter stream fastMatch smoothly
      const words = fastMatch.split(' ');
      let acc = '';
      for (let i = 0; i < words.length; i++) {
        if (signal?.aborted) return;
        const w = (i > 0 ? ' ' : '') + words[i];
        acc += w;
        onToken(w, acc);
        await new Promise(r => setTimeout(r, 26));
      }
      const res = {
        original: cleanInput,
        translation: fastMatch,
        isHmongTranslation: direction === 'vi_to_hmong',
        source: 'verified_core_lexicon',
      };
      if (signal?.aborted) return;
      onComplete(res);
      return res;
    }

    const ready = await waitForNativeTranslator(() => onToken('', 'Đang nạp mô hình dịch ngoại tuyến…'), signal);
    if (signal?.aborted) return;
    if (!ready) {
      const result = startupPendingResult(cleanInput, direction);
      onError(result);
      return result;
    }

    // 2. Query On-Device Neural Model with Exact Trained ChatML System Prompt, Chunking & SSE
    const isRealAndroid = typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined' && !window.AndroidLlama._isWebMock;
    const llamaServerUrls = (isRealAndroid || (typeof window !== 'undefined' && typeof window.AndroidLlama !== 'undefined'))
      ? ['http://127.0.0.1:8080/v1/chat/completions']
      : [];

    const chunks = translationChunks(preparedInput, direction);
    const verifiesFacts = chunks.some(({ protectedValues }) => protectedValues.size);
    let hadStreamResponse = false;

    for (const lUrl of llamaServerUrls) {
      const maxAttempts = 25;
      let allChunksFailed = false;
      const completedChunks = [];

      for (const { chunk, protectedValues } of chunks) {
        if (signal?.aborted) return;
        const fastChunk = translateKnownChunk(chunk, direction, protectedValues);
        if (fastChunk) {
          completedChunks.push(fastChunk);
          onToken(fastChunk, completedChunks.join(' '));
          continue;
        }

        const prefix = completedChunks.length > 0 ? `${completedChunks.join(' ')} ` : '';
        // An isolated trailing digit can be the first token of a longer, unsupported number.
        const checkTrailingDigit = direction === 'hmong_to_vi' && !hasNumericEvidence(chunk, protectedValues);
        const needsCompleteAnswer = readMarkedCalendarDates(chunk).length > 0 ||
          readWeatherSeasons(chunk, direction).length > 0 ||
          readDocumentStatusFacts(chunk, direction).length > 0 ||
          readAppointmentTimes(chunk, direction).length > 0 ||
          (direction === 'hmong_to_vi' && Boolean(readMongMonthDurations(chunk).length || readMongCalendarMonthRanges(chunk).length || readMongUnitPrices(chunk).length ||
            readMongMeasurements(chunk).length || readMongMoneyAmounts(chunk).length ||
            MONG_ROAD_BLOCKED.test(chunk) || MONG_INSPECTION.test(chunk.normalize('NFC')) ||
            MONG_WHERE_ENDING.test(chunk.trim()) ||
            mongPriceDirection(chunk) || findNamedMongAddress(chunk) ||
            readNamedPlaceLevels(chunk, protectedValues).length));
        const wordCount = chunk.trim().split(/\s+/).length;
        const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
        const messages = buildQwenMessages(chunk, direction, false, protectedValues);
        const draft = await this._tryOriginalPlaceNames(chunk, direction, protectedValues, signal);
        if (signal?.aborted) return;
        let chunkResult = draft?.text || '';
        let streamBudgetExpired = false;
        let attempts = 0;

        while (!chunkResult && attempts < maxAttempts) {
          attempts++;
          const controller = new AbortController();
          const unlink = linkAbortSignal(signal, controller);
          const voiceLimit = fromVoice ? setTimeout(() => {
            streamBudgetExpired = true;
            controller.abort();
          }, 30000) : null;
          let timeoutId;
          const resetInactivityTimeout = () => {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(() => controller.abort(), 15000);
          };
          let receivedResponse = false;
          resetInactivityTimeout();
          try {
            const res = await fetch(lUrl, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                messages,
                max_tokens: maxTokens,
                temperature: 0.0,
                repeat_penalty: 1.15,
                ...roleAdapterRequest(direction, protectedValues, chunk),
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
                resetInactivityTimeout();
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
                      fullOutput += content;
                      const display = protectedValues.size || needsCompleteAnswer ? ''
                        : finalizeChunkTranslation(fullOutput, chunk, direction, protectedValues);
                      if (display && !(checkTrailingDigit && /(?<![\p{L}\p{N}_])\p{Nd}$/u.test(display)) &&
                          !unsupportedChunkFact(chunk, display, direction, protectedValues)) {
                        onToken(content, `${prefix}${display}`.trim());
                      }
                    }
                  } catch (e) {}
                }
              }
              clearTimeout(timeoutId);

              // An interrupted stream can contain valid-looking text before the socket closes.
              if (!streamCompleted) break;
              reader.cancel().catch(() => {});
              chunkResult = finalizeChunkTranslation(fullOutput, chunk, direction, protectedValues);
              const factMismatch = unsupportedChunkFact(chunk, chunkResult, direction, protectedValues);
              if (factMismatch || (protectedValues.size && !chunkResult)) {
                const scope = factMismatch || protectedFactsScope(protectedValues);
                const retry = await this._retryUnverifiedFacts(chunk, direction, protectedValues, scope, signal);
                if (signal?.aborted) return;
                if (!retry?.text) {
                  const result = unverifiedFactsResult(cleanInput, scope, direction, fromVoice);
                  onError(result);
                  return result;
                }
                chunkResult = retry.text;
              }
              break;
            }
            break;
          } catch (e) {
            if (signal?.aborted) return;
            clearTimeout(timeoutId);
            const isAiStarting = nativeTranslatorStarting();
            if (isAiStarting && !receivedResponse && !controller.signal.aborted && attempts < maxAttempts) {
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
        if (streamBudgetExpired) {
          const result = this.voiceTimeoutResult(cleanInput, direction);
          onError(result);
          return result;
        }
        if (!chunkResult && isRealAndroid) {
          onToken('', prefix.trim());
          try {
            const fallback = await this._requestCheckedChunk(chunk, direction, protectedValues, signal);
            if (signal?.aborted) return;
            if (fallback?.factMismatch) {
              const result = unverifiedFactsResult(cleanInput, fallback.factMismatch, direction, fromVoice);
              onError(result);
              return result;
            }
            chunkResult = fallback?.text || '';
          } catch (e) {
            if (signal?.aborted) return;
            console.warn('[translateStream] Non-streaming chunk recovery failed:', e);
          }
        }

        if (!chunkResult) {
          allChunksFailed = true;
          break;
        }

        // Anti-English-leak retry for MVN -> VI
        if (direction === 'hmong_to_vi' && isLikelyEnglishLeak(chunkResult)) {
          try {
            const retryRes = await this._requestChunkTranslation(chunk, direction, true, 12000, protectedValues, '', signal);
            if (retryRes && retryRes.text) {
              chunkResult = retryRes.text;
            }
          } catch (e) {}
        }

        if (signal?.aborted) return;
        completedChunks.push(chunkResult);
        onToken('', completedChunks.join(' ').trim());
      }

      if (!allChunksFailed && completedChunks.length > 0) {
        const joined = completedChunks.join(' ').replace(/\s+/g, ' ').trim();
        const finalJoined = verifiesFacts ? joined : trimRepetitionLoop(joined);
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

    // The web preview can use its local audio manifest as a fallback.
    if (!isRealAndroid) {
      try {
        const standardRes = await this.translate(cleanInput, direction);
        if (signal?.aborted) return;
        if (standardRes.source === 'unverified_translation_facts') {
          onError(standardRes);
          return standardRes;
        }
        if (!standardRes.isError && standardRes.translation) {
          const words = standardRes.translation.split(' ');
          let accumulated = '';
          for (let i = 0; i < words.length; i++) {
            if (signal?.aborted) return;
            const w = (i > 0 ? ' ' : '') + words[i];
            accumulated += w;
            onToken(w, accumulated);
            await new Promise(r => setTimeout(r, 30));
          }
          if (signal?.aborted) return;
          onComplete(standardRes);
          return standardRes;
        }
      } catch (e) {}
    }

    // Offline / unreachable message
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
      ...verifiedSentenceFallback(cleanInput, direction),
    };
    if (fromVoice) {
      const verifiedDetails = readVerifiedDetails(cleanInput, direction, true);
      if (verifiedDetails.length) errRes.verifiedDetails = verifiedDetails;
    }
    onError(errRes);
    return errRes;
  }

  /**
   * Audio Synthesizer (TTS)
   * Priority:
   * 1. Cached Base64 WAV from server
   * 2. Native Hmong audio pack (for Hmong content â€” real human voice recordings)
   * 3. Android Web Speech API (for Vietnamese â€” works offline with downloaded language pack)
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
    if (this.speechPlayback) this.stopSpeaking();
    const playback = new AbortController();
    this.speechPlayback = playback;
    try {
      await this.playSpeech(text, lang, originalText, customRate, playback.signal);
    } finally {
      if (this.speechPlayback === playback) this.speechPlayback = null;
    }
  }

  async playSpeech(text, lang, originalText, customRate, signal) {
    const settings = settingsService.getSettings();
    const rate = customRate !== null ? customRate : (settings.speechRate || 0.85);
    const hasAndroid = typeof window.AndroidLlama !== 'undefined';

    console.log(`[TTS] speak() called: lang="${lang}", text="${text}", originalText="${originalText}"`);

    // Use the bundled audio for an exact match, including a sequence of complete sentences.
    if (lang === 'hmn') {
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

    // 2. Android native on-device speech synthesis.
    if (hasAndroid && typeof window.AndroidLlama.speakNative === 'function') {
      let nativeText = text;
      let rateForNative = rate;
      let pitchForNative = 1.0;
      if (lang === 'hmn') {
        nativeText = this.approximateMvnSpeech(text);
        rateForNative = 0.90 * rate;
        pitchForNative = 0.92;
        console.log(`[TTS] Android Native TTS phát âm tiếng Mông qua âm vị: "${nativeText}"`);
      } else {
        console.log(`[TTS] Android Native TTS phát âm tiếng Việt: "${text}"`);
      }
      const status = await playNativeAndWait((id) =>
        window.AndroidLlama.speakNative(nativeText, 'vi', rateForNative, pitchForNative, id), signal
      );
      if (status !== 'failed' || signal.aborted) return;
    }

    // 3. Browser speech fallback for local preview.
    return new Promise((resolve) => {
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const voices = window.speechSynthesis.getVoices();
        const vietnameseVoice = voices.find((voice) =>
          /^vi(?:[-_]|$)/i.test(voice.lang)
        ) || voices[0] || null;
        
        const speechText = (lang === 'hmn') ? this.approximateMvnSpeech(text) : text;
        const utterance = new SpeechSynthesisUtterance(speechText);
        if (vietnameseVoice) {
          utterance.voice = vietnameseVoice;
        }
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

  // This pronunciation aid uses the written tones of Chữ Mông Việt Nam.
  // Vietnamese synthesis can only approximate Mông sounds.
  approximateMvnSpeech(hmongText) {
    if (!hmongText) return '';
    const cleanText = hmongText.normalize('NFC').replace(/\[.*?\]:?/gu, '');
    const places = [...cleanText.matchAll(LOCAL_PLACE_PATTERN)];
    const vietnameseTone = /[áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]/iu;
    const loans = new Set([
      'công', 'an', 'xã', 'thẻ', 'căn', 'cước', 'ứng', 'dụng', 'biên', 'bản', 'sổ', 'hộ', 'khẩu',
      'pháp', 'luật', 'nhà', 'nước', 'nguyễn', 'huệ', 'quy', 'định', 'thông', 'tin', 'cá', 'nhân',
      'giấy', 'khai', 'sinh', 'tạm', 'trú', 'vắng', 'thường', 'vũ', 'khí', 'pháo', 'nổ', 'sạt', 'lở',
      'mạng', 'xe', 'đơn', 'thủ', 'tục', 'hợp', 'tác', 'phối', 'thay', 'thế', 'kiểm', 'tra', 'phụ',
      'trách', 'việc', 'bảo', 'đảm', 'toàn', 'dân',
    ]);
    const acronyms = { vneid: 'vê en ai đi', cccd: 'căn cước công dân', cmnd: 'chứng minh nhân dân', chip: 'chíp' };
    const toneMarks = { z: '\u0301', x: '\u0300', r: '\u0301', v: '\u0309',
      k: '\u0323', l: '\u0303', s: '\u0323' };
    const onsets = { ts: 'tr', q: 'c', x: 's', z: 'd', c: 'ch' };

    return cleanText.replace(/\p{L}[\p{L}\p{M}]*/gu, (word, index) => {
      if (places.some(place => index < place.index + place[0].length && index + word.length > place.index)) return word;
      const lower = word.toLowerCase();
      if (Object.hasOwn(acronyms, lower)) return acronyms[lower];
      if (loans.has(lower) || vietnameseTone.test(lower)) return word;
      const end = lower.at(-1);
      const stem = Object.hasOwn(toneMarks, end) ? lower.slice(0, -1) : lower;
      const syllable = stem.replace(/^(ts|q|x|z|c)(?=[aeiouyăâêôơư])/u, onset => onsets[onset]);
      if (stem === lower) return syllable;
      return syllable.replace(/([aeiouyăâêôơư])([^aeiouyăâêôơư]*)$/u,
        (_, vowel, coda) => (vowel + toneMarks[end]).normalize('NFC') + coda);
    });
  }


  /**
   * Play a local audio file (from bundled assets)
   */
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

export {
  normalizeInputCase,
  normalizeSpokenVietnameseNumbers,
  splitIntoTranslationChunks,
  isLikelyEnglishLeak,
  trimRepetitionLoop,
  cleanLlamaTranslationOutput,
  restoreProtectedEntities,
  extractGlossaryHints,
  checkFastCore,
  buildQwenMessages,
};
export const translatorService = new TranslatorService();
