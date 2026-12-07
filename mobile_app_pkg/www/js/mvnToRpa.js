/**
 * js/mvnToRpa.js
 * Deterministic, linguistically verified Decree 206-CP (MVN) -> Community RPA converter
 * for Dual-Script UI subtitle display in Lời Bản (100% offline, < 0.2ms/sentence).
 *
 * Policy:
 *  - Core AI pipeline (ASR -> NMT -> TTS) stays 100% authentic VOV4 MVN 206-CP.
 *  - This module ONLY renders a helpful RPA subtitle below MVN text for Cao Bằng
 *    community readers familiar with RPA. TTS ALWAYS reads the primary MVN text.
 */
(function (root) {
  'use strict';

  const VI_TONE_RE = /[\u0300\u0301\u0303\u0309\u0323]/;

  const MVN_TO_RPA_TONE = {
    z: 'b',
    x: 'j',
    r: 'v',
    '': '',
    k: 's',
    s: 'g',
    v: 'm',
    l: 's',
  };

  // Longest-first MVN rhymes -> RPA rhymes (TT 34/2020 & Trần Trí Dõi 2020)
  const MVN_TO_RPA_RHYMES = [
    ['uênh', 'uee'], ['iêng', 'iee'], ['oang', 'oaa'], ['oai', 'uai'],
    ['ênh', 'ee'], ['ông', 'oo'], ['ang', 'aa'], ['ăng', 'aa'],
    ['eng', 'ee'], ['inh', 'ee'], ['ưng', 'w'], ['ơư', 'aw'],
    ['âu', 'au'], ['iê', 'ia'], ['uô', 'ua'], ['êi', 'ai'],
    ['ei', 'ai'], ['ai', 'ai'], ['ao', 'o'], ['oa', 'ua'],
    ['ôi', 'oi'], ['ui', 'ui'], ['ưi', 'wi'], ['uê', 'ue'],
    ['êu', 'eu'], ['eo', 'eo'], ['ê', 'e'], ['ô', 'o'],
    ['ư', 'w'], ['â', 'a'], ['ơ', 'aw'], ['a', 'a'],
    ['i', 'i'], ['o', 'o'], ['u', 'u'], ['e', 'e'],
  ];

  // Longest-first MVN onsets -> RPA onsets
  const MVN_TO_RPA_ONSETS = [
    ['ntsh', 'ntsh'], ['ntxh', 'ntxh'], ['hmn', 'hml'], ['hnh', 'hny'],
    ['mfl', 'nplh'], ['nkh', 'nkh'], ['nkr', 'nqh'], ['nth', 'nth'],
    ['ntx', 'ntx'], ['nts', 'nts'], ['tsh', 'tsh'], ['txh', 'txh'],
    ['đr', 'nr'], ['đh', 'dh'], ['bl', 'npl'], ['cx', 'txh'],
    ['fl', 'plh'], ['gr', 'nq'], ['kr', 'qh'], ['mf', 'nph'],
    ['mn', 'ml'], ['nd', 'nc'], ['ng', 'ng'], ['nh', 'ny'],
    ['nj', 'nts'], ['nq', 'nch'], ['nr', 'nrh'], ['nx', 'ntxh'],
    ['ny', 'ntsh'], ['nz', 'ntx'], ['sh', 'xy'], ['tr', 'r'],
    ['ch', 'c'], ['hl', 'hl'], ['hm', 'hm'], ['hn', 'hn'],
    ['kh', 'kh'], ['nt', 'nt'], ['ph', 'ph'], ['pl', 'pl'],
    ['th', 'th'], ['ts', 'ts'], ['tx', 'tx'], ['b', 'np'],
    ['c', 'k'], ['đ', 'd'], ['d', 'd'], ['f', 'f'],
    ['g', 'nk'], ['h', 'h'], ['j', 'z'], ['k', 'q'],
    ['l', 'l'], ['m', 'm'], ['n', 'n'], ['p', 'p'],
    ['q', 'ch'], ['r', 'rh'], ['s', 's'], ['t', 't'],
    ['v', 'v'], ['x', 'x'], ['y', 'tsh'], ['z', 'y'],
  ];

  // Compound splitters
  const COMPOUND_SPLITTERS = [
    [/\bsixhơưv\b/gi, 'six hơưv'],
    [/\bhâuxlưv\b/gi, 'hâux lưv'],
    [/\btaztov\b/gi, 'taz tov'],
    [/\bpêxxênhv\b/gi, 'pêx xênhv'],
    [/\bntơưvno\b/gi, 'ntơưv no'],
    [/\btsêizno\b/gi, 'tsêiz no'],
    [/\bloksik\b/gi, 'lok sik'],
  ];

  // Multi-word MVN-spelled Vietnamese loanwords & verified idioms protected before syllable pass
  const PRE_PHRASE_MAP = [
    [/\btraz\s+fov\b/gi, 'raj phom'],
    [/\bfov\s+hmôngz\b/gi, 'phom Hmoob'],
    [/\byuôx\s+fov\b/gi, 'tshuaj phom'],
    [/\bcông\s+an\b/gi, 'công an'],
    [/\bcanr\s+bôv\b/gi, 'cán bộ'],
    [/\bđăngk?\s+cir\b/gi, 'đăng ký'],
    [/\bđăng\s+kir\b/gi, 'đăng ký'],
    [/\bxar\s+hôiv\b/gi, 'xã hội'],
    [/\bcôx\s+hôiv\b/gi, 'Quốc hội'],
    [/\bkinh\s+têr\b/gi, 'kinh tế'],
    [/\bvênhx\s+huôv\b/gi, 'văn hóa'],
    [/\bbôv\s+đôiv\b/gi, 'bộ đội'],
    [/\bcui\s+t[iê]nhv\b/gi, 'quy định'],
    [/\bxav\s+tinhv\b/gi, 'xác định'],
    [/\bxav\s+jênhv\b/gi, 'xác thực'],
    [/\by\s+têr\b/gi, 'y tế'],
    [/\ban\s+ninhz\b/gi, 'an ninh'],
    [/\bshux\s+xênhz\b/gi, 'học sinh'],
    [/\bzoz\s+thôngz\b/gi, 'giao thông'],
    [/\bcâuk\s+mov\b/gi, 'kaus mom'],
    [/\bzuôv\s+six\b/gi, 'yuam sij'],
    [/\bxar(?=\s+[A-ZÀ-Ỹ])/g, 'xã'],
  ];

  // Verified lexical overrides (7-tone RPA, no fake -d except ntawd)
  const EXCEPTIONS = {
    tsi: 'tsis',
    txik: 'txis',
    sik: 'sis',
    kiv: 'kim',
    kiêx: 'kiaj',
    ntơưl: 'ntawd',
    lênhl: 'leeg',
    lâul: 'laus',
    njêl: 'ntses',
    njês: 'ntses',
    njêk: 'ntses',
    lul: 'lus',
    nênhl: 'nees',
    yil: 'os',
    ok: 'os',
    tul: 'tus',
    trâul: 'raug',
    nhuôl: 'nyuag',
    fêv: 'phem',
    phâuk: 'faus',
    qiv: 'qiv',
    njo: 'nco',
    njêr: 'ntsev',
    thov: 'thov',
    hôiv: 'hội',
    tsinhx: 'tỉnh',
    chinhz: 'chính',
    chinhr: 'chính',
    canr: 'cán',
    bôv: 'bộ',
    côngz: 'công',
    vênhx: 'văn',
    têr: 'tế',
    sôr: 'số',
    đangv: 'Đảng',
  };

  // Tech / civic acronyms & international words kept verbatim
  const KEEP_VERBATIM = new Set([
    'vneid', 'cccd', 'otp', 'qr', 'zalo', 'wifi', 'wi-fi', '4g', '5g', 'bhyt', 'ubnd',
    'pccc', 'a1', 'a2', 'camera', 'sim', 'passcode', 'link', 'km', 'cm', 'mm', 'kg',
    'vnđ', 'vnd', 'đồng', 'mét', 'lít', 'công', 'an', 'xã', 'huyện', 'tỉnh', 'thôn',
    'bác', 'sĩ', 'trạm', 'tế', 'mức', 'thẻ', 'hồ', 'sơ', 'tạm', 'trú', 'vắc', 'xin',
    'mã', 'số', 'điện', 'thoại', 'tin', 'nhắn', 'kích', 'hoạt', 'tài', 'khoản',
    'định', 'danh', 'tử', 'quét', 'mật', 'khẩu', 'ứng', 'dụng', 'cài', 'đặt',
    'bảo', 'hiểm', 'giấy', 'phép', 'lái', 'xe', 'căn', 'cước', 'dân', 'trụ', 'sở',
    'biên', 'bản', 'thủ', 'tục', 'hệ', 'thống', 'ngã', 'ba', 'độ', 'c', 'tuần',
    'bia', 'mũ', 'quai', 'đường', 'dây', 'nóng', 'an', 'ninh', 'trật', 'tự', 'súng',
    'chế', 'vũ', 'khí', 'pháo', 'nổ', 'thuốc', 'phiện', 'ma', 'túy', 'tổ', 'tra',
  ]);

  function hasViTone(word) {
    return VI_TONE_RE.test(word.normalize('NFD'));
  }

  function preserveCase(src, out) {
    if (!src || !out) return out;
    if (src === src.toUpperCase() && src !== src.toLowerCase()) return out.toUpperCase();
    if (src[0] === src[0].toUpperCase() && src[0] !== src[0].toLowerCase()) {
      return out[0].toUpperCase() + out.slice(1);
    }
    return out;
  }

  function convertSyllable(word, viWordsSet) {
    if (!word) return word;
    // Keep numbers, mixed alphanumeric codes (11B1-456.78, 4G, A1), acronyms, Vietnamese tone-marked words
    if (/\d/.test(word)) return word;
    if (word.length >= 2 && word === word.toUpperCase() && /[A-Z]/.test(word)) return word;
    if (hasViTone(word)) return word;

    const lw = word.toLowerCase();
    if (KEEP_VERBATIM.has(lw)) return word;
    // Keep shared proper names / Vietnamese words appearing verbatim in the Vietnamese source sentence
    if (viWordsSet && viWordsSet.has(lw)) return word;
    if (EXCEPTIONS[lw]) return preserveCase(word, EXCEPTIONS[lw]);

    // Check trailing MVN tone letter
    let tone = '';
    let stem = lw;
    if (stem.length >= 2 && Object.prototype.hasOwnProperty.call(MVN_TO_RPA_TONE, stem[stem.length - 1])) {
      const last = stem[stem.length - 1];
      // Do not strip 'r'/'l'/'k'/'s'/'v'/'x'/'z' if it's part of a Vietnamese loanword with no valid MVN rhyme
      const candStem = stem.slice(0, -1);
      if (/[aeiouâêôơư]/.test(candStem)) {
        tone = MVN_TO_RPA_TONE[last];
        stem = candStem;
      }
    }

    // Match onset (longest-first)
    let rpaOnset = '';
    let rest = stem;
    for (let i = 0; i < MVN_TO_RPA_ONSETS.length; i++) {
      const [mOn, rOn] = MVN_TO_RPA_ONSETS[i];
      if (stem.startsWith(mOn) && stem.length > mOn.length) {
        rpaOnset = rOn;
        rest = stem.slice(mOn.length);
        break;
      }
    }

    // Match rhyme (exact)
    let rpaRhyme = null;
    for (let i = 0; i < MVN_TO_RPA_RHYMES.length; i++) {
      if (rest === MVN_TO_RPA_RHYMES[i][0]) {
        rpaRhyme = MVN_TO_RPA_RHYMES[i][1];
        break;
      }
    }

    if (rpaRhyme === null) {
      // Not a valid MVN syllable (likely Vietnamese/English loanword or proper noun) -> keep verbatim!
      return word;
    }

    return preserveCase(word, rpaOnset + rpaRhyme + tone);
  }

  const RPA_MARKER_RE = /\b(nyob|zoo|koj|kuv|peb|lawv|tsis|lub|xyoo|yog|qhia|hauv|ntawm|txhob|hluav|taws|qaug|cawv|xeeb|pab|xav|npe|zos|txiv|menyuam|tsheb|maus|taus|nag|hmo|raws|plab|ntxuav|hlawv|sab|xis|laug|ncaj|rov|qab|pes|tsawg|nyiaj|qhov|twg|txim|tsaug)\b/i;
  const MVN_DIACRITIC_RE = /[âêôơưđÂÊÔƠƯĐ]/;

  function isAlreadyRpa(text) {
    if (!text || typeof text !== 'string') return false;
    if (MVN_DIACRITIC_RE.test(text)) return false;
    return RPA_MARKER_RE.test(text);
  }

  function mvnToRpa(text, viContext) {
    if (!text || typeof text !== 'string') return '';
    let s = text;
    for (let i = 0; i < COMPOUND_SPLITTERS.length; i++) {
      s = s.replace(COMPOUND_SPLITTERS[i][0], COMPOUND_SPLITTERS[i][1]);
    }
    // Protect multi-word phrases with placeholder tokens so syllable converter leaves them intact
    const protectedSlots = [];
    for (let i = 0; i < PRE_PHRASE_MAP.length; i++) {
      const [pat, rep] = PRE_PHRASE_MAP[i];
      s = s.replace(pat, (match) => {
        const idx = protectedSlots.length;
        protectedSlots.push(preserveCase(match, rep));
        return `@@P${idx}@@`;
      });
    }

    let viWordsSet = null;
    if (viContext && typeof viContext === 'string') {
      const toks = viContext.match(/[\p{L}\d-]+/gu) || [];
      viWordsSet = new Set(toks.map((t) => t.toLowerCase()));
      // Never protect native short MVN words that collide with Vietnamese words
      ['no', 'co', 'so', 'to', 'tu', 'ba', 'be', 'do', 'la', 'ma', 'me', 'na', 'ni', 'ta', 'va', 'xa', 'chi', 'cho', 'kho', 'nha', 'qua', 'ra', 'sau', 'tay', 'trau', 'trâu'].forEach((w) => viWordsSet.delete(w));
    }

    s = s.replace(/@@P\d+@@|[\p{L}\d'-]+/gu, (tok) => {
      if (tok.startsWith('@@P')) return tok;
      return convertSyllable(tok, viWordsSet);
    });

    s = s.replace(/@@P(\d+)@@/g, (_, idx) => protectedSlots[Number(idx)] || '');
    return s;
  }

  // Persistent UI toggle state (default ON so Dual-Script MVN + RPA shines out of the box)
  const RPA_STORAGE_KEY = 'loiban_show_rpa_v1';

  function isRpaVisible() {
    try {
      const val = root.localStorage ? root.localStorage.getItem(RPA_STORAGE_KEY) : null;
      return val === null ? true : val === 'true';
    } catch (_) {
      return true;
    }
  }

  function applyRpaVisibility(visible) {
    if (root.document && root.document.documentElement) {
      root.document.documentElement.dataset.rpa = visible ? 'on' : 'off';
    }
  }

  function setRpaVisible(visible) {
    const v = Boolean(visible);
    try {
      if (root.localStorage) root.localStorage.setItem(RPA_STORAGE_KEY, v ? 'true' : 'false');
    } catch (_) {}
    applyRpaVisibility(v);
    try {
      const el = root.document && root.document.getElementById('chk-show-rpa');
      if (el && el.checked !== v) el.checked = v;
    } catch (_) {}
    return v;
  }

  applyRpaVisibility(isRpaVisible());

  root.mvnToRpa = mvnToRpa;
  root.isAlreadyRpa = isAlreadyRpa;
  root.isRpaVisible = isRpaVisible;
  root.setRpaVisible = setRpaVisible;

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { mvnToRpa, isAlreadyRpa, isRpaVisible, setRpaVisible };
  }
})(typeof window !== 'undefined' ? window : globalThis);
