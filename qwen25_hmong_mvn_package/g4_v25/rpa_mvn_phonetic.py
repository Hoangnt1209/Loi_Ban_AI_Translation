#!/usr/bin/env python3
"""
Deterministic, linguistically verified MVN 206-CP <-> RPA phonetic orthography converter.

IMPORTANT POLICY (AGENTS.md & NGHI_DINH_206_MVN.md):
  - In V28 Master training data, `mvn_to_rpa_text()` is used STRICTLY for `mvn_to_vi` INPUT prompts
    (teaching Hy-MT3-1.8B to comprehend community Hmong RPA inputs while outputting Vietnamese).
  - NEVER emit RPA on `vi_to_mvn` targets, and NEVER use `rpa_to_mvn_text()` to auto-rewrite
    training targets or post-process inference outputs (zero hardcoding / pure VOV4 MVN targets).

Orthographic basis (cross-checked against 6ruel2.pdf & e6mr0c.pdf / Circular 34/2020/TT-BGDĐT):
  - RPA has 7 primary tones (b, j, v, Ø, s, g, m) plus sandhi -d ONLY in ntawd (ntơưl -> ntawd).
    MVN -l maps to RPA -s by default (with lexical overrides lênhl->leeg, njêl->ntses, yil->os, etc.).
  - Restores MVN-adapted Sino-Vietnamese loanwords (canr bôv -> cán bộ, xar -> xã, đăng cir -> đăng ký,
    cir -> kilo, Côx hôiv -> Quốc hội, kinh têr -> kinh tế, etc.) BEFORE phonetic conversion so Vietnamese
    loanwords are never mangled into fake RPA.
  - Preserves numbers, punctuation, acronyms (CCCD, VNeID, OTP, UBND, AI, QR, PCCC, BHYT), proper names
    shared with the Vietnamese side, and all Vietnamese tone-marked loanwords.
"""
from __future__ import annotations

import re
import unicodedata

VI_TONE_MARKS = {"\u0300", "\u0301", "\u0303", "\u0309", "\u0323"}  # grave, acute, tilde, hook, dot below

# MVN 206-CP tone letters -> RPA tone letters (per 6ruel2.pdf pp. 6-7: 7 tones, -l -> -s by default; ntơưl -> ntawd exception)
MVN_TO_RPA_TONE = {
    "z": "b",
    "x": "j",
    "r": "v",
    "": "",
    "k": "s",
    "s": "g",
    "v": "m",
    "l": "s",
}

RPA_TO_MVN_TONE = {
    "b": "z",
    "j": "x",
    "v": "r",
    "": "",
    "s": "k",
    "g": "s",
    "m": "v",
    "d": "l",
}

# MVN rhymes (longest-first, TT 34/2020 / e6mr0c.pdf p. 18 & Trần Trí Dõi 2020 / 6ruel2.pdf p. 26) -> RPA rhymes
MVN_TO_RPA_RHYMES = [
    ("uênh", "uee"),
    ("iêng", "iee"),
    ("oang", "oaa"),
    ("oai", "uai"),
    ("ênh", "ee"),
    ("ông", "oo"),
    ("ang", "aa"),
    ("ăng", "aa"),
    ("eng", "ee"),
    ("inh", "ee"),
    ("ưng", "w"),
    ("ơư", "aw"),
    ("âu", "au"),
    ("iê", "ia"),
    ("uô", "ua"),
    ("êi", "ai"),
    ("ei", "ai"),
    ("ai", "ai"),
    ("ao", "o"),
    ("oa", "ua"),
    ("ôi", "oi"),
    ("ui", "ui"),
    ("ưi", "wi"),
    ("uê", "ue"),
    ("êu", "eu"),
    ("eo", "eo"),
    ("ê", "e"),
    ("ô", "o"),
    ("ư", "w"),
    ("â", "a"),
    ("ơ", "aw"),
    ("a", "a"),
    ("i", "i"),
    ("o", "o"),
    ("u", "u"),
    ("e", "e"),
]

RPA_TO_MVN_RHYMES = [
    ("uee", "uênh"),
    ("iee", "iêng"),
    ("oaa", "oang"),
    ("uai", "oai"),
    ("ang", "ăng"),
    ("eng", "eng"),
    ("ing", "inh"),
    ("wng", "ưng"),
    ("ee", "ênh"),
    ("oo", "ông"),
    ("aa", "ang"),
    ("aw", "ơư"),
    ("au", "âu"),
    ("ia", "iê"),
    ("ua", "uô"),
    ("ai", "êi"),
    ("oi", "ôi"),
    ("ui", "ui"),
    ("wi", "ưi"),
    ("ue", "uê"),
    ("eu", "êu"),
    ("eo", "eo"),
    ("w", "ư"),
    ("e", "ê"),
    ("o", "o"),
    ("a", "a"),
    ("i", "i"),
    ("u", "u"),
]

# MVN onsets (longest-first) -> RPA onsets (verified against Decree 206-CP / TT 34/2020 & 6ruel2.pdf)
MVN_TO_RPA_ONSETS = [
    ("ntsh", "ntsh"),
    ("ntxh", "ntxh"),
    ("hmn", "hml"),
    ("hnh", "hny"),
    ("mfl", "nplh"),
    ("nkh", "nkh"),
    ("nkr", "nqh"),
    ("nth", "nth"),
    ("ntx", "ntx"),
    ("nts", "nts"),
    ("tsh", "tsh"),
    ("txh", "txh"),
    ("đr", "nr"),
    ("đh", "dh"),
    ("bl", "npl"),
    ("cx", "txh"),
    ("fl", "plh"),
    ("gr", "nq"),
    ("kr", "qh"),
    ("mf", "nph"),
    ("mn", "ml"),
    ("nd", "nc"),
    ("ng", "ng"),
    ("nh", "ny"),
    ("nj", "nts"),
    ("nq", "nch"),
    ("nr", "nrh"),
    ("nx", "ntxh"),
    ("ny", "ntsh"),
    ("nz", "ntx"),
    ("sh", "xy"),
    ("tr", "r"),
    ("ch", "c"),
    ("hl", "hl"),
    ("hm", "hm"),
    ("hn", "hn"),
    ("kh", "kh"),
    ("nt", "nt"),
    ("ph", "ph"),
    ("pl", "pl"),
    ("th", "th"),
    ("ts", "ts"),
    ("tx", "tx"),
    ("b", "np"),
    ("c", "k"),
    ("đ", "d"),
    ("d", "d"),
    ("f", "f"),
    ("g", "nk"),
    ("h", "h"),
    ("j", "z"),
    ("k", "q"),
    ("l", "l"),
    ("m", "m"),
    ("n", "n"),
    ("p", "p"),
    ("q", "ch"),
    ("r", "rh"),
    ("s", "s"),
    ("t", "t"),
    ("v", "v"),
    ("x", "x"),
    ("y", "tsh"),
    ("z", "y"),
]

# Reverse RPA onsets (longest-first) -> MVN onsets
RPA_TO_MVN_ONSETS = [
    ("ntxh", "nx"),
    ("ntsh", "ny"),
    ("nplh", "mfl"),
    ("nkh", "nkh"),
    ("nqh", "nkr"),
    ("nth", "nth"),
    ("ntx", "nz"),
    ("nts", "nj"),
    ("npl", "bl"),
    ("nph", "mf"),
    ("plh", "fl"),
    ("txh", "cx"),
    ("tsh", "y"),
    ("nch", "nq"),
    ("nrh", "nr"),
    ("hml", "hmn"),
    ("hny", "hnh"),
    ("dh", "đh"),
    ("nr", "đr"),
    ("qh", "kr"),
    ("nq", "gr"),
    ("nk", "g"),
    ("np", "b"),
    ("nc", "nd"),
    ("ng", "ng"),
    ("ny", "nh"),
    ("xy", "sh"),
    ("ml", "mn"),
    ("ch", "q"),
    ("hl", "hl"),
    ("hm", "hm"),
    ("hn", "hn"),
    ("kh", "kh"),
    ("nt", "nt"),
    ("ph", "ph"),
    ("pl", "pl"),
    ("rh", "r"),
    ("th", "th"),
    ("ts", "ts"),
    ("tx", "tx"),
    ("c", "ch"),
    ("d", "đ"),
    ("f", "f"),
    ("h", "h"),
    ("k", "c"),
    ("l", "l"),
    ("m", "m"),
    ("n", "n"),
    ("p", "p"),
    ("q", "k"),
    ("r", "tr"),
    ("s", "s"),
    ("t", "t"),
    ("v", "v"),
    ("x", "x"),
    ("y", "z"),
    ("z", "j"),
]

# Multi-word MVN Sino-Vietnamese loanword & idiom restorations applied BEFORE syllable conversion.
# Split compound MVN tokens missing internal spaces BEFORE phrase/context restoration
MVN_COMPOUND_SPLITTERS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"\bsixhơưv\b", re.I), "six hơưv"),
    (re.compile(r"\bhâuxlưv\b", re.I), "hâux lưv"),
    (re.compile(r"\btaztov\b", re.I), "taz tov"),
    (re.compile(r"\bpêxxênhv\b", re.I), "pêx xênhv"),
    (re.compile(r"\bntơưvno\b", re.I), "ntơưv no"),
    (re.compile(r"\btsêizno\b", re.I), "tsêiz no"),
    (re.compile(r"\btiêvsik\b", re.I), "tiêv sik"),
    (re.compile(r"\bloksik\b", re.I), "lok sik"),
]

# Multi-word MVN-spelled Vietnamese loanwords & verified gun phrases -> protected during syllable pass
MVN_PRE_PHRASE_MAP: list[tuple[re.Pattern, str]] = [
    # Verified gun / weapon phrases (fov = phom in gun context, NEVER gói!)
    (re.compile(r"\btraz\s+fov\b", re.I), "raj phom"),
    (re.compile(r"\bfov\s+hmôngz\b", re.I), "phom Hmoob"),
    (re.compile(r"\bfov\s+chiv\s+chir\s+uô\b", re.I), "phom tsim ua"),
    (re.compile(r"\byuôx\s+fov\b", re.I), "tshuaj phom"),
    # Unambiguous Sino-Vietnamese MVN loanwords & civic terms
    (re.compile(r"\bcông\s+an\b", re.I), "công an"),
    (re.compile(r"\bcanr\s+bôv\b", re.I), "cán bộ"),
    (re.compile(r"\bđăngk?\s+cir\b", re.I), "đăng ký"),
    (re.compile(r"\bđăng\s+kir\b", re.I), "đăng ký"),
    (re.compile(r"\bchữ\s+cir\s+sôr\b", re.I), "chữ ký số"),
    (re.compile(r"\bchữ\s+cir\b", re.I), "chữ ký"),
    (re.compile(r"\bcir(?=\s+ntơưr\b)", re.I), "ký"),
    (re.compile(r"\bcir\s+bê\b", re.I), "ký npe"),
    (re.compile(r"\bsâu\s+cir\b", re.I), "sau ký"),
    (re.compile(r"\bxar\s+hôiv\b", re.I), "xã hội"),
    (re.compile(r"\bxar\s+viên\b", re.I), "xã viên"),
    (re.compile(r"\bcôx\s+hôiv\b", re.I), "Quốc hội"),
    (re.compile(r"\bkinh\s+têr\b", re.I), "kinh tế"),
    (re.compile(r"\blư[xv]\s+lươngv\b", re.I), "lực lượng"),
    (re.compile(r"\bvênhx\s+huôv\b", re.I), "văn hóa"),
    (re.compile(r"\bbôv\s+đôiv\b", re.I), "bộ đội"),
    (re.compile(r"\bxaz\s+ph[oô]ngx\b", re.I), "xà phòng"),
    (re.compile(r"\bcui\s+t[iê]nhv\b", re.I), "quy định"),
    (re.compile(r"\bcu[êi]z\s+t[iê]nhv\b", re.I), "quyết định"),
    (re.compile(r"\bxav\s+tinhv\b", re.I), "xác định"),
    (re.compile(r"\bcôngz\s+xưv\b", re.I), "công tác"),
    (re.compile(r"\bđề\s+anr\b", re.I), "đề án"),
    (re.compile(r"\btôngv\s+kêz\b", re.I), "tổng kết"),
    (re.compile(r"\bcâuk\s+mov\b", re.I), "kaus mom"),
    (re.compile(r"\bzuôv\s+six\b", re.I), "yuam sij"),
    (re.compile(r"\bph[oô]ngx\s+cảnh\s+sát\b", re.I), "phòng cảnh sát"),
    (re.compile(r"\bđangv\s+bôv\b", re.I), "Đảng bộ"),
    (re.compile(r"\bchinh[zr]\s+quyền\b", re.I), "chính quyền"),
    (re.compile(r"\bchinhx\s+quyênx\b", re.I), "chính quyền"),
    (re.compile(r"\bchinh[zr]\s+phuv\b", re.I), "Chính phủ"),
    (re.compile(r"\bchinh[zr]\s+xax\b", re.I), "chính sách"),
    (re.compile(r"\bchinh[zr]\s+sách\b", re.I), "chính sách"),
    (re.compile(r"\by\s+têr\b", re.I), "y tế"),
    (re.compile(r"\ban\s+ninhz\b", re.I), "an ninh"),
    (re.compile(r"\bshux\s+xênhz\b", re.I), "học sinh"),
    (re.compile(r"\bshuv\s+xênhz\b", re.I), "học sinh"),
    (re.compile(r"\btsưr\s+tsix\b", re.I), "tổ chức"),
    (re.compile(r"\bxênhz\s+huôx\b", re.I), "sinh hoạt"),
    (re.compile(r"\bfênhv\s+sâu\b", re.I), "thu nhập"),
    (re.compile(r"\bhax\s+huv\b", re.I), "hàng hóa"),
    (re.compile(r"\bchiv\s+chir\s+uô\b", re.I), "tsim ua"),
    (re.compile(r"\byưr\s+lir\b", re.I), "xử lý"),
    (re.compile(r"\bxưv\s+lik\b", re.I), "xử lý"),
    (re.compile(r"\btxiêz\s+nanv\b", re.I), "tai nạn"),
    (re.compile(r"\bcanhv\s+pov\b", re.I), "cảnh báo"),
]

# Context-gated Sino-Vietnamese phrases (applied BEFORE syllable conversion only when vi_context validates the term)
MVN_CONTEXT_PHRASE_MAP: list[tuple[re.Pattern, str, re.Pattern]] = [
    (re.compile(r"\bbôv\s+đôiv\s+pênhz\s+phax\b", re.I), "bộ đội biên phòng", re.compile(r"\bbiên\s+phòng\b", re.I)),
    (re.compile(r"\bbộ\s+đội\s+pênhz\s+phax\b", re.I), "bộ đội biên phòng", re.compile(r"\bbiên\s+phòng\b", re.I)),
    (re.compile(r"\bzênhx\s+pênhz\s+phax\b", re.I), "đồn biên phòng", re.compile(r"\bbiên\s+phòng\b", re.I)),
    (re.compile(r"\bzênhx\s+hangx\b", re.I), "ngân hàng", re.compile(r"\bngân\s+hàng\b", re.I)),
    (re.compile(r"\b(?:zoz|zaoz)\s+thôngz\b", re.I), "giao thông", re.compile(r"\bgiao\s+thông\b", re.I)),
    (re.compile(r"\bphênhv\s+sâu\b", re.I), "thu nhập", re.compile(r"\bthu\s+nhập\b", re.I)),
    (re.compile(r"\bphênhv\s+sâu\b", re.I), "doanh thu", re.compile(r"\bdoanh\s+thu\b", re.I)),
    (re.compile(r"\bnông[zx]\s+mênh[sx]\b", re.I), "nông dân", re.compile(r"\bnông\s+dân\b", re.I)),
    (re.compile(r"\b(?:zu|ju)\s+lix\b", re.I), "du lịch", re.compile(r"\bdu\s+lịch\b", re.I)),
    (re.compile(r"\btưv\s+this\b", re.I), "thi đấu", re.compile(r"\bthi\s+đấu\b", re.I)),
    (re.compile(r"\bchiv\s+chir\b", re.I), "tự giác", re.compile(r"\btự\s+giác\b", re.I)),
    (re.compile(r"\bchiv\s+chir\b", re.I), "tự ý", re.compile(r"\btự\s+ý\b", re.I)),
    (re.compile(r"\bphax\s+tar\b", re.I), "phòng chống", re.compile(r"\bphòng\s+chống\b", re.I)),
    (re.compile(r"\bđas\s+cir\b", re.I), "đăng ký", re.compile(r"\bđăng\s+ký\b", re.I)),
    (re.compile(r"\bđă[ckg]\s+cir\b", re.I), "đặt", re.compile(r"\bđặt\b", re.I)),
    (re.compile(r"\b(?<!đas\s)cir\b", re.I), "ký", re.compile(r"\bký\b", re.I)),
]

# Word-level exceptions for MVN -> RPA (6ruel2.pdf verified lexical mappings + unambiguous Sino-VI loans)
MVN_TO_RPA_EXCEPTIONS = {
    # Tone-reduced & regional MVN -> authentic RPA
    "tsi": "tsis",
    "txik": "txis",
    "sik": "sis",
    "kiv": "kim",      # đắt (velar /k/)
    "kiêx": "kiaj",    # chợ (velar /k/)
    # Verified -l tone words (6ruel2.pdf: RPA has 7 tones; ONLY ntawd takes -d!)
    "ntơưl": "ntawd",
    "lênhl": "leeg",
    "lâul": "laus",
    "njêl": "ntses",
    "njês": "ntses",
    "njêk": "ntses",
    "lul": "lus",
    "nênhl": "nees",
    "yil": "os",
    "ok": "os",        # vịt -> os in RPA!
    "tul": "tus",
    "trâul": "raug",
    "nhuôl": "nyuag",
    # Verified f / ph / q / nj lexical fixes (P0-3 #2)
    "fêv": "phem",     # xấu -> phem (NEVER fem!)
    "phâuk": "faus",   # chôn -> faus (NEVER phaus!)
    "qiv": "qiv",      # mượn -> qiv (NEVER chim!)
    "njo": "nco",      # nhớ -> nco (NEVER ntso!)
    "njêr": "ntsev",   # muối -> ntsev
    # Unambiguous MVN Sino-Vietnamese loanwords (NEVER xar or cir or fov unconditionally!)
    "hôiv": "hội",
    "tsinhx": "tỉnh",
    "chinhz": "chính",
    "chinhr": "chính",
    "nganhx": "ngành",
    "ngênhx": "ngành",
    "đoanx": "đoàn",
    "lươngv": "lượng",
    "canr": "cán",
    "bôv": "bộ",
    "phongx": "phòng",
    "phôngx": "phòng",
    "côngz": "công",
    "côngv": "cộng",
    "vênhx": "văn",
    "phamv": "phạm",
    "quyênx": "quyền",
    "têr": "tế",
    "anr": "án",
    "sôr": "số",
    "lês": "lễ",
    "đangv": "Đảng",
    "phuv": "phủ",
    "tsinhv": "tỉnh",
}

# Word-level exceptions for RPA -> MVN (utility/audit verification only)
RPA_TO_MVN_EXCEPTIONS = {
    "koj": "côx",
    "cai": "chei",
    "saib": "seiz",
    "ntxhais": "nxeik",
    "daim": "đêiv",
    "tsis": "tsik",
    "kim": "kiv",
    "kiaj": "kiêx",
    "ntawd": "ntơưl",
    "leeg": "lênhl",
    "laus": "lâul",
    "ntses": "njêl",
    "lus": "lul",
    "nees": "nênhl",
    "os": "ok",
    "phem": "fêv",
    "faus": "phâuk",
    "qiv": "qiv",
    "nco": "njo",
    "ntsev": "njêr",
}

# Unconditional international / tech loanwords
GLOBAL_TECH_LOANS = {"wifi", "zalo", "radio", "video", "online", "garô", "usd", "ha", "hecta", "km", "cm", "mm", "kg"}

# Toneless Vietnamese loanwords — CONTEXT-GATED in MVN->RPA (protected ONLY when present in vi_context!).
# Strictly excludes native MVN words (never include trâu, sâu, kho, chi, tu, mê, xa, to, lô, bê, no, co, li, so, uô, iz, oz, hli, ok).
VI_TONELESS_LOANS = {
    # -ông / -ênh / -ang Vietnamese loans & place names
    "bang", "bông", "cang", "chang", "công", "đông", "giang", "hang", "hoang", "kênh", "khang",
    "khoang", "không", "lang", "lông", "luông", "mang", "mông", "nang", "nông", "quang", "sang",
    "sông", "thông", "tông", "trang", "vang", "yang",
    # Vietnamese open-syllable / diphthong loanwords not native MVN
    "bao", "bay", "bô", "cao", "cây", "chia", "cho", "chơi", "cơ", "cua", "cư", "di", "du", "dư",
    "đây", "đi", "đô", "đôi", "đua", "đưa", "ga", "ghi", "gia", "giao", "hai", "hay", "heo",
    "hoa", "khe", "khi", "khoa", "khô", "khu", "kia", "lây", "loa", "ma", "mai", "mau", "may", "mây",
    "mô", "môi", "mơ", "mưa", "nay", "ngay", "nghe", "ngô", "ngôi", "nhau", "như", "nơi",
    "ô", "phê", "phô", "phôi", "phơi", "phu", "qua", "quay", "quê", "ra", "rau", "rơi", "sao",
    "sau", "sơ", "sôi", "sư", "tay", "tây", "thai", "thao", "thay", "theo", "thi", "thoa", "thơ", "thu",
    "thua", "thuê", "thư", "thưa", "tia", "tiêu", "tivi", "toa", "tô", "tôi", "tra", "trai", "trao",
    "tri", "trôi", "trưa", "tư", "tươi", "ty", "uy", "vai", "vay", "vây", "ve", "vô", "vôi",
    "vui", "vua", "xây", "xe", "xôi", "xu", "xua", "xui", "xưa", "y", "yêu", "kilo", "gói",
}

# Toneless Vietnamese loan words explicitly produced by MVN_PRE_PHRASE_MAP / allowed in restored loans
_RESTORED_TONELESS_ALLOWED = {
    "đăng", "công", "văn", "quốc", "lực", "tổng", "chính", "đề", "phòng", "an", "ban",
    "sinh", "thu", "hàng", "giao", "tai", "du", "nông", "thi",
}

# Capitalized Vietnamese proper-noun syllables that collide with native MVN lowercase words
VI_PROPER_CAPS = {"La", "Châu", "Cai", "Lai", "Cao", "Nam", "Đông", "Tây", "Trung", "Bắc", "Sơn", "Yên", "Giang", "Quang"}

_TOKEN_RE = re.compile(r"([^\W_]+|\W+|_)", re.UNICODE)

_MVN_ONSET_PAT = "|".join(re.escape(k) for k, _ in MVN_TO_RPA_ONSETS)
_MVN_RHYME_PAT = "|".join(re.escape(k) for k, _ in MVN_TO_RPA_RHYMES)
_MVN_SYL_RE = re.compile(rf"^({_MVN_ONSET_PAT})?({_MVN_RHYME_PAT})([klrsvxz])?$")

_RPA_ONSET_PAT = "|".join(re.escape(k) for k, _ in RPA_TO_MVN_ONSETS)
_RPA_RHYME_PAT = "|".join(re.escape(k) for k, _ in RPA_TO_MVN_RHYMES)
_RPA_SYL_RE = re.compile(rf"^({_RPA_ONSET_PAT})?({_RPA_RHYME_PAT})([bjvsgmd])?$")

_MVN_ONSET_MAP = dict(MVN_TO_RPA_ONSETS)
_MVN_RHYME_MAP = dict(MVN_TO_RPA_RHYMES)
_RPA_ONSET_MAP = dict(RPA_TO_MVN_ONSETS)
_RPA_RHYME_MAP = dict(RPA_TO_MVN_RHYMES)

# Context-gated xar -> xã & cir -> kilo patterns
_XAR_ADMIN_PREFIX_RE = re.compile(
    r"\b(ủy\s+ban|ubnd|ubpx|công\s+an|canr\s+bôv|cán\s+bộ|y\s+tế|hôiv\s+pox\s+niêv|"
    r"hôiv\s+nông\s+dân|chinhr?\s+quyền|chủ\s+tịch|địa\s+bàn|thị|cấp|toàn|các|"
    r"đoanx|tsar|hâur|ntơưv|đrâuv|nhoz|trôngx|chor|têx|ntâu|luz|thax\s+tsav|muk|txix|sâuv|\d+)\s+xar\b",
    re.I,
)
_XAR_ADJ_RE = re.compile(r"\bxar(?=\s+nhoz\s+siêz\b)", re.I)
_XAR_PLACE_RE = re.compile(r"\bxar\s+([^\W\d_]+(?:\s+[^\W\d_]+)?)")

_VI_WEIGHT_CTX_RE = re.compile(r"(?:\b(?:cân|kilô|kilo|ki-lô|tạ|tấn|lạng|ký)\b|\d\s*kg\b|\bkg\b)", re.I)
_CIR_WEIGHT_NUM_RE = re.compile(
    r"\b(\d+(?:[.,-]\d+)?(?:\s+(?:puôk?|pua[sk]?|cxênhz))?|"
    r"(?:iz|oz|pêz|plâuz|tsiz|trâu|sha|ziv|chuôx|câuv|ntâu|pêk\s+tsơưs)(?:\s+(?:puôk?|pua[sk]?|cxênhz))?|"
    r"puôk?|pua[sk]?|cxênhz)\s+cir\b(?!\s+(?:cua|chuô)\b)",
    re.I,
)
_CIR_PRICE_IZ_RE = re.compile(r"\b(grêk?\b[^.!?\n]{0,45}?\biz\s+)cir\b", re.I)
_CIR_HOWMANY_RE = re.compile(r"\b(pêk\s+tsơưs(?:\s+iz)?\s+)cir\b", re.I)

_XAR_NON_XA_PREV = {
    "zuôr", "đhâu", "moz", "cur", "côx", "nưk", "pêz", "lơưr", "tsik", "tsi",
    "tsênhv", "tâuv", "pos", "tuv", "luôs", "thâuv", "râuz", "xuz", "tưz",
    "cux", "thiêx", "zuk", "lênhx",
}
_XAR_NON_XA_NEXT = {
    "hôiv", "viên", "đăng", "uô", "muk", "siv", "muôx", "pluôs", "zov",
    "tâu", "los", "lok", "tiêk", "trâu", "têx", "cov", "chiê", "heik", "seiz",
}

# Hard mangling / unconverted-MVN detector for s8d quality gate
_BAD_RPA_RE = re.compile(
    r"(?:\b(?:canr|kanv|bôv|npom|tsinhx|chinhz|chinhr|phongx|phôngx|vênhx|hôiv|lươngv|"
    r"ntouv|couv|venhx|huov|đăng\s+kiv|ủy\s+ban\s+xav|công\s+an\s+xav|y\s+tế\s+xav|"
    r"fem|phaus|chim|ntso|laud|ntsed|leed|tshid|sunday|"
    r"xyuj\s+xeeb|tswv\s+tsij|xeeb\s+huaj|pheem\s+sau|haj\s+hum|cim\s+civ|phaj\s+tav|"
    r"raj\s+riam|tshwv\s+liv|nooj\s+meej|zu\s+lij|yob\s+thoob)\b)",
    re.I,
)
_UNCONV_MVN_RE = re.compile(r"\b[^\W\d_]*[ơưâêôăđ][^\W\d_]*\b", re.I)


def has_vi_tone(tok: str) -> bool:
    return any(ch in VI_TONE_MARKS for ch in unicodedata.normalize("NFD", tok))


def _is_acronym(tok: str) -> bool:
    return len(tok) >= 2 and sum(ch.isupper() for ch in tok) >= 2


def _match_case(src: str, dst: str) -> str:
    if not dst:
        return dst
    if src.isupper() and len(src) > 1:
        return dst.upper()
    if src[:1].isupper() and not dst[:1].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def _match_phrase_case(src: str, dst: str) -> str:
    if not dst or not src:
        return dst
    if src[:1].isupper() and not dst[:1].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def _extract_vi_cap_names(vi_context: str | None) -> set[str]:
    """Capitalized tokens appearing in vi_context (proper nouns / clan / place names to preserve verbatim)."""
    if not vi_context:
        return set()
    nfc = unicodedata.normalize("NFC", vi_context)
    caps = set()
    for m in re.finditer(r"[^\W_]+", nfc):
        w = m.group(0)
        if w[:1].isupper() and w.isalpha():
            caps.add(w)
    return caps


def mvn_syllable_to_rpa(
    tok: str,
    vi_tokens: set[str] | None = None,
    vi_cap_names: set[str] | None = None,
    sent_init: bool = False,
) -> str:
    """Convert a single MVN 206-CP token to RPA. Returns tok unchanged if non-MVN / VI loan / acronym / proper name."""
    nfc = unicodedata.normalize("NFC", tok)
    if not nfc or not nfc.isalpha():
        return tok
    if _is_acronym(nfc) or has_vi_tone(nfc) or nfc in VI_PROPER_CAPS:
        return tok
    low = nfc.casefold()
    # Preserve proper names that appear capitalized in Vietnamese context (except Hmôngz -> Hmoob)
    if (not sent_init) and nfc[:1].isupper() and vi_cap_names and (nfc in vi_cap_names) and low != "hmôngz":
        return tok
    if low in MVN_TO_RPA_EXCEPTIONS:
        return _match_case(nfc, MVN_TO_RPA_EXCEPTIONS[low])
    if low in GLOBAL_TECH_LOANS:
        return tok
    # Context-gate VI_TONELESS_LOANS (e.g. "kênh", "mông") ONLY when vi_context actually contains that loanword!
    if vi_tokens is not None and low in VI_TONELESS_LOANS and low in vi_tokens:
        return tok
    # Preserve verbatim Vietnamese loanwords present in vi_context (unless clearly native MVN function/content word)
    if vi_tokens and low in vi_tokens and (not low[-1:] in "klrsvxz") and low not in {
        "no", "co", "li", "so", "uô", "jông", "shông", "ntông", "chiê", "châu", "tâu",
        "cơư", "qơư", "buô", "trâu", "hli", "bê", "pư", "mê", "lô", "tuô", "khuô", "ntâu",
        "kênh", "mông", "hang", "sang", "tay", "sau", "thu",
    }:
        return tok
    m = _MVN_SYL_RE.match(low)
    if not m:
        return tok
    onset, rhyme, tone = m.group(1) or "", m.group(2), m.group(3) or ""
    rpa = _MVN_ONSET_MAP.get(onset, onset) + _MVN_RHYME_MAP[rhyme] + MVN_TO_RPA_TONE[tone]
    return _match_case(nfc, rpa)


def rpa_syllable_to_mvn(tok: str, vi_tokens: set[str] | None = None) -> str:
    """Convert a single RPA token to MVN 206-CP. Utility/audit verification only — NEVER rewrite training targets."""
    nfc = unicodedata.normalize("NFC", tok)
    if not nfc or not nfc.isalpha():
        return tok
    if _is_acronym(nfc) or has_vi_tone(nfc) or nfc in VI_PROPER_CAPS:
        return tok
    low = nfc.casefold()
    if low in RPA_TO_MVN_EXCEPTIONS:
        return _match_case(nfc, RPA_TO_MVN_EXCEPTIONS[low])
    if low in GLOBAL_TECH_LOANS:
        return tok
    if low in VI_TONELESS_LOANS and (vi_tokens is None or low in vi_tokens):
        return tok
    if vi_tokens and low in vi_tokens:
        return tok
    m = _RPA_SYL_RE.match(low)
    if not m:
        return tok
    onset, rhyme, tone = m.group(1) or "", m.group(2), m.group(3) or ""
    mvn = _RPA_ONSET_MAP.get(onset, onset) + _RPA_RHYME_MAP[rhyme] + RPA_TO_MVN_TONE[tone]
    return _match_case(nfc, mvn)


def _apply_context_xar_cir(nfc: str, vi_context: str | None, protect=None) -> str:
    """Context-gated restoration of xar->xã and cir->kilo BEFORE syllable conversion (never touches xar='muốn' or cir='khu vực 1')."""
    def _wrap(val: str) -> str:
        return protect(val) if protect is not None else val

    # 1. xar -> xã ONLY in verified admin prefixes/phrases or xar <PlaceName>, AND when vi_context validates 'xã'
    vi_has_xa = (vi_context is None) or bool(re.search(r"\bxã\b", vi_context, re.I))
    if vi_has_xa:
        nfc = _XAR_ADMIN_PREFIX_RE.sub(lambda m: m.group(1) + " " + _wrap("xã"), nfc)
        nfc = _XAR_ADJ_RE.sub(lambda m: _wrap(_match_case(m.group(0), "xã")), nfc)
        def _rep_xar_place(m: re.Match) -> str:
            place = m.group(1)
            tok0 = place.split()[0]
            if not tok0[:1].isupper():
                return m.group(0)
            if tok0 in {"Cur", "Côx", "Nưk", "Pêz", "Lơưr", "Nhoz", "Pox", "Tix"}:
                return m.group(0)
            if vi_context is None or re.search(rf"\b{re.escape(tok0)}\b", vi_context):
                return _wrap(_match_case(m.group(0).split()[0], "xã")) + " " + place
            return m.group(0)
        nfc = _XAR_PLACE_RE.sub(_rep_xar_place, nfc)
        # Surgical local-context fallback: when vi_context explicitly contains 'xã' AND lacks MVN verb/approx senses,
        # restore remaining standalone 'xar' -> 'xã' ONLY when local preceding/following MVN tokens are NOT verb/approx/illness frames.
        if vi_context is not None and not re.search(
            r"\b(?:muốn|nghĩ|mong|định|tính|cho\s+rằng|xem\s+xét|khoảng|cỡ|gần|cận|quyết\s+tâm|tai\s+biến|tưởng|ngờ|ước|dự\s+định)\b",
            vi_context,
            re.I,
        ):
            def _rep_standalone_xar(m: re.Match) -> str:
                before = nfc[: m.start()]
                after = nfc[m.end() :]
                prev_m = re.search(r"([^\W_]+)\s*$", before)
                next_m = re.match(r"^\s*([^\W_]+)", after)
                prev_w = prev_m.group(1).casefold() if prev_m else ""
                next_w = next_m.group(1).casefold() if next_m else ""
                if prev_w in _XAR_NON_XA_PREV:
                    return m.group(0)
                if next_w in _XAR_NON_XA_NEXT or (next_w and next_w[0].isdigit()):
                    return m.group(0)
                return _wrap(_match_case(m.group(0), "xã"))

            nfc = re.sub(r"\bxar\b(?!\s+hôiv\b)", _rep_standalone_xar, nfc, flags=re.I)

    # 2. cir -> kilo ONLY in weight context when vi_context validates cân/kg/kilo/tạ/tấn/lạng/ký
    vi_has_wt = (vi_context is None) or bool(_VI_WEIGHT_CTX_RE.search(vi_context))
    if vi_has_wt:
        nfc = _CIR_WEIGHT_NUM_RE.sub(lambda m: m.group(1) + " " + _wrap("kilo"), nfc)
        nfc = _CIR_PRICE_IZ_RE.sub(lambda m: m.group(1) + _wrap("kilo"), nfc)
        nfc = _CIR_HOWMANY_RE.sub(lambda m: m.group(1) + _wrap("kilo"), nfc)
    return nfc


_PROTECT_SPLIT_RE = re.compile("(\uE000[0-9]+\uE001)")


def mvn_to_rpa_text(text: str, vi_context: str | None = None) -> str:
    """Convert an MVN 206-CP sentence/paragraph to RPA while preserving numbers, punctuation, acronyms, names & VI loans."""
    if not text:
        return text
    nfc = unicodedata.normalize("NFC", text)
    for rx, rep in MVN_COMPOUND_SPLITTERS:
        nfc = rx.sub(lambda m, r=rep: _match_phrase_case(m.group(0), r), nfc)

    spans: list[str] = []
    def _protect(val: str) -> str:
        idx = len(spans)
        spans.append(val)
        return f"\uE000{idx}\uE001"

    # 1. Context-gated xar -> xã & cir -> kilo restorations BEFORE MVN_PRE_PHRASE_MAP so prefix cues stay readable
    nfc = _apply_context_xar_cir(nfc, vi_context, protect=_protect)

    # 2. Restore multi-word MVN Sino-Vietnamese loanwords & verified idioms, protecting emitted tokens from re-conversion
    for rx, rep in MVN_PRE_PHRASE_MAP:
        nfc = rx.sub(lambda m, r=rep: _protect(_match_phrase_case(m.group(0), r)), nfc)
    for rx, rep, ctx_rx in MVN_CONTEXT_PHRASE_MAP:
        if vi_context is None or ctx_rx.search(vi_context):
            nfc = rx.sub(lambda m, r=rep: _protect(_match_phrase_case(m.group(0), r)), nfc)

    vi_tokens = None
    vi_cap_names = None
    if vi_context:
        vi_nfc = unicodedata.normalize("NFC", vi_context)
        vi_tokens = {m.group(0).casefold() for m in re.finditer(r"[^\W_]+", vi_nfc)}
        vi_cap_names = _extract_vi_cap_names(vi_nfc)

    out = []
    sent_init = True
    for chunk in _PROTECT_SPLIT_RE.split(nfc):
        if not chunk:
            continue
        if chunk.startswith("\uE000") and chunk.endswith("\uE001"):
            out.append(spans[int(chunk[1:-1])])
            sent_init = False
            continue
        parts = _TOKEN_RE.findall(chunk)
        for i, p in enumerate(parts):
            # Preserve multi-word Vietnamese loan collocations like "bê tông"
            if p.casefold() == "bê" and i + 2 < len(parts) and parts[i + 2].casefold() == "tông":
                out.append(p)
                sent_init = False
                continue
            if p.isalpha():
                out.append(mvn_syllable_to_rpa(p, vi_tokens=vi_tokens, vi_cap_names=vi_cap_names, sent_init=sent_init))
                sent_init = False
            else:
                out.append(p)
                if any(ch in ".!?:;\n" for ch in p):
                    sent_init = True
    return "".join(out)


def rpa_to_mvn_text(text: str, vi_context: str | None = None) -> str:
    """Convert an RPA text to MVN 206-CP. Utility/audit verification only — NEVER rewrite training targets."""
    if not text:
        return text
    vi_tokens = None
    if vi_context:
        vi_tokens = {m.group(0).casefold() for m in re.finditer(r"[^\W_]+", unicodedata.normalize("NFC", vi_context))}
    nfc = unicodedata.normalize("NFC", text)
    parts = _TOKEN_RE.findall(nfc)
    return "".join(rpa_syllable_to_mvn(p, vi_tokens=vi_tokens) if p.isalpha() else p for p in parts)


def find_rpa_mangles(rpa_text: str, vi_text: str | None = None) -> list[str]:
    """Hard quality gate for s8d: returns list of mangle/leftover-MVN reasons ([] = clean RPA)."""
    hits: list[str] = []
    rpa_nfc = unicodedata.normalize("NFC", rpa_text or "")
    vi_nfc = unicodedata.normalize("NFC", vi_text or "")
    m = _BAD_RPA_RE.search(rpa_nfc)
    if m:
        hits.append(f"banned_mangle:{m.group(0)}")
    vi_lows = {x.group(0).casefold() for x in re.finditer(r"[^\W_]+", vi_nfc)}

    # Check false loanword restorations ('gói', 'kilo', 'xã')
    if vi_text:
        if re.search(r"\bgói\b", rpa_nfc, re.I) and not re.search(r"\b(?:gói|hộp|túi|bao)\b", vi_nfc, re.I):
            hits.append("false_restore_goi")
        if re.search(r"\bkilo\b", rpa_nfc, re.I) and not _VI_WEIGHT_CTX_RE.search(vi_nfc):
            hits.append("false_restore_kilo")
        if _VI_WEIGHT_CTX_RE.search(vi_nfc):
            m_kg = re.search(
                r"\b(?:\d+(?:[.,-]\d+)?|ib|ob|peb|plaub|tsib|rau|xya|yim|cuaj|kaum|pua[s]?|txheeb)\s+kiv\b",
                rpa_nfc,
                re.I,
            )
            if m_kg:
                hits.append(f"unrestored_kilo:{m_kg.group(0)}")
        if re.search(r"\bxã\b", rpa_nfc, re.I) and not re.search(r"\bxã\b", vi_nfc, re.I):
            hits.append("false_restore_xa")
    if re.search(
        r"\b(?:kuv|koj|nws|lawv|leej\s+twg|tus\s+twg|tseem|tsis|yuav|dhau|pos|mob)\s+xã\b"
        r"|\bxã\s+(?:pluag|\d+%)\b",
        rpa_nfc,
        re.I,
    ):
        hits.append("xar_verb_as_xa")
    if re.search(r"\bpeb\s+xã\b", rpa_nfc, re.I) and (
        not vi_text or not re.search(r"\bxã\s+(?:chúng\s+tôi|chúng\s+ta|ta|mình)\b", vi_nfc, re.I)
    ):
        hits.append("xar_verb_as_xa:peb_xa")

    # Hard rejection for unconverted MVN diacritic tokens (ơưâêôăđ) not carrying VI tone or in vi_lows/restored
    for um in _UNCONV_MVN_RE.finditer(rpa_nfc):
        tok = um.group(0)
        low = tok.casefold()
        if not has_vi_tone(tok) and low not in vi_lows and low not in _RESTORED_TONELESS_ALLOWED:
            hits.append(f"unconverted_mvn:{tok}")
            break

    # Reject Vietnamese b-/g- syllables accidentally mangled into np*/nk* (preserve authentic RPA 'npe' = name)
    for m_np in re.finditer(r"\b(npa|npo|npi|npu|nka|nke|nko|nki|nku)\b", rpa_nfc, re.I):
        hits.append(f"mangled_vi_np_nk:{m_np.group(0)}")
        break

    # Every non-VI, non-acronym alpha token MUST have zero MVN-only codas and be valid RPA syllable shape!
    for raw in re.findall(r"[^\W_]+", rpa_nfc):
        if not raw.isalpha() or has_vi_tone(raw) or _is_acronym(raw):
            continue
        low = raw.casefold()
        if low in vi_lows or low in GLOBAL_TECH_LOANS or low in _RESTORED_TONELESS_ALLOWED:
            continue
        if low == "kilo" and vi_text and _VI_WEIGHT_CTX_RE.search(vi_nfc):
            continue
        if low in {"m", "h", "g", "l", "usd", "kg", "km", "cm", "mm", "ha"}:
            continue
        if low[-1:] in "zxkr" and len(low) >= 2:
            hits.append(f"leftover_mvn_coda:{raw}")
            break
        if not _RPA_SYL_RE.match(low):
            hits.append(f"unconverted_non_rpa:{raw}")
            break

    # Check mangled proper names (capitalized mid-sentence token that wasn't in VI but its MVN reverse IS in VI)
    if vi_text:
        for m_tok in re.finditer(r"[^\W_]+", rpa_nfc):
            raw = m_tok.group(0)
            if not raw.isalpha() or m_tok.start() == 0:
                continue
            if re.match(r"^(?:Np|Nk|Ch|Qh|Tx|Ts|Xy)[a-z]+$", raw) and raw.casefold() not in vi_lows:
                back = rpa_syllable_to_mvn(raw)
                if back != raw and re.search(rf"\b{re.escape(back)}\b", vi_nfc):
                    hits.append(f"proper_noun_mangled:{back}->{raw}")
                    break
    return hits


# ==============================================================================
# Verified Self-Test (>= 90 exact MVN -> RPA pairs + PDF-verified cases + loan & context guards)
# ==============================================================================
VERIFIED_PAIRS = [
    ("kêiz", "qaib"),
    ("qơư", "chaw"),
    ("nhuôs", "nyuag"),
    ("cơư", "kaw"),
    ("đêx", "dej"),
    ("pêz", "peb"),
    ("côx", "koj"),
    ("cur", "kuv"),
    ("lơưr", "lawv"),
    ("nhoz", "nyob"),
    ("jông", "zoo"),
    ("shông", "xyoo"),
    ("luz", "lub"),
    ("muk", "mus"),
    ("tsik", "tsis"),
    ("tsi", "tsis"),
    ("nênhs", "neeg"),
    ("mnôngs", "mloog"),
    ("tuôs", "tuag"),
    ("muôs", "muag"),
    ("niêv", "niam"),
    ("lơưv", "lawm"),
    ("thâuv", "thaum"),
    ("pov", "pom"),
    ("ziv", "yim"),
    ("blâuv", "nplaum"),
    ("trôngx", "rooj"),
    ("trơưk", "raws"),
    ("nzuôr", "ntxuav"),
    ("hlơưr", "hlawv"),
    ("zôngx", "yooj"),
    ("saz xik", "sab xis"),
    ("saz lâus", "sab laug"),
    ("kror", "qhov"),
    ("Hmôngz", "Hmoob"),
    ("uô", "ua"),
    ("txir", "txiv"),
    ("hêik", "hais"),
    ("seiz", "saib"),
    ("đros", "nrog"),
    ("têk", "tes"),
    ("tsêr", "tsev"),
    ("hnuz", "hnub"),
    ("thiêz", "thiab"),
    ("siêz", "siab"),
    ("nhiêx", "nyiaj"),
    ("câuv", "kaum"),
    ("cxênhz", "txheeb"),
    ("blêx", "nplej"),
    ("buô", "npua"),
    ("nxeik", "ntxhais"),
    ("plaz", "plab"),
    ("chox", "coj"),
    ("zos", "yog"),
    ("iz", "ib"),
    ("oz", "ob"),
    ("plâuz", "plaub"),
    ("tsiz", "tsib"),
    ("trâu", "rau"),
    ("chuôx", "cuaj"),
    ("yiêz", "tshiab"),
    ("yuôx", "tshuaj"),
    ("grê", "nqe"),
    ("kuz", "qub"),
    # New P0-3 PDF-verified cases (6ruel2.pdf & e6mr0c.pdf)
    ("ntơưl", "ntawd"),
    ("lâul", "laus"),
    ("lênhl", "leeg"),
    ("njêl", "ntses"),
    ("lul", "lus"),
    ("nênhl", "nees"),
    ("ok", "os"),
    ("fêv", "phem"),
    ("phâuk", "faus"),
    ("qiv", "qiv"),
    ("njo", "nco"),
    ("njêr", "ntsev"),
    ("phang", "phaa"),
    ("đăngk", "daas"),
    ("lengx", "leej"),
    ("nhưngz", "nywb"),
    # Gun phrases vs xar verb vs admin xar
    ("traz fov", "raj phom"),
    ("fov hmôngz", "phom Hmoob"),
    ("yuôx fov", "tshuaj phom"),
    ("cur xar muk", "kuv xav mus"),
    ("zuôr xar 200m", "yuav xav 200m"),
    ("Ủy ban xar", "Ủy ban xã"),
    ("Công an xar", "Công an xã"),
    ("canr bôv xar", "cán bộ xã"),
    ("hâur xar", "hauv xã"),
    # Sino-VI loan restorations
    ("canr bôv", "cán bộ"),
    ("đăng cir", "đăng ký"),
    ("Côx hôiv", "Quốc hội"),
    ("kinh têr", "kinh tế"),
    ("lưx lươngv", "lực lượng"),
    ("vênhx huôv", "văn hóa"),
    ("shux xênhz", "học sinh"),
    ("tsưr tsix", "tổ chức"),
    ("xênhz huôx", "sinh hoạt"),
    ("fênhv sâu", "thu nhập"),
    ("hax huv", "hàng hóa"),
    ("câuk mov", "kaus mom"),
]


def run_self_test(verbose: bool = True) -> None:
    fails = 0
    for mvn, expected_rpa in VERIFIED_PAIRS:
        got_rpa = mvn_to_rpa_text(mvn)
        if got_rpa != expected_rpa:
            fails += 1
            print(f"FAIL MVN->RPA: {mvn!r} -> {got_rpa!r} (expected {expected_rpa!r})")

    # Full sentence loanword, acronym, proper-name, context-gated xar/cir/VI_TONELESS_LOANS, and digit preservation tests
    s1_vi = "Bạn mang CCCD và VNeID ra Công an xã đăng ký tạm trú ngày 15/03/2026."
    s1 = mvn_to_rpa_text("Côx chox CCCD thiêz VNeID muk Công an xã đăng cir tạm trú hnuz 15/03/2026.", vi_context=s1_vi)
    for keep in ("CCCD", "VNeID", "Công an xã", "đăng ký", "tạm trú", "15/03/2026"):
        if keep not in s1:
            fails += 1
            print(f"FAIL LOAN PRESERVE: {keep!r} missing in {s1!r}")
    if find_rpa_mangles(s1, s1_vi):
        fails += 1
        print(f"FAIL MANGLE S1: {find_rpa_mangles(s1, s1_vi)} in {s1!r}")

    s2_vi = "Cán bộ xã và Ủy ban xã nhắc bà con nhớ không đưa mã OTP cho kẻ xấu!"
    s2 = mvn_to_rpa_text("Canr bôv xar thiêz Ủy ban xar hêik pox nhuôs njo tsi cxoz muôz mã OTP trâu nênhs fêv!", vi_context=s2_vi)
    for keep in ("Cán bộ xã", "Ủy ban xã", "nco", "mã OTP", "phem"):
        if keep not in s2:
            fails += 1
            print(f"FAIL S2 EXPECT {keep!r} in {s2!r}")
    if find_rpa_mangles(s2, s2_vi):
        fails += 1
        print(f"FAIL MANGLE S2: {find_rpa_mangles(s2, s2_vi)} in {s2!r}")

    s3_vi = "Anh Giàng A Páo mua 20 cân gạo nếp ở Mộc Châu."
    s3 = mvn_to_rpa_text("Tix lâus Giàng A Páo zuôr 20 cir cxur blâuv ntơưv Mộc Châu.", vi_context=s3_vi)
    for keep in ("Giàng A Páo", "20 kilo", "txhuv nplaum", "Mộc Châu"):
        if keep not in s3:
            fails += 1
            print(f"FAIL S3 EXPECT {keep!r} in {s3!r}")
    if find_rpa_mangles(s3, s3_vi):
        fails += 1
        print(f"FAIL MANGLE S3: {find_rpa_mangles(s3, s3_vi)} in {s3!r}")

    s4_vi = "Chị Lý Thị Mây ở xóm Lũng Cú đi báo Công an xã về Giàng A Mua."
    s4 = mvn_to_rpa_text("Niêv lâul Lý Thị Mây nhoz jok Lũng Cú muk hêik Công an xã lok Giàng A Mua.", vi_context=s4_vi)
    for keep in ("Lý Thị Mây", "Lũng Cú", "Công an xã", "Giàng A Mua"):
        if keep not in s4:
            fails += 1
            print(f"FAIL S4 EXPECT {keep!r} in {s4!r}")
    if find_rpa_mangles(s4, s4_vi):
        fails += 1
        print(f"FAIL MANGLE S4: {find_rpa_mangles(s4, s4_vi)} in {s4!r}")

    # P0-3 regression checks: mixed xar (muốn + xã), non-weight cir, gun traz fov, context-gated 'kênh'/'mông'
    s5_vi = "Ai muốn đi làm việc ở nước ngoài thì đăng ký tại Ủy ban xã."
    s5 = mvn_to_rpa_text("Lênhx tưs xar muk uô hâux lưv saz đrâuv têz qơưk mak đăng cir ntơưv Ủy ban xar.", vi_context=s5_vi)
    if "Leej twg xav mus" not in s5 or "Ủy ban xã" not in s5 or find_rpa_mangles(s5, s5_vi):
        fails += 1
        print(f"FAIL S5 MIXED XAR: {s5!r} mangles={find_rpa_mangles(s5, s5_vi)}")

    s6_vi = "Quyết định đã được Viện Kiểm sát khu vực 1 phê chuẩn."
    s6 = mvn_to_rpa_text("Cuêz tinhv tưz tâu Viện Kiểm sát thax tsav 1 cir phê chuẩn.", vi_context=s6_vi)
    if "kilo" in s6 or "ký" in s6 or find_rpa_mangles(s6, s6_vi):
        fails += 1
        print(f"FAIL S6 NON-WEIGHT CIR: {s6!r} mangles={find_rpa_mangles(s6, s6_vi)}")

    s9_vi = "Kinh tế, xã hội phát triển giúp nhiều người muốn mở rộng làm ăn và đăng ký hợp đồng."
    s9 = mvn_to_rpa_text("Kinh têr, xar hôiv huôv tsar paz ntâu nênhs xar uô nox thiêz đăng cir hợp đồng.", vi_context=s9_vi)
    if "xã hội" not in s9 or "xav hội" in s9 or "xav ua" not in s9 or "đăng ký" not in s9 or find_rpa_mangles(s9, s9_vi):
        fails += 1
        print(f"FAIL S9 XAR HOIV: {s9!r} mangles={find_rpa_mangles(s9, s9_vi)}")

    s10_vi = "Công trình được cơ quan nhà nước có thẩm quyền phê duyệt."
    s10 = mvn_to_rpa_text("Côngz trinhx tâu cơ quan têz qơưk muôx vax huôv cir.", vi_context=s10_vi)
    if "ký" in s10 or find_rpa_mangles(s10, s10_vi):
        fails += 1
        print(f"FAIL S10 VAX HUOV CIR: {s10!r} mangles={find_rpa_mangles(s10, s10_vi)}")

    s11_vi = "20 xã, Hội Nông dân xã, Chính quyền xã, thị trấn, xã, bản cùng tham gia."
    s11 = mvn_to_rpa_text("20 xar, Hôiv Nông dân xar, Chinhr quyền xar, thị trấn, xar, jok đros uô.", vi_context=s11_vi)
    if "xav" in s11 or "20 xã" not in s11 or "Hội Nông dân xã" not in s11 or find_rpa_mangles(s11, s11_vi):
        fails += 1
        print(f"FAIL S11 XAR->XA STANDALONE: {s11!r} mangles={find_rpa_mangles(s11, s11_vi)}")

    s12_vi = "Tôi muốn đăng ký tạm trú tại công an xã, có gần 19% hộ cận nghèo ở thị xã Buôn Hồ."
    s12 = mvn_to_rpa_text(
        "Cur xar đăng cir tạm trú nhoz công an xar, muôx zuôr xar 19% chuôz zis zuôr xar pluôs ntơưv thị xar Buôn Hồ.",
        vi_context=s12_vi,
    )
    if (
        "Kuv xav đăng ký" not in s12
        or "công an xã" not in s12
        or "yuav xav 19%" not in s12
        or "yuav xav pluag" not in s12
        or "thị xã Buôn Hồ" not in s12
        or find_rpa_mangles(s12, s12_vi)
    ):
        fails += 1
        print(f"FAIL S12 MIXED XAR/XA: {s12!r} mangles={find_rpa_mangles(s12, s12_vi)}")

    s13_vi = "Tôi mua hai cân rau, một cân cá, 20-30kg bọ xít, 3 tạ lợn và 1 tấn phân."
    s13 = mvn_to_rpa_text(
        "Cur zuôr oz cir jâuz, iz cir njêl, 20-30 cir kab raus, 3 puôk cir buô thiêz 1 cxênhz cir chiv.",
        vi_context=s13_vi,
    )
    if (
        "ob kilo" not in s13
        or "ib kilo" not in s13
        or "20-30 kilo" not in s13
        or "3 puas kilo" not in s13
        or "1 txheeb kilo" not in s13
        or "kiv" in s13
        or find_rpa_mangles(s13, s13_vi)
    ):
        fails += 1
        print(f"FAIL S13 MULTI CIR->KILO: {s13!r} mangles={find_rpa_mangles(s13, s13_vi)}")

    s7_vi = "Người dân tự giác giao nộp súng kíp Mông và súng tự chế cho Công an xã."
    s7 = mvn_to_rpa_text("Pêx xênhv chiv chir chox xa fov hmôngz thiêz traz fov chiv chir uô trâu Công an xã.", vi_context=s7_vi)
    if "gói" in s7 or "phom Hmoob" not in s7 or "raj phom" not in s7 or find_rpa_mangles(s7, s7_vi):
        fails += 1
        print(f"FAIL S7 GUN PHOM: {s7!r} mangles={find_rpa_mangles(s7, s7_vi)}")

    s8_vi = "Bà chia sẻ: Chúng tôi đang thực hiện tốt công tác phòng chống."
    s8 = mvn_to_rpa_text("Pos faib kênh: Pêz tsênhv uô jông côngz xưv phax tar.", vi_context=s8_vi)
    if "kênh" in s8 or "phaj tav" in s8 or find_rpa_mangles(s8, s8_vi):
        fails += 1
        print(f"FAIL S8 CONTEXT GATE: {s8!r} mangles={find_rpa_mangles(s8, s8_vi)}")

    # Negative tests: find_rpa_mangles MUST catch all 11 unconverted MVN tokens + Island
    for bad_tok in ("sixhơưv", "hâuxlưv", "tinhv", "canhv", "nanv", "tyv", "đhau", "taztov", "kria", "ties", "Island"):
        mg = find_rpa_mangles(f"Kuv pom {bad_tok} lawm.", "Tôi thấy rồi.")
        if not mg:
            fails += 1
            print(f"FAIL NEGATIVE GATE: {bad_tok!r} was NOT caught by find_rpa_mangles!")

    if verbose:
        print(f"rpa_mvn_phonetic self-test: {len(VERIFIED_PAIRS)}/{len(VERIFIED_PAIRS)} MVN->RPA pairs, {fails} failure(s)")
        print(f"  Sample 1: {s1}")
        print(f"  Sample 2: {s2}")
        print(f"  Sample 5: {s5}")
        print(f"  Sample 7: {s7}")
    assert fails == 0, f"rpa_mvn_phonetic self-test failed with {fails} errors!"


if __name__ == "__main__":
    run_self_test(verbose=True)
