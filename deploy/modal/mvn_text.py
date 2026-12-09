"""Text and audio front-ends ported 1:1 from the Android app, so the web gives the same results:
  prepare_text_for_piper  <- VitsPiperEngineManager.prepareTextForPiper (TTS verbaliser + NFD)
  trim_for_mong           <- DigitalSilence.trimForMong
  quiet_gain_for_retry    <- QuietSpeechGain.forRetry
"""
import re
import unicodedata

import numpy as np

HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]

CASE_SENSITIVE_ACRONYM_RULES = [
    (r"\bAI\b", "ây, ai"), (r"\bID\b", "ai, đi"), (r"\bIT\b", "ai, ti"), (r"\bSMS\b", "ét, em, ét"),
    (r"\bGPS\b", "gờ, pê, ét"), (r"\bATM\b", "a, tê, em"), (r"\bUSB\b", "u, ét, bê"),
]
ACRONYM_RULES = [
    (r"\bCCCD\b", "căn cước công dân"), (r"\bCMND\b", "chứng minh nhân dân"), (r"\bUBND\b", "ủy ban nhân dân"),
    (r"\bBHYT\b", "bảo hiểm y tế"), (r"\bBHXH\b", "bảo hiểm xã hội"), (r"\bCSGT\b", "cảnh sát giao thông"),
    (r"\bCAX\b", "công an xã"), (r"\bSĐT\b", "số điện thoại"), (r"\bVNeID\b", "vi en e ai đi"), (r"\bOTP\b", "ô ti pi"),
    (r"\bQR\b", "kiu a"), (r"\bZalo\b", "da lô"), (r"\bWifi\b", "oai phai"), (r"\bWiFi\b", "oai phai"),
    (r"\bFacebook\b", "phây búc"), (r"\bWeChat\b", "uy chát"), (r"\bTelegram\b", "tê lê gram"),
    (r"\bBluetooth\b", "bờ lu tút"), (r"\bDataforlife\b", "đa ta pho lai"), (r"\bAI\b", "ây ai"), (r"\bAK\b", "a ca"),
    (r"\bCKC\b", "xê ca xê"), (r"\bGPS\b", "gờ pê ét"), (r"\bPDF\b", "pê đê ép"), (r"\bkm/h\b", "cây số mỗi giờ"),
    (r"\b4G\b", "plâuz, gờ"), (r"\b5G\b", "tsiz, gờ"), (r"\bA1\b", "a, iz"), (r"\bA2\b", "a, oz"),
    (r"\bB1\b", "bê, iz"), (r"\bB2\b", "bê, oz"), (r"\bkm\b", "cây số"), (r"\bkg\b", "cir"),
    (r"\bVNĐ\b", "đồng"), (r"\bVND\b", "đồng"),
]
VN_LETTERS = {"A": "a", "B": "bê", "C": "xê", "D": "dê", "E": "e", "F": "ép", "G": "gờ", "H": "hát", "K": "ca",
              "L": "lờ", "M": "mờ", "N": "nờ", "P": "pê", "S": "ét", "T": "tê", "U": "u", "V": "vê", "X": "ích",
              "Y": "i", "Z": "dét"}


def hmong_int(n: int) -> str:
    if n < 0:
        return "âm " + hmong_int(-n)
    if n < 10:
        return HMONG_DIGITS[n]
    if n < 20:
        return "câuv" if n == 10 else "câuv " + HMONG_DIGITS[n - 10]
    if n < 100:
        t, u = divmod(n, 10)
        return HMONG_DIGITS[t] + " câuv" + ("" if u == 0 else " " + HMONG_DIGITS[u])
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0:
            return HMONG_DIGITS[h] + " pua"
        if r < 10:
            return HMONG_DIGITS[h] + " pua xông " + HMONG_DIGITS[r]
        return HMONG_DIGITS[h] + " pua " + hmong_int(r)
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return hmong_int(k) + " cxênhz" + ("" if r == 0 else " " + hmong_int(r))
    if n < 1_000_000_000:
        m, r = divmod(n, 1_000_000)
        return hmong_int(m) + " triệu" + ("" if r == 0 else " " + hmong_int(r))
    return " ".join(HMONG_DIGITS[int(c)] for c in str(n))


def spell_digits(digits: str) -> str:
    clean = re.sub(r"\D", "", digits)
    n, out = len(clean), []
    for i, c in enumerate(clean):
        if i > 0:
            pause = (n in (10, 11) and i in (4, 7)) or (n >= 12 and i % 3 == 0)
            out.append(", " if pause else " ")
        out.append(HMONG_DIGITS[int(c)])
    return "".join(out)


def _sub(pattern, fn, s, flags=re.ASCII):
    # ASCII word boundaries, like Java's default \b around digits (so "000đ" still ends a number)
    return re.sub(pattern, fn, s, flags=flags)


def prepare_text_for_piper(text: str) -> str:
    if not text:
        return ""
    s = unicodedata.normalize("NFC", text).strip()
    for pat, rep in CASE_SENSITIVE_ACRONYM_RULES:
        s = re.sub(pat, rep, s)
    for pat, rep in ACRONYM_RULES:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE)

    def plate(m):
        p = spell_digits(m.group(1)) + " " + VN_LETTERS.get(m.group(2).upper(), m.group(2).lower())
        if m.group(3):
            p += " " + spell_digits(m.group(3))
        return p + ", " + spell_digits(m.group(4)) + ", " + spell_digits(m.group(5))

    s = _sub(r"\b(\d{2})([A-Za-z])(\d?)-(\d{3})\.(\d{2})\b", plate, s)
    s = _sub(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b",
             lambda m: f"{hmong_int(int(m[1]))}, hli {hmong_int(int(m[2]))}, shông {hmong_int(int(m[3]))}", s)
    s = _sub(r"\b(\d{1,2})/(\d{1,2})\b", lambda m: f"{hmong_int(int(m[1]))}, hli {hmong_int(int(m[2]))}", s)
    s = _sub(r"\b(\d{1,2}):(\d{2})\b",
             lambda m: hmong_int(int(m[1])) + " xour" + ("" if int(m[2]) == 0 else f" {hmong_int(int(m[2]))} phút"), s)
    s = _sub(r"\b\d{10,16}\b", lambda m: spell_digits(m[0]), s)
    s = _sub(r"\b0\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}\b", lambda m: spell_digits(m[0]), s)
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b", r"\1\2\3", s, flags=re.ASCII)
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s, flags=re.ASCII)
    s = re.sub(r"(\d)\s*đ\b", r"\1 đồng", s)
    s = re.sub(r"(\d+(?:,\d+)?)\s*°\s*[Cc]\b", r"\1 độ xê", s)
    s = s.replace("°", " độ ")
    s = _sub(r"(\d+),(\d+)\s*%", lambda m: f"{hmong_int(int(m[1]))} phẩy {hmong_int(int(m[2]))} fênhv pua", s)
    s = _sub(r"(\d+)\s*%", lambda m: f"{hmong_int(int(m[1]))} fênhv pua", s)
    s = _sub(r"(\d+),(\d+)", lambda m: f"{hmong_int(int(m[1]))} phẩy {hmong_int(int(m[2]))}", s)
    s = _sub(r"\b(\d{1,9})\b", lambda m: hmong_int(int(m[1])), s)
    s = s.replace("/", ", ").replace("(", ", ").replace(")", ", ").replace(" - ", ", ")
    s = re.sub(r"\s*,\s*,+", ", ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return unicodedata.normalize("NFD", s.lower())


PCM_LSB = 1 / 32768


def _silent(x: np.ndarray) -> np.ndarray:
    return np.abs(x) <= PCM_LSB


def trim_for_mong(samples: np.ndarray, sr: int) -> np.ndarray:
    """Drop long digital-zero lead/tail and shorten long digital pauses, as the APK does."""
    loud = np.flatnonzero(~_silent(samples))
    if loud.size == 0:
        return samples
    start, end = int(loud[0]), int(loud[-1]) + 1
    start = 0 if start < sr * 8 // 100 else start
    end = len(samples) if len(samples) - end < sr * 3 // 4 else end
    out = samples[start:end]
    # shorten digital pauses >= 1.15 s to 40 ms
    min_pause, keep = sr * 115 // 100, sr * 4 // 100
    silent = _silent(out)
    pieces, pos, last = [], 0, 0
    n = len(out)
    while pos < n:
        if not silent[pos]:
            pos += 1
            continue
        st = pos
        while pos < n and silent[pos]:
            pos += 1
        if st > 0 and pos < n and pos - st >= min_pause:
            pieces.append(out[last:st + keep])
            last = pos
    if not pieces:
        return out
    pieces.append(out[last:])
    return np.concatenate(pieces)


def quiet_gain_for_retry(samples: np.ndarray, sr: int) -> np.ndarray:
    frame = sr // 50
    if frame == 0 or len(samples) // frame < 20:
        return samples
    peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
    if peak < 0.003 or peak >= 0.05:
        return samples
    frames = len(samples) // frame
    levels = np.sort(np.sqrt(np.mean(samples[:frames * frame].reshape(frames, frame).astype(np.float64) ** 2, axis=1)))
    if levels[frames * 9 // 10] < 2.5 * max(levels[frames // 5], 0.0004):
        return samples
    return samples * min(36.0, 0.55 / peak)
