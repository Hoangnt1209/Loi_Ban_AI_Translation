/**
 * HmongPhonemizer: Grapheme-to-Phoneme (G2P) / IPA Engine cho Tiếng Mông (RPA).
 * Chuyển đổi chính xác các âm quặt lưỡi, âm tắc lưỡi gà, âm mũi vòm và thanh điệu Mông sang IPA chuẩn
 * tương thích 100% với mô hình Piper-VITS và sherpa-onnx.
 */
class HmongPhonemizer {
    static CONSONANTS = {
        "p": "p", "ph": "pʰ", "b": "mp", "m": "m", "hm": "m̥",
        "t": "t", "th": "tʰ", "d": "nt", "dh": "ntʰ", "n": "n", "hn": "n̥", "l": "l", "hl": "ɬ",
        "c": "c", "ch": "cʰ", "tx": "ts", "txh": "tsʰ", "ts": "ʈʂ", "tsh": "ʈʂʰ",
        "r": "ʈ", "rh": "ʈʰ", "s": "s", "x": "s", "z": "ʐ", "y": "j",
        "k": "k", "kh": "kʰ", "v": "v", "q": "q", "qh": "qʰ", "h": "h", "w": "v",
        "nc": "ɲc", "nch": "ɲcʰ", "npl": "mpl", "nplh": "mplʰ", "np": "mp", "nph": "mpʰ",
        "nt": "nt", "nth": "ntʰ", "nts": "nʈʂ", "ntsh": "nʈʂʰ", "ntx": "nts", "ntxh": "ntsʰ",
        "nk": "ŋk", "nkh": "ŋkʰ", "nq": "ɴq", "nqh": "ɴqʰ", "nr": "ɳʈ", "nrh": "ɳʈʰ", "ny": "ɲ"
    };

    static SORTED_CONSONANTS = Object.keys(HmongPhonemizer.CONSONANTS).sort((a, b) => b.length - a.length);

    static VOWELS = {
        "a": "a", "e": "e", "i": "i", "o": "ɔ", "u": "u", "w": "ɨ",
        "ai": "ai", "aw": "aɨ", "au": "au", "ee": "ẽ", "ia": "iə", "oo": "ɔ̃", "ua": "uə"
    };

    static SORTED_VOWELS = Object.keys(HmongPhonemizer.VOWELS).sort((a, b) => b.length - a.length);

    static TONES = {
        "b": "́", "j": "̂", "v": "̌", "": "", "s": "̀", "g": "̤", "m": "ʔ", "d": "̃"
    };

    static wordToIPA(word) {
        let w = word.trim().toLowerCase();
        if (!w) return "";

        let punct = "";
        while (w && ",.!?;:-".includes(w[w.length - 1])) {
            punct = w[w.length - 1] + punct;
            w = w.slice(0, -1);
        }
        if (!w) return punct;

        let tone = "";
        if (w.length > 1 && "bjvsgmd".includes(w[w.length - 1])) {
            const prefix = w.slice(0, -1);
            if (HmongPhonemizer.SORTED_VOWELS.some(v => prefix.endsWith(v))) {
                tone = w[w.length - 1];
                w = prefix;
            }
        }

        let onset = "";
        for (const c of HmongPhonemizer.SORTED_CONSONANTS) {
            if (w.startsWith(c)) {
                onset = HmongPhonemizer.CONSONANTS[c];
                w = w.slice(c.length);
                break;
            }
        }

        let nucleus = HmongPhonemizer.VOWELS[w] || w;
        let toneIPA = HmongPhonemizer.TONES[tone] || "";

        return `${onset}${nucleus}${toneIPA}${punct}`;
    }

    static toIPA(text) {
        if (!text) return "";
        return text.split(/\s+/).map(w => HmongPhonemizer.wordToIPA(w)).join(" ");
    }
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = HmongPhonemizer;
}
if (typeof window !== 'undefined') {
    window.HmongPhonemizer = HmongPhonemizer;
}

export default HmongPhonemizer;
