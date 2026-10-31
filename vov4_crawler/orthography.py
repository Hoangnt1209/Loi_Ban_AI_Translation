"""Bộ chuyển đổi hai chiều (Bi-directional Orthography Converter) giữa:
  1. Chữ Mông Việt Nam (VOV4): ví dụ "Nôngx mênhx zuôr tsuv pâuz hnuz"
  2. Chữ Hmong RPA quốc tế (Pakorn): ví dụ "noob mej yuav tsum paub hnub"

Cấu trúc âm tiết tiếng Mông (cả 2 hệ chữ đều viết rời từng âm tiết):
  [Phụ âm đầu (Onset)] + [Vần (Rime)] + [Chữ cái ghi thanh điệu (Tone)]
"""
import re
import unicodedata

# 1. Bảng ánh xạ Phụ âm đầu: Mông Việt Nam -> RPA
# Sắp xếp từ dài xuống ngắn để khớp greedy chính xác (ví dụ 'ntx' trước 'nt' trước 'n')
VN_TO_RPA_ONSET = [
    ("nch", "ntsh"), ("nth", "nth"), ("nkh", "nkh"), ("mph", "mph"), ("nph", "nph"),
    ("ndl", "ndl"), ("npl", "npl"), ("mpl", "npl"), ("ntr", "nr"), ("ndr", "nr"),
    ("ntx", "ntx"), ("nts", "nts"), ("nj", "nc"), ("nh", "ny"), ("ng", "g"),
    ("tx", "tx"), ("ts", "ts"), ("cx", "kh"), ("ch", "ts"), ("sh", "xy"),
    ("ph", "ph"), ("th", "th"), ("kh", "qh"), ("pl", "pl"), ("bl", "pl"),
    ("fl", "pl"), ("kl", "kl"), ("gl", "dl"), ("đl", "dl"), ("tr", "r"),
    ("đr", "r"), ("dr", "r"), ("kr", "r"), ("gr", "r"), ("hn", "hn"),
    ("hm", "hm"), ("hl", "hl"), ("ml", "ml"), ("nd", "d"), ("nt", "nt"),
    ("mp", "np"), ("mb", "np"), ("np", "np"), ("nb", "np"), ("nk", "nk"),
    ("nq", "nq"), ("nx", "ntx"), ("ns", "nts"), ("đ", "d"), ("g", "nk"),
    ("j", "c"), ("z", "y"), ("y", "xy"), ("b", "p"), ("p", "p"),
    ("t", "t"), ("d", "t"), ("c", "k"), ("k", "k"), ("q", "q"),
    ("r", "r"), ("l", "l"), ("m", "m"), ("n", "n"), ("s", "x"),
    ("x", "x"), ("v", "v"), ("f", "f"), ("h", "h"),
]

# 2. Bảng ánh xạ Vần (sau khi tách dấu thanh điệu cuối): Mông Việt Nam -> RPA
VN_TO_RPA_RIME = [
    ("uô", "ua"), ("ươ", "ua"), ("iê", "ia"), ("ê", "e"),
    ("ông", "oo"), ("ung", "oo"), ("âng", "oo"), ("ăng", "oo"),
    ("ênh", "ee"), ("inh", "ee"), ("anh", "ee"),
    ("ang", "a"), ("oang", "ua"), ("uâng", "ua"),
    ("âu", "au"), ("ơư", "w"), ("ư", "w"), ("ơ", "w"),
    ("ô", "o"), ("o", "o"), ("a", "a"), ("e", "e"),
    ("i", "i"), ("u", "u"), ("ai", "ai"), ("ao", "au"),
]

# 3. Bảng ánh xạ Thanh điệu cuối âm tiết: Mông Việt Nam -> RPA
# Trong chữ Mông VN: b/z -> b (cao), x -> j (huyền/hạ), v -> v (hỏi/lên),
# s -> s (nặng/thấp), r -> g (ngã/hơi), k -> m (nặng ngắt), l -> d (kéo dài), không chữ cuối -> '' (ngang)
VN_TO_RPA_TONE = {
    "z": "b",
    "x": "j",
    "v": "v",
    "s": "s",
    "r": "g",
    "k": "m",
    "l": "d",
}

RPA_TO_VN_ONSET = [
    ("ntsh", "nch"), ("nplh", "mphl"), ("ntxh", "ntxh"), ("nth", "nth"),
    ("nkh", "nkh"), ("nph", "nph"), ("nqh", "nkh"), ("ndl", "ndl"),
    ("npl", "mpl"), ("ntx", "ntx"), ("nts", "nts"), ("tsh", "tsh"),
    ("txh", "txh"), ("plh", "phl"), ("dlh", "đlh"), ("ny", "nh"),
    ("nc", "nj"), ("xy", "sh"), ("qh", "kh"), ("kh", "cx"),
    ("ch", "ch"), ("ts", "ts"), ("tx", "tx"), ("ph", "ph"),
    ("th", "th"), ("pl", "pl"), ("dl", "đl"), ("hn", "hn"),
    ("hm", "hm"), ("hl", "hl"), ("ml", "ml"), ("np", "mp"),
    ("nt", "nt"), ("nk", "nk"), ("nq", "nq"), ("nr", "ntr"),
    ("d", "đ"), ("c", "j"), ("z", "j"), ("y", "z"), ("x", "x"),
    ("s", "s"), ("p", "p"), ("t", "t"), ("k", "c"),
    ("q", "q"), ("r", "r"), ("l", "l"), ("m", "m"),
    ("n", "n"), ("v", "v"), ("f", "f"), ("h", "h"), ("g", "ng"),
]

RPA_TO_VN_RIME = [
    ("ee", "ênh"), ("oo", "ông"), ("ua", "uô"), ("ia", "iê"),
    ("au", "âu"), ("aw", "ơư"), ("ai", "ai"), ("w", "ư"),
    ("a", "a"), ("e", "ê"), ("i", "i"), ("o", "o"), ("u", "u"),
]

RPA_TO_VN_TONE = {
    "b": "z",
    "j": "x",
    "v": "v",
    "s": "s",
    "g": "r",
    "m": "k",
    "d": "l",
}


def vn_syllable_to_rpa(w: str) -> str:
    """Chuyển 1 âm tiết chữ Mông Việt Nam sang chữ Hmong RPA."""
    orig = w.lower()
    if not re.match(r"^[a-zàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]+$", orig):
        return orig

    # Tách thanh điệu cuối nếu có
    tone_rpa = ""
    stem = orig
    if len(stem) >= 2 and stem[-1] in VN_TO_RPA_TONE:
        tone_rpa = VN_TO_RPA_TONE[stem[-1]]
        stem = stem[:-1]

    # Tách phụ âm đầu
    onset_rpa = ""
    rime_vn = stem
    for vn_on, rpa_on in VN_TO_RPA_ONSET:
        if stem.startswith(vn_on) and len(stem) > len(vn_on):
            onset_rpa = rpa_on
            rime_vn = stem[len(vn_on):]
            break

    # Chuyển vần
    rime_rpa = rime_vn
    for vn_r, rpa_r in VN_TO_RPA_RIME:
        if rime_vn == vn_r:
            rime_rpa = rpa_r
            break
    else:
        # Bỏ dấu tiếng Việt nếu còn sót
        nfd = unicodedata.normalize("NFD", rime_vn)
        rime_rpa = "".join(c for c in nfd if unicodedata.category(c) != "Mn")

    return onset_rpa + rime_rpa + tone_rpa


def rpa_syllable_to_vn(w: str) -> str:
    """Chuyển 1 âm tiết chữ Hmong RPA sang chữ Mông Việt Nam."""
    orig = w.lower()
    if not re.match(r"^[a-z]+$", orig):
        return orig

    tone_vn = ""
    stem = orig
    if len(stem) >= 2 and stem[-1] in RPA_TO_VN_TONE and stem[-2] in "aeiouwy":
        tone_vn = RPA_TO_VN_TONE[stem[-1]]
        stem = stem[:-1]

    onset_vn = ""
    rime_rpa = stem
    for rpa_on, vn_on in RPA_TO_VN_ONSET:
        if stem.startswith(rpa_on) and len(stem) > len(rpa_on):
            onset_vn = vn_on
            rime_rpa = stem[len(rpa_on):]
            break

    rime_vn = rime_rpa
    for rpa_r, vn_r in RPA_TO_VN_RIME:
        if rime_rpa == rpa_r:
            rime_vn = vn_r
            break

    return onset_vn + rime_vn + tone_vn


def convert_text_vn_to_rpa(text: str) -> str:
    return re.sub(r"[A-Za-zÀ-ỹđĐ]+", lambda m: vn_syllable_to_rpa(m.group(0)), text)


def convert_text_rpa_to_vn(text: str) -> str:
    return re.sub(r"[A-Za-z]+", lambda m: rpa_syllable_to_vn(m.group(0)), text)


if __name__ == "__main__":
    sample_vn = "Nôngx mênhx zuôr tsuv pâuz hnuz, hâur ntâu côngv thôngx mênhx cxưx tsơưs nênhs"
    rpa = convert_text_vn_to_rpa(sample_vn)
    back_vn = convert_text_rpa_to_vn(rpa)
    print("VN gốc :", sample_vn)
    print("-> RPA :", rpa)
    print("-> VN  :", back_vn)

