#!/usr/bin/env python3
"""
V25 data builder for ONE full-SFT run of Hy-MT3-1.8B (from the V23 CPT checkpoint) on Colab RTX PRO 6000.

Combines V23's authentic VOV4/BSL strength (s5a dual-teacher consensus, Hmong side human-written) with V22's
field / police / short / contrast / number shards, minus test leakage and lexical poison. Read-only over every
source (V23 zips are streamed with zipfile, nothing is extracted); writes only

  qwen25_hmong_mvn_package/data_v25_hy_mt3/
    train_v25.jsonl       {"prompt","completion","src_shard","direction"}   (exact student template, EOS appended)
    dev_v25.jsonl         same format, 2,000 rows stratified by shard x source length, 6-gram/containment-disjoint
    quarantine_v25.jsonl  {"sha1","shard","reason","reasons","direction","detail","vi","mvn"}
    manifest_v25.json     per-source stats, quarantine reasons, asserts, histograms, mix

Gates (every row; every one data-derived or taken verbatim from hygiene_v23 / AGENTS.md):
  cjk_thai           CJK / Thai / Lao anywhere (current pair + history)
  leak_<kind>        hygiene_v25.LeakGuard (exact / containment / jaccard / edit / ngram) on vi, mvn, every history string
  leak_sibling       MVN is a >= 4-word span of an authentic line that itself contains a protected string
                     (exact / containment / jaccard): sibling segments of a test-bearing paragraph
  case_shadow        s4_v22_polarity_precision rows authored under a "fixes <case_id>" comment in
                     build_v22_apex_data.py that are near-paraphrases of that named case (Jaccard >= 0.5, a shared
                     word 4-gram, or char edit <= 0.5 for short strings)
  banned_rpa_table   hygiene_v23.HARD_FORBIDDEN_MVN_RE hit, or hygiene_v23.clean_mvn_rpa would rewrite the MVN
                     (rows are rejected, never rewritten)
  semantic_poison    hygiene_v23.is_semantically_poisoned
  digit_mismatch     hygiene_v23.digits_match (thousands-dot stripped digit multisets)
  english_in_mvn     hygiene_v25.english_tokens on the MVN side (current pair + history MVN)
  rpa_shaped         hygiene_v25.rpa_shaped_tokens on the MVN side (current pair + history MVN), except the forms that
                     hygiene_v23.RPA_FIXUPS (= the AGENTS.md "required MVN form" column) itself writes
  unattested_copy    V->M targets only: hygiene_v25.copied_vi_ngrams n-grams with <= 2 authentic hits
                     (allowed_loan is already false for every n-gram copied_vi_ngrams returns)
  lexical_poison     data-derived concept-collision rule (PoisonIndex below), conservative, every hit logged
  no_diacritics      (s5b) MVN or VI of the current pair / MVN of history written without diacritics
  stripped_mvn_target a V->M-only source row whose MVN side is diacritic-stripped ASR text (cannot be a target):
                     pure ASCII or >= 20% hygiene_v25.stripped_tokens; such bidirectional pairs are emitted M->V only
  too_long           prompt + completion > 1,024 Hy-MT3 tokens
  dev_overlap        clean train row removed because it shares exact / containment / 6-gram material with dev

Usage:
  python -X utf8 qwen25_hmong_mvn_package/g4_v25/build_v25_hy_mt3_data.py [--seed 2525] [--dry-run]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import random
import re
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hygiene_v25 as H  # noqa: E402

hyg = H.hyg
V21 = H.V21_DIR
OUT_DIR = H.PKG / "data_v26_final"
ROOT = H.ROOT

# ---------------------------------------------------------------------------------------------- configuration
SEED = 2626
MAX_TOKENS = 1024
DEV_ROWS = 2000
DEV_MIN_PER_SHARD = 6            # every shard with enough rows is represented in dev
DEV_OVERSAMPLE = 10             # candidate pairs drawn per needed dev pair (low-conflict ones are kept)
DEV_MAX_CONFLICTS = 2            # a dev candidate may knock out at most 2 other train rows
SHORT_WORDS = 4                  # "short" = source of <= 4 words
SHORT_MIN_SHARE = 0.08
SHORT_TARGET_SHARE = 0.090
SHORT_MAX_COPIES = 4             # a short row never appears more than 4x in train
UPWEIGHT = 3
LEGACY_TARGET_ROWS = 30000
S5A_CAP_LONG_13_30 = 26000       # cap long VOV4/BSL news rows so short/field dialogues aren't drowned out
S5A_CAP_XLONG_31P = 16000
LEGACY_V12_MAX_SHARE = 0.50
S3D_CAP = 4500                   # V22 recipe: s3d subsampled to 4,500 so clean vs noisy M->V stays balanced
DIR_LO, DIR_HI = 0.45, 0.55
LEN_BUCKETS = ((1, 4), (5, 12), (13, 30), (31, 10 ** 6))
UNATTESTED_COPY_MAX_AUTH = 2

# PoisonIndex thresholds (documented; see class docstring)
P_MIN_SUPPORT = 30
P_M_COVERAGE = 0.80
P_M_LIFT = 20.0
P_M_SHARE = 0.20
P_M_MAX_MEANING = 3
P_EXPL_SHARE = 0.20
P_EXPL_LIFT = 3.0
P_W_SHARE = 0.50
P_W_LIFT = 20.0
P_SAMPLE = 3000
P_MAX_PAIR_WORDS = 40            # alignment statistics only from pairs with <= 40 words per side
P_M_RECALL = 0.30                # m is a standard rendering of its meaning: P(m | v) >= 0.30 for some v in meaning(m)
P_MAX_ROW_WORDS = 12             # only rows whose VI side has <= 12 words (word-level attribution is reliable there)
P_MIN_EXPECTED = 3.0             # "never co-occur" only counts when chance co-occurrence df_m*df_w/N >= 3

ASR_TAG_RE = re.compile(r"asr|dialect", re.I)
REASON_ORDER = ["cjk_thai", "leak_exact", "leak_containment", "leak_jaccard", "leak_edit", "leak_ngram",
                "leak_sibling", "case_shadow", "no_diacritics", "stripped_mvn_target", "banned_rpa_table",
                "semantic_poison", "digit_mismatch", "english_in_mvn", "rpa_shaped", "unattested_copy",
                "lexical_poison", "web_attestation_poison", "too_long", "dev_overlap"]

# Gate #20: WEB_ATTESTATION_V25.md refuted synthetic poisons (quarantine ONLY poisoned forms, keep authentic uses!)
_WA_TOV_QAZ_RE = re.compile(r"\btov\s+(?:qaz|kaz)\b", re.I)
_WA_VI_DEBT_RE = re.compile(r"\bnợ\b", re.I)
_WA_HUR_SI_RE = re.compile(r"\bhur\s+si\b", re.I)
_WA_VI_HEALTH_RE = re.compile(r"\b(?:khỏe|khoẻ|mệt)\b", re.I)
_WA_HNUZ_ZIV_RE = re.compile(r"(?<!ziv\s)\bhnuz\s+ziv\b", re.I)
_WA_VI_WEEKEND_RE = re.compile(r"\b(?:thứ\s*bảy|thứ\s*7|chủ\s*nhật)\b", re.I)
_WA_MVN_BANNED = [
    ("txơưk_mêt_unattested", re.compile(r"\btxơưk\s+mêt\b", re.I)),
    ("ntxuôr_refuted_use_nzuôr", re.compile(r"\bntxuôr\b", re.I)),
    ("râur_plaz_refuted_use_trơưk_plaz", re.compile(r"\brâur\s+plaz\b", re.I)),
    ("nplơưz_refuted_use_blâuv", re.compile(r"\bnplơưz\b", re.I)),
    ("khuôv_trôngx_unattested", re.compile(r"\bkhuôv\s+trôngx\b", re.I)),
    ("muk_jông_nar_unattested", re.compile(r"\bmuk\s+jông\s+nar\b", re.I)),
    ("reversed_das_nziek", re.compile(r"\bđas\s+nziêk\b", re.I)),
    ("refuted_number_pua_oz", re.compile(r"\b(?:iz\s+pua|fênhv\s+pua|ôz)\b", re.I)),
    ("unattested_hnuz_thu_cn", re.compile(r"\bhnuz\s+(?:thứ|chủ\s+nhật)\b", re.I)),
]
_WA_MVN_IN_VI_RE = re.compile(
    r"\b(?:tsik|lơưv|nhoz|thiêz|thiaz|ntơưv|pêz|côx|hâux\s+lưv|pox\s+nhuôs|txơưr|cxênhz|shông|hnuz|qênhz\s+yuôx|pêx\s+xênhv|tsưr\s+tsix|têz\s+qơưk|ntus\s+đriv)\b",
    re.I,
)
_WA_INLINE_TYPO_RE = re.compile(r"(?:[a-zA-ZÀ-ỹ][;^~`][a-zA-ZÀ-ỹ]|;[a-zA-ZÀ-ỹ])")
_WA_REP_WORD_RE = re.compile(r"\b(\w+)(?:\s+\1){2,}\b", re.I)
_WA_BSL_V2M_RE = re.compile(r"\b(?:thiaz|nhiax|ubpx|đaiv)\b", re.I)
_WA_TQ_V2M_RE = re.compile(r"\b(?:nhaz|sez|mul|cxiêz)\b", re.I)
_WA_NHOZ_JONG_RE = re.compile(r"\bnhoz\s+jông\b", re.I)
_WA_NGU_NGON_RE = re.compile(r"\bngủ\s+ngon\b", re.I)
_WA_TATOEBA_NAMES_RE = re.compile(r"\b(?:isabelle|john|mary|tom|peter|david|sarah|michael|lisa)\b", re.I)


def check_web_attestation_poison(vi: str, mvn: str, emit_v2m: bool = False) -> list[str]:
    hits = []
    if _WA_TOV_QAZ_RE.search(mvn) and _WA_VI_DEBT_RE.search(vi):
        hits.append("tov_qaz_as_debt")
    if _WA_HUR_SI_RE.search(mvn) and _WA_VI_HEALTH_RE.search(vi):
        hits.append("hur_si_as_health")
    if _WA_HNUZ_ZIV_RE.search(mvn) and _WA_VI_WEEKEND_RE.search(vi):
        hits.append("hnuz_ziv_as_weekday")
    if _WA_NHOZ_JONG_RE.search(mvn) and _WA_NGU_NGON_RE.search(vi):
        hits.append("nhoz_jong_as_ngu_ngon")
    if _WA_MVN_IN_VI_RE.search(vi):
        hits.append("mvn_leaked_in_vi")
    if _WA_INLINE_TYPO_RE.search(vi) or _WA_INLINE_TYPO_RE.search(mvn):
        hits.append("inline_punct_typo")
    if _WA_REP_WORD_RE.search(vi) or _WA_REP_WORD_RE.search(mvn):
        hits.append("word_repetition_3x")
    if _WA_TATOEBA_NAMES_RE.search(vi) or _WA_TATOEBA_NAMES_RE.search(mvn):
        hits.append("tatoeba_western_name")
    if emit_v2m:
        if _WA_BSL_V2M_RE.search(mvn):
            hits.append("v2m_bsl_dialect_spelling")
        if _WA_TQ_V2M_RE.search(mvn):
            hits.append("v2m_tq_dialect_spelling")
    for tag, rx in _WA_MVN_BANNED:
        if rx.search(mvn):
            hits.append(tag)
    return hits


def S(*parts) -> Path:
    return V21.joinpath(*parts)


# (shard name, location, weight, kind, group)
#   kind: single | multi | legacy ; group is reporting only
def source_specs() -> list[dict]:
    specs = [
        dict(shard="s4_v22_polarity_precision", path=S("new_v22_shards", "s4_v22_polarity_precision.jsonl"),
             weight=UPWEIGHT, kind="single", group="field_anchor"),
        dict(shard="s4b_legacy_gold_purified", path=S("new_v22_shards", "s4b_legacy_gold_purified.jsonl"),
             weight=UPWEIGHT, kind="single", group="field_anchor"),
        dict(shard="s4c_v22_p0_roots", path=S("new_v22_shards", "s4c_v22_p0_roots.jsonl"),
             weight=UPWEIGHT, kind="single", group="field_anchor"),
        dict(shard="s3f_v20_gold_clean", path=S("new_v21_shards", "s3f_v20_gold_clean.jsonl"),
             weight=UPWEIGHT, kind="single", group="field_anchor"),
        dict(shard="s3b_contrastive_25axes", path=S("new_v21_shards", "s3b_contrastive_25axes.jsonl"),
             weight=UPWEIGHT, kind="single", group="contrast"),
        dict(shard="s3a_ultrashort_spoken", path=S("new_v21_shards", "s3a_ultrashort_spoken.jsonl"),
             weight=UPWEIGHT, kind="single", group="short"),
        dict(shard="s3e_tech_numbers_weekdays", path=S("new_v21_shards", "s3e_tech_numbers_weekdays.jsonl"),
             weight=UPWEIGHT, kind="single", group="numbers"),
    ]
    s5a = H.find_v23_member("s5a_101k_consensus_vov4_bsl.jsonl")
    if not s5a:
        raise FileNotFoundError("s5a_101k_consensus_vov4_bsl.jsonl not found in monglink_v23/")
    specs.append(dict(shard="s5a_101k_consensus_vov4_bsl", path=s5a[0], member=s5a[1], weight=1, kind="single",
                      group="authentic_consensus"))
    specs += [
        dict(shard="s2_7b_distilled_vov4_bsl_qe", path=S("new_v21_shards", "s2_7b_distilled_vov4_bsl_qe.jsonl"),
             weight=1, kind="single", group="authentic_distilled"),
        dict(shard="s3c_long_paragraphs", path=S("new_v21_shards", "s3c_long_paragraphs.jsonl"),
             weight=1, kind="single", group="long"),
        dict(shard="s3d_asr_noise_dialect", path=S("new_v21_shards", "s3d_asr_noise_dialect.jsonl"),
             weight=1, kind="single", group="asr_noise", cap=S3D_CAP, m2v_only=True),
    ]
    s5b = H.find_v23_member("s5b_multiturn_dialogue.jsonl")
    if not s5b:
        raise FileNotFoundError("s5b_multiturn_dialogue.jsonl not found in monglink_v23/")
    specs.append(dict(shard="s5b_multiturn_dialogue", path=s5b[0], member=s5b[1], weight=1, kind="multi",
                      group="multiturn"))
    specs.append(dict(shard="legacy_purified", path=S("legacy_purified", "stage1_clean_base.jsonl"), weight=1,
                      kind="legacy", group="legacy"))
    for sp in specs:
        sp.setdefault("member", "")
        sp.setdefault("cap", 0)
        sp.setdefault("m2v_only", False)
    return specs


# ---------------------------------------------------------------------------------------------- small helpers
def nwords(s: str) -> int:
    return len(H.norm_key(s).split())


def len_bucket(n: int) -> str:
    for lo, hi in LEN_BUCKETS:
        if lo <= n <= hi:
            return f"{lo}-{hi}" if hi < 10 ** 6 else f">={lo}"
    return "0"


def has_diacritics(s: str) -> bool:
    return any(ord(ch) > 127 and ch.isalpha() for ch in s or "")


STRIPPED_MIN_SHARE = 0.20       # MVN with >= 20% hygiene_v25.stripped_tokens is ASR-like, never a V->M target


def stripped_mvn(vi: str, mvn: str, auth=None) -> bool:
    """Diacritic-stripped (ASR-like) MVN while the Vietnamese side carries diacritics, >= 3 words: pure ASCII, or
    (when `auth` is given) >= 20% of its words are hygiene_v25.stripped_tokens (partially stripped lines such as
    'xenhz uo tsauk zoux lauk pox niev lauk, phơưx txir ...' are not pure ASCII but still cannot be targets)."""
    km = H.norm_key(mvn)
    n = len(km.split())
    if n < 3 or not has_diacritics(vi):
        return False
    if km.isascii():
        return True
    return auth is not None and len(H.stripped_tokens(mvn, auth, vi)) / n >= STRIPPED_MIN_SHARE


def sha1(s: str) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


VI_TONE = {"̀": "2", "́": "1", "̃": "4", "̉": "3", "̣": "5"}


def vi_canon(tok: str) -> str:
    """Tone-placement-insensitive Vietnamese syllable key (túy == tuý)."""
    d = unicodedata.normalize("NFD", tok)
    tone = "".join(VI_TONE[c] for c in d if c in VI_TONE)
    base = unicodedata.normalize("NFC", "".join(c for c in d if c not in VI_TONE))
    return base + ("#" + tone if tone else "")


def src_tgt(direction: str, vi: str, mvn: str) -> tuple[str, str]:
    return (vi, mvn) if direction == "vi_to_mvn" else (mvn, vi)


def row_key(direction: str, vi: str, mvn: str) -> tuple:
    s, t = src_tgt(direction, vi, mvn)
    return (direction, H.norm_key(s), H.norm_key(t))


# ---------------------------------------------------------------------------------------------- tokenizer
def load_tokenizer():
    cands = [ROOT / "monglink_v23" / "v23_sft_hf" / "tokenizer.json"]
    cands += sorted(Path.home().glob(".cache/huggingface/hub/models--tencent--Hy-MT3-1.8B/snapshots/*/tokenizer.json"))
    for c in cands:
        if c.exists():
            from tokenizers import Tokenizer
            return Tokenizer.from_file(str(c)), str(c)
    return None, "chars/2.5 estimate (no Hy-MT3 tokenizer found)"


def count_tokens(tok, texts: list[str]) -> list[int]:
    if tok is None:
        return [int(len(t) / 2.5) + 1 for t in texts]
    out = []
    B = 4096
    for i in range(0, len(texts), B):
        enc = tok.encode_batch(texts[i:i + B], add_special_tokens=False)
        out += [len(e.ids) for e in enc]
    return out


# ---------------------------------------------------------------------------------------------- lexical poison
class PoisonIndex:
    """Data-derived concept-collision detector (conservative), built from HUMAN-MVN parallel pairs
    (stage2_vov4_mined_qe = s2qe, and the s5a consensus whose Hmong side is authentic), de-duplicated, pairs with
    <= 40 words per side.

    For an MVN unigram/bigram m (>= 30 pairs, >= 20 authentic hits, no Vietnamese tone mark, not a digit):
      meaning(m) = Vietnamese syllables v with P(v|m) >= 0.20 and lift P(v|m)/P(v) >= 20 (at most 3 of them),
                   kept only if they cover >= 80% of m's pairs (m has ONE dominant meaning) and m is a standard
                   rendering of it (P(m|v) >= 0.30 for some v in meaning(m))
      explain(m) = Vietnamese syllables with P(v|m) >= 0.20 and lift >= 3 (anything that could license m)
    For a Vietnamese syllable w (>= 30 pairs):
      forms(w)   = MVN unigrams/bigrams f with P(f|w) >= 0.50 and lift >= 20 (w's dominant rendering)
    A row (VI side <= 12 words, where word-level attribution is reliable) is flagged for (m, w) iff
      m occurs in the row's MVN, no syllable of meaning(m) or explain(m) occurs in the row's VI,
      w occurs in the row's VI, forms(w) is non-empty and none of forms(w) occurs in the row's MVN,
      and m and w NEVER co-occur in the human pairs although chance alone predicts >= 3 co-occurrences.
    i.e. the row uses a form whose dominant human meaning is absent for a Vietnamese concept that humans render
    differently and never with that form (e.g. a ma-tuy form used for 'rac', a tan form used for 'gio')."""

    def __init__(self, auth: H.AuthIndex):
        self.auth = auth
        self.N = 0
        self.vi_sets: list[frozenset] = []
        self.mv_sets: list[frozenset] = []
        self.vi_post: dict[str, list] = defaultdict(list)
        self.mv_post: dict[str, list] = defaultdict(list)
        self._m: dict = {}
        self._w: dict = {}
        self._vset: dict = {}
        self.hits = Counter()

    @staticmethod
    def vi_feats(vi: str) -> frozenset:
        return frozenset(vi_canon(t) for t in H.norm_key(vi).split())

    @staticmethod
    def mv_feats(mvn: str) -> frozenset:
        w = H.norm_key(mvn).split()
        return frozenset(w) | frozenset(w[k] + " " + w[k + 1] for k in range(len(w) - 1))

    def build(self, sources) -> "PoisonIndex":
        seen = set()
        for path, member in sources:
            for r in H.iter_jsonl(path, member):
                vi, mvn = r.get("vi") or "", r.get("mvn") or ""
                kv, km = H.norm_key(vi), H.norm_key(mvn)
                if not kv or not km or (kv, km) in seen:
                    continue
                seen.add((kv, km))
                if len(kv.split()) > P_MAX_PAIR_WORDS or len(km.split()) > P_MAX_PAIR_WORDS:
                    continue
                i = len(self.vi_sets)
                vs, ms = self.vi_feats(vi), self.mv_feats(mvn)
                self.vi_sets.append(vs)
                self.mv_sets.append(ms)
                for t in vs:
                    self.vi_post[t].append(i)
                for f in ms:
                    self.mv_post[f].append(i)
        self.N = len(self.vi_sets)
        return self

    def _sample(self, ids, key):
        if len(ids) <= P_SAMPLE:
            return ids
        return random.Random(hash(key) & 0xFFFF).sample(ids, P_SAMPLE)

    def vset(self, w):
        s = self._vset.get(w)
        if s is None:
            s = frozenset(self.vi_post.get(w, ()))
            self._vset[w] = s
        return s

    def meaning(self, m: str):
        r = self._m.get(m, 0)
        if r != 0:
            return r
        r = None
        ids = self.mv_post.get(m, ())
        if len(ids) >= P_MIN_SUPPORT and not any(H.has_vi_tone(t) or any(c.isdigit() for c in t) for t in m.split()) \
                and self.auth.auth_hits(m) >= 20:
            idl = self._sample(ids, m)
            n = len(idl)
            c = Counter()
            for i in idl:
                c.update(self.vi_sets[i])
            lift = {v: (k / n) / (len(self.vi_post[v]) / self.N) for v, k in c.items() if k / n >= P_M_SHARE}
            mset = {v for v, l in lift.items() if l >= P_M_LIFT}
            if mset and len(mset) <= P_M_MAX_MEANING:
                cov = sum(1 for i in idl if self.vi_sets[i] & mset) / n
                ids_set = frozenset(ids)
                recall = max(len(ids_set & self.vset(v)) / len(self.vi_post[v]) for v in mset)
                if cov >= P_M_COVERAGE and recall >= P_M_RECALL:
                    expl = frozenset(v for v, l in lift.items() if l >= P_EXPL_LIFT)
                    r = (frozenset(mset), round(cov, 3), expl | frozenset(mset), frozenset(ids))
        self._m[m] = r
        return r

    def forms(self, w: str):
        r = self._w.get(w)
        if r is not None:
            return r
        ids = self.vi_post.get(w, ())
        r = frozenset()
        if len(ids) >= P_MIN_SUPPORT:
            idl = self._sample(ids, w)
            n = len(idl)
            c = Counter()
            for i in idl:
                c.update(self.mv_sets[i])
            r = frozenset(f for f, k in c.items()
                          if k / n >= P_W_SHARE and (k / n) / (len(self.mv_post[f]) / self.N) >= P_W_LIFT)
        self._w[w] = r
        return r

    def flags(self, vi: str, mvn: str) -> list[tuple]:
        if len(H.norm_key(vi).split()) > P_MAX_ROW_WORDS:
            return []
        kv = self.vi_feats(vi)
        feats = self.mv_feats(mvn)
        out = []
        for m in feats:
            r = self.meaning(m)
            if not r:
                continue
            mset, cov, expl, ids = r
            if kv & expl:
                continue
            for w in kv:
                fw = self.forms(w)
                if not fw or fw & feats:
                    continue
                if len(ids) * len(self.vi_post[w]) / self.N < P_MIN_EXPECTED:
                    continue
                if ids.isdisjoint(self.vset(w)):
                    out.append((m, w, sorted(mset), cov, sorted(fw)[:3]))
                    break
        return out


# ---------------------------------------------------------------------------------------------- case-ID shadowing
CASE_ID_RE = re.compile(r"\b([a-z]{1,3}\d+(?:_[a-z0-9]+)*)\b")


def v22_case_authored_pairs() -> dict[tuple, list[str]]:
    """{(norm vi, norm mvn): [case ids]} for pairs in build_v22_apex_data.build_v22_precision_pairs() that sit under a
    '# ... fixes <case ids>' comment (AST for the tuples, source lines for the comments)."""
    p = H.PKG / "build_v22_apex_data.py"
    if not p.exists():
        return {}
    src = p.read_text(encoding="utf-8-sig")
    lines = src.splitlines()
    tree = ast.parse(src)
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "build_v22_precision_pairs":
            ret = [n for n in ast.walk(node) if isinstance(n, ast.Return)]
            if not ret or not isinstance(ret[0].value, ast.List):
                continue
            for el in ret[0].value.elts:
                if not (isinstance(el, ast.Tuple) and len(el.elts) == 2):
                    continue
                try:
                    vi, mvn = ast.literal_eval(el)
                except Exception:
                    continue
                # nearest comment block above the tuple = its group header (0-based line index el.lineno-1)
                ids = []
                ln = el.lineno - 2
                while ln > node.lineno and not lines[ln].strip().startswith("#"):
                    ln -= 1
                if lines[ln].strip().startswith("#"):
                    lo = hi = ln
                    while lo - 1 > node.lineno and lines[lo - 1].strip().startswith("#"):
                        lo -= 1
                    text = " ".join(lines[k].strip() for k in range(lo, hi + 1))
                    if "fixes" in text:
                        ids = CASE_ID_RE.findall(text.split("fixes", 1)[1])
                if ids:
                    out[(H.norm_key(vi), H.norm_key(mvn))] = ids
    return out


def suite_cases() -> dict[str, list[str]]:
    """{case_id: [strings]} from the evaluation suite scripts (tuples / dicts whose first element or 'id' is an id)."""
    out = defaultdict(list)
    ev = ROOT / "evaluation"
    for name in H.SUITE_SCRIPTS:
        p = ev / name
        if not p.exists():
            continue
        try:
            tree = ast.parse(p.read_text(encoding="utf-8-sig"))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            cid, strs = None, []
            if isinstance(node, ast.Tuple) and node.elts and isinstance(node.elts[0], ast.Constant) \
                    and isinstance(node.elts[0].value, str) and H._ID_LIKE_RE.fullmatch(node.elts[0].value or "x"):
                cid = node.elts[0].value
                strs = [e.value for e in node.elts[1:] if isinstance(e, ast.Constant) and isinstance(e.value, str)]
            elif isinstance(node, ast.Dict):
                d = {}
                for k, v in zip(node.keys, node.values):
                    if isinstance(k, ast.Constant) and isinstance(v, ast.Constant) and isinstance(v.value, str):
                        d[k.value] = v.value
                if "id" in d:
                    cid = d["id"]
                    strs = [v for k, v in d.items() if k not in H._SKIP_DICT_KEYS]
            if cid:
                out[cid] += [s for s in strs if s.strip()]
    return out


def _jacc(a: str, b: str) -> float:
    sa, sb = set(H.norm_key(a).split()), set(H.norm_key(b).split())
    return len(sa & sb) / max(1, len(sa | sb))


def _grams(s: str, n: int) -> set:
    w = H.norm_key(s).split()
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def case_shadow(vi: str, mvn: str, case_strs: list[str]) -> str:
    for cs in case_strs:
        for t in (vi, mvn):
            if _jacc(t, cs) >= 0.5:
                return f"jaccard>=0.5 vs '{cs[:80]}'"
            if _grams(t, 4) & _grams(cs, 4):
                return f"shared 4-gram vs '{cs[:80]}'"
            a, b = H.norm_key(t), H.norm_key(cs)
            if len(a.split()) <= 5 and len(b.split()) <= 5 and a and b:
                if H._levenshtein(a, b) / max(len(a), len(b)) <= 0.5:
                    return f"edit<=0.5 vs '{cs[:80]}'"
    return ""


# ---------------------------------------------------------------------------------------------- gate engine
class Gates:
    def __init__(self, guard: H.LeakGuard, auth: H.AuthIndex, poison: PoisonIndex, sibling_spans: set,
                 case_pairs: dict, cases: dict):
        self.guard = guard
        self.auth = auth
        self.poison = poison
        self.sib = sibling_spans
        self.case_pairs = case_pairs
        self.cases = cases
        # AGENTS.md "required MVN form" column, exactly as hygiene_v23.RPA_FIXUPS writes it
        self.agents_forms = {t for _, rep in hyg.RPA_FIXUPS for t in H.norm_key(rep).split()}
        self._memo: dict = {}
        self.poison_log = Counter()
        self.web_poison_log = Counter()
        self.copy_log = Counter()
        self.rpa_log = Counter()
        self.en_log = Counter()
        self.case_log = defaultdict(lambda: Counter())

    def _leak(self, texts) -> tuple[str, str]:
        for t in texts:
            if not t:
                continue
            leaked, why = self.guard.check(t)
            if leaked:
                kind = why.split(":", 1)[0]
                return "leak_" + kind, why
        return "", ""

    def _mvn_lex(self, vi: str, mvn: str) -> list[tuple[str, str]]:
        out = []
        if H.banned_rpa_table_hit(mvn) or hyg.clean_mvn_rpa(mvn) != mvn:
            m = hyg.HARD_FORBIDDEN_MVN_RE.search(mvn)
            out.append(("banned_rpa_table", m.group(0) if m else "clean_mvn_rpa rewrite"))
        en = H.english_tokens(mvn, self.auth, vi or None)
        if en:
            out.append(("english_in_mvn", ",".join(en[:5])))
        rp = [t for t in H.rpa_shaped_tokens(mvn, self.auth, vi or None) if t not in self.agents_forms]
        if rp:
            out.append(("rpa_shaped", ",".join(rp[:5])))
        return out

    def pair(self, vi: str, mvn: str, emit_v2m: bool, shard: str, history=None) -> list[tuple[str, str]]:
        """All failing (reason, detail) for a pair; [] = clean. History strings are leak/CJK/lexically checked."""
        hist = tuple((h[0], h[1], h[2]) for h in (history or []))
        key = (vi, mvn, emit_v2m, shard == "s4_v22_polarity_precision", hist)
        r = self._memo.get(key)
        if r is not None:
            return r
        res = []
        texts = [vi, mvn] + [x for h in hist for x in (h[1], h[2])]
        if any(H.has_cjk_thai(t) for t in texts):
            res.append(("cjk_thai", ""))
        kind, why = self._leak(texts)
        if kind:
            res.append((kind, why))
        km = H.norm_key(mvn)
        if km in self.sib:
            res.append(("leak_sibling", km[:80]))
        if shard == "s4_v22_polarity_precision":
            ids = self.case_pairs.get((H.norm_key(vi), km))
            if ids:
                strs = [s for cid in self.cases for i in ids if cid == i or cid.startswith(i + "_")
                        for s in self.cases[cid]]
                why = case_shadow(vi, mvn, strs)
                grp = ",".join(ids)
                self.case_log[grp]["authored_pairs"] += 1
                if why:
                    res.append(("case_shadow", f"{grp}: {why}"))
                    self.case_log[grp]["shadow"] += 1
        res += self._mvn_lex(vi, mvn)
        for h in hist:
            hv, hm = (h[1], h[2]) if h[0] == "vi_to_mvn" else (h[2], h[1])
            for rsn, det in self._mvn_lex(hv, hm):
                res.append((rsn, "history: " + det))
        if hyg.is_semantically_poisoned(vi, mvn):
            res.append(("semantic_poison", ""))
        if not hyg.digits_match(vi, mvn):
            res.append(("digit_mismatch", ""))
        if emit_v2m:
            cp = [g for g in H.copied_vi_ngrams(vi, mvn, self.auth) if self.auth.auth_hits(g) <= UNATTESTED_COPY_MAX_AUTH]
            if cp:
                res.append(("unattested_copy", ",".join(cp[:6])))
        wa_hits = check_web_attestation_poison(vi, mvn, emit_v2m=emit_v2m)
        for h in hist:
            hv, hm = (h[1], h[2]) if h[0] == "vi_to_mvn" else (h[2], h[1])
            wa_hits += ["history:" + x for x in check_web_attestation_poison(hv, hm, emit_v2m=(h[0] == "vi_to_mvn"))]
        if wa_hits:
            res.append(("web_attestation_poison", ",".join(sorted(set(wa_hits)))))
            for x in set(wa_hits):
                self.web_poison_log[x] += 1
        pf = self.poison.flags(vi, mvn)
        if pf:
            res.append(("lexical_poison", "; ".join(f"{m}~{'/'.join(ms)} used for '{w}' (usual {'/'.join(fw)})"
                                                    for m, w, ms, cov, fw in pf[:3])))
        # logs (only for rows that fail nothing else -> attribution is clean)
        rs = {x[0] for x in res}
        if pf:
            for m, w, ms, cov, fw in pf:
                self.poison_log[f"{m} (meaning {'/'.join(ms)}) -> {w}"] += 1
        if "unattested_copy" in rs:
            for g in dict(res)["unattested_copy"].split(","):
                self.copy_log[g] += 1
        if "rpa_shaped" in rs:
            self.rpa_log.update(dict(res)["rpa_shaped"].split(","))
        if "english_in_mvn" in rs:
            self.en_log.update(dict(res)["english_in_mvn"].split(","))
        res.sort(key=lambda x: REASON_ORDER.index(x[0]))
        self._memo[key] = res
        return res


def build_sibling_spans(guard: H.LeakGuard) -> tuple[set, int]:
    """All >= 4-word spans of authentic MVN lines that contain a whole protected string (exact/containment/jaccard)."""
    spans = set()
    n = 0
    for r in H.iter_jsonl(V21 / "untapped_authentic_mvn.jsonl"):
        if "_vi_" in (r.get("source") or ""):
            continue
        k = H.norm_key(r.get("mvn") or "")
        if not k:
            continue
        hits = guard.check_all(k)
        if not any(kd in ("exact", "containment", "jaccard") for kd, _, _ in hits):
            continue
        # only the "protected inside this line" direction makes the line a test-bearing paragraph
        if any(kd == "containment" and len(p.split()) > len(k.split()) for kd, p, _ in hits) and \
                not any(kd in ("exact", "jaccard") for kd, _, _ in hits):
            continue
        n += 1
        w = k.split()
        L = len(w)
        for a in range(L):
            for b in range(a + 4, L + 1):
                spans.add(" ".join(w[a:b]))
    return spans, n


# ---------------------------------------------------------------------------------------------- dev split index
class OverlapIndex:
    """exact / containment (either way, >= 4 words) / word 6-gram (5-gram for 6-9-word strings) between a set of
    reference texts (dev) and arbitrary texts. Returns ALL matching reference ids (LeakGuard returns only one)."""

    def __init__(self, texts_by_id: dict[int, list[str]], mcw: int = 4):
        self.exact = defaultdict(set)
        self.anchor = defaultdict(list)
        self.spans = defaultdict(set)
        self.g6 = defaultdict(set)
        self.g5 = defaultdict(set)
        self.mcw = mcw
        for cid, texts in texts_by_id.items():
            for t in texts:
                k = H.norm_key(t)
                if not k:
                    continue
                w = k.split()
                n = len(w)
                self.exact[k].add(cid)
                if n >= mcw:
                    self.anchor[" ".join(w[:mcw])].append((cid, w))
                    for a in range(n):
                        for b in range(a + mcw, n + 1):
                            if b - a < n:
                                self.spans[" ".join(w[a:b])].add(cid)
                if n >= 6:
                    for j in range(n - 5):
                        self.g6[" ".join(w[j:j + 6])].add(cid)
                if 6 <= n <= 9:
                    for j in range(n - 4):
                        self.g5[" ".join(w[j:j + 5])].add(cid)

    def match(self, text: str) -> set:
        k = H.norm_key(text)
        if not k:
            return set()
        out = set(self.exact.get(k, ()))
        w = k.split()
        n = len(w)
        if n >= self.mcw:
            out |= self.spans.get(k, set())
            for j in range(n - self.mcw + 1):
                for cid, pw in self.anchor.get(" ".join(w[j:j + self.mcw]), ()):
                    if len(pw) < n and w[j:j + len(pw)] == pw:
                        out.add(cid)
        for j in range(n - 4):
            g5 = " ".join(w[j:j + 5])
            out |= self.g5.get(g5, set())
            if j + 6 <= n:
                out |= self.g6.get(g5 + " " + w[j + 5], set())
        return out


# ---------------------------------------------------------------------------------------------- max jaccard
def max_jaccard(texts, protected: list[str], floor: float = 0.5) -> tuple[float, str, str]:
    """Exact maximum word-set Jaccard (both sides >= 6 distinct words) between texts and protected strings, computed
    with a prefix filter at `floor` (values below `floor` are reported as < floor)."""
    psets = [set(p.split()) for p in protected]
    psets = [(i, s) for i, s in enumerate(psets) if len(s) >= 6]
    df = Counter()
    for _, s in psets:
        df.update(s)
    rank = lambda t: (df.get(t, 0), t)  # noqa: E731
    pref = defaultdict(list)
    for i, s in psets:
        plen = len(s) - math.ceil(floor * len(s) - 1e-9) + 1
        for t in sorted(s, key=rank)[:plen]:
            pref[t].append(i)
    best = (0.0, "", "")
    pmap = dict(psets)
    seen = set()
    for t in texts:
        k = H.norm_key(t)
        if k in seen:
            continue
        seen.add(k)
        ts = set(k.split())
        if len(ts) < 6:
            continue
        plen = len(ts) - math.ceil(floor * len(ts) - 1e-9) + 1
        cands = set()
        for x in sorted(ts, key=rank)[:plen]:
            cands.update(pref.get(x, ()))
        for i in cands:
            s = pmap[i]
            j = len(ts & s) / len(ts | s)
            if j > best[0]:
                best = (j, k[:120], protected[i][:120])
    return best


# ---------------------------------------------------------------------------------------------- main build
class Unit:
    """One unique training example candidate (direction-specific)."""
    __slots__ = ("direction", "vi", "mvn", "history", "shard", "src_tag", "pid", "key", "src_words", "tokens")

    def __init__(self, direction, vi, mvn, history, shard, src_tag, pid):
        self.direction, self.vi, self.mvn, self.history = direction, vi, mvn, history
        self.shard, self.src_tag, self.pid = shard, src_tag, pid
        self.key = row_key(direction, vi, mvn)
        s, _ = src_tgt(direction, vi, mvn)
        self.src_words = nwords(s)
        self.tokens = 0

    def prompt(self) -> str:
        s, _ = src_tgt(self.direction, self.vi, self.mvn)
        return H.format_student_prompt(self.direction, s, list(self.history) or None)

    def completion(self) -> str:
        _, t = src_tgt(self.direction, self.vi, self.mvn)
        return t + hyg.HY18_EOS

    def out(self) -> dict:
        return {"prompt": self.prompt(), "completion": self.completion(), "src_shard": self.shard,
                "direction": self.direction}

    def texts(self) -> list[str]:
        return [self.vi, self.mvn] + [x for h in self.history for x in (h[1], h[2])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out-dir", default=str(OUT_DIR))
    ap.add_argument("--dry-run", action="store_true", help="compute everything, write nothing but the manifest preview")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    out_dir = Path(a.out_dir)
    t0 = time.time()

    def log(msg):
        print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)

    # ------------------------------------------------------------------ indices
    protected = H.load_protected_strings()
    guard = H.LeakGuard(protected)
    auth = H.AuthIndex.load_or_build()
    log(f"protected keys={len(guard.keys)} | authentic lines={auth.n_lines} | tone letters={auth.tone_letters()}")
    sib, n_sib_lines = build_sibling_spans(guard)
    log(f"leak_sibling: {n_sib_lines} authentic lines contain a protected string -> {len(sib)} spans")
    s5a_loc = H.find_v23_member("s5a_101k_consensus_vov4_bsl.jsonl")
    poison = PoisonIndex(auth).build([(V21 / "stage2_vov4_mined_qe.jsonl", ""), (s5a_loc[0], s5a_loc[1])])
    log(f"PoisonIndex: {poison.N} human-MVN pairs")
    case_pairs = v22_case_authored_pairs()
    cases = suite_cases()
    log(f"case-authored V22 pairs={len(case_pairs)} | suite cases={len(cases)}")
    gates = Gates(guard, auth, poison, sib, case_pairs, cases)
    tok, tok_src = load_tokenizer()
    log(f"tokenizer: {tok_src}")

    specs = source_specs()
    stats = {}
    quarantine: list[dict] = []
    q_samples = defaultdict(lambda: defaultdict(list))
    kept: dict[str, list[Unit]] = {}
    seen_keys: dict[tuple, str] = {}
    pid_counter = [0]

    def quarantine_unit(u: Unit, reasons, st):
        prim = reasons[0][0]
        st["quarantined_by_reason"][prim] += 1
        for rsn in {r for r, _ in reasons}:
            st["quarantined_any_reason"][rsn] += 1
        rec = {"sha1": sha1(u.prompt() + u.completion()), "shard": u.shard, "reason": prim,
               "reasons": sorted({r for r, _ in reasons}, key=REASON_ORDER.index), "direction": u.direction,
               "detail": reasons[0][1][:240], "vi": u.vi[:400], "mvn": u.mvn[:400]}
        if u.history:
            rec["history_turns"] = len(u.history)
        quarantine.append(rec)
        lst = q_samples[u.shard][prim]
        if len(lst) < 200:
            lst.append({"direction": u.direction, "vi": u.vi[:200], "mvn": u.mvn[:200], "detail": reasons[0][1][:200]})

    def new_stats(sp):
        return {"path": str(sp["path"]) + (f"::{sp['member']}" if sp["member"] else ""), "weight": sp["weight"],
                "group": sp["group"], "raw_rows": 0, "raw_by_direction": Counter(), "unique_pairs": 0,
                "candidate_rows": 0, "reverse_rows_added": 0, "duplicate_rows_dropped": 0,
                "quarantined_by_reason": Counter(), "quarantined_any_reason": Counter(), "kept_unique_rows": 0}

    # ------------------------------------------------------------------ single-turn + legacy sources
    for sp in specs:
        if sp["kind"] == "multi":
            continue
        st = stats[sp["shard"]] = new_stats(sp)
        pairs: dict[tuple, dict] = {}
        for r in H.iter_jsonl(sp["path"], sp["member"]):
            vi, mvn = H.norm_text(r.get("vi") or ""), H.norm_text(r.get("mvn") or "")
            d = r.get("direction")
            st["raw_rows"] += 1
            st["raw_by_direction"][d] += 1
            if not vi or not mvn or d not in ("vi_to_mvn", "mvn_to_vi"):
                continue
            k = (H.norm_key(vi), H.norm_key(mvn))
            p = pairs.setdefault(k, {"vi": vi, "mvn": mvn, "dirs": set(), "tag": r.get("source") or ""})
            p["dirs"].add(d)
        st["unique_pairs"] = len(pairs)
        items = list(pairs.values())
        if sp["cap"]:
            rng.shuffle(items)
        units_ok = []
        n_ok_pairs = 0
        for p in items:
            if sp["cap"] and n_ok_pairs >= sp["cap"]:
                break
            asr = sp["m2v_only"] or bool(ASR_TAG_RE.search(p["tag"])) or stripped_mvn(p["vi"], p["mvn"], auth)
            if asr:
                dirs = ["mvn_to_vi"] if "mvn_to_vi" in p["dirs"] else []
            else:
                dirs = ["vi_to_mvn", "mvn_to_vi"]  # AGENTS bidirectional rule
            pid_counter[0] += 1
            pid = pid_counter[0]
            us = [Unit(d, p["vi"], p["mvn"], (), sp["shard"], p["tag"], pid) for d in (dirs or ["vi_to_mvn"])]
            st["candidate_rows"] += len(us)
            st["reverse_rows_added"] += len([d for d in dirs if d not in p["dirs"]])
            if not dirs:
                quarantine_unit(us[0], [("stripped_mvn_target", "V->M-only source row with diacritic-stripped MVN")], st)
                continue
            reasons = gates.pair(p["vi"], p["mvn"], "vi_to_mvn" in dirs, sp["shard"])
            if reasons:
                for u in us:
                    quarantine_unit(u, reasons, st)
                continue
            ok = []
            for u in us:
                if u.key in seen_keys:
                    st["duplicate_rows_dropped"] += 1
                    continue
                ok.append(u)
            if ok:
                n_ok_pairs += 1
            for u in ok:
                seen_keys[u.key] = sp["shard"]
            units_ok += ok
        if sp["cap"]:
            st["cap_pairs"] = sp["cap"]
        kept[sp["shard"]] = units_ok
        log(f"{sp['shard']}: raw={st['raw_rows']} pairs={st['unique_pairs']} cand={st['candidate_rows']} "
            f"kept={len(units_ok)} q={dict(st['quarantined_by_reason'])}")

    # ------------------------------------------------------------------ multi-turn s5b
    sp = [s for s in specs if s["kind"] == "multi"][0]
    st = stats[sp["shard"]] = new_stats(sp)
    st.update({"rows_with_history": 0, "original_direction_kept": 0, "reverse_emitted": 0,
               "reverse_blocked": Counter()})
    mt_units = []
    mt_pending = []
    for r in H.iter_jsonl(sp["path"], sp["member"]):
        st["raw_rows"] += 1
        d = r.get("direction")
        st["raw_by_direction"][d] += 1
        vi, mvn = H.norm_text(r.get("vi") or ""), H.norm_text(r.get("mvn") or "")
        if not vi or not mvn or d not in ("vi_to_mvn", "mvn_to_vi"):
            continue
        hist = []
        for h in r.get("history") or []:
            if isinstance(h, (list, tuple)) and len(h) >= 3:
                hist.append((h[0], H.norm_text(h[1]), H.norm_text(h[2])) + ((h[3],) if len(h) >= 4 else ()))
        hist = tuple(hist)
        pid_counter[0] += 1
        pid = pid_counter[0]
        u = Unit(d, vi, mvn, hist, sp["shard"], r.get("source") or "", pid)
        st["candidate_rows"] += 1
        hist_mvn = [h[2] if h[0] == "vi_to_mvn" else h[1] for h in hist]
        if not (has_diacritics(mvn) and has_diacritics(vi) and all(has_diacritics(x) for x in hist_mvn)):
            quarantine_unit(u, [("no_diacritics", "current pair or history MVN without diacritics")], st)
            continue
        if d == "vi_to_mvn" and stripped_mvn(vi, mvn, auth):
            quarantine_unit(u, [("stripped_mvn_target", "V->M target MVN is partially diacritic-stripped")], st)
            continue
        reasons = gates.pair(vi, mvn, d == "vi_to_mvn", sp["shard"], hist)
        if reasons:
            quarantine_unit(u, reasons, st)
            continue
        mt_pending.append(u)
    # token length (with history) for the original rows and their reverse candidates
    rev = []
    for u in mt_pending:
        rd = "mvn_to_vi" if u.direction == "vi_to_mvn" else "vi_to_mvn"
        rev.append(Unit(rd, u.vi, u.mvn, u.history, u.shard, u.src_tag, u.pid))
    lens = count_tokens(tok, [x.prompt() + x.completion() for x in mt_pending + rev])
    for x, n in zip(mt_pending + rev, lens):
        x.tokens = n
    for u, ru in zip(mt_pending, rev):
        if u.history:
            st["rows_with_history"] += 1
        if u.tokens > MAX_TOKENS:
            quarantine_unit(u, [("too_long", f"{u.tokens} tokens")], st)
            st["reverse_blocked"]["original_too_long"] += 1
            continue
        if u.key in seen_keys:
            st["duplicate_rows_dropped"] += 1
        else:
            seen_keys[u.key] = sp["shard"]
            mt_units.append(u)
            st["original_direction_kept"] += 1
        # reverse direction "when the pair allows": reverse gates (copy gate if reverse is V->M) + length + dedupe
        if ru.direction == "vi_to_mvn" and stripped_mvn(ru.vi, ru.mvn, auth):
            st["reverse_blocked"]["stripped_mvn_target"] += 1
            continue
        rr = gates.pair(ru.vi, ru.mvn, ru.direction == "vi_to_mvn", sp["shard"], ru.history)
        if rr:
            st["reverse_blocked"][rr[0][0]] += 1
            continue
        if ru.tokens > MAX_TOKENS:
            st["reverse_blocked"]["too_long"] += 1
            continue
        if ru.key in seen_keys:
            st["reverse_blocked"]["duplicate"] += 1
            continue
        seen_keys[ru.key] = sp["shard"]
        mt_units.append(ru)
        st["reverse_emitted"] += 1
        st["reverse_rows_added"] += 1
    kept[sp["shard"]] = mt_units
    log(f"{sp['shard']}: raw={st['raw_rows']} kept={len(mt_units)} (orig {st['original_direction_kept']}, reverse "
        f"{st['reverse_emitted']}) q={dict(st['quarantined_by_reason'])}")

    # ------------------------------------------------------------------ token length for single-turn units
    singles = [u for sh, us in kept.items() if sh != "s5b_multiturn_dialogue" for u in us]
    lens = count_tokens(tok, [u.prompt() + u.completion() for u in singles])
    for u, n in zip(singles, lens):
        u.tokens = n
    for sh in list(kept):
        if sh == "s5b_multiturn_dialogue":
            continue
        ok = []
        for u in kept[sh]:
            if u.tokens > MAX_TOKENS:
                quarantine_unit(u, [("too_long", f"{u.tokens} tokens")], stats[sh])
                seen_keys.pop(u.key, None)
            else:
                ok.append(u)
        kept[sh] = ok

    # ------------------------------------------------------------------ legacy sample (stratified by legacy source)
    leg = kept.pop("legacy_purified")
    by_pid = defaultdict(list)
    for u in leg:
        by_pid[u.pid].append(u)
    groups = defaultdict(list)
    for pid, us in by_pid.items():
        groups[us[0].src_tag].append(pid)
    total_rows = sum(len(v) for v in by_pid.values())
    target = min(LEGACY_TARGET_ROWS, total_rows)
    rows_by_tag = {t: sum(len(by_pid[p]) for p in pids) for t, pids in groups.items()}
    alloc = {t: target * n / total_rows for t, n in rows_by_tag.items()}
    v12 = "data_v12"
    if v12 in alloc and alloc[v12] > LEGACY_V12_MAX_SHARE * target:
        extra = alloc[v12] - LEGACY_V12_MAX_SHARE * target
        alloc[v12] = LEGACY_V12_MAX_SHARE * target
        others = {t: rows_by_tag[t] - alloc[t] for t in alloc if t != v12}
        room = sum(max(0.0, x) for x in others.values())
        for t in others:
            alloc[t] += extra * max(0.0, others[t]) / room if room else 0
            alloc[t] = min(alloc[t], rows_by_tag[t])
    legacy_sel, legacy_reserve = [], []
    for t, pids in groups.items():
        rng.shuffle(pids)
        n = 0
        for p in pids:
            if n < alloc[t]:
                legacy_sel += by_pid[p]
                n += len(by_pid[p])
            else:
                legacy_reserve += by_pid[p]
    kept["legacy_purified"] = legacy_sel
    stats["legacy_purified"]["sample"] = {"target_rows": target, "selected_rows": len(legacy_sel),
                                          "reserve_rows": len(legacy_reserve),
                                          "selected_by_source": dict(Counter(u.src_tag for u in legacy_sel)),
                                          "v12_max_share": LEGACY_V12_MAX_SHARE}
    log(f"legacy sample: {len(legacy_sel)} rows selected, {len(legacy_reserve)} in reserve")

    # ------------------------------------------------------------------ short-share pre-fill from legacy reserve
    weights = {s["shard"]: s["weight"] for s in specs}

    def weighted_rows(pool):
        return sum(len(us) * weights[sh] for sh, us in pool.items())

    def weighted_short(pool):
        return sum(sum(1 for u in us if u.src_words <= SHORT_WORDS) * weights[sh] for sh, us in pool.items())

    est_total = weighted_rows(kept)
    est_short = weighted_short(kept)
    need = SHORT_TARGET_SHARE * est_total - est_short
    added_short_legacy = 0
    if need > 0:
        res_short = defaultdict(list)
        for u in legacy_reserve:
            res_short[u.pid].append(u)
        # pairs whose units are all short first, then pairs with at least one short unit (both directions kept)
        pids_all = [p for p, us in res_short.items() if all(x.src_words <= SHORT_WORDS for x in us)]
        pids_any = [p for p, us in res_short.items() if any(x.src_words <= SHORT_WORDS for x in us)
                    and not all(x.src_words <= SHORT_WORDS for x in us) and max(nwords(x.vi) for x in us) <= 8]
        rng.shuffle(pids_all)
        rng.shuffle(pids_any)
        pids = pids_all + pids_any
        for p in pids:
            if need <= 0:
                break
            kept["legacy_purified"] += res_short[p]
            added_short_legacy += len(res_short[p])
            need -= sum(1 for x in res_short[p] if x.src_words <= SHORT_WORDS) * (1 - SHORT_TARGET_SHARE)
    stats["legacy_purified"]["sample"]["short_prefill_rows"] = added_short_legacy
    log(f"short pre-fill from legacy reserve: +{added_short_legacy} rows")

    # ------------------------------------------------------------------ V26 length-balance s5a (prevent long-news dilution)
    s5a_us = kept.get("s5a_101k_consensus_vov4_bsl", [])
    if s5a_us:
        by_pid = defaultdict(list)
        for u in s5a_us:
            by_pid[u.pid].append(u)
        b_short, b_mid, b_long = [], [], []
        for pid, us in by_pid.items():
            w = nwords(us[0].vi)
            if w <= 12:
                b_short.append(pid)
            elif w <= 30:
                b_mid.append(pid)
            else:
                b_long.append(pid)
        rng.shuffle(b_mid)
        rng.shuffle(b_long)
        sel = []
        for p in b_short:
            sel += by_pid[p]
        n_mid = 0
        for p in b_mid:
            if n_mid >= S5A_CAP_LONG_13_30:
                break
            sel += by_pid[p]
            n_mid += len(by_pid[p])
        n_xl = 0
        for p in b_long:
            if n_xl >= S5A_CAP_XLONG_31P:
                break
            sel += by_pid[p]
            n_xl += len(by_pid[p])
        n_sh = sum(len(by_pid[p]) for p in b_short)
        log(f"V26 s5a length-balance: {len(s5a_us)} -> {len(sel)} rows (<=12w: {n_sh}, 13-30w: {n_mid}, >=31w: {n_xl})")
        kept["s5a_101k_consensus_vov4_bsl"] = sel

    # ------------------------------------------------------------------ dev split
    pool_units = [u for us in kept.values() for u in us]
    pair_units = defaultdict(list)
    for u in pool_units:
        pair_units[u.pid].append(u)
    shard_rows = Counter(u.shard for u in pool_units)
    total_pool = len(pool_units)
    quota = {}
    for sh, n in shard_rows.items():
        q = DEV_ROWS * n / total_pool
        if n >= 60:
            q = max(q, DEV_MIN_PER_SHARD)
        quota[sh] = q
    scale = DEV_ROWS / sum(quota.values())
    quota = {sh: q * scale for sh, q in quota.items()}
    # candidate pairs per (shard, length bucket): DEV_OVERSAMPLE x oversample
    strata = defaultdict(list)
    for pid, us in pair_units.items():
        sh = us[0].shard
        strata[(sh, len_bucket(nwords(us[0].vi)))].append(pid)
    cand = {}
    want = {}
    for (sh, lb), pids in strata.items():
        n_rows_stratum = sum(len(pair_units[p]) for p in pids)
        w = quota[sh] * n_rows_stratum / shard_rows[sh]
        want[(sh, lb)] = w
        rng.shuffle(pids)
        k = max(1, int(math.ceil(DEV_OVERSAMPLE * w / max(1.0, n_rows_stratum / len(pids))))) if w >= 0.5 else 0
        for p in pids[:k]:
            cand[p] = (sh, lb)
    log(f"dev: {len(cand)} candidate pairs over {len(strata)} strata")
    oi = OverlapIndex({p: [t for u in pair_units[p] for t in u.texts()[:2]] for p in cand})
    conflicts = defaultdict(set)
    text_memo = {}
    for u in pool_units:
        for t in u.texts():
            k = H.norm_key(t)
            m = text_memo.get(k)
            if m is None:
                m = oi.match(t)
                text_memo[k] = m
            for c in m:
                if c != u.pid:
                    conflicts[c].add(u.pid)
    dev_pids = []
    by_stratum = defaultdict(list)
    for p, s in cand.items():
        by_stratum[s].append(p)
    for s, pids in by_stratum.items():
        pids.sort(key=lambda p: (len(conflicts[p]), rng.random()))
        rows = 0.0
        for p in pids:
            if rows >= want[s] - 0.5 or len(conflicts[p]) > DEV_MAX_CONFLICTS:
                break
            dev_pids.append(p)
            rows += len(pair_units[p])
    # trim / top-up to exactly DEV_ROWS rows
    dev_pids_set = set()
    dev_units = []
    rng.shuffle(dev_pids)
    for p in sorted(dev_pids, key=lambda p: len(conflicts[p])):
        if len(dev_units) + len(pair_units[p]) > DEV_ROWS:
            continue
        dev_pids_set.add(p)
        dev_units += pair_units[p]
    if len(dev_units) < DEV_ROWS:
        rest = [p for p in cand if p not in dev_pids_set and len(conflicts[p]) <= DEV_MAX_CONFLICTS]
        rest.sort(key=lambda p: (len(conflicts[p]), rng.random()))
        for p in rest:
            if len(dev_units) >= DEV_ROWS:
                break
            if len(dev_units) + len(pair_units[p]) > DEV_ROWS:
                continue
            dev_pids_set.add(p)
            dev_units += pair_units[p]
    # remove dev pairs + conflicting rows from train
    knocked = set()
    for p in dev_pids_set:
        knocked |= conflicts[p] - dev_pids_set
    for sh in kept:
        ok = []
        for u in kept[sh]:
            if u.pid in dev_pids_set:
                continue
            if u.pid in knocked:
                quarantine_unit(u, [("dev_overlap", "shares exact/containment/6-gram material with a dev pair")],
                                stats[sh])
                continue
            ok.append(u)
        kept[sh] = ok
    # verify with an independent LeakGuard over dev texts (exact / containment / ngram must be 0)
    dev_guard = H.LeakGuard([t for u in dev_units for t in u.texts()[:2]])
    dev_overlap_hits = Counter()
    for sh, us in kept.items():
        bad = []
        for u in us:
            for t in u.texts():
                kinds = {k for k, _, _ in dev_guard.check_all(t)}
                if kinds & {"exact", "containment", "ngram"}:
                    bad.append(u)
                    for k in kinds:
                        dev_overlap_hits[k] += 1
                    break
        if bad:
            bad_ids = {id(x) for x in bad}
            for u in bad:
                quarantine_unit(u, [("dev_overlap", "verify pass: exact/containment/ngram vs dev")], stats[sh])
            kept[sh] = [u for u in us if id(u) not in bad_ids]
    dev_check = Counter()
    for us in kept.values():
        for u in us:
            for t in u.texts():
                for k, _, _ in dev_guard.check_all(t):
                    dev_check[k] += 1
    log(f"dev: {len(dev_units)} rows from {len(dev_pids_set)} pairs; knocked out {len(knocked)} train pairs; "
        f"verify-pass removals={sum(dev_overlap_hits.values())}; residual dev/train exact+containment+ngram="
        f"{dev_check['exact'] + dev_check['containment'] + dev_check['ngram']} (jaccard={dev_check['jaccard']}, "
        f"edit={dev_check['edit']} informational)")
    assert dev_check["exact"] + dev_check["containment"] + dev_check["ngram"] == 0

    # ------------------------------------------------------------------ assemble train with weights
    train: list[Unit] = []
    for sh, us in kept.items():
        stats[sh]["kept_unique_rows"] = len(us)
        for _ in range(weights[sh]):
            train += us
    copies = Counter(id(u) for u in train)
    n_short = sum(1 for u in train if u.src_words <= SHORT_WORDS)
    short_before = n_short / len(train)
    upsampled_short = 0
    if short_before < SHORT_TARGET_SHARE:
        # upsample short rows round-robin (short anchor shards first), never above SHORT_MAX_COPIES copies per row
        uniq_short = {}
        for u in train:
            if u.src_words <= SHORT_WORDS:
                uniq_short[id(u)] = u
        order = sorted(uniq_short.values(), key=lambda u: (weights[u.shard] < UPWEIGHT, rng.random()))
        progress = True
        while n_short / len(train) < SHORT_TARGET_SHARE and progress:
            progress = False
            for u in order:
                if n_short / len(train) >= SHORT_TARGET_SHARE:
                    break
                if copies[id(u)] < SHORT_MAX_COPIES:
                    train.append(u)
                    copies[id(u)] += 1
                    n_short += 1
                    upsampled_short += 1
                    progress = True
    short_share = n_short / len(train)
    # direction balance: drop surplus M->V-only (ASR / multiturn) rows if needed
    dcount = Counter(u.direction for u in train)
    v2m_share = dcount["vi_to_mvn"] / len(train)
    dropped_for_balance = 0
    if not (DIR_LO <= v2m_share <= DIR_HI):
        maj = "mvn_to_vi" if v2m_share < DIR_LO else "vi_to_mvn"
        mino = dcount["vi_to_mvn" if maj == "mvn_to_vi" else "mvn_to_vi"]
        max_maj = int(mino * 0.55 / 0.45)
        surplus = dcount[maj] - max_maj
        idx = [i for i, u in enumerate(train) if u.direction == maj and u.shard in
               ("s3d_asr_noise_dialect", "s5b_multiturn_dialogue", "legacy_purified") and u.src_words > SHORT_WORDS]
        rng.shuffle(idx)
        drop = set(idx[:max(0, surplus)])
        train = [u for i, u in enumerate(train) if i not in drop]
        dropped_for_balance = len(drop)
        dcount = Counter(u.direction for u in train)
        v2m_share = dcount["vi_to_mvn"] / len(train)
    rng.shuffle(train)
    rng.shuffle(dev_units)
    log(f"train rows={len(train)} short_share={short_share:.4f} (before upsampling {short_before:.4f}, +{upsampled_short}) "
        f"v2m_share={v2m_share:.4f}")

    # ------------------------------------------------------------------ final asserts (re-parse what is written)
    def audit_rows(rows: list[dict]) -> dict:
        c = Counter()
        ex = defaultdict(list)
        for r in rows:
            p = H.parse_training_row(r)
            texts = [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2])]
            for t in texts:
                hits = guard.check_all(t)
                if hits:
                    c["leak_hits"] += 1
                    if any(k == "containment" for k, _, _ in hits):
                        c["containment_hits"] += 1
                    if len(ex["leak"]) < 5:
                        ex["leak"].append((t[:120], hits[0][0], hits[0][1][:80]))
                    break
            if any(H.has_cjk_thai(t) for t in texts) or H.has_cjk_thai(r["prompt"]):
                c["cjk"] += 1
            mv_pairs = [(p["vi"], p["mvn"])] + [((h[1], h[2]) if h[0] == "vi_to_mvn" else (h[2], h[1]))
                                                for h in p["history"]]
            for hv, hm in mv_pairs:
                if H.english_tokens(hm, auth, hv or None):
                    c["english"] += 1
                    break
            for hv, hm in mv_pairs:
                if [t for t in H.rpa_shaped_tokens(hm, auth, hv or None) if t not in gates.agents_forms]:
                    c["rpa"] += 1
                    break
            for hv, hm in mv_pairs:
                if H.banned_rpa_table_hit(hm):
                    c["banned_rpa_table"] += 1
                    break
            if p["direction"] == "vi_to_mvn" and stripped_mvn(p["vi"], p["mvn"], auth):
                c["stripped_target"] += 1
            if p["direction"] == "vi_to_mvn" and any(auth.auth_hits(g) <= UNATTESTED_COPY_MAX_AUTH
                                                     for g in H.copied_vi_ngrams(p["vi"], p["mvn"], auth)):
                c["unattested_copy"] += 1
            if not r["prompt"].startswith(hyg.HY18_BOS + hyg.SYS_PROMPT + hyg.HY18_SYS_END + hyg.HY18_USR) \
                    or not r["prompt"].endswith(hyg.HY18_AST) or not r["completion"].endswith(hyg.HY18_EOS):
                c["template_mismatch"] += 1
        return {"counts": dict(c), "examples": dict(ex)}

    train_rows = [u.out() for u in train]
    dev_rows = [u.out() for u in dev_units]
    log("final audit (leak / containment / cjk / english / rpa / template) over train + dev ...")
    aud_train = audit_rows(train_rows)
    aud_dev = audit_rows(dev_rows)
    mj = max_jaccard([t for u in set(train) | set(dev_units) for t in u.texts()], guard.keys)
    log(f"audit train={aud_train['counts']} dev={aud_dev['counts']} max_jaccard={mj[0]:.3f}")
    for name, aud in (("train", aud_train), ("dev", aud_dev)):
        cc = aud["counts"]
        assert cc.get("leak_hits", 0) == 0, (name, aud)
        assert cc.get("containment_hits", 0) == 0, (name, aud)
        assert cc.get("cjk", 0) == 0, (name, aud)
        assert cc.get("english", 0) == 0, (name, aud)
        assert cc.get("rpa", 0) == 0, (name, aud)
        assert cc.get("banned_rpa_table", 0) == 0, (name, aud)
        assert cc.get("template_mismatch", 0) == 0, (name, aud)
        assert cc.get("stripped_target", 0) == 0, (name, aud)
        assert cc.get("unattested_copy", 0) == 0, (name, aud)
    assert mj[0] < H.JACCARD_THRESH, mj
    tk = [u.tokens for u in train]
    assert max(tk) <= MAX_TOKENS
    # dedupe check: unique (direction, src, tgt) keys before weighting
    uniq_train_units = {id(u): u for u in train}
    assert len({u.key for u in uniq_train_units.values()}) == len(uniq_train_units)
    assert not ({u.key for u in uniq_train_units.values()} & {u.key for u in dev_units})

    # ------------------------------------------------------------------ manifest
    def hist_words(units):
        return dict(sorted(Counter(len_bucket(u.src_words) for u in units).items()))

    def hist_tokens(units):
        edges = [64, 128, 256, 384, 512, 768, 1024]
        c = Counter()
        for u in units:
            for e in edges:
                if u.tokens <= e:
                    c[f"<={e}"] += 1
                    break
        return {f"<={e}": c.get(f"<={e}", 0) for e in edges}

    train_by_shard = Counter(u.shard for u in train)
    dev_by_shard = Counter(u.shard for u in dev_units)
    per_source = {}
    for sh, st in stats.items():
        qtot = sum(st["quarantined_by_reason"].values())
        base = st["candidate_rows"] or 1
        q_excl_dev = qtot - st["quarantined_by_reason"].get("dev_overlap", 0)
        frac = q_excl_dev / base
        entry = {k: (dict(v) if isinstance(v, Counter) else v) for k, v in st.items()}
        entry["quarantined_total"] = qtot
        entry["quarantine_fraction_of_candidate_rows"] = round(frac, 4)
        entry["quarantine_fraction_by_reason"] = {k: round(v / base, 4) for k, v in
                                                  sorted(st["quarantined_by_reason"].items(),
                                                         key=lambda x: -x[1])}
        entry["train_rows_after_weighting"] = train_by_shard.get(sh, 0)
        entry["dev_rows"] = dev_by_shard.get(sh, 0)
        if frac > 0.25:
            smp = {}
            for rsn, lst in q_samples[sh].items():
                lst2 = list(lst)
                random.Random(7).shuffle(lst2)
                smp[rsn] = lst2[:10]
            entry["rejected_samples_10_per_reason"] = smp
        per_source[sh] = entry
    q_reason = Counter(q["reason"] for q in quarantine)
    manifest = {
        "version": "v26_final_hy_mt3",
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "builder": "qwen25_hmong_mvn_package/g4_v25/build_v26_final_data.py",
        "seed": a.seed,
        "student_template": "hygiene_v25.format_student_prompt == hygiene_v23.format_hy18_prompt; completion = target + "
                            f"{hyg.HY18_EOS} (eos id {hyg.HY18_EOS_ID})",
        "tokenizer_for_lengths": tok_src,
        "config": {"max_tokens": MAX_TOKENS, "dev_rows": DEV_ROWS, "short_words": SHORT_WORDS,
                   "short_min_share": SHORT_MIN_SHARE, "short_target_share": SHORT_TARGET_SHARE,
                   "short_max_copies": SHORT_MAX_COPIES, "upweight": UPWEIGHT,
                   "legacy_target_rows": LEGACY_TARGET_ROWS, "s3d_cap_pairs": S3D_CAP,
                   "unattested_copy_max_auth_hits": UNATTESTED_COPY_MAX_AUTH,
                   "poison_thresholds": {"min_support": P_MIN_SUPPORT, "m_coverage": P_M_COVERAGE, "m_lift": P_M_LIFT,
                                         "m_share": P_M_SHARE, "m_max_meaning": P_M_MAX_MEANING,
                                         "explain_share": P_EXPL_SHARE, "explain_lift": P_EXPL_LIFT,
                                         "w_share": P_W_SHARE, "w_lift": P_W_LIFT, "max_pair_words": P_MAX_PAIR_WORDS,
                                         "m_recall": P_M_RECALL, "max_row_vi_words": P_MAX_ROW_WORDS, "min_expected_cooc": P_MIN_EXPECTED}},
        "gates": __doc__.split("Gates (every row;", 1)[1].split("Usage:", 1)[0].strip(),
        "protected": {"keys": len(guard.keys), "snapshot": str(H.PROTECTED_SNAPSHOT)},
        "auth_index": {"lines": auth.n_lines, "tokens": auth.total_tokens, "tone_letters": auth.tone_letters()},
        "rpa_exempt_agents_forms": sorted(gates.agents_forms),
        "leak_sibling": {"authentic_lines_containing_protected": n_sib_lines, "spans": len(sib)},
        "poison_index_pairs": poison.N,
        "counts": {
            "train_rows": len(train), "train_unique_rows": len(uniq_train_units), "dev_rows": len(dev_units),
            "dev_pairs": len(dev_pids_set), "quarantine_rows": len(quarantine),
            "train_by_shard": dict(train_by_shard.most_common()), "dev_by_shard": dict(dev_by_shard.most_common()),
            "train_by_direction": dict(dcount), "dev_by_direction": dict(Counter(u.direction for u in dev_units)),
            "direction_balance_v2m_share": round(v2m_share, 4),
            "dropped_for_direction_balance": dropped_for_balance,
            "short_share_src_le_4_words": round(short_share, 4),
            "short_share_before_upsampling": round(short_before, 4),
            "short_upsampled_rows": upsampled_short,
            "short_rows": n_short,
            "short_unique_rows": len({id(u) for u in train if u.src_words <= SHORT_WORDS}),
            "short_copies_histogram": dict(sorted(Counter(c for i, c in Counter(
                id(u) for u in train if u.src_words <= SHORT_WORDS).items()).items())),
            "short_unique_by_shard": dict(Counter(u.shard for u in {id(x): x for x in train
                                                                     if x.src_words <= SHORT_WORDS}.values()).most_common()),
            "train_src_word_histogram": hist_words(train), "dev_src_word_histogram": hist_words(dev_units),
            "train_token_histogram": hist_tokens(train), "dev_token_histogram": hist_tokens(dev_units),
            "train_max_tokens": max(tk), "train_mean_tokens": round(sum(tk) / len(tk), 1),
            "multiturn_rows_in_train": sum(1 for u in train if u.history),
        },
        "asserts": {
            "leak_hits": aud_train["counts"].get("leak_hits", 0) + aud_dev["counts"].get("leak_hits", 0),
            "containment_hits": aud_train["counts"].get("containment_hits", 0)
            + aud_dev["counts"].get("containment_hits", 0),
            "max_jaccard_vs_protected": round(mj[0], 4), "max_jaccard_text": mj[1], "max_jaccard_protected": mj[2],
            "max_jaccard_note": "exact when >= 0.5 (prefix filter floor), both sides >= 6 distinct words",
            "english_rows": aud_train["counts"].get("english", 0) + aud_dev["counts"].get("english", 0),
            "rpa_rows": aud_train["counts"].get("rpa", 0) + aud_dev["counts"].get("rpa", 0),
            "cjk_rows": aud_train["counts"].get("cjk", 0) + aud_dev["counts"].get("cjk", 0),
            "banned_rpa_table_rows": aud_train["counts"].get("banned_rpa_table", 0)
            + aud_dev["counts"].get("banned_rpa_table", 0),
            "template_mismatch_rows": aud_train["counts"].get("template_mismatch", 0)
            + aud_dev["counts"].get("template_mismatch", 0),
            "stripped_v2m_target_rows": aud_train["counts"].get("stripped_target", 0)
            + aud_dev["counts"].get("stripped_target", 0),
            "unattested_copy_v2m_rows": aud_train["counts"].get("unattested_copy", 0)
            + aud_dev["counts"].get("unattested_copy", 0),
            "dev_train_exact_containment_ngram": dev_check["exact"] + dev_check["containment"] + dev_check["ngram"],
            "dev_train_informational": {"jaccard": dev_check["jaccard"], "edit": dev_check["edit"]},
            "dev_train_key_overlap": 0,
            "duplicate_unique_keys_in_train": 0,
        },
        "quarantine_by_reason": dict(q_reason.most_common()),
        "per_source": per_source,
        "logs": {
            "web_attestation_poison_counts": dict(gates.web_poison_log.most_common()),
            "lexical_poison_top": gates.poison_log.most_common(60),
            "unattested_copy_top": gates.copy_log.most_common(60),
            "rpa_shaped_top": gates.rpa_log.most_common(60),
            "english_top": gates.en_log.most_common(60),
            "case_authored_v22_groups": {k: dict(v) for k, v in gates.case_log.items()},
        },
    }
    if a.dry_run:
        (Path(H.V25_DATA) / "cache").mkdir(parents=True, exist_ok=True)
        prev = Path(H.V25_DATA) / "cache" / "manifest_v25_dryrun.json"
        prev.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"dry run: manifest preview -> {prev}")
    else:
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, rows in (("train_v26_final.jsonl", train_rows), ("dev_v26_final.jsonl", dev_rows), ("quarantine_v26_final.jsonl", quarantine)):
            with open(out_dir / name, "w", encoding="utf-8", newline="\n") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
        (out_dir / "manifest_v26_final.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        log(f"wrote {out_dir}")

    # ------------------------------------------------------------------ summary
    print("\n================ V26 FINAL data summary ================")
    print(f"train rows {len(train)} (unique {len(uniq_train_units)}) | dev rows {len(dev_units)} | quarantine {len(quarantine)}")
    print(f"direction v2m share {v2m_share:.4f} | short share {short_share:.4f} | max tokens {max(tk)}")
    print(f"asserts: {json.dumps(manifest['asserts'], ensure_ascii=False)}")
    print("per source: candidate rows -> quarantined fraction (top reasons) -> train rows / dev rows")
    for sh, e in per_source.items():
        top = list(e["quarantine_fraction_by_reason"].items())[:4]
        print(f"  {sh:32s} cand={e['candidate_rows']:7d} q={e['quarantine_fraction_of_candidate_rows']:.3f} "
              f"{top} train={e['train_rows_after_weighting']} dev={e['dev_rows']}")
    s5b = per_source.get("s5b_multiturn_dialogue", {})
    print(f"s5b: original kept {s5b.get('original_direction_kept')} | reverse emitted {s5b.get('reverse_emitted')} | "
          f"reverse blocked {s5b.get('reverse_blocked')}")
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
