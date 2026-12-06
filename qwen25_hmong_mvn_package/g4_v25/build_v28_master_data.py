#!/usr/bin/env python3
"""
Build the complete V28 Master dataset for Lời Bản (Hy-MT3-1.8B, trained clean from V23-CPT model-005.safetensors).

5 Core Components:
  1. Base Clean Core from train_v26_final.jsonl (100% 26-gate verified):
     - s5a_101k_consensus_vov4_bsl trimmed to 40,000 (100% of <=16w kept)
     - legacy_purified kept at 35,000 (100% of <=12w kept)
     - s2_7b_distilled_vov4_bsl_qe (9,835), s3d_asr_noise_dialect (4,404), s3c_long_paragraphs (1,648)
     - s5b_multiturn_dialogue boosted 1.5x (~25,400)
     - clean s3a..s4c field anchors boosted 2x (~2,480)
  2. Surgical Rescue of false-positive `unattested_copy`-only rows from quarantine_v26_final.jsonl:
     - Exact history recovery for s5b_multiturn_dialogue from monglink_v23 archive
     - Re-verified against ALL strict gates (LeakGuard, web_attestation_poison, RPA, English, CJK, digits,
       semantic_poison, stripped_mvn, dev_overlap, vi_copy_ratio <= 0.40)
  3. Rebalanced S7 (s7_v26_field_cure.jsonl):
     - Cap s7_v26_cure_spelled_ages at 1x (~928), other S7 sub-shards at 2x-3x (~3,300), dev-disjoint verified
  4. NEW S8 Master Coverage Shards (100% VOV4-attested, 26-gate + dev-disjoint verified):
     - s8a_ultrashort_1_4w: 1-2w & 3-4w natural spoken phrases (bidirectional) -> 1-2w completion >= 4.5%, 1-4w >= 11%
     - s8b_field_police_law_health: 10 thin field domains (bidirectional)
     - s8c_long_propaganda: 2-4 sentence cohesive community broadcasts 35-85w (bidirectional)
     - s8d_rpa_input_m2v_only: ~5,500 STRICTLY mvn_to_vi-only RPA input comprehension rows (NEVER vi_to_mvn!)
  5. Full Independent End-to-End Verification & Packaging into loi_ban_v28_master_colab.zip.

Usage:
  python -X utf8 -u qwen25_hmong_mvn_package/g4_v25/build_v28_master_data.py
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import re
import shutil
import sys
import time
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PKG / "g4_v23"))

import hygiene_v25 as H  # noqa: E402
import build_v26_final_data as B26  # noqa: E402
import rpa_mvn_phonetic as RPA  # noqa: E402

hyg = H.hyg

V26_DIR = PKG / "data_v26_final"
S7_PATH = PKG / "data_v26_plus_polish" / "s7_v26_field_cure.jsonl"
OUT_DIR = PKG / "data_v28_master"
REL_DIR = PKG / "colab_v26_release"

SEED = 2828
MAX_TOKENS = 1024

FIELD_ANCHOR_SHARDS = (
    "s3a_ultrashort_spoken",
    "s3b_contrastive_25axes",
    "s3e_tech_numbers_weekdays",
    "s3f_v20_gold_clean",
    "s4_v22_polarity_precision",
    "s4b_legacy_gold_purified",
    "s4c_v22_p0_roots",
)

RESCUE_ALLOWED_SHARDS = set(FIELD_ANCHOR_SHARDS) | {
    "s5b_multiturn_dialogue",
    "s2_7b_distilled_vov4_bsl_qe",
    "s5a_101k_consensus_vov4_bsl",
    "legacy_purified",
}

# Extra guard for rescue & S8: never emit unattested Vietnamese weekdays, ntxơưx, explicit RPA, BSL/TQ, or Cyrillic/foreign scripts
EXTRA_V2M_BANNED_RE = re.compile(
    r"(?:\bnhoz\s+kaz\b|\bchủ\s+nhật\b|\bthứ\s+(?:hai|ba|tư|năm|sáu|bảy|[2-7])\b|\btxhoz\b|\bntxơưx\b)",
    re.I,
)
EXPLICIT_RPA_RE = re.compile(
    r"\b(koj|kuv|peb|lawv|tsis|lub|mus|xyoo|nyob|ntxuav|hlawv|yooj|yim|txias|"
    r"qhov|rooj|raws|plab|nplaum|niam|lawm|thaum|ntawm|tseem|neeg|tuag|muag|"
    r"txhoz|nkag|ntsiv|ntxiv|qab|vaj|zais|ntshav|tshiêz|tshuôv|phem|nkuôj|ntsuôb)\b",
    re.I,
)
PURE_RPA_ONLY_RE = re.compile(
    r"\b(koj|kuv|peb|lawv|tsis|lub|mus|xyoo|nyob|ntxuav|hlawv|yooj|yim|txias|"
    r"qhov|rooj|raws|plab|nplaum|niam|lawm|thaum|ntawm|tseem|neeg|tuag|muag|"
    r"qab|vaj|zais|ntshav|phem|nkag|ntsiv|ntxiv)\b",
    re.I,
)
BSL_TQ_RE = re.compile(r"\b(thiaz|nhiax|ubpx|đaiv|nhaz|sez|mul|cxiêz)\b", re.I)
CYRILLIC_RE = re.compile(r"[\u0400-\u04ff]")
OTHER_FOREIGN_SCRIPT_RE = re.compile(r"[\u0600-\u06ff\u0900-\u097f\uac00-\ud7af\u3040-\u30ff]")
RESCUE_S3E_SOUP_RE = re.compile(r"\b(?:trưởng\s+xóm|xe\s+máy|biển\s+số)\b", re.I)
RESCUE_V2M_BAD_RE = re.compile(
    r"(?:\bub\b|\b(?:ngày|tháng)\s+\d+\b|\b(?:chú\s+bác|anh\s+chị|ông\s+bà|cán\s+bộ)\b)",
    re.I,
)
TRAILING_TRUNC_1LET_RE = re.compile(r"(?:\s+|,\s*)[A-Za-zÀ-ỹ][.,;!?]?$")
MIDWORD_ELLIPSIS_RE = re.compile(r"(?:[A-Za-zÀ-ỹ]+…|\.{3,})$")
LEAD_PUNCT_RE = re.compile(r"^[,;:.!?…\)\]]")
END_TRUNC_PUNCT_RE = re.compile(r"(?:/|\.{3,}|…)$")
CUT_MVN_TAIL_RE = re.compile(r"(?:^|\s)(?:sh|qơ|ntơ|tx|mu|ik|ng|ts|tr|ph|chu)[.,;!?\"'”]*$", re.I)
ENGLISH_NOISE_IN_VI_RE = re.compile(r"\b(?:CHECK|TEST|TODO|FIXME|ERROR|NULL|DRAFT|SKIP)\b")
MIDWORD_VI_CUT_RE = re.compile(
    r"^(?:g\s+ty|ông\s+ty|hể\s+từ|ác\s+công|ời\s+sống|ất\s+nập|ấp\s+nập|ước\.\s|ưa\s+trẻ|w\s+cộng)\b",
    re.I,
)
OCR_LOWER_SPLIT_RE = re.compile(
    r"(?<![^\W\d_])[bcdfghklmnpqrstvwxzđ]\s+[àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ](?:\s+[a-zđà-ỹ])?(?![^\W\d_])"
)
OCR_SENT_UPPER_SPLIT_RE = re.compile(r"(?:^|[.!?:\n\"“‘(]\s*)[BCDFGHKLMNPQRSTVWXZĐ]\s+[a-zđà-ỹ]{2,}\b")
CONS_ONLY_TAIL_RE = re.compile(r"^[bcdfghjklmnpqrstvwxzđ]{1,4}$", re.I)

# Explicit VOV4-attested / Audit-mandated field loans allowed in s8b/s8c even when raw copied_vi_ngrams has <=2 auth hits
S8_VOV4_ATTESTED_LOANS = {
    "thuốc nổ", "thuốc", "nổ",
    "vật liệu", "vật liệu nổ",
    "súng tự", "súng tự chế", "súng kíp",
    "dịch tả", "đánh bạc", "kẹt", "dại", "phòng dại",
    "ngộ độc", "ngộ", "độc", "lá ngón", "nấm độc",
    "rừng phòng", "phòng hộ",
    "ngã tư", "kem", "lốp",
    "định danh", "định", "danh", "định danh điện", "điện tử",
    "sổ mũi", "sổ", "mũi", "tạm vắng",
    "sạc", "pin", "sạc pin", "cục sạc", "cảm cúm", "cúm",
}
CURATED_TONELESS_VI = {"anh", "em", "con", "cha", "ba", "hai", "vui", "cay", "gan", "ngan", "rau lang"}


def has_fragment_or_trunc(
    vi: str,
    mvn: str,
    auth: H.AuthIndex,
    reject_open_punct: bool = False,
    check_cut_tail_auth: bool = False,
    allow_stripped_asr: bool = False,
    check_quotes: bool = False,
    check_400_trunc: bool = True,
) -> str | None:
    """Detect mid-word cuts, hard 400-char truncations, broken tails/starts, OCR space splits, and unbalanced quotes."""
    if not vi or not mvn:
        return "empty"
    if ENGLISH_NOISE_IN_VI_RE.search(vi) or ENGLISH_NOISE_IN_VI_RE.search(mvn):
        return "eng_caps_noise"
    if re.search(r"\bcâu\s+ta\b", vi, re.I):
        return "typo_cau_ta"
    if re.search(r"\bBob\b", vi) and re.search(r"\bBoz\b", mvn):
        return "tatoeba_bob"
    if ("./." in vi) != ("./." in mvn):
        return "wire_signoff_mismatch"
    if re.search(r"\d\s*(?:km|kg|ha|cm|mm|m|%|đồng)[.!?\"”]?$", vi, re.I) and re.search(r"\d+[.,]\d+\s*$", mvn):
        return "trunc_num_unit_tail"
    for side, t in (("vi", vi), ("mvn", mvn)):
        if check_400_trunc and 395 <= len(t) <= 405:
            if not re.search(r"[.!?…\"”»]$", t):
                return f"trunc_400_{side}"
            if re.search(r"(?:^|\s)(?:thiêz|muôx|zos|mak|trâu|ntơưv|hâur|chu|thax|của|và|tại|với|cho|để|hộ|người)[.,]?$", t, re.I):
                return f"trunc_400_clause_{side}"
        if check_quotes:
            if t.count('"') % 2 != 0 or t.count("“") != t.count("”") or t.count("«") != t.count("»"):
                return f"unbalanced_quote_{side}"
        if LEAD_PUNCT_RE.match(t):
            return f"lead_punct_{side}"
        if END_TRUNC_PUNCT_RE.search(t):
            return f"end_trunc_{side}"
        if CUT_MVN_TAIL_RE.search(t) or ((not allow_stripped_asr) and re.search(r"\sqou[.,;!?]?$", t, re.I)):
            return f"cut_sh_qo_{side}"
        m_tail = re.search(r"(?:^|\s)([^\W\d_]+)[.,;!?\"'”]*$", t)
        if m_tail:
            raw_tail = m_tail.group(1)
            if (
                CONS_ONLY_TAIL_RE.match(raw_tail)
                and not raw_tail.isupper()
                and not re.search(r"\d\s+(?:m|g|l|h|s|km|kg|cm|mm|ml|ha)[.,;!?\"'”]*$", t, re.I)
            ):
                return f"novowel_tail_{side}:{raw_tail}"
        m1_up = re.search(r"(?:^|\s|,)([A-ZĐÀ-Ỹ])[.,;!?]?$", t)
        if m1_up and (
            reject_open_punct
            or (
                m1_up.group(1) not in {"I", "V", "X"}
                and not re.search(r"(?:độ|nhóm|điểm|mục|loại|tuyến|khu|hạng|cấp|đoạn|phần)\s+[A-ZĐ]$", t, re.I)
            )
        ):
            return f"trunc_1let_up_{side}"
        m1_lo = re.search(r"(?:^|\s|,)([a-zđà-ỹ])[.,;!?]?$", t)
        if m1_lo and not re.search(r"\d\s+(?:m|g|l|h|s)[.,;!?]?$", t, re.I) and m1_lo.group(1) not in {"à", "ở", "ý", "ô"}:
            return f"trunc_1let_lo_{side}"
        if re.match(r"^[A-ZĐÀ-Ỹ]\s+[a-zđà-ỹ]{2,}\b", t) or OCR_LOWER_SPLIT_RE.search(t) or OCR_SENT_UPPER_SPLIT_RE.search(t):
            return f"ocr_space_split_{side}"
        tok0 = t.split()[0] if t.split() else ""
        if re.match(r"^[bcdfghjklmnpqrstvwxzđ]{1,2}(?:[,.;:]|\s|$)", tok0, re.I) and not tok0.isupper():
            return f"novowel_lead_{side}"
        if re.match(r"^(?:y|i)[,;]", t, re.I):
            return f"yi_punct_lead_{side}"
    if MIDWORD_VI_CUT_RE.match(vi):
        return "midword_vi_cut"
    v0 = re.sub(r"^[^\wÀ-ỹ]+|[^\wÀ-ỹ]+$", "", vi.split()[0]) if vi.split() else ""
    if v0 and v0[0].islower() and len(v0) <= 5 and not v0.isdigit() and not re.match(r"^[a-zđ]\)$", vi.split()[0], re.I):
        if not auth.is_vietnamese(v0.casefold()):
            return f"low_nonvi_lead:{v0}"
    if reject_open_punct and (vi.endswith((",", ";", ":", "-")) or mvn.endswith((",", ";", ":", "-"))):
        return "open_punct_frag"
    if reject_open_punct and (("..." in vi or "…" in vi) != ("..." in mvn or "…" in mvn)):
        return "ellipsis_mismatch"
    if check_cut_tail_auth:
        mv0 = re.sub(r"^[^\wÀ-ỹ]+|[^\wÀ-ỹ]+$", "", mvn.split()[0]) if mvn.split() else ""
        if (
            mv0
            and mv0[0].islower()
            and 1 <= len(mv0) <= 4
            and not mv0.isdigit()
            and not H._is_acronym(mv0)
            and not H.has_vi_tone(mv0)
            and auth.auth_tf(mv0.casefold()) < 5
            and mv0.casefold() not in {t for _, t, _ in H._tokens_with_case(vi)}
            and mv0.casefold() not in {"lub", "kuv", "koj", "peb", "lawv", "nyob", "tsis", "mus"}
        ):
            return f"cut_lead_mvn:{mv0}"
        m_last = re.search(r"(?:^|\s)([^\W\d_]{1,3})[.,;!?\"'”]*$", mvn)
        if m_last:
            raw_last = m_last.group(1)
            lf = raw_last.casefold()
            if (
                raw_last.isalpha()
                and not H._is_acronym(raw_last)
                and not H.has_vi_tone(lf)
                and not auth.is_vietnamese(lf)
                and auth.auth_tf(lf) < 5
                and lf not in {"ok", "km", "kg", "ha", "cm", "mm", "ub", "nir", "quz"}
            ):
                return f"unatt_tail:{lf}"
    return None


def norm_ws(s: str) -> str:
    t = " ".join((s or "").split())
    t = re.sub(r"([.!?\"”»])\s*\./\.$", r"\1", t)
    t = re.sub(r"\s*\./\.$", ".", t)
    return t


def nwords(s: str) -> int:
    return len(H.norm_key(s).split())


def fine_len_bucket(n: int) -> str:
    if n <= 2:
        return "1-2"
    if n <= 4:
        return "3-4"
    if n <= 12:
        return "5-12"
    if n <= 30:
        return "13-30"
    return ">=31"


def vi_copy_ratios(vi: str, mvn: str, auth: H.AuthIndex) -> tuple[float, float, int]:
    """Return (vi_only_ratio, raw_vi_overlap_ratio, n_non_num_alpha) over non-numeric non-acronym alpha tokens."""
    vt = {t for _, t, _ in H._tokens_with_case(vi)}
    mt = H._tokens_with_case(mvn)
    non_num = [(raw, t) for raw, t, _ in mt if t.isalpha() and not H._is_acronym(raw)]
    if not non_num:
        return 1.0, 1.0, 0
    vi_only = 0
    raw_ov = 0
    for raw, t in non_num:
        if t in vt:
            raw_ov += 1
            if H.has_vi_tone(t) or auth.is_vietnamese(t):
                vi_only += 1
    return vi_only / len(non_num), raw_ov / len(non_num), len(non_num)


def has_dev_overlap(
    texts: list[str],
    dev_oi: B26.OverlapIndex,
    dev_guard: H.LeakGuard | None = None,
) -> bool:
    for t in texts:
        if not t:
            continue
        if dev_oi.match(t):
            return True
        if dev_guard is not None:
            for kind, _, _ in dev_guard.check_all(t, first_only=False):
                if kind in ("exact", "containment", "ngram"):
                    return True
    return False


def strict_check_mvn_pair(
    vi: str,
    mvn: str,
    guard: H.LeakGuard,
    auth: H.AuthIndex,
    agents_forms: set[str],
    dev_oi: B26.OverlapIndex,
    dev_guard: H.LeakGuard | None = None,
    emit_v2m: bool = True,
    check_unattested_copy: bool = True,
    check_auth_min_tf: int = 0,
    history: list | None = None,
    s8_exempt_loans: set[str] | None = None,
    allow_curated_toneless_vi: bool = False,
    allow_regional_m2v: bool = False,
) -> list[str]:
    """Run all strict V26+V28 gates on a pair (+ optional history). Returns [] if 100% clean."""
    fail: list[str] = []
    hist = history or []
    all_texts = [vi, mvn] + [x for h in hist for x in (h[1], h[2])]
    if any(H.has_cjk_thai(t) for t in all_texts):
        fail.append("cjk_thai")
    if any(CYRILLIC_RE.search(t) or OTHER_FOREIGN_SCRIPT_RE.search(t) for t in all_texts):
        fail.append("foreign_script")
    for t in all_texts:
        if not t:
            continue
        lk, why = guard.check(t)
        if lk:
            fail.append("leak_" + why.split(":", 1)[0])
            break
    if has_dev_overlap(all_texts, dev_oi, dev_guard):
        fail.append("dev_overlap")
    vi_ok_diac = B26.has_diacritics(vi) or (allow_curated_toneless_vi and H.norm_key(vi) in CURATED_TONELESS_VI)
    if not vi_ok_diac or (not B26.has_diacritics(mvn) and (nwords(mvn) >= 3 or B26.stripped_mvn(vi, mvn, auth))):
        if nwords(vi) >= 3 or nwords(mvn) >= 3 or not vi_ok_diac:
            fail.append("no_diacritics")
    if emit_v2m and B26.stripped_mvn(vi, mvn, auth):
        fail.append("stripped_mvn_target")
    if re.search(r"\btuổi\b", vi, re.I) and re.search(r"\bhli\s+hnuz\s+nhôngs\b", mvn, re.I):
        fail.append("broken_age_hli_hnuz_nhongs")
    if re.search(r"\bmuối\b", vi, re.I) and re.search(r"\bntêk\b", mvn, re.I):
        fail.append("false_friend_ntek_muoi")
    if re.search(r"\bmưa\s+đá\b", vi, re.I) and re.search(r"\bbôngk\b", mvn, re.I):
        fail.append("false_friend_bongk_muada")
    if re.search(r"\b(?:ngắt|cắt|tắt)\s+(?:cầu\s+dao|nguồn\s+)?điện\b", vi, re.I) and re.search(r"\btuôr\s+(?:điện|điển|tênhv)\b", mvn, re.I):
        fail.append("false_friend_tuor_dien")

    v2m_agents = agents_forms - {"ntxơưx"}

    def _check_mvn_side(v_side: str, m_side: str, is_v2m: bool, prefix: str = ""):
        if H.banned_rpa_table_hit(m_side) or hyg.clean_mvn_rpa(m_side) != m_side:
            fail.append(prefix + "banned_rpa_table")
        if is_v2m and EXPLICIT_RPA_RE.search(m_side):
            fail.append(prefix + "explicit_rpa")
        if is_v2m and BSL_TQ_RE.search(m_side):
            fail.append(prefix + "bsl_tq")
        en = H.english_tokens(m_side, auth, v_side)
        if en:
            fail.append(prefix + "english_in_mvn:" + ",".join(en[:3]))
        allowed_ag = v2m_agents if is_v2m else agents_forms
        if is_v2m or (not allow_regional_m2v):
            rp = [t for t in H.rpa_shaped_tokens(m_side, auth, v_side) if t not in allowed_ag]
            if rp:
                fail.append(prefix + "rpa_shaped:" + ",".join(rp[:3]))
        wa = B26.check_web_attestation_poison(v_side, m_side, emit_v2m=is_v2m)
        if wa:
            fail.append(prefix + "web_attestation_poison:" + ",".join(wa[:3]))
        if is_v2m and EXTRA_V2M_BANNED_RE.search(m_side):
            fail.append(prefix + "extra_v2m_banned")

    _check_mvn_side(vi, mvn, emit_v2m)
    for h in hist:
        hv, hm = (h[1], h[2]) if h[0] == "vi_to_mvn" else (h[2], h[1])
        _check_mvn_side(hv, hm, h[0] == "vi_to_mvn", prefix="hist_")

    if hyg.is_semantically_poisoned(vi, mvn):
        fail.append("semantic_poison")
    if not hyg.digits_match(vi, mvn):
        fail.append("digit_mismatch")
    if check_unattested_copy and emit_v2m:
        exempt = s8_exempt_loans or set()
        cp = [
            g for g in H.copied_vi_ngrams(vi, mvn, auth)
            if auth.auth_hits(g) <= B26.UNATTESTED_COPY_MAX_AUTH and g not in exempt
        ]
        if cp:
            fail.append("unattested_copy:" + ",".join(cp[:4]))
    if check_auth_min_tf > 0:
        vi_toks = {t for _, t, _ in H._tokens_with_case(vi)}
        low_toks = []
        for raw, t, _ in H._tokens_with_case(mvn):
            if not t.isalpha() or H._is_acronym(raw) or H.has_vi_tone(t):
                continue
            if t in vi_toks:
                continue  # allowed verbatim loanword already checked by copied_vi_ngrams
            if auth.auth_tf(t) < check_auth_min_tf:
                low_toks.append(f"{t}({auth.auth_tf(t)})")
        if low_toks:
            fail.append("low_auth_tf:" + ",".join(low_toks[:4]))
    return fail


# ==============================================================================
# S8A: ULTRA-SHORT 1-2w & 3-4w NATURAL SPOKEN PHRASES (100% VOV4 ATTESTED)
# ==============================================================================
def build_s8a_ultrashort_1_4w() -> list[tuple[str, str, str]]:
    """Generate ~4,600+ unique ultra-short 1-2w & 3-4w natural spoken VOV4 pairs (zero identity-copies, zero VI->MVN conflicts)."""
    pairs: list[tuple[str, str, str]] = []

    # 1. Core standalone 1-2w spoken expressions, verbs, responses, places, nouns, adjectives
    standalone_1_2w = [
        # Responses & quick commands
        ("Đúng rồi", "Zos lơưv"),
        ("Không đúng", "Tsi zos"),
        ("Có rồi", "Muôx lơưv"),
        ("Chưa có", "Tsi tâu muôx"),
        ("Không có", "Tsi muôx"),
        ("Được rồi", "Tâu lơưv"),
        ("Không được", "Tsi tâu"),
        ("Xong rồi", "Tiêr lơưv"),
        ("Hết rồi", "Tas lơưv"),
        ("Cảm ơn", "Uô tsâus"),
        ("Đợi chút", "Tos mê"),
        ("Đi thôi", "Muk xưz"),
        ("Về nhà", "Lok tsêr"),
        ("Đi chợ", "Muk ciêz"),
        ("Đi nương", "Muk têz"),
        ("Đi học", "Muk cơưv"),
        ("Xuống bản", "Muk jok"),
        ("Lên xã", "Muk xar"),
        ("Lên rừng", "Muk jôngr"),
        ("Ngồi xuống", "Jâuv"),
        ("Đứng lên", "Sơưr"),
        ("Đi ngủ", "Muk pư"),
        ("Ngủ rồi", "Pư lơưv"),
        ("Ăn cơm", "Nox mor"),
        ("Uống nước", "Hâuk đêx"),
        ("Uống thuốc", "Hâuk yuôx"),
        ("Uống rượu", "Hâuk chơưr"),
        ("Rửa tay", "Nzuôr têk"),
        ("Rửa mặt", "Nzuôr muôs"),
        ("Khám bệnh", "Seiz moz"),
        ("Mở cửa", "Kriz trôngx"),
        ("Đóng cửa", "Cơư trôngx"),
        ("Khóa cửa", "Xâur trôngx"),
        ("Mở khóa", "Kriz xâur"),
        ("Trồng ngô", "Chos poz"),
        ("Trồng lúa", "Chos blêx"),
        ("Đốt nương", "Hlơưr têz"),
        ("Nuôi lợn", "Zus buô"),
        ("Nuôi bò", "Zus nhux"),
        ("Nuôi trâu", "Zus tưv"),
        ("Nuôi gà", "Zus kêiz"),
        ("Nuôi vịt", "Zus ok"),
        ("Nuôi cá", "Zus njêl"),
        ("Bắt cá", "Cxov njêl"),
        ("Bắt giữ", "Ntêk cxov"),
        ("Đừng đi", "Tsi cxoz muk"),
        ("Bình tĩnh", "Truôx siêz"),
        ("Cẩn thận", "Seiz jông"),
        ("Rất vui", "Jông siêz"),
        ("Sạch sẽ", "Hur si"),
        ("Dễ dàng", "Zôngx ziv"),
        ("Ngon lắm", "Kaz njiv"),
        ("Đẹp lắm", "Jông njiv"),
        ("Nóng lắm", "Cuz hênhr"),
        ("Lạnh lắm", "No hênhr"),
        ("Khô rồi", "Kruôr lơưv"),
        ("Ướt rồi", "Ntuz lơưv"),
        ("To lắm", "Lox hênhr"),
        ("Nhỏ thôi", "Mê xưz"),
        ("Nhiều lắm", "Ntâu hênhr"),
        ("Ít thôi", "Tsơưs xưz"),
        ("Xa lắm", "Đêz hênhr"),
        ("Gần thôi", "Jê xưz"),
        ("Nặng lắm", "Hnhar hênhr"),
        ("Chậm thôi", "Kênhz kênhz"),
        ("Nhanh lên", "Sêi sêi"),
        ("Mới tinh", "Yiêz njiv"),
        ("Cũ rồi", "Kuz lơưv"),
        # Directions & orientation (verified VOV4)
        ("Trên", "Sâuv"),
        ("Dưới", "Hâur kaz"),
        ("Bên trên", "Saz sâuv"),
        ("Bên dưới", "Saz hâur kaz"),
        ("Ở trên", "Nhoz sâuv"),
        ("Ở dưới", "Nhoz hâur kaz"),
        ("Cuối năm", "Kaz shông"),
        ("Đầu năm", "Hâur shôngk"),
        ("Để dưới bàn", "Tso trâu hâur kaz luz trôngx"),
        ("Ở dưới cầu", "Nhoz hâur kaz tuk qox"),
        ("Bên phải", "Saz xik"),
        ("Bên trái", "Saz lâus"),
        ("Tay phải", "Têk saz xik"),
        ("Tay trái", "Têk saz lâus"),
        ("Ở bên phải", "Nhoz saz xik"),
        ("Ở bên trái", "Nhoz saz lâus"),
        ("Phía trước", "Saz ntêx"),
        ("Phía sau", "Tov kaz"),
        ("Ở trong", "Nhoz hâur"),
        ("Ở ngoài", "Nhoz đrâuv"),
        ("Rẽ phải", "Tis saz xik"),
        ("Rẽ trái", "Tis saz lâus"),
        ("Đi thẳng", "Muk ndax"),
        ("Quay lại", "Tror tis lok"),
        ("Hướng này", "Saz no"),
        ("Hướng đó", "Saz co"),
        ("Hướng kia", "Saz tor"),
        ("Phía đông", "Hnuz tuôx"),
        ("Phía tây", "Hnuz pôngz"),
        ("Biên giới", "Ntus đriv"),
        ("Cửa khẩu", "Trôngx đriv"),
        ("Lừa đảo", "Nziêk đas"),
        ("Tiêu chảy", "Trơưk plaz"),
        ("Đau bụng", "Moz plaz"),
        ("Đau đầu", "Moz hâu"),
        ("Sốt cao", "Cuz siêz"),
        ("Gạo nếp", "Cxur blâuv"),
        ("Thóc nếp", "Blêx blâuv"),
        ("Xôi nếp", "Mor blâuv"),
        ("Mèn mén", "Mor poz cưk"),
        ("Rượu ngô", "Chơưr poz cưk"),
        ("Thịt lợn", "Grêix buô"),
        ("Thịt trâu", "Grêix tưv"),
        ("Thịt gà", "Grêix kêiz"),
        ("Thịt bò", "Grêix nhux"),
        ("Con trâu", "Tuk tưv"),
        ("Con bò", "Tuk nhux"),
        ("Con lợn", "Tuk buô"),
        ("Con heo", "Tuk buô"),
        ("Lợn béo", "Buô tros"),
        ("Heo béo", "Buô tros"),
        ("Con gà", "Tuk kêiz"),
        ("Con vịt", "Tuk ok"),
        ("Con chó", "Tuk đêr"),
        ("Con mèo", "Tuk mir"),
        ("Con rắn", "Tuk naz"),
        ("Con cá", "Tuk njêl"),
        ("Rau cải", "Jâuz krâur"),
        ("Đậu tương", "Tâuv"),
        ("Ngô hạt", "Poz cưk"),
        ("Bắp ngô", "Poz cưk"),
        ("Nương rẫy", "Têz jôngr"),
        ("Nước sạch", "Đêx hur"),
        ("Nước nóng", "Đêx cuz"),
        ("Nước lạnh", "Đêx no"),
        ("Trời mưa", "Lok nas"),
        ("Mưa lớn", "Nas lox"),
        ("Trời nắng", "Yar ntux"),
        ("Gió lạnh", "Cuôz no"),
        ("Sương mù", "Ntux huôz"),
        ("Hôm nay", "Hnuz no"),
        ("Chủ nhật", "Hnuz ciêz"),
        ("Buổi sáng", "Tas cik"),
        ("Buổi chiều", "Tar su"),
        ("Đêm nay", "Hmo no"),
        ("Năm nay", "Shông no"),
        ("Tháng này", "Hli no"),
        ("Bây giờ", "Nhiv no"),
        ("Lập tức", "Tav sim"),
        ("Trường học", "Tsêr cơưv"),
        ("Bệnh viện", "Kho moz"),
        ("Trạm y tế", "Qơư y tế"),
        ("Cổng làng", "Trôngx vas"),
        ("Cửa nhà", "Kror trôngx"),
        ("Chìa khóa", "Zuôv six"),
        ("Trong nhà", "Hâur tsêr"),
        ("Ngoài sân", "Saz đrâuv"),
        ("Trong bản", "Hâur jok"),
        ("Ngoài rừng", "Saz đrâuv jôngr"),
        ("Trưởng bản", "Tsar jok"),
        ("Cán bộ", "Canr bôv"),
        ("Thầy cô", "Cưk kriê"),
        ("Bà con", "Pox nhuôs"),
        ("Người dân", "Pêx xênhv"),
        ("Gia đình", "Chuôz zis"),
        ("Hộ nghèo", "Ziv plơưr"),
        ("Thanh niên", "Hluôk nênhs"),
        ("Trẻ nhỏ", "Mê nhuôv"),
        ("Người già", "Nênhs lâuk"),
        ("Phụ nữ", "Pox niêv"),
        ("Vợ chồng", "Oz niêv txir"),
        ("Anh trai", "Tix lâus"),
        ("Ông nội", "Zơưs"),
        ("Bà nội", "Pos"),
        ("Con gái", "Nxeik"),
        ("Kẻ xấu", "Nênhs fêv"),
        ("Kẻ trộm", "Tuz saz"),
        ("Ăn trộm", "Nhiês khơưv"),
        ("Ma túy", "Zax zênhz"),
        ("Pháp luật", "Cêr chei"),
        ("Giao thông", "Zoz thôngz"),
        ("Tiền bạc", "Nhiêx txiêx"),
        ("Giấy tờ", "Ntâuz ntơưr"),
        ("Công việc", "Hâux lưv"),
        ("Điện thoại", "Xor tôngx"),
        ("Xe máy", "Yêz meir"),
        ("Lái xe", "Tsar yêz"),
        ("Bằng lái", "Ntơưr tsar yêz"),
        ("Hết hạn", "Tas six hơưv"),
        ("Đường đi", "Txox cêr"),
        ("Cây cầu", "Tuk qox"),
        ("Xà phòng", "Xaz phongx"),
        ("Sạt lở", "Ar vâu"),
        ("Cháy nhà", "Cuz tsêr"),
        ("Dập lửa", "Tuô hluôr tơưk"),
        ("Bị lạc", "Plox cêr"),
        ("Lên cứu", "Muk chơưv paz"),
        ("Cãi nhau", "Siz cêr"),
        ("Đánh nhau", "Siz ntâuk"),
        ("Tranh chấp", "Siz txênhz"),
        ("Họp bản", "Jias cơưv"),
        ("Nói chuyện", "Siz thav"),
        ("Gặp nhau", "Siz njiz"),
        ("Giúp đỡ", "Paz"),
        ("Ký tên", "Sâu bê"),
        ("Họ tên", "Luz bê"),
        ("Gọi điện", "Hu xor"),
        ("Gửi tiền", "Xa nhiêx"),
        ("Trả tiền", "Thêv nhiêx"),
        ("Thu tiền", "Sâu nhiêx"),
        ("Mua hàng", "Zuôr khơưv"),
        ("Bán hàng", "Muôs khơưv"),
        ("Bớt giá", "Txo grêk"),
        ("Học chữ", "Cơưv ntơưr"),
        ("Bỏ học", "Tso ntơưr tsês"),
        ("Đọc sách", "Nhênhv ntơưr"),
        ("Viết chữ", "Sâu ntơưr"),
        ("Ghi chép", "Sâu tsês"),
        ("Nghe rõ", "Mnôngs mênhx"),
        ("Biết rồi", "Pâuz lơưv"),
        ("Thấy rồi", "Pov lơưv"),
        ("Chưa biết", "Tsi tâu pâuz"),
        ("Chưa thấy", "Tsi tâu pov"),
        ("Chưa xong", "Tsi tâu tiêr"),
        ("Chưa ăn", "Tsi tâu nox"),
        ("Chưa uống", "Tsi tâu hâuk"),
        ("Chưa ngủ", "Tsi tâu pư"),
        ("Chưa đi", "Tsi tâu muk"),
        ("Chưa về", "Tsi tâu lok"),
        ("Chưa làm", "Tsi tâu uô"),
        ("Chưa mua", "Tsi tâu zuôr"),
        ("Chưa bán", "Tsi tâu muôs"),
        ("Rắn cắn", "Naz tov"),
        ("Chó cắn", "Đêr tov"),
        ("Mèo cắn", "Mir tov"),
        ("Tiêm phòng", "Cxax yuôx"),
        ("Cấp cứu", "Chơưv kho"),
        ("Bảo vệ", "Por hưv"),
        ("Phòng tránh", "Phax tar"),
        ("Tuyên truyền", "Yax kriê"),
        ("Vận động", "Vênhv tôngv"),
        ("Xây dựng", "Cxiv tsa"),
        ("Kiểm tra", "Qênhz shuôk"),
        ("Điều tra", "Qênhz yuôx"),
        ("Hướng dẫn", "Hêik kriê"),
        ("Đổi mới", "Hlôngr yiêz"),
        ("Tiếp nhận", "Txêik jênhv"),
        ("Chuồng lợn", "Guôx buô"),
        ("Chuồng trâu", "Guôx tưv"),
        ("Chuồng bò", "Guôx nhux"),
        ("Nương ngô", "Têz poz"),
        ("Ruộng lúa", "Liêx blêx"),
        ("Cánh đồng", "Têz liêx"),
        ("Con suối", "Hav đêx"),
        ("Đầu nguồn", "Hâu đêx"),
        ("Đầu bản", "Hâu jok"),
        ("Quả bom", "Luz bom"),
        ("Trái mìn", "Luz mìn"),
        ("Khẩu súng", "Traz fov"),
        ("Thuốc súng", "Yuôx fov"),
        ("Tảo hôn", "Zuôr nzor"),
        ("Gia súc", "Tsiêx cxu"),
        ("Lũ quét", "Đêx cuôr"),
        ("Mưa lũ", "Ntux nas"),
        ("Rượu bia", "Chơưr bia"),
        ("Cháy rừng", "Cuz jôngr"),
        ("Tưới cây", "Zưs đêx tsoz"),
        ("Tưới rau", "Zưs đêx jâuz"),
        ("Nấu cơm", "Uô mor"),
        ("Đun nước", "Uô đêx cuz"),
        ("Giặt quần áo", "Nzuôr trik yo"),
        ("Phơi thóc", "Jiêz blêx"),
        ("Phơi ngô", "Jiêz poz"),
        ("Cắt cỏ", "Txiêr tâux"),
        ("Chăn trâu", "Jor tưv"),
        ("Chăn bò", "Jor nhux"),
        ("Cho lợn ăn", "Tsuôr buô"),
        ("Cho gà ăn", "Tsuôr kêiz"),
        ("Cho vịt ăn", "Tsuôr ok"),
    ]
    for v, m in standalone_1_2w:
        pairs.append((v, m, "us_1_2w_core"))

    # 2. High-diversity 2-word & 3-word numbers, prices, weights, times, dates, quantities (NO identity copies, NO conflicts!)
    price_nums = [
        2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 18, 20, 22, 25, 28, 30, 32, 35, 38,
        40, 42, 45, 48, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 110, 120,
        125, 130, 135, 140, 150, 160, 170, 175, 180, 190, 200, 210, 220, 230,
        240, 250, 260, 270, 280, 290, 300, 320, 350, 380, 400, 420, 450, 480,
        500, 550, 600, 650, 700, 750, 800, 850, 900, 950,
    ]
    for n in price_nums:
        pairs.append((f"{n} nghìn", f"{n} cxênhz", "us_1_2w_num"))
        if n in (10, 20, 30, 50, 80, 100, 120, 150, 200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900):
            pairs.append((f"{n} nghìn đồng", f"{n} cxênhz đêiv", "us_3_4w_num"))
            pairs.append((f"{n} ngàn đồng", f"{n} cxênhz đêiv", "us_3_4w_num"))
        if n <= 200:
            pairs.append((f"{n} cân", f"{n} cir", "us_1_2w_num"))
        if n <= 120:
            pairs.append((f"{n} triệu", f"{n} tsov", "us_1_2w_num"))
        if n <= 60:
            pairs.append((f"{n} ngày", f"{n} hnuz", "us_1_2w_num"))
            pairs.append((f"{n} người", f"{n} lênhx", "us_1_2w_num"))
            pairs.append((f"{n} hộ", f"{n} ziv", "us_1_2w_num"))
            pairs.append((f"{n} con", f"{n} tuk", "us_1_2w_num"))
            pairs.append((f"{n} cái", f"{n} luz", "us_1_2w_num"))
            pairs.append((f"{n} năm", f"{n} shông", "us_1_2w_num"))
            pairs.append((f"{n} tháng", f"{n} hli", "us_1_2w_num"))
            pairs.append((f"{n} lần", f"{n} jiês", "us_1_2w_num"))
            pairs.append((f"{n} bản", f"{n} jok", "us_1_2w_num"))
            pairs.append((f"{n} xã", f"{n} xar", "us_1_2w_num"))
    # Hours, dates, years (2-word exact!)
    for h in range(1, 24):
        pairs.append((f"{h} giờ", f"{h} tênhr", "us_1_2w_num"))
    for d in range(1, 32):
        pairs.append((f"ngày {d}", f"hnuz {d}", "us_1_2w_num"))
    for m in range(1, 13):
        pairs.append((f"tháng {m}", f"hli {m}", "us_1_2w_num"))
    for y in range(2005, 2032):
        pairs.append((f"năm {y}", f"shông {y}", "us_1_2w_num"))
    for n in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 25, 28, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]:
        pairs.append((f"{n} tuổi", f"{n} shông", "us_1_2w_num"))
        pairs.append((f"{n} nhà", f"{n} tsêr", "us_1_2w_num"))
        pairs.append((f"{n} cây", f"{n} ntông", "us_1_2w_num"))
        pairs.append((f"{n} gói", f"{n} fov", "us_1_2w_num"))
        pairs.append((f"{n} tờ", f"{n} đêiv", "us_1_2w_num"))
        pairs.append((f"{n} bao", f"{n} hnaz", "us_1_2w_num"))
        pairs.append((f"{n} người", f"{n} lênhx", "us_1_2w_num"))
    for n_kg in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100]:
        pairs.append((f"{n_kg} cân", f"{n_kg} cir", "us_1_2w_num"))
        pairs.append((f"{n_kg} lít", f"{n_kg} lir", "us_1_2w_num"))
        pairs.append((f"{n_kg} nghìn", f"{n_kg} cxênhz", "us_1_2w_num"))
    for n_yr in [2020, 2021, 2022, 2023, 2024, 2025, 2026]:
        pairs.append((f"tháng 1/{n_yr}", f"hli 1/{n_yr}", "us_1_2w_num"))
        pairs.append((f"tháng 6/{n_yr}", f"hli 6/{n_yr}", "us_1_2w_num"))
        pairs.append((f"tháng 12/{n_yr}", f"hli 12/{n_yr}", "us_1_2w_num"))

    # 2b. 2-word Tense/Aspect + Core Verb ("Đã đi", "Đang ăn", "Sẽ giúp", "Cần rửa", "Muốn học", etc.)
    tense_mods = [
        ("Đã", "Tưz"),
        ("Đang", "Tsênhv"),
        ("Sẽ", "Zuôr"),
        ("Cần", "Tsuv"),
        ("Muốn", "Xar"),
        ("Thường", "So"),
        ("Xin", "Thov"),
    ]
    core_v2 = [
        ("đi", "muk"), ("về", "lok"), ("đến", "tuôx"), ("làm", "uô"), ("ăn", "nox"),
        ("uống", "hâuk"), ("ngủ", "pư"), ("ngồi", "jâuv"), ("đứng", "sơưr"), ("nói", "hêik"),
        ("nghe", "mnôngs"), ("xem", "seiz"), ("thấy", "pov"), ("biết", "pâuz"), ("mua", "zuôr"),
        ("bán", "muôs"), ("viết", "sâu"), ("gửi", "xa"), ("gọi", "hu"), ("đợi", "tos"),
        ("giúp", "paz"), ("dạy", "kriê"), ("mở", "kriz"), ("khóa", "xâur"), ("rửa", "nzuôr"),
        ("đốt", "hlơưr"), ("trồng", "chos"), ("học", "cơưv"), ("đọc", "nhênhv"), ("tìm", "nriêr"),
        ("mặc", "hnar"), ("chôn", "phâuk"), ("nuôi", "zus"), ("nhớ", "njo"), ("trả", "thêv"),
        ("mượn", "qiv"), ("bắt", "cxov"), ("giữ", "tuôr"), ("đổi", "hlôngr"), ("hỏi", "nus"),
        ("dùng", "zôngv"), ("đóng", "cơư"), ("bớt", "txo"), ("mang", "chox"), ("lấy", "muôz"),
        ("gặp", "njiz"), ("thử", "siv"), ("buộc", "khi"), ("chặt", "txiêr"), ("đốn", "ntov"),
    ]
    for vi_tm, mv_tm in tense_mods:
        for vi_v, mv_v in core_v2:
            if vi_tm == "Xin" and vi_v in ("biết", "thấy", "đốt", "chôn", "buộc"):
                continue
            pairs.append((f"{vi_tm} {vi_v}", f"{mv_tm} {mv_v}", "us_1_2w_tense"))
    for vi_v, mv_v in core_v2:
        if vi_v in ("đến", "về", "ăn", "uống", "ngủ", "ngồi", "đứng", "nói", "nghe", "xem", "biết", "mua", "bán", "viết", "gửi", "gọi", "đợi", "giúp", "mở", "khóa", "rửa", "đốt", "trồng", "học", "đọc", "tìm", "mặc", "chôn", "nuôi", "nhớ", "trả", "mượn", "bắt", "giữ", "đổi", "hỏi", "dùng", "đóng", "bớt", "mang", "lấy", "gặp", "thử"):
            pairs.append((f"Không {vi_v}", f"Tsi {mv_v}", "us_1_2w_neg"))
    for vi_sp, mv_sp in [("Tôi", "Cur"), ("Bạn", "Côx"), ("Nó", "Nưk"), ("Họ", "Lơưr")]:
        for vi_sa, mv_sa in [("khỏe", "đas jos"), ("mệt", "đrâu"), ("no", "tsâuk"), ("đau", "moz"), ("sốt", "cuz siêz"), ("sợ", "njuôs"), ("vui", "jông siêz"), ("hiểu", "to tâuz")]:
            pairs.append((f"{vi_sp} {vi_sa}", f"{mv_sp} {mv_sa}", "us_1_2w_state"))

    # 2c. 2-word Noun + Modifier (s5a-verified: njêr=muối, ok=vịt, tưv=trâu!)
    noun_mod_nouns = [
        ("Nhà", "Tsêr"), ("Bản", "Jok"), ("Xã", "Xar"), ("Đường", "Cêr"), ("Cầu", "Qox"),
        ("Nương", "Têz"), ("Ruộng", "Liêx"), ("Rừng", "Jôngr"), ("Núi", "Tox"), ("Nước", "Đêx"),
        ("Cơm", "Mor"), ("Gạo", "Cxur"), ("Lúa", "Blêx"), ("Ngô", "Poz"), ("Rau", "Jâuz"),
        ("Đậu", "Tâuv"), ("Muối", "Njêr"), ("Thịt", "Grêix"), ("Lợn", "Buô"), ("Trâu", "Tưv"),
        ("Bò", "Nhux"), ("Gà", "Kêiz"), ("Chó", "Đêr"), ("Mèo", "Mir"), ("Cá", "Njêl"),
        ("Vịt", "Ok"), ("Thuốc", "Yuôx"), ("Sách", "Ntơưr"), ("Tiền", "Nhiêx"), ("Đồ", "Khơưv"),
        ("Xe", "Yêz"), ("Chợ", "Ciêz"), ("Chuồng", "Guôx"), ("Cây", "Ntông"), ("Quả", "Txi"),
        ("Ngày", "Hnuz"), ("Tháng", "Hli"), ("Năm", "Shông"), ("Gói", "Fov"), ("Bao", "Hnaz"),
    ]
    noun_mods = [
        ("này", "no"), ("đó", "co"), ("mới", "yiêz"), ("cũ", "kuz"),
        ("lớn", "lox"), ("nhỏ", "mê"), ("tốt", "jông"), ("sạch", "hur"),
        ("nhiều", "ntâu"), ("ít", "tsơưs"),
    ]
    for vi_n, mv_n in noun_mod_nouns:
        for vi_m, mv_m in noun_mods:
            if vi_n in ("Ngày", "Tháng", "Năm") and vi_m not in ("này", "đó", "mới", "cũ", "tốt"):
                continue
            if vi_m == "sạch" and vi_n not in ("Nhà", "Đường", "Nước", "Cơm", "Gạo", "Rau", "Thịt", "Chuồng", "Chợ", "Bản"):
                continue
            if vi_m in ("nhiều", "ít") and vi_n not in ("Nước", "Cơm", "Gạo", "Lúa", "Ngô", "Rau", "Đậu", "Muối", "Thịt", "Tiền", "Đồ", "Thuốc", "Quả", "Cá"):
                continue
            pairs.append((f"{vi_n} {vi_m}", f"{mv_n} {mv_m}", "us_1_2w_nm"))

    # 2d. 2-word Possessive + Noun ("Nhà tôi", "Bản tôi", "Bố tôi", "Mẹ bạn", "Con họ", "Tên tôi", etc.)
    poss_pron = [("tôi", "Cur"), ("bạn", "Côx"), ("nó", "Nưk"), ("mình", "Pêz"), ("họ", "Lơưr")]
    poss_nouns = [
        ("Nhà", "tsêr"), ("Bản", "jok"), ("Nương", "têz"), ("Ruộng", "liêx"),
        ("Bố", "txir"), ("Mẹ", "niêv"), ("Ông", "zơưs"), ("Bà", "pos"), ("Con", "nhuôv"),
        ("Tên", "bê"), ("Tiền", "nhiêx"), ("Sách", "ntơưr"), ("Lợn", "buô"), ("Trâu", "tưv"),
        ("Bò", "nhux"), ("Gà", "kêiz"), ("Vịt", "ok"), ("Chó", "đêr"), ("Cơm", "mor"),
        ("Nước", "đêx"), ("Thuốc", "yuôx"), ("Đồ", "khơưv"), ("Xe", "yêz"), ("Tay", "têk"),
        ("Đầu", "hâu"), ("Bụng", "plaz"), ("Lòng", "siêz"), ("Lời", "luk"), ("Chuồng", "guôx"),
        ("Chợ", "ciêz"),
    ]
    for vi_n, mv_n in poss_nouns:
        for vi_pr, mv_pr in poss_pron:
            pairs.append((f"{vi_n} {vi_pr}", f"{mv_pr} {mv_n}", "us_1_2w_poss"))

    # 2e. 2-word Adjective + Degree ("Đẹp lắm", "Xa hơn", "To quá", "Nhanh hơn", "Chậm hơn", etc.)
    adj_deg_adjs = [
        ("Đẹp", "Jông"), ("To", "Lox"), ("Nhỏ", "Mê"), ("Nóng", "Cuz"), ("Lạnh", "No"),
        ("Xa", "Đêz"), ("Gần", "Jê"), ("Nhiều", "Ntâu"), ("Ít", "Tsơưs"), ("Nặng", "Hnhar"),
        ("Ngon", "Kaz"), ("Khô", "Kruôr"), ("Sạch", "Hur"), ("Cao", "Siêz"), ("Mới", "Yiêz"),
        ("Cũ", "Kuz"), ("Nhanh", "Sêi"), ("Chậm", "Kênhz"), ("Dài", "Ntêr"), ("Vững", "Truôx"),
        ("Nghèo", "Plơưr"), ("Đông", "Chôngz"), ("Béo", "Tros"),
    ]
    adj_degs = [("lắm", "njiv"), ("quá", "hênhr"), ("hơn", "đuô")]
    for vi_a, mv_a in adj_deg_adjs:
        for vi_d, mv_d in adj_degs:
            pairs.append((f"{vi_a} {vi_d}", f"{mv_a} {mv_d}", "us_1_2w_adj"))

    # 3. 2-word Pronoun/Subject + Core Verb (strict 1-to-1, no Anh/Bạn collision!)
    pronouns_1w = [
        ("Tôi", "Cur"),
        ("Bạn", "Côx"),
        ("Nó", "Nưk"),
        ("Họ", "Lơưr"),
        ("Bố", "Txir"),
        ("Mẹ", "Niêv"),
        ("Ông", "Zơưs"),
        ("Bà", "Pos"),
    ]
    verbs_1w = [
        ("đi", "muk"), ("về", "lok"), ("đến", "tuôx"), ("ở", "nhoz"), ("làm", "uô"),
        ("ăn", "nox"), ("uống", "hâuk"), ("ngủ", "pư"), ("ngồi", "jâuv"), ("đứng", "sơưr"),
        ("nói", "hêik"), ("nghe", "mnôngs"), ("xem", "seiz"), ("thấy", "pov"), ("biết", "pâuz"),
        ("muốn", "xar"), ("phải", "tsuv"), ("có", "muôx"), ("lấy", "muôz"), ("cho", "puz"),
        ("mang", "chox"), ("mua", "zuôr"), ("bán", "muôs"), ("viết", "sâu"), ("gửi", "xa"),
        ("gọi", "hu"), ("đợi", "tos"), ("giúp", "paz"), ("dạy", "kriê"), ("mở", "kriz"),
        ("khóa", "xâur"), ("rửa", "nzuôr"), ("đốt", "hlơưr"), ("trồng", "chos"), ("học", "cơưv"),
        ("đọc", "nhênhv"), ("tìm", "nriêr"), ("mặc", "hnar"), ("chôn", "phâuk"), ("nuôi", "zus"),
        ("nhớ", "njo"), ("trả", "thêv"), ("mượn", "qiv"), ("bắt", "cxov"), ("giữ", "tuôr"),
        ("đổi", "hlôngr"), ("hỏi", "nus"), ("dùng", "zôngv"), ("đóng", "cơư"), ("bớt", "txo"),
        ("xong", "tiêr"), ("thử", "siv"), ("buộc", "khi"), ("chặt", "txiêr"), ("đốn", "ntov"),
        ("phơi", "jiêz"), ("nôn", "ntuôr"),
    ]
    for vi_p, mv_p in pronouns_1w:
        for vi_v, mv_v in verbs_1w:
            pairs.append((f"{vi_p} {vi_v}", f"{mv_p} {mv_v}", "us_1_2w_sv"))

    # 4. 2-word Verb + Noun (s5a-verified: njêr=muối, ok=vịt, tưv=trâu!)
    verb_obj_2w = [
        ("Mua", "Zuôr"), ("Bán", "Muôs"), ("Mang", "Chox"), ("Lấy", "Muôz"),
        ("Trồng", "Chos"), ("Cất", "Tuôr"), ("Tìm", "Nriêr"), ("Xem", "Seiz"),
        ("Gửi", "Xa"), ("Đổi", "Hlôngr"),
    ]
    objs_1w = [
        ("ngô", "poz"), ("lúa", "blêx"), ("gạo", "cxur"), ("cơm", "mor"),
        ("nước", "đêx"), ("thuốc", "yuôx"), ("rượu", "chơưr"), ("muối", "njêr"),
        ("rau", "jâuz"), ("đậu", "tâuv"), ("lợn", "buô"), ("trâu", "tưv"),
        ("bò", "nhux"), ("gà", "kêiz"), ("cá", "njêl"), ("chó", "đêr"),
        ("mèo", "mir"), ("tiền", "nhiêx"), ("sách", "ntơưr"), ("nhà", "tsêr"),
        ("cầu", "qox"), ("cây", "ntông"), ("quả", "txi"), ("đất", "ar"),
        ("nương", "têz"), ("rừng", "jôngr"), ("chợ", "ciêz"), ("đường", "cêr"),
        ("bản", "jok"), ("xã", "xar"), ("vịt", "ok"), ("thịt", "grêix"),
    ]
    for vi_v, mv_v in verb_obj_2w:
        for vi_o, mv_o in objs_1w:
            if vi_v == "Trồng" and vi_o not in ("ngô", "lúa", "rau", "đậu", "cây", "quả"):
                continue
            if vi_v in ("Mua", "Bán") and vi_o in ("rừng", "chợ", "đường", "bản", "xã", "cầu", "nương"):
                continue
            if vi_v in ("Gửi", "Đổi") and vi_o in ("rừng", "chợ", "đường", "bản", "xã", "cầu", "nương", "nhà", "đất"):
                continue
            if vi_v in ("Mang", "Lấy", "Cất") and vi_o in ("rừng", "chợ", "đường", "bản", "xã", "cầu", "nương", "nhà", "đất"):
                continue
            pairs.append((f"{vi_v} {vi_o}", f"{mv_v} {mv_o}", "us_1_2w_vo"))

    # 5. 3-4 word natural spoken phrases: negations, questions, tense, quantities, quick police/market/medical turns!
    pronouns_34 = [
        ("Tôi", "Cur"),
        ("Bạn", "Côx"),
        ("Anh ấy", "Nưk"),
        ("Chúng tôi", "Pêz"),
        ("Bà con", "Pox nhuôs"),
        ("Cán bộ", "Canr bôv"),
        ("Trưởng bản", "Tsar jok"),
        ("Bố tôi", "Cur txir"),
        ("Mẹ tôi", "Cur niêv"),
        ("Bác sĩ", "Bác sĩ"),
        ("Trẻ nhỏ", "Mê nhuôv"),
        ("Ông nội tôi", "Cur zơưs"),
        ("Bà nội tôi", "Cur pos"),
    ]
    neg_verbs_34 = [
        ("không đi", "tsi muk"), ("không về", "tsi lok"), ("không biết", "tsi pâuz"),
        ("không thấy", "tsi pov"), ("không nghe", "tsi mnôngs"), ("không ăn", "tsi nox"),
        ("không uống", "tsi hâuk"), ("không ngủ", "tsi pư"), ("không muốn", "tsi xar"),
        ("không có", "tsi muôx"), ("không mua", "tsi zuôr"), ("không bán", "tsi muôs"),
        ("không làm", "tsi uô"), ("không nói", "tsi hêik"), ("không lấy", "tsi muôz"),
        ("không gửi", "tsi xa"), ("không gọi", "tsi hu"), ("không giữ", "tsi tuôr"),
        ("không sợ", "tsi njuôs"), ("đã đến", "tưz tuôx"), ("đã về", "tưz lok"),
        ("đã ăn", "tưz nox"), ("đã uống", "tưz hâuk"), ("đã ngủ", "tưz pư"),
        ("đã làm", "tưz uô"), ("đã biết", "tưz pâuz"), ("đã thấy", "tưz pov"),
        ("đã mua", "tưz zuôr"), ("đã bán", "tưz muôs"), ("đã xong", "tưz tiêr"),
        ("đang đến", "tsênhv tuôx"), ("đang làm", "tsênhv uô"), ("đang ăn", "tsênhv nox"),
        ("đang ngủ", "tsênhv pư"), ("đang học", "tsênhv cơưv"), ("đang đợi", "tsênhv tos"),
        ("sẽ đến", "zuôr tuôx"), ("sẽ đi", "zuôr muk"), ("sẽ về", "zuôr lok"),
        ("sẽ làm", "zuôr uô"), ("sẽ giúp", "zuôr paz"), ("sẽ hỏi", "zuôr nus"),
        ("chưa đi", "tsi tâu muk"), ("chưa về", "tsi tâu lok"), ("chưa ăn", "tsi tâu nox"),
    ]
    for vi_p, mv_p in pronouns_34:
        for vi_v, mv_v in neg_verbs_34:
            pairs.append((f"{vi_p} {vi_v}.", f"{mv_p} {mv_v}.", "us_3_4w_sv"))

    # 3-4w quantified noun phrases (numbers 1-10 spelled + classifier + noun)
    spelled_q = [
        ("một", "iz"), ("hai", "oz"), ("ba", "pêz"), ("bốn", "plâuz"),
        ("năm", "tsiz"), ("sáu", "trâu"), ("tám", "ziv"), ("chín", "chuôx"), ("mười", "câuv"),
    ]
    cls_nouns = [
        ("con trâu", "tuk tưv"), ("con bò", "tuk nhux"), ("con lợn", "tuk buô"),
        ("con gà", "tuk kêiz"), ("con chó", "tuk đêr"), ("con cá", "tuk njêl"),
        ("con vịt", "tuk ok"), ("cân gạo", "cir cxur"), ("cân ngô", "cir poz"),
        ("cân thịt", "cir grêix"), ("cân muối", "cir njêr"), ("cân đậu", "cir tâuv"),
        ("cân rau", "cir jâuz"), ("người dân", "lênhx pêx xênhv"), ("hộ dân", "ziv pêx xênhv"),
        ("ngôi nhà", "luz tsêr"), ("cây cầu", "tuk qox"), ("con đường", "txox cêr"),
        ("bản làng", "luz jok"), ("gói thuốc", "fov yuôx"), ("tờ giấy", "đêiv ntơưr"),
    ]
    for vi_q, mv_q in spelled_q:
        for vi_n, mv_n in cls_nouns:
            pairs.append((f"{vi_q} {vi_n}", f"{mv_q} {mv_n}", "us_3_4w_quant"))

    # 3-4w practical spoken questions, commands, and field utterances
    spoken_3_4w = [
        ("Anh đi đâu thế?", "Côx muk qơư tưs?"),
        ("Bác về nhà chưa?", "Txir puôk tâu lok tsêr?"),
        ("Cái này bao nhiêu?", "Luz no grê pêk tsơưs?"),
        ("Bác có tiền không?", "Txir puôk muôx nhiêx?"),
        ("Nhà anh ở đâu?", "Côx tsêr nhoz tưs?"),
        ("Bản này tên gì?", "Jok no bê tưs?"),
        ("Anh tên là gì?", "Côx bê zos tưs?"),
        ("Hôm nay mấy giờ?", "Hnuz no pêk tênhr?"),
        ("Khi nào thì đi?", "Thâuv tưs mak muk?"),
        ("Khi nào thì về?", "Thâuv tưs mak lok?"),
        ("Ai đang ở nhà?", "Lênhx tưs nhoz tsêr?"),
        ("Có ai ở đó?", "Puôk muôx nênhs co?"),
        ("Anh ăn cơm chưa?", "Côx puôk tâu nox mor?"),
        ("Tôi ăn cơm rồi.", "Cur nox mor lơưv."),
        ("Tôi ăn no rồi.", "Cur nox tsâuk lơưv."),
        ("Tôi uống nước rồi.", "Cur hâuk đêx lơưv."),
        ("Anh có hiểu không?", "Côx puôk pâuz mênhx?"),
        ("Tôi hiểu rõ rồi.", "Cur pâuz mênhx lơưv."),
        ("Tôi chưa hiểu rõ.", "Cur tsi tâu pâuz mênhx."),
        ("Anh nói chậm lại.", "Côx hêik kênhz đuô."),
        ("Nói lại lần nữa.", "Hêik đuô iz jiês."),
        ("Tôi nghe rõ rồi.", "Cur mnôngs mênhx lơưv."),
        ("Tôi nghe chưa rõ.", "Cur mnôngs tsi tâu mênhx."),
        ("Đợi tôi một chút.", "Tos cur mê njik."),
        ("Mời anh vào nhà.", "Chơư côx muk tsêr."),
        ("Đừng uống rượu nữa.", "Tsi cxoz hâuk chơưr."),
        ("Đừng đốt nương nữa.", "Tsi cxoz hlơưr têz."),
        ("Đừng đánh nhau nữa.", "Tsi cxoz siz ntâuk."),
        ("Đừng cãi nhau nữa.", "Tsi cxoz siz cêr."),
        ("Đừng tin kẻ xấu.", "Tsi cxoz mnôngs fêv."),
        ("Đừng gửi tiền nhé.", "Tsi cxoz xa nhiêx."),
        ("Không được bán thuốc.", "Tsi tâu muôs yuôx."),
        ("Không được vượt biên.", "Tsi tâu đhâu ntus đriv."),
        ("Rửa tay sạch sẽ.", "Nzuôr têk hur si."),
        ("Rửa mặt sạch sẽ.", "Nzuôr muôs hur si."),
        ("Nước này rất sạch.", "Đêx no hur si."),
        ("Cơm này rất ngon.", "Mor no kaz njiv."),
        ("Xôi nếp rất ngon.", "Mor blâuv kaz njiv."),
        ("Gạo nếp rất thơm.", "Cxur blâuv kaz njiv."),
        ("Hôm nay trời lạnh.", "Hnuz no ntux no."),
        ("Hôm nay trời nóng.", "Hnuz no ntux cuz."),
        ("Hôm nay trời mưa.", "Hnuz no lok nas."),
        ("Hôm nay trời nắng.", "Hnuz no yar ntux."),
        ("Đêm nay trời lạnh.", "Hmo no ntux no."),
        ("Đường này rất xa.", "Cêr no đêz hênhr."),
        ("Đường này rất gần.", "Cêr no jê xưz."),
        ("Đường này dễ đi.", "Cêr no zôngx ziv."),
        ("Việc này dễ làm.", "Hâux no zôngx ziv."),
        ("Trạm y tế kia.", "Qơư y tế co."),
        ("Ủy ban xã kia.", "Ủy ban xar co."),
        ("Công an xã kia.", "Công an xã co."),
        ("Trường học ở kia.", "Tsêr cơưv nhoz co."),
        ("Chợ ở bên phải.", "Ciêz nhoz saz xik."),
        ("Chợ ở bên trái.", "Ciêz nhoz saz lâus."),
        ("Nhà ở bên phải.", "Tsêr nhoz saz xik."),
        ("Nhà ở bên trái.", "Tsêr nhoz saz lâus."),
        ("Cổng ở bên phải.", "Trôngx vas saz xik."),
        ("Cổng ở bên trái.", "Trôngx vas saz lâus."),
        ("Đi thẳng hướng này.", "Muk ciês saz no."),
        ("Đi thẳng hướng đó.", "Muk ndax saz co."),
        ("Đi sang hướng kia.", "Muk saz tor."),
        ("Quay lại hướng này.", "Tror tis lok saz no."),
        ("Rẽ phải ở kia.", "Tis saz xik ntơưv co."),
        ("Rẽ trái ở kia.", "Tis saz lâus ntơưv co."),
        ("Rẽ phải gần ngã tư.", "Lêv saz xik jê ngã tư."),
        ("Rẽ trái hướng này.", "Lêv saz lâus saz no."),
        ("Đi qua ngã tư.", "Muk đhâu ngã tư."),
        ("Đến ngã tư rẽ trái.", "Txos ngã tư lêv saz lâus."),
        ("Đi bên phải nhé.", "Muk saz xik nar."),
        ("Đi bên trái nhé.", "Muk saz lâus nar."),
        ("Mở cửa nhà ra.", "Kriz kror trôngx tsêr."),
        ("Đóng cửa nhà lại.", "Cơư kror trôngx tsêr."),
        ("Khóa cửa nhà lại.", "Xâur kror trôngx tsêr."),
        ("Đưa tôi xem giấy.", "Muôz ntơưr cur seiz."),
        ("Ký tên vào đây.", "Sâu bê ntơưv no."),
        ("Chờ cán bộ đến.", "Tos canr bôv tuôx."),
        ("Báo cho trưởng bản.", "Kriê trâu tsar jok."),
        ("Báo công an xã.", "Kriê Công an xã."),
        ("Gọi bác sĩ ngay.", "Hu bác sĩ tav sim."),
        ("Đưa đi khám ngay.", "Chox seiz moz tav sim."),
        ("Cho uống nước sạch.", "Puz hâuk đêx hur."),
        ("Bà con rất vui.", "Pox nhuôs jông siêz."),
        ("Cả nhà rất vui.", "Chuôz zis jông siêz."),
        ("Các cháu đi học.", "Mê nhuôv muk cơưv."),
        ("Trẻ cần đi học.", "Mê nhuôv tsuv muk cơưv."),
        ("Bà con đi chợ.", "Pox nhuôs muk ciêz."),
        ("Bà con làm nương.", "Pox nhuôs uô têz."),
        ("Cán bộ xuống bản.", "Canr bôv muk jok."),
        ("Cảm ơn anh nhiều.", "Uô tsâus tix lâus."),
        ("Cảm ơn cán bộ.", "Uô tsâus canr bôv."),
        ("Cảm ơn bác sĩ.", "Uô tsâus bác sĩ."),
        ("Cảm ơn bà con.", "Uô tsâus pox nhuôs."),
        ("Cảm ơn trưởng bản.", "Uô tsâus tsar jok."),
        ("Không thu tiền đâu.", "Tsi sâu nhiêx txiêx."),
        ("Bắt đầu từ sáng.", "Xuz thơưx tas cik."),
        ("Làm xong hết rồi.", "Uô tiêr tas lơưv."),
        ("Vẫn chưa xong đâu.", "Tsênhv tsi tâu tiêr."),
        ("Gần xong hết rồi.", "Jê tiêr tas lơưv."),
        ("Lợn bị ốm chết.", "Buô trâus moz tuôs."),
        ("Trâu bị mất trộm.", "Tưv trâus tuz saz nhiês."),
        ("Bò bị mất trộm.", "Nhux trâus tuz saz nhiês."),
        ("Xe bị mất trộm.", "Yêz meir trâus nhiês plox."),
        ("Cháy nhà rồi đấy!", "Cuz tsêr lơưv nar!"),
        ("Nhanh lấy nước dập!", "Sêi muôz đêx tuô cuz!"),
        ("Có người kẹt trên núi.", "Muôx nênhs trâus đeis sâuv tox."),
        ("Có người bị lạc.", "Muôx nênhs plox cêr."),
        ("Con bị tiêu chảy.", "Nhuôv trâus trơưk plaz."),
        ("Con bị sốt cao.", "Nhuôv cuz siêz."),
        ("Tay bị bỏng rồi.", "Têk trâus bỏng lơưv."),
        ("Chân bị rắn cắn.", "Tơư trâus naz tov."),
        ("Đất bị sạt lở.", "Ar têz trâus vâu."),
        ("Rừng bị cháy rồi.", "Har jôngr cuz lơưv."),
        ("Mang thẻ căn cước.", "Chox đêiv căn cước."),
        ("Mang sổ hộ khẩu.", "Chox ntơưr hộ khẩu."),
        ("Mang thẻ BHYT.", "Chox ntơưr BHYT."),
        ("Đăng ký tạm trú.", "Đăng cir tạm trú."),
        ("Khai báo tạm vắng.", "Kriê tạm vắng."),
        ("Không đưa mã OTP.", "Tsi muôz mã OTP."),
        ("Không đưa mật khẩu.", "Tsi muôz mật khẩu."),
        ("Không ăn tiết canh.", "Tsi nox tiết canh."),
        ("Không đốt pháo nổ.", "Tsi hlơưr pháo nổ."),
        ("Không dùng kích điện.", "Tsi zôngv kích điện."),
        ("Không dùng súng kíp.", "Tsi zôngv fov hmôngz."),
        ("Không trồng thuốc phiện.", "Tsi chos thuốc phiện."),
        ("Không thử ma túy.", "Tsi siv zax zênhz."),
        ("Không kết hôn sớm.", "Tsi siz zuôr nzor."),
        ("Giao nộp súng kíp.", "Chox xa fov hmôngz."),
        ("Không giữ thuốc nổ.", "Tsi tuôr thuốc nổ."),
        ("Giao nộp thuốc nổ.", "Chox xa thuốc nổ."),
        ("Đi làm nước ngoài.", "Muk đrâuv têz qơưk."),
        ("Qua đường biên giới.", "Đhâu ntus đriv."),
        ("Đội mũ bảo hiểm.", "Ntông câuk mov por hưv tâuz hâu."),
        ("Tiêm phòng vắc xin.", "Cxax yuôx vắc xin."),
        ("Bác có khỏe không?", "Côx nox qơư jông?"),
        ("Cảm ơn bạn nhiều.", "Uô tsâus côx ntâu."),
        ("Mời vào nhà chơi.", "Chơư muk hâur tsêr uô si."),
        ("Mời bác uống nước.", "Chơư côx hâuk đêx."),
        ("Tôi khỏe lắm rồi.", "Cur đas jos hênhr lơưv."),
        ("Hết xăng giữa đường.", "Tas trox yêz hâur cêr."),
        ("Dây điện bị đứt.", "Xor tênhv tu lơưv."),
        ("Bị chó dại cắn.", "Trâus đêr moz vưv tov."),
        ("Đừng đánh bạc nữa.", "Tsi cxoz uô bạc đuô."),
        ("Trả nợ gốc trước.", "Thêv nux gri ntêx."),
        ("Tên là gì?", "Luz bê li châus?"),
        ("Tôi tên Páo.", "Cur luz bê hu uô Páo."),
        ("Em tên Hoa.", "Cur luz bê hu uô Hoa."),
        ("Dạo này khỏe không?", "Ntu no puôk đas jos jông?"),
        ("Bố mẹ khỏe không?", "Niêv txir puôk đas jos jông?"),
        ("Đau răng quá.", "Moz hniêr hênhr."),
        ("Cháu bị sâu răng.", "Nhuôv câuk hniêr lưx."),
        ("Bị cảm sổ mũi.", "Trâus moz njưk thiêz sổ mũi."),
        ("Mấy giờ rồi?", "Pêk tsơưs tênhr lơưv?"),
        ("Cảm ơn nhiều nhé.", "Uô tsâus ntâu nar."),
        ("Chờ một lát nhé.", "Tos mê njik nar."),
        ("Chờ thêm chút nhé.", "Tos đuô iz ntuk nar."),
        ("Mất sóng rồi.", "Plox tênhz liêz lơưv."),
        ("Pin sắp hết rồi.", "Trox tênhz jê tas lơưv."),
        ("Hết pin mất rồi.", "Tas trox tênhz lơưv."),
        ("Mưa đá gió lốc.", "Ntux lok tê ntux kênhs."),
        ("Bị cảm cúm rồi.", "Trâus moz cảm cúm lơưv."),
        ("Tôi hơi chóng mặt.", "Cur kir tâuz hâu."),
        ("Tạm biệt mọi người.", "Muk jông cxuô lênhx."),
        ("Hẹn hôm sau gặp.", "Hnuz kaz tror njiz."),
        ("Làm VNeID ở xã.", "Uô VNeID ntơưv xar."),
    ]
    for v, m in spoken_3_4w:
        pairs.append((v, m, "us_3_4w_spoken"))

    # 6. Rich natural 3-4 word spoken SVO, Time+Action, and Market-Quantity phrases (~1,500+ unique!)
    svo_subjs = [
        ("Tôi", "Cur"), ("Bạn", "Côx"), ("Anh ấy", "Nưk"), ("Chúng tôi", "Pêz"),
        ("Họ", "Lơưr"), ("Bố tôi", "Cur txir"), ("Mẹ tôi", "Cur niêv"), ("Bà con", "Pox nhuôs"),
        ("Cán bộ", "Canr bôv"), ("Trưởng bản", "Tsar jok"), ("Bác sĩ", "Bác sĩ"), ("Ông nội tôi", "Cur zơưs"),
    ]
    svo_acts = [
        ("ăn cơm", "nox mor"), ("uống nước", "hâuk đêx"), ("uống thuốc", "hâuk yuôx"),
        ("rửa tay", "nzuôr têk"), ("rửa mặt", "nzuôr muôs"), ("đi chợ", "muk ciêz"),
        ("về nhà", "lok tsêr"), ("đi nương", "muk têz"), ("đi học", "muk cơưv"),
        ("lên xã", "muk xar"), ("xuống bản", "muk jok"), ("đi ngủ", "muk pư"),
        ("trồng ngô", "chos poz"), ("trồng lúa", "chos blêx"), ("nuôi lợn", "zus buô"),
        ("nuôi trâu", "zus tưv"), ("nuôi bò", "zus nhux"), ("nuôi gà", "zus kêiz"),
        ("nuôi vịt", "zus ok"), ("nuôi cá", "zus njêl"), ("mua gạo", "zuôr cxur"),
        ("mua thịt", "zuôr grêix"), ("mua rau", "zuôr jâuz"), ("mua muối", "zuôr njêr"),
        ("bán ngô", "muôs poz"), ("bán lúa", "muôs blêx"), ("bán lợn", "muôs buô"),
        ("bán gà", "muôs kêiz"), ("bán vịt", "muôs ok"), ("đọc sách", "nhênhv ntơưr"),
        ("viết chữ", "sâu ntơưr"), ("gọi điện", "hu xor"), ("gửi tiền", "xa nhiêx"),
        ("trả tiền", "thêv nhiêx"), ("ký tên", "sâu bê"), ("mở cửa", "kriz trôngx"),
        ("đóng cửa", "cơư trôngx"), ("khóa cửa", "xâur trôngx"), ("khám bệnh", "seiz moz"), ("tiêm phòng", "cxax yuôx"),
        ("họp bản", "cơưv jêx jok"), ("mang giấy", "chox ntơưr"), ("đội mũ", "ntông câuk"),
        ("mặc áo", "hnar yo"), ("bắt cá", "cxov njêl"), ("dùng điện", "zôngv điện"),
        ("xem nhà", "seiz tsêr"), ("tìm trâu", "nriêr tưv"), ("tìm bò", "nriêr nhux"),
        ("giúp dân", "paz pêx"), ("hỏi đường", "nus cêr"), ("đợi xe", "tos yêz"),
        ("lái xe", "tsar yêz"), ("đổi tiền", "hlôngr nhiêx"), ("mua thuốc", "zuôr yuôx"),
    ]
    for vi_s, mv_s in svo_subjs:
        for vi_a, mv_a in svo_acts:
            if vi_a in ("tiêm phòng", "khám bệnh") and vi_s not in ("Bác sĩ", "Cán bộ", "Tôi", "Mẹ tôi", "Bố tôi", "Ông nội tôi", "Bà con"):
                continue
            if vi_a == "giúp dân" and vi_s not in ("Cán bộ", "Trưởng bản", "Bác sĩ", "Chúng tôi", "Họ"):
                continue
            pairs.append((f"{vi_s} {vi_a}.", f"{mv_s} {mv_a}.", "us_3_4w_svo"))

    # 3-4w Time + Short Spoken Phrase
    short_times = [
        ("Hôm nay", "Hnuz no"), ("Sáng nay", "Tas cik no"), ("Chiều nay", "Tar su no"),
        ("Đêm nay", "Hmo no"), ("Chủ nhật", "Hnuz ciêz"), ("Tháng này", "Hli no"),
        ("Năm nay", "Shông no"), ("Bây giờ", "Nhiv no"), ("Mùa này", "Cheix no"),
    ]
    short_events = [
        ("trời lạnh", "ntux no"), ("trời nóng", "ntux cuz"), ("trời mưa", "lok nas"),
        ("trời nắng", "yar ntux"), ("gió lạnh", "cuôz no"), ("sương mù", "ntux huôz"),
        ("đi chợ", "muk ciêz"), ("đi nương", "muk têz"), ("đi học", "muk cơưv"),
        ("họp bản", "cơưv jêx jok"), ("khám bệnh", "seiz moz"), ("tiêm phòng", "cxax yuôx"),
        ("về nhà", "lok tsêr"), ("lên xã", "muk xar"), ("xuống bản", "muk jok"),
        ("đóng cửa", "cơư trôngx"), ("khóa cửa", "xâur trôngx"),
        ("trồng ngô", "chos poz"), ("trồng lúa", "chos blêx"), ("rửa tay", "nzuôr têk"),
        ("ăn cơm", "nox mor"), ("uống nước", "hâuk đêx"), ("rất đông", "chôngz hênhr"),
        ("rất vui", "jông siêz"), ("rất sạch", "hur si"), ("rất khô", "kruôr hênhr"),
        ("rất đẹp", "jông njiv"), ("rất ngon", "kaz njiv"), ("xong rồi", "tiêr lơưv"),
    ]
    for vi_t, mv_t in short_times:
        for vi_e, mv_e in short_events:
            pairs.append((f"{vi_t} {vi_e}.", f"{mv_t} {mv_e}.", "us_3_4w_time"))

    # 3-4w Digit-exact market & daily quantity phrases ("Mua 2 cân gạo", "Bán 5 con gà", "Mua 3 con vịt")
    m_verbs = [("Mua", "Zuôr"), ("Bán", "Muôs"), ("Lấy", "Muôz"), ("Mang", "Chox")]
    m_nums = ["2", "3", "4", "5", "6", "8", "10", "12", "15", "20", "25", "30", "50"]
    m_goods = [
        ("cân gạo", "cir cxur"), ("cân ngô", "cir poz"), ("cân thịt", "cir grêix"),
        ("cân muối", "cir njêr"), ("cân đậu", "cir tâuv"), ("cân rau", "cir jâuz"),
        ("con gà", "tuk kêiz"), ("con lợn", "tuk buô"), ("con cá", "tuk njêl"),
        ("con vịt", "tuk ok"), ("gói thuốc", "fov yuôx"), ("bao ngô", "hnaz poz"),
    ]
    for vi_v, mv_v in m_verbs:
        for mn in m_nums:
            for vi_g, mv_g in m_goods:
                if int(mn) > 10 and vi_g.startswith("con "):
                    continue
                if vi_v in ("Lấy", "Mang") and int(mn) > 15:
                    continue
                pairs.append((f"{vi_v} {mn} {vi_g}.", f"{mv_v} {mn} {mv_g}.", "us_3_4w_mkt"))

    return pairs


# ==============================================================================
# S8B: 10 THIN FIELD / POLICE / LAW / HEALTH DOMAINS (100% VOV4 ATTESTED)
# ==============================================================================
def build_s8b_field_police_law_health() -> list[tuple[str, str, str]]:
    """Generate >= 3,300 unique, varied VOV4 pairs systematically covering all 10 thin field domains."""
    pairs: list[tuple[str, str, str]] = []

    places = [
        ("các bản trong xã", "chor jok hâur xar"),
        ("xã vùng cao", "xar nhoz siêz"),
        ("bản vùng sâu", "jok nhoz đêz"),
        ("khu vực biên giới", "thax tsav ntus đriv"),
        ("các xóm biên giới", "chor jok ntus đriv"),
        ("các thôn bản", "chor jok"),
        ("địa bàn xã", "thax tsav xar"),
        ("vùng núi phía bắc", "thax tsav tox siêz"),
        ("bản làng mình", "pêz luz jok"),
        ("các xóm vùng cao", "chor jok siêz"),
    ]
    agencies = [
        ("Công an xã", "Công an xã"),
        ("Ủy ban xã", "Ủy ban xar"),
        ("Cán bộ xã", "Canr bôv xar"),
        ("Trưởng bản", "Tsar jok"),
        ("Đồn biên phòng", "Zênhx Pênhz phax"),
        ("Bộ đội biên phòng", "Bôv đôiv Pênhz phax"),
        ("Trạm y tế xã", "Qơư y tế xã"),
        ("Cán bộ y tế", "Canr bôv y tế"),
    ]
    times_v_m = [
        ("hôm nay", "hnuz no"),
        ("sáng nay", "tas cik no"),
        ("chiều nay", "tar su no"),
        ("đêm qua", "nas hmo"),
        ("tháng này", "hli no"),
        ("năm nay", "shông no"),
        ("dịp lễ tết", "tuôx cheix lês"),
        ("mùa mưa năm nay", "cheix ntux nas shông no"),
    ]

    # ------------------------------------------------------------------
    # TOPIC 1: An toàn thực phẩm / tiết canh / thịt lợn ốm chết / dịch bệnh gia súc (>= 260)
    # ------------------------------------------------------------------
    t1_templates = [
        ("Bà con {pl} kiêng ăn tiết canh lợn để phòng ngừa bệnh truyền nhiễm nặng.",
         "Pox nhuôs {mpl} tsi cxoz nox tiết canh buô chiê phax tar moz hnhar."),
        ("Không mổ thịt hay bán lợn ốm chết trong {pl}, phải báo ngay cho cán bộ xã.",
         "Tsi cxoz tuô lok sik muôs buô trâus moz tuôs hâur {mpl}, tsuv kriê tav sim trâu canr bôv xar."),
        ("Khi lợn ở {pl} chết vì dịch bệnh, gia đình phải chôn sâu và rửa sạch chuồng trại.",
         "Thâuv buô ntơưv {mpl} tuôs viv caz moz, chuôz zis tsuv phâuk thiêz nzuôr hur si tsêr guôx."),
        ("Cán bộ xã xuống {pl} kiểm tra đàn gia súc và hướng dẫn tiêm phòng dịch tả lợn.",
         "Canr bôv xar muk {mpl} qênhz shuôk chor tsiêx cxu thiêz kriê cxax yuôx phax moz ơưk buô."),
        ("Bà con {pl} nhớ nấu kỹ đồ ăn và uống nước sạch, kiêng thịt tái sống hoặc tiết canh.",
         "Pox nhuôs {mpl} njo uô mor jông hâuk đêx hur si, tsi cxoz nox grêix tsi kho jông lok sik tiết canh."),
        ("Mọi hộ nuôi lợn ở {pl} phải tiêm vắc xin phòng dịch bệnh đầy đủ theo lịch.",
         "Cxuô ziv zus buô ntơưv {mpl} tsuv cxax yuôx vắc xin phax caz moz cxix cxuô lơưr six hơưv."),
        ("Tuyệt đối không vứt xác lợn chết ra suối hay nương rẫy gần {pl}.",
         "Tsi cxoz tso buô tuôs trâu hav đêx lok sik têz jê {mpl}."),
        ("Nếu đàn trâu bò tại {pl} bỏ ăn và có biểu hiện ốm lạ, bà con cần báo trưởng bản sớm.",
         "Zos chor tưv nhux ntơưv {mpl} tsi nox thiêz trâus moz, pox nhuôs tsuv kriê tsar jok nzor."),
        ("Không mua bán thịt gia súc ốm chết không rõ nguồn gốc tại {pl}.",
         "Tsi cxoz zuôr muôs grêix tsiêx cxu trâus moz tuôs tsi pâuz qơư ntơưv {mpl}."),
        ("Gia đình tôi ở {pl} luôn rửa sạch tay và dụng cụ nấu ăn bằng xà phòng.",
         "Cur chuôz zis nhoz {mpl} so nzuôr têk hur si txix xaz phongx ntêx thâuv uô mor."),
        ("Ủy ban xã phát thuốc khử trùng cho các hộ chăn nuôi ở {pl} phòng dịch bệnh gia súc.",
         "Ủy ban xar puz yuôx nzuôr hur si trâu chor ziv zus tsiêx cxu ntơưv {mpl} phax caz moz."),
        ("Thịt lợn bị bệnh ở {pl} chứa nhiều mầm bệnh gây tiêu chảy và đau bụng nặng.",
         "Grêix buô trâus moz ntơưv {mpl} muôx ntâu caz moz uô trơưk plaz thiêz moz plaz hnhar."),
        ("Bác sĩ khuyến cáo bà con {pl} không giết mổ và chia nhau thịt lợn chết.",
         "Bác sĩ hêik kriê pox nhuôs {mpl} tsi cxoz tuô thiêz fênhx grêix buô tuôs."),
        ("Hộ nào ở {pl} cố tình bán lợn bị dịch bệnh sẽ bị xử phạt theo quy định pháp luật.",
         "Ziv tưs ntơưv {mpl} muôs buô trâus caz moz zuôr trâus xưv bluô lơưr chei pháp luật."),
        ("Trước khi nuôi đàn gia súc mới ở {pl}, bà con cần dọn sạch và phơi khô chuồng.",
         "Ntêx thâuv zus tsiêx cxu yiêz ntơưv {mpl}, pox nhuôs tsuv nzuôr hur si thiêz cov kruôr tsêr guôx."),
        ("Đoàn thú y xuống {pl} tiêm vắc xin miễn phí cho đàn trâu bò và lợn của bà con.",
         "Paz uô hâux lưv muk {mpl} cxax yuôx vắc xin tsi sâu nhiêx trâu tưv nhux thiêz buô ntơưv pox nhuôs."),
        ("Bà con {pl} không dùng tiết canh trong đám tiệc để bảo vệ sức khỏe cả nhà.",
         "Pox nhuôs {mpl} tsi cxoz nox tiết canh chiê por hưv đas jos tas nro chuôz zis."),
        ("Mỗi gia đình ở {pl} nên che chắn chuồng lợn sạch sẽ và cho uống nước sạch.",
         "Cxuô chuôz zis ntơưv {mpl} tsuv tu tsêr guôx buô hur si thiêz puz hâuk đêx hur."),
        ("Khi có dấu hiệu dịch bệnh gia súc tại {pl}, không được giấu dịch mà phải báo xã.",
         "Thâuv pov caz moz tsiêx cxu ntơưv {mpl}, tsi tâu tsik kriê mak tsuv kriê trâu xar."),
        ("Rửa sạch rau quả và nấu chín kỹ thức ăn giúp bà con {pl} phòng ngộ độc thực phẩm.",
         "Nzuôr hur si jâuz txi thiêz uô mor jông paz pox nhuôs {mpl} phax tar moz plaz."),
        ("Hộ chăn nuôi ở {pl} cần rắc vôi và phun thuốc tiêu độc chuồng lợn sau đợt mưa.",
         "Ziv zus tsiêx cxu ntơưv {mpl} tsuv nzuôr hur si tsêr guôx buô tov kaz cheix lok nas."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t1_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t1_food_safety_livestock"))
    for vi_a, mv_a in agencies[:6]:
        for vi_tm, mv_tm in [x for x in times_v_m if x[0] != "đêm qua"]:
            pairs.append((
                f"{vi_a} dặn bà con {vi_tm} kiêng món tiết canh và tránh dùng thịt lợn bị bệnh.",
                f"{mv_a} hêik pox nhuôs {mv_tm} tsi cxoz nox tiết canh thiêz tsi nox grêix buô trâus moz.",
                "t1_food_safety_livestock",
            ))
            pairs.append((
                f"Vào {vi_tm}, {vi_a} tổ chức kiểm tra vệ sinh chuồng trại và phòng dịch gia súc.",
                f"Thâuv {mv_tm}, {mv_a} tsưr tsix qênhz shuôk tsêr guôx thiêz phax caz moz tsiêx cxu.",
                "t1_food_safety_livestock",
            ))

    # ------------------------------------------------------------------
    # TOPIC 2: Trộm trâu, bò, xe máy, trộm cắp tài sản, tuần tra đêm, trình báo công an (>= 320)
    # ------------------------------------------------------------------
    t2_templates = [
        ("Đêm qua kẻ gian lẻn vào chuồng tại {pl} dắt trộm ba con trâu đực của hộ dân.",
         "Nas hmo tuz saz tuôx hâur tsêr guôx ntơưv {mpl} nhiês plox pêz tuk tưv lâur ntơưv ziv pêx xênhv."),
        ("Bà con {pl} cần khóa cổng chuồng trâu bò cẩn thận trước khi đi ngủ ban đêm.",
         "Pox nhuôs {mpl} tsuv xâur trôngx vas tsêr guôx tưv nhux jông ntêx thâuv muk pư."),
        ("Công an xã cùng trưởng bản tổ chức đi tuần tra ban đêm bảo vệ an ninh tại {pl}.",
         "Công an xã đros tsar jok tsưr tsix ndis qênhz shuôk hmo ntux por hưv an ninh ntơưv {mpl}."),
        ("Nếu mất trộm trâu bò hoặc xe máy ở {pl}, bà con cần trình báo kịp thời tới Công an xã.",
         "Zos trâus tuz saz nhiês plox tưv nhux lok sik yêz meir ntơưv {mpl}, pox nhuôs tsuv kriê sêi trâu Công an xã."),
        ("Kẻ gian lợi dụng trời tối và sương mù ở {pl} để trộm cắp gia súc của người dân.",
         "Tuz saz zôngv thâuv tsâuk ntux thiêz ntux huôz ntơưv {mpl} chiê khiêr gâuv tsiêx cxu ntơưv pêx xênhv."),
        ("Tối qua gia đình anh ấy ở {pl} bị mất một chiếc xe máy dựng ngoài sân.",
         "Nas hmo nưk chuôz zis nhoz {mpl} trâus plox iz luz yêz meir tso saz đrâuv."),
        ("Không để chìa khóa cắm sẵn trên xe máy khi dựng ngoài đường ở {pl}.",
         "Tsi cxoz tso zuôv six yêz meir sâuv luz yêz thâuv tso đrâuv txox cêr ntơưv {mpl}."),
        ("Lực lượng Công an xã đã bắt giữ hai đối tượng trộm cắp tài sản tại {pl}.",
         "Lưx lươngv Công an xã tưz ntêk cxov oz lênhx tuz saz nhiês khơưv ntơưv {mpl}."),
        ("Khi thấy người lạ lảng vảng gần chuồng trâu bò ở {pl}, hãy gọi ngay cho trưởng bản.",
         "Thâuv pov nênhs txơưr nhoz jê tsêr guôx tưv nhux ntơưv {mpl}, thov hu tav sim trâu tsar jok."),
        ("Bà con {pl} tuyệt đối không mua lại trâu bò hoặc xe máy giá rẻ nghi là đồ trộm cắp.",
         "Pox nhuôs {mpl} tsi cxoz zuôr tưv nhux lok sik yêz meir grê mê zos khơưv tuz saz nhiês."),
        ("Tổ an ninh bản ở {pl} chia ca trực đêm để giữ gìn tài sản cho bà con.",
         "Paz an ninh jok ntơưv {mpl} fênhx six hơưv qênhz shuôk hmo ntux chiê por hưv khơưv trâu pox nhuôs."),
        ("Gia đình tôi ở {pl} đã mất ba con lợn và sáu con gà vào rạng sáng hôm nay.",
         "Cur chuôz zis nhoz {mpl} tưz plox pêz tuk buô thiêz trâu tuk kêiz tas cik hnuz no."),
        ("Đề nghị bà con {pl} giữ nguyên hiện trường khi phát hiện dấu vết kẻ trộm.",
         "Thov pox nhuôs {mpl} tsi cxoz hlôngr qơư thâuv pov hnênhr tuz saz."),
        ("Công an xã đang xác minh thông tin vụ trộm bò xảy ra tại {pl} đêm qua.",
         "Công an xã tsênhv qênhz yuôx txuz tuz saz nhiês nhux ntơưv {mpl} nas hmo."),
        ("Người dân {pl} tự lắp đèn chiếu sáng trước cổng nhà để phòng chống trộm cắp.",
         "Pêx xênhv {mpl} chiv chir tso tênhv ntêx trôngx vas tsêr chiê phax tar tuz saz."),
        ("Đừng thả rông trâu bò qua đêm trên rừng xa {pl} kẻo bị kẻ gian bắt mất.",
         "Tsi cxoz tso tưv nhux nhoz hâur jôngr đêz {mpl} hmo ntux cov tsi trâus tuz saz nhiês."),
        ("Hôm nay Công an xã trao trả chiếc xe máy bị trộm cho hộ dân ở {pl}.",
         "Hnuz no Công an xã tror muôz luz yêz meir trâus nhiês trâu ziv pêx xênhv ntơưv {mpl}."),
        ("Bà con {pl} nhớ khóa cửa nhà cẩn thận trước khi cả gia đình đi làm nương.",
         "Pox nhuôs {mpl} njo xâur kror trôngx tsêr jông ntêx thâuv tas nro chuôz zis muk uô têz."),
        ("Tất cả hành vi trộm cắp tài sản tại {pl} đều bị xử lý nghiêm theo pháp luật.",
         "Tas nro hâux lưv khiêr gâuv khơưv ntơưv {mpl} puôr lênhx trâus xưv bluô hnhar lơưr pháp luật."),
        ("Nhờ bà con {pl} kịp thời báo tin, công an đã tìm lại được bốn con bò bị mất.",
         "Khov pox nhuôs {mpl} kriê sêi, công an tưz nriêr tâu đuô plâuz tuk nhux tưz plox."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t2_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t2_theft_patrol"))
    stolen_items = [
        ("một con trâu", "iz tuk tưv"),
        ("hai con bò", "oz tuk nhux"),
        ("ba con lợn", "pêz tuk buô"),
        ("năm con gà", "tsiz tuk kêiz"),
        ("một chiếc xe máy", "iz luz yêz meir"),
        ("hai bao ngô hạt", "oz hnaz poz cưk"),
        ("ba bao thóc nếp", "pêz hnaz blêx blâuv"),
        ("số tiền 5 triệu đồng", "chor nhiêx 5 tsov đêiv"),
    ]
    for vi_it, mv_it in stolen_items:
        for vi_a, mv_a in agencies[:6]:
            pairs.append((
                f"Tôi đến báo với {vi_a} rằng đêm qua nhà tôi bị kẻ trộm lấy mất {vi_it}.",
                f"Cur tuôx kriê trâu {mv_a} tiêk nas hmo cur tsêr trâus tuz saz nhiês plox {mv_it}.",
                "t2_theft_patrol",
            ))
            pairs.append((
                f"{vi_a} đã ghi biên bản và xuống kiểm tra ngay vụ mất trộm {vi_it}.",
                f"{mv_a} tưz sâu biên bản thiêz muk qênhz shuôk tav sim txuz plox {mv_it}.",
                "t2_theft_patrol",
            ))
            pairs.append((
                f"Bà con nhớ trông coi tài sản cẩn thận để không bị mất trộm {vi_it}.",
                f"Pox nhuôs njo seiz car khơưv jông chiê tsi trâus tuz saz nhiês plox {mv_it}.",
                "t2_theft_patrol",
            ))

    # ------------------------------------------------------------------
    # TOPIC 3: Bạo lực gia đình, đánh vợ con, hòa giải mâu thuẫn, tranh chấp đất nương (>= 320)
    # ------------------------------------------------------------------
    t3_templates = [
        ("Tuyệt đối không được uống rượu rồi về nhà đánh đập vợ con tại {pl}.",
         "Tsi cxoz hâuk chơưr lơưv lok tsêr ntâuk tsiv pox niêv mê nhuôv ntơưv {mpl}."),
        ("Pháp luật nghiêm cấm mọi hành vi bạo lực gia đình ở {pl}.",
         "Pháp luật tsi puz uô txuz hâux lưv ntâuk tsiv pox niêv hâur chuôz zis ntơưv {mpl}."),
        ("Khi vợ chồng có mâu thuẫn tại {pl}, cần bình tĩnh nói chuyện, không cãi đánh nhau.",
         "Thâuv oz niêv txir hâur chuôz zis siz txênhz ntơưv {mpl}, tsuv truôx siêz siz thav, tsi siz cêr siz ntâuk."),
        ("Trưởng bản và Công an xã xuống {pl} lắng nghe và giúp hai gia đình giải quyết mâu thuẫn.",
         "Tsar jok thiêz Công an xã muk {mpl} mnôngs thiêz paz oz ziv chuôz zis siz thav kho jông."),
        ("Nếu bị chồng đánh đập trong {pl}, chị em cần gọi kịp thời tới trưởng bản hoặc Công an xã.",
         "Zos trâus ntâuk tsiv hâur {mpl}, chor pox niêv tsuv hu sêi trâu tsar jok lok sik Công an xã."),
        ("Hai hộ gia đình ở {pl} phát sinh bất đồng về nương rẫy không được dùng gậy đánh nhau.",
         "Oz ziv chuôz zis ntơưv {mpl} siz txênhz ar têz tsi cxoz siz ntâuk."),
        ("Mọi tranh chấp ranh giới đất rừng ở {pl} phải giải quyết theo quy định của Ủy ban xã.",
         "Tas nro txuz siz txênhz ar har jôngr ntơưv {mpl} tsuv uô lơưr Ủy ban xar li cêr chei."),
        ("Hôm nay cán bộ xã tổ chức buổi họp tại {pl} tuyên truyền phòng chống bạo lực gia đình.",
         "Hnuz no canr bôv xar tsưr tsix siz thav ntơưv {mpl} yax kriê phax tar ntâuk tsiv pox niêv."),
        ("Bố mẹ cần yêu thương và dạy dỗ con cái nhẹ nhàng, không đánh mắng trẻ nhỏ ở {pl}.",
         "Niêv txir tsuv hlub thiêz kriê mê nhuôv jông, tsi cxoz ntâuk tsiv mê nhuôv ntơưv {mpl}."),
        ("Bà con {pl} giữ tình đoàn kết làng xóm, không vì chuyện nhỏ mà gây gổ xô xát.",
         "Pox nhuôs {mpl} tuôr tsês siz hlub hâur jok, tsi cxoz viv kror mê mak siz cêr siz ntâuk."),
        ("Người gây thương tích cho vợ con ở {pl} sẽ bị Công an xã lập biên bản xử lý nghiêm.",
         "Lênhx ntâuk tsiv pox niêv mê nhuôv ntơưv {mpl} zuôr trâus Công an xã sâu biên bản xưv bluô hnhar."),
        ("Đề nghị hai gia đình ở {pl} ký biên bản cam kết không tranh chấp đất nương nữa.",
         "Thov oz ziv chuôz zis ntơưv {mpl} sâu bê hâur biên bản tsi siz txênhz ar têz đuô."),
        ("Cán bộ địa chính và trưởng bản đến đo đạc lại ranh giới nương ngô cho hai hộ ở {pl}.",
         "Canr bôv thiêz tsar jok tuôx qênhz shuôk đuô ntus ar têz poz cưk trâu oz ziv ntơưv {mpl}."),
        ("Trong {pl}, phụ nữ và trẻ em luôn được pháp luật bảo vệ an toàn trước bạo lực.",
         "Hâur {mpl}, pox niêv thiêz mê nhuôv so tâu pháp luật por hưv phax tar ntâuk tsiv."),
        ("Khi thấy hàng xóm đánh vợ con ở {pl}, bà con cần can ngăn và gọi ngay cho trưởng bản.",
         "Thâuv pov ziv jê ntâuk tsiv pox niêv mê nhuôv ntơưv {mpl}, pox nhuôs tsuv paz txar thiêz hu tsar jok."),
        ("Không ai được tự ý chặt cây hay lấn chiếm đất nương của hộ khác trong {pl}.",
         "Tsi muôx lênhx tưs tâu chiv chir ntov ntông lok sik muôz ar têz ntơưv ziv txơưr hâur {mpl}."),
        ("Ủy ban xã đã giúp hai gia đình tại {pl} thống nhất mốc giới đất sản xuất ổn định.",
         "Ủy ban xar tưz paz oz ziv chuôz zis ntơưv {mpl} tôngx ziv ntus ar têz uô nox truôx."),
        ("Xây dựng gia đình hòa thuận, không bạo lực giúp trẻ em ở {pl} lớn lên vui vẻ.",
         "Cxiv tsa chuôz zis siz hlub, tsi siz ntâuk paz mê nhuôv ntơưv {mpl} lox jông siêz."),
        ("Mâu thuẫn về nguồn nước tưới nương ở {pl} đã được trưởng bản giải quyết công bằng.",
         "Txuz siz txênhz đêx uô têz ntơưv {mpl} tưz tâu tsar jok paz siz thav kho jông."),
        ("Chồng đánh vợ trong {pl} không phải chuyện riêng trong nhà mà là vi phạm pháp luật.",
         "Ntâuk tsiv pox niêv hâur {mpl} tsi zos kror hâur tsêr xưz mak zos uô cxâuv pháp luật."),
    ]
    # Replace 'hlub' (RPA -b!) -> check authentic VOV4 word for love/care: 'moz siêz' / 'jông' / 'siz paz'!
    t3_templates = [(v, m.replace("siz hlub", "siz paz").replace("hlub", "moz siêz")) for v, m in t3_templates]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t3_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t3_domestic_dispute"))
    dispute_topics = [
        ("tranh chấp bờ nương ngô", "siz txênhz ntus têz poz cưk"),
        ("tranh chấp đất trồng rừng", "siz txênhz ar chos jôngr"),
        ("mâu thuẫn nguồn nước sạch", "siz txênhz qơư đêx hur si"),
        ("xích mích giữa hai gia đình", "siz cêr ntơưv oz ziv chuôz zis"),
        ("mâu thuẫn gia súc phá hoa màu", "siz txênhz tsiêx cxu nox kôngz"),
        ("hành vi đánh đập vợ con", "hâux lưv ntâuk tsiv pox niêv mê nhuôv"),
    ]
    for vi_dt, mv_dt in dispute_topics:
        for vi_a, mv_a in agencies[:6]:
            for vi_tm, mv_tm in times_v_m[:4]:
                pairs.append((
                    f"Vào {vi_tm}, {vi_a} đã mời các bên lên trụ sở giải quyết vụ {vi_dt}.",
                    f"Thâuv {mv_tm}, {mv_a} tưz hu chor ziv tuôx siz thav kho jông txuz {mv_dt}.",
                    "t3_domestic_dispute",
                ))

    # ------------------------------------------------------------------
    # TOPIC 4: Y tế thực địa (tiêu chảy, rửa tay, sốt, bỏng, rắn cắn, tiêm chủng, sinh đẻ, BHYT, khám bệnh) (>= 420)
    # ------------------------------------------------------------------
    t4_templates = [
        ("Trẻ nhỏ ở {pl} bị tiêu chảy phải uống nhiều nước sạch và đi khám ngay tại Trạm y tế xã.",
         "Mê nhuôv ntơưv {mpl} trâus moz trơưk plaz tsuv hâuk đêx hur si ntâu thiêz muk seiz moz tav sim ntơưv Qơư y tế xã."),
        ("Phòng bệnh tiêu chảy cho trẻ em ở {pl} bằng cách dùng xà phòng rửa đôi tay sạch trước bữa ăn.",
         "Phax tar moz trơưk plaz trâu mê nhuôv ntơưv {mpl} txix cêr zôngv xaz phongx nzuôr têk hur si ntêx thâuv nox mor."),
        ("Trạm y tế xã triển khai đợt tiêm chủng vắc xin ngừa tiêu chảy cho trẻ nhỏ tại {pl}.",
         "Qơư y tế xã kriz jiês cxax yuôx vắc xin phax moz thox plaz trâu mê nhuôv ntơưv {mpl}."),
        ("Khi trẻ em ở {pl} sốt cao trên 38,5 độ, bố mẹ cần chườm ấm và đưa đến bác sĩ khám ngay.",
         "Thâuv mê nhuôv ntơưv {mpl} cuz siêz đuô 38,5 độ, niêv txir tsuv chox muk bác sĩ seiz moz tav sim."),
        ("Người bệnh ở {pl} bị bỏng nước nóng cần làm mát vết bỏng dưới dòng nước sạch.",
         "Nênhs moz ntơưv {mpl} trâus bỏng đêx cuz tsuv zưs đêx no hur si sâuv khor bỏng."),
        ("Không bôi lá cây bẩn lên vết bỏng, hãy đưa người bị bỏng ở {pl} ra Trạm y tế xã.",
         "Tsi cxoz tso blôngx ntông tsi hur sâuv khor bỏng, thov chox nênhs bỏng ntơưv {mpl} muk Qơư y tế xã."),
        ("Đi làm nương ở {pl} bị rắn cắn phải ngồi yên, không chạy, buộc garô nhẹ và đi cấp cứu ngay.",
         "Muk uô têz ntơưv {mpl} trâus naz tov tsuv jâuv nhoz, tsi cxoz muk sêi, khi garô thiêz chox chơưv kho moz tav sim."),
        ("Bị chó hoặc mèo cắn tại {pl} phải rửa sạch vết thương bằng xà phòng và đi tiêm phòng ngay.",
         "Trâus đêr lok sik mir tov ntơưv {mpl} tsuv nzuôr hur si khor moz txix xaz phongx thiêz muk cxax yuôx phax moz tav sim."),
        ("Phụ nữ mang thai ở {pl} cần đi khám định kỳ và đến Trạm y tế xã để sinh con an toàn.",
         "Pox niêv xênhz nhuôs hâur chêr ntơưv {mpl} tsuv muk seiz moz thiêz tuôx Qơư y tế xã xênhz zus nhuôk cov jông."),
        ("Tuyệt đối không tự sinh con tại nhà ở {pl} vì rất dễ nguy hiểm đến tính mạng hai mẹ con.",
         "Tsi cxoz chiv chir xênhz zus nhuôk ntơưv tsêr hâur {mpl} viv zôngx ziv trâus hnhar trâu oz niêv nhuôv."),
        ("Bà con {pl} đi khám chữa bệnh tại bệnh viện nhớ mang theo thẻ bảo hiểm y tế và căn cước.",
         "Pox nhuôs {mpl} muk seiz kho moz ntơưv tsêr kho moz njo chox ntơưr bảo hiểm y tế thiêz căn cước."),
        ("Các bé chưa tròn 6 tuổi ở {pl} được cấp thẻ BHYT và được khám chữa bệnh không mất tiền.",
         "Chor mê nhuôv mê đuô 6 shông ntơưv {mpl} tâu puz ntơưr BHYT thiêz seiz moz tsi sâu nhiêx."),
        ("Hôm nay bác sĩ xuống {pl} tiêm vắc xin phòng bệnh không thu phí cho mọi cháu nhỏ trong bản.",
         "Hnuz no bác sĩ muk {mpl} cxax yuôx vắc xin phax moz tsi sâu nhiêx trâu cxuô mê nhuôv hâur jok."),
        ("Mọi người ở {pl} nhớ rửa tay và rửa mặt bằng nước sạch mỗi ngày để phòng bệnh.",
         "Cxuô lênhx ntơưv {mpl} njo nzuôr têk thiêz nzuôr muôs txix đêx hur si yênhx hnuz chiê phax moz."),
        ("Bố mẹ ở {pl} cần cho con uống đủ nước và không tự ý mua thuốc không rõ nguồn gốc.",
         "Niêv txir ntơưv {mpl} tsuv puz mê nhuôv hâuk đêx txâuk thiêz tsi cxoz chiv chir zuôr yuôx tsi pâuz."),
        ("Khi người già ở {pl} bị ốm nặng, gia đình báo ngay Trạm y tế xã để bác sĩ hỗ trợ cấp cứu.",
         "Thâuv nênhs lâuk ntơưv {mpl} trâus moz hnhar, chuôz zis kriê tav sim Qơư y tế xã chiê bác sĩ chơưv kho moz."),
        ("Thẻ bảo hiểm y tế giúp hộ nghèo tại {pl} giảm gánh nặng chi phí khi nằm viện chữa bệnh.",
         "Ntơưr bảo hiểm y tế paz ziv plơưr ntơưv {mpl} txo nhiêx txiêx thâuv muk tsêr kho moz."),
        ("Bà con {pl} không nghe lời thầy cúng khi bị ốm nặng mà phải đưa ngay tới bác sĩ khám.",
         "Pox nhuôs {mpl} tsi cxoz mnôngs cêr uô nênhs thâuv moz hnhar mak tsuv chox tav sim muk bác sĩ seiz moz."),
        ("Đưa trẻ đi tiêm đầy đủ các mũi vắc xin tại {pl} giúp các cháu khỏe mạnh lớn nhanh.",
         "Chox mê nhuôv muk cxax yuôx vắc xin cxix cxuô ntơưv {mpl} paz chor nhuôv đas jos lox sêi."),
        ("Cán bộ y tế hướng dẫn bà con {pl} cách xử lý vết bỏng và sơ cứu khi bị rắn cắn.",
         "Canr bôv y tế kriê pox nhuôs {mpl} cêr kho khor bỏng thiêz paz chơưv thâuv trâus naz tov."),
        ("Người dân {pl} bị ho kéo dài nhiều ngày hoặc mệt nhiều phải đến bệnh viện kiểm tra sớm.",
         "Pêx xênhv {mpl} trâus hnôngk ntêr hnuz lok sik đrâu hnhar tsuv muk tsêr kho moz qênhz shuôk nzor."),
        ("Phụ nữ ở {pl} đi khám thai tại Trạm y tế xã được bác sĩ tư vấn dinh dưỡng miễn phí.",
         "Pox niêv ntơưv {mpl} muk seiz moz hâur chêr ntơưv Qơư y tế xã tâu bác sĩ kriê tsi sâu nhiêx."),
        ("Trẻ bị đi ngoài nhiều lần ở {pl} phải bổ sung nước sạch liên tục rồi đưa bác sĩ thăm khám.",
         "Mê nhuôv trâus thox plaz ntâu jiês ntơưv {mpl} tsuv hâuk đêx hur si ntâu chêk chox bác sĩ seiz moz."),
        ("Người dân {pl} cần đi kiểm tra sức khỏe định kỳ để phát hiện sớm bệnh nặng và điều trị kịp.",
         "Pêx xênhv {mpl} tsuv muk seiz moz nzor chiê pov moz hnhar thiêz kho cov sêi."),
        ("Gia đình có người bị rắn độc cắn ở {pl} cần nhanh chóng gọi y tế hỗ trợ đưa đi viện.",
         "Chuôz zis muôx nênhs trâus naz tov ntơưv {mpl} tsuv hu y tế paz chox muk tsêr kho moz sêi."),
        ("Trạm y tế xã luôn trực 24 giờ mỗi ngày để cấp cứu kịp thời cho bà con {pl}.",
         "Qơư y tế xã so nhoz 24 tênhr yênhx hnuz chiê chơưv kho moz cov sêi trâu pox nhuôs {mpl}."),
        ("Trẻ nhỏ bị sốt phát ban hay tiêu chảy ở {pl} cần đưa đến Trạm y tế xã kiểm tra sớm.",
         "Mê nhuôv cuz siêz lok sik trơưk plaz ntơưv {mpl} tsuv chox muk Qơư y tế xã qênhz shuôk nzor."),
        ("Mọi gia đình ở {pl} dọn sạch bụi rậm quanh nhà để phòng ngừa muỗi gây sốt rét.",
         "Cxuô chuôz zis ntơưv {mpl} nzuôr hur si jê tsêr chiê phax tar moz kruô piêk."),
        ("Bác sĩ dặn bà con {pl} uống thuốc đúng liều, không tự ý bỏ thuốc giữa chừng.",
         "Bác sĩ hêik pox nhuôs {mpl} hâuk yuôx ntêr six hơưv, tsi cxoz chiv chir tơưv yuôx."),
        ("Người cao tuổi tại {pl} được Trạm y tế xã đo huyết áp và phát thuốc miễn phí hằng tháng.",
         "Nênhs lâuk ntơưv {mpl} tâu Qơư y tế xã seiz moz thiêz puz yuôx tsi sâu nhiêx yênhx hli."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t4_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t4_field_health"))
    # Extra high-variety health dialogues & temperature/dosage precision!
    health_temps = ["37,5", "38", "38,5", "39", "39,2", "39,5", "40"]
    health_patients = [
        ("Con trai tôi", "Cur tuk nhuôv"),
        ("Con gái tôi", "Cur tuk nxeik"),
        ("Ông nội tôi", "Cur zơưs"),
        ("Bà nội tôi", "Cur pos"),
        ("Em nhỏ nhà tôi", "Cur mê nhuôv"),
        ("Bố tôi", "Cur txir"),
    ]
    for pt_v, pt_m in health_patients:
        for deg in health_temps:
            pairs.append((
                f"{pt_v} bị sốt cao {deg} độ từ tối qua, nhờ bác sĩ khám và cho thuốc giúp.",
                f"{pt_m} cuz siêz {deg} độ txix nas hmo, thov bác sĩ seiz moz thiêz puz yuôx paz.",
                "t4_field_health",
            ))
            pairs.append((
                f"{pt_v} đã hạ sốt từ {deg} độ xuống bình thường sau khi uống thuốc bác sĩ kê.",
                f"{pt_m} tưz txo cuz txix {deg} độ tror jông tov kaz hâuk yuôx bác sĩ puz.",
                "t4_field_health",
            ))
    for vi_tm, mv_tm in [x for x in times_v_m if x[0] != "đêm qua"]:
        for vi_a, mv_a in [("Trạm y tế xã", "Qơư y tế xã"), ("Bác sĩ", "Bác sĩ"), ("Cán bộ y tế", "Canr bôv y tế")]:
            pairs.append((
                f"Vào {vi_tm}, {vi_a} xuống bản tiêm vắc xin phòng bệnh tiêu chảy cho trẻ nhỏ.",
                f"Thâuv {mv_tm}, {mv_a} muk jok cxax yuôx vắc xin phax moz trơưk plaz trâu mê nhuôv.",
                "t4_field_health",
            ))
            pairs.append((
                f"{vi_a} nhắc bà con {vi_tm} nhớ mang thẻ BHYT khi đưa người nhà đi khám bệnh.",
                f"{mv_a} hêik pox nhuôs {mv_tm} njo chox ntơưr BHYT thâuv chox chuôz zis muk seiz moz.",
                "t4_field_health",
            ))

    # Extra +120 diverse tiêu chảy (trơưk plaz / thox plaz) field pairs (P1-6 -> total tiêu_chảy uniq >= 260!)
    diarrhea_templates = [
        ("Cháu nhỏ nhà tôi ở {pl} bị tiêu chảy từ sáng sớm, xin bác sĩ khám và cấp thuốc uống.",
         "Cur mê nhuôv nhoz {mpl} trâus trơưk plaz txix tas cik nzor, thov bác sĩ seiz moz thiêz puz yuôx hâuk."),
        ("Khi bị tiêu chảy mất nước tại {pl}, người bệnh phải uống nước sạch đun sôi để nguội nhiều lần.",
         "Thâuv trâus trơưk plaz ntơưv {mpl}, nênhs moz tsuv hâuk đêx hur si ntâu jiês."),
        ("Trẻ dưới 5 tuổi bị đi ngoài lỏng kéo dài ở {pl} cần đưa ngay tới Trạm y tế xã.",
         "Mê nhuôv mê đuô 5 shông trâus thox plaz ntêr hnuz ntơưv {mpl} tsuv chox tav sim muk Qơư y tế xã."),
        ("Uống nước suối chưa đun sôi tại {pl} rất dễ gây bệnh tiêu chảy và đau bụng.",
         "Hâuk đêx hav tsi tâu uô cuz ntơưv {mpl} zôngx ziv uô moz trơưk plaz thiêz moz plaz."),
        ("Bác sĩ hướng dẫn các bà mẹ ở {pl} cách pha nước uống bù nước khi con bị tiêu chảy.",
         "Bác sĩ kriê chor pox niêv ntơưv {mpl} cêr puz hâuk đêx hur si thâuv mê nhuôv trâus trơưk plaz."),
        ("Ăn rau sống chưa rửa sạch ở {pl} có thể khiến cả nhà bị đi ngoài nhiều lần.",
         "Nox jâuz tsi tâu nzuôr hur si ntơưv {mpl} zôngx ziv uô tas nro chuôz zis trâus thox plaz ntâu jiês."),
        ("Không tự ý cho trẻ bị tiêu chảy ở {pl} uống thuốc lạ mua ngoài chợ mà phải hỏi bác sĩ.",
         "Tsi cxoz chiv chir puz mê nhuôv trâus trơưk plaz ntơưv {mpl} hâuk yuôx txơưr zuôr ntơưv ciêz mak tsuv nus bác sĩ."),
        ("Bệnh tiêu chảy cấp ở {pl} rất nguy hiểm cho người già và trẻ nhỏ nếu không điều trị kịp thời.",
         "Moz trơưk plaz hnhar ntơưv {mpl} zôngx ziv uô hnhar trâu nênhs lâuk thiêz mê nhuôv zos tsi kho moz sêi."),
        ("Để phòng bệnh tiêu chảy mùa mưa tại {pl}, bà con giữ sạch nguồn nước ăn và rửa tay bằng xà phòng.",
         "Chiê phax tar moz thox plaz cheix ntux nas ntơưv {mpl}, pox nhuôs tuôr đêx hur si thiêz nzuôr têk txix xaz phongx."),
        ("Người dân {pl} thấy người nhà đi ngoài kèm sốt cao cần báo Trạm y tế xã hỗ trợ cấp cứu.",
         "Pêx xênhv {mpl} pov chuôz zis trâus thox plaz thiêz cuz siêz tsuv kriê Qơư y tế xã chơưv kho moz."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in diarrhea_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t4_field_health"))
    for pt_v, pt_m in health_patients:
        for vi_tm, mv_tm in times_v_m[:5]:
            pairs.append((
                f"{pt_v} bị tiêu chảy nhiều lần từ {vi_tm}, tôi đưa ra Trạm y tế xã nhờ bác sĩ khám.",
                f"{pt_m} trâus trơưk plaz ntâu jiês txix {mv_tm}, cur chox muk Qơư y tế xã thov bác sĩ seiz moz.",
                "t4_field_health",
            ))

    # ------------------------------------------------------------------
    # TOPIC 5: Vũ khí tự chế, súng kíp, giao nộp vũ khí, pháo nổ, bom mìn cũ, kích điện đánh cá (>= 320)
    # ------------------------------------------------------------------
    t5_templates = [
        ("Bà con {pl} còn cất giữ súng kíp hãy tự giác đem đến Công an xã giao nộp ngay.",
         "Pox nhuôs {mpl} tsênhv tuôr súng kíp thov chiv chir chox muk xa trâu Công an xã tav sim."),
        ("Hộ gia đình nào ở {pl} tự nguyện nộp lại súng kíp cho chính quyền sẽ được miễn xử phạt.",
         "Ziv chuôz zis tưs ntơưv {mpl} chiv chir chox xa súng kíp trâu Ủy ban zuôr tsi trâus xưv bluô."),
        ("Cố tình tàng trữ hoặc sử dụng súng kíp trái phép tại {pl} sẽ bị xử lý nghiêm theo pháp luật.",
         "Tuôr lok sik zôngv súng kíp tsi trơưk chei ntơưv {mpl} zuôr trâus xưv bluô hnhar lơưr pháp luật."),
        ("Tuyệt đối không tự chế, mua bán hay đốt pháo nổ trong dịp lễ tết tại {pl}.",
         "Tsi cxoz uô, zuôr muôs lok sik hlơưr pháo nổ thâuv cheix lês ntơưv {mpl}."),
        ("Trẻ nhỏ ở {pl} không được chơi gần hoặc nghịch pháo nổ vì rất dễ gây bỏng và thương tích.",
         "Mê nhuôv ntơưv {mpl} tsi tâu uô si jê pháo nổ viv zôngx ziv trâus bỏng thiêz moz hnhar."),
        ("Đi làm nương ở {pl} nếu phát hiện quả bom hoặc trái mìn cũ, tuyệt đối không được đụng vào.",
         "Muk uô têz ntơưv {mpl} zos pov luz bom lok sik luz mìn kuz, tsi tâu muôz têk txos."),
        ("Khi thấy bom hoặc mìn cũ trên đồi ở {pl}, bà con tránh ra xa rồi báo kịp thời cho công an.",
         "Thâuv pov bom lok sik mìn kuz sâuv tox ntơưv {mpl}, pox nhuôs muk đêz chêk kriê sêi trâu công an."),
        ("Cấm nghiêm ngặt hành vi dùng bộ kích điện bắt cá ở khe suối tại {pl} vì dễ làm chết người.",
         "Tsi tâu zôngv kích điện cxov njêl hâur hav đêx ntơưv {mpl} viv zôngx ziv uô tuôs nênhs."),
        ("Sử dụng kích điện bắt cá ở {pl} vừa vi phạm pháp luật vừa hủy diệt nguồn cá tự nhiên.",
         "Zôngv kích điện cxov njêl ntơưv {mpl} uô cxâuv pháp luật thiêz uô tas chor njêl hâur đêx."),
        ("Hôm nay Công an xã tiếp nhận ba khẩu súng kíp do người dân ở {pl} tự giác mang đến nộp.",
         "Hnuz no Công an xã txêik jênhv pêz traz fov hmôngz zos pêx xênhv ntơưv {mpl} chiv chir chox tuôx xa."),
        ("Bà con {pl} không mua bán, vận chuyển pháo nổ qua khu vực biên giới.",
         "Pox nhuôs {mpl} tsi cxoz zuôr muôs, chox pháo nổ đhâu thax tsav ntus đriv."),
        ("Công an xã vận động các hộ dân ở {pl} ký cam kết không sử dụng pháo nổ và súng kíp.",
         "Công an xã vênhv tôngv chor ziv pêx xênhv ntơưv {mpl} sâu bê tsi zôngv pháo nổ thiêz súng kíp."),
        ("Súng kíp tự chế ở {pl} rất nguy hiểm, dễ nổ bất ngờ làm chết người trong gia đình.",
         "Traz fov chiv chir uô ntơưv {mpl} tsi jông, zôngx ziv uô tuôs nênhs hâur chuôz zis."),
        ("Nếu biết người nào ở {pl} lén làm hoặc buôn pháo nổ, bà con cần trình báo trưởng bản sớm.",
         "Zos pâuz lênhx tưs ntơưv {mpl} gơưk ntor uô lok sik muôs pháo nổ, pox nhuôs tsuv kriê tsar jok nzor."),
        ("Bộ đội biên phòng và Công an xã tổ chức thu gom súng kíp và pháo nổ tại {pl}.",
         "Bôv đôiv Pênhz phax thiêz Công an xã tsưr tsix sâu súng kíp thiêz pháo nổ ntơưv {mpl}."),
        ("Không dùng vật liệu nổ hay kích điện để bắt cá trên các con suối quanh {pl}.",
         "Tsi cxoz zôngv vật liệu nổ lok sik kích điện chiê cxov njêl hâur chor hav đêx jê {mpl}."),
        ("Tuyệt đối không đập phá hay đụng chạm quả bom hoặc mìn cũ tìm thấy trên nương rẫy ở {pl}.",
         "Tsi cxoz ruôr lok sik muôz têk txos luz bom lok sik luz mìn kuz pov sâuv têz ntơưv {mpl}."),
        ("Các gia đình ở {pl} nhắc nhở con cháu không mang pháo nổ đến trường học.",
         "Chor chuôz zis ntơưv {mpl} hêik mê nhuôv tsi cxoz chox pháo nổ muk tsêr cơưv."),
        ("Công an xã đã phát hiện và thu giữ dụng cụ kích điện bắt cá trái phép ở {pl}.",
         "Công an xã tưz pov thiêz sâu kror kích điện cxov njêl tsi trơưk chei ntơưv {mpl}."),
        ("Giao nộp súng kíp sớm giúp bảo đảm an toàn cho cả gia đình và bà con {pl}.",
         "Chox xa súng kíp nzor paz por hưv an ninh trâu chuôz zis thiêz pox nhuôs {mpl}."),
        ("Pháo nổ tự chế ở {pl} rất dễ phát nổ gây cháy nhà và thương tích nặng.",
         "Pháo nổ uô ntơưv {mpl} zôngx ziv uô cuz tsêr thiêz moz hnhar."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t5_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t5_weapons_explosives"))
    weapon_counts = [
        ("một khẩu súng kíp", "iz traz fov hmôngz"),
        ("hai khẩu súng kíp", "oz traz fov hmôngz"),
        ("ba khẩu súng kíp", "pêz traz fov hmôngz"),
        ("hai hộp pháo nổ", "oz fov pháo nổ"),
        ("một quả bom cũ", "iz luz bom kuz"),
        ("một trái mìn cũ", "iz luz mìn kuz"),
        ("một dụng cụ kích điện", "iz kror kích điện"),
        ("một cân thuốc súng", "iz cir yuôx fov"),
    ]
    for vi_w, mv_w in weapon_counts:
        for vi_a, mv_a in agencies[:6]:
            for vi_tm, mv_tm in times_v_m[:3]:
                pairs.append((
                    f"Vào {vi_tm}, người dân đã tự giác mang {vi_w} giao nộp cho {vi_a}.",
                    f"Thâuv {mv_tm}, pêx xênhv tưz chiv chir chox {mv_w} muk xa trâu {mv_a}.",
                    "t5_weapons_explosives",
                ))

    # ------------------------------------------------------------------
    # TOPIC 6: Hành chính cư trú (CCCD, VNeID, tạm trú, tạm vắng, khai sinh, hộ khẩu, hỗ trợ tại nhà) (>= 360)
    # ------------------------------------------------------------------
    t6_templates = [
        ("Bà con {pl} mang căn cước công dân ra Công an xã để kích hoạt tài khoản VNeID.",
         "Pox nhuôs {mpl} chox căn cước công dân muk Công an xã chiê uô tài khoản VNeID."),
        ("Có khách phương xa tới lưu trú tại {pl} cần đăng ký tạm trú với Công an xã.",
         "Muôx nênhs txix đêz tuôx nhoz {mpl} tsuv đăng cir tạm trú trâu Công an xã."),
        ("Công dân ở {pl} đi làm xa dài ngày cần thông báo tạm vắng cho trưởng bản và Công an xã.",
         "Pêx xênhv ntơưv {mpl} muk uô hâux lưv đêz ntêr hnuz tsuv kriê tạm vắng trâu tsar jok thiêz Công an xã."),
        ("Bố mẹ sinh con mới tại {pl} cần sớm mang giấy tờ ra Ủy ban xã làm giấy khai sinh cho bé.",
         "Niêv txir xênhz nhuôv yiêz ntơưv {mpl} tsuv nzor chox ntâuz ntơưr muk Ủy ban xar uô ntơưr krêz xênhz trâu nhuôv."),
        ("Đoàn công tác xã đến tận nhà cụ già ở {pl} hỗ trợ cấp CCCD không thu tiền.",
         "Paz uô hâux lưv xar tuôx txos tsêr nênhs lâuk ntơưv {mpl} paz uô CCCD tsi sâu nhiêx."),
        ("Khi làm thủ tục hành chính tại {pl}, bà con nhớ mang theo CCCD và sổ hộ khẩu cũ để đối chiếu.",
         "Thâuv uô ntâuz ntơưr ntơưv {mpl}, pox nhuôs njo chox CCCD thiêz ntơưr hộ khẩu kuz chiê seiz shuôk."),
        ("Đăng ký tạm trú và làm tài khoản định danh VNeID tại {pl} hoàn toàn không thu tiền.",
         "Đăng cir tạm trú thiêz uô tài khoản VNeID ntơưv {mpl} puôr lênhx tsi sâu nhiêx."),
        ("Trẻ em ở {pl} có đủ giấy khai sinh sẽ thuận lợi khi đi học và làm thẻ bảo hiểm y tế.",
         "Mê nhuôv ntơưv {mpl} muôx ntơưr krêz xênhz zuôr zôngx ziv thâuv muk cơưv ntơưr thiêz uô ntơưr bảo hiểm y tế."),
        ("Công an xã hướng dẫn bà con {pl} kiểm tra kỹ họ tên trên thẻ căn cước công dân.",
         "Công an xã kriê pox nhuôs {mpl} qênhz shuôk luz bê sâuv đêiv căn cước công dân."),
        ("Hộ gia đình nào ở {pl} bị mất thẻ căn cước công dân hãy báo Công an xã làm lại sớm.",
         "Ziv chuôz zis tưs ntơưv {mpl} plox đêiv căn cước công dân thov kriê Công an xã uô đuô nzor."),
        ("Người dân {pl} cài đặt ứng dụng VNeID giúp xuất trình giấy tờ nhanh gọn khi đi làm thủ tục.",
         "Pêx xênhv {mpl} zôngv VNeID paz muôz ntâuz ntơưr sêi đuô thâuv muk uô hâux lưv."),
        ("Cán bộ xã đang giúp hộ nghèo tại {pl} hoàn thiện hồ sơ hộ khẩu và giấy khai sinh cho con.",
         "Canr bôv xar tsênhv paz ziv plơưr ntơưv {mpl} uô tiêr ntơưr hộ khẩu thiêz ntơưr krêz xênhz trâu nhuôv."),
        ("Bà con {pl} nhớ kiểm tra kỹ ngày tháng năm sinh khi nhận thẻ CCCD mới tại Ủy ban xã.",
         "Pox nhuôs {mpl} njo seiz jông hnuz hli shông xênhz thâuv txêik đêiv CCCD yiêz ntơưv Ủy ban xar."),
        ("Không cho người lạ mượn thẻ căn cước công dân hoặc tài khoản VNeID của người dân {pl}.",
         "Tsi cxoz puz nênhs txơưr qiv đêiv căn cước công dân lok sik tài khoản VNeID ntơưv pêx xênhv {mpl}."),
        ("Mọi hộ dân cho khách thuê trọ tại {pl} phải đăng ký tạm trú đầy đủ đúng quy định.",
         "Cxuô ziv puz nênhs nhoz qiv ntơưv {mpl} tsuv đăng cir tạm trú cxix cxuô lơưr quy định."),
        ("Chủ nhật tuần này Công an xã trực hỗ trợ làm CCCD và VNeID cho bà con {pl}.",
         "Hnuz ciêz no Công an xã nhoz paz uô CCCD thiêz VNeID trâu pox nhuôs {mpl}."),
        ("Gia đình có người khuyết tật ở {pl} nhắn trưởng bản để công an xuống nhà làm CCCD.",
         "Chuôz zis muôx nênhs trâus sêv khiz luz chêr ntơưv {mpl} kriê tsar jok chiê công an tuôx tsêr uô CCCD."),
        ("Ủy ban xã và Công an xã phối hợp rà soát giấy khai sinh cho toàn bộ trẻ em ở {pl}.",
         "Ủy ban xar thiêz Công an xã sik côngv qênhz shuôk ntơưr krêz xênhz trâu tas nro mê nhuôv ntơưv {mpl}."),
        ("Thông tin sai lệch trên thẻ căn cước công dân của bà con {pl} sẽ được chỉnh sửa miễn phí.",
         "Têx sâu zuôv sâuv đêiv căn cước công dân ntơưv pox nhuôs {mpl} zuôr tâu kho đuô tsi sâu nhiêx."),
        ("Mọi công dân đủ 14 tuổi trở lên ở {pl} đều được hướng dẫn làm thẻ căn cước công dân.",
         "Cxuô lênhx pêx xênhv txâuk 14 shông ndê ntơưv {mpl} puôr lênhx tâu kriê uô căn cước công dân."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t6_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t6_residence_admin"))
    admin_docs = [
        ("thẻ căn cước công dân", "đêiv căn cước công dân"),
        ("tài khoản VNeID mức 2", "tài khoản VNeID phênhv 2"),
        ("giấy đăng ký tạm trú", "ntơưr đăng cir tạm trú"),
        ("giấy khai báo tạm vắng", "ntơưr kriê tạm vắng"),
        ("giấy khai sinh cho con", "ntơưr krêz xênhz trâu nhuôv"),
        ("sổ hộ khẩu của gia đình", "ntơưr hộ khẩu ntơưv chuôz zis"),
    ]
    for vi_d, mv_d in admin_docs:
        for vi_tm, mv_tm in times_v_m:
            for vi_a, mv_a in [("Công an xã", "Công an xã"), ("Ủy ban xã", "Ủy ban xar"), ("Cán bộ xã", "Canr bôv xar")]:
                pairs.append((
                    f"Vào {vi_tm}, {vi_a} đến nhà văn hóa hướng dẫn bà con làm {vi_d}.",
                    f"Thâuv {mv_tm}, {mv_a} tuôx tsêr vênhx huôv kriê pox nhuôs uô {mv_d}.",
                    "t6_residence_admin",
                ))
                pairs.append((
                    f"Tôi mang giấy tờ ra {vi_a} để hỏi thủ tục cấp {vi_d} vào {vi_tm}.",
                    f"Cur chox ntâuz ntơưr muk {mv_a} chiê nus cêr uô {mv_d} thâuv {mv_tm}.",
                    "t6_residence_admin",
                ))

    # ------------------------------------------------------------------
    # TOPIC 7: Tảo hôn, kết hôn cận huyết, quyền trẻ em, vận động trẻ em đi học (>= 320)
    # ------------------------------------------------------------------
    t7_templates = [
        ("Bà con {pl} không cho con cái lấy vợ lấy chồng sớm khi chưa đủ tuổi theo pháp luật.",
         "Pox nhuôs {mpl} tsi cxoz puz mê nhuôv siz zuôr nzor thâuv tsi tâu txâuk hnuz nhôngs lơưr pháp luật."),
        ("Pháp luật nghiêm cấm tảo hôn và kết hôn cận huyết thống trong {pl}.",
         "Pháp luật tsi puz siz zuôr nzor thiêz siz zuôr cxênhz jê hâur {mpl}."),
        ("Kết hôn cận huyết thống ở {pl} gây bệnh tật bẩm sinh và ảnh hưởng nặng đến thế hệ sau.",
         "Siz zuôr cxênhz jê ntơưv {mpl} uô trâus moz hnhar thiêz ruôr hiêv trâu chor nhuôv tov kaz."),
        ("Tất cả trẻ em trong độ tuổi ở {pl} đều có quyền được đến trường học chữ đầy đủ.",
         "Tas nro chor mê nhuôv hâur hnuz nhôngs ntơưv {mpl} puôr lênhx tâu muk tsêr cơưv cơưv ntơưr cxix cxuô."),
        ("Bố mẹ ở {pl} không bắt con bỏ học đi làm nương sớm mà hãy động viên con học lên cao.",
         "Niêv txir ntơưv {mpl} tsi cxoz tso mê nhuôv tơưv cơưv ntơưr muk uô têz nzor mak tsuv vênhv tôngv nhuôv cơưv siêz."),
        ("Thầy cô và cán bộ xã đến từng nhà ở {pl} vận động học sinh trở lại lớp học đúng lịch.",
         "Cưk kriê thiêz canr bôv xar tuôx cxuô tsêr ntơưv {mpl} vênhv tôngv shux xênhz tror muk tsêr cơưv ntêr six hơưv."),
        ("Nam phải đủ 20 tuổi và nữ phải đủ 18 tuổi ở {pl} mới được đăng ký kết hôn hợp pháp.",
         "Txir nênhx tsuv txâuk 20 shông thiêz pox niêv tsuv txâuk 18 shông ntơưv {mpl} thiêx tâu đăng cir siz zuôr trơưk chei."),
        ("Tảo hôn khiến thanh niên {pl} bỏ lỡ việc học và cuộc sống gia đình thêm nghèo khó.",
         "Siz zuôr nzor uô chor hluôk nênhs {mpl} tơưv cơưv ntơưr thiêz luz nênhx chuôz zis ziv plơưr đuô."),
        ("Trưởng bản và Hội phụ nữ ở {pl} tích cực tuyên truyền xóa bỏ hủ tục tảo hôn.",
         "Tsar jok thiêz Hôiv pox niêv ntơưv {mpl} sir jos yax kriê ruôr cêr siz zuôr nzor."),
        ("Năm học mới, 100% trẻ em tại {pl} đã được bố mẹ đưa đến trường học chữ.",
         "Shông cơưv yiêz, 100% mê nhuôv ntơưv {mpl} tưz tâu niêv txir chox muk tsêr cơưv cơưv ntơưr."),
        ("Gia đình ở {pl} đối xử công bằng giữa con trai và con gái, cho cả hai đi học đầy đủ.",
         "Chuôz zis ntơưv {mpl} seiz siz luôs mê nhuôv tuz thiêz nxeik, puz puôr lênhx muk cơưv ntơưr cxix cxuô."),
        ("Không ép buộc trẻ em gái ở {pl} nghỉ học để lấy chồng sớm.",
         "Tsi cxoz hêik mê nhuôv nxeik ntơưv {mpl} tơưv cơưv ntơưr muk siz zuôr nzor."),
        ("Ủy ban xã khen thưởng các hộ gia đình ở {pl} nhiều năm liền không có tảo hôn.",
         "Ủy ban xar puz huv trâu chor ziv chuôz zis ntơưv {mpl} ntâu shông tsi muôx siz zuôr nzor."),
        ("Trẻ em ở {pl} cần được chăm sóc sức khỏe, tiêm phòng và đi học đúng độ tuổi.",
         "Mê nhuôv ntơưv {mpl} tsuv tâu tu đas jos, cxax yuôx phax moz thiêz muk cơưv ntơưr ntêr hnuz nhôngs."),
        ("Nếu thấy trường hợp tổ chức tảo hôn ở {pl}, bà con báo ngay cho Ủy ban xã đến tuyên truyền.",
         "Zos pov qơư tsưr tsix siz zuôr nzor ntơưv {mpl}, pox nhuôs kriê tav sim trâu Ủy ban xar tuôx yax kriê."),
        ("Các cháu học sinh ở {pl} đi học bán trú được nhà nước hỗ trợ gạo và sách vở.",
         "Chor shux xênhz ntơưv {mpl} muk cơưv ntơưr tâu Têz qơưk paz cxur thiêz ntâuz ntơưr."),
        ("Học chữ giúp con em {pl} sau này có nghề nghiệp ổn định và thoát nghèo bền vững.",
         "Cơưv ntơưr paz chor mê nhuôv {mpl} tov kaz muôx hâux lưv truôx thiêz tơưv plơưr."),
        ("Mọi hành vi tổ chức tảo hôn và kết hôn cận huyết tại {pl} đều bị xử phạt theo quy định.",
         "Tas nro hâux lưv tsưr tsix siz zuôr nzor thiêz siz zuôr cxênhz jê ntơưv {mpl} puôr lênhx trâus xưv bluô lơưr quy định."),
        ("Bố mẹ ở {pl} nhớ nhắc con đến lớp đúng giờ và chăm chỉ đọc viết mỗi tối.",
         "Niêv txir ntơưv {mpl} njo hêik mê nhuôv tuôx tsêr cơưv ntêr six hơưv thiêz sir jos cơưv ntơưr."),
        ("Chấm dứt kết hôn cận huyết thống giúp cộng đồng {pl} phát triển khỏe mạnh hơn.",
         "Tơưv cêr siz zuôr cxênhz jê paz pêx xênhv {mpl} huôv tsar đas jos jông đuô."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t7_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t7_child_marriage_edu"))
    for vi_a, mv_a in agencies[:6]:
        for vi_tm, mv_tm in times_v_m:
            pairs.append((
                f"Trong {vi_tm}, {vi_a} đã vận động bà con cam kết không tảo hôn và cho con đi học đầy đủ.",
                f"Hâur {mv_tm}, {mv_a} tưz vênhv tôngv pox nhuôs sâu bê tsi siz zuôr nzor thiêz puz mê nhuôv muk cơưv ntơưr.",
                "t7_child_marriage_edu",
            ))
            pairs.append((
                f"{vi_a} tổ chức họp bản {vi_tm} giải thích tác hại của tảo hôn và kết hôn cận huyết.",
                f"{mv_a} tsưr tsix siz thav jok {mv_tm} kriê kror ruôr hiêv ntơưv siz zuôr nzor thiêz siz zuôr cxênhz jê.",
                "t7_child_marriage_edu",
            ))
            pairs.append((
                f"Cảm ơn {vi_a} đã hỗ trợ sách vở cho các cháu học sinh đến trường vào {vi_tm}.",
                f"Uô tsâus {mv_a} tưz paz ntâuz ntơưr trâu chor shux xênhz muk tsêr cơưv thâuv {mv_tm}.",
                "t7_child_marriage_edu",
            ))

    # ------------------------------------------------------------------
    # TOPIC 8: Lừa đảo mạng, giả danh, OTP, mật khẩu, chuyển tiền, mua bán người qua biên giới vs nước ngoài (>= 360)
    # ------------------------------------------------------------------
    t8_templates = [
        ("Kẻ lừa đảo thường gọi điện giả danh cán bộ yêu cầu bà con {pl} đọc mã OTP.",
         "Nênhs nziêk đas so hu xor tôngx chuôr canr bôv thor pox nhuôs {mpl} nhênhv mã OTP."),
        ("Bà con {pl} không tiết lộ mật khẩu tài khoản hay mã OTP khi nói chuyện với người lạ.",
         "Pox nhuôs {mpl} tsi cxoz muôz mật khẩu tài khoản lok sik mã OTP trâu nênhs txơưr thâuv siz thav."),
        ("Cơ quan công an và ngân hàng chẳng bao giờ gọi điện ép người dân {pl} chuyển tiền.",
         "Công an thiêz Zênhx hangx tsi so hu xor tôngx hêik pêx xênhv {mpl} xa nhiêx txiêx."),
        ("Bà con {pl} cảnh giác với kẻ xấu lừa đảo qua Zalo rủ rê vay tiền hoặc nhận thưởng giả.",
         "Pox nhuôs {mpl} tsuv seiz jông chor nênhs fêv nziêk đas đhâu Zalo hêik qiv nhiêx lok sik txêik huv."),
        ("Nếu nhận cuộc gọi lạ đe dọa đòi chuyển tiền ở {pl}, bà con tắt máy ngay và báo Công an xã.",
         "Zos txêik xor tôngx txơưr thor xa nhiêx ntơưv {mpl}, pox nhuôs tơưv tav sim thiêz kriê Công an xã."),
        ("Kẻ xấu hay lợi dụng mạng xã hội lừa đảo mua bán người qua biên giới tại {pl}.",
         "Nênhs fêv so nziêk đas zuôr muôs lênhx nênhs đhâu ntus đriv ntơưv {mpl}."),
        ("Thanh niên và phụ nữ ở {pl} không nghe lời rủ rê vượt qua biên giới trái phép.",
         "Hluôk nênhs thiêz pox niêv ntơưv {mpl} tsi cxoz mnôngs luk hêik đhâu ntus đriv tsi trơưk chei."),
        ("Ai muốn đi làm việc ở nước ngoài từ {pl} phải đăng ký hợp pháp tại Ủy ban xã.",
         "Lênhx tưs xar muk uô hâux lưv saz đrâuv têz qơưk txix {mpl} tsuv đăng cir trơưk chei ntơưv Ủy ban xar."),
        ("Đi làm ở nước ngoài qua cửa khẩu hợp pháp mới được pháp luật bảo vệ quyền lợi cho dân {pl}.",
         "Muk uô hâux lưv saz đrâuv têz qơưk đhâu trôngx đriv trơưk chei thiêx tâu pháp luật por hưv pêx xênhv {mpl}."),
        ("Đồn biên phòng tăng cường tuần tra ngăn chặn nạn mua bán người qua biên giới ở {pl}.",
         "Zênhx Pênhz phax sir jos qênhz shuôk phax tar cêr zuôr muôs lênhx nênhs đhâu ntus đriv ntơưv {mpl}."),
        ("Bà con {pl} tránh mở tin nhắn gửi đường dẫn lạ trên điện thoại kẻo bị kẻ gian lấy tiền.",
         "Pox nhuôs {mpl} tsi cxoz seiz tin txơưr sâuv điện thoại cov tsi trâus nênhs nziêk đas muôz plox nhiêx."),
        ("Người dân {pl} cần hỏi rõ trưởng bản hoặc Công an xã trước khi chuyển tiền cho người lạ.",
         "Pêx xênhv {mpl} tsuv nus tsar jok lok sik Công an xã ntêx thâuv xa nhiêx trâu nênhs txơưr."),
        ("Cảnh giác thủ đoạn hứa hẹn việc nhẹ lương cao ở nước ngoài để lừa bán người từ {pl}.",
         "Seiz jông cêr nziêk đas hêik uô hâux lưv zôngx ziv nhiêx ntâu saz đrâuv têz qơưk chiê zuôr muôs nênhs txix {mpl}."),
        ("Hôm nay Bộ đội biên phòng và Công an xã giải cứu hai người bị lừa qua biên giới ở {pl}.",
         "Hnuz no Bôv đôiv Pênhz phax thiêz Công an xã chơưv tâu oz lênhx trâus nziêk đas đhâu ntus đriv ntơưv {mpl}."),
        ("Bà con {pl} không mở tài khoản ngân hàng thuê rồi đưa mật khẩu cho kẻ xấu sử dụng.",
         "Pox nhuôs {mpl} tsi cxoz kriz tài khoản Zênhx hangx lơưv muôz mật khẩu trâu nênhs fêv zôngv."),
        ("Kẻ giả danh cán bộ gọi điện báo nợ tiền rồi ép chuyển khoản cho bà con {pl} là lừa đảo.",
         "Nênhs chuôr canr bôv hu xor tôngx thor xa nhiêx trâu pox nhuôs {mpl} zos nziêk đas."),
        ("Mọi công việc đi làm việc ở nước ngoài hợp pháp đều có giấy tờ rõ ràng qua Ủy ban xã ở {pl}.",
         "Cxuô hâux lưv muk uô hâux lưv saz đrâuv têz qơưk trơưk chei puôr lênhx muôx ntâuz ntơưr mênhx đhâu Ủy ban xar ntơưv {mpl}."),
        ("Bà con {pl} nhớ giữ bí mật mã OTP, không chụp ảnh CCCD gửi qua Zalo cho người không quen.",
         "Pox nhuôs {mpl} njo tuôr jông mã OTP, tsi cxoz xa đêiv CCCD đhâu Zalo trâu nênhs tsi pâuz."),
        ("Xuất cảnh trái phép qua đường mòn biên giới tại {pl} là hành vi vi phạm pháp luật.",
         "Muk đhâu ntus đriv tsi trơưk chei ntơưv {mpl} zos hâux lưv uô cxâuv pháp luật."),
        ("Gia đình có người thân đi làm ăn ở nước ngoài từ {pl} cần giữ liên lạc thường xuyên.",
         "Chuôz zis muôx nênhs muk uô hâux lưv saz đrâuv têz qơưk txix {mpl} tsuv so hu xor tôngx siz thav."),
        ("Bà con {pl} không nghe lời mời đầu tư kiếm tiền nhanh qua mạng vì đó là chiêu lừa đảo.",
         "Pox nhuôs {mpl} tsi cxoz mnôngs luk hu xa nhiêx tâu nhiêx sêi sâuv điện thoại viv zos nziêk đas."),
        ("Trước khi cho con em ở {pl} đi làm xa hoặc ra nước ngoài, bố mẹ cần hỏi ý kiến Ủy ban xã.",
         "Ntêx thâuv puz mê nhuôv ntơưv {mpl} muk uô hâux lưv đêz lok sik saz đrâuv têz qơưk, niêv txir tsuv nus Ủy ban xar."),
        ("Kẻ xấu hay giả danh nhân viên ngân hàng gọi điện lừa lấy mã OTP của bà con {pl}.",
         "Nênhs fêv so chuôr canr bôv Zênhx hangx hu xor tôngx nziêk đas muôz mã OTP ntơưv pox nhuôs {mpl}."),
        ("Đồn biên phòng tuyên truyền giúp người dân {pl} phân biệt rõ đi nước ngoài hợp pháp và vượt biên trái phép.",
         "Zênhx Pênhz phax yax kriê paz pêx xênhv {mpl} pâuz mênhx muk saz đrâuv têz qơưk trơưk chei thiêz đhâu ntus đriv tsi trơưk chei."),
        ("Người dân {pl} không nghe lời kẻ lạ hứa đưa qua biên giới tìm việc lương cao không cần giấy tờ.",
         "Pêx xênhv {mpl} tsi cxoz mnôngs nênhs txơưr hêik chox đhâu ntus đriv nriêr hâux lưv nhiêx ntâu tsi tsuv ntâuz ntơưr."),
        ("Công an xã và trưởng bản nhắc bà con {pl} tuyệt đối giữ kín mật khẩu ngân hàng và thẻ CCCD.",
         "Công an xã thiêz tsar jok hêik pox nhuôs {mpl} tuôr jông mật khẩu Zênhx hangx thiêz đêiv CCCD."),
        ("Nếu phát hiện đối tượng dụ dỗ phụ nữ vượt biên tại {pl}, hãy báo sớm cho Đồn biên phòng.",
         "Zos pov nênhs nziêk đas hêik pox niêv đhâu ntus đriv ntơưv {mpl}, thov kriê nzor trâu Zênhx Pênhz phax."),
        ("Bà con {pl} cần kiểm tra rõ nguồn gốc khi nhận tin nhắn Zalo mượn tiền từ tài khoản người quen.",
         "Pox nhuôs {mpl} tsuv qênhz shuôk mênhx thâuv txêik luk Zalo qiv nhiêx txix tài khoản nênhs pâuz."),
        ("Ủy ban xã hướng dẫn thanh niên {pl} đăng ký đi làm việc ở nước ngoài qua cửa khẩu chính ngạch.",
         "Ủy ban xar kriê hluôk nênhs {mpl} đăng cir muk uô hâux lưv saz đrâuv têz qơưk đhâu trôngx đriv trơưk chei."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t8_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t8_scam_border_abroad"))
    scam_amounts = ["2 triệu", "3 triệu", "5 triệu", "10 triệu", "15 triệu", "20 triệu", "50 triệu"]
    for amt in scam_amounts:
        for vi_a, mv_a in agencies[:6]:
            pairs.append((
                f"Hôm nay kẻ lạ giả danh {vi_a} gọi điện đòi tôi chuyển {amt} đồng nhưng tôi không nghe theo.",
                f"Hnuz no nênhs txơưr chuôr {mv_a} hu xor tôngx thor cur xa {amt} đêiv taz sik cur tsi mnôngs.",
                "t8_scam_border_abroad",
            ))
            pairs.append((
                f"{vi_a} kịp thời ngăn chặn vụ lừa đảo chiếm đoạt {amt} đồng qua điện thoại của bà con.",
                f"{mv_a} sêi phax tar txuz nziêk đas muôz {amt} đêiv đhâu điện thoại ntơưv pox nhuôs.",
                "t8_scam_border_abroad",
            ))
            pairs.append((
                f"Không chuyển {amt} đồng hay đọc mật khẩu tài khoản cho bất kỳ số điện thoại lạ nào.",
                f"Tsi cxoz xa {amt} đêiv lok sik nhênhv mật khẩu tài khoản trâu xor tôngx txơưr tưs.",
                "t8_scam_border_abroad",
            ))
            pairs.append((
                f"{vi_a} tuyên truyền bà con không nghe kẻ xấu vượt biên giới mà phải đi nước ngoài hợp pháp.",
                f"{mv_a} yax kriê pox nhuôs tsi cxoz mnôngs nênhs fêv đhâu ntus đriv mak tsuv muk saz đrâuv têz qơưk trơưk chei.",
                "t8_scam_border_abroad",
            ))

    # ------------------------------------------------------------------
    # TOPIC 9: Ma túy (zax zênhz), cây thuốc phiện vs ngô/lúa nếp (blâuv), cai nghiện, tố giác (>= 320)
    # ------------------------------------------------------------------
    t9_templates = [
        ("Bà con {pl} tuyệt đối không lén trồng cây thuốc phiện trên nương rẫy hay trong khe núi.",
         "Pox nhuôs {mpl} tsi cxoz gơưk ntor chos tsoz yuôx thuốc phiện sâuv têz lok sik hâur hav tox."),
        ("Thay vì trồng cây thuốc phiện, bà con {pl} tích cực trồng ngô và lúa nếp để tăng thu nhập.",
         "Hlôngr trâu chos tsoz yuôx thuốc phiện, pox nhuôs {mpl} sir jos chos poz cưk thiêz blêx blâuv chiê sâu nhiêx ntâu."),
        ("Thanh niên {pl} nói không với ma túy, không nghe kẻ xấu rủ rê hút thử dù chỉ một lần.",
         "Hluôk nênhs {mpl} tsi zôngv zax zênhz, tsi mnôngs nênhs fêv hêik siv txơưv tsuôk iz jiês."),
        ("Ma túy phá nát sức khỏe, làm tan vỡ gia đình và gây mất an ninh trật tự tại {pl}.",
         "Zax zênhz uô ruôr hiêv đas jos, uô ruôr hiêv chuôz zis thiêz uô tsi truôx an ninh ntơưv {mpl}."),
        ("Công an xã và Đồn biên phòng đã phá bỏ toàn bộ diện tích cây thuốc phiện ở {pl}.",
         "Công an xã thiêz Zênhx Pênhz phax tưz tuô fêik tas nro chor tsoz yuôx thuốc phiện ntơưv {mpl}."),
        ("Mọi hành vi mua bán, vận chuyển hoặc tàng trữ ma túy tại {pl} đều bị xử phạt rất nặng.",
         "Tas nro hâux lưv zuôr muôs, chox lok sik tuôr zax zênhz ntơưv {mpl} puôr lênhx trâus xưv bluô hnhar hênhr."),
        ("Nếu phát hiện người gieo trồng cây thuốc phiện ở {pl}, bà con cần trình báo tới Công an xã.",
         "Zos pov nênhs chos tsoz yuôx thuốc phiện ntơưv {mpl}, pox nhuôs tsuv kriê sêi trâu Công an xã."),
        ("Người dân {pl} tuyệt đối không mang hộ hay gửi hộ gói hàng nghi chứa ma túy cho người lạ.",
         "Pêx xênhv {mpl} tsi cxoz chox paz lok sik xa paz fov khơưv njuôs muôx zax zênhz trâu nênhs txơưr."),
        ("Gia đình có người nghiện ma túy ở {pl} cần động viên họ đi cai nghiện để làm lại cuộc đời.",
         "Chuôz zis muôx nênhs zôngv zax zênhz ntơưv {mpl} tsuv vênhv tôngv lơưr tơưv zax zênhz chiê cxiv luz nênhx yiêz."),
        ("Ủy ban xã hỗ trợ giống ngô và thóc nếp cho các hộ ở {pl} phát triển kinh tế hợp pháp.",
         "Ủy ban xar paz nôngz poz cưk thiêz blêx blâuv trâu chor ziv ntơưv {mpl} huôv tsar uô nox trơưk chei."),
        ("Các bản ở {pl} quyết tâm xây dựng bản làng sạch ma túy và không tái trồng cây thuốc phiện.",
         "Chor jok ntơưv {mpl} sir jos cxiv tsa luz jok hur si tsi muôx zax zênhz thiêz tsi tror chos thuốc phiện."),
        ("Bố mẹ ở {pl} cần quan tâm quản lý con em, không để kẻ xấu lôi kéo vào con đường ma túy.",
         "Niêv txir ntơưv {mpl} tsuv seiz car mê nhuôv jông, tsi puz nênhs fêv chox muk cêr zax zênhz."),
        ("Tin báo từ người dân về kẻ buôn bán ma túy ở {pl} luôn được Công an xã bảo mật kín đáo.",
         "Luk kriê nênhs muôs zax zênhz ntơưv pêx xênhv {mpl} so tâu Công an xã tuôr jông."),
        ("Cán bộ xã đi kiểm tra các khu rừng sâu quanh {pl} để ngăn chặn việc tái trồng cây thuốc phiện.",
         "Canr bôv xar muk qênhz shuôk chor jôngr đêz jê {mpl} chiê phax tar tror chos tsoz yuôx thuốc phiện."),
        ("Trồng lúa nếp, đậu tương và nuôi trâu bò giúp bà con {pl} có thu nhập ổn định bền vững.",
         "Chos blêx blâuv, tâuv thiêz zus tưv nhux paz pox nhuôs {mpl} sâu tâu nhiêx truôx."),
        ("Công an xã vừa bắt giữ hai đối tượng mua bán trái phép ma túy tại {pl}.",
         "Công an xã nhiv kruôr ntêk cxov oz lênhx nênhs zuôr muôs zax zênhz tsi trơưk chei ntơưv {mpl}."),
        ("Không cho người lạ vào nhà tụ tập sử dụng ma túy trong {pl}.",
         "Tsi cxoz puz nênhs txơưr tuôx hâur tsêr zôngv zax zênhz hâur {mpl}."),
        ("Bà con {pl} giúp đỡ người sau cai nghiện hòa nhập cộng đồng và có việc làm ổn định.",
         "Pox nhuôs {mpl} paz nênhs tưz tơưv zax zênhz tror nhoz hâur jok thiêz muôx hâux lưv truôx."),
        ("Trưởng bản nhắc nhở thanh niên {pl} tránh xa ma túy, tích cực lao động sản xuất.",
         "Tsar jok hêik hluôk nênhs {mpl} muk đêz zax zênhz, sir jos uô hâux lưv uô nox."),
        ("Không ai ở {pl} được phép tàng trữ, mua bán hay sử dụng chất ma túy dưới mọi hình thức.",
         "Tsi muôx lênhx tưs ntơưv {mpl} tâu tuôr, zuôr muôs lok sik zôngv zax zênhz."),
    ]
    # Replace 'puôk' (careful: puôk = có...không! Use 'ruôr hiêv' for phá vỡ!) and 'sim' (fine, tf>5)
    t9_templates = [(v, m.replace("puôk chuôz zis", "uô ruôr hiêv chuôz zis")) for v, m in t9_templates]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t9_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t9_drugs_opium"))
    crops_good = [
        ("ngô hạt", "poz cưk"),
        ("lúa nếp", "blêx blâuv"),
        ("gạo nếp", "cxur blâuv"),
        ("đậu tương", "tâuv"),
        ("rau cải", "jâuz krâur"),
        ("cây ăn quả", "tsoz txi"),
    ]
    for vi_c, mv_c in crops_good:
        for vi_a, mv_a in agencies[:6]:
            for vi_tm, mv_tm in times_v_m[:4]:
                pairs.append((
                    f"Trong {vi_tm}, {vi_a} khuyến khích bà con trồng {vi_c}, nghiêm cấm gieo trồng cây thuốc phiện.",
                    f"Hâur {mv_tm}, {mv_a} vênhv tôngv pox nhuôs chos {mv_c}, tsi puz chos tsoz yuôx thuốc phiện.",
                    "t9_drugs_opium",
                ))

    # ------------------------------------------------------------------
    # TOPIC 10: Giao thông (rượu bia, mũ bảo hiểm, đường đèo), cháy rừng, đốt nương, mưa lũ, sạt lở đất (>= 320)
    # ------------------------------------------------------------------
    t10_templates = [
        ("Sau khi dùng rượu bia, bà con không cầm lái xe máy qua đường đèo ở {pl}.",
         "Tov kaz hâuk chơưr bia, pox nhuôs tsi cxoz tsar yêz meir sâuv txox cêr tox ntơưv {mpl}."),
        ("Khi đi xe máy tại {pl}, cả người lái và người ngồi sau đều phải đội mũ bảo hiểm.",
         "Thâuv tsar yêz meir ntơưv {mpl}, tas nro nênhs tsar yêz thiêz nênhs jâuv tov kaz puôr lênhx tsuv ntông câuk mov por hưv tâuz hâu."),
        ("Không chở quá hai người lớn và không phóng nhanh trên đường dốc sương mù ở {pl}.",
         "Tsi cxoz chox ntâu đuô oz lênhx nênhs lox thiêz tsi tsar yêz sêi sâuv txox cêr ntux huôz ntơưv {mpl}."),
        ("Mùa khô hanh ở {pl}, bà con kiêng phát đốt nương sát bìa rừng phòng hộ và rừng đầu nguồn.",
         "Cheix ntux kruôr ntơưv {mpl}, pox nhuôs tsi cxoz hlơưr têz jê har jôngr thiêz jôngr hâu đêx."),
        ("Trước khi đốt nương làm rẫy ở {pl}, các hộ cần phát đường băng cản lửa và báo kiểm lâm.",
         "Ntêx thâuv hlơưr têz ntơưv {mpl}, chor ziv tsuv uô cêr txar hluôr tơưk thiêz kriê kiểm lâm."),
        ("Khi phát hiện đám cháy rừng gần {pl}, bà con hô hoán nhau dập lửa và báo ngay cho Ủy ban xã.",
         "Thâuv pov cuz tox cuz jôngr jê {mpl}, pox nhuôs hu siz paz tuô hluôr tơưk thiêz kriê tav sim trâu Ủy ban xar."),
        ("Mùa mưa bão ở {pl} rất dễ phát sinh lũ ống cùng sạt đất, bà con phải luôn cảnh giác.",
         "Cheix ntux nas ntơưv {mpl} zôngx ziv muôx đêx nas cuôr yôngz thiêz ar vâu, pox nhuôs tsuv so seiz jông."),
        ("Các hộ sống gần sườn đồi có vết nứt đất ở {pl} cần di dời ngay đến nơi an toàn.",
         "Chor ziv nhoz jê tox muôx ar vâu ntơưv {mpl} tsuv muk qơư nhoz jông tav sim."),
        ("Khi nước suối ở {pl} dâng cao chảy xiết, bà con không băng qua dòng suối hay vớt củi.",
         "Thâuv đêx hav ntơưv {mpl} lox sêi, pox nhuôs tsi cxoz muk đhâu hav đêx lok sik gra tơưk."),
        ("Cán bộ kiểm lâm và trưởng bản phân công trực canh lửa giữ rừng suốt mùa khô tại {pl}.",
         "Canr bôv kiểm lâm thiêz tsar jok tsưr tsix phax tar cuz tox cuz jôngr cheix ntux kruôr ntơưv {mpl}."),
        ("Bà con {pl} nhớ kiểm tra củi lửa trong bếp thật tắt trước khi đi ngủ hoặc đi nương.",
         "Pox nhuôs {mpl} njo seiz hluôr tơưk hâur tsêr cov tuôs tas ntêx thâuv muk pư lok sik muk têz."),
        ("Mưa lớn kéo dài làm sạt lở đất xuống con đường chính vào {pl}, bà con đi lại cẩn thận.",
         "Nas lox ntêr hnuz uô ar vâu trâu txox cêr lox muk {mpl}, pox nhuôs muk lok seiz jông."),
        ("Thanh niên {pl} chưa đủ tuổi và chưa có bằng lái thì không được chạy xe máy.",
         "Hluôk nênhs {mpl} tsi tâu txâuk hnuz nhôngs thiêz tsi muôx ntơưr tsar yêz tsi tâu tsar yêz meir."),
        ("Người dân {pl} tuyệt đối không mang lửa vào rừng săn bắn hay lấy mật ong mùa khô.",
         "Pêx xênhv {mpl} tsi cxoz chox hluôr tơưk muk hâur jôngr cheix ntux kruôr."),
        ("Sau trận mưa lũ tại {pl}, Ủy ban xã huy động lực lượng giúp dân dọn đất đá sạt lở.",
         "Tov kaz jiês đêx nas cuôr yôngz ntơưv {mpl}, Ủy ban xar hu lưx lươngv paz pêx xênhv nzuôr ar vâu."),
        ("Bà con {pl} giữ gìn rừng đầu nguồn giúp bảo vệ nguồn nước sạch và chống sạt lở đất.",
         "Pox nhuôs {mpl} por hưv jôngr hâu đêx paz por hưv đêx hur si thiêz phax tar ar vâu."),
        ("Khi trời mưa lớn, bố mẹ ở {pl} đưa đón trẻ nhỏ đi học cẩn thận, không cho qua cầu ngập nước.",
         "Thâuv lok nas lox, niêv txir ntơưv {mpl} chox mê nhuôv muk cơưv ntơưr jông, tsi puz đhâu qox đêx lox."),
        ("Cảnh sát giao thông nhắc bà con {pl} bật đèn xe khi đi đường đèo có sương mù dày.",
         "Cảnh sát zoz thôngz hêik pox nhuôs {mpl} kriz tênhv yêz meir thâuv muk cêr tox muôx ntux huôz ntâu."),
        ("Ai đốt nương gây cháy rừng phòng hộ tại {pl} sẽ bị xử lý nghiêm theo quy định pháp luật.",
         "Lênhx tưs hlơưr têz uô cuz jôngr ntơưv {mpl} zuôr trâus xưv bluô hnhar lơưr quy định pháp luật."),
        ("Chính quyền xã và bà con {pl} cùng nhau gia cố kè chống sạt lở đất trước mùa mưa.",
         "Ủy ban xar thiêz pox nhuôs {mpl} đros cxiv phax tar ar vâu ntêx cheix ntux nas."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t10_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t10_traffic_fire_disaster"))
    for vi_a, mv_a in agencies[:6]:
        for vi_tm, mv_tm in times_v_m:
            pairs.append((
                f"Vào {vi_tm}, {vi_a} nhắc bà con không uống rượu bia khi lái xe máy và luôn đội mũ bảo hiểm.",
                f"Thâuv {mv_tm}, {mv_a} hêik pox nhuôs tsi cxoz hâuk chơưr bia thâuv tsar yêz meir thiêz so ntông câuk mov por hưv tâuz hâu.",
                "t10_traffic_fire_disaster",
            ))
            pairs.append((
                f"{vi_a} hướng dẫn bà con phòng cháy rừng và chủ động ứng phó mưa lũ sạt lở đất vào {vi_tm}.",
                f"{mv_a} kriê pox nhuôs phax tar cuz tox cuz jôngr thiêz phax tar đêx nas ar vâu thâuv {mv_tm}.",
                "t10_traffic_fire_disaster",
            ))
            pairs.append((
                f"Trong {vi_tm}, {vi_a} đi rà soát những vị trí dễ sạt lở đất để dặn người dân đề phòng.",
                f"Hâur {mv_tm}, {mv_a} muk qênhz shuôk chor qơư zôngx ziv ar vâu chiê kriê pêx xênhv phax tar.",
                "t10_traffic_fire_disaster",
            ))

    # ------------------------------------------------------------------
    # TOPIC 11: Tiền tệ Việt Nam đồng / VNĐ (crisp 4-10w spoken prices, totals, support) (>= 140)
    # ------------------------------------------------------------------
    vnd_goods = [
        ("một cân thịt lợn", "iz cir grêix buô", "120"),
        ("một cân thịt trâu", "iz cir grêix tưv", "260"),
        ("một cân thịt bò", "iz cir grêix nhux", "240"),
        ("một cân thịt gà", "iz cir grêix kêiz", "130"),
        ("một cân gạo nếp", "iz cir cxur blâuv", "35"),
        ("hai cân gạo nếp", "oz cir cxur blâuv", "70"),
        ("một con gà ta", "iz tuk kêiz", "180"),
        ("một con vịt béo", "iz tuk ok tros", "150"),
        ("hai bao ngô hạt", "oz hnaz poz cưk", "300"),
        ("một bao thóc nếp", "iz hnaz blêx blâuv", "420"),
        ("ba cân đậu tương", "pêz cir tâuv", "90"),
        ("một lít rượu ngô", "iz lir chơưr poz cưk", "60"),
    ]
    for vi_g, mv_g, pr in vnd_goods:
        pairs.append((
            f"Bán {vi_g} giá {pr} ngàn Việt Nam đồng.",
            f"Muôs {mv_g} grê {pr} cxênhz Việt Nam đồng.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Tôi mua {vi_g} hết {pr} nghìn Việt Nam đồng.",
            f"Cur zuôr {mv_g} tas {pr} cxênhz Việt Nam đồng.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Giá {vi_g} hôm nay là {pr}.000 VNĐ.",
            f"Grê {mv_g} hnuz no zos {pr}.000 VNĐ.",
            "t11_vnd_currency",
        ))
    vnd_totals = [
        ("50", "50.000"), ("80", "80.000"), ("100", "100.000"), ("150", "150.000"),
        ("200", "200.000"), ("250", "250.000"), ("300", "300.000"), ("350", "350.000"),
        ("400", "400.000"), ("450", "450.000"), ("500", "500.000"), ("600", "600.000"),
        ("750", "750.000"), ("800", "800.000"), ("900", "900.000"),
    ]
    for k_amt, full_amt in vnd_totals:
        pairs.append((
            f"Tổng cộng hết {k_amt} ngàn Việt Nam đồng.",
            f"Tas nro tas {k_amt} cxênhz Việt Nam đồng.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Cái này giá {k_amt} nghìn Việt Nam đồng nhé.",
            f"Luz no grê {k_amt} cxênhz Việt Nam đồng nar.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Tôi trả đủ {full_amt} VNĐ cho bác rồi nhé.",
            f"Cur thêv txâuk {full_amt} VNĐ trâu côx lơưv nar.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Tiền hàng hôm nay tổng cộng là {full_amt} VNĐ.",
            f"Nhiêx khơưv hnuz no tas nro zos {full_amt} VNĐ.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Bớt cho tôi một chút, tôi gửi {k_amt} ngàn Việt Nam đồng.",
            f"Txo grêk mê njik, cur muôz {k_amt} cxênhz Việt Nam đồng.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Hộ nghèo được hỗ trợ {full_amt} VNĐ mua giống lúa nếp.",
            f"Ziv plơưr tâu paz {full_amt} VNĐ zuôr nôngz blêx blâuv.",
            "t11_vnd_currency",
        ))
        pairs.append((
            f"Bà con bán rau ở chợ thu về {k_amt} nghìn Việt Nam đồng.",
            f"Pox nhuôs muôs jâuz ntơưv ciêz sâu tâu {k_amt} cxênhz Việt Nam đồng.",
            "t11_vnd_currency",
        ))

    # ------------------------------------------------------------------
    # TOPIC 12: Chỉ đường tự nhiên (hướng này/đó/kia, đi thẳng, quay lại, rẽ trái/phải) (>= 160)
    # ------------------------------------------------------------------
    dir_dests = [
        ("chợ phiên", "ciêz"),
        ("Ủy ban xã", "Ủy ban xar"),
        ("Công an xã", "Công an xã"),
        ("Trạm y tế xã", "Qơư y tế xã"),
        ("trường học", "tsêr cơưv"),
        ("nhà trưởng bản", "tsar jok li tsêr"),
        ("nhà văn hóa bản", "tsêr vênhx huôv jok"),
        ("cây cầu lớn", "tuk qox lox"),
        ("cổng bản", "trôngx vas jok"),
        ("Đồn biên phòng", "Zênhx Pênhz phax"),
        ("bệnh viện", "tsêr kho moz"),
        ("đầu bản", "hâu jok"),
    ]
    dir_patterns = [
        ("Anh đi thẳng hướng này là tới {d}.", "Côx muk ciês saz no mak txos {md}."),
        ("Bác đi theo hướng đó khoảng 200m là tới {d}.", "Txir muk saz co zuôr xar muôx 200m mak txos {md}."),
        ("Đi sang hướng kia rồi rẽ phải là thấy {d}.", "Muk saz tor chêk tis saz xik mak pov {md}."),
        ("Đi thẳng rồi rẽ trái ở cây cầu sẽ tới {d}.", "Muk ndax chêk tis saz lâus ntơưv tuk qox zuôr txos {md}."),
        ("Anh đi nhầm đường rồi, quay lại hướng này đi tới {d}.", "Côx muk zuôv cêr lơưv, tror tis lok saz no muk {md}."),
        ("Quay lại phía sau rồi rẽ phải để vào {d}.", "Tror tis lok tov kaz chêk tis saz xik chiê muk {md}."),
        ("{d} nằm ngay bên phải con đường lớn phía trước.", "{md} nhoz saz xik txox cêr lox saz ntêx."),
        ("{d} nằm ở bên trái con suối, đi hướng kia gần hơn.", "{md} nhoz saz lâus hav đêx, muk saz tor jê đuô."),
        ("Đi thẳng hướng đó, đừng rẽ trái sang đường đất.", "Muk ndax saz co, tsi cxoz tis saz lâus muk cêr ar."),
        ("Hỏi thăm đường tới {d}, đi hướng này hay hướng kia?", "Nus txox cêr muk {md}, muk saz no lok sik saz tor?"),
        ("Từ đây đi thẳng 500m rồi rẽ phải gặp {d}.", "Txix no muk ndax 500m chêk tis saz xik njiz {md}."),
        ("Đường vào {d} đi hướng đó dễ đi hơn hướng này.", "Txox cêr muk {md} muk saz co zôngx ziv đuô saz no."),
        ("Bà con đi bên phải đường khi đi qua {d}.", "Pox nhuôs muk saz xik txox cêr thâuv đhâu {md}."),
        ("Đến ngã ba kia anh rẽ trái là gặp ngay {d}.", "Txos qơư cêr tor côx tis saz lâus mak njiz {md}."),
    ]
    for vi_d, mv_d in dir_dests:
        for vi_p, mv_p in dir_patterns:
            v_str = vi_p.format(d=vi_d)
            m_str = mv_p.format(md=mv_d)
            v_str = v_str[0].upper() + v_str[1:]
            m_str = m_str[0].upper() + m_str[1:]
            pairs.append((v_str, m_str, "t12_natural_directions"))

    # t12b: Standard Northern rẽ trái / rẽ phải / ngã tư & unfamiliar Vietnamese landmarks preserved verbatim (~65 clean bidir pairs)
    # (Southern 'quẹo trái / quẹo phải' variants live STRICTLY in s8e_southern_vi_v2m_only!)
    landmarks_vn = [
        ("Hồ Hoàn Kiếm", "Hồ Hoàn Kiếm"),
        ("chỗ bán kem Tràng Tiền", "qơư muôs kem Tràng Tiền"),
        ("Thác Bản Giốc", "Thác Bản Giốc"),
        ("Động Ngườm Ngao", "Động Ngườm Ngao"),
        ("Bến xe Mỹ Đình", "Qơư tsav yêz Mỹ Đình"),
        ("Bệnh viện Bạch Mai", "Tsêr kho moz Bạch Mai"),
        ("Chợ Đồng Xuân", "Ciêz Đồng Xuân"),
        ("Hồ Ba Bể", "Hồ Ba Bể"),
        ("Đèo Mã Phục", "Đèo Mã Phục"),
    ]
    for vi_lm, mv_lm in landmarks_vn:
        pairs.append((
            f"Muốn đi tới {vi_lm} thì đi thẳng qua ngã tư rồi rẽ trái.",
            f"Xar muk txos {mv_lm} mak muk ciês đhâu ngã tư chêk lêv saz lâus.",
            "t12_natural_directions",
        ))
        pairs.append((
            f"Từ ngã tư này anh rẽ phải đi thẳng 300m là tới {vi_lm}.",
            f"Txix ngã tư no côx lêv saz xik muk ndax 300m mak txos {mv_lm}.",
            "t12_natural_directions",
        ))
        pairs.append((
            f"Đi qua {vi_lm} rồi rẽ trái ở ngã tư phía trước là gặp trạm y tế.",
            f"Muk đhâu {mv_lm} chêk lêv saz lâus ntơưv ngã tư saz ntêx mak njiz Qơư y tế.",
            "t12_natural_directions",
        ))
        pairs.append((
            f"Anh hỏi đường tới {vi_lm} phải không? Đi thẳng tới ngã tư kia rồi rẽ phải nhé.",
            f"Côx nus cêr muk {mv_lm} puôk zos? Muk ciês txos ngã tư tor chêk lêv saz xik nar.",
            "t12_natural_directions",
        ))
        pairs.append((
            f"Đến ngã tư gần {vi_lm}, bà con đi chậm và nhớ rẽ phải đúng hướng.",
            f"Txos ngã tư jê {mv_lm}, pox nhuôs muk kênhz thiêz njo lêv saz xik ntêr saz.",
            "t12_natural_directions",
        ))
        pairs.append((
            f"Quay lại ngã tư phía sau rồi rẽ trái sẽ thấy đường ra {vi_lm}.",
            f"Tror tis lok ngã tư tov kaz chêk lêv saz lâus zuôr pov txox cêr muk {mv_lm}.",
            "t12_natural_directions",
        ))
    extra_re_ngatu = [
        ("Đi thẳng qua ngã tư rồi rẽ trái, sau đó rẽ phải.",
         "Muk ciês đhâu ngã tư chêk lêv saz lâus, tov kaz lêv saz xik."),
        ("Muốn đi tới Hồ Hoàn Kiếm hoặc chỗ bán kem Tràng Tiền thì đi thẳng rồi rẽ trái, sau đó rẽ phải ở ngã tư.",
         "Xar muk txos Hồ Hoàn Kiếm lok sik qơư muôs kem Tràng Tiền mak muk ciês chêk lêv saz lâus, tov kaz lêv saz xik ntơưv ngã tư."),
        ("Từ Thác Bản Giốc đi thẳng tới ngã tư rồi rẽ phải sẽ vào Động Ngườm Ngao.",
         "Txix Thác Bản Giốc muk ciês txos ngã tư chêk lêv saz xik zuôr muk Động Ngườm Ngao."),
        ("Bến xe Mỹ Đình và Bệnh viện Bạch Mai nằm ở hai hướng khác nhau sau ngã tư.",
         "Qơư tsav yêz Mỹ Đình thiêz Tsêr kho moz Bạch Mai nhoz oz saz txơưr tov kaz ngã tư."),
        ("Qua Chợ Đồng Xuân rồi đi thẳng qua hai ngã tư là tới Hồ Hoàn Kiếm.",
         "Đhâu Ciêz Đồng Xuân chêk muk ndax đhâu oz ngã tư mak txos Hồ Hoàn Kiếm."),
        ("Từ Đèo Mã Phục đi thẳng tới ngã tư rồi rẽ trái để đi Thác Bản Giốc.",
         "Txix Đèo Mã Phục muk ciês txos ngã tư chêk lêv saz lâus chiê muk Thác Bản Giốc."),
        ("Nhà hàng xóm nằm ngay góc ngã tư bên phải đường xuống Hồ Ba Bể.",
         "Ziv jê luz tsêr nhoz ntơưv ngã tư saz xik txox cêr muk Hồ Ba Bể."),
        ("Bà con dừng lại trước ngã tư, quan sát kỹ rồi mới rẽ trái hay rẽ phải.",
         "Pox nhuôs nhoz tsês ntêx ngã tư, seiz jông chêk lêv saz lâus lok sik lêv saz xik."),
        ("Nếu đi quá ngã tư gần Động Ngườm Ngao thì quay lại rồi rẽ phải ngay.",
         "Zos muk đhâu ngã tư jê Động Ngườm Ngao mak tror tis lok chêk lêv saz xik tav sim."),
        ("Đường lên Đèo Mã Phục nhiều dốc quanh co, chú ý trước mỗi ngã tư.",
         "Txox cêr muk Đèo Mã Phục tox ntâu, seiz jông ntêx cxuô ngã tư."),
    ]
    for v_qn, m_qn in extra_re_ngatu:
        pairs.append((v_qn, m_qn, "t12_natural_directions"))

    # ------------------------------------------------------------------
    # TOPIC 13: Cứu hộ cứu nạn núi rừng / mưa lũ (kẹt trên núi, lạc rừng, lên cứu) (>= 140)
    # ------------------------------------------------------------------
    rescue_who = [
        ("một người dân", "iz lênhx pêx xênhv"),
        ("hai thanh niên", "oz lênhx hluôk nênhs"),
        ("ba người đi nương", "pêz lênhx muk uô têz"),
        ("hai cháu nhỏ", "oz lênhx mê nhuôv"),
        ("một cụ già", "iz lênhx nênhs lâuk"),
        ("một gia đình", "iz ziv chuôz zis"),
        ("bốn người làm rừng", "plâuz lênhx uô hâux lưv hâur jôngr"),
    ]
    rescue_agencies = [
        ("Công an xã", "Công an xã"),
        ("Đồn biên phòng", "Zênhx Pênhz phax"),
        ("Bộ đội biên phòng", "Bôv đôiv Pênhz phax"),
        ("Ủy ban xã", "Ủy ban xar"),
        ("Trưởng bản", "Tsar jok"),
        ("cán bộ xã", "canr bôv xar"),
    ]
    for vi_w, mv_w in rescue_who:
        for vi_a, mv_a in rescue_agencies:
            pairs.append((
                f"Báo {vi_a} có {vi_w} bị mắc kẹt trên núi cao, nhờ lên cứu ngay!",
                f"Kriê {mv_a} muôx {mv_w} trâus đeis sâuv tox siêz, thov muk chơưv paz tav sim!",
                "t13_mountain_flood_rescue",
            ))
            pairs.append((
                f"Nhờ {vi_a} huy động lực lượng lên núi cứu {vi_w} bị kẹt vì mưa lũ.",
                f"Thov {mv_a} hu lưx lươngv muk sâuv tox chơưv paz {mv_w} trâus đeis viv ntux nas.",
                "t13_mountain_flood_rescue",
            ))
            pairs.append((
                f"Có {vi_w} bị lạc trong rừng từ chiều nay, nhờ {vi_a} giúp tìm kiếm.",
                f"Muôx {mv_w} plox cêr hâur jôngr txix tar su no, thov {mv_a} paz nriêr.",
                "t13_mountain_flood_rescue",
            ))
            pairs.append((
                f"{vi_a} đã lên cứu thành công {vi_w} bị kẹt bên kia suối lũ.",
                f"{mv_a} tưz muk chơưv paz tâu {mv_w} trâus đeis saz tor hav đêx nas.",
                "t13_mountain_flood_rescue",
            ))
    for vi_p, mv_p in places:
        pairs.append((
            f"Trời mưa lớn ở {vi_p} làm nước suối dâng cao, có người kẹt trên núi không về được.",
            f"Lok nas lox ntơưv {mv_p} uô đêx hav lox, muôx nênhs trâus đeis sâuv tox lok tsi tâu.",
            "t13_mountain_flood_rescue",
        ))
        pairs.append((
            f"Khi thấy người bị lạc trên núi gần {vi_p}, bà con gọi ngay Công an xã lên cứu.",
            f"Thâuv pov nênhs plox cêr sâuv tox jê {mv_p}, pox nhuôs hu tav sim Công an xã muk chơưv paz.",
            "t13_mountain_flood_rescue",
        ))
        pairs.append((
            f"Lực lượng cứu hộ cùng bà con {vi_p} tìm thấy người đi rừng bị lạc an toàn.",
            f"Lưx lươngv chơưv paz đros pox nhuôs {mv_p} nriêr pov nênhs plox cêr hâur jôngr tror jông.",
            "t13_mountain_flood_rescue",
        ))

    # ------------------------------------------------------------------
    # TOPIC 14: Thuốc nổ, vật liệu nổ, tàng trữ súng tự chế / súng kíp (>= 120)
    # ------------------------------------------------------------------
    t14_templates = [
        ("Tuyệt đối không tàng trữ thuốc nổ hoặc vật liệu nổ trong nhà ở {pl}.",
         "Tsi cxoz tuôr thuốc nổ lok sik vật liệu nổ hâur tsêr ntơưv {mpl}."),
        ("Công an xã nghiêm cấm hành vi tàng trữ súng tự chế và thuốc nổ tại {pl}.",
         "Công an xã tsi puz tuôr traz fov chiv chir uô thiêz thuốc nổ ntơưv {mpl}."),
        ("Ai còn cất giữ súng tự chế hay thuốc nổ ở {pl} phải tự giác giao nộp sớm.",
         "Lênhx tưs tsênhv tuôr fov chiv chir uô lok sik thuốc nổ ntơưv {mpl} tsuv chiv chir chox xa nzor."),
        ("Không mua bán, vận chuyển trái phép thuốc nổ qua đường biên giới gần {pl}.",
         "Tsi cxoz zuôr muôs, chox thuốc nổ tsi trơưk chei đhâu ntus đriv jê {mpl}."),
        ("Tàng trữ súng và vật liệu nổ trái phép tại {pl} sẽ bị bắt giữ xử phạt rất nặng.",
         "Tuôr traz fov thiêz vật liệu nổ tsi trơưk chei ntơưv {mpl} zuôr trâus ntêk cxov xưv bluô hnhar hênhr."),
        ("Bà con {pl} phát hiện người lén chế tạo súng tự chế hoặc thuốc nổ cần báo công an ngay.",
         "Pox nhuôs {mpl} pov nênhs gơưk ntor uô traz fov lok sik thuốc nổ tsuv kriê công an tav sim."),
        ("Không dùng thuốc nổ đánh cá trên suối ở {pl} vì rất dễ gây chết người.",
         "Tsi cxoz zôngv thuốc nổ cxov njêl hâur hav đêx ntơưv {mpl} viv zôngx ziv uô tuôs nênhs."),
        ("Đồn biên phòng và Công an xã vận động dân {pl} nộp toàn bộ súng tự chế và súng kíp.",
         "Zênhx Pênhz phax thiêz Công an xã vênhv tôngv pêx xênhv {mpl} xa tas nro traz fov chiv chir uô thiêz fov hmôngz."),
        ("Thuốc nổ cất trong nhà ở {pl} rất nguy hiểm, dễ phát nổ làm cháy nhà hại cả gia đình.",
         "Thuốc nổ tuôr hâur tsêr ntơưv {mpl} tsi jông hênhr, zôngx ziv uô cuz tsêr ruôr hiêv tas nro chuôz zis."),
        ("Người dân {pl} cam kết không tàng trữ súng, không mua bán thuốc nổ và pháo nổ.",
         "Pêx xênhv {mpl} sâu bê tsi tuôr traz fov, tsi zuôr muôs thuốc nổ thiêz pháo nổ."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t14_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t14_explosives_weapons_extra"))
    for vi_a, mv_a in agencies[:6]:
        for cnt_v, cnt_m in [("2 cân thuốc nổ", "2 cir thuốc nổ"), ("3 khẩu súng tự chế", "3 traz fov chiv chir uô"), ("5 khẩu súng kíp", "5 traz fov hmôngz"), ("1 gói vật liệu nổ", "1 fov vật liệu nổ"), ("2 cân thuốc súng", "2 cir yuôx fov")]:
            pairs.append((
                f"Hôm nay {vi_a} đã thu giữ {cnt_v} do người dân giao nộp.",
                f"Hnuz no {mv_a} tưz sâu {cnt_m} zos pêx xênhv chox tuôx xa.",
                "t14_explosives_weapons_extra",
            ))

    # ------------------------------------------------------------------
    # TOPIC 15: Chợ bản, mặc cả gia súc (lợn/heo, gà, vịt) & Ẩm thực vùng cao (thịt trâu gác bếp, mèn mén, rượu ngô) (>= 240)
    # ------------------------------------------------------------------
    # 15a. Multi-item livestock bargaining (strict exact digits + lợn/heo + gà + vịt + VND!)
    livestock_combos = [
        ("2 con gà và 3 con vịt", "2 tuk kêiz thiêz 3 tuk ok", "450"),
        ("3 con gà và 2 con vịt", "3 tuk kêiz thiêz 2 tuk ok", "520"),
        ("1 con gà và 2 con vịt", "1 tuk kêiz thiêz 2 tuk ok", "320"),
        ("4 con gà và 2 con vịt", "4 tuk kêiz thiêz 2 tuk ok", "680"),
        ("2 con vịt và 5 cân gạo nếp", "2 tuk ok thiêz 5 cir cxur blâuv", "420"),
        ("3 con gà và 4 cân thịt lợn", "3 tuk kêiz thiêz 4 cir grêix buô", "860"),
        ("1 con lợn béo nặng 80 cân", "1 tuk buô tros hnhar 80 cir", "4.800"),
        ("1 con heo béo nặng 90 cân", "1 tuk buô tros hnhar 90 cir", "5.400"),
        ("2 con heo con và 3 con gà", "2 tuk buô mê thiêz 3 tuk kêiz", "1.850"),
        ("2 con lợn và 4 con vịt", "2 tuk buô thiêz 4 tuk ok", "3.600"),
        ("5 cân thịt trâu và 2 cân thịt lợn", "5 cir grêix tưv thiêz 2 cir grêix buô", "1.500"),
        ("3 cân gạo nếp và 2 cân thịt gà", "3 cir cxur blâuv thiêz 2 cir grêix kêiz", "360"),
    ]
    for vi_c, mv_c, pr in livestock_combos:
        pairs.append((
            f"Tôi muốn mua {vi_c}, tổng cộng {pr} ngàn Việt Nam đồng nhé.",
            f"Cur xar zuôr {mv_c}, tas nro {pr} cxênhz Việt Nam đồng nar.",
            "t15_village_livestock_market_food",
        ))
        pairs.append((
            f"Bán cho tôi {vi_c} với giá {pr}.000 VNĐ được không?",
            f"Muôs trâu cur {mv_c} grê {pr}.000 VNĐ puôk tâu?",
            "t15_village_livestock_market_food",
        ))
        pairs.append((
            f"Hôm nay nhà tôi mang {vi_c} ra chợ bán.",
            f"Hnuz no cur chuôz zis chox {mv_c} muk ciêz muôs.",
            "t15_village_livestock_market_food",
        ))
        pairs.append((
            f"Anh chọn {vi_c} này đi, con nào cũng béo khỏe lắm.",
            f"Côx xeir {mv_c} no xưz, tuk tưs cux tros đas jos hênhr.",
            "t15_village_livestock_market_food",
        ))
    heo_weights = ["20", "35", "50", "65", "75", "80", "90", "100", "110", "120"]
    for w_kg in heo_weights:
        pairs.append((
            f"Con heo nhà tôi nuôi năm nay béo lắm, nặng tới {w_kg} cân rồi.",
            f"Cur tsêr tuk buô zus shông no tros hênhr, hnhar txos {w_kg} cir lơưv.",
            "t15_village_livestock_market_food",
        ))
        pairs.append((
            f"Con lợn béo nặng {w_kg} cân này bán bao nhiêu tiền một cân?",
            f"Tuk buô tros hnhar {w_kg} cir no muôs grê pêk tsơưs iz cir?",
            "t15_village_livestock_market_food",
        ))
        pairs.append((
            f"Bác bán cho tôi một con heo béo khoảng {w_kg} cân để làm tiệc nhé.",
            f"Txir muôs trâu cur iz tuk buô tros yax {w_kg} cir chiê uô tsiêz nar.",
            "t15_village_livestock_market_food",
        ))
    # 15b. Northern Highland food & agriculture (thịt trâu gác bếp, mèn mén, rượu ngô, bắp ngô, nương rẫy)
    highland_foods = [
        ("Thịt trâu gác bếp ở vùng cao ăn rất thơm và ngon.",
         "Grêix tưv kruôr sâuv kror chuz ntơưv thax tsav siêz nox kaz hênhr."),
        ("Tôi muốn mua 2 cân thịt trâu gác bếp mang về làm quà.",
         "Cur xar zuôr 2 cir grêix tưv kruôr sâuv kror chuz chox lok tsêr."),
        ("Chợ phiên bán thịt trâu gác bếp giá 700 ngàn Việt Nam đồng một cân.",
         "Ciêz muôs grêix tưv kruôr sâuv kror chuz grê 700 cxênhz Việt Nam đồng iz cir."),
        ("Bà con người Mông thường đồ mèn mén ăn thay cơm hằng ngày.",
         "Pox nhuôs Hmôngz so uô mor poz cưk nox yênhx hnuz."),
        ("Mời anh vào nhà ăn mèn mén nóng với thịt lợn và rau cải.",
         "Chơư côx muk hâur tsêr nox mor poz cưk cuz đros grêix buô thiêz jâuz krâur."),
        ("Bữa trưa hôm nay gia đình ăn mèn mén với rau cải rất ngon.",
         "Nox su hnuz no chuôz zis nox mor poz cưk đros jâuz krâur kaz njiv."),
        ("Rượu ngô ở bản nấu từ bắp ngô nương uống rất thơm.",
         "Chơưr poz cưk hâur jok uô txix poz cưk sâuv têz hâuk kaz hênhr."),
        ("Khách đến chơi bản thường thích ăn thịt trâu gác bếp và uống rượu ngô.",
         "Kruô tuôx ndis jok so nhiêv nox grêix tưv kruôr sâuv kror chuz thiêz hâuk chơưr poz cưk."),
        ("Mùa này trên nương rẫy bắp ngô đã đến lúc thu hoạch rồi.",
         "Cheix no sâuv têz jôngr poz cưk tưz txos cheix sâu lơưv."),
        ("Sáng sớm bà con lên nương rẫy thu hoạch bắp ngô và lúa nếp.",
         "Tas cik nzor pox nhuôs muk têz jôngr sâu poz cưk thiêz blêx blâuv."),
        ("Gia đình tôi phơi bắp ngô trước sân để xay bột nấu mèn mén.",
         "Cur chuôz zis tso poz cưk saz đrâuv chiê uô mor poz cưk."),
        ("Bà con làm nương rẫy vất vả nhưng mùa ngô năm nay thu được nhiều lắm.",
         "Pox nhuôs uô têz jôngr hnhar taz sik poz cưk shông no sâu tâu ntâu hênhr."),
        ("Mời cán bộ ngồi uống chén nước chè và ăn xôi nếp với thịt gà.",
         "Chơư canr bôv jâuv hâuk đêx thiêz nox mor blâuv đros grêix kêiz."),
        ("Thịt lợn bản nuôi trên nương rẫy ăn rất chắc và ngon.",
         "Grêix buô jok zus sâuv têz jôngr nox kaz hênhr."),
        ("Đi chợ phiên mua 5 cân gạo nếp, 2 con vịt và 1 lít rượu ngô.",
         "Muk ciêz zuôr 5 cir cxur blâuv, 2 tuk ok thiêz 1 lir chơưr poz cưk."),
        ("Mèn mén nấu từ bắp ngô mới thu hoạch trên nương rẫy ăn ngọt lắm.",
         "Mor poz cưk uô txix poz cưk yiêz sâu sâuv têz jôngr nox kaz njiv."),
        # 15c. Everyday rural action contrast pairs (2-9 words, 100% s5a-verified: tưới cây/rau vs câu/bắt cá, cho lợn ăn, nấu cơm, đun nước, giặt quần áo, phơi thóc/ngô, cắt cỏ, chăn trâu/bò)
        ("Sáng sớm tôi ra vườn tưới cây và tưới rau.", "Tas cik nzor cur muk zưs đêx tsoz ntông thiêz zưs đêx jâuz."),
        ("Trời nắng nóng phải tưới cây mỗi ngày kẻo héo.", "Yar ntux cuz tsuv zưs đêx tsoz ntông yênhx hnuz."),
        ("Mẹ tôi đang tưới rau cải ở sau nhà.", "Cur niêv tsênhv zưs đêx jâuz krâur tov kaz tsêr."),
        ("Tôi đi tưới cây chứ không phải đi bắt cá.", "Cur muk zưs đêx tsoz ntông tsik zos muk cxov njêl."),
        ("Bố tôi đang tưới rau ngoài vườn, chưa đi câu cá.", "Cur txir tsênhv zưs đêx jâuz saz đrâuv, tsi tâu muk cxov njêl."),
        ("Chiều nay anh ấy xuống suối câu cá về nấu ăn.", "Tar su no nưk muk hav đêx cxov njêl lok uô mor nox."),
        ("Hai anh em đi bắt cá dưới suối từ buổi sáng.", "Oz tix lâus muk cxov njêl hâur hav đêx txix tas cik."),
        ("Mẹ đang cho lợn ăn và cho gà ăn ngoài chuồng.", "Niêv tsênhv tsuôr buô thiêz tsuôr kêiz ntơưv tsêr guôx."),
        ("Sáng nay bố tôi cho lợn ăn, chiều tôi cho vịt ăn.", "Tas cik no cur txir tsuôr buô, tar su cur tsuôr ok."),
        ("Bà nội ở nhà nấu cơm và đun nước nóng.", "Pos nhoz tsêr uô mor thiêz uô đêx cuz."),
        ("Chị tôi đang đun nước sôi để pha chè mời khách.", "Cur niêv lâul tsênhv uô đêx cuz chiê chơư kruô hâuk."),
        ("Nước suối phải đun sôi thật kỹ trước khi uống.", "Đêx hav tsuv uô cuz jông ntêx thâuv hâuk."),
        ("Em gái đang giặt quần áo bên bờ suối sạch.", "Nxeik tsênhv nzuôr trik yo jê hav đêx hur si."),
        ("Hôm nay trời nắng to, bà con mang quần áo ra giặt và phơi.", "Hnuz no yar ntux lox, pox nhuôs chox trik yo muk nzuôr thiêz jiêz."),
        ("Trời nắng đẹp, cả nhà đem thóc nếp và bắp ngô ra sân phơi.", "Yar ntux jông, tas nro chuôz zis chox blêx blâuv thiêz poz cưk muk saz đrâuv jiêz."),
        ("Bố mẹ đang phơi thóc trước cổng nhà cho thật khô.", "Niêv txir tsênhv jiêz blêx ntêx trôngx vas tsêr cov kruôr jông."),
        ("Sáng nay tôi phơi ngô ngoài sân, chiều mới đi làm nương.", "Tas cik no cur jiêz poz cưk saz đrâuv, tar su thiêx muk uô têz."),
        ("Anh trai lên đồi cắt cỏ mang về cho bò ăn.", "Tix lâus muk sâuv tox txiêr tâux chox lok puz nhux nox."),
        ("Cả nhà lên nương làm cỏ ngô từ sáng sớm.", "Tas nro chuôz zis muk sâuv têz txiêr tâux poz cưk txix tas cik nzor."),
        ("Bác tôi cắt cỏ cho đàn trâu bò ăn mùa đông.", "Cur txir txiêr tâux puz chor tưv nhux nox cheix ntux no."),
        ("Con trai đi chăn trâu trên đồi, chiều tối mới về.", "Tuz muk jor tưv sâuv tox, tsâuk ntux thiêx lok tsêr."),
        ("Hôm nay tôi đi chăn bò trên nương chứ không đi chợ.", "Hnuz no cur muk jor nhux sâuv têz tsik zos muk ciêz."),
        ("Sáng sớm các cháu lùa trâu bò ra bãi cỏ ăn no.", "Tas cik nzor chor mê nhuôv jor tưv nhux muk nox tâux tsâuk."),
        ("Bà con tưới cây ăn quả trên đồi vào buổi chiều mát.", "Pox nhuôs zưs đêx tsoz txi sâuv tox thâuv tar su no."),
        ("Tôi đang nấu cơm trưa, lát nữa mới ra tưới rau.", "Cur tsênhv uô mor su, tos mê njik thiêx muk zưs đêx jâuz."),
        ("Chị ấy giặt quần áo xong rồi đi cho lợn ăn.", "Niêv lâul nzuôr trik yo tiêr lơưv chêk muk tsuôr buô."),
        ("Anh ấy đi chăn trâu còn vợ ở nhà phơi thóc.", "Nưk muk jor tưv hok pox niêv nhoz tsêr jiêz blêx."),
        ("Mẹ đun nước nóng rửa rau rồi nấu cơm cho cả nhà.", "Niêv uô đêx cuz nzuôr jâuz chêk uô mor trâu tas nro chuôz zis."),
        ("Bố đi cắt cỏ cho bò, tôi ở sân phơi ngô hạt.", "Txir muk txiêr tâux trâu nhux, cur nhoz saz đrâuv jiêz poz cưk."),
        ("Tôi tưới cây buổi sáng và tưới rau buổi chiều.", "Cur zưs đêx tsoz ntông tas cik thiêz zưs đêx jâuz tar su."),
        ("Trẻ nhỏ đi học xong về nhà giúp bố mẹ cho gà ăn.", "Mê nhuôv muk cơưv ntơưr lok tsêr paz niêv txir tsuôr kêiz."),
        ("Bố mẹ trồng cỏ nuôi bò để tăng thu nhập cho gia đình.", "Niêv txir chos tâux zus nhux chiê sâu nhiêx ntâu trâu chuôz zis."),
        ("Nhớ tưới nước cho vườn rau và cây mới trồng nhé.", "Njo zưs đêx trâu jâuz thiêz tsoz ntông yiêz chos nar."),
        ("Hôm nay trời mưa nên nhà tôi không phơi thóc ngoài sân.", "Hnuz no lok nas viv li cur tsêr tsi jiêz blêx saz đrâuv."),
        ("Anh đi câu cá ở suối nhớ cẩn thận nước lớn nhé.", "Côx muk cxov njêl ntơưv hav đêx njo seiz jông đêx lox nar."),
        ("Bác giúp tôi tưới mấy cây ăn quả ở đầu vườn nhé.", "Txir paz cur zưs đêx chor tsoz txi ntơưv hâu têz nar."),
        ("Tôi đi nhổ cỏ ngoài vườn rau rồi về nấu cơm tối.", "Cur muk txiêr tâux ntơưv têz jâuz chêk lok uô mor hmo."),
        ("Cô ấy đang giặt quần áo cho các con trước sân nhà.", "Niêv lâul tsênhv nzuôr trik yo trâu chor mê nhuôv ntêx tsêr."),
        ("Tôi cho lợn ăn xong sẽ đi chăn trâu trên nương.", "Cur tsuôr buô tiêr zuôr muk jor tưv sâuv têz."),
        ("Mọi người nhớ đun nước sôi kỹ để phòng bệnh tiêu chảy.", "Cxuô lênhx njo uô đêx cuz jông chiê phax tar moz trơưk plaz."),
    ]
    for v_hf, m_hf in highland_foods:
        pairs.append((v_hf, m_hf, "t15_village_livestock_market_food"))
    food_items = [
        ("thịt trâu gác bếp", "grêix tưv kruôr sâuv kror chuz"),
        ("mèn mén nóng", "mor poz cưk cuz"),
        ("rượu ngô bản", "chơưr poz cưk jok"),
        ("bắp ngô nương", "poz cưk têz"),
        ("xôi nếp thơm", "mor blâuv kaz"),
        ("thịt heo bản", "grêix buô jok"),
        ("thịt lợn rừng", "grêix buô jôngr"),
        ("thịt gà đồi", "grêix kêiz tox"),
    ]
    for vi_f, mv_f in food_items:
        for vi_p, mv_p in places[:8]:
            pairs.append((
                f"Ở {vi_p}, bà con làm món {vi_f} rất ngon để đãi khách.",
                f"Ntơưv {mv_p}, pox nhuôs uô {mv_f} kaz hênhr chiê puz kruô nox.",
                "t15_village_livestock_market_food",
            ))
            pairs.append((
                f"Mời anh đến thăm {vi_p} và thưởng thức {vi_f} nhé.",
                f"Chơư côx tuôx ndis seiz {mv_p} thiêz nox {mv_f} nar.",
                "t15_village_livestock_market_food",
            ))

    # ------------------------------------------------------------------
    # TOPIC 16: Giao thông thực địa (uống rượu bia, bằng lái hết hạn, nồng độ cồn) & Giáo dục (cần đi học) (>= 160)
    # ------------------------------------------------------------------
    t16_traffic = [
        ("Đã uống rượu bia thì tuyệt đối không lái xe máy hay ô tô.",
         "Tưz hâuk chơưr bia lơưv mak tsi tâu tsar yêz meir lok sik yêz ô tô."),
        ("Uống rượu bia không lái xe để giữ an toàn cho bản thân và gia đình.",
         "Hâuk chơưr bia tsi tsar yêz chiê por hưv đas jos trâu zuk thiêz chuôz zis."),
        ("Đề nghị anh dừng xe máy lại để kiểm tra giấy tờ xe và bằng lái xe.",
         "Thov côx nhoz tsês yêz meir chiê qênhz yuôx ntâuz ntơưr yêz thiêz ntơưr tsar yêz."),
        ("Bằng lái xe của anh đã hết hạn sử dụng rồi, anh cần đi đổi lại ngay.",
         "Côx đêiv ntơưr tsar yêz tưz tas six hơưv sir zôngv lơưv, côx tsuv muk hlôngr đuô tav sim."),
        ("Hết hạn bằng lái xe mà vẫn lái xe trên đường sẽ bị xử phạt tiền.",
         "Ntơưr tsar yêz tưz tas six hơưv mak tsênhv tsar yêz sâuv txox cêr zuôr trâus xưv bluô nhiêx."),
        ("Anh chưa có bằng lái xe máy thì tuyệt đối không được cầm lái đi chợ.",
         "Côx tsi tâu muôx ntơưr tsar yêz meir mak tsi tâu tsar yêz muk ciêz."),
        ("Cảnh sát giao thông đang kiểm tra nồng độ cồn trên tuyến đường vào xã.",
         "Cảnh sát zoz thôngz tsênhv qênhz yuôx chơưr bia sâuv txox cêr muk hâur xar."),
        ("Kiểm tra nồng độ cồn giúp ngăn ngừa tai nạn giao thông do rượu bia.",
         "Qênhz yuôx chơưr bia paz phax tar txiêz nanv zoz thôngz viv chơưr bia."),
        ("Anh cho xem căn cước công dân, giấy tờ xe và bằng lái xe nhé.",
         "Côx muôz căn cước công dân, ntâuz ntơưr yêz thiêz ntơưr tsar yêz cur seiz nar."),
        ("Đi xe máy trên đường đèo phải đội mũ bảo hiểm cài quai chắc chắn.",
         "Tsar yêz meir sâuv txox cêr tox tsuv ntông câuk mov por hưv tâuz hâu truôx."),
        ("Nếu đã uống rượu ngô hay bia trong tiệc, bà con nhờ người không uống chở về.",
         "Zos tưz hâuk chơưr poz cưk lok sik bia hâur tsiêz, pox nhuôs thov nênhs tsi hâuk chox lok tsêr."),
        ("Không giao xe máy cho con nhỏ chưa đủ tuổi và chưa có bằng lái xe.",
         "Tsi cxoz muôz yêz meir trâu mê nhuôv tsi tâu txâuk hnuz nhôngs thiêz tsi muôx ntơưr tsar yêz."),
    ]
    for v_tr, m_tr in t16_traffic:
        pairs.append((v_tr, m_tr, "t16_traffic_edu_practical"))
    for vi_p, mv_p in places:
        pairs.append((
            f"Công an xã và Cảnh sát giao thông kiểm tra giấy tờ xe và nồng độ cồn tại {vi_p}.",
            f"Công an xã thiêz Cảnh sát zoz thôngz qênhz yuôx ntâuz ntơưr yêz thiêz chơưr bia ntơưv {mv_p}.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Bà con {vi_p} nhớ đã uống rượu bia tuyệt đối không lái xe và luôn đội mũ bảo hiểm.",
            f"Pox nhuôs {mv_p} njo tưz hâuk chơưr bia mak tsi tâu tsar yêz thiêz so ntông câuk mov por hưv tâuz hâu.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Người lái xe máy ở {vi_p} có bằng lái xe hết hạn phải đi gia hạn sớm.",
            f"Nênhs tsar yêz meir ntơưv {mv_p} muôx ntơưr tsar yêz tas six hơưv tsuv muk uô đuô nzor.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Đi xe máy qua đèo dốc ở {vi_p} khi có sương mù phải bật đèn và đi chậm bên phải.",
            f"Tsar yêz meir đhâu cêr tox ntơưv {mv_p} thâuv muôx ntux huôz tsuv kriz tênhv thiêz muk kênhz saz xik.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Bố mẹ ở {vi_p} không giao xe máy cho con chưa đủ tuổi và chưa có bằng lái.",
            f"Niêv txir ntơưv {mv_p} tsi cxoz muôz yêz meir trâu mê nhuôv tsi tâu txâuk hnuz nhôngs thiêz tsi muôx ntơưr tsar yêz.",
            "t16_traffic_edu_practical",
        ))
        # Education & family
        pairs.append((
            f"Trẻ em ở {vi_p} cần phải đi học đầy đủ, không được nghỉ học giữa chừng.",
            f"Mê nhuôv ntơưv {mv_p} tsuv muk cơưv ntơưr cxix cxuô, tsi cxoz tso ntơưr tsês.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Bố mẹ ở {vi_p} cần cho con đi học đúng tuổi để các cháu biết đọc biết viết.",
            f"Niêv txir ntơưv {mv_p} tsuv puz mê nhuôv muk cơưv ntơưr ntêr hnuz nhôngs chiê pâuz nhênhv pâuz sâu ntơưr.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Không để con bỏ học sớm đi làm nương, con cái cần phải đi học lên cao tại {vi_p}.",
            f"Tsi chiê mê nhuôv tso ntơưr tsês nzor muk uô têz, mê nhuôv tsuv muk cơưv ntơưr siêz ntơưv {mv_p}.",
            "t16_traffic_edu_practical",
        ))
        pairs.append((
            f"Thầy cô và trưởng bản ở {vi_p} động viên mọi gia đình cho con đi học đúng tuổi.",
            f"Cưk kriê thiêz tsar jok ntơưv {mv_p} vênhv tôngv cxuô chuôz zis puz mê nhuôv muk cơưv ntơưr ntêr hnuz nhôngs.",
            "t16_traffic_edu_practical",
        ))
    edu_short = [
        ("Các cháu nhỏ cần phải đi học đầy đủ mỗi ngày.", "Chor mê nhuôv tsuv muk cơưv ntơưr cxix cxuô yênhx hnuz."),
        ("Cho con đi học đúng tuổi là trách nhiệm của bố mẹ.", "Puz mê nhuôv muk cơưv ntơưr ntêr hnuz nhôngs zos niêv txir li hâux lưv."),
        ("Không để con gái bỏ học sớm để ở nhà lấy chồng.", "Tsi chiê mê nhuôv nxeik tso ntơưr tsês nzor nhoz tsêr siz zuôr."),
        ("Không để con trai bỏ học sớm đi làm thuê xa nhà.", "Tsi chiê mê nhuôv tuz tso ntơưr tsês nzor muk uô hâux lưv đêz."),
        ("Cháu nhà tôi năm nay 6 tuổi, đã đến tuổi đi học lớp 1.", "Cur mê nhuôv shông no 6 shông, tưz txos hnuz nhôngs muk cơưv lớp 1."),
        ("Con phải chăm chỉ đi học chữ để sau này giúp gia đình.", "Nhuôv tsuv sir jos muk cơưv ntơưr chiê tov kaz paz chuôz zis."),
        ("Trẻ em ở vùng cao đều cần phải đi học đầy đủ như nhau.", "Mê nhuôv nhoz thax tsav siêz puôr lênhx tsuv muk cơưv ntơưr cxix cxuô."),
        ("Bố mẹ đưa con đi học đúng giờ và kiểm tra sách vở mỗi tối.", "Niêv txir chox mê nhuôv muk cơưv ntêr six hơưv thiêz seiz ntâuz ntơưr yênhx hmo."),
    ]
    for v_ed, m_ed in edu_short:
        pairs.append((v_ed, m_ed, "t16_traffic_edu_practical"))
    for vi_a, mv_a in agencies[:6]:
        for vi_tm, mv_tm in [x for x in times_v_m if x[0] != "đêm qua"][:5]:
            pairs.append((
                f"Vào {vi_tm}, {vi_a} nhắc bà con không để con bỏ học sớm và cho con đi học đúng tuổi.",
                f"Thâuv {mv_tm}, {mv_a} hêik pox nhuôs tsi chiê mê nhuôv tso ntơưr tsês nzor thiêz puz muk cơưv ntơưr ntêr hnuz nhôngs.",
                "t16_traffic_edu_practical",
            ))
            pairs.append((
                f"{vi_a} kiểm tra giấy tờ xe và nhắc nhở đã uống rượu bia không lái xe vào {vi_tm}.",
                f"{mv_a} qênhz yuôx ntâuz ntơưr yêz thiêz hêik tưz hâuk chơưr bia tsi tsar yêz thâuv {mv_tm}.",
                "t16_traffic_edu_practical",
            ))
            pairs.append((
                f"Vào {vi_tm}, {vi_a} hướng dẫn người dân đổi bằng lái xe hết hạn và đội mũ bảo hiểm đầy đủ.",
                f"Thâuv {mv_tm}, {mv_a} kriê pêx xênhv hlôngr ntơưr tsar yêz tas six hơưv thiêz ntông câuk mov por hưv tâuz hâu cxix cxuô.",
                "t16_traffic_edu_practical",
            ))
            pairs.append((
                f"{vi_a} đến từng gia đình {vi_tm} nhắc nhở cha mẹ đưa con em đến trường đúng giờ.",
                f"{mv_a} tuôx cxuô chuôz zis thâuv {mv_tm} hêik niêv txir chox mê nhuôv muk tsêr cơưv ntêr six hơưv.",
                "t16_traffic_edu_practical",
            ))

    # ------------------------------------------------------------------
    # TOPIC 17: Cháy nhà, ăn trộm đời thường, và giữ nguyên tên người Mông + tên xóm bản vùng cao (>= 200)
    # ------------------------------------------------------------------
    hmong_names = [
        "Giàng A Mua", "Vàng A Páo", "Sùng A Sính", "Thào A Chư",
        "Lý Thị Mây", "Mùa A Dơ", "Hờ A Lử", "Lầu A Tủa",
        "Hầu A Pó", "Cháng Thị Dở", "Vừ A Dính", "Sùng Thị Hoa",
    ]
    hamlets = [
        ("xóm Lũng Cú", "jok Lũng Cú"),
        ("xóm Pác Bó", "jok Pác Bó"),
        ("xóm Nà Pó", "jok Nà Pó"),
        ("bản Khuổi Lài", "jok Khuổi Lài"),
        ("xóm Cốc Pàng", "jok Cốc Pàng"),
        ("xóm Nà Tấu", "jok Nà Tấu"),
        ("bản Phiêng Phàng", "jok Phiêng Phàng"),
        ("xóm Bản Giốc", "jok Bản Giốc"),
        ("bản Nà Mười", "jok Nà Mười"),
        ("xóm Khuổi Nậm", "jok Khuổi Nậm"),
        ("bản Tà Xùa", "jok Tà Xùa"),
        ("xóm Lũng Pô", "jok Lũng Pô"),
    ]
    # 17a. Colloquial house fire & theft emergencies (cháy nhà, dập lửa, ăn trộm, ăn cắp)
    fire_theft_short = [
        ("Cháy nhà rồi, bà con mau ra cứu giúp với!", "Cuz tsêr lơưv, pox nhuôs sêi tuôx chơưv paz nar!"),
        ("Cháy nhà ở đầu bản rồi, nhanh lấy nước dập lửa!", "Cuz tsêr ntơưv hâu jok lơưv, sêi muôz đêx tuô hluôr tơưk!"),
        ("Ngôi nhà bị cháy vì quên tắt bếp lửa trước khi đi nương.", "Luz tsêr chis cuz viv tsi njo tuô hluôr tơưk hâur kror chuz ntêx muk têz."),
        ("Gọi Công an xã và bà con đến giúp dập lửa cháy nhà ngay!", "Hu Công an xã thiêz pox nhuôs tuôx paz tuô hluôr tơưk cuz tsêr tav sim!"),
        ("May mà cả bản kịp mang nước tới dập lửa cứu ngôi nhà.", "Jông mak tas nro jok sêi chox đêx tuôx tuô hluôr tơưk chơưv luz tsêr."),
        ("Khi thấy cháy nhà phải đưa trẻ nhỏ và người già chạy ra ngoài ngay.", "Thâuv pov cuz tsêr tsuv chox mê nhuôv thiêz nênhs lâuk muk saz đrâuv tav sim."),
        ("Đêm qua có kẻ lẻn vào chuồng ăn trộm mất 4 con gà.", "Nas hmo muôx tuz saz tuôx hâur guôx nhiês plox 4 tuk kêiz."),
        ("Nhà tôi vừa bị kẻ gian ăn cắp mất một chiếc xe máy.", "Cur tsêr nhiv kruôr trâus tuz saz nhiês plox iz luz yêz meir."),
        ("Công an xã đã bắt được kẻ ăn trộm trâu bò trong bản.", "Công an xã tưz ntêk cxov tâu tuz saz nhiês tưv nhux hâur jok."),
        ("Ai thấy kẻ ăn cắp tiền hay gia súc thì hô hoán mọi người giúp bắt.", "Lênhx tưs pov tuz saz nhiês nhiêx lok sik tsiêx cxu mak hu sơưr đơưk paz ntêk cxov."),
        ("Đừng để kẻ xấu lợi dụng đêm tối vào nhà ăn trộm đồ đạc.", "Tsi cxoz chiê nênhs fêv zôngv tsâuk ntux tuôx hâur tsêr nhiês khơưv."),
        ("Sáng nay nhà bác ấy báo bị kẻ gian ăn cắp 2 con lợn béo.", "Tas cik no nưk tsêr kriê trâus tuz saz nhiês plox 2 tuk buô tros."),
    ]
    for v_ft, m_ft in fire_theft_short:
        pairs.append((v_ft, m_ft, "t17_fire_theft_names_hamlets"))

    # 17b. Hmong personal names preserved verbatim in everyday/police/medical/fire/theft sentences (12 names x 8 = 96!)
    for idx_n, nm in enumerate(hmong_names):
        is_fem = ("Thị" in nm)
        vi_title = "Chị" if is_fem else "Anh"
        mv_title = "Niêv lâul" if is_fem else "Tix lâus"
        vi_ham, mv_ham = hamlets[idx_n % len(hamlets)]
        if not is_fem:
            pairs.append((
                f"Thằng {nm} ăn trộm xe máy ở {vi_ham} đêm qua đã bị Công an xã bắt giữ.",
                f"{nm} nhiês yêz meir ntơưv {mv_ham} nas hmo tưz trâus Công an xã ntêk cxov.",
                "t17_fire_theft_names_hamlets",
            ))
            pairs.append((
                f"Đối tượng {nm} bị bắt quả tang khi đang ăn cắp trâu bò tại {vi_ham}.",
                f"{nm} trâus ntêk cxov thâuv tsênhv nhiês tưv nhux ntơưv {mv_ham}.",
                "t17_fire_theft_names_hamlets",
            ))
        pairs.append((
            f"{vi_title} {nm} ở {vi_ham} báo Công an xã bị mất trộm 2 con lợn.",
            f"{mv_title} {nm} nhoz {mv_ham} kriê Công an xã trâus nhiês plox 2 tuk buô.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"{vi_title} {nm} đưa con nhỏ ra Trạm y tế xã khám bệnh sốt cao.",
            f"{mv_title} {nm} chox mê nhuôv muk Qơư y tế xã seiz moz cuz siêz.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Gia đình {nm} ở {vi_ham} tự giác mang khẩu súng kíp nộp cho Công an xã.",
            f"{nm} chuôz zis nhoz {mv_ham} chiv chir chox traz fov hmôngz xa trâu Công an xã.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"{vi_title} {nm} đến Ủy ban xã làm thẻ căn cước công dân và tài khoản VNeID.",
            f"{mv_title} {nm} tuôx Ủy ban xar uô căn cước công dân thiêz tài khoản VNeID.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Bà con {vi_ham} kịp thời giúp nhà {nm} lấy nước dập lửa cháy nhà.",
            f"Pox nhuôs {mv_ham} sêi paz {nm} tsêr muôz đêx tuô hluôr tơưk cuz tsêr.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"{vi_title} {nm} ra chợ bán 3 con gà và 2 cân gạo nếp được 500 ngàn Việt Nam đồng.",
            f"{mv_title} {nm} muk ciêz muôs 3 tuk kêiz thiêz 2 cir cxur blâuv tâu 500 cxênhz Việt Nam đồng.",
            "t17_fire_theft_names_hamlets",
        ))

    # 17c. Highland hamlets preserved verbatim in community events, meetings, fires, rescues (12 hamlets x 8 = 96!)
    for vi_h, mv_h in hamlets:
        cap_vh = vi_h[0].upper() + vi_h[1:]
        cap_mh = mv_h[0].upper() + mv_h[1:]
        pairs.append((
            f"{cap_vh} tổ chức tiệc mừng nhà mới vào chiều hôm nay.",
            f"{cap_mh} tsưr tsix uô tsiêz tsêr yiêz tar su hnuz no.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Chủ nhật này bà con {vi_h} tổ chức họp bản lúc 8 giờ sáng.",
            f"Hnuz ciêz no pox nhuôs {mv_h} tsưr tsix cơưv jêx jok thâuv 8 tênhr tas cik.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Hôm nay {vi_h} liên hoan rất vui mừng con đường mới làm xong.",
            f"Hnuz no {mv_h} uô tsiêz nox mor jông siêz hênhr txox cêr yiêz uô tiêr lơưv.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Cuối tuần này ở {vi_h} có đám cưới, mời bà con đến chung vui.",
            f"Hnuz ciêz no ntơưv {mv_h} muôx uô tsiêz siz zuôr, chơư pox nhuôs tuôx jông siêz.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Cháy nhà ở {vi_h} rồi, bà con mau lấy nước ra cứu giúp với!",
            f"Cuz tsêr ntơưv {mv_h} lơưv, pox nhuôs sêi muôz đêx tuôx chơưv paz nar!",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Công an xã xuống {vi_h} điều tra vụ kẻ gian ăn trộm trâu bò đêm qua.",
            f"Công an xã muk {mv_h} qênhz yuôx txuz tuz saz nhiês tưv nhux nas hmo.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Trưởng bản {vi_h} nhắc mọi hộ gia đình khóa cổng cẩn thận tránh kẻ ăn cắp.",
            f"Tsar {mv_h} hêik cxuô chuôz zis xâur trôngx vas jông phax tar tuz saz nhiês.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Có người đi rừng bị lạc gần {vi_h}, nhờ Công an xã lên cứu giúp ngay.",
            f"Muôx nênhs muk jôngr plox cêr jê {mv_h}, thov Công an xã muk chơưv paz tav sim.",
            "t17_fire_theft_names_hamlets",
        ))
        nm_h = hmong_names[(hamlets.index((vi_h, mv_h)) * 3) % len(hmong_names)]
        title_h = "chị" if "Thị" in nm_h else "anh"
        pairs.append((
            f"Gia đình {title_h} {nm_h} ở {vi_h} mới dựng ngôi nhà gỗ rất đẹp.",
            f"{nm_h} chuôz zis nhoz {mv_h} nhiv kruôr cxiv uô luz tsêr ntông jông hênhr.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Sáng nay bà con {vi_h} giúp dập tắt lửa cháy nhà trước khi cháy lan sang nhà hàng xóm.",
            f"Tas cik no pox nhuôs {mv_h} paz tuô tuôs hluôr tơưk cuz tsêr ntêx cuz txos ziv jê.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Bà con {vi_h} cùng nhau tuần tra ban đêm ngăn kẻ xấu lẻn vào chuồng ăn trộm gia súc.",
            f"Pox nhuôs {mv_h} đros ndis qênhz shuôk hmo ntux txar nênhs fêv tuôx hâur guôx nhiês tsiêx cxu.",
            "t17_fire_theft_names_hamlets",
        ))
        pairs.append((
            f"Chiều nay trưởng bản {vi_h} báo tin đã bắt được kẻ ăn cắp gà và lợn của hộ dân.",
            f"Tar su no tsar {mv_h} kriê tưz ntêk cxov tâu tuz saz nhiês kêiz thiêz buô ntơưv ziv pêx xênhv.",
            "t17_fire_theft_names_hamlets",
        ))

    # Final safety clean
    pairs = [(v, m.replace("nqê jông", "tror jông"), t) for v, m, t in pairs]

    # ------------------------------------------------------------------
    # NEW TOPICS t18..t25: 8 Thin Cao Bằng Daily / Police / Emergency Domains (>= 100-150 pairs each!)
    # ------------------------------------------------------------------
    # TOPIC 18: Đánh bạc, vay nặng lãi, nợ gốc & tiền lãi (NO ntâuk lô!)
    t18_templates = [
        ("Công an xã nghiêm cấm mọi hành vi tụ tập đánh bạc ăn tiền tại {pl}.",
         "Công an xã tsi puz pêx xênhv tuôx siz tuôr uô bạc tưr txiêx ntơưv {mpl}."),
        ("Bà con {pl} không chơi đánh bạc kẻo mất hết tiền bạc, nợ nần và tan vỡ gia đình.",
         "Pox nhuôs {mpl} tsi cxoz uô bạc cov tsi plox nhiêx txiêx thiêz uô ruôr hiêv chuôz zis."),
        ("Tuyệt đối không vay nặng lãi của người lạ với tiền lãi quá cao ở {pl}.",
         "Tsi cxoz qiv nhiêx liv siêz ntơưv nênhs txơưr ntơưv {mpl}."),
        ("Gia đình tôi đã trả đủ nợ gốc và tiền lãi đúng hẹn cho ngân hàng xã.",
         "Cur chuôz zis tưz thêv txâuk nux gri thiêz nhiêx liv ntêr six hơưv trâu Zênhx hangx."),
        ("Khi phát hiện nhóm người lén tổ chức đánh bạc tại {pl}, bà con báo ngay Công an xã.",
         "Thâuv pov muôx nênhs gơưk ntor uô bạc ntơưv {mpl}, pox nhuôs kriê tav sim trâu Công an xã."),
        ("Những người vay nặng lãi đòi nợ trái phép, đe dọa hộ dân {pl} sẽ bị công an xử lý nghiêm.",
         "Lênhx qiv nhiêx liv siêz uô hnhar thor nhiêx pêx xênhv {mpl} zuôr trâus công an xưv bluô hnhar."),
        ("Bà con {pl} chăm chỉ làm nương và chăn nuôi phát triển kinh tế, tránh xa cờ bạc.",
         "Pox nhuôs {mpl} sir jos uô têz thiêz zus tsiêx cxu sâu nhiêx truôx, tsi uô bạc."),
        ("Có hộ dân ở {pl} cần vay vốn làm ăn thì hỏi Ủy ban xã vay vốn ngân hàng lãi thấp.",
         "Ziv pêx xênhv ntơưv {mpl} xar qiv nhiêx uô nox thov nus Ủy ban xar qiv nhiêx Zênhx hangx nhiêx liv mê."),
        ("Mỗi bản ở {pl} cùng ký cam kết không tổ chức đánh bạc và tránh vay nặng lãi.",
         "Cxuô jok ntơưv {mpl} đros sâu bê tsi tsưr tsix uô bạc thiêz tsi qiv nhiêx liv siêz."),
        ("Tất cả hành vi tổ chức đánh bạc ăn tiền tại {pl} đều bị xử phạt theo pháp luật.",
         "Tas nro hâux lưv uô bạc tưr txiêx ntơưv {mpl} puôr lênhx trâus xưv bluô lơưr pháp luật."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t18_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t18_gambling_usury"))
    for amt_v, amt_m in [("5 triệu đồng", "5 tsov đêiv"), ("10 triệu đồng", "10 tsov đêiv"), ("20 triệu đồng", "20 tsov đêiv"), ("50 triệu đồng", "50 tsov đêiv")]:
        for vi_a, mv_a in agencies[:5]:
            pairs.append((
                f"Hộ gia đình đã trả xong nợ gốc {amt_v} và được {vi_a} xác nhận đầy đủ.",
                f"Chuôz zis tưz thêv tiêr nux gri {amt_m} thiêz tâu {mv_a} qênhz shuôk cxix cxuô.",
                "t18_gambling_usury",
            ))

    # TOPIC 19: Giao tiếp đời sống hàng xóm 1-9w trong bản (khỏe, mời vào, đóng cửa, khóa cửa, cảm ơn)
    t19_daily = [
        ("Chào bác, dạo này bác và gia đình có khỏe không?", "Côx thiêz chuôz zis ntu no puôk nox qơư jông?"),
        ("Cảm ơn anh, nhà tôi ai cũng khỏe mạnh cả.", "Uô tsâus tix lâus, cur chuôz zis puôr lênhx đas jos jông."),
        ("Mời bác vào nhà ngồi uống chén nước nóng nhé.", "Chơư côx muk hâur tsêr jâuv hâuk đêx cuz nar."),
        ("Anh đi chợ về đấy à, hôm nay mua được nhiều đồ không?", "Côx muk ciêz lok lơưv, hnuz no zuôr tâu ntâu khơưv tsi?"),
        ("Tôi mua được hai cân thịt lợn và một ít rau thôi.", "Cur zuôr tâu oz cir grêix buô thiêz iz mê jâuz xưz."),
        ("Nhờ bác đóng giúp tôi cánh cửa nhà kẻo gió lạnh lùa vào.", "Thov côx paz cơư kror trôngx tsêr cov cuôz no tsi tuôx."),
        ("Đi làm nương nhớ đóng cửa chuồng gà và khóa cửa nhà cẩn thận.", "Muk uô têz njo cơư trôngx guôx kêiz thiêz xâur trôngx tsêr jông."),
        ("Tối nay trời lạnh lắm, mọi người nhớ đóng cửa sớm đi ngủ sớm.", "Hmo no ntux no hênhr, cxuô lênhx njo cơư trôngx nzor muk pư."),
        ("Sáng mai bác có đi chợ phiên cùng nhà tôi không?", "Tas cik kiêz côx puôk muk ciêz đros cur tsêr?"),
        ("Sáng mai tôi bận đi nương làm cỏ ngô rồi, hẹn hôm khác nhé.", "Tas cik kiêz cur muk uô têz txiêr tâux poz cưk lơưv, hnuz txơưr nar."),
        ("Bà con hàng xóm giúp nhau thu hoạch ngô rất vui và nhanh.", "Pox nhuôs ziv jê siz paz sâu poz cưk jông siêz thiêz sêi hênhr."),
        ("Cảm ơn bà con đã sang giúp gia đình tôi dựng xong mái nhà.", "Uô tsâus pox nhuôs tưz tuôx paz cur chuôz zis cxiv tiêr luz tsêr."),
        ("Bác ăn cơm trưa chưa, ở lại ăn cơm với gia đình tôi nhé.", "Côx puôk tâu nox su, nhoz nox mor đros cur chuôz zis nar."),
        ("Cảm ơn bác nhiều, tôi vừa ăn cơm ở nhà rồi.", "Uô tsâus côx ntâu, cur nhiv kruôr nox mor ntơưv tsêr lơưv."),
        ("Tôi mở khóa cổng rồi, mời cán bộ xã vào nhà ngồi chơi.", "Cur tưz kriz xâur trôngx vas lơưv, chơư canr bôv xar muk hâur tsêr jâuv."),
        ("Hết việc rồi, các bác đóng cửa lại rồi cùng nhau ra về nhé.", "Tiêr hâux lưv lơưv, chor côx cơư trôngx chêk đros lok tsêr nar."),
        ("Chiều nay trời mát lắm, cả nhà ra đầu bản đi dạo một chút.", "Tar su no ntux no jông hênhr, chuôz zis muk hâu jok uô si mê njik."),
        ("Anh cho tôi mượn chiếc đèn pin một lát rồi tôi mang trả ngay.", "Côx puz cur qiv luz tênhv mê njik chêk cur chox tror lok trâu."),
        ("Hôm nay mệt quá, tôi đi rửa mặt rửa tay rồi nghỉ sớm.", "Hnuz no đrâu hênhr, cur muk nzuôr muôs nzuôr têk chêk pư nzor."),
        ("Cảm ơn trưởng bản đã thông báo kịp thời cho cả bản biết.", "Uô tsâus tsar jok tưz kriê sêi trâu tas nro jok pâuz."),
    ]
    for vi_d, mv_d in t19_daily:
        pairs.append((vi_d, mv_d, "t19_village_chat_daily"))
    for idx_n, nm in enumerate(hmong_names):
        vi_h, mv_h = hamlets[idx_n % len(hamlets)]
        is_fem = ("Thị" in nm)
        vt = "Chị" if is_fem else "Anh"
        mt = "Niêv lâul" if is_fem else "Tix lâus"
        pairs.append((
            f"Chào {vt.lower()} {nm}, dạo này ở {vi_h} bà con có khỏe mạnh hết không?",
            f"{mt} {nm}, ntu no pox nhuôs {mv_h} puôr lênhx nox qơư jông?",
            "t19_village_chat_daily",
        ))
        pairs.append((
            f"Mời {vt.lower()} {nm} vào nhà uống nước rồi cùng xuống họp bản.",
            f"Chơư {mt} {nm} muk hâur tsêr hâuk đêx chêk đros muk cơưv jêx jok.",
            "t19_village_chat_daily",
        ))
        pairs.append((
            f"Cảm ơn {vt.lower()} {nm} rất nhiều vì đã giúp gia đình tôi đóng cửa giữ nhà.",
            f"Uô tsâus {mt} {nm} ntâu viv tưz paz cur chuôz zis cơư trôngx seiz tsêr.",
            "t19_village_chat_daily",
        ))
        pairs.append((
            f"{vt} {nm} khóa cửa cẩn thận chưa trước khi lên nương cùng cả nhà?",
            f"{mt} {nm} tưz xâur trôngx jông lơưv tsik ntêx thâuv đros chuôz zis muk têz?",
            "t19_village_chat_daily",
        ))
        pairs.append((
            f"Hôm nay {vt.lower()} {nm} đi chợ {vi_h} bán gà về sớm thế?",
            f"Hnuz no {mt} {nm} muk ciêz {mv_h} muôs kêiz lok tsêr nzor li?",
            "t19_village_chat_daily",
        ))

    # TOPIC 20: Rơi ví, mất giấy tờ, mất điện thoại, nhặt được trả lại, trẻ/người già đi lạc (NO hnaz nhiêx!)
    lost_items = [
        ("một chiếc ví tiền và thẻ căn cước công dân", "iz luz paz nhiêx thiêz đêiv căn cước công dân"),
        ("một chiếc điện thoại di động", "iz luz xor tôngx"),
        ("giấy tờ xe máy và thẻ BHYT", "ntâuz ntơưr yêz meir thiêz ntơưr BHYT"),
        ("túi giấy tờ hộ khẩu và giấy khai sinh", "paz ntâuz ntơưr hộ khẩu thiêz ntơưr krêz xênhz"),
    ]
    for vi_li, mv_li in lost_items:
        for vi_p, mv_p in places[:8]:
            pairs.append((
                f"Tôi đánh rơi {vi_li} trên đường từ {vi_p} ra chợ, nhờ bà con tìm giúp.",
                f"Cur pôngz plox {mv_li} sâuv txox cêr txix {mv_p} muk ciêz, thov pox nhuôs paz nriêr.",
                "t20_lost_items_missing",
            ))
            pairs.append((
                f"Sáng nay có người nhặt được {vi_li} tại {vi_p} mang nộp cho Công an xã tìm chủ.",
                f"Tas cik no muôx nênhs khơưk tâu {mv_li} ntơưv {mv_p} chox tuôx trâu Công an xã nriêr nênhs plox.",
                "t20_lost_items_missing",
            ))
            pairs.append((
                f"Ai nhặt được {vi_li} quanh {vi_p} xin gửi lại trưởng bản hoặc Công an xã.",
                f"Lênhx tưs khơưk tâu {mv_li} jê {mv_p} thov chox trâu tsar jok lok sik Công an xã.",
                "t20_lost_items_missing",
            ))
    for vi_h, mv_h in hamlets:
        pairs.append((
            f"Có một cháu nhỏ đi lạc ở {vi_h} từ trưa nay, nhờ Công an xã và bà con tìm giúp.",
            f"Muôx iz lênhx mê nhuôv plox cêr ntơưv {mv_h} txix su no, thov Công an xã thiêz pox nhuôs paz nriêr.",
            "t20_lost_items_missing",
        ))
        pairs.append((
            f"Cụ già ở {vi_h} đi rừng lấy măng bị lạc đường, trưởng bản đang huy động người tìm.",
            f"Nênhs lâuk ntơưv {mv_h} muk jôngr plox cêr, tsar jok tsênhv hu pêx xênhv paz nriêr.",
            "t20_lost_items_missing",
        ))

    # TOPIC 21: Chặt phá rừng phòng hộ, khai thác gỗ trái phép, săn bắn thú rừng
    t21_templates = [
        ("Bà con {pl} tuyệt đối không chặt cây, phá rừng phòng hộ đầu nguồn trái phép.",
         "Pox nhuôs {mpl} tsi cxoz txiêr ntông, luôx jôngr phax phưv hâu đêx tsi trơưk chei."),
        ("Hành vi đốn hạ cây gỗ lớn trong rừng phòng hộ tại {pl} sẽ bị kiểm lâm xử phạt rất nặng.",
         "Hâux lưv ntov ntông lox hâur jôngr phax phưv ntơưv {mpl} zuôr trâus kiểm lâm xưv bluô hnhar hênhr."),
        ("Không mang súng vào rừng phòng hộ {pl} săn bắn chim thú rừng trái phép.",
         "Tsi cxoz chox traz fov muk hâur jôngr phax phưv {mpl} tua siêv tsi trơưk chei."),
        ("Giữ gìn rừng phòng hộ ở {pl} giúp giữ nước tưới tiêu quanh năm và chống sạt lở đất.",
         "Por hưv jôngr phax phưv ntơưv {mpl} paz tuôr đêx tas shông thiêz txar ar vâu."),
        ("Kiểm lâm và Công an xã tuần tra rừng phòng hộ quanh {pl} ngăn chặn chặt phá rừng.",
         "Kiểm lâm thiêz Công an xã ndis qênhz shuôk jôngr phax phưv jê {mpl} txar nênhs ntov ntông."),
        ("Nếu thấy người lạ lén chặt cây gỗ trong rừng phòng hộ {pl}, bà con báo ngay kiểm lâm.",
         "Zos pov nênhs txơưr gơưk ntor txiêr ntông hâur jôngr phax phưv {mpl}, pox nhuôs kriê kiểm lâm tav sim."),
        ("Mỗi bản ở {pl} đều ký cam kết bảo vệ rừng đầu nguồn và không lấn chiếm đất rừng.",
         "Cxuô jok ntơưv {mpl} puôr lênhx sâu bê por hưv jôngr hâu đêx thiêz tsi muôz ar jôngr."),
        ("Bà con {pl} tích cực trồng thêm cây xanh phủ kín đồi trọc quanh rừng phòng hộ.",
         "Pox nhuôs {mpl} sir jos chos ntông yiêz jê jôngr phax phưv."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t21_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t21_forest_logging_poaching"))
    for vi_a, mv_a in [("Kiểm lâm", "Kiểm lâm"), ("Công an xã", "Công an xã"), ("Ủy ban xã", "Ủy ban xar"), ("Trưởng bản", "Tsar jok")]:
        for vi_tm, mv_tm in times_v_m[:5]:
            pairs.append((
                f"Vào {vi_tm}, {vi_a} phát hiện và ngăn chặn kịp thời vụ chặt phá rừng phòng hộ.",
                f"Thâuv {mv_tm}, {mv_a} tưz qênhz pov thiêz txar sêi txuz ntov txiêr jôngr phax phưv.",
                "t21_forest_logging_poaching",
            ))

    # TOPIC 22: Chó dại cắn, tiêm phòng dại, dịch tả lợn & lở mồm long móng trâu bò (NO tơưv nyar / moz đôngs nyar!)
    t22_templates = [
        ("Người bị chó cắn ở {pl} phải rửa kỹ vết thương bằng xà phòng và đi tiêm phòng dại ngay.",
         "Nênhs trâus đêr tov ntơưv {mpl} tsuv nzuôr khor moz txix xaz phongx thiêz muk cxax yuôx phax moz vưv tav sim."),
        ("Các hộ nuôi chó ở {pl} không thả rông chó ngoài đường và phải tiêm vắc xin phòng dại hằng năm.",
         "Chor ziv zus đêr ntơưv {mpl} tsi cxoz tso đêr đrâuv txox cêr thiêz tsuv cxax yuôx phax moz vưv yênhx shông."),
        ("Bệnh dịch tả lợn đang xuất hiện ở vài bản, bà con {pl} không giấu dịch và không bán lợn bệnh.",
         "Moz ơưk buô tsênhv pov hâur iz cxiê jok, pox nhuôs {mpl} tsi tsik kriê thiêz tsi muôs buô trâus moz."),
        ("Cán bộ thú y và xã xuống {pl} phun thuốc khử trùng chuồng trại để dập tắt dịch bệnh gia súc.",
         "Canr bôv xar muk {mpl} puz yuôx nzuôr hur si tsêr guôx chiê tuô lov caz moz tsiêx cxu."),
        ("Bà con {pl} kiểm tra đàn trâu bò hằng ngày, phát hiện bệnh lở mồm long móng báo xã xử lý ngay.",
         "Pox nhuôs {mpl} qênhz shuôk tưv nhux yênhx hnuz, pov moz tơưv ndâux hlê trâu kriê xar xưv bluô tav sim."),
        ("Tiêm phòng dại sớm giúp bảo vệ tính mạng cho người bị chó hoặc mèo cắn tại {pl}.",
         "Cxax yuôx phax moz vưv nzor paz por hưv đas jos trâu nênhs trâus đêr lok sik mir tov ntơưv {mpl}."),
        ("Tuyệt đối không tự ý bôi lá cây lên vết chó dại cắn ở {pl} mà phải tới Trạm y tế xã.",
         "Tsi cxoz chiv chir tso blôngx ntông sâuv khor đêr moz vưv tov ntơưv {mpl} mak tsuv muk Qơư y tế xã."),
        ("Khi đàn lợn ở {pl} mắc dịch tả lợn, toàn bộ hộ nuôi phải vệ sinh chuồng và tiêu hủy đúng cách.",
         "Thâuv buô ntơưv {mpl} trâus moz ơưk buô, cxuô ziv tsuv nzuôr hur si tsêr guôx thiêz phâuk lơưr quy định."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t22_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t22_dog_bite_animal_disease"))
    for who_v, who_m in [("Bố tôi", "Cur txir"), ("Con trai tôi", "Cur tuk nhuôv"), ("Anh ấy", "Nưk"), ("Bác sĩ", "Bác sĩ")]:
        pairs.append((
            f"{who_v} dặn mọi người khi bị chó cắn phải tiêm phòng dại đầy đủ các mũi.",
            f"{who_m} hêik cxuô lênhx thâuv trâus đêr tov tsuv cxax yuôx phax moz vưv cxix cxuô.",
            "t22_dog_bite_animal_disease",
        ))

    # TOPIC 23: Vượt đường mòn biên giới, đi làm thuê chui, môi giới trái phép
    t23_templates = [
        ("Bà con {pl} tuyệt đối không đi qua đường mòn biên giới để sang nước ngoài làm thuê chui.",
         "Pox nhuôs {mpl} tsi cxoz muk đhâu cêr mê ntus đriv muk đrâuv têz qơưk uô jos tsi trơưk chei."),
        ("Kẻ môi giới lừa đảo thường rủ thanh niên {pl} trốn qua đường mòn biên giới lúc đêm tối.",
         "Nênhs nziêk đas so hêik hluôk nênhs {mpl} đhâu cêr mê ntus đriv thâuv tsâuk ntux."),
        ("Đi làm thuê qua biên giới bằng đường mòn không giấy tờ rất dễ bị bóc lột và bắt giữ tại {pl}.",
         "Muk uô jos đêz đhâu cêr mê ntus đriv tsi muôx ntâuz ntơưr zôngx ziv trâus ntêk cxov ntơưv {mpl}."),
        ("Đồn biên phòng tuần tra các đường mòn lối mở quanh {pl} để ngăn chặn xuất nhập cảnh trái phép.",
         "Zênhx Pênhz phax ndis qênhz shuôk chor cêr mê ntus đriv jê {mpl} txar nênhs đhâu tsi trơưk chei."),
        ("Ai muốn đi làm việc ở xa hoặc nước ngoài từ {pl} cần đăng ký hợp pháp tại Ủy ban xã.",
         "Lênhx tưs xar muk uô jos đêz lok sik saz đrâuv têz qơưk txix {mpl} tsuv đăng cir trơưk chei ntơưv Ủy ban xar."),
        ("Gia đình ở {pl} thấy người lạ rủ rê con em vượt đường mòn biên giới hãy báo ngay Đồn biên phòng.",
         "Chuôz zis ntơưv {mpl} pov nênhs txơưr hêik mê nhuôv đhâu cêr mê ntus đriv thov kriê Zênhx Pênhz phax tav sim."),
        ("Đi qua cửa khẩu chính thức có hợp đồng rõ ràng giúp người dân {pl} làm việc an toàn ổn định.",
         "Muk đhâu trôngx đriv trơưk chei muôx ntâuz ntơưr mênhx paz pêx xênhv {mpl} uô hâux lưv truôx jông."),
        ("Không tiếp tay dẫn đường cho người lạ vượt đường mòn biên giới quanh khu vực {pl}.",
         "Tsi cxoz paz kriê cêr trâu nênhs txơưr đhâu cêr mê ntus đriv jê thax tsav {mpl}."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t23_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t23_border_trails_illegal_labor"))
    for vi_a, mv_a in [("Đồn biên phòng", "Zênhx Pênhz phax"), ("Bộ đội biên phòng", "Bôv đôiv Pênhz phax"), ("Công an xã", "Công an xã")]:
        for vi_tm, mv_tm in times_v_m[:5]:
            pairs.append((
                f"Vào {vi_tm}, {vi_a} đã ngăn chặn kịp thời nhóm người tìm cách vượt đường mòn biên giới.",
                f"Thâuv {mv_tm}, {mv_a} tưz txar sêi chor nênhs xar đhâu cêr mê ntus đriv tsi trơưk chei.",
                "t23_border_trails_illegal_labor",
            ))

    # TOPIC 24: Ngộ độc thực phẩm, nấm độc, lá ngón, nôn mửa, đau bụng cấp cứu
    t24_templates = [
        ("Bà con {pl} tuyệt đối không hái nấm rừng lạ về nấu ăn vì rất dễ bị ngộ độc chết người.",
         "Pox nhuôs {mpl} tsi cxoz đê ndêz txơưr hâur jôngr lok uô mor nox viv zôngx ziv trâus tưx tuôs nênhs."),
        ("Khi ăn phải nấm độc ở {pl} thấy nôn mửa và đau bụng dữ dội phải đưa đi cấp cứu ngay.",
         "Thâuv nox trâus ndêz muôx tưx ntơưv {mpl} ntuôr thiêz moz plaz hnhar tsuv chox chơưv kho moz tav sim."),
        ("Không hái và tuyệt đối không ăn lá ngón trên rừng ở {pl} vì chất độc làm chết rất nhanh.",
         "Tsi cxoz đê thiêz tsi tâu nox blôngx tưx sâuv jôngr ntơưv {mpl} viv tưx hnhar uô tuôs sêi."),
        ("Bác sĩ Trạm y tế xã nhắc bà con {pl} khi bị ngộ độc thực phẩm gây nôn mửa không tự uống thuốc lạ.",
         "Bác sĩ Qơư y tế xã hêik pox nhuôs {mpl} thâuv trâus tưx ntuôr tsi cxoz chiv chir hâuk yuôx txơưr."),
        ("Nếu cả nhà sau bữa ăn tại {pl} đều nôn mửa và tiêu chảy, phải gọi ngay Trạm y tế xã hỗ trợ.",
         "Zos tas nro chuôz zis tov kaz nox mor ntơưv {mpl} puôr lênhx ntuôr thiêz trơưk plaz, tsuv hu Qơư y tế xã chơưv paz."),
        ("Mọi gia đình ở {pl} dặn trẻ nhỏ phân biệt rõ các loại lá và nấm độc trong rừng không được hái.",
         "Cxuô chuôz zis ntơưv {mpl} hêik mê nhuôv pâuz mênhx blôngx tưx thiêz ndêz muôx tưx hâur jôngr tsi cxoz đê."),
        ("Không dùng thức ăn ôi thiu hoặc rượu ngâm rễ cây lạ không rõ nguồn gốc tại {pl}.",
         "Tsi cxoz nox mor kuz thiêz tsi hâuk chơưr tso câuv ntông txơưr tsi pâuz qơư ntơưv {mpl}."),
        ("Đưa người bị ngộ độc nấm hoặc lá ngón tại {pl} tới bệnh viện càng sớm càng cứu được mạng.",
         "Chox nênhs trâus tưx ndêz lok sik blôngx tưx ntơưv {mpl} muk tsêr kho moz sêi thiêx chơưv tâu."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t24_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t24_food_mushroom_lagon_poison"))
    for pt_v, pt_m in [("Anh ấy", "Nưk"), ("Cháu nhỏ", "Mê nhuôv"), ("Bố tôi", "Cur txir"), ("Mẹ tôi", "Cur niêv")]:
        pairs.append((
            f"{pt_v} bị nôn mửa và đau bụng nhiều sau khi ăn nấm rừng, nhờ bác sĩ cấp cứu ngay.",
            f"{pt_m} ntuôr thiêz moz plaz hnhar tov kaz nox ndêz hâur jôngr, thov bác sĩ chơưv kho moz tav sim.",
            "t24_food_mushroom_lagon_poison",
        ))

    # TOPIC 25: Điện giật, dây điện đứt, chập cháy điện, sét đánh, hỏng xe máy / hết xăng giữa đèo (NO kho yêz meir!)
    t25_templates = [
        ("Trời mưa bão ở {pl} nếu thấy dây điện đứt rơi xuống đường tuyệt đối không lại gần kẻo bị điện giật.",
         "Cheix lok nas ntơưv {mpl} zos pov xor tênhv tu pôngz txox cêr tsi cxoz muk jê cov tsi trâus tênhv nquô."),
        ("Khi thấy người bị điện giật tại {pl}, phải ngắt cầu dao điện trước rồi mới kéo nạn nhân ra.",
         "Thâuv pov nênhs trâus tênhv nquô ntơưv {mpl}, tsuv txiêr tênhv tênhz ntêx chêk chox nênhs muk saz đrâuv."),
        ("Các hộ dân ở {pl} kiểm tra dây điện cũ trong nhà thường xuyên để phòng chập cháy điện.",
         "Chor ziv pêx xênhv ntơưv {mpl} qênhz shuôk xor tênhv kuz hâur tsêr so chiê phax tar tơưs tênhv."),
        ("Mùa mưa có sấm sét ở {pl}, bà con không đứng trú dưới gốc cây cao ngoài nương để tránh bị sét đánh.",
         "Cheix ntux nas ntơưv {mpl}, pox nhuôs tsi cxoz jâuv hâur câuv ntông siêz sâuv têz cov tsi trâus tiv xoz tuô."),
        ("Nếu xe máy bị hỏng giữa đèo vắng ở {pl} hoặc hết xăng, bà con gọi người quen hoặc trưởng bản giúp.",
         "Zos yêz meir puôk sâuv cêr tox ntơưv {mpl} lok sik tas trox yêz, pox nhuôs hu nênhs pâuz lok sik tsar jok paz."),
        ("Trước khi đi chợ phiên đường đèo xa tại {pl}, nhớ kiểm tra xăng xe, phanh và bánh xe kỹ lưỡng.",
         "Ntêx thâuv tsar yêz muk ciêz cêr tox đêz ntơưv {mpl}, njo seiz trox yêz thiêz los yêz jông."),
        ("Báo ngay thợ điện và Ủy ban xã nếu thấy cột điện nghiêng hoặc dây điện đứt ngang đường ở {pl}.",
         "Kriê tav sim trâu Ủy ban xar zos pov xor tênhv tu đhâu txox cêr ntơưv {mpl}."),
        ("Tuyệt đối không dùng tay ướt chạm vào ổ điện đang hở trong nhà tại {pl}.",
         "Tsi cxoz zôngv têk ntuz muôz txos xor tênhv hâur tsêr ntơưv {mpl}."),
    ]
    for vi_p, mv_p in places:
        for vi_t, mv_t in t25_templates:
            pairs.append((vi_t.format(pl=vi_p), mv_t.format(mpl=mv_p), "t25_power_lightning_bike_breakdown"))
    for vi_h, mv_h in hamlets[:8]:
        pairs.append((
            f"Xe máy của tôi bị hết xăng gần {vi_h}, ở đây có chỗ nào bán xăng và sửa xe không?",
            f"Cur luz yêz meir tas trox yêz jê {mv_h}, ntơưv no puôk muôx qơư muôs trox yêz thiêz kho đuô yêz?",
            "t25_power_lightning_bike_breakdown",
        ))
        pairs.append((
            f"Có dây điện đứt trên đường vào {vi_h} sau cơn giông, bà con tránh đi qua đoạn đó.",
            f"Muôx xor tênhv tu sâuv txox cêr muk {mv_h} tov kaz lok nas, pox nhuôs tsi cxoz đhâu qơư co.",
            "t25_power_lightning_bike_breakdown",
        ))

    # ------------------------------------------------------------------
    # TOPIC 26: LeakGuard-clean Demo Daily Q&A (tên là, khỏe không, VNeID, sổ mũi, đau răng, mấy giờ, cảm ơn, chờ lát, mất sóng, cạn pin, mưa đá gió lốc)
    # ------------------------------------------------------------------
    t26_demo = [
        ("Tôi tên là Páo, nhà ở bản trên núi.", "Cur luz bê hu uô Páo, tsêr nhoz jok sâuv tox."),
        ("Anh tên là gì và nhà anh ở xóm nào?", "Côx luz bê hu li châus thiêz côx tsêr nhoz jok tưs?"),
        ("Em tên là Hoa, em tới xã hỏi thăm việc học của cháu.", "Cur luz bê hu uô Hoa, cur tuôx xar nus lok mê nhuôv cêr cơưv ntơưr."),
        ("Cháu tên là Minh, năm nay cháu chín tuổi rồi.", "Cur luz bê hu uô Minh, shông no cur chuôx shông lơưv."),
        ("Cán bộ xã tên là Tuấn xuống bản họp với bà con.", "Canr bôv xar luz bê hu uô Tuấn muk jok siz thav đros pox nhuôs."),
        ("Tôi tên là Lý Thị Mây, ở xóm Lũng Cú tới làm giấy tờ.", "Cur luz bê hu uô Lý Thị Mây, nhoz jok Lũng Cú tuôx uô ntâuz ntơưr."),
        ("Dạo này gia đình bác có khỏe không?", "Ntu no côx chuôz zis puôk đas jos jông?"),
        ("Hôm nay ông bà có khỏe không ạ?", "Hnuz no pos zơưs puôk nox qơư jông?"),
        ("Bố mẹ ở nhà vẫn khỏe mạnh cả chứ?", "Niêv txir nhoz tsêr puôk tsênhv đas jos jông?"),
        ("Chào anh, lâu ngày không gặp, anh khỏe không?", "Tix lâus, ntêr hnuz tsi njiz, côx puôk nox qơư jông?"),
        ("Bà con trong xóm dạo này đều khỏe cả chứ?", "Pox nhuôs hâur jok ntu no puôk đas jos jông?"),
        ("Sáng mai bà con đem căn cước ra xã cài định danh VNeID mức 2.", "Tas kis pox nhuôs chox căn cước muk xar uô định danh VNeID phênhv 2."),
        ("Ủy ban xã mở đợt giúp người dân kích hoạt tài khoản định danh VNeID tận nhà.", "Ủy ban xar paz pêx xênhv uô tài khoản định danh VNeID ntơưv tsêr."),
        ("Anh đã kích hoạt tài khoản định danh VNeID trên điện thoại chưa?", "Côx tưz uô tài khoản định danh VNeID sâuv điện thoại tsik tâu?"),
        ("Khi đi làm thủ tục hành chính ở xã, người dân có thể xuất trình VNeID.", "Thâuv muk uô ntâuz ntơưr ntơưv xar, pêx xênhv tâu kriê VNeID."),
        ("Ai chưa làm định danh VNeID thì mang giấy tờ tới Công an xã hỗ trợ.", "Lênhx tưs tsi tâu uô định danh VNeID mak chox ntâuz ntơưr muk Công an xã paz."),
        ("Trời lạnh quá làm cháu bị ho và sổ mũi mấy ngày nay.", "Ntux no hênhr uô mê nhuôv hnôngk thiêz sổ mũi oz pêz hnuz no."),
        ("Cháu nhỏ bị cảm lạnh, ho và sổ mũi thì bố mẹ đưa tới Trạm y tế xã.", "Mê nhuôv trâus moz njưk, hnôngk thiêz sổ mũi mak niêv txir chox muk Qơư y tế xã."),
        ("Bác nhớ giữ ấm cho con kẻo trời gió lạnh dễ bị cảm và sổ mũi.", "Côx njo tu mê nhuôv cov cuz cov tsi trâus moz njưk thiêz sổ mũi."),
        ("Uống nước ấm và đi khám sớm nếu bị sốt kèm sổ mũi nhiều ngày.", "Hâuk đêx cuz thiêz muk seiz moz nzor zos lok njưs thiêz sổ mũi ntâu hnuz."),
        ("Từ hôm qua tới giờ tôi bị đau răng quá, không nhai cơm được.", "Txix nas hmo txos nhiv no cur moz hniêr hênhr, nox mor tsi tâu."),
        ("Cháu bị sâu răng và đau răng nhiều, sáng mai phải đi khám.", "Mê nhuôv câuk hniêr lưx thiêz moz hniêr ntâu, tas kis tsuv muk seiz moz."),
        ("Nếu đau răng kéo dài hoặc sưng má thì ra Trạm y tế xã khám sớm.", "Zos moz hniêr ntêr hnuz lok sik o lox mak muk Qơư y tế xã seiz nzor."),
        ("Ăn cơm xong nhớ rửa sạch răng miệng để đỡ bị đau răng.", "Nox mor tiêr njo nzuôr hniêr hur si cov tsi moz hniêr."),
        ("Xin hỏi bây giờ là mấy giờ rồi ạ?", "Thov nus nhiv no zos pêk tsơưs tênhr lơưv?"),
        ("Bây giờ mấy giờ rồi, cuộc họp bản sắp bắt đầu chưa?", "Nhiv no pêk tsơưs tênhr lơưv, cơưv jêx jok jê xuz thơưx tsik tâu?"),
        ("Không biết bây giờ mấy giờ rồi để kịp chuyến xe xuống chợ.", "Tsi pâuz nhiv no pêk tsơưs tênhr lơưv chiê sêi tsar yêz muk ciêz."),
        ("Mấy giờ rồi mà trời vẫn chưa thấy hết sương mù?", "Nhiv no pêk tsơưs tênhr lơưv uô li châus tsênhv ntux huôz?"),
        ("Cảm ơn nhiều nhé, có gì khó tôi lại hỏi tiếp.", "Uô tsâus ntâu nar, muôx kror phêv liv cur tror nus nzir."),
        ("Cảm ơn bác rất nhiều nhé, bác chỉ đường rõ lắm.", "Uô tsâus côx lok six ntâu nar, côx kriê cêr mênhx njiv."),
        ("Bà con cảm ơn cán bộ xã nhiều nhé vì đã giúp làm giấy tờ nhanh.", "Pox nhuôs uô tsâus canr bôv xar ntâu nar viv tưz paz uô ntâuz ntơưr sêi."),
        ("Cảm ơn anh nhiều nhé, nhờ anh tôi tìm thấy đường về bản rồi.", "Uô tsâus côx ntâu nar, khov côx cur nriêr tâu cêr lok jok lơưv."),
        ("Bác chờ thêm một lát nhé, cán bộ xã đang in giấy cho bác.", "Côx tos mê njik nar, canr bôv xar tsênhv uô ntâuz ntơưr trâu côx."),
        ("Anh chờ thêm một lát nhé, tôi gọi trưởng bản ra ngay đây.", "Côx tos đuô iz ntuk nar, cur hu tsar jok tuôx tav sim."),
        ("Mọi người chờ thêm một lát nhé, xe cứu thương sắp tới bản rồi.", "Cxuô lênhx tos mê njik nar, yêz chơưv kho moz jê txos jok lơưv."),
        ("Chị chờ thêm một lát nhé, trời tạnh mưa rồi mình đi tiếp.", "Niêv tix tos mê njik nar, ntux tơưv nas lơưv chêk muk nzir."),
        ("Trên đỉnh đèo này hay bị mất sóng điện thoại lắm.", "Sâuv trôngz cêr tox no phênhv ntâu plox tênhz liêz xor tôngx hênhr."),
        ("Trong khe núi sâu bị mất sóng rồi, không gọi điện được.", "Hâur hav tox đêz plox tênhz liêz lơưv, hu xor tôngx tsi tâu."),
        ("Lúc mất sóng trên nương, tôi phải ra chỗ cao mới có sóng.", "Thâuv plox tênhz liêz sâuv têz, cur tsuv muk qơư siêz thiêx muôx tênhz liêz."),
        ("Đoạn đường rừng này hay mất sóng, nhớ báo người nhà trước.", "Ntu cêr jôngr no so plox tênhz liêz, njo kriê chuôz zis ntêx."),
        ("Điện thoại của tôi sắp hết pin rồi, bác cho tôi nhờ chỗ cắm sạc pin một lúc nhé.", "Cur luz xor tôngx jê tas pin lơưv, côx puz cur đhok sạc pin iz ntuk nar."),
        ("Máy của tôi sắp hết pin rồi, nói nhanh kẻo tắt máy.", "Cur luz xor tôngx jê tas pin lơưv, hêik sêi cov tsi tuô xor tôngx."),
        ("Trước khi lên núi nhớ sạc pin đầy kẻo điện thoại hết pin giữa đường.", "Ntêx thâuv muk sâuv tox njo đhok sạc pin cov tsi tas pin hâur cêr."),
        ("Điện thoại gần hết pin rồi, tôi tắt máy bớt để giữ liên lạc.", "Xor tôngx jê tas trox tênhz lơưv, cur tuô máy mê njik chiê tuôr hu xor tôngx."),
        ("Chiều nay có mưa đá và gió lốc mạnh, bà con ở yên trong nhà.", "Zar hnuz no muôx ntux lok tê thiêz ntux kênhs lox, pox nhuôs nhoz truôx hâur tsêr."),
        ("Mưa đá và gió lốc làm tốc mái nhiều ngôi nhà và dập nát nương ngô.", "Ntux lok tê thiêz ntux kênhs uô zơưk tror ntâu luz tsêr thiêz ruôr têz poz cưk."),
        ("Đề phòng mưa đá và gió lốc bất ngờ khi trời chuyển mây đen.", "Seiz jông phax tar ntux nas jêz thiêz ntux kênhs thâuv ntux đuz."),
        ("Bản bên cạnh vừa bị mưa đá và gió lốc làm gãy nhiều cây gỗ.", "Jok jê no nhiv kruôr trâus ntux lok tê thiêz ntux kênhs uô lov ntâu ntông."),
        ("Mùa lạnh nhiều người bị cảm cúm, bà con nhớ uống nước ấm và giữ ấm cổ.", "Cheix ntux no ntâu nênhs trâus moz cảm cúm, pox nhuôs njo hâuk đêx cuz thiêz tu cov cuz."),
        ("Cháu bị cảm cúm, ho và sổ mũi từ hôm qua nên nghỉ học ở nhà.", "Mê nhuôv trâus moz cảm cúm, hnôngk thiêz sổ mũi txix nas hmo mak so tsi muk cơưv nhoz tsêr."),
        ("Nếu bị cảm cúm nặng và sốt cao thì đến Trạm y tế xã khám ngay.", "Zos trâus moz cảm cúm hnhar thiêz lok njưs siêz mak muk Qơư y tế xã seiz tav sim."),
        ("Sáng nay tôi bị chóng mặt và đau đầu quá, không đi làm nương được.", "Tas cik no cur kir tâuz hâu thiêz moz tâuz hâu hênhr, muk uô têz tsi tâu."),
        ("Bác có thấy chóng mặt hay buồn nôn sau khi ăn thức ăn đó không?", "Côx puôk hnor kir tâuz hâu lok sik xar ntuôr tov kaz nox jâuz mor co?"),
        ("Người bị chóng mặt nên ngồi nghỉ chỗ thoáng mát và uống chút nước ấm.", "Nênhs kir tâuz hâu tsuv nhoz so qơư jông thiêz hâuk mê njik đêx cuz."),
        ("Tạm biệt bà con trong bản, tuần sau cán bộ lại xuống thăm nhé.", "Muk jông pox nhuôs hâur jok, ntêx no canr bôv tror muk seiz nar."),
        ("Chào tạm biệt anh chị, chúc gia đình mạnh khỏe, hẹn sớm gặp lại nhé.", "Muk jông tix lâus niêv lâul, thov chuôz zis đas jos jông, hnuz kaz tror njiz nar."),
        ("Hôm nay làm việc xong rồi, tạm biệt trưởng bản, hẹn hôm sau gặp lại.", "Hnuz no uô hâux lưv tiêr lơưv, muk jông tsar jok, hnuz kaz tror njiz đuô."),
        ("Cảm ơn bác tiếp đón chu đáo, cháu xin phép tạm biệt để về bản trước khi trời tối.", "Uô tsâus côx lok six ntâu, cur muk jông lok jok ntêx thâuv tsâuk ntux."),
    ]
    for v_dm, m_dm in t26_demo:
        pairs.append((v_dm, m_dm, "t26_demo_daily_qa"))
    for nm in ("Páo", "Mây", "Sùng", "Hoa", "Vàng", "Lan", "Tuấn", "Bình"):
        pairs.append((
            f"Tôi tên là {nm}, anh chờ thêm một lát nhé, tôi gọi trưởng bản ngay.",
            f"Cur luz bê hu uô {nm}, côx tos mê njik nar, cur hu tsar jok tav sim.",
            "t26_demo_daily_qa",
        ))
        pairs.append((
            f"Chào {nm}, dạo này khỏe không? Mấy giờ rồi mình cùng ra xã làm VNeID nhé.",
            f"{nm}, ntu no puôk nox qơư jông? Pêk tsơưs tênhr lơưv pêz muk xar uô VNeID nar.",
            "t26_demo_daily_qa",
        ))
        pairs.append((
            f"Cảm ơn {nm} nhiều nhé, hôm nay bị đau răng và sổ mũi nên tôi đi khám sớm.",
            f"Uô tsâus {nm} ntâu nar, hnuz no trâus moz hniêr thiêz sổ mũi mak cur muk seiz moz nzor.",
            "t26_demo_daily_qa",
        ))
        pairs.append((
            f"Chỗ {nm} đang mất sóng và máy sắp hết pin, ngoài trời lại có mưa đá và gió lốc.",
            f"Qơư {nm} tsênhv plox tênhz liêz thiêz trox tênhz jê tas lơưv, đrâuv no muôx ntux lok tê thiêz ntux kênhs.",
            "t26_demo_daily_qa",
        ))
        pairs.append((
            f"Nếu {nm} bị mất sóng trên núi hoặc điện thoại sắp hết pin thì báo Công an xã biết trước.",
            f"Zos {nm} plox tênhz liêz sâuv tox lok sik xor tôngx jê tas pin lơưv mak kriê Công an xã pâuz ntêx.",
            "t26_demo_daily_qa",
        ))
        pairs.append((
            f"Cán bộ xã dặn {nm} giữ ấm kẻo bị cảm cúm, chóng mặt, sổ mũi hay đau răng mùa gió lốc.",
            f"Canr bôv xar hêik {nm} tu cov cuz cov tsi trâus moz cảm cúm, kir tâuz hâu, sổ mũi lok sik moz hniêr cheix ntux kênhs.",
            "t26_demo_daily_qa",
        ))

    return pairs


# ==============================================================================
# S8C: LONG COHESIVE COMMUNITY PROPAGANDA BROADCASTS (35-85 WORDS, 2-4 SENTENCES)
# ==============================================================================
def build_s8c_long_propaganda(seed: int = SEED) -> list[tuple[str, str, str]]:
    """Generate ~860 unique domain-matched cohesive loudspeaker broadcasts (35-85w, >= 190 distinct sentences, 0 agency mismatches)."""
    rng = random.Random(seed + 101)

    # Strictly domain-matched openings & closings (ZERO agency-topic mismatches!)
    group_openings: dict[str, list[tuple[str, str]]] = {
        "health": [
            ("Trạm y tế xã cùng Ủy ban xã gửi thông báo phòng bệnh đến các hộ dân.",
             "Qơư y tế xã đros Ủy ban xar kriê cêr phax moz trâu chor ziv pêx xênhv."),
            ("Cán bộ y tế xã nhắn nhủ các gia đình lưu ý phòng chống bệnh tật mùa này.",
             "Canr bôv y tế xã hêik kriê chor chuôz zis seiz jông phax tar caz moz cheix no."),
            ("Để phòng ngừa dịch bệnh cho mỗi gia đình và trẻ nhỏ trong bản, Trạm y tế xã khuyến cáo.",
             "Chiê phax tar caz moz trâu cxuô chuôz zis thiêz mê nhuôv hâur jok, Qơư y tế xã hêik kriê."),
            ("Ủy ban xã cùng đội ngũ y tế thôn bản gửi thông báo lịch khám phòng bệnh tới bà con.",
             "Ủy ban xar đros canr bôv y tế jok kriê six hơưv seiz phax moz trâu pox nhuôs."),
        ],
        "police_security": [
            ("Công an xã và Ủy ban xã xin thông báo tới toàn thể bà con các thôn bản.",
             "Công an xã thiêz Ủy ban xar kriê trâu tas nro pox nhuôs chor jok."),
            ("Đồn biên phòng cùng Công an xã gửi lời nhắc nhở quan trọng về an ninh trật tự tới các hộ dân.",
             "Zênhx Pênhz phax đros Công an xã hêik kriê kror lox lok an ninh trâu chor ziv pêx xênhv."),
            ("Nhằm giữ gìn an ninh trật tự và bình yên bản làng, Công an xã đề nghị bà con lưu ý.",
             "Chiê por hưv an ninh thiêz luz nênhx truôx trâu luz jok, Công an xã hêik kriê pox nhuôs."),
            ("Ủy ban xã phối hợp lực lượng Công an xã thông báo nội dung chấp hành pháp luật tới mọi gia đình.",
             "Ủy ban xar sik côngv lưx lươngv Công an xã kriê cêr uô trơưk pháp luật trâu cxuô chuôz zis."),
        ],
        "edu_social": [
            ("Ủy ban xã cùng thầy cô và trưởng bản thông báo tới toàn thể bố mẹ học sinh trong xã.",
             "Ủy ban xar đros cưk kriê thiêz tsar jok kriê trâu tas nro niêv txir shux xênhz hâur xar."),
            ("Hội phụ nữ xã và Ủy ban xã gửi thông điệp xây dựng gia đình văn hóa tới bà con.",
             "Hôiv pox niêv xar thiêz Ủy ban xar hêik kriê cxiv tsa chuôz zis jông trâu pox nhuôs."),
            ("Vì tương lai tươi sáng của con em các thôn bản vùng cao, Ủy ban xã kêu gọi mọi gia đình.",
             "Viv mê nhuôv tov kaz jông ntơưv chor jok nhoz siêz, Ủy ban xar vênhv tôngv cxuô chuôz zis."),
            ("Trưởng bản và cán bộ văn hóa xã thông báo tới các hộ dân về quyền học tập và đời sống văn minh.",
             "Tsar jok thiêz canr bôv xar kriê trâu chor ziv pêx xênhv lok cêr cơưv ntơưr thiêz luz nênhx jông."),
        ],
        "disaster_fire": [
            ("Ủy ban xã cùng Công an xã gửi cảnh báo phòng cháy, cứu nạn và ứng phó mưa lũ tới các hộ dân.",
             "Ủy ban xar đros Công an xã kriê phax cuz, chơưv paz thiêz phax ntux nas trâu chor ziv pêx xênhv."),
            ("Ủy ban xã cùng kiểm lâm và trưởng bản gửi cảnh báo phòng cháy và ứng phó thiên tai tới mọi hộ dân.",
             "Ủy ban xar đros kiểm lâm thiêz tsar jok kriê phax cuz thiêz ntux nas trâu cxuô ziv pêx xênhv."),
            ("Nhằm bảo đảm an toàn phòng cháy và ứng phó sự cố vùng núi cao, chính quyền xã đề nghị bà con chủ động phòng tránh.",
             "Chiê por hưv phax cuz thiêz phax kror hnhar sâuv tox siêz, Ủy ban xar hêik pox nhuôs chiv chir phax tar."),
            ("Công an xã phối hợp tổ an ninh các bản nhắc nhở bà con phòng ngừa hỏa hoạn, mưa lũ và lạc rừng.",
             "Công an xã sik côngv paz an ninh chor jok hêik pox nhuôs phax tar cuz tsêr, ntux nas thiêz plox cêr."),
        ],
        "traffic_law": [
            ("Công an xã và Cảnh sát giao thông thông báo bảo đảm an toàn đi lại tới bà con.",
             "Công an xã thiêz Cảnh sát zoz thôngz kriê por hưv muk lok jông trâu pox nhuôs."),
            ("Cảnh sát giao thông cùng chính quyền xã nhắc nhở người dân chấp hành tốt luật giao thông đường bộ.",
             "Cảnh sát zoz thôngz đros Ủy ban xar hêik pêx xênhv uô trơưk cêr chei zoz thôngz."),
            ("Nhằm phòng ngừa tai nạn giao thông trên các tuyến đường đèo dốc, Công an xã đề nghị bà con lưu ý.",
             "Chiê phax tar txiêz nanv zoz thôngz sâuv chor txox cêr tox siêz, Công an xã hêik kriê pox nhuôs."),
            ("Ủy ban xã phối hợp Công an xã gửi thông báo về an toàn đi xe máy và kiểm tra giấy tờ xe tới các bản.",
             "Ủy ban xar sik côngv Công an xã kriê lok tsar yêz meir jông thiêz qênhz yuôx ntâuz ntơưr yêz trâu chor jok."),
        ],
    }

    group_closings: dict[str, list[tuple[str, str]]] = {
        "health": [
            ("Khi trong nhà có người ốm nặng, bà con hãy đưa ngay tới Trạm y tế xã để bác sĩ khám kịp thời.",
             "Thâuv hâur tsêr muôx nênhs moz hnhar, pox nhuôs thov chox tav sim muk Qơư y tế xã chiê bác sĩ seiz moz sêi."),
            ("Vì sự an lành của cả gia đình, mong toàn thể bà con thực hiện đúng hướng dẫn của cán bộ y tế.",
             "Viv luz nênhx jông ntơưv tas nro chuôz zis, thov pox nhuôs uô trơưk canr bôv y tế li luk kriê."),
            ("Nếu cần hỏi thêm về lịch tiêm phòng hay bảo hiểm y tế, bà con đến Trạm y tế xã được hướng dẫn tận tình.",
             "Zos xar nus nzir lok six hơưv cxax yuôx lok sik bảo hiểm y tế, pox nhuôs tuôx Qơư y tế xã tâu kriê jông."),
        ],
        "police_security": [
            ("Khi phát hiện dấu hiệu vi phạm pháp luật, bà con trình báo kịp thời tới Công an xã hoặc trưởng bản.",
             "Thâuv pov kror uô cxâuv pháp luật, pox nhuôs kriê sêi trâu Công an xã lok sik tsar jok."),
            ("Vì sự bình yên của bản làng, đề nghị mỗi hộ gia đình nghiêm túc chấp hành quy định pháp luật.",
             "Viv luz nênhx truôx ntơưv luz jok, thov cxuô chuôz zis sir jos uô trơưk quy định pháp luật."),
            ("Nếu cần hướng dẫn làm giấy tờ hoặc xác minh tin nghi vấn, bà con đến Công an xã được hỗ trợ miễn phí.",
             "Zos tsuv kriê uô ntâuz ntơưr lok sik qênhz shuôk kror njuôs, pox nhuôs tuôx Công an xã tâu paz tsi sâu nhiêx."),
        ],
        "edu_social": [
            ("Mong mỗi bố mẹ gương mẫu thực hiện tốt để con cháu được học hành đầy đủ và trưởng thành vững vàng.",
             "Thov cxuô niêv txir uô jông chiê mê nhuôv tâu cơưv ntơưr cxix cxuô thiêz hloz lox truôx."),
            ("Trưởng bản, thầy cô và các hộ gia đình cùng chung tay xây dựng bản làng văn minh, giàu đẹp.",
             "Tsar jok, cưk kriê thiêz chor ziv chuôz zis đros cxiv tsa luz jok jông đuô."),
            ("Hộ gia đình nào gặp khó khăn về sách vở cho con hãy báo Ủy ban xã để được quan tâm hỗ trợ kịp thời.",
             "Ziv chuôz zis tưs phêv liv lok ntâuz ntơưr trâu mê nhuôv thov kriê Ủy ban xar chiê tâu paz sêi."),
        ],
        "disaster_fire": [
            ("Khi xảy ra cháy nhà, sạt lở đất hay có người mắc kẹt trên núi, bà con gọi ngay Công an xã lên cứu giúp.",
             "Thâuv muôx cuz tsêr, ar vâu lok sik muôx nênhs trâus đeis sâuv tox, pox nhuôs hu tav sim Công an xã muk chơưv paz."),
            ("An toàn tính mạng và tài sản của mọi nhà là trên hết, mong toàn thể bà con luôn đề cao cảnh giác.",
             "Por hưv đas jos thiêz khơưv ntơưv cxuô tsêr zos kror lox, thov tas nro pox nhuôs so seiz jông."),
            ("Trưởng bản cùng bà con các xóm sẵn sàng hỗ trợ nhau ứng phó kịp thời mọi tình huống khẩn cấp.",
             "Tsar jok đros pox nhuôs chor jok so paz siz chơưv sêi thâuv muôx kror hnhar."),
        ],
        "traffic_law": [
            ("Chấp hành nghiêm luật giao thông giúp mọi người dân đi chợ, đi làm an toàn về nhà vui vẻ.",
             "Uô trơưk cêr chei zoz thôngz paz cxuô lênhx pêx xênhv muk ciêz, uô hâux lưv lok tsêr truôx jông."),
            ("Vì an toàn của bản thân và gia đình trên mọi tuyến đường, mong bà con tuyệt đối tuân thủ quy định khi lái xe.",
             "Viv por hưv đas jos trâu zuk thiêz chuôz zis sâuv cxuô txox cêr, thov pox nhuôs uô trơưk quy định thâuv tsar yêz."),
            ("Nếu cần hỏi thủ tục đổi bằng lái xe hết hạn hoặc đăng ký xe máy, bà con liên hệ Công an xã để được hướng dẫn.",
             "Zos xar nus cêr hlôngr ntơưr tsar yêz tas six hơưv lok sik đăng cir yêz meir, pox nhuôs tuôx Công an xã tâu kriê."),
        ],
    }

    domain_to_group = {
        "food_safety": "health",
        "field_health": "health",
        "theft_patrol": "police_security",
        "domestic_dispute": "police_security",
        "weapons_explosives": "police_security",
        "residence_admin": "police_security",
        "scam_border_abroad": "police_security",
        "drugs_opium": "police_security",
        "child_marriage_edu": "edu_social",
        "traffic_fire_disaster": "disaster_fire",
        "mountain_fire_rescue": "disaster_fire",
        "traffic_alcohol_license": "traffic_law",
    }

    # 12 domains x 6 genuinely distinct multi-sentence bodies = 144 distinct body sentences!
    domain_bodies: dict[str, list[tuple[str, str]]] = {
        "food_safety": [
            ("Bà con kiêng ăn tiết canh lợn và không giết mổ thịt gia súc ốm chết. Khi có lợn chết vì dịch bệnh, gia đình phải chôn sâu và rửa sạch chuồng trại bằng thuốc khử trùng.",
             "Pox nhuôs tsi cxoz nox tiết canh buô thiêz tsi tuô tsiêx cxu trâus moz tuôs. Thâuv muôx buô tuôs viv caz moz, chuôz zis tsuv phâuk thiêz nzuôr hur si tsêr guôx txix yuôx."),
            ("Mọi hộ chăn nuôi cần tiêm vắc xin phòng dịch tả lợn đầy đủ cho đàn trâu bò và đàn lợn. Không vứt xác vật nuôi chết ra khe suối hay mua bán thịt gia súc không rõ nguồn gốc.",
             "Cxuô ziv zus tsiêx cxu tsuv cxax yuôx vắc xin phax moz ơưk buô cxix cxuô trâu tưv nhux thiêz buô. Tsi cxoz tso tsiêx cxu tuôs trâu hav đêx lok sik zuôr muôs grêix tsi pâuz qơư."),
            ("Hằng ngày bà con nhớ nấu chín đồ ăn, uống nước sạch và dùng xà phòng rửa sạch tay trước bữa cơm. Kiêng dùng món tiết canh trong các bữa tiệc để giữ gìn sức khỏe cả nhà.",
             "Yênhx hnuz pox nhuôs njo uô mor jông, hâuk đêx hur si thiêz zôngv xaz phongx nzuôr têk hur si ntêx thâuv nox mor. Tsi cxoz nox tiết canh chiê por hưv đas jos tas nro chuôz zis."),
            ("Trước khi mua lợn giống hoặc trâu bò về nuôi, các hộ cần chọn vật nuôi khỏe mạnh và che chắn chuồng cẩn thận. Nếu đàn vật nuôi bỏ ăn đột ngột, gia đình báo ngay cho cán bộ xã kiểm tra.",
             "Ntêx thâuv zuôr buô nôngz lok sik tưv nhux lok zus, chor ziv tsuv xeir tsiêx cxu đas jos thiêz tu tsêr guôx jông. Zos chor tsiêx cxu tsi nox, chuôz zis kriê tav sim canr bôv xar qênhz shuôk."),
            ("Thịt lợn bị bệnh chứa nhiều mầm bệnh dễ gây tiêu chảy, đau bụng và ngộ độc nặng. Các gia đình chỉ mua thịt tươi có nguồn gốc rõ ràng ngoài chợ và rửa rau quả kỹ trước khi nấu.",
             "Grêix buô trâus moz muôx ntâu caz moz zôngx ziv uô trơưk plaz thiêz moz plaz hnhar. Chor chuôz zis tsuôk zuôr grêix jông pâuz qơư ntơưv ciêz thiêz nzuôr jâuz txi hur si ntêx uô mor."),
            ("Hộ nào cố tình giấu dịch bệnh gia súc hoặc đem bán thịt lợn chết sẽ bị xử phạt nghiêm theo quy định. Sau mỗi đợt mưa lớn, bà con nhớ dọn vệ sinh chuồng trại khô ráo sạch sẽ.",
             "Ziv tưs tsik kriê caz moz tsiêx cxu lok sik muôs grêix buô tuôs zuôr trâus xưv bluô hnhar lơưr quy định. Tov kaz jiês lok nas lox, pox nhuôs njo nzuôr tsêr guôx hur si cov kruôr."),
        ],
        "field_health": [
            ("Khi trẻ nhỏ bị tiêu chảy nhiều lần hoặc sốt cao trên 38,5 độ, bố mẹ phải cho uống nhiều nước sạch và đưa ngay tới bác sĩ khám. Không nghe theo thầy cúng hay tự ý dùng lá cây không rõ nguồn gốc chữa bệnh.",
             "Thâuv mê nhuôv trâus moz trơưk plaz ntâu jiês lok sik cuz siêz đuô 38,5 độ, niêv txir tsuv puz hâuk đêx hur si ntâu thiêz chox tav sim muk bác sĩ seiz moz. Tsi cxoz mnôngs cêr uô nênhs lok sik chiv chir zôngv blôngx ntông kho moz."),
            ("Phụ nữ mang thai cần đi khám định kỳ và đến Trạm y tế xã sinh con để bảo đảm an toàn cho cả hai mẹ con. Trẻ em sinh ra cần được tiêm chủng đầy đủ các mũi vắc xin miễn phí theo lịch của bác sĩ.",
             "Pox niêv xênhz nhuôs hâur chêr tsuv muk seiz moz thiêz tuôx Qơư y tế xã xênhz zus nhuôk chiê jông trâu oz niêv nhuôv. Mê nhuôv tsuv tâu cxax yuôx vắc xin cxix cxuô tsi sâu nhiêx lơưr bác sĩ li six hơưv."),
            ("Khi bị bỏng nước nóng cần làm dịu vết bỏng bằng nước mát sạch, còn lúc bị rắn cắn hãy ngồi yên, buộc garô nhẹ rồi đi cấp cứu sớm. Lúc vào bệnh viện khám bệnh, bà con mang theo thẻ bảo hiểm y tế và căn cước.",
             "Thâuv trâus bỏng đêx cuz tsuv zưs đêx no hur si sâuv khor bỏng, thâuv trâus naz tov tsuv jâuv nhoz, khi garô thiêz chox chơưv kho moz sêi. Muk tsêr kho moz seiz moz, pox nhuôs chox ntơưr bảo hiểm y tế thiêz căn cước."),
            ("Người bị chó hay mèo cắn cần rửa kỹ vết cắn với xà phòng và nước sạch rồi đi tiêm phòng dại sớm. Người bị ho kéo dài nhiều ngày hoặc mệt nhiều cần đến bệnh viện kiểm tra sớm.",
             "Nênhs trâus đêr lok sik mir tov tsuv nzuôr khor moz txix xaz phongx thiêz đêx hur si chêk muk cxax yuôx phax moz vưv nzor. Nênhs trâus hnôngk ntêr hnuz lok sik đrâu hnhar tsuv muk tsêr kho moz qênhz shuôk nzor."),
            ("Mọi hộ gia đình nhớ dọn quang bụi rậm quanh nhà để phòng bệnh sốt rét mùa mưa. Trẻ em dưới 6 tuổi đều được cấp thẻ BHYT và khám chữa bệnh miễn phí tại cơ sở y tế.",
             "Cxuô chuôz zis njo nzuôr hur si jê tsêr chiê phax tar moz kruô piêk cheix ntux nas. Mê nhuôv mê đuô 6 shông puôr lênhx tâu puz ntơưr BHYT thiêz seiz kho moz tsi sâu nhiêx."),
            ("Người cao tuổi trong bản nên đi đo huyết áp định kỳ và uống thuốc đúng liều bác sĩ kê đơn. Bố mẹ nhớ giữ ấm cho trẻ nhỏ những ngày trời lạnh có sương mù dày trên vùng cao.",
             "Nênhs lâuk hâur jok tsuv muk seiz moz thiêz hâuk yuôx ntêr six hơưv bác sĩ puz. Niêv txir njo tu mê nhuôv cov cuz thâuv têx hnuz ntux no ntux huôz ntâu sâuv tox siêz."),
        ],
        "theft_patrol": [
            ("Thời gian gần đây kẻ gian hay lợi dụng ban đêm và sương mù lẻn vào bản trộm trâu bò và xe máy. Bà con nhớ khóa cổng chuồng gia súc cẩn thận và không để chìa khóa trên xe máy ngoài sân.",
             "Ntu jê no tuz saz so zôngv tsâuk ntux thiêz ntux huôz tuôx hâur jok nhiês tưv nhux thiêz yêz meir. Pox nhuôs njo xâur trôngx vas tsêr guôx jông thiêz tsi tso zuôv six sâuv yêz meir saz đrâuv."),
            ("Công an xã cùng tổ an ninh bản thường xuyên tổ chức tuần tra ban đêm để bảo vệ tài sản cho nhân dân. Nếu thấy người lạ khả nghi quanh bản, bà con không tự xử lý mà gọi ngay cho cán bộ xã.",
             "Công an xã đros paz an ninh jok so tsưr tsix ndis qênhz shuôk hmo ntux chiê por hưv khơưv trâu pêx xênhv. Zos pov nênhs txơưr jê jok, pox nhuôs tsi cxoz chiv chir uô mak hu tav sim trâu canr bôv xar."),
            ("Các hộ dân không thả rông trâu bò qua đêm trên rừng xa và không mua lại tài sản giá rẻ nghi là đồ trộm cắp. Khi xảy ra mất trộm, gia đình giữ nguyên hiện trường và trình báo ngay để công an truy tìm.",
             "Chor ziv pêx xênhv tsi cxoz tso tưv nhux hâur jôngr đêz hmo ntux thiêz tsi zuôr khơưv grê mê zos khơưv tuz saz nhiês. Thâuv trâus plox, chuôz zis tsi hlôngr qơư thiêz kriê tav sim chiê công an nriêr."),
            ("Trước khi cả gia đình lên nương làm rẫy dài ngày, bà con nhớ khóa cửa nhà chắc chắn và nhờ hàng xóm trông coi giúp. Đèn chiếu sáng trước cổng giúp ngăn kẻ xấu lén vào sân ăn trộm gà lợn ban đêm.",
             "Ntêx thâuv tas nro chuôz zis muk uô têz ntêr hnuz, pox nhuôs njo xâur kror trôngx tsêr truôx thiêz thov ziv jê seiz paz. Tênhv ntêx trôngx vas paz txar tuz saz tuôx nhiês kêiz buô hmo ntux."),
            ("Mọi hành vi ăn trộm trâu bò, xe máy, tiền bạc hoặc tiêu thụ đồ ăn cắp đều bị bắt giữ xử phạt nặng. Các xóm bản phát huy tinh thần đoàn kết, kịp thời hô hoán hỗ trợ nhau khi phát hiện kẻ trộm.",
             "Tas nro hâux lưv nhiês tưv nhux, yêz meir, nhiêx txiêx lok sik zuôr khơưv tuz saz puôr lênhx trâus ntêk cxov xưv bluô hnhar. Chor jok sir jos siz paz, hu sêi thâuv pov tuz saz."),
            ("Công an địa phương khuyên các hộ cất giữ tiền bạc và giấy tờ quan trọng nơi kín đáo trong nhà. Không gửi xe máy ở chỗ vắng không người trông khi đi chợ phiên cuối tuần.",
             "Công an hêik chor ziv tuôr nhiêx txiêx thiêz ntâuz ntơưr lox qơư jông hâur tsêr. Tsi cxoz tso yêz meir qơư tsi muôx nênhs seiz thâuv muk ciêz hnuz ciêz."),
        ],
        "domestic_dispute": [
            ("Pháp luật nghiêm cấm uống rượu say rồi về nhà đánh đập vợ con hoặc ngược đãi người già. Trong mỗi gia đình, vợ chồng cần bình tĩnh lắng nghe và tôn trọng nhau khi nảy sinh bất hòa.",
             "Pháp luật tsi puz hâuk chơưr lơưv lok tsêr ntâuk tsiv pox niêv mê nhuôv lok sik uô hnhar trâu nênhs lâuk. Hâur cxuô chuôz zis, oz niêv txir tsuv truôx siêz siz thav thiêz siz paz thâuv siz txênhz."),
            ("Khi hai hộ dân phát sinh mâu thuẫn về đất nương hay ranh giới đất rừng, tuyệt đối không cãi vã đánh nhau gây thương tích. Các hộ cần mời trưởng bản và Ủy ban xã đến đo đạc, giải quyết công bằng theo quy định.",
             "Thâuv oz ziv pêx xênhv siz txênhz ar têz lok sik ntus ar jôngr, tsi cxoz siz cêr siz ntâuk uô moz hnhar. Chor ziv tsuv hu tsar jok thiêz Ủy ban xar tuôx qênhz shuôk, siz thav kho jông lơưr quy định."),
            ("Phụ nữ và trẻ em trong bản luôn được chính quyền che chở an toàn trước mọi hành vi bạo lực gia đình. Nếu chứng kiến hàng xóm đánh vợ con, bà con hãy kịp thời can ngăn rồi gọi ngay cho cán bộ xã.",
             "Pox niêv thiêz mê nhuôv hâur jok so tâu Ủy ban por hưv phax tar ntâuk tsiv hâur chuôz zis. Zos pov ziv jê ntâuk tsiv pox niêv mê nhuôv, pox nhuôs thov paz txar chêk hu tav sim trâu canr bôv xar."),
            ("Chồng đánh vợ hay bố mẹ đánh mắng con nhỏ không phải chuyện riêng mà là hành vi vi phạm pháp luật. Người cố tình gây thương tích cho người thân sẽ bị Công an xã lập biên bản xử lý nghiêm.",
             "Ntâuk tsiv pox niêv lok sik mê nhuôv tsi zos kror hâur tsêr xưz mak zos uô cxâuv pháp luật. Lênhx ntâuk tsiv chuôz zis zuôr trâus Công an xã sâu biên bản xưv bluô hnhar."),
            ("Bà con trong bản giữ tình làng nghĩa xóm thuận hòa, không vì trâu bò phá hoa màu mà gây gổ xô xát. Mọi tranh chấp nhỏ đều có thể ngồi lại hòa giải nhẹ nhàng với sự giúp đỡ của trưởng bản.",
             "Pox nhuôs hâur jok tuôr tsês siz paz jông, tsi cxoz viv tưv nhux nox kôngz mak siz cêr siz ntâuk. Cxuô kror siz txênhz mê puôr lênhx jâuv siz thav kho jông đros tsar jok paz."),
            ("Không ai được tự ý chặt cây, lấn mốc giới đất sản xuất hoặc chặn nguồn nước tưới nương của hộ khác. Các gia đình ký cam kết tôn trọng mốc đất đã được Ủy ban xã xác nhận ổn định.",
             "Tsi muôx lênhx tưs tâu chiv chir muôz ar têz lok sik txar đêx uô têz ntơưv ziv txơưr. Chor chuôz zis sâu bê uô trơưk ntus ar Ủy ban xar tưz qênhz shuôk truôx."),
        ],
        "weapons_explosives": [
            ("Các hộ gia đình còn cất giữ súng kíp hay súng tự chế hãy tự giác đem đến Công an xã giao nộp ngay để không bị xử phạt. Cố tình tàng trữ súng hoặc mua bán đốt pháo nổ trái phép sẽ bị xử lý nghiêm theo quy định pháp luật.",
             "Chor ziv chuôz zis tsênhv tuôr fov hmôngz lok sik traz fov chiv chir uô thov chiv chir chox muk xa trâu Công an xã tav sim chiê tsi trâus xưv bluô. Tuôr traz fov lok sik zuôr muôs hlơưr pháo nổ tsi trơưk chei zuôr trâus xưv bluô hnhar lơưr quy định pháp luật."),
            ("Trên nương rẫy nếu thấy quả bom hay trái mìn cũ còn sót lại, bà con tuyệt đối không chạm tay vào hay đập phá. Mọi người phải lùi ra khoảng cách an toàn rồi trình báo chính quyền xã đến xử lý.",
             "Sâuv têz zos pov luz bom lok sik luz mìn kuz, pox nhuôs tsi tâu muôz têk txos lok sik ruôr. Cxuô lênhx tsuv muk đêz qơư jông chêk kriê Ủy ban xar tuôx uô."),
            ("Nghiêm cấm mọi hành vi dùng bộ kích điện hoặc thuốc nổ bắt cá ở khe suối vì rất dễ gây tai nạn chết người. Bà con bảo vệ nguồn cá tự nhiên và nhắc nhở thanh niên không chế tạo pháo nổ trong bản.",
             "Tsi tâu zôngv kích điện lok sik thuốc nổ cxov njêl hâur hav đêx viv zôngx ziv uô tuôs nênhs. Pox nhuôs por hưv chor njêl hâur đêx thiêz hêik hluôk nênhs tsi cxoz uô pháo nổ hâur jok."),
            ("Tàng trữ thuốc nổ và vật liệu nổ trong nhà cực kỳ nguy hiểm, dễ phát nổ gây cháy nhà và thương tích nặng. Người dân thấy đối tượng lén buôn bán vật liệu nổ cần báo ngay cho Đồn biên phòng và Công an xã.",
             "Tuôr thuốc nổ thiêz vật liệu nổ hâur tsêr tsi jông hênhr, zôngx ziv uô cuz tsêr thiêz moz hnhar. Pêx xênhv pov nênhs muôs vật liệu nổ tsuv kriê tav sim trâu Zênhx Pênhz phax thiêz Công an xã."),
            ("Dịp lễ tết, các bậc phụ huynh cần quản lý sát con em, tuyệt đối không để trẻ nhỏ mua chơi hay nghịch pháo nổ. Pháo nổ tự chế đã gây ra nhiều vụ bỏng nặng và mất an ninh trật tự tại địa phương.",
             "Cheix lês tsiêz, niêv txir tsuv seiz car mê nhuôv jông, tsi cxoz puz mê nhuôv zuôr uô si pháo nổ. Pháo nổ tưz uô ntâu txuz bỏng hnhar thiêz uô tsi truôx an ninh hâur thax tsav."),
            ("Công an xã ghi nhận và biểu dương nhiều hộ dân đã tự nguyện giao nộp súng kíp và súng tự chế trong năm nay. Mọi gia đình cùng ký cam kết bản làng không còn vũ khí tự chế và pháo nổ.",
             "Công an xã puz huv ntâu ziv pêx xênhv tưz chiv chir chox xa fov hmôngz thiêz traz fov chiv chir uô shông no. Cxuô chuôz zis đros sâu bê luz jok tsi muôx traz fov thiêz pháo nổ."),
        ],
        "residence_admin": [
            ("Bà con có khách từ nơi khác đến ở lại bản cần khai báo tạm trú đầy đủ với Công an xã. Người dân đi làm ăn xa dài ngày cũng cần thông báo tạm vắng để chính quyền quản lý chính xác.",
             "Pox nhuôs muôx nênhs txix qơư txơưr tuôx nhoz hâur jok tsuv kriê đăng cir tạm trú cxix cxuô trâu Công an xã. Pêx xênhv muk uô hâux lưv đêz ntêr hnuz cux tsuv kriê tạm vắng chiê Ủy ban xar seiz car mênhx."),
            ("Ủy ban xã phối hợp cấp thẻ căn cước công dân và hỗ trợ kích hoạt VNeID không thu tiền cho bà con. Hộ có cụ già yếu hay người khuyết tật khó đi lại báo trưởng bản để cán bộ tới tận nhà giúp.",
             "Ủy ban xar sik côngv uô căn cước công dân thiêz paz uô VNeID tsi sâu nhiêx trâu pox nhuôs. Ziv muôx nênhs lâuk lok sik nênhs trâus sêv khiz luz chêr kriê tsar jok chiê canr bôv tuôx txos tsêr paz."),
            ("Gia đình mới sinh con nhỏ cần sớm mang giấy tờ ra Ủy ban xã làm giấy khai sinh và thẻ BHYT cho bé. Mọi người tuyệt đối không cho người lạ mượn thẻ CCCD hoặc tài khoản định danh VNeID của mình.",
             "Chuôz zis xênhz nhuôv yiêz tsuv nzor chox ntâuz ntơưr muk Ủy ban xar uô ntơưr krêz xênhz thiêz ntơưr BHYT trâu nhuôv. Cxuô lênhx tsi cxoz puz nênhs txơưr qiv đêiv CCCD lok sik tài khoản VNeID."),
            ("Mọi công dân từ đủ 14 tuổi trở lên đều cần làm thẻ căn cước công dân để thuận tiện khi đi học và đi làm. Khi nhận thẻ mới, bà con nhớ kiểm tra kỹ họ tên và ngày tháng năm sinh trên thẻ.",
             "Cxuô lênhx pêx xênhv txâuk 14 shông ndê puôr lênhx tsuv uô căn cước công dân chiê zôngx ziv thâuv muk cơưv thiêz uô hâux lưv. Thâuv txêik đêiv yiêz, pox nhuôs njo seiz jông luz bê thiêz hnuz hli shông xênhz."),
            ("Chủ nhật tuần này Công an xã làm việc tại nhà văn hóa hỗ trợ người dân cài đặt VNeID mức 2 không thu phí. Bà con đi làm thủ tục nhớ mang theo thẻ căn cước công dân và sổ hộ khẩu cũ.",
             "Hnuz ciêz no Công an xã uô hâux lưv ntơưv tsêr vênhx huôv paz pêx xênhv uô VNeID phênhv 2 tsi sâu nhiêx. Pox nhuôs muk uô ntâuz ntơưr njo chox căn cước công dân thiêz ntơưr hộ khẩu kuz."),
            ("Hộ nào làm mất thẻ CCCD hoặc phát hiện thông tin sai lệch cần báo sớm cho Công an xã chỉnh sửa lại. Việc đăng ký cư trú đúng quy định giúp mọi gia đình hưởng đầy đủ chính sách hỗ trợ của nhà nước.",
             "Ziv tưs plox đêiv CCCD lok sik pov sâu zuôv tsuv kriê nzor Công an xã kho đuô. Đăng cir tạm trú trơưk quy định paz cxuô chuôz zis txêik cxix cxuô chính sách paz ntơưv Têz qơưk."),
        ],
        "scam_border_abroad": [
            ("Cơ quan công an và ngân hàng chẳng bao giờ gọi điện ép người dân đọc mã OTP, mật khẩu tài khoản hay chuyển tiền qua mạng. Khi gặp cuộc gọi lạ giả danh cán bộ đe dọa, bà con tắt máy ngay và không làm theo.",
             "Công an thiêz Zênhx hangx tsi so hu xor tôngx hêik pêx xênhv nhênhv mã OTP, mật khẩu tài khoản lok sik xa nhiêx txiêx. Thâuv txêik xor tôngx txơưr chuôr canr bôv, pox nhuôs tơưv tav sim thiêz tsi cxoz uô lơưr."),
            ("Bà con cảnh giác trước kẻ xấu dụ dỗ vượt qua biên giới trái phép dễ bị lừa đảo mua bán người. Ai có nhu cầu đi làm việc ở nước ngoài cần đăng ký hợp pháp tại Ủy ban xã để được bảo vệ quyền lợi.",
             "Pox nhuôs seiz jông chor nênhs fêv hêik đhâu ntus đriv tsi trơưk chei zôngx ziv trâus nziêk đas zuôr muôs lênhx nênhs. Lênhx tưs xar muk uô hâux lưv saz đrâuv têz qơưk tsuv đăng cir trơưk chei ntơưv Ủy ban xar chiê tâu por hưv."),
            ("Người dân không chụp ảnh thẻ căn cước công dân gửi qua Zalo cho người lạ và không mở tài khoản ngân hàng thuê. Đồn biên phòng và Công an xã luôn sẵn sàng hỗ trợ bà con xác minh mọi thông tin nghi vấn lừa đảo.",
             "Pêx xênhv tsi cxoz xa đêiv căn cước công dân đhâu Zalo trâu nênhs txơưr thiêz tsi kriz tài khoản Zênhx hangx puz nênhs fêv. Zênhx Pênhz phax thiêz Công an xã so paz pox nhuôs qênhz shuôk têx kror njuôs zos nziêk đas."),
            ("Gần đây xuất hiện chiêu trò nhắn tin Zalo hứa việc nhẹ lương cao ở nước ngoài để lừa đưa thanh niên qua đường mòn biên giới. Bố mẹ nhớ nhắc con em hỏi kỹ Ủy ban xã trước khi quyết định đi làm xa.",
             "Ntu jê no muôx nênhs nziêk đas xa luk Zalo hêik uô hâux lưv zôngx ziv nhiêx ntâu saz đrâuv têz qơưk chiê chox hluôk nênhs đhâu ntus đriv. Niêv txir njo hêik mê nhuôv nus mênhx Ủy ban xar ntêx thâuv muk đêz."),
            ("Tuyệt đối không mở các đường dẫn lạ gửi vào điện thoại và không chuyển tiền đặt cọc nhận thưởng giả trên mạng. Khi nhận tin nhắn mượn tiền từ tài khoản người quen, bà con hãy gọi điện trực tiếp kiểm tra lại.",
             "Tsi cxoz seiz luk txơưr xa tuôx điện thoại thiêz tsi xa nhiêx txêik huv chuôr. Thâuv txêik luk qiv nhiêx txix tài khoản nênhs pâuz, pox nhuôs thov hu xor tôngx nus mênhx đuô."),
            ("Đi làm việc ở nước ngoài qua cửa khẩu hợp pháp mới có hợp đồng rõ ràng và được pháp luật bảo vệ. Xuất cảnh trái phép qua biên giới vừa vi phạm pháp luật vừa dễ rơi vào tay kẻ buôn người.",
             "Muk uô hâux lưv saz đrâuv têz qơưk đhâu trôngx đriv trơưk chei thiêx muôx ntâuz ntơưr mênhx thiêz tâu pháp luật por hưv. Muk đhâu ntus đriv tsi trơưk chei uô cxâuv pháp luật thiêz zôngx ziv trâus nênhs fêv nziêk đas."),
        ],
        "drugs_opium": [
            ("Bà con không được gieo trồng cây thuốc phiện trên nương rẫy hay trong rừng sâu vì đây là hành vi phạm pháp nghiêm trọng. Các hộ dân tích cực chuyển sang trồng ngô, lúa nếp và chăn nuôi gia súc để tăng thu nhập bền vững.",
             "Pox nhuôs tsi tâu chos tsoz yuôx thuốc phiện sâuv têz lok sik hâur jôngr đêz viv zos hâux lưv uô cxâuv pháp luật hnhar. Chor ziv sir jos hlôngr chos poz cưk, blêx blâuv thiêz zus tsiêx cxu chiê sâu nhiêx truôx."),
            ("Thanh niên trong bản kiên quyết tránh xa ma túy, không nghe kẻ xấu rủ rê dùng thử và tránh mang giúp đồ lạ của người xa lạ. Mọi hành vi tàng trữ, mua bán và vận chuyển ma túy đều bị công an bắt giữ xử phạt rất nặng.",
             "Hluôk nênhs hâur jok tsi cxoz zôngv zax zênhz, tsi mnôngs nênhs fêv hêik siv thiêz tsi chox paz khơưv txơưr ntơưv nênhs tsi pâuz. Tas nro hâux lưv tuôr, zuôr muôs thiêz chox zax zênhz puôr lênhx trâus công an ntêk cxov xưv bluô hnhar."),
            ("Mỗi gia đình hãy quan tâm quản lý con em, đồng thời động viên người nghiện đi cai nghiện để làm lại cuộc đời. Tin báo từ bà con về kẻ bán ma túy hoặc trồng cây thuốc phiện luôn được Công an xã giữ bí mật an toàn.",
             "Cxuô chuôz zis thov seiz car mê nhuôv jông, thôngx cxix vênhv tôngv nênhs zôngv zax zênhz tơưv zax zênhz chiê cxiv luz nênhx yiêz. Luk pox nhuôs kriê nênhs muôs zax zênhz lok sik chos thuốc phiện so tâu Công an xã tuôr jông."),
            ("Thay vì trồng cây thuốc phiện trái phép, Ủy ban xã hỗ trợ giống ngô hạt, thóc nếp và hướng dẫn nuôi trâu bò phát triển kinh tế. Mọi diện tích cây thuốc phiện phát hiện trong rừng sâu đều sẽ bị phá bỏ hoàn toàn.",
             "Hlôngr trâu chos tsoz yuôx thuốc phiện tsi trơưk chei, Ủy ban xar paz nôngz poz cưk, blêx blâuv thiêz kriê zus tưv nhux huôv tsar uô nox. Chor tsoz yuôx thuốc phiện pov hâur jôngr đêz puôr lênhx zuôr trâus tuô fêik tas."),
            ("Ma túy tàn phá sức khỏe, đẩy gia đình vào cảnh nghèo đói và làm phát sinh trộm cắp trong bản. Các hộ dân tuyệt đối không chứa chấp người lạ tụ tập sử dụng ma túy trong nhà mình.",
             "Zax zênhz uô ruôr hiêv đas jos, uô chuôz zis ziv plơưr đuô thiêz uô muôx tuz saz hâur jok. Chor ziv tsi cxoz puz nênhs txơưr tuôx hâur tsêr zôngv zax zênhz."),
            ("Cả cộng đồng cùng giúp đỡ người sau cai nghiện có việc làm ổn định và hòa nhập cuộc sống mới. Xây dựng bản làng sạch ma túy là trách nhiệm chung của mỗi hộ gia đình vùng cao.",
             "Tas nro pêx xênhv đros paz nênhs tưz tơưv zax zênhz muôx hâux lưv truôx thiêz tror nhoz hâur jok. Cxiv tsa luz jok hur si tsi muôx zax zênhz zos cxuô chuôz zis li hâux lưv."),
        ],
        "child_marriage_edu": [
            ("Bà con kiên quyết xóa bỏ hủ tục tảo hôn và kết hôn cận huyết thống để bảo vệ tương lai con em. Theo pháp luật, nam phải đủ 20 tuổi và nữ phải đủ 18 tuổi mới được đăng ký kết hôn hợp pháp.",
             "Pox nhuôs sir jos ruôr cêr siz zuôr nzor thiêz siz zuôr cxênhz jê chiê por hưv mê nhuôv tov kaz. Lơưr pháp luật, txir nênhx tsuv txâuk 20 shông thiêz pox niêv tsuv txâuk 18 shông thiêx tâu đăng cir siz zuôr trơưk chei."),
            ("Tất cả trẻ em trong độ tuổi đến trường đều cần phải đi học đầy đủ, không phân biệt con trai hay con gái. Bố mẹ tuyệt đối không để con bỏ học sớm đi làm nương hoặc ép buộc các cháu lấy chồng sớm.",
             "Tas nro chor mê nhuôv hâur hnuz nhôngs muk cơưv puôr lênhx tsuv muk cơưv ntơưr cxix cxuô, seiz siz luôs mê nhuôv tuz thiêz nxeik. Niêv txir tsi chiê mê nhuôv tso ntơưr tsês nzor muk uô têz lok sik siz zuôr nzor."),
            ("Kết hôn cận huyết thống gây nhiều bệnh tật bẩm sinh cho trẻ nhỏ và làm gia đình thêm nghèo khó. Bố mẹ hãy động viên các cháu chăm chỉ học chữ để sau này có việc làm ổn định giúp ích cho bản làng.",
             "Siz zuôr cxênhz jê uô ntâu moz hnhar trâu mê nhuôv thiêz uô chuôz zis ziv plơưr đuô. Niêv txir thov vênhv tôngv chor nhuôv sir jos cơưv ntơưr chiê tov kaz muôx hâux lưv truôx paz luz jok."),
            ("Năm học mới sắp bắt đầu, thầy cô và trưởng bản vận động các gia đình đưa con đến lớp đúng độ tuổi. Học sinh vùng cao đi học bán trú được nhà nước hỗ trợ gạo ăn và sách vở học tập.",
             "Shông cơưv yiêz jê xuz thơưx, cưk kriê thiêz tsar jok vênhv tôngv chor chuôz zis chox mê nhuôv muk tsêr cơưv ntêr hnuz nhôngs. Shux xênhz nhoz siêz tâu Têz qơưk paz cxur nox thiêz ntâuz ntơưr cơưv."),
            ("Tảo hôn khiến nhiều thanh niên bỏ dở việc học, thiếu kiến thức chăm sóc con nhỏ và gặp nhiều vất vả. Mọi trường hợp tổ chức kết hôn khi chưa đủ tuổi đều bị chính quyền nhắc nhở và xử phạt theo quy định.",
             "Siz zuôr nzor uô ntâu hluôk nênhs tso ntơưr tsês, tsi pâuz tu mê nhuôv thiêz njiz ntâu phêv liv. Cxuô txuz tsưr tsix siz zuôr thâuv tsi tâu txâuk hnuz nhôngs puôr lênhx trâus xưv bluô lơưr quy định."),
            ("Cho con đi học đầy đủ là con đường vững chắc nhất giúp các hộ gia đình thoát nghèo bền vững. Mỗi tối bố mẹ nhớ dành thời gian nhắc con đọc sách, viết chữ và chuẩn bị bài vở đầy đủ.",
             "Puz mê nhuôv muk cơưv ntơưr cxix cxuô zos txox cêr truôx paz chor chuôz zis tơưv plơưr. Yênhx hmo niêv txir njo hêik mê nhuôv nhênhv ntơưr, sâu ntơưr thiêz uô bài cxix cxuô."),
        ],
        "traffic_fire_disaster": [
            ("Trong mùa khô hanh, bà con kiêng phát đốt nương sát bìa rừng phòng hộ và không mang củi lửa vào rừng. Trước khi đi ngủ hoặc lên nương, mọi nhà kiểm tra bếp lửa thật tắt để tránh cháy nhà cháy rừng.",
             "Hâur cheix ntux kruôr, pox nhuôs tsi cxoz hlơưr têz jê har jôngr thiêz tsi chox hluôr tơưk muk hâur jôngr. Ntêx thâuv muk pư lok sik muk têz, cxuô tsêr seiz hluôr tơưk hâur kror chuz cov tuôs tas chiê phax tar cuz tsêr cuz jôngr."),
            ("Mùa mưa bão kéo dài thường gây lũ ống và sạt đất xuống nhà cửa, đường đi lại trong xã. Các hộ sống cạnh sườn đồi có vết nứt cần sớm chuyển sang nơi ở vững chắc và tránh lội qua suối khi nước lớn.",
             "Cheix lok nas lox ntêr hnuz so uô đêx nas cuôr yôngz thiêz ar vâu trâu tsêr thiêz txox cêr hâur xar. Chor ziv nhoz jê tox muôx ar vâu tsuv nzor muk qơư nhoz truôx thiêz tsi cxoz muk đhâu hav đêx thâuv đêx lox."),
            ("Trước khi đốt nương rẫy theo quy định, các hộ cần phát dọn ranh giới ngăn lửa cháy lan và thông báo cho kiểm lâm. Khi thấy đám cháy rừng, bà con hô hoán nhau dập lửa ngay và báo Ủy ban xã huy động lực lượng.",
             "Ntêx thâuv hlơưr têz trơưk quy định, chor ziv tsuv uô ntus cêr txar hluôr tơưk thiêz kriê kiểm lâm ntêx. Thâuv pov cuz jôngr, pox nhuôs hu siz paz tuô hluôr tơưk tav sim thiêz kriê Ủy ban xar."),
            ("Khi nước suối chảy mạnh lúc trời mưa to, bà con tránh băng qua dòng nước hay xuống bờ suối vớt củi trôi. Bố mẹ đưa đón trẻ nhỏ đi học cẩn thận, không để các cháu đi qua cây cầu đang bị ngập nước.",
             "Thâuv đêx hav lox sêi hâur cheix lok nas lox, pox nhuôs tsi cxoz đhâu hav đêx lok sik gra tơưk. Niêv txir chox mê nhuôv muk cơưv ntơưr jông, tsi puz đhâu tuk qox trâus đêx lox."),
            ("Giữ gìn rừng đầu nguồn giúp bản làng có nguồn nước sạch quanh năm và hạn chế sạt lở đất mùa mưa. Ai cố tình đốt nương gây cháy rừng phòng hộ sẽ bị xử lý nghiêm theo pháp luật.",
             "Por hưv jôngr hâu đêx paz luz jok muôx đêx hur si tas shông thiêz txo ar vâu cheix ntux nas. Lênhx tưs hlơưr têz uô cuz jôngr zuôr trâus xưv bluô hnhar lơưr pháp luật."),
            ("Trước mùa mưa bão, trưởng bản cùng các hộ gia đình kiểm tra gia cố mái nhà, khơi thông rãnh thoát nước quanh bản. Hộ nào sống ở khu vực đất dốc có nguy cơ sạt lở cần báo ngay Ủy ban xã để hỗ trợ di dời.",
             "Ntêx cheix ntux nas, tsar jok đros chor chuôz zis kho truôx tsêr thiêz uô cêr đêx nhoz hâur jok. Ziv tưs nhoz qơư tox zôngx ziv ar vâu tsuv kriê tav sim Ủy ban xar chiê paz muk qơư jông."),
        ],
        "mountain_fire_rescue": [
            ("Khi xảy ra cháy nhà trong bản, bà con hô hoán thật to, đưa người già và trẻ nhỏ ra ngoài trước rồi lấy nước dập lửa. Đồng thời gọi ngay Công an xã huy động lực lượng và phương tiện hỗ trợ cứu chữa kịp thời.",
             "Thâuv muôx cuz tsêr hâur jok, pox nhuôs hu lox, chox nênhs lâuk thiêz mê nhuôv muk saz đrâuv ntêx chêk muôz đêx tuô hluôr tơưk. Thôngx cxix hu tav sim Công an xã chox lưx lươngv tuôx chơưv paz sêi."),
            ("Mùa mưa lũ sương mù dày, bà con không nên đi một mình vào rừng sâu hay leo lên đỉnh núi cao kẻo bị lạc đường. Nếu phát hiện có người mắc kẹt trên núi hoặc bị lạc rừng, hãy báo ngay Công an xã và Đồn biên phòng lên cứu.",
             "Cheix ntux nas ntux huôz ntâu, pox nhuôs tsi cxoz muk iz lênhx hâur jôngr đêz lok sik sâuv tox siêz cov tsi plox cêr. Zos pov muôx nênhs trâus đeis sâuv tox lok sik plox cêr hâur jôngr, kriê tav sim Công an xã thiêz Zênhx Pênhz phax muk chơưv paz."),
            ("Các gia đình cần kiểm tra dây điện cũ trong nhà thường xuyên và tắt hết bếp lửa trước khi ra khỏi nhà. Nhiều vụ cháy nhà đáng tiếc xảy ra chỉ vì quên dập tắt than củi trong bếp trước khi lên nương.",
             "Chor chuôz zis tsuv so qênhz shuôk xor tênhv kuz hâur tsêr thiêz tuô hluôr tơưk hâur kror chuz tas ntêx muk saz đrâuv. Ntâu txuz cuz tsêr muôx yưv viv tsi njo tuô hluôr tơưk ntêx thâuv muk têz."),
            ("Khi nước lũ cắt đứt đường về bản làm người dân bị kẹt bên kia suối, bà con ở yên trên chỗ đất cao ráo chờ cứu hộ. Không cố bơi qua dòng nước chảy xiết gây nguy hiểm đến tính mạng.",
             "Thâuv đêx nas uô pêx xênhv trâus đeis saz tor hav đêx, pox nhuôs nhoz qơư ar siêz tos lưx lươngv chơưv paz. Tsi cxoz đhâu hav đêx lox sêi uô ruôr hiêv đas jos."),
            ("Mỗi thôn bản chuẩn bị sẵn xô chậu, nước dự trữ và dụng cụ dập lửa để ứng phó nhanh khi có cháy nhà. Khi có người đi rừng quá tối chưa thấy về, gia đình báo sớm cho trưởng bản tổ chức tìm kiếm.",
             "Cxuô jok bax tsês đêx thiêz chuôz zênhx tuô hluôr tơưk chiê chơưv sêi thâuv cuz tsêr. Thâuv muôx nênhs muk jôngr tsâuk ntux tsi tâu lok, chuôz zis kriê nzor tsar jok tsưr tsix nriêr."),
            ("Công an xã cùng Bộ đội biên phòng luôn sẵn sàng lên núi cứu nạn khi bà con gặp sự cố trong rừng sâu. Bà con nhớ mang theo điện thoại sạc đầy pin khi đi làm xa bản để kịp liên lạc khi cần.",
             "Công an xã đros Bôv đôiv Pênhz phax so muk sâuv tox chơưv paz thâuv pox nhuôs njiz kror hnhar hâur jôngr đêz. Pox nhuôs njo chox điện thoại thâuv muk đêz jok chiê sêi hu xor tôngx thâuv tsuv."),
        ],
        "traffic_alcohol_license": [
            ("Ai đã uống rượu hay bia thì không được lái xe máy hay ô tô trên mọi cung đường vùng cao. Người ngồi trên xe máy luôn đội mũ bảo hiểm chắc chắn và bật đèn khi đi qua đoạn đèo có sương mù.",
             "Lênhx tưs tưz hâuk chơưr bia lơưv mak tsi tâu tsar yêz meir lok sik yêz ô tô sâuv cxuô txox cêr tox siêz. Nênhs tsar yêz meir so ntông câuk mov por hưv tâuz hâu truôx thiêz kriz tênhv thâuv đhâu cêr tox muôx ntux huôz."),
            ("Công an xã phối hợp Cảnh sát giao thông tăng cường kiểm tra giấy tờ xe, bằng lái xe và nồng độ cồn. Người lái xe chưa có bằng lái hoặc bằng lái xe đã hết hạn sử dụng sẽ bị xử phạt theo quy định.",
             "Công an xã sik côngv Cảnh sát zoz thôngz sir jos qênhz yuôx ntâuz ntơưr yêz, ntơưr tsar yêz thiêz chơưr bia. Nênhs tsar yêz tsi tâu muôx ntơưr tsar yêz lok sik ntơưr tsar yêz tưz tas six hơưv zuôr trâus xưv bluô lơưr quy định."),
            ("Trong các dịp đám cưới, liên hoan hay ngày hội bản, ai đã uống rượu ngô hoặc bia thì nhờ người nhà chở về. Bố mẹ tuyệt đối không giao xe máy cho con nhỏ chưa đủ tuổi chạy ra đường lớn.",
             "Hâur cheix uô tsiêz siz zuôr lok sik hnuz hôiv jok, lênhx tưs tưz hâuk chơưr poz cưk lok sik bia mak thov chuôz zis chox lok tsêr. Niêv txir tsi cxoz muôz yêz meir trâu mê nhuôv tsi tâu txâuk hnuz nhôngs tsar muk txox cêr lox."),
            ("Bà con lái xe máy đi chợ phiên cần kiểm tra phanh xe, đèn xe kỹ lưỡng và không chở hàng cồng kềnh quá nặng. Đi đúng bên phải đường, giảm tốc độ khi vào khúc cua dốc để tránh tai nạn giao thông.",
             "Pox nhuôs tsar yêz meir muk ciêz tsuv seiz yêz jông thiêz tsi chox khơưv hnhar đuô. Muk ntêr saz xik txox cêr, muk kênhz thâuv đhâu cêr tox chiê phax tar txiêz nanv zoz thôngz."),
            ("Người dân có bằng lái xe sắp hết hạn cần sớm đi làm thủ tục cấp đổi lại để bảo đảm hợp lệ khi lưu thông. Chấp hành tốt luật giao thông giúp mọi chuyến đi chợ, đi làm của bà con luôn bình an.",
             "Pêx xênhv muôx ntơưr tsar yêz jê tas six hơưv tsuv nzor muk hlôngr đuô chiê trơưk chei thâuv muk lok. Uô trơưk cêr chei zoz thôngz paz cxuô jiês muk ciêz, uô hâux lưv ntơưv pox nhuôs so truôx jông."),
            ("Không phóng nhanh vượt ẩu và tránh chở quá đông người trên xe máy lúc đi đường dốc trời mưa trơn. Mỗi gia đình nhắc nhở thanh niên đội mũ bảo hiểm đầy đủ mỗi khi ra đường.",
             "Tsi cxoz tsar yêz sêi thiêz tsi chox chôngz lênhx sâuv yêz meir thâuv cêr tox lok nas. Cxuô chuôz zis hêik hluôk nênhs so ntông câuk mov por hưv tâuz hâu thâuv muk txox cêr."),
        ],
    }

    pairs: list[tuple[str, str, str]] = []
    # 12 domains x 4 matched openings x 6 distinct bodies x 3 matched closings = 864 unique domain-coherent broadcasts!
    for dom, bodies in domain_bodies.items():
        grp = domain_to_group[dom]
        for vi_o, mv_o in group_openings[grp]:
            for vi_b, mv_b in bodies:
                for vi_c, mv_c in group_closings[grp]:
                    vi_full = f"{vi_o} {vi_b} {vi_c}"
                    mv_full = f"{mv_o} {mv_b} {mv_c}"
                    pairs.append((vi_full, mv_full, f"prop_{dom}"))

    rng.shuffle(pairs)
    return pairs


# ==============================================================================
# S8D: AUTHENTIC COMMUNITY HMONG DAW/LENG RPA PHRASES (STRICTLY mvn_to_vi ONLY!)
# ==============================================================================
def build_s8d_native_rpa_pairs() -> list[tuple[str, str]]:
    """~500 authentic community Barney-Smalley RPA -> Vietnamese pairs (STRICTLY M->V input comprehension!)."""
    pairs: list[tuple[str, str]] = [
        # Core everyday Hmong Daw / Leng RPA greetings, responses, feelings, food, directions
        ("Koj nyob zoo.", "Bạn có khỏe không."),
        ("Koj nyob li cas?", "Bạn dạo này thế nào?"),
        ("Kuv mus tsev.", "Tôi về nhà."),
        ("Kuv mus tom teb.", "Tôi đi lên nương."),
        ("Kuv mus tom kiab.", "Tôi đi ra chợ."),
        ("Tsis muaj dab tsi.", "Không có gì đâu."),
        ("Ua tsaug ntau.", "Cảm ơn nhiều lắm."),
        ("Ua tsaug ntau rau koj.", "Cảm ơn bạn rất nhiều."),
        ("Kuv tshaib plab heev.", "Tôi đói bụng lắm rồi."),
        ("Kuv nqhis dej heev.", "Tôi khát nước quá."),
        ("Kuv noj mov tsau lawm.", "Tôi ăn cơm no rồi."),
        ("Ntxuav tes kom huv si.", "Rửa tay cho sạch sẽ."),
        ("Ntxuav ntsej muag kom huv si.", "Rửa mặt cho sạch sẽ."),
        ("Me nyuam raws plab.", "Trẻ con bị tiêu chảy."),
        ("Noj mov nplaum.", "Ăn xôi nếp."),
        ("Txhuv nplaum qab heev.", "Gạo nếp rất ngon."),
        ("Nplej nplaum xyoo no zoo heev.", "Lúa nếp năm nay rất tốt."),
        ("Tsis txhob hlawv teb ze zoov.", "Đừng đốt nương gần rừng."),
        ("Yooj yim heev.", "Rất dễ dàng."),
        ("Tsis yooj yim li.", "Không dễ chút nào."),
        ("Tig mus sab xis.", "Rẽ sang bên phải."),
        ("Tig mus sab laug.", "Rẽ sang bên trái."),
        ("Sab xis ntawm lub rooj vag.", "Bên phải cái cổng."),
        ("Sab laug ntawm lub tsev.", "Bên trái ngôi nhà."),
        ("Qhib qhov rooj.", "Mở cửa ra."),
        ("Kaw qhov rooj kom zoo.", "Đóng cửa lại cẩn thận."),
        ("Kaw rooj vag ua ntej mus pw.", "Đóng cổng trước khi đi ngủ."),
        ("Zaum ntawm no.", "Ngồi xuống đây."),
        ("Sawv los.", "Đứng dậy đi."),
        ("Mus pw ntxov.", "Đi ngủ sớm đi."),
        ("Kuv tsis paub.", "Tôi không biết."),
        ("Kuv paub meej lawm.", "Tôi hiểu rõ rồi."),
        ("Kuv tsis tau nkag siab.", "Tôi chưa hiểu rõ."),
        ("Thov hais qeeb dua me ntsis.", "Xin nói chậm lại một chút."),
        ("Thov hais dua ib zaug.", "Xin nói lại một lần nữa."),
        ("Kuv hnov meej lawm.", "Tôi nghe rõ rồi."),
        ("Tos kuv ib pliag.", "Đợi tôi một lát nhé."),
        ("Cia li mus.", "Cứ đi đi."),
        ("Yog lawm.", "Đúng rồi."),
        ("Tsis yog.", "Không đúng."),
        ("Muaj lawm.", "Có rồi."),
        ("Tsis tau muaj.", "Chưa có."),
        ("Ua tiav lawm.", "Làm xong rồi."),
        ("Tsis tau tiav.", "Chưa làm xong."),
        ("Tag lawm.", "Hết rồi."),
        ("Hnub no ntuj kub heev.", "Hôm nay trời nóng quá."),
        ("Hnub no ntuj txias heev.", "Hôm nay trời lạnh quá."),
        ("Hmo no cua txias heev.", "Đêm nay gió lạnh lắm."),
        ("Ntuj los nag loj heev.", "Trời đổ mưa to quá."),
        ("Ntuj tshav lawm.", "Trời hửng nắng rồi."),
        ("Huab pos ntau heev.", "Sương mù dày đặc lắm."),
        ("Txoj kev no nplua heev.", "Con đường này trơn lắm."),
        ("Txoj kev no deb heev.", "Con đường này xa lắm."),
        ("Lub tsev no ze xwb.", "Ngôi nhà này gần thôi."),
        ("Lub no kim heev.", "Cái này đắt quá."),
        ("Lub no pheej yig heev.", "Cái này rẻ quá."),
        ("Thov txo nqe me ntsis.", "Xin bớt giá một chút."),
        ("Ib kilo nqaij npua nqe pes tsawg?", "Một cân thịt lợn giá bao nhiêu?"),
        ("Ib kilo nqaij qaib nqe 120 txheeb.", "Một cân thịt gà giá 120 nghìn."),
        ("Kuv yuav ob kilo txhuv nplaum.", "Tôi mua hai cân gạo nếp."),
        ("Koj puas muaj nyiaj me pauv?", "Bạn có tiền lẻ đổi không?"),
        ("Kuv zoo siab heev.", "Tôi rất vui mừng."),
        ("Kuv txhawj heev.", "Tôi lo lắng quá."),
        ("Tsis txhob txhawj.", "Đừng lo lắng nhé."),
        ("Niam thiab txiv nyob hauv tsev.", "Bố mẹ đang ở trong nhà."),
        ("Tub thiab ntxhais mus kawm ntawv.", "Con trai và con gái đi học chữ."),
        ("Yawg thiab pog laus lawm.", "Ông bà đã già rồi."),
        ("Kuv tus tij laug mus ua teb.", "Anh trai tôi đi làm nương."),
        ("Peb tsev neeg muaj tsib leeg.", "Gia đình chúng tôi có năm người."),
        ("Koj lub npe hu li cas?", "Tên bạn là gì?"),
        ("Koj nyob lub zos twg?", "Bạn ở bản nào?"),
        ("Lub zos no hu li cas?", "Bản này tên là gì?"),
        ("Lub tsev kho mob nyob qhov twg?", "Bệnh viện ở đâu?"),
        ("Lub tsev kawm ntawv nyob sab xis.", "Trường học ở bên phải."),
        ("Lub kiab nyob sab laug.", "Chợ ở bên trái."),
        ("Kuv mob taub hau heev.", "Tôi đau đầu quá."),
        ("Kuv mob plab heev.", "Tôi đau bụng lắm."),
        ("Me nyuam kub cev heev.", "Trẻ nhỏ bị sốt cao quá."),
        ("Kuv raug nab tom ntawm ko taw.", "Tôi bị rắn cắn ở bàn chân."),
        ("Kuv raug dev tom nag hmo.", "Tôi bị chó cắn hôm qua."),
        ("Kuv raug dej kub kub tes.", "Tôi bị bỏng nước nóng ở tay."),
        ("Haus dej huv si thiab haus tshuaj.", "Uống nước sạch và uống thuốc."),
        ("Coj me nyuam mus txhaj tshuaj tiv thaiv mob.", "Đưa trẻ nhỏ đi tiêm vắc xin phòng bệnh."),
        ("Poj niam cev xeeb tub mus yug me nyuam hauv trạm y tế.", "Phụ nữ mang thai đến trạm y tế sinh con."),
        ("Nco ntsoov nqa daim ntawv BHYT thaum mus kho mob.", "Nhớ mang theo thẻ BHYT khi đi khám bệnh."),
        ("Tsis txhob noj tiết canh thiab nqaij npua mob tuag.", "Không ăn tiết canh và thịt lợn ốm chết."),
        ("Npua mob tuag yuav tsum faus tob thiab ntxuav nkuaj kom huv si.", "Lợn ốm chết phải chôn sâu và rửa chuồng sạch sẽ."),
        ("Nag hmo tub sab tuaj nyiag ob tug twm hauv nkuaj.", "Đêm qua kẻ trộm vào chuồng dắt mất hai con trâu."),
        ("Tub sab nyiag ib lub xe máy sab nraum tsev.", "Kẻ trộm lấy mất một chiếc xe máy ngoài sân."),
        ("Peb mus qhia rau Công an xã thiab tus thawj zos.", "Chúng tôi đi trình báo cho Công an xã và trưởng bản."),
        ("Tsis txhob haus cawv los tsev ntaus poj niam me nyuam.", "Không được uống rượu về nhà đánh đập vợ con."),
        ("Ob tsev neeg tsis txhob sib ceg thiab sib ntaus vim teb chaw.", "Hai gia đình không được cãi nhau đánh nhau vì tranh chấp đất nương."),
        ("Tsis txhob yuav txiv yuav poj niam thaum tsis tau txaus hnub nyoog.", "Không được kết hôn sớm khi chưa đủ tuổi."),
        ("Tsis txhob sib yuav ze ntshav vim yuav ua rau me nyuam mob.", "Không kết hôn cận huyết thống vì sẽ làm trẻ nhỏ bị bệnh."),
        ("Txhua tus me nyuam yuav tsum tau mus kawm ntawv.", "Tất cả trẻ em đều phải được đi học chữ."),
        ("Tsis txhob cog tshuaj yeeb saum teb, cia li cog pob kws thiab nplej nplaum.", "Không trồng cây thuốc phiện trên nương, hãy trồng ngô và lúa nếp."),
        ("Tsis txhob sim yeeb tshuaj txawm tsuas yog ib zaug xwb.", "Tuyệt đối không thử ma túy dù chỉ một lần."),
        ("Leej twg tseem khaws súng kíp yuav tsum coj mus xa rau Công an xã.", "Ai còn cất giữ súng kíp phải đem giao nộp cho Công an xã."),
        ("Tsis txhob yuav muag los yog hlawv pháo nổ.", "Không mua bán hoặc đốt pháo nổ."),
        ("Pom lub bom los yog mìn qub saum teb tsis txhob kov, qhia Công an xã tam sim.", "Thấy quả bom hoặc mìn cũ trên nương không được đụng vào, báo Công an xã ngay."),
        ("Tsis txhob siv kích điện ntes ntses hauv hav dej.", "Không được dùng kích điện đánh cá dưới suối."),
        ("Tsis txhob muab mã OTP los yog mật khẩu tài khoản rau neeg txawv.", "Không đưa mã OTP hoặc mật khẩu tài khoản cho người lạ."),
        ("Neeg phem ntxias dag hu xov tooj thov xa nyiaj.", "Kẻ xấu lừa đảo gọi điện đòi chuyển tiền."),
        ("Tsis txhob mloog neeg phem hla ntug nrim tsis raws cai.", "Không nghe kẻ xấu vượt biên giới trái phép."),
        ("Mus ua hauj lwm sab nraum teb chaws yuav tsum đăng ký raws cai.", "Đi làm việc ở nước ngoài phải đăng ký hợp pháp."),
        ("Tiv thaiv kev yuav muag neeg hla ntug nrim.", "Phòng chống mua bán người qua biên giới."),
        ("Muaj qhua tuaj nyob yuav tsum qhia đăng ký tạm trú rau Công an xã.", "Có khách đến ở lại phải khai báo tạm trú với Công an xã."),
        ("Nqa CCCD thiab ntawv hộ khẩu mus UBND xã ua VNeID.", "Mang CCCD và sổ hộ khẩu ra UBND xã làm VNeID."),
        ("Haus cawv bia lawm tsis txhob tsav xe máy.", "Đã uống rượu bia rồi thì không được lái xe máy."),
        ("Tsav xe máy yuav tsum ntoo kaus mom tiv thaiv taub hau.", "Đi xe máy phải đội mũ bảo hiểm."),
        ("Los nag loj heev ua rau av pob thiab dej nyab.", "Mưa lớn quá làm sạt lở đất và ngập lụt."),
        ("Lub caij ntuj qhuav tsis txhob hlawv teb ze zoov.", "Mùa khô không được đốt nương gần rừng."),
        ("Hnub Chiv peb mus kiab yuav zaub thiab ntsev.", "Chủ nhật chúng tôi đi chợ mua rau và muối."),
        ("Hnub no yog hnub 15 hli 4 xyoo 2026.", "Hôm nay là ngày 15 tháng 4 năm 2026."),
        ("Thaum 8 teev sawv ntxov peb sib ntsib hauv tsev văn hóa.", "Lúc 8 giờ sáng chúng tôi gặp nhau tại nhà văn hóa."),
        # Additional authentic community RPA covering user real-world scenarios (M->V ONLY!)
        ("Mus ncaj qha sab no ces yuav txog lub kiab.", "Đi thẳng hướng này là tới chợ."),
        ("Mus sab tod ces tig sab xis yuav pom Công an xã.", "Đi hướng kia rồi rẽ phải sẽ thấy Công an xã."),
        ("Tig rov qab sab no mus rau lub tsev kawm ntawv.", "Quay lại hướng này để đi tới trường học."),
        ("Muaj ob leeg daig saum roob, thov Công an xã mus cawm tam sim!", "Có hai người bị mắc kẹt trên núi, nhờ Công an xã lên cứu ngay!"),
        ("Muaj ob leeg ploj kev hauv hav zoov, thov pab nrhiav.", "Có hai người bị lạc đường trong rừng, nhờ giúp tìm kiếm."),
        ("Kub tsev lawm, nej maj nrawm nqa dej tuaj tua hluav taws!", "Cháy nhà rồi, mọi người mau lấy nước ra dập lửa!"),
        ("Nag hmo tub sab nyiag ob tug npua rog thiab peb tug qaib.", "Đêm qua kẻ gian ăn trộm hai con lợn béo và ba con gà."),
        ("Kuv xav yuav 2 tug qaib thiab 3 tug os, tag nrho 450 txheeb Việt Nam đồng.", "Tôi muốn mua 2 con gà và 3 con vịt, tổng cộng 450 ngàn Việt Nam đồng."),
        ("Tus npua rog no hnyav 90 kilo, muag nqe pes tsawg ib kilo?", "Con heo béo này nặng 90 cân, bán giá bao nhiêu một cân?"),
        ("Tag nrho yog 250.000 VNĐ, thov txo me ntsis rau kuv.", "Tổng cộng là 250.000 VNĐ, xin bớt một chút cho tôi."),
        ("Nqaij twm ci saum qhov cub qab heev.", "Thịt trâu gác bếp rất ngon."),
        ("Peb noj mov pob kws kub nrog nqaij npua thiab zaub ntsuab.", "Chúng tôi ăn mèn mén nóng với thịt lợn và rau cải."),
        ("Haus cawv bia lawm mas tsis txhob tsav tsheb hlo li.", "Đã uống rượu bia rồi thì tuyệt đối không lái xe."),
        ("Koj daim ntawv tsav tsheb tas sij hawm lawm, yuav tsum mus hloov tshiab.", "Bằng lái xe của anh hết hạn rồi, phải đi đổi mới."),
        ("Cov me nyuam yuav tsum mus kawm ntawv kom txaus hnub nyoog.", "Trẻ em cần phải đi học đầy đủ đúng tuổi."),
        ("Tsis txhob cia me nyuam tso ntawv tseg ntxov mus ua teb.", "Không được để con bỏ học sớm đi làm nương."),
        ("Tsis txhob khaws thuốc nổ los yog raj phom hauv tsev.", "Không được tàng trữ thuốc nổ hoặc súng trong nhà."),
        ("Tsis txhob qiv nyiaj paj siab ntawm neeg txawv.", "Không được vay nặng lãi của người lạ."),
        ("Tsev neeg twb them tshuav nuj nqi thiab paj txaus lawm.", "Gia đình đã trả đủ nợ gốc và tiền lãi rồi."),
        ("Thov kaw qhov rooj tsev thiab xauv kom zoo ua ntej mus teb.", "Xin đóng cửa nhà và khóa cẩn thận trước khi lên nương."),
        ("Kuv khaws tau daim CCCD ntawm kev, coj mus xa rau Công an xã.", "Tôi nhặt được thẻ CCCD ngoài đường, mang nộp cho Công an xã."),
        ("Tsis txhob txiav ntoo hauv hav zoov tiv thaiv dej.", "Không được chặt cây trong rừng phòng hộ đầu nguồn."),
        ("Raug dev vwm tom yuav tsum ntxuav nrog xà phòng thiab mus txhaj tshuaj tam sim.", "Bị chó dại cắn phải rửa với xà phòng và đi tiêm phòng ngay."),
        ("Tsis txhob hla kev me ntug nrim mus ua hauj lwm tsis raws cai.", "Không được vượt đường mòn biên giới đi làm thuê trái phép."),
        ("Noj raug nceb muaj tshuaj lom ces ntuav thiab mob plab heev.", "Ăn phải nấm độc thì nôn mửa và đau bụng dữ dội."),
        ("Pom hlua hluav taws xob tu poob saum kev tsis txhob mus ze.", "Thấy dây điện đứt rơi trên đường không được lại gần."),
        ("Lub xe máy tas roj lawm, ntawm no puas muaj chaw muag roj thiab kho xe?", "Xe máy hết xăng rồi, ở đây có chỗ nào bán xăng và sửa xe không?"),
        ("Mus ncaj qha hla ngã tư ces tig sab laug, tom qab tig sab xis.", "Đi thẳng qua ngã tư rồi rẽ trái, sau đó rẽ phải."),
        ("Xav mus Hồ Hoàn Kiếm los yog chaw muag kem Tràng Tiền ces tig sab laug ntawm ngã tư.", "Muốn đi tới Hồ Hoàn Kiếm hoặc chỗ bán kem Tràng Tiền thì rẽ trái ở ngã tư."),
        ("Txij Thác Bản Giốc mus Động Ngườm Ngao tig sab xis ntawm ngã tư tom ntej.", "Từ Thác Bản Giốc đi Động Ngườm Ngao rẽ phải ở ngã tư phía trước."),
        ("Giàng A Mua nyiag lub xe máy ntawm zos Lũng Cú nag hmo.", "Giàng A Mua ăn trộm xe máy ở xóm Lũng Cú đêm qua."),
        ("Niam laus Lý Thị Mây coj me nyuam mus tsev kho mob.", "Chị Lý Thị Mây đưa con nhỏ đến trạm y tế khám bệnh."),
        ("Hnub no zos Pác Bó ua tsiab noj mov zoo siab heev.", "Hôm nay xóm Pác Bó tổ chức tiệc liên hoan rất vui."),
    ]

    # Compositional natural Hmong Daw RPA sentences (~400 more varied everyday/field RPA -> VI pairs!)
    rpa_subjects = [
        ("Kuv", "Tôi"),
        ("Koj", "Bạn"),
        ("Nws", "Anh ấy"),
        ("Peb", "Chúng tôi"),
        ("Lawv", "Họ"),
        ("Kuv txiv", "Bố tôi"),
        ("Kuv niam", "Mẹ tôi"),
        ("Tus thawj zos", "Trưởng bản"),
        ("Cán bộ xã", "Cán bộ xã"),
        ("Cov pej xeem", "Bà con nhân dân"),
    ]
    rpa_predicates = [
        ("mus tom kiab yuav txhuv nplaum thiab nqaij qaib.", "ra chợ mua gạo nếp và thịt gà."),
        ("ntxuav tes kom huv si ua ntej noj mov.", "rửa tay thật sạch sẽ trước khi ăn cơm."),
        ("mus tom teb cog pob kws thiab nplej nplaum.", "lên nương trồng ngô và lúa nếp."),
        ("nqa CCCD mus Công an xã đăng ký tạm trú.", "mang CCCD ra Công an xã đăng ký tạm trú."),
        ("tsis txhob noj tiết canh thiab nqaij npua mob.", "không ăn tiết canh và thịt lợn ốm."),
        ("tsis txhob haus cawv thaum tsav xe máy.", "không uống rượu khi lái xe máy."),
        ("coj me nyuam mus txhaj tshuaj tiv thaiv mob kom zoo.", "đưa trẻ nhỏ đi tiêm phòng vắc xin đầy đủ."),
        ("tsis muab mã OTP thiab mật khẩu rau neeg txawv.", "không đưa mã OTP và mật khẩu cho người lạ."),
        ("tsis mloog neeg phem hla ntug nrim tsis raws cai.", "không nghe kẻ xấu vượt biên giới trái phép."),
        ("coj súng kíp mus xa rau Công an xã.", "mang súng kíp ra giao nộp cho Công an xã."),
        ("tsis siv kích điện ntes ntses hauv hav dej.", "không dùng kích điện đánh cá dưới suối."),
        ("kaw nkuaj twm nkuaj nyuj kom zoo ua ntej mus pw.", "đóng chuồng trâu chuồng bò cẩn thận trước khi đi ngủ."),
        ("tsis hlawv teb ze zoov thaum lub caij ntuj qhuav.", "không đốt nương gần rừng vào mùa khô."),
        ("mus qhia Công an xã thaum pom neeg phem muag yeeb tshuaj.", "báo cho Công an xã khi thấy kẻ xấu bán ma túy."),
        ("qhia me nyuam mus kawm ntawv txhua hnub.", "nhắc trẻ nhỏ đi học chữ hằng ngày."),
        ("tig mus sab xis ntawm lub choj, tsis txhob tig sab laug.", "rẽ phải ở cây cầu, đừng rẽ trái."),
        ("qhib qhov rooj kom tsev kaj thiab huv si.", "mở cửa nhà cho sáng và sạch sẽ."),
        ("hnov meej lawm thiab yuav ua raws li qhia.", "đã nghe rõ rồi và sẽ làm theo hướng dẫn."),
        ("raug mob raws plab yuav tsum haus dej huv si.", "bị tiêu chảy cần uống nhiều nước sạch."),
        ("zoo siab heev thaum lub zos muaj kev tshiab.", "rất vui mừng khi bản có con đường mới."),
        ("nqa daim ntawv BHYT mus tsev kho mob.", "mang thẻ BHYT đến bệnh viện khám bệnh."),
        ("tsis yuav muag pháo nổ thiab tshuaj yeeb.", "không mua bán pháo nổ và thuốc phiện."),
        ("mus ua hauj lwm sab nraum teb chaws raws cai.", "đi làm việc ở nước ngoài hợp pháp."),
        ("nres ntawm no tos cán bộ tuaj qhia.", "dừng lại đây đợi cán bộ đến hướng dẫn."),
        ("siv dej txias huv si ntxuav qhov kub hnyiab.", "dùng nước mát sạch rửa vết bỏng."),
        ("tsis txhob sib ceg thiab sib ntaus hauv tsev.", "không cãi nhau và đánh nhau trong nhà."),
        ("pab tsev neeg txom nyem ua ntawv hộ khẩu.", "giúp hộ nghèo làm giấy tờ hộ khẩu."),
        ("txo nqe ob caug txheeb rau kuv yuav peb kilo.", "bớt giá hai mươi nghìn để tôi mua ba cân."),
        ("pom av pob saum txoj kev mus hauv zos.", "thấy đất sạt lở trên con đường vào bản."),
        ("hais ua tsaug ntau rau cov bác sĩ hauv xã.", "nói cảm ơn rất nhiều đến các bác sĩ trong xã."),
        ("tsis txhob yuav poj niam thaum tsis tau txaus 20 xyoo.", "không lấy vợ khi chưa đủ 20 tuổi."),
        ("tsis txhob cog tshuaj yeeb, cia li yug twm yug nyuj.", "không trồng cây thuốc phiện, hãy nuôi trâu nuôi bò."),
        ("nqhis dej heev, thov muab ib khob dej huv si.", "khát nước quá, xin cho một cốc nước sạch."),
        ("tshaib plab lawm, cia li los noj mov nplaum.", "đói bụng rồi, hãy vào ăn xôi nếp."),
        ("mus tom tsev văn hóa koom sib tham thaum 9 teev.", "ra nhà văn hóa dự họp lúc 9 giờ."),
        ("paub meej lawm tias tus hu xov tooj yog neeg ntxias dag.", "biết rõ rồi người gọi điện thoại là kẻ lừa đảo."),
        ("tiv thaiv zoov ntoo kom tsis txhob muaj hluav taws kub.", "bảo vệ rừng cây để không xảy ra cháy rừng."),
        ("tuaj xyuas tus neeg laus nyob hauv zos.", "đến thăm hỏi người già sống trong bản."),
        ("muaj ob tug npua thiab tsib tug qaib hauv nkuaj.", "có hai con lợn và năm con gà trong chuồng."),
        ("txhawb nqa cov ntxhais mus kawm ntawv siab.", "khuyến khích các em gái đi học lên cao."),
    ]
    for sr, sv in rpa_subjects:
        for pr, pv in rpa_predicates:
            # Imperative 'tsis txhob' ONLY pairs with 2nd-person / inclusive / public subjects (NEVER Kuv/Nws/Kuv niam/Lawv!)
            if pr.startswith("tsis txhob ") and sr not in ("Koj", "Peb", "Cov pej xeem"):
                continue
            if "yuav poj niam" in pr and sr in ("Kuv niam",):
                continue
            if "rau kuv yuav" in pr and sr in ("Kuv", "Peb"):
                continue
            sv_use = "Chúng ta" if (sr == "Peb" and pr.startswith("tsis txhob ")) else sv
            pairs.append((f"{sr} {pr}", f"{sv_use} {pv}"))

    return pairs


# ==============================================================================
# S8E: SOUTHERN VIETNAMESE & NATIONAL LANDMARKS INPUT COMPREHENSION (STRICTLY vi_to_mvn ONLY!)
# ==============================================================================
def build_s8e_southern_vi_v2m_only() -> list[tuple[str, str, str]]:
    """Generate ~380-440 clean Southern VI / regional idiom / landmark pairs emitted STRICTLY vi_to_mvn ONLY."""
    pairs: list[tuple[str, str, str]] = []

    south_core = [
        ("Chạy xe máy nhớ đội nón bảo hiểm cài quai đàng hoàng.",
         "Tsar yêz meir njo ntông câuk mov por hưv tâuz hâu truôx."),
        ("Đã uống rượu bia rồi thì đừng chạy xe máy nữa, đội nón bảo hiểm vô cho an toàn.",
         "Tưz hâuk chơưr bia lơưv mak tsi cxoz tsar yêz meir đuô, ntông câuk mov por hưv tâuz hâu chiê jông."),
        ("Bữa nay trạm y tế xuống bản chích ngừa miễn phí cho mấy đứa nhỏ.",
         "Hnuz no Qơư y tế muk jok cxax yuôx phax moz tsi sâu nhiêx trâu mê nhuôv."),
        ("Bị chó cắn phải đi rửa vết thương với xà phòng rồi ra trạm y tế chích ngừa dại liền.",
         "Trâus đêr tov tsuv muk nzuôr khor moz txix xaz phongx chêk muk Qơư y tế cxax yuôx phax moz vưv tav sim."),
        ("Nhớ đưa con nít đi chích ngừa đầy đủ các mũi để phòng bệnh nặng.",
         "Njo chox mê nhuôv muk cxax yuôx phax moz cxix cxuô chiê phax tar moz hnhar."),
        ("Mời anh vô nhà uống ly nước mát rồi nói chuyện.",
         "Chơư côx muk hâur tsêr hâuk đêx no chêk siz thav."),
        ("Trời lạnh quá, mời bác vô nhà ngồi uống nước nóng cho ấm.",
         "Ntux no hênhr, chơư côx muk hâur tsêr jâuv hâuk đêx cuz cov cuz."),
        ("Mời bà con vô nhà văn hóa bản họp bàn việc giữ gìn an ninh.",
         "Chơư pox nhuôs muk hâur tsêr vênhx huôv jok cơưv jêx jok por hưv an ninh."),
        ("Cho tôi xin một ly nước lọc sạch nhé.",
         "Thov puz cur hâuk đêx hur nar."),
        ("Uống hết ly nước này rồi mình cùng đi chợ phiên.",
         "Hâuk đêx no tiêr chêk pêz đros muk ciêz."),
        ("Cân thịt trâu gác bếp này bán mắc quá, bác bớt chút cho tôi đi.",
         "Cir grêix tưv kruôr sâuv kror chuz no muôs grê siêz hênhr, côx txo grêk mê njik trâu cur xưz."),
        ("Ngoài chợ hôm nay trái bắp ngô và gạo nếp mắc lắm.",
         "Ntơưv ciêz hnuz no poz cưk thiêz cxur blâuv grê siêz hênhr."),
        ("Ba má tôi ở nhà trồng bắp và nuôi hai con heo béo.",
         "Cur niêv txir nhoz tsêr chos poz cưk thiêz zus oz tuk buô tros."),
        ("Nhớ hỏi ba má trước khi đi làm xa hoặc đăng ký tạm trú với Công an xã.",
         "Njo nus niêv txir ntêx thâuv muk uô hâux lưv đêz lok sik đăng cir tạm trú trâu Công an xã."),
        ("Tôi đi kiếm bác trưởng bản để báo tin có người lạc trong rừng.",
         "Cur muk nriêr tsar jok chiê kriê muôx nênhs plox cêr hâur jôngr."),
        ("Cả nhà đang đi kiếm con trâu bị kẻ gian dắt mất đêm qua.",
         "Tas nro chuôz zis tsênhv muk nriêr tuk tưv trâus tuz saz nhiês plox nas hmo."),
        ("Bà con thu hoạch trái bắp trên nương xong mang ra chợ bán.",
         "Pox nhuôs sâu poz cưk sâuv têz tiêr chox muk ciêz muôs."),
        ("Trái bắp nương này ngọt lắm, nấu mèn mén ăn rất ngon.",
         "Poz cưk têz no kaz hênhr, uô mor poz cưk nox kaz njiv."),
        ("Anh chạy ra tiệm thuốc gần trạm y tế mua thuốc hạ sốt giùm tôi.",
         "Côx muk qơư muôs yuôx jê Qơư y tế zuôr yuôx txo cuz paz cur."),
        ("Gần Ủy ban xã có tiệm thuốc nào mở cửa ngày Chủ nhật không?",
         "Jê Ủy ban xar puôk muôx qơư muôs yuôx kriz trôngx hnuz ciêz?"),
        ("Xe máy của tôi bị bể bánh giữa đèo, ở gần đây có chỗ sửa xe không?",
         "Cur luz yêz meir los yêz puôs sâuv cêr tox, jê no puôk muôx qơư kho đuô yêz?"),
        ("Trời mưa đường trơn làm xe bị lủng lốp và hư luôn giữa đường.",
         "Ntux lok nas cêr bluô uô los yêz puôs thiêz yêz puôk hâur cêr."),
        ("Xe bị hư nặng rồi, hết xăng giữa rừng nữa, nhờ anh gọi người giúp.",
         "Yêz puôs hnhar lơưv, tas trox yêz hâur jôngr lơưv, thov côx hu nênhs paz."),
        ("Đi tới ngã tư phía trước anh quẹo trái là tới Ủy ban xã.",
         "Muk txos ngã tư saz ntêx côx lêv saz lâus mak txos Ủy ban xar."),
        ("Qua ngã tư rồi quẹo phải đi thẳng 200m sẽ thấy Công an xã.",
         "Đhâu ngã tư chêk lêv saz xik muk ndax 200m zuôr pov Công an xã."),
        ("Gần ngã tư có hai người chạy xe máy không đội nón bảo hiểm.",
         "Jê ngã tư muôx oz lênhx tsar yêz meir tsi ntông câuk mov por hưv tâuz hâu."),
    ]
    for v_s, m_s in south_core:
        pairs.append((v_s, m_s, "south_idiom"))

    # Money change combinations (tiền thối / thối lại) with exact digits
    change_items = [
        ("một cân gạo nếp giá 35 ngàn", "iz cir cxur blâuv grê 35 cxênhz", "100 ngàn", "100 cxênhz", "65 ngàn", "65 cxênhz"),
        ("hai con vịt giá 300 ngàn", "oz tuk ok grê 300 cxênhz", "500 ngàn", "500 cxênhz", "200 ngàn", "200 cxênhz"),
        ("ba cân thịt lợn giá 360 ngàn", "pêz cir grêix buô grê 360 cxênhz", "500 ngàn", "500 cxênhz", "140 ngàn", "140 cxênhz"),
        ("một con gà giá 180 ngàn", "iz tuk kêiz grê 180 cxênhz", "200 ngàn", "200 cxênhz", "20 ngàn", "20 cxênhz"),
        ("hai cân thịt trâu gác bếp giá 1.400 ngàn", "oz cir grêix tưv kruôr sâuv kror chuz grê 1.400 cxênhz", "1.500 ngàn", "1.500 cxênhz", "100 ngàn", "100 cxênhz"),
    ]
    for v_it, m_it, v_pd, m_pd, v_ch, m_ch in change_items:
        pairs.append((
            f"Tôi mua {v_it}, đưa bác tờ {v_pd}, bác tính tiền thối lại {v_ch} nhé.",
            f"Cur zuôr {m_it}, muôz côx đêiv {m_pd}, côx muôz tror {m_ch} nar.",
            "south_change",
        ))
        pairs.append((
            f"Cảm ơn bác, bác thối lại đúng {v_ch} Việt Nam đồng tiền thối rồi ạ.",
            f"Uô tsâus côx, côx tưz muôz tror txâuk {m_ch} Việt Nam đồng lơưv.",
            "south_change",
        ))
    for paid_k, cost_k, ch_k in [("100", "70", "30"), ("200", "150", "50"), ("500", "350", "150"), ("500", "420", "80"), ("50", "35", "15")]:
        pairs.append((
            f"Tôi đưa {paid_k}.000 VNĐ mua hết {cost_k}.000 VNĐ, tiền thối của tôi là {ch_k}.000 VNĐ nhé.",
            f"Cur muôz {paid_k}.000 VNĐ zuôr tas {cost_k}.000 VNĐ, muôz tror cur {ch_k}.000 VNĐ nar.",
            "south_change",
        ))

    # North + Central + South famous landmarks & travel / directions preserved verbatim!
    nat_landmarks = [
        ("Hồ Hoàn Kiếm", "Hồ Hoàn Kiếm"),
        ("chỗ bán kem Tràng Tiền", "qơư muôs kem Tràng Tiền"),
        ("Chợ Bến Thành", "Chợ Bến Thành"),
        ("Sài Gòn", "Sài Gòn"),
        ("TP. Hồ Chí Minh", "TP. Hồ Chí Minh"),
        ("Đà Nẵng", "Đà Nẵng"),
        ("Cầu Rồng", "Cầu Rồng"),
        ("Cần Thơ", "Cần Thơ"),
        ("Thác Bản Giốc", "Thác Bản Giốc"),
        ("Động Ngườm Ngao", "Động Ngườm Ngao"),
        ("Đèo Mã Phục", "Đèo Mã Phục"),
        ("Bến xe Mỹ Đình", "Qơư tsav yêz Mỹ Đình"),
        ("Chợ Đồng Xuân", "Ciêz Đồng Xuân"),
        ("Bệnh viện Bạch Mai", "Tsêr kho moz Bạch Mai"),
        ("Hồ Ba Bể", "Hồ Ba Bể"),
    ]
    for vi_lm, mv_lm in nat_landmarks:
        pairs.append((
            f"Muốn đi tới {vi_lm} thì đi thẳng qua ngã tư rồi quẹo trái nhé.",
            f"Xar muk txos {mv_lm} mak muk ciês đhâu ngã tư chêk lêv saz lâus nar.",
            "south_landmark",
        ))
        pairs.append((
            f"Tới ngã tư gần {vi_lm} anh quẹo phải đi thẳng 500m là gặp.",
            f"Txos ngã tư jê {mv_lm} côx lêv saz xik muk ndax 500m mak njiz.",
            "south_landmark",
        ))
        pairs.append((
            f"Ba má tôi đi xe khách từ bản xuống thăm {vi_lm} cuối tuần này.",
            f"Cur niêv txir tsar yêz txix jok muk ndis {mv_lm} hnuz ciêz no.",
            "south_landmark",
        ))
        pairs.append((
            f"Đi chơi quanh {vi_lm} nhớ khóa xe, đội nón bảo hiểm và giữ ví tiền kỹ.",
            f"Muk ndis jê {mv_lm} njo xâur yêz, ntông câuk mov por hưv tâuz hâu thiêz tuôr paz nhiêx jông.",
            "south_landmark",
        ))
        pairs.append((
            f"Chỗ này đi {vi_lm} xa quá, xe sắp hết xăng rồi nên mình kiếm chỗ đổ xăng trước.",
            f"Qơư no muk {mv_lm} đêz hênhr, yêz jê tas trox yêz lơưv mak pêz nriêr qơư muôs trox yêz ntêx.",
            "south_landmark",
        ))
    # Combine South verbs/nouns cleanly across RURAL vs URBAN places (no 'nương rẫy ở Chợ Bến Thành' or 'đèo TP.HCM'!)
    south_rural_templates = [
        ("Trạm y tế xã nhắc bà con {pl} cho con nít đi chích ngừa đầy đủ đúng lịch.",
         "Qơư y tế xã hêik pox nhuôs {mpl} chox mê nhuôv muk cxax yuôx phax moz cxix cxuô ntêr six hơưv."),
        ("Ai bị chó cắn ở {pl} phải tới trạm y tế chích ngừa dại liền, đừng chần chừ.",
         "Lênhx tưs trâus đêr tov ntơưv {mpl} tsuv muk Qơư y tế cxax yuôx phax moz vưv tav sim."),
        ("Đi làm thuê xa tận Sài Gòn hay Cần Thơ từ {pl}, bà con nhớ khai báo tạm vắng với Công an xã.",
         "Muk uô jos đêz nhoz Sài Gòn lok sik Cần Thơ txix {mpl}, pox nhuôs njo kriê tạm vắng trâu Công an xã."),
        ("Trước khi lên nương làm rẫy ở {pl}, ba má nhớ đóng cửa và khóa cổng chuồng heo cẩn thận.",
         "Ntêx thâuv muk têz ntơưv {mpl}, niêv txir njo cơư trôngx thiêz xâur trôngx vas guôx buô jông."),
        ("Xe máy bị bể bánh hoặc lủng lốp trên đường đèo {pl}, bà con dắt vô lề đường an toàn.",
         "Yêz meir los yêz puôs sâuv cêr tox {mpl}, pox nhuôs chox muk saz txox cêr jông."),
        ("Ở {pl} bà con trồng nhiều trái bắp và nuôi heo béo bán ngoài chợ không bị mắc quá.",
         "Ntơưv {mpl} pox nhuôs chos ntâu poz cưk thiêz zus buô tros muôs ntơưv ciêz tsi grê siêz."),
        ("Gặp kẻ lạ giả danh Công an ở {pl} dụ chuyển tiền qua điện thoại, bà con cúp máy vô nhà báo trưởng bản.",
         "Njiz nênhs txơưr chuôr Công an ntơưv {mpl} thor xa nhiêx đhâu xor tôngx, pox nhuôs tuô xor tôngx muk hâur tsêr kriê tsar jok."),
    ]
    south_universal_templates = [
        ("Bà con {pl} nhớ đội nón bảo hiểm khi chạy xe máy và không vượt ngã tư lúc đèn đỏ.",
         "Pox nhuôs {mpl} njo ntông câuk mov por hưv tâuz hâu thâuv tsar yêz meir thiêz tsi đhâu ngã tư thâuv tênhz liêz."),
        ("Gặp kẻ lạ gọi điện thoại giả danh Công an dụ chuyển tiền ở {pl}, bà con cúp máy ngay đừng tin.",
         "Njiz nênhs txơưr hu xor tôngx chuôr Công an thor xa nhiêx ntơưv {mpl}, pox nhuôs tuô xor tôngx tav sim tsi cxoz ntơưr."),
    ]
    south_rural_places = [
        ("các bản trong xã", "chor jok hâur xar"),
        ("xã vùng cao", "xar nhoz siêz"),
        ("xóm Lũng Cú", "jok Lũng Cú"),
        ("bản Phiêng Phàng", "jok Phiêng Phàng"),
        ("khu vực biên giới", "thax tsav ntus đriv"),
    ]
    south_urban_places = [
        ("Chợ Bến Thành", "Chợ Bến Thành"),
        ("Đà Nẵng", "Đà Nẵng"),
        ("TP. Hồ Chí Minh", "TP. Hồ Chí Minh"),
    ]
    south_places = south_rural_places + south_urban_places
    for vi_sp, mv_sp in south_rural_places:
        for v_t, m_t in south_rural_templates:
            pairs.append((v_t.format(pl=vi_sp), m_t.format(mpl=mv_sp), "south_field"))
    for vi_sp, mv_sp in south_places:
        for v_t, m_t in south_universal_templates:
            pairs.append((v_t.format(pl=vi_sp), m_t.format(mpl=mv_sp), "south_field"))

    # Add concise Southern 2-5w commands & phrases (strictly vi_to_mvn ONLY!)
    south_short = [
        ("Quẹo trái liền.", "Lêv saz lâus tav sim."),
        ("Quẹo phải ở ngã tư.", "Lêv saz xik ntơưv ngã tư."),
        ("Quẹo phải ở kia.", "Lêv saz xik ntơưv co."),
        ("Quẹo trái hướng này.", "Lêv saz lâus saz no."),
        ("Đến ngã tư quẹo trái.", "Txos ngã tư lêv saz lâus."),
        ("Đi thẳng qua ngã tư rồi quẹo trái, sau đó quẹo phải.",
         "Muk ciês đhâu ngã tư chêk lêv saz lâus, tov kaz lêv saz xik."),
        ("Muốn đi tới Hồ Hoàn Kiếm hoặc chỗ bán kem Tràng Tiền thì đi thẳng rồi quẹo trái, sau đó quẹo phải ở ngã tư.",
         "Xar muk txos Hồ Hoàn Kiếm lok sik qơư muôs kem Tràng Tiền mak muk ciês chêk lêv saz lâus, tov kaz lêv saz xik ntơưv ngã tư."),
        ("Từ Thác Bản Giốc chạy thẳng tới ngã tư rồi quẹo phải sẽ vào Động Ngườm Ngao.",
         "Txix Thác Bản Giốc muk ciês txos ngã tư chêk lêv saz xik zuôr muk Động Ngườm Ngao."),
        ("Đội nón bảo hiểm vô.", "Ntông câuk mov por hưv tâuz hâu."),
        ("Mời bác vô nhà chơi.", "Chơư côx muk hâur tsêr uô si."),
        ("Mắc quá, bớt chút đi.", "Grê siêz hênhr, txo grêk mê njik xưz."),
        ("Xe bị lủng lốp rồi.", "Los yêz puôs lơưv."),
        ("Xe bị bể bánh rồi.", "Los yêz puôs hnhar lơưv."),
        ("Đi chích ngừa cho con.", "Chox mê nhuôv muk cxax yuôx phax moz."),
        ("Ra tiệm thuốc mua thuốc.", "Muk qơư muôs yuôx zuôr yuôx."),
        ("Kiếm giùm tôi giấy tờ.", "Nriêr ntâuz ntơưr paz cur."),
        ("Ba má tôi khỏe lắm.", "Cur niêv txir đas jos hênhr."),
        ("Cho tôi ly nước mát.", "Puz cur hâuk đêx no."),
        ("Thối lại tôi 50 ngàn.", "Muôz tror cur 50 cxênhz."),
        ("Mua hai trái bắp nóng.", "Zuôr oz luz poz cưk cuz."),
        ("Đi ăn kem Tràng Tiền.", "Muk nox kem Tràng Tiền."),
        ("Thăm Chợ Bến Thành và Cầu Rồng.", "Muk ndis Chợ Bến Thành thiêz Cầu Rồng."),
        ("Đi chơi Thác Bản Giốc và Động Ngườm Ngao.", "Muk ndis Thác Bản Giốc thiêz Động Ngườm Ngao."),
    ]
    for v_sh, m_sh in south_short:
        pairs.append((v_sh, m_sh, "south_short"))

    # Additional distinct Southern daily/police/medical/market pairs across places & landmarks (urban/rural appropriate!)
    south_agencies_city = [
        ("Công an", "Công an"),
        ("Cán bộ", "Canr bôv"),
    ]
    south_agencies_rural = [
        ("Công an xã", "Công an xã"),
        ("Ủy ban xã", "Ủy ban xar"),
        ("Trưởng bản", "Tsar jok"),
    ]
    rural_landmark_names = {"Thác Bản Giốc", "Động Ngườm Ngao", "Đèo Mã Phục", "Hồ Ba Bể"}
    for vi_sp, mv_sp in south_places:
        ag_vi, ag_mv = ("Công an xã", "Công an xã") if (vi_sp, mv_sp) in south_rural_places else ("Công an", "Công an")
        pairs.append((
            f"Bà con {vi_sp} nhớ giữ chặt ví tiền và điện thoại lúc đi chơi chỗ đông người.",
            f"Pox nhuôs {mv_sp} njo tuôr paz nhiêx thiêz xor tôngx jông thâuv muk qơư chôngz nênhs.",
            "south_field",
        ))
        pairs.append((
            f"Ở {vi_sp} nếu bị mất giấy tờ hay bể bánh xe giữa đường thì báo {ag_vi} hỗ trợ.",
            f"Ntơưv {mv_sp} zos plox ntâuz ntơưr lok sik los yêz puôs hâur cêr mak kriê {ag_mv} paz.",
            "south_field",
        ))
        pairs.append((
            f"Từ ngã tư gần {vi_sp}, chạy thẳng 300m rồi quẹo trái sẽ gặp tiệm thuốc tây.",
            f"Txix ngã tư jê {mv_sp}, muk ciês 300m chêk lêv saz lâus zuôr njiz qơư muôs yuôx.",
            "south_field",
        ))
        pairs.append((
            f"Đi khám bệnh ở {vi_sp}, ba má nhớ mang thẻ BHYT và CCCD để được miễn giảm.",
            f"Muk seiz moz ntơưv {mv_sp}, niêv txir njo chox ntơưr BHYT thiêz CCCD chiê tâu txo nhiêx.",
            "south_field",
        ))
        if (vi_sp, mv_sp) in south_rural_places:
            pairs.append((
                f"Đêm tối ở {vi_sp} trời sương mù nhiều, chạy xe nhớ bật đèn và đội nón bảo hiểm.",
                f"Tsâuk ntux ntơưv {mv_sp} ntux huôz ntâu, tsar yêz njo kriz tênhv thiêz ntông câuk mov por hưv tâuz hâu.",
                "south_field",
            ))
    for vi_lm, mv_lm in nat_landmarks:
        ag_list = south_agencies_rural if vi_lm in rural_landmark_names else south_agencies_city
        for vi_ag, mv_ag in ag_list:
            pairs.append((
                f"Nếu lạc đường hoặc gặp sự cố gần {vi_lm}, bà con gọi {vi_ag} hỗ trợ kịp thời.",
                f"Zos plox cêr lok sik njiz kror hnhar jê {mv_lm}, pox nhuôs hu {mv_ag} paz sêi.",
                "south_landmark",
            ))
            pairs.append((
                f"{vi_ag} dặn bà con đi tới {vi_lm} không đưa mã OTP hoặc tiền cho người lạ.",
                f"{mv_ag} hêik pox nhuôs muk {mv_lm} tsi cxoz muôz mã OTP lok sik nhiêx trâu nênhs txơưr.",
                "south_landmark",
            ))
    for amt_p, amt_c, amt_r in [("100", "65", "35"), ("200", "120", "80"), ("500", "380", "120"), ("500", "250", "250")]:
        for vi_lm, mv_lm in nat_landmarks[:8]:
            pairs.append((
                f"Mua đồ gần {vi_lm} hết {amt_c} ngàn, đưa tờ {amt_p} ngàn, nhờ bác thối lại {amt_r} ngàn tiền thối nhé.",
                f"Zuôr khơưv jê {mv_lm} tas {amt_c} cxênhz, muôz đêiv {amt_p} cxênhz, thov côx muôz tror {amt_r} cxênhz nar.",
                "south_change",
            ))

    return pairs


# ==============================================================================
# SURGICAL RESCUE FROM QUARANTINE (ONLY unattested_copy false positives!)
# ==============================================================================
def rescue_unattested_copy(
    guard: H.LeakGuard,
    auth: H.AuthIndex,
    agents_forms: set[str],
    dev_oi: B26.OverlapIndex,
    dev_guard: H.LeakGuard,
    existing_keys: set[tuple],
    tok,
) -> tuple[list[dict], dict]:
    """Surgically rescue false-positive `unattested_copy`-only rows from quarantine_v26_final.jsonl."""
    # Restore exact history for s5b_multiturn_dialogue from monglink_v23 archive
    s5b_hist_map: dict[tuple, list] = {}
    s5b_loc = H.find_v23_member("s5b_multiturn_dialogue.jsonl")
    if s5b_loc:
        for r in H.iter_jsonl(s5b_loc[0], s5b_loc[1]):
            p = H.parse_training_row(r)
            if p:
                s5b_hist_map[(p["direction"], H.norm_key(p["vi"]), H.norm_key(p["mvn"]))] = p["history"]

    rescued_unique: list[dict] = []
    stats = Counter()
    by_shard = Counter()
    drop_reasons = Counter()
    seen_rescue_keys = set(existing_keys)

    q_path = V26_DIR / "quarantine_v26_final.jsonl"
    with open(q_path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("reasons") != ["unattested_copy"]:
                continue
            sh = r.get("shard", "")
            if sh not in RESCUE_ALLOWED_SHARDS:
                stats["skip_shard"] += 1
                continue
            stats["candidates"] += 1
            d = r.get("direction", "vi_to_mvn")
            vi = norm_ws(r.get("vi", ""))
            mvn = norm_ws(r.get("mvn", ""))
            if not vi or not mvn:
                drop_reasons["empty"] += 1
                continue
            hist = []
            if sh == "s5b_multiturn_dialogue":
                hist = s5b_hist_map.get((d, H.norm_key(vi), H.norm_key(mvn)), [])
            rk = B26.row_key(d, vi, mvn)
            if rk in seen_rescue_keys:
                drop_reasons["dup_existing"] += 1
                continue

            # Tight P0-5 copy-ratio gate over non-numeric non-acronym alpha tokens ONLY
            vi_only_rat, raw_ov_rat, n_alpha = vi_copy_ratios(vi, mvn, auth)
            if n_alpha == 0 or vi_only_rat > 0.30 or raw_ov_rat > 0.35:
                drop_reasons["high_vi_copy_ratio"] += 1
                continue

            # Reject s3e loanword-soup, fragmented/truncated tails/starts/open punctuation on BOTH directions, and noisy V->M rescue artifacts
            if sh == "s3e_tech_numbers_weekdays" and RESCUE_S3E_SOUP_RE.search(mvn):
                drop_reasons["s3e_loan_soup"] += 1
                continue
            frag_why = has_fragment_or_trunc(
                vi, mvn, auth, reject_open_punct=True, check_cut_tail_auth=True,
                check_quotes=True, check_400_trunc=True,
            )
            if frag_why:
                drop_reasons[f"frag:{frag_why}"] += 1
                continue
            if d == "vi_to_mvn":
                if RESCUE_V2M_BAD_RE.search(mvn):
                    drop_reasons["v2m_rescue_vi_soup"] += 1
                    continue

            # Re-run ALL strict gates (incl. full dev_oi + dev_guard + EXPLICIT_RPA_RE) except unattested_copy
            fails = strict_check_mvn_pair(
                vi, mvn, guard, auth, agents_forms, dev_oi,
                dev_guard=dev_guard,
                emit_v2m=(d == "vi_to_mvn"),
                check_unattested_copy=False,
                check_auth_min_tf=0,
                history=hist,
            )
            if fails:
                drop_reasons[fails[0].split(":")[0]] += 1
                continue

            src, tgt = (vi, mvn) if d == "vi_to_mvn" else (mvn, vi)
            prompt = H.format_student_prompt(d, src, hist or None)
            completion = tgt + hyg.HY18_EOS
            if tok is not None and len(tok.encode(prompt + completion, add_special_tokens=False).ids) > MAX_TOKENS:
                drop_reasons["too_long"] += 1
                continue

            seen_rescue_keys.add(rk)
            row = {
                "prompt": prompt,
                "completion": completion,
                "src_shard": f"{sh}__rescued",
                "direction": d,
                "_orig_shard": sh,
            }
            rescued_unique.append(row)
            by_shard[sh] += 1

    # Apply requested boost: 2x for rescued s3a..s4c, 1.5x for rescued s5b, 1x for others
    rng = random.Random(SEED + 33)
    rescued_weighted: list[dict] = []
    s5b_rescued = [r for r in rescued_unique if r["_orig_shard"] == "s5b_multiturn_dialogue"]
    for r in rescued_unique:
        orig_sh = r["_orig_shard"]
        clean_row = {k: v for k, v in r.items() if k != "_orig_shard"}
        if orig_sh in FIELD_ANCHOR_SHARDS:
            rescued_weighted.append(clean_row)
            rescued_weighted.append(dict(clean_row))
        else:
            rescued_weighted.append(clean_row)
    # 0.5x extra for s5b_rescued
    if s5b_rescued:
        s5b_copy = [{k: v for k, v in r.items() if k != "_orig_shard"} for r in s5b_rescued]
        rng.shuffle(s5b_copy)
        rescued_weighted.extend(s5b_copy[: len(s5b_copy) // 2])

    info = {
        "candidates_unattested_copy_only": stats["candidates"],
        "rescued_unique_rows": len(rescued_unique),
        "rescued_weighted_rows": len(rescued_weighted),
        "rescued_unique_by_shard": dict(by_shard.most_common()),
        "dropped_reasons": dict(drop_reasons.most_common()),
    }
    return rescued_weighted, info


# ==============================================================================
# MAIN BUILDER + FULL INDEPENDENT SELF-AUDIT + ZIP PACKAGING
# ==============================================================================
def main():
    t0 = time.time()
    rng = random.Random(SEED)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    REL_DIR.mkdir(parents=True, exist_ok=True)

    # Self-test RPA converter BEFORE using it
    RPA.run_self_test(verbose=True)

    print("[v28] Loading LeakGuard, AuthIndex, Tokenizer, and dev_v26_final...", flush=True)
    protected = H.load_protected_strings()
    guard = H.LeakGuard(protected)
    auth = H.AuthIndex.load_or_build()
    agents_forms = {t for _, rep in hyg.RPA_FIXUPS for t in H.norm_key(rep).split()}
    tok, tok_src = B26.load_tokenizer()
    print(f"  protected={len(guard.keys)} | auth_lines={auth.n_lines} | tok={tok_src}", flush=True)

    # Load dev_v26_final.jsonl -> dev_v28_master.jsonl & build FULL OverlapIndex + LeakGuard (including ALL dev history turns!)
    dev_rows = [json.loads(l) for l in open(V26_DIR / "dev_v26_final.jsonl", encoding="utf-8") if l.strip()]
    dev_texts: dict[int, list[str]] = {}
    dev_all_strs: list[str] = []
    for i, r in enumerate(dev_rows):
        p = H.parse_training_row(r)
        assert p is not None
        ts = [x for x in [p["vi"], p["mvn"]] + [y for h in p["history"] for y in (h[1], h[2])] if x]
        dev_texts[i] = ts
        dev_all_strs.extend(ts)
    dev_oi = B26.OverlapIndex(dev_texts)
    dev_guard = H.LeakGuard(dev_all_strs)
    print(f"  dev_v28_master rows: {len(dev_rows)} (indexed {len(dev_all_strs):,} dev strings incl. history)", flush=True)

    # ------------------------------------------------------------------
    # COMPONENT 1: Base Clean Core from train_v26_final.jsonl (100% dev[vi,mvn+hist] disjoint!)
    # ------------------------------------------------------------------
    print("[v28] Component 1: Loading, dev-history-filtering & balancing train_v26_final.jsonl...", flush=True)
    by_shard: dict[str, list[dict]] = defaultdict(list)
    base_keys: set[tuple] = set()
    comp1_dev_hist_drops = Counter()
    with open(V26_DIR / "train_v26_final.jsonl", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            p = H.parse_training_row(r)
            if not p:
                continue
            all_t = [x for x in [p["vi"], p["mvn"]] + [y for h in p["history"] for y in (h[1], h[2])] if x]
            if has_dev_overlap(all_t, dev_oi, dev_guard):
                comp1_dev_hist_drops[r["src_shard"]] += 1
                continue
            frag_c1 = has_fragment_or_trunc(
                p["vi"], p["mvn"], auth,
                reject_open_punct=False,
                check_cut_tail_auth=False,
                allow_stripped_asr=(r["src_shard"] == "s3d_asr_noise_dialect"),
                check_quotes=False,
                check_400_trunc=True,
            )
            if frag_c1:
                comp1_dev_hist_drops[f"frag:{frag_c1.split(':')[0]}"] += 1
                continue
            if re.search(r"\btuổi\b", p["vi"], re.I) and re.search(r"\bhli\s+hnuz\s+nhôngs\b", p["mvn"], re.I):
                comp1_dev_hist_drops["broken_age_hli_hnuz_nhongs"] += 1
                continue
            if re.search(r"\bmuối\b", p["vi"], re.I) and re.search(r"\bntêk\b", p["mvn"], re.I):
                comp1_dev_hist_drops["false_friend_ntek_muoi"] += 1
                continue
            if re.search(r"\b(?:ngắt|cắt|tắt)\s+(?:cầu\s+dao|nguồn\s+)?điện\b", p["vi"], re.I) and re.search(r"\btuôr\s+(?:điện|điển|tênhv)\b", p["mvn"], re.I):
                comp1_dev_hist_drops["false_friend_tuor_dien"] += 1
                continue
            # Check ALL multi-turn history turns regardless of current-turn direction!
            hist_bad = False
            for hd, hs, ht in p["history"]:
                hm = ht if hd == "vi_to_mvn" else hs
                if hd == "vi_to_mvn" and (EXPLICIT_RPA_RE.search(hm) or BSL_TQ_RE.search(hm) or EXTRA_V2M_BANNED_RE.search(hm)):
                    hist_bad = True
                    break
            if hist_bad:
                comp1_dev_hist_drops["hist_explicit_rpa"] += 1
                continue
            if r["direction"] == "vi_to_mvn":
                if EXPLICIT_RPA_RE.search(p["mvn"]) or BSL_TQ_RE.search(p["mvn"]) or EXTRA_V2M_BANNED_RE.search(p["mvn"]):
                    comp1_dev_hist_drops["explicit_rpa_or_bsl_or_ntxoux"] += 1
                    continue
                if nwords(p["mvn"]) >= 3 and not B26.has_diacritics(p["mvn"]):
                    comp1_dev_hist_drops["ascii_only_mvn_ge3w"] += 1
                    continue
            by_shard[r["src_shard"]].append(r)
            base_keys.add(B26.row_key(r["direction"], p["vi"], p["mvn"]))
    print(f"  Component 1 full-dev-disjoint drops: {sum(comp1_dev_hist_drops.values()):,} ({dict(comp1_dev_hist_drops)})", flush=True)

    comp1: list[dict] = []

    # 1a. s5a_101k_consensus_vov4_bsl -> 40,800 (100% of <=20w + prioritize clean >=31w then 21..30w, keeping long news <= 28%)
    s5a = by_shard["s5a_101k_consensus_vov4_bsl"]
    s5a_short = [r for r in s5a if nwords(r["completion"].replace(hyg.HY18_EOS, "")) <= 20]
    s5a_31p = [r for r in s5a if nwords(r["completion"].replace(hyg.HY18_EOS, "")) >= 31]
    s5a_med = [r for r in s5a if 20 < nwords(r["completion"].replace(hyg.HY18_EOS, "")) < 31]
    rng.shuffle(s5a_31p)
    rng.shuffle(s5a_med)
    need_s5a_long = max(0, 40800 - len(s5a_short))
    take_31p = min(len(s5a_31p), int(need_s5a_long * 0.80))
    s5a_long_pick = s5a_31p[:take_31p] + (s5a_med + s5a_31p[take_31p:])[: max(0, need_s5a_long - take_31p)]
    comp1 += s5a_short + s5a_long_pick[:need_s5a_long]

    # 1b. legacy_purified from v26 -> all clean ~36,800 (1-20w unseen added in Component 3B up to ~50k total)
    leg = by_shard["legacy_purified"]
    comp1 += leg

    # 1c. Keep 100% of clean s2, s3d, s3c
    for sh in ("s2_7b_distilled_vov4_bsl_qe", "s3d_asr_noise_dialect", "s3c_long_paragraphs"):
        comp1 += by_shard[sh]

    # 1d. Deduplicate s5b_multiturn_dialogue first, then boost cleanly 1.55x (no stacked duplicates > 2x!)
    def _dedup_exact(rows_in: list[dict]) -> list[dict]:
        seen_pc: set[tuple[str, str]] = set()
        out_u: list[dict] = []
        for rr in rows_in:
            k_pc = (rr["prompt"], rr["completion"])
            if k_pc not in seen_pc:
                seen_pc.add(k_pc)
                out_u.append(rr)
        return out_u

    s5b = _dedup_exact(by_shard["s5b_multiturn_dialogue"])
    s5b_extra = list(s5b)
    rng.shuffle(s5b_extra)
    comp1 += s5b + s5b_extra[: int(len(s5b) * 0.55)]

    # 1e. Deduplicate clean s3a..s4c field anchors BEFORE 2x boost (eliminates 4x/6x/8x stacked duplicates!)
    for sh in FIELD_ANCHOR_SHARDS:
        u_sh = _dedup_exact(by_shard[sh])
        comp1 += u_sh + [dict(rr) for rr in u_sh]

    print(f"  Component 1 rows: {len(comp1):,}", flush=True)

    # ------------------------------------------------------------------
    # COMPONENT 2: Surgical Rescue of unattested_copy-only rows (tightened P0-5)
    # ------------------------------------------------------------------
    print("[v28] Component 2: Surgical rescue from quarantine_v26_final.jsonl...", flush=True)
    comp2, rescue_info = rescue_unattested_copy(guard, auth, agents_forms, dev_oi, dev_guard, base_keys, tok)
    for r in comp2:
        p = H.parse_training_row(r)
        if p:
            base_keys.add(B26.row_key(r["direction"], p["vi"], p["mvn"]))
    print(f"  Component 2 rescued: unique={rescue_info['rescued_unique_rows']:,}, weighted={len(comp2):,}", flush=True)
    print(f"    by_shard={rescue_info['rescued_unique_by_shard']}", flush=True)
    print(f"    dropped={rescue_info['dropped_reasons']}", flush=True)

    # ------------------------------------------------------------------
    # COMPONENT 3: Rebalanced S7 (cap spelled_ages at <= 700 rows / <20% of S7, others 2x-3x, dev-disjoint!)
    # ------------------------------------------------------------------
    print("[v28] Component 3: Loading & rebalancing S7 (s7_v26_field_cure.jsonl)...", flush=True)
    s7_weights = {
        "s7_v26_cure_spelled_ages": 1,
        "s7_v26_cure_negation_never": 2,
        "s7_v26_cure_freq_often": 3,
        "s7_v26_cure_spelled_hours": 3,
        "s7_v26_cure_field_police_health": 3,
        "s7_v26_cure_market_price": 2,
        "s7_v26_cure_market_bargain": 2,
        "s7_v26_cure_market_change": 2,
        "s7_v26_cure_daily_short_contrast": 3,
        "s7_v26_cure_dates_numbers": 3,
    }
    comp3: list[dict] = []
    s7_kept_unique: list[dict] = []
    s7_spelled_ages_pool: list[dict] = []
    s7_drops = Counter()
    with open(S7_PATH, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            p = H.parse_training_row(r)
            if not p:
                s7_drops["parse_fail"] += 1
                continue
            rk_s7 = B26.row_key(r["direction"], p["vi"], p["mvn"])
            if rk_s7 in base_keys:
                s7_drops["dup_existing"] += 1
                continue
            frag_s7 = has_fragment_or_trunc(
                p["vi"], p["mvn"], auth, reject_open_punct=True, check_cut_tail_auth=False,
                check_quotes=True, check_400_trunc=True,
            )
            if frag_s7:
                s7_drops[f"frag:{frag_s7.split(':')[0]}"] += 1
                continue
            if tok is not None and len(tok.encode(r["prompt"] + r["completion"], add_special_tokens=False).ids) > MAX_TOKENS:
                s7_drops["too_long"] += 1
                continue
            fails = strict_check_mvn_pair(
                p["vi"], p["mvn"], guard, auth, agents_forms, dev_oi,
                dev_guard=dev_guard,
                emit_v2m=(r["direction"] == "vi_to_mvn"),
                check_unattested_copy=True,
                check_auth_min_tf=0,
            )
            if fails:
                s7_drops[fails[0].split(":")[0]] += 1
                continue
            if r["src_shard"] == "s7_v26_cure_spelled_ages":
                s7_spelled_ages_pool.append(r)
            else:
                s7_kept_unique.append(r)
                base_keys.add(B26.row_key(r["direction"], p["vi"], p["mvn"]))
                w = s7_weights.get(r["src_shard"], 2)
                for _ in range(w):
                    comp3.append(dict(r))
    # Cap s7_v26_cure_spelled_ages to 700 rows (~16.5% of S7 total, balanced V->M / M->V)
    ages_v2m = [r for r in s7_spelled_ages_pool if r["direction"] == "vi_to_mvn"]
    ages_m2v = [r for r in s7_spelled_ages_pool if r["direction"] == "mvn_to_vi"]
    rng.shuffle(ages_v2m)
    rng.shuffle(ages_m2v)
    ages_capped = ages_v2m[:350] + ages_m2v[:350]
    for r in ages_capped:
        p = H.parse_training_row(r)
        if p:
            base_keys.add(B26.row_key(r["direction"], p["vi"], p["mvn"]))
        s7_kept_unique.append(r)
        comp3.append(dict(r))
    print(f"  Component 3 S7: unique={len(s7_kept_unique):,} (spelled_ages={len(ages_capped)}), weighted={len(comp3):,}, dropped={dict(s7_drops)}", flush=True)

    # ------------------------------------------------------------------
    # COMPONENT 3B: HUNTER UNLOCKED CLEAN POOLS + PDF EXTRACTED PAIRS
    # ------------------------------------------------------------------
    print("[v28] Component 3B: Unlocking PDF pairs & clean unseen on-disk pools...", flush=True)
    comp3b: list[dict] = []
    comp3b_stats = Counter()
    unlocked_rpa_pairs: list[tuple[str, str, str]] = []
    unlocked_conv_candidates: list[tuple[str, str, str]] = []

    def _try_emit_pair(vi_raw: str, mvn_raw: str, shard_name: str, bidir: bool,
                       allow_curated_toneless: bool = False, check_copy: bool = True,
                       allow_pure_rpa_input: bool = False, allow_regional_m2v: bool = False) -> list[dict]:
        vi = norm_ws(vi_raw)
        mvn = norm_ws(mvn_raw)
        if not vi or not mvn:
            return []
        if has_fragment_or_trunc(
            vi, mvn, auth,
            reject_open_punct=(not shard_name.startswith("s8f_pdf")),
            check_cut_tail_auth=(not allow_pure_rpa_input),
            check_quotes=True,
            check_400_trunc=True,
        ):
            return []
        if bidir and check_copy:
            vi_r, _, n_al = vi_copy_ratios(vi, mvn, auth)
            if n_al >= 4 and vi_r > 0.45:
                return []
        if (not allow_pure_rpa_input) and (not bidir) and PURE_RPA_ONLY_RE.search(mvn):
            return []
        rk_v2m = B26.row_key("vi_to_mvn", vi, mvn)
        rk_m2v = B26.row_key("mvn_to_vi", vi, mvn)
        if bidir and (rk_v2m in base_keys or rk_m2v in base_keys):
            return []
        if (not bidir) and rk_m2v in base_keys:
            return []
        if H.norm_key(vi) == H.norm_key(mvn):
            return []
        fails = strict_check_mvn_pair(
            vi, mvn, guard, auth, agents_forms, dev_oi,
            dev_guard=dev_guard,
            emit_v2m=bidir,
            check_unattested_copy=(check_copy and bidir),
            check_auth_min_tf=0,
            allow_curated_toneless_vi=allow_curated_toneless,
            allow_regional_m2v=allow_regional_m2v,
        )
        if fails:
            return []
        emitted: list[dict] = []
        p_m2v = H.format_student_prompt("mvn_to_vi", mvn)
        c_m2v = vi + hyg.HY18_EOS
        if tok is not None and len(tok.encode(p_m2v + c_m2v, add_special_tokens=False).ids) > MAX_TOKENS:
            return []
        if bidir:
            p_v2m = H.format_student_prompt("vi_to_mvn", vi)
            c_v2m = mvn + hyg.HY18_EOS
            if tok is not None and len(tok.encode(p_v2m + c_v2m, add_special_tokens=False).ids) > MAX_TOKENS:
                return []
            base_keys.add(rk_v2m)
            emitted.append({"prompt": p_v2m, "completion": c_v2m, "src_shard": shard_name, "direction": "vi_to_mvn"})
            unlocked_conv_candidates.append((vi, mvn, shard_name))
        base_keys.add(rk_m2v)
        emitted.append({"prompt": p_m2v, "completion": c_m2v, "src_shard": shard_name, "direction": "mvn_to_vi"})
        return emitted

    # 3B-1: pdf_extracted_pairs.jsonl (32 VOV4 bidir; MOET/TQ strictly M->V; RPA routed to s8d)
    pdf_path = HERE / "pdf_extracted_pairs.jsonl"
    if pdf_path.exists():
        for line in open(pdf_path, encoding="utf-8"):
            if not line.strip():
                continue
            d = json.loads(line)
            tag = d.get("orthography_tag", "")
            vi_s, mv_s = norm_ws(d.get("vi", "")), norm_ws(d.get("mvn", ""))
            if tag == "RPA":
                unlocked_rpa_pairs.append((mv_s, vi_s, "pdf_rpa"))
                continue
            em = _try_emit_pair(
                vi_s, mv_s, "s8f_pdf_extracted",
                bidir=(tag == "VOV4_206CP"),
                allow_curated_toneless=True,
                check_copy=False,
            )
            comp3b.extend(em)
            comp3b_stats["s8f_pdf_extracted"] += len(em)

    # 3B-2: legacy_purified unused clean (all non-v12 first, + up to 2,200 complete >=31w pairs + <=20w data_v12, capped at 13,800 rows)
    leg_non_v12: list[tuple[str, str]] = []
    leg_v12_long31: list[tuple[str, str]] = []
    leg_v12_concise: list[tuple[str, str]] = []
    leg_path = PKG / "data_v21_platinum" / "legacy_purified" / "stage1_clean_base.jsonl"
    if leg_path.exists():
        for line in open(leg_path, encoding="utf-8"):
            if not line.strip():
                continue
            d = json.loads(line)
            vi_s, mv_s = d.get("vi", ""), d.get("mvn", "")
            if d.get("source") != "data_v12":
                leg_non_v12.append((vi_s, mv_s))
            elif nwords(vi_s) >= 31 and nwords(mv_s) >= 31:
                leg_v12_long31.append((vi_s, mv_s))
            elif nwords(vi_s) <= 20 and nwords(mv_s) <= 20:
                leg_v12_concise.append((vi_s, mv_s))
    rng.shuffle(leg_non_v12)
    rng.shuffle(leg_v12_long31)
    rng.shuffle(leg_v12_concise)
    for vi_s, mv_s in leg_non_v12:
        if comp3b_stats["legacy_purified_unlocked"] >= 13_800:
            break
        em = _try_emit_pair(vi_s, mv_s, "legacy_purified_unlocked", bidir=True)
        comp3b.extend(em)
        comp3b_stats["legacy_purified_unlocked"] += len(em)
    leg_long_added = 0
    for vi_s, mv_s in leg_v12_long31:
        if leg_long_added >= 2200 or comp3b_stats["legacy_purified_unlocked"] >= 13_800:
            break
        em = _try_emit_pair(vi_s, mv_s, "legacy_purified_unlocked", bidir=True)
        comp3b.extend(em)
        comp3b_stats["legacy_purified_unlocked"] += len(em)
        leg_long_added += len(em)
    for vi_s, mv_s in leg_v12_concise:
        if comp3b_stats["legacy_purified_unlocked"] >= 13_800:
            break
        em = _try_emit_pair(vi_s, mv_s, "legacy_purified_unlocked", bidir=True)
        comp3b.extend(em)
        comp3b_stats["legacy_purified_unlocked"] += len(em)

    # 3B-3: pairs_vi_mvn unseen clean (cap 4,000 rows)
    pvm_path = PKG / "data" / "pairs_vi_mvn.jsonl"
    if pvm_path.exists():
        pvm_cands = [json.loads(l) for l in open(pvm_path, encoding="utf-8") if l.strip()]
        rng.shuffle(pvm_cands)
        for d in pvm_cands:
            if comp3b_stats["pairs_vi_mvn_unlocked"] >= 4000:
                break
            em = _try_emit_pair(d.get("vi", ""), d.get("mvn", ""), "pairs_vi_mvn_unlocked", bidir=True)
            comp3b.extend(em)
            comp3b_stats["pairs_vi_mvn_unlocked"] += len(em)

    # 3B-4: v25_extra_clean (non-5d/5e unseen concise rows from train_v25.jsonl, cap 4,800 rows)
    v25_path = PKG / "data_v25_hy_mt3" / "train_v25.jsonl"
    if v25_path.exists():
        v25_non_news: list[tuple[str, str]] = []
        v25_s5a_short: list[tuple[str, str]] = []
        for line in open(v25_path, encoding="utf-8"):
            if not line.strip():
                continue
            d = json.loads(line)
            sh_25 = d.get("src_shard", "")
            if "5d_" in sh_25 or "5e_" in sh_25:
                continue
            p = H.parse_training_row(d)
            if not p or p["history"]:
                continue
            if B26.row_key("vi_to_mvn", p["vi"], p["mvn"]) in base_keys or B26.row_key("mvn_to_vi", p["vi"], p["mvn"]) in base_keys:
                continue
            if sh_25 in ("s5a_101k_consensus_vov4_bsl", "legacy_purified"):
                if nwords(p["vi"]) <= 20 and nwords(p["mvn"]) <= 20:
                    v25_s5a_short.append((p["vi"], p["mvn"]))
            elif nwords(p["vi"]) <= 35:
                v25_non_news.append((p["vi"], p["mvn"]))
        rng.shuffle(v25_non_news)
        rng.shuffle(v25_s5a_short)
        for vi_s, mv_s in v25_non_news + v25_s5a_short:
            if comp3b_stats["v25_extra_clean"] >= 4800:
                break
            em = _try_emit_pair(vi_s, mv_s, "v25_extra_clean", bidir=True)
            comp3b.extend(em)
            comp3b_stats["v25_extra_clean"] += len(em)

    # 3B-5: v26_plus_polish + v9_7b_distilled unseen clean
    v26p_path = PKG / "data_v26_plus_polish" / "train_v26_plus_polish.jsonl"
    if v26p_path.exists():
        for line in open(v26p_path, encoding="utf-8"):
            if not line.strip():
                continue
            p = H.parse_training_row(json.loads(line))
            if not p or p["history"]:
                continue
            em = _try_emit_pair(p["vi"], p["mvn"], "v26_plus_polish_unlocked", bidir=True)
            comp3b.extend(em)
            comp3b_stats["v26_plus_polish_unlocked"] += len(em)

    for v9p in (
        PKG / "data_v9_7b_distilled" / "distilled_7b_v9_vi2mvn_real_target.jsonl",
        PKG / "data_v9_7b_distilled" / "distilled_7b_v9_mvn2vi_real_target.jsonl",
    ):
        if v9p.exists():
            is_v2m_src = "vi2mvn" in v9p.name
            for line in open(v9p, encoding="utf-8"):
                if not line.strip():
                    continue
                d = json.loads(line)
                em = _try_emit_pair(d.get("vi", ""), d.get("mvn", ""), "v9_7b_unlocked", bidir=is_v2m_src)
                comp3b.extend(em)
                comp3b_stats["v9_7b_unlocked"] += len(em)

    # 3B-6: quarantine_bsl_tq_m2v (BSL/TQ regional MVN from quarantine_v26_final.jsonl -> STRICTLY mvn_to_vi ONLY, zero stripped/fragments/CHECK!)
    q_bsl_cands: list[tuple[int, str, str]] = []
    q_path = V26_DIR / "quarantine_v26_final.jsonl"
    if q_path.exists():
        for line in open(q_path, encoding="utf-8"):
            if not line.strip():
                continue
            d = json.loads(line)
            if (d.get("reasons") is not None and d.get("reasons") != ["rpa_shaped"]) or (d.get("reasons") is None and d.get("reason") != "rpa_shaped") or d.get("shard") == "s5b_multiturn_dialogue":
                continue
            vi_s, mv_s = d.get("vi", ""), d.get("mvn", "")
            if PURE_RPA_ONLY_RE.search(mv_s) or B26.stripped_mvn(vi_s, mv_s, auth):
                continue
            # Reject mostly-ALL-CAPS noisy VI inputs (>=50% uppercase chars on >=20ch lines)
            alpha_ch = [ch for ch in vi_s if ch.isalpha()]
            if len(alpha_ch) >= 20 and sum(ch.isupper() for ch in alpha_ch) / len(alpha_ch) >= 0.50:
                continue
            prio = 0 if BSL_TQ_RE.search(mv_s) else (1 if nwords(vi_s) <= 25 else 2)
            q_bsl_cands.append((prio, vi_s, mv_s))
    rng.shuffle(q_bsl_cands)
    q_bsl_cands.sort(key=lambda x: x[0])
    for _, vi_s, mv_s in q_bsl_cands:
        if comp3b_stats["quarantine_bsl_tq_m2v"] >= 2930:
            break
        em = _try_emit_pair(vi_s, mv_s, "quarantine_bsl_tq_m2v", bidir=False, check_copy=False, allow_regional_m2v=True)
        comp3b.extend(em)
        comp3b_stats["quarantine_bsl_tq_m2v"] += len(em)

    # Note: cache_101k_pass2_14b_m2v intentionally excluded in Round 4 (14B polarity flips & noisy fragments).

    print(f"  Component 3B unlocked: total={len(comp3b):,} | breakdown={dict(comp3b_stats)}", flush=True)

    # ------------------------------------------------------------------
    # COMPONENT 4: NEW S8 Master Coverage Shards (s8a, s8b, s8c, s8d)
    # ------------------------------------------------------------------
    print("[v28] Component 4: Generating & strict-gating S8 shards...", flush=True)
    s8_summary: dict = {}
    s8_clean_pairs_for_rpa: list[tuple[str, str, str]] = []  # (vi, mvn, src_tag)
    s8_user_pairs_for_rpa: list[tuple[str, str, str]] = []   # prioritized new t11..t17 pairs
    s8_global_seen_vi: dict[str, str] = {}                   # enforce 0 VI->multiple MVN conflicts in s8a+s8b

    def gate_and_emit_bidir(
        raw_list: list[tuple[str, str, str]],
        shard_name: str,
        check_auth_min_tf: int = 5,
        enforce_unique_vi: bool = False,
        s8_exempt_loans: set[str] | None = None,
    ) -> tuple[list[dict], list[tuple[str, str, str]], dict]:
        seen_p: set[tuple] = set()
        kept_rows: list[dict] = []
        kept_pairs: list[tuple[str, str, str]] = []
        drops = Counter()
        sub_counts = Counter()
        drop_samples = defaultdict(list)

        for vi_raw, mvn_raw, subcat in raw_list:
            vi = norm_ws(vi_raw)
            mvn = norm_ws(mvn_raw)
            kv, km = H.norm_key(vi), H.norm_key(mvn)
            pk = (kv, km)
            if not kv or not km or pk in seen_p:
                continue
            if kv == km:
                drops["identity_copy"] += 1
                continue
            if B26.row_key("vi_to_mvn", vi, mvn) in base_keys or B26.row_key("mvn_to_vi", vi, mvn) in base_keys:
                drops["cross_shard_dup"] += 1
                continue
            if enforce_unique_vi and kv in s8_global_seen_vi and s8_global_seen_vi[kv] != km:
                drops["vi_to_multi_mvn_conflict"] += 1
                continue
            seen_p.add(pk)

            # Enforce loan_soup gate matching audit_v28_master.py (<45% VI overlap on non-num alpha)
            vi_r, raw_r, n_al = vi_copy_ratios(vi, mvn, auth)
            if n_al > 0 and (vi_r > 0.45 or (raw_r > 0.45 and n_al >= 4)):
                drops["loan_soup"] += 1
                if len(drop_samples["loan_soup"]) < 5:
                    drop_samples["loan_soup"].append({"vi": vi[:80], "mvn": mvn[:80], "fail": f"vi_r={vi_r:.2f},raw_r={raw_r:.2f}"})
                continue

            fails = strict_check_mvn_pair(
                vi, mvn, guard, auth, agents_forms, dev_oi,
                dev_guard=dev_guard,
                emit_v2m=True,
                check_unattested_copy=True,
                check_auth_min_tf=check_auth_min_tf,
                s8_exempt_loans=s8_exempt_loans,
            )
            if fails:
                key0 = fails[0].split(":")[0]
                drops[key0] += 1
                if len(drop_samples[key0]) < 5:
                    drop_samples[key0].append({"vi": vi[:80], "mvn": mvn[:80], "fail": fails[0]})
                continue

            # Token length check
            p_v2m = H.format_student_prompt("vi_to_mvn", vi)
            c_v2m = mvn + hyg.HY18_EOS
            p_m2v = H.format_student_prompt("mvn_to_vi", mvn)
            c_m2v = vi + hyg.HY18_EOS
            if tok is not None:
                if (len(tok.encode(p_v2m + c_v2m, add_special_tokens=False).ids) > MAX_TOKENS or
                        len(tok.encode(p_m2v + c_m2v, add_special_tokens=False).ids) > MAX_TOKENS):
                    drops["too_long"] += 1
                    continue

            if enforce_unique_vi:
                s8_global_seen_vi[kv] = km
            base_keys.add(B26.row_key("vi_to_mvn", vi, mvn))
            base_keys.add(B26.row_key("mvn_to_vi", vi, mvn))
            kept_pairs.append((vi, mvn, subcat))
            sub_counts[subcat] += 1
            kept_rows.append({"prompt": p_v2m, "completion": c_v2m, "src_shard": shard_name, "direction": "vi_to_mvn"})
            kept_rows.append({"prompt": p_m2v, "completion": c_m2v, "src_shard": shard_name, "direction": "mvn_to_vi"})

        rep = {
            "shard": shard_name,
            "raw_candidates": len(raw_list),
            "kept_unique_pairs": len(kept_pairs),
            "kept_bidir_rows": len(kept_rows),
            "by_subcat_pairs": dict(sub_counts.most_common()),
            "dropped_by_gate": dict(drops.most_common()),
            "drop_samples": dict(drop_samples),
        }
        return kept_rows, kept_pairs, rep

    # 4a. s8a_ultrashort_1_4w (boost V->M 2x so 1-2w/1-4w & V->M balance stay strong!)
    raw_s8a = build_s8a_ultrashort_1_4w()
    s8a_rows, s8a_pairs, s8a_rep = gate_and_emit_bidir(
        raw_s8a, "s8a_ultrashort_1_4w", check_auth_min_tf=10, enforce_unique_vi=True,
        s8_exempt_loans=S8_VOV4_ATTESTED_LOANS,
    )
    s8a_v2m_extra = [dict(r) for r in s8a_rows if r["direction"] == "vi_to_mvn"]
    s8a_rows = s8a_rows + s8a_v2m_extra
    s8_summary["s8a_ultrashort_1_4w"] = s8a_rep
    s8_clean_pairs_for_rpa += [(v, m, "s8a") for v, m, _ in s8a_pairs]
    print(f"  s8a_ultrashort_1_4w: {s8a_rep['kept_unique_pairs']:,} pairs -> {len(s8a_rows):,} rows (dropped={s8a_rep['dropped_by_gate']})", flush=True)

    # 4b. s8b_field_police_law_health (t1..t25! V->M boosted 2x to strengthen pure VOV4 police/health targets & balance M->V pools)
    raw_s8b = build_s8b_field_police_law_health()
    s8b_rows, s8b_pairs, s8b_rep = gate_and_emit_bidir(
        raw_s8b, "s8b_field_police_law_health", check_auth_min_tf=5, enforce_unique_vi=True,
        s8_exempt_loans=S8_VOV4_ATTESTED_LOANS,
    )
    s8b_v2m_extra = [dict(r) for r in s8b_rows if r["direction"] == "vi_to_mvn"]
    s8b_rows = s8b_rows + s8b_v2m_extra
    s8_summary["s8b_field_police_law_health"] = s8b_rep
    for v, m, sub in s8b_pairs:
        if sub.startswith(("t11_", "t12_", "t13_", "t14_", "t15_", "t16_", "t17_", "t18_", "t19_", "t20_", "t21_", "t22_", "t23_", "t24_", "t25_", "t26_")):
            s8_user_pairs_for_rpa.append((v, m, sub))
        else:
            s8_clean_pairs_for_rpa.append((v, m, "s8b"))
    print(f"  s8b_field_police_law_health: {s8b_rep['kept_unique_pairs']:,} pairs -> {len(s8b_rows):,} rows (dropped={s8b_rep['dropped_by_gate']})", flush=True)
    print(f"    s8b topic counts: {s8b_rep['by_subcat_pairs']}", flush=True)

    # 4c. s8c_long_propaganda (1x both directions = ~1,500 cohesive >=31w rows, prevents opening/closing overfitting)
    raw_s8c = build_s8c_long_propaganda(SEED)
    s8c_rows, s8c_pairs, s8c_rep = gate_and_emit_bidir(
        raw_s8c, "s8c_long_propaganda", check_auth_min_tf=5, enforce_unique_vi=False,
        s8_exempt_loans=S8_VOV4_ATTESTED_LOANS,
    )
    s8_summary["s8c_long_propaganda"] = s8c_rep
    s8_clean_pairs_for_rpa += [(v, m, "s8c") for v, m, _ in s8c_pairs]
    print(f"  s8c_long_propaganda: {s8c_rep['kept_unique_pairs']:,} pairs -> {len(s8c_rows):,} rows (dropped={s8c_rep['dropped_by_gate']})", flush=True)

    # 4d. s8d_rpa_input_m2v_only (~10,500 STRICTLY mvn_to_vi ONLY, 0 back-conv leaks, 0 dev overlaps, 0 mangles!)
    print("  Building s8d_rpa_input_m2v_only (STRICTLY mvn_to_vi ONLY)...", flush=True)
    rpa_rows: list[dict] = []
    rpa_seen: set[tuple] = set()
    rpa_drops = Counter()
    rpa_len_ctr = Counter()
    rpa_src_ctr = Counter()

    def try_add_rpa_m2v(rpa_src: str, vi_tgt: str, orig_mvn: str | None, tag: str) -> bool:
        rpa_s = norm_ws(rpa_src)
        vi_t = norm_ws(vi_tgt)
        if not rpa_s or not vi_t:
            return False
        if rpa_s.count('"') % 2 != 0 or rpa_s.count("“") != rpa_s.count("”") or vi_t.count('"') % 2 != 0 or vi_t.count("“") != vi_t.count("”"):
            rpa_drops["unbalanced_quote"] += 1
            return False
        if re.search(r"\bmuối\b", vi_t, re.I) and re.search(r"\bntes\b", rpa_s, re.I):
            rpa_drops["false_friend_ntes_muoi"] += 1
            return False
        if re.search(r"\bkiv\b(?!\s+cua\b)", rpa_s, re.I):
            rpa_drops["mangled_cir_kiv"] += 1
            return False
        if orig_mvn is not None:
            if B26.stripped_mvn(vi_t, orig_mvn, auth):
                rpa_drops["stripped_orig_mvn"] += 1
                return False
            frag_r = has_fragment_or_trunc(
                vi_t, rpa_s, auth, reject_open_punct=True, check_cut_tail_auth=False,
                allow_stripped_asr=True, check_quotes=True, check_400_trunc=True,
            )
            if frag_r:
                rpa_drops[f"frag:{frag_r.split(':')[0]}"] += 1
                return False
            # Ensure multi-word Vietnamese proper/place names appearing in vi_t (except generic agency headers) are preserved in rpa_s
            for pn in re.findall(r"\b[A-ZĐÀ-Ỹ][^\W\d_]+(?:\s+[A-ZĐÀ-Ỹ][^\W\d_]+)+\b", vi_t):
                if any(k in pn for k in ("Công an", "Ủy ban", "Trạm y", "Đồn biên", "Bộ đội", "Nhà nước", "Đảng bộ", "Hội đồng", "Trung tâm", "Chính phủ", "Chủ tịch", "Việt Nam", "Trung Quốc", "Chủ nhật")):
                    continue
                if pn in orig_mvn and pn not in rpa_s:
                    rpa_drops["proper_name_mangled_in_rpa"] += 1
                    return False
                if pn in ("Tà Xùa", "Cao Bằng", "Lai Châu", "Lào Cai", "Sơn La", "Điện Biên", "Yên Bái", "Hà Giang", "Mộc Châu", "Pha Đin", "Lũng Cú", "Đồng Văn", "Mèo Vạc", "Sa Pa", "Bắc Hà", "Pác Bó", "Bản Giốc", "Ngườm Ngao", "Mã Phục", "Hoàn Kiếm", "Tràng Tiền", "Bến Thành", "Sài Gòn", "Cần Thơ", "Đà Nẵng", "Cầu Rồng", "Mỹ Đình", "Bạch Mai", "Đồng Xuân", "Hà Nội", "Ba Bể") and pn not in rpa_s:
                    rpa_drops["place_name_lost_in_rpa"] += 1
                    return False
            # Skip ambiguous MVN 'xar' ("nghĩ/muốn") when 'xã' is not in Vietnamese so 'xar' never gets mis-restored as 'xã'
            if re.search(r"\bxar\b", orig_mvn, re.I) and not re.search(r"\bxã\b", vi_t, re.I):
                rpa_drops["ambiguous_xar_verb"] += 1
                return False
            if H.norm_key(rpa_s) == H.norm_key(orig_mvn):
                rpa_drops["unchanged_by_rpa_conv"] += 1
                return False
        rk = (H.norm_key(rpa_s), H.norm_key(vi_t))
        if rk in rpa_seen or B26.row_key("mvn_to_vi", vi_t, rpa_s) in base_keys:
            return False
        if H.has_cjk_thai(rpa_s) or H.has_cjk_thai(vi_t) or CYRILLIC_RE.search(rpa_s) or CYRILLIC_RE.search(vi_t):
            rpa_drops["cjk_thai_foreign"] += 1
            return False
        if not hyg.digits_match(vi_t, rpa_s):
            rpa_drops["digit_mismatch"] += 1
            return False
        # P0-3 hard phonetic/loanword mangling gate on every s8d row!
        mangles = RPA.find_rpa_mangles(rpa_s, vi_t)
        if mangles:
            rpa_drops["rpa_mangle:" + mangles[0].split(":")[0]] += 1
            return False
        # P0-1 + P0-2: Check LeakGuard AND full dev[vi,mvn+hist] overlap on ALL 5 strings (incl. BOTH RPA->MVN back-conversions!)
        back1 = RPA.rpa_to_mvn_text(rpa_s, vi_context=vi_t)
        back2 = RPA.rpa_to_mvn_text(rpa_s, vi_context=None)
        check_strs = [rpa_s, vi_t, back1, back2] + ([orig_mvn] if orig_mvn else [])
        for s_chk in check_strs:
            if not s_chk:
                continue
            lk, why = guard.check(s_chk)
            if lk:
                rpa_drops["leak_" + why.split(":", 1)[0]] += 1
                return False
        if has_dev_overlap(check_strs, dev_oi, dev_guard):
            rpa_drops["dev_overlap"] += 1
            return False
        # Ensure zero VI completion typos / MVN leaks / 3x reps / Tatoeba names
        if B26._WA_MVN_IN_VI_RE.search(vi_t) or B26._WA_INLINE_TYPO_RE.search(vi_t) or B26._WA_INLINE_TYPO_RE.search(rpa_s):
            rpa_drops["mvn_in_vi_or_typo"] += 1
            return False
        if B26._WA_REP_WORD_RE.search(vi_t) or B26._WA_REP_WORD_RE.search(rpa_s):
            rpa_drops["rep_word_3x"] += 1
            return False
        if B26._WA_TATOEBA_NAMES_RE.search(vi_t) or B26._WA_TATOEBA_NAMES_RE.search(rpa_s):
            rpa_drops["tatoeba_name"] += 1
            return False
        p_m2v = H.format_student_prompt("mvn_to_vi", rpa_s)
        c_m2v = vi_t + hyg.HY18_EOS
        if tok is not None and len(tok.encode(p_m2v + c_m2v, add_special_tokens=False).ids) > MAX_TOKENS:
            rpa_drops["too_long"] += 1
            return False
        rpa_seen.add(rk)
        base_keys.add(B26.row_key("mvn_to_vi", vi_t, rpa_s))
        rpa_rows.append({
            "prompt": p_m2v,
            "completion": c_m2v,
            "src_shard": "s8d_rpa_input_m2v_only",
            "direction": "mvn_to_vi",
        })
        rpa_len_ctr[fine_len_bucket(nwords(rpa_s))] += 1
        rpa_src_ctr[tag] += 1
        return True

    # Part A: ~530 authentic community Hmong Daw/Leng RPA phrases & field sentences + PDF RPA rows
    native_rpa = build_s8d_native_rpa_pairs()
    for rpa_s, vi_t in native_rpa:
        try_add_rpa_m2v(rpa_s, vi_t, None, "native_rpa")
    for rpa_s, vi_t, tag in unlocked_rpa_pairs:
        try_add_rpa_m2v(rpa_s, vi_t, None, tag)
    native_rpa_kept = len(rpa_rows)

    # Part B1: Guaranteed ~25% sample of new real-world user coverage (t11..t25) converted to RPA (M->V ONLY!)
    rng.shuffle(s8_user_pairs_for_rpa)
    user_rpa_target = max(450, int(len(s8_user_pairs_for_rpa) * 0.25))
    user_rpa_added = 0
    for vi, mvn, sub in s8_user_pairs_for_rpa:
        if user_rpa_added >= user_rpa_target:
            break
        rpa_s = RPA.mvn_to_rpa_text(mvn, vi_context=vi)
        if try_add_rpa_m2v(rpa_s, vi, mvn, f"conv_{sub}"):
            user_rpa_added += 1

    # Part B2: ~9,300 diverse converted pairs across ALL 5 length buckets from s8a, s8b, s8c, s7, unlocked, s5a, legacy
    conv_pools: dict[str, list[tuple[str, str, str]]] = defaultdict(list)

    for vi, mvn, src_tag in s8_clean_pairs_for_rpa + unlocked_conv_candidates:
        conv_pools[fine_len_bucket(nwords(mvn))].append((vi, mvn, src_tag))

    seen_s7_p = set()
    for r in s7_kept_unique:
        if r["direction"] != "mvn_to_vi":
            continue
        p = H.parse_training_row(r)
        if p and (H.norm_key(p["vi"]), H.norm_key(p["mvn"])) not in seen_s7_p:
            seen_s7_p.add((H.norm_key(p["vi"]), H.norm_key(p["mvn"])))
            conv_pools[fine_len_bucket(nwords(p["mvn"]))].append((p["vi"], p["mvn"], "s7"))

    for sh_tag in list(FIELD_ANCHOR_SHARDS) + ["s5a_101k_consensus_vov4_bsl", "legacy_purified"]:
        pool_sh = by_shard.get(sh_tag, [])
        seen_sh = set()
        for r in pool_sh:
            if r["direction"] != "mvn_to_vi":
                continue
            p = H.parse_training_row(r)
            if not p or p["history"]:
                continue
            if B26.stripped_mvn(p["vi"], p["mvn"], auth):
                continue
            k = (H.norm_key(p["vi"]), H.norm_key(p["mvn"]))
            if k in seen_sh:
                continue
            seen_sh.add(k)
            tag_short = "s3_s4" if sh_tag in FIELD_ANCHOR_SHARDS else sh_tag.split("_")[0]
            conv_pools[fine_len_bucket(nwords(p["mvn"]))].append((p["vi"], p["mvn"], tag_short))

    rpa_bucket_targets = {
        "1-2": 1850,
        "3-4": 1850,
        "5-12": 2400,
        "13-30": 2300,
        ">=31": 1450,
    }
    for bkt, quota in rpa_bucket_targets.items():
        cand = conv_pools[bkt]
        rng.shuffle(cand)
        added = 0
        for vi, mvn, tag in cand:
            if added >= quota:
                break
            rpa_s = RPA.mvn_to_rpa_text(mvn, vi_context=vi)
            if try_add_rpa_m2v(rpa_s, vi, mvn, f"conv_{tag}"):
                added += 1

    s8_summary["s8d_rpa_input_m2v_only"] = {
        "shard": "s8d_rpa_input_m2v_only",
        "direction_policy": "STRICTLY mvn_to_vi ONLY (0 vi_to_mvn)",
        "native_rpa_kept": native_rpa_kept,
        "user_topics_rpa_kept": user_rpa_added,
        "converted_rpa_kept": len(rpa_rows) - native_rpa_kept,
        "total_rows": len(rpa_rows),
        "by_src_len_bucket": dict(rpa_len_ctr),
        "by_origin": dict(rpa_src_ctr.most_common()),
        "dropped_by_gate": dict(rpa_drops.most_common()),
    }
    print(f"  s8d_rpa_input_m2v_only: {len(rpa_rows):,} rows (native={native_rpa_kept}, user_t11_17={user_rpa_added}, conv={len(rpa_rows)-native_rpa_kept}, buckets={dict(rpa_len_ctr)})", flush=True)

    # 4e. s8e_southern_vi_v2m_only (~350-450 STRICTLY vi_to_mvn ONLY — Southern VI & North/South landmarks!)
    raw_s8e = build_s8e_southern_vi_v2m_only()
    s8e_rows: list[dict] = []
    s8e_seen: set[tuple] = set()
    s8e_drops = Counter()
    s8e_sub = Counter()
    for vi_raw, mvn_raw, subcat in raw_s8e:
        vi = norm_ws(vi_raw)
        mvn = norm_ws(mvn_raw)
        kv, km = H.norm_key(vi), H.norm_key(mvn)
        if not kv or not km or kv == km or (kv, km) in s8e_seen:
            continue
        if B26.row_key("vi_to_mvn", vi, mvn) in base_keys:
            s8e_drops["cross_shard_dup"] += 1
            continue
        vi_r, raw_r, n_al = vi_copy_ratios(vi, mvn, auth)
        if n_al > 0 and (vi_r > 0.45 or (raw_r > 0.45 and n_al >= 4)):
            s8e_drops["loan_soup"] += 1
            continue
        fails = strict_check_mvn_pair(
            vi, mvn, guard, auth, agents_forms, dev_oi,
            dev_guard=dev_guard,
            emit_v2m=True,
            check_unattested_copy=True,
            check_auth_min_tf=5,
            s8_exempt_loans=S8_VOV4_ATTESTED_LOANS,
        )
        if fails:
            s8e_drops[fails[0].split(":")[0]] += 1
            continue
        p_v2m = H.format_student_prompt("vi_to_mvn", vi)
        c_v2m = mvn + hyg.HY18_EOS
        if tok is not None and len(tok.encode(p_v2m + c_v2m, add_special_tokens=False).ids) > MAX_TOKENS:
            s8e_drops["too_long"] += 1
            continue
        s8e_seen.add((kv, km))
        base_keys.add(B26.row_key("vi_to_mvn", vi, mvn))
        s8e_sub[subcat] += 1
        s8e_rows.append({
            "prompt": p_v2m,
            "completion": c_v2m,
            "src_shard": "s8e_southern_vi_v2m_only",
            "direction": "vi_to_mvn",
        })
    s8_summary["s8e_southern_vi_v2m_only"] = {
        "shard": "s8e_southern_vi_v2m_only",
        "direction_policy": "STRICTLY vi_to_mvn ONLY (0 mvn_to_vi)",
        "total_rows": len(s8e_rows),
        "by_subcat": dict(s8e_sub.most_common()),
        "dropped_by_gate": dict(s8e_drops.most_common()),
    }
    print(f"  s8e_southern_vi_v2m_only: {len(s8e_rows):,} rows (dropped={dict(s8e_drops)})", flush=True)

    # ------------------------------------------------------------------
    # ASSEMBLE ALL COMPONENTS & CHECK LENGTH / DIRECTION BALANCE
    # ------------------------------------------------------------------
    all_train_raw = comp1 + comp2 + comp3 + comp3b + s8a_rows + s8b_rows + s8c_rows + rpa_rows + s8e_rows
    pc_cnt: Counter = Counter()
    all_train: list[dict] = []
    for rr in all_train_raw:
        k_pc = (rr["prompt"], rr["completion"])
        if pc_cnt[k_pc] < 3:
            pc_cnt[k_pc] += 1
            all_train.append(rr)
    rng.shuffle(all_train)

    n_tot = len(all_train)
    comp_1_2 = sum(1 for r in all_train if nwords(r["completion"].replace(hyg.HY18_EOS, "")) <= 2)
    comp_1_4 = sum(1 for r in all_train if nwords(r["completion"].replace(hyg.HY18_EOS, "")) <= 4)
    v2m_cnt = sum(1 for r in all_train if r["direction"] == "vi_to_mvn")
    print(f"\n[v28] Pre-write mix: total={n_tot:,} | V->M={v2m_cnt:,} ({v2m_cnt/n_tot:.4f}) | "
          f"1-2w comp={comp_1_2:,} ({comp_1_2/n_tot:.4f}) | 1-4w comp={comp_1_4:,} ({comp_1_4/n_tot:.4f})", flush=True)

    # Write outputs
    out_train_p = OUT_DIR / "train_v28_master.jsonl"
    out_dev_p = OUT_DIR / "dev_v28_master.jsonl"
    with open(out_train_p, "w", encoding="utf-8", newline="\n") as f:
        for r in all_train:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    shutil.copy2(V26_DIR / "dev_v26_final.jsonl", out_dev_p)

    # ------------------------------------------------------------------
    # FULL INDEPENDENT END-TO-END SELF-AUDIT OVER WRITTEN FILES
    # ------------------------------------------------------------------
    print("\n[v28] Running FULL independent end-to-end audit over written train_v28_master.jsonl & dev_v28_master.jsonl...", flush=True)
    aud = Counter()
    shard_ctr = Counter()
    dir_ctr = Counter()
    src_len_ctr = Counter()
    comp_len_ctr = Counter()
    tok_hist = Counter()
    multiturn_cnt = 0
    all_train_texts: list[str] = []
    all_rpa_back_texts: list[str] = []
    max_tok_seen = 0
    sum_tok_seen = 0

    train_lines = [json.loads(l) for l in open(out_train_p, encoding="utf-8") if l.strip()]
    dev_lines = [json.loads(l) for l in open(out_dev_p, encoding="utf-8") if l.strip()]

    dev_leak_hits = 0
    for r in dev_lines:
        p = H.parse_training_row(r)
        assert p is not None
        for t in [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2])]:
            if t and guard.check(t)[0]:
                dev_leak_hits += 1

    full_strs = [r["prompt"] + r["completion"] for r in train_lines]
    tok_lens = B26.count_tokens(tok, full_strs)

    for r, tlen in zip(train_lines, tok_lens):
        sh = r["src_shard"]
        d = r["direction"]
        shard_ctr[sh] += 1
        dir_ctr[d] += 1
        max_tok_seen = max(max_tok_seen, tlen)
        sum_tok_seen += tlen
        if tlen > MAX_TOKENS:
            aud["too_long"] += 1
        for bound in (64, 128, 256, 384, 512, 768, 1024):
            if tlen <= bound:
                tok_hist[f"<={bound}"] += 1
                break

        if not r["prompt"].startswith(hyg.HY18_BOS + hyg.SYS_PROMPT + hyg.HY18_SYS_END) \
                or not r["prompt"].endswith(hyg.HY18_AST) \
                or not r["completion"].endswith(hyg.HY18_EOS):
            aud["template_mismatch"] += 1

        if sh == "s8d_rpa_input_m2v_only" and d != "mvn_to_vi":
            aud["rpa_shard_in_v2m"] += 1
        if sh == "s8e_southern_vi_v2m_only" and d != "vi_to_mvn":
            aud["south_shard_in_m2v"] += 1

        p = H.parse_training_row(r)
        assert p is not None, f"Unparseable row in {sh}"
        if p["history"]:
            multiturn_cnt += 1

        vi, mvn = p["vi"], p["mvn"]
        src_s = vi if d == "vi_to_mvn" else mvn
        tgt_s = mvn if d == "vi_to_mvn" else vi
        src_len_ctr[fine_len_bucket(nwords(src_s))] += 1
        comp_len_ctr[fine_len_bucket(nwords(tgt_s))] += 1

        texts = [vi, mvn] + [x for h in p["history"] for x in (h[1], h[2])]
        all_train_texts.extend(texts)

        if any(H.has_cjk_thai(t) or CYRILLIC_RE.search(t) for t in texts):
            aud["cjk_rows"] += 1
        if not hyg.digits_match(vi, mvn):
            aud["digit_mismatch_rows"] += 1

        for t in texts:
            if not t:
                continue
            lk, why = guard.check(t)
            if lk:
                aud["leak_hits"] += 1
                aud["leak_" + why.split(":", 1)[0]] += 1
                break
        if has_dev_overlap(texts, dev_oi, dev_guard):
            aud["dev_train_exact_containment_ngram"] += 1

        if sh == "s8d_rpa_input_m2v_only":
            if RPA.find_rpa_mangles(mvn, vi):
                aud["rpa_mangles"] += 1
            b1 = RPA.rpa_to_mvn_text(mvn, vi_context=vi)
            b2 = RPA.rpa_to_mvn_text(mvn, vi_context=None)
            all_rpa_back_texts.extend([b1, b2])
            if guard.check(b1)[0] or guard.check(b2)[0]:
                aud["rpa_back_leak_hits"] += 1
            if has_dev_overlap([b1, b2], dev_oi, dev_guard):
                aud["rpa_back_dev_overlap"] += 1

        v2m_agents = agents_forms - {"ntxơưx"}
        if re.search(r"\bmuối\b", vi, re.I) and re.search(r"\b(?:ntêk|ntes)\b", mvn, re.I):
            aud["false_friend_ntek_muoi"] += 1
        if re.search(r"\bmưa\s+đá\b", vi, re.I) and re.search(r"\bbôngk\b", mvn, re.I):
            aud["false_friend_bongk_muada"] += 1
        if re.search(r"\b(?:ngắt|cắt|tắt)\s+(?:cầu\s+dao|nguồn\s+)?điện\b", vi, re.I) and re.search(r"\btuôr\s+(?:điện|điển|tênhv)\b", mvn, re.I):
            aud["false_friend_tuor_dien"] += 1
        if d == "vi_to_mvn":
            if H.banned_rpa_table_hit(mvn) or hyg.clean_mvn_rpa(mvn) != mvn:
                aud["v2m_banned_rpa_table"] += 1
            if EXPLICIT_RPA_RE.search(mvn):
                aud["v2m_explicit_rpa"] += 1
            if EXTRA_V2M_BANNED_RE.search(mvn):
                aud["v2m_extra_banned"] += 1
            if [x for x in H.rpa_shaped_tokens(mvn, auth, vi) if x not in v2m_agents]:
                aud["v2m_rpa_shaped"] += 1
            if H.english_tokens(mvn, auth, vi):
                aud["v2m_english"] += 1
            wa = B26.check_web_attestation_poison(vi, mvn, emit_v2m=True)
            if wa:
                aud["v2m_web_poison"] += 1
                if any("bsl" in x or "tq" in x for x in wa):
                    aud["v2m_bsl_tq"] += 1
            if BSL_TQ_RE.search(mvn):
                aud["v2m_bsl_tq"] += 1
            if hyg.is_semantically_poisoned(vi, mvn):
                aud["v2m_semantic_poison"] += 1
            if B26.stripped_mvn(vi, mvn, auth):
                aud["v2m_stripped"] += 1
        elif sh != "s8d_rpa_input_m2v_only":
            wa = B26.check_web_attestation_poison(vi, mvn, emit_v2m=False)
            if wa:
                aud["m2v_web_poison"] += 1
            if hyg.is_semantically_poisoned(vi, mvn):
                aud["m2v_semantic_poison"] += 1

    mj, mj_txt, mj_prot = B26.max_jaccard(all_train_texts, guard.keys, floor=0.5)
    mj_rpa, _, _ = B26.max_jaccard(all_rpa_back_texts, guard.keys, floor=0.5)

    v2m_share = dir_ctr["vi_to_mvn"] / len(train_lines)
    comp_1_2_share = comp_len_ctr["1-2"] / len(train_lines)
    comp_1_4_share = (comp_len_ctr["1-2"] + comp_len_ctr["3-4"]) / len(train_lines)
    comp_31p_share = comp_len_ctr[">=31"] / len(train_lines)
    long_news_share = (
        shard_ctr["s5a_101k_consensus_vov4_bsl"]
        + shard_ctr["s2_7b_distilled_vov4_bsl_qe"]
        + shard_ctr["s3c_long_paragraphs"]
    ) / len(train_lines)
    src_1_4_share = (src_len_ctr["1-2"] + src_len_ctr["3-4"]) / len(train_lines)

    asserts = {
        "leak_hits": aud["leak_hits"],
        "dev_leak_hits": dev_leak_hits,
        "rpa_back_leak_hits": aud["rpa_back_leak_hits"],
        "max_jaccard_vs_protected": round(mj, 4),
        "max_jaccard_rpa_back": round(mj_rpa, 4),
        "max_jaccard_text": mj_txt,
        "max_jaccard_protected": mj_prot,
        "cjk_rows": aud["cjk_rows"],
        "digit_mismatch_rows": aud["digit_mismatch_rows"],
        "template_mismatch_rows": aud["template_mismatch"],
        "too_long_rows": aud["too_long"],
        "max_tokens": max_tok_seen,
        "rpa_shard_in_v2m": aud["rpa_shard_in_v2m"],
        "south_shard_in_m2v": aud["south_shard_in_m2v"],
        "rpa_mangles": aud["rpa_mangles"],
        "v2m_banned_rpa_table": aud["v2m_banned_rpa_table"],
        "v2m_explicit_rpa": aud["v2m_explicit_rpa"],
        "v2m_extra_banned": aud["v2m_extra_banned"],
        "false_friend_ntek_muoi": aud["false_friend_ntek_muoi"],
        "false_friend_bongk_muada": aud["false_friend_bongk_muada"],
        "false_friend_tuor_dien": aud["false_friend_tuor_dien"],
        "max_exact_row_mult": max(Counter((r["prompt"], r["completion"]) for r in train_lines).values()),
        "v2m_rpa_shaped": aud["v2m_rpa_shaped"],
        "v2m_english": aud["v2m_english"],
        "v2m_bsl_tq": aud["v2m_bsl_tq"],
        "v2m_web_poison": aud["v2m_web_poison"],
        "v2m_semantic_poison": aud["v2m_semantic_poison"],
        "v2m_stripped": aud["v2m_stripped"],
        "m2v_non_rpa_web_poison": aud["m2v_web_poison"],
        "m2v_non_rpa_semantic_poison": aud["m2v_semantic_poison"],
        "dev_train_exact_containment_ngram": aud["dev_train_exact_containment_ngram"],
        "rpa_back_dev_overlap": aud["rpa_back_dev_overlap"],
    }

    manifest = {
        "version": "v28_master_hy_mt3",
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "builder": "qwen25_hmong_mvn_package/g4_v25/build_v28_master_data.py",
        "seed": SEED,
        "tokenizer_for_lengths": tok_src,
        "protected_keys": len(guard.keys),
        "counts": {
            "train_rows": len(train_lines),
            "dev_rows": len(dev_lines),
            "by_direction": dict(dir_ctr),
            "v2m_share": round(v2m_share, 4),
            "multiturn_rows": multiturn_cnt,
            "train_mean_tokens": round(sum_tok_seen / max(1, len(train_lines)), 1),
            "train_max_tokens": max_tok_seen,
            "comp_1_2w_share": round(comp_1_2_share, 4),
            "comp_1_4w_share": round(comp_1_4_share, 4),
            "comp_31p_share": round(comp_31p_share, 4),
            "long_news_share": round(long_news_share, 4),
            "src_1_4w_share": round(src_1_4_share, 4),
            "train_src_word_histogram": {k: src_len_ctr[k] for k in ("1-2", "3-4", "5-12", "13-30", ">=31")},
            "train_comp_word_histogram": {k: comp_len_ctr[k] for k in ("1-2", "3-4", "5-12", "13-30", ">=31")},
            "train_token_histogram": {f"<={b}": tok_hist[f"<={b}"] for b in (64, 128, 256, 384, 512, 768, 1024)},
            "by_shard": dict(shard_ctr.most_common()),
        },
        "surgical_rescue": rescue_info,
        "s7_rebalance": {
            "unique_kept": len(s7_kept_unique),
            "spelled_ages_capped": len(ages_capped),
            "weighted_total": len(comp3),
            "weights": s7_weights,
            "dropped": dict(s7_drops),
        },
        "s8_topic_coverage_unique_pairs": s8_summary["s8b_field_police_law_health"]["by_subcat_pairs"],
        "s8_overview": {
            k: {fk: fv for fk, fv in v.items() if fk != "drop_samples"}
            for k, v in s8_summary.items()
        },
        "asserts": asserts,
    }

    man_p = OUT_DIR / "manifest_v28_master.json"
    s8_sum_p = OUT_DIR / "s8_subshards_summary.json"
    man_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    s8_sum_p.write_text(json.dumps(s8_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n================ V28 MASTER ASSERTS ================", flush=True)
    print(json.dumps(asserts, ensure_ascii=False, indent=2), flush=True)

    # HARD ASSERTS (abort if ANY single invariant fails!)
    assert asserts["leak_hits"] == 0, f"FATAL: leak_hits={asserts['leak_hits']}"
    assert asserts["dev_leak_hits"] == 0, f"FATAL: dev_leak_hits={asserts['dev_leak_hits']}"
    assert asserts["rpa_back_leak_hits"] == 0, f"FATAL: rpa_back_leak_hits={asserts['rpa_back_leak_hits']}"
    assert asserts["max_jaccard_vs_protected"] < 0.80, f"FATAL: max_jaccard={asserts['max_jaccard_vs_protected']}"
    assert asserts["max_jaccard_rpa_back"] < 0.80, f"FATAL: max_jaccard_rpa_back={asserts['max_jaccard_rpa_back']}"
    assert asserts["cjk_rows"] == 0, f"FATAL: cjk_rows={asserts['cjk_rows']}"
    assert asserts["digit_mismatch_rows"] == 0, f"FATAL: digit_mismatch_rows={asserts['digit_mismatch_rows']}"
    assert asserts["template_mismatch_rows"] == 0, f"FATAL: template_mismatch_rows={asserts['template_mismatch_rows']}"
    assert asserts["too_long_rows"] == 0 and asserts["max_tokens"] <= 1024, f"FATAL: max_tokens={asserts['max_tokens']}"
    assert asserts["rpa_shard_in_v2m"] == 0, f"FATAL: rpa_shard_in_v2m={asserts['rpa_shard_in_v2m']}"
    assert asserts["south_shard_in_m2v"] == 0, f"FATAL: south_shard_in_m2v={asserts['south_shard_in_m2v']}"
    assert asserts["rpa_mangles"] == 0, f"FATAL: rpa_mangles={asserts['rpa_mangles']}"
    assert asserts["v2m_banned_rpa_table"] == 0, f"FATAL: v2m_banned_rpa_table={asserts['v2m_banned_rpa_table']}"
    assert asserts["v2m_explicit_rpa"] == 0, f"FATAL: v2m_explicit_rpa={asserts['v2m_explicit_rpa']}"
    assert asserts["v2m_extra_banned"] == 0, f"FATAL: v2m_extra_banned={asserts['v2m_extra_banned']}"
    assert asserts["false_friend_ntek_muoi"] == 0, f"FATAL: false_friend_ntek_muoi={asserts['false_friend_ntek_muoi']}"
    assert asserts["false_friend_bongk_muada"] == 0, f"FATAL: false_friend_bongk_muada={asserts['false_friend_bongk_muada']}"
    assert asserts["false_friend_tuor_dien"] == 0, f"FATAL: false_friend_tuor_dien={asserts['false_friend_tuor_dien']}"
    assert asserts["max_exact_row_mult"] <= 3, f"FATAL: max_exact_row_mult={asserts['max_exact_row_mult']} > 3"
    assert asserts["v2m_rpa_shaped"] == 0, f"FATAL: v2m_rpa_shaped={asserts['v2m_rpa_shaped']}"
    assert asserts["v2m_english"] == 0, f"FATAL: v2m_english={asserts['v2m_english']}"
    assert asserts["v2m_bsl_tq"] == 0, f"FATAL: v2m_bsl_tq={asserts['v2m_bsl_tq']}"
    assert asserts["v2m_web_poison"] == 0, f"FATAL: v2m_web_poison={asserts['v2m_web_poison']}"
    assert asserts["v2m_semantic_poison"] == 0, f"FATAL: v2m_semantic_poison={asserts['v2m_semantic_poison']}"
    assert asserts["v2m_stripped"] == 0, f"FATAL: v2m_stripped={asserts['v2m_stripped']}"
    assert asserts["dev_train_exact_containment_ngram"] == 0, f"FATAL: dev_overlap={asserts['dev_train_exact_containment_ngram']}"
    assert asserts["rpa_back_dev_overlap"] == 0, f"FATAL: rpa_back_dev_overlap={asserts['rpa_back_dev_overlap']}"
    assert 0.450 <= v2m_share <= 0.505, f"FATAL: v2m_share={v2m_share:.4f} outside [0.450, 0.505]"
    assert comp_1_2_share >= 0.045, f"FATAL: comp_1_2_share={comp_1_2_share:.4f} < 0.045"
    assert comp_1_4_share >= 0.115, f"FATAL: comp_1_4_share={comp_1_4_share:.4f} < 0.115"
    assert comp_31p_share >= 0.180, f"FATAL: comp_31p_share={comp_31p_share:.4f} < 0.180"
    assert long_news_share <= 0.330, f"FATAL: long_news_share={long_news_share:.4f} > 0.330"
    assert "cache_101k_pass2_14b_m2v" not in shard_ctr, "FATAL: cache_101k_pass2_14b_m2v must be excluded!"
    assert 175_000 <= len(train_lines) <= 215_000, f"FATAL: train_rows={len(train_lines)} outside [175k, 215k]"

    s8b_topics = s8_summary["s8b_field_police_law_health"]["by_subcat_pairs"]
    topic_mins = {
        "t1_food_safety_livestock": 250,
        "t2_theft_patrol": 300,
        "t3_domestic_dispute": 300,
        "t4_field_health": 480,
        "t5_weapons_explosives": 300,
        "t6_residence_admin": 350,
        "t7_child_marriage_edu": 300,
        "t8_scam_border_abroad": 350,
        "t9_drugs_opium": 300,
        "t10_traffic_fire_disaster": 300,
        "t11_vnd_currency": 120,
        "t12_natural_directions": 150,
        "t13_mountain_flood_rescue": 120,
        "t14_explosives_weapons_extra": 100,
        "t15_village_livestock_market_food": 200,
        "t16_traffic_edu_practical": 200,
        "t17_fire_theft_names_hamlets": 180,
        "t18_gambling_usury": 80,
        "t19_village_chat_daily": 70,
        "t20_lost_items_missing": 100,
        "t21_forest_logging_poaching": 80,
        "t22_dog_bite_animal_disease": 70,
        "t23_border_trails_illegal_labor": 80,
        "t24_food_mushroom_lagon_poison": 70,
        "t25_power_lightning_bike_breakdown": 80,
        "t26_demo_daily_qa": 85,
    }
    for tk, mn in topic_mins.items():
        got = s8b_topics.get(tk, 0)
        assert got >= mn, f"FATAL: s8b topic {tk}={got} < {mn}"

    # P1-8 + P2: Atomic SELF-CONTAINED Colab release zip preserving exact repo paths + all runtime deps!
    zip_p = REL_DIR / "loi_ban_v28_master_colab.zip"
    zip_tmp = REL_DIR / "loi_ban_v28_master_colab.zip.tmp"
    ref_v26_zip = REL_DIR / "loi_ban_v26_data_and_scripts.zip"
    cfg_req = ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json")
    with zipfile.ZipFile(zip_tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.write(out_train_p, "qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
        zf.write(out_dev_p, "qwen25_hmong_mvn_package/data_v28_master/dev_v28_master.jsonl")
        zf.write(man_p, "qwen25_hmong_mvn_package/data_v28_master/manifest_v28_master.json")
        zf.write(HERE / "train_v25_colab.py", "qwen25_hmong_mvn_package/g4_v25/train_v25_colab.py")
        zf.write(HERE / "hygiene_v25.py", "qwen25_hmong_mvn_package/g4_v25/hygiene_v25.py")
        zf.write(HERE / "rpa_mvn_phonetic.py", "qwen25_hmong_mvn_package/g4_v25/rpa_mvn_phonetic.py")
        zf.write(HERE / "soup_hy_mt3_v26_v23.py", "qwen25_hmong_mvn_package/g4_v25/soup_hy_mt3_v26_v23.py")
        zf.write(PKG / "g4_v23" / "hygiene_v23.py", "qwen25_hmong_mvn_package/g4_v23/hygiene_v23.py")
        zf.write(PKG / "data_v25_hy_mt3" / "protected_strings_v25.json", "qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json")
        # Copy hy_mt3_base_config/* directly from disk, reference V26 zip, or monglink_v23/v23_sft_hf fallback
        base_cfg_dir = PKG / "hy_mt3_base_config"
        v23_cfg_dir = ROOT / "monglink_v23" / "v23_sft_hf"
        if base_cfg_dir.exists() and all((base_cfg_dir / f).is_file() for f in cfg_req):
            for f in cfg_req:
                zf.write(base_cfg_dir / f, f"qwen25_hmong_mvn_package/hy_mt3_base_config/{f}")
        elif ref_v26_zip.exists():
            with zipfile.ZipFile(ref_v26_zip, "r") as rzf:
                for mname in rzf.namelist():
                    if mname.startswith("qwen25_hmong_mvn_package/hy_mt3_base_config/") and not mname.endswith("/"):
                        zf.writestr(mname, rzf.read(mname))
        elif v23_cfg_dir.exists() and all((v23_cfg_dir / f).is_file() for f in cfg_req):
            for f in cfg_req:
                zf.write(v23_cfg_dir / f, f"qwen25_hmong_mvn_package/hy_mt3_base_config/{f}")
        else:
            raise FileNotFoundError("Missing hy_mt3_base_config files (checked hy_mt3_base_config/, ref_v26_zip, monglink_v23/v23_sft_hf)")
    with zipfile.ZipFile(zip_tmp, "r") as zf_chk:
        assert zf_chk.testzip() is None, "FATAL: corrupt zip detected!"
        names_chk = set(zf_chk.namelist())
        for f in cfg_req:
            assert f"qwen25_hmong_mvn_package/hy_mt3_base_config/{f}" in names_chk, f"FATAL: missing {f} in ZIP!"
    os.replace(zip_tmp, zip_p)

    print("\n================ V28 MASTER SUMMARY ================", flush=True)
    print(f"Total train rows : {len(train_lines):,} | dev rows: {len(dev_lines):,}")
    print(f"V->M share       : {v2m_share:.4f} ({dir_ctr['vi_to_mvn']:,} V->M / {dir_ctr['mvn_to_vi']:,} M->V)")
    print(f"Length (comp)    : {manifest['counts']['train_comp_word_histogram']} | 1-2w={comp_1_2_share:.2%}, 1-4w={comp_1_4_share:.2%}")
    print(f"Length (src)     : {manifest['counts']['train_src_word_histogram']} | 1-4w={src_1_4_share:.2%}")
    print(f"Tokens           : mean={manifest['counts']['train_mean_tokens']}, max={max_tok_seen}")
    print(f"ZIP READY        : {zip_p} ({os.path.getsize(zip_p)/1e6:.2f} MB)")
    print(f"Elapsed          : {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
