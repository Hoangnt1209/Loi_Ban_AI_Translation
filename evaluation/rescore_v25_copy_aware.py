#!/usr/bin/env python3
"""
V25 copy-aware, fixed-judge RESCORING of existing suite outputs (no model is run here).

Inputs: any of the 8 suite output JSONs (raw324 / police24 / field40 / redteam80 / user30 /
hackathon50 / blind100 / multiturn100), optionally carrying fixed-judge back-translations
('back_vi_judge' / '<model>_back_vi_judge', see eval_common_v25.py judge ...).

Per case and per suite it computes:
  * chrF++ (sacrebleu CHRF(word_order=2) if installed, else a local chrF++):
      - rt_self   : back_vi (evaluated model back-translates ITSELF) vs Vietnamese source
      - rt_judge  : back_vi_judge (fixed judge model) vs Vietnamese source
      - ref       : hyp vs human reference (raw324, multiturn100 only)
  * copy_ratio            : share of output words copied verbatim from the source
                            (digits, acronyms and capitalised names excluded)
  * unattested_copy_ratio : (V->M) share of output words that are copies AND not attested in authentic MVN
                            (copied bigram/unigram with < 3 authentic hits and not allowed_loan)
  * untranslated_ratio    : (M->V) copied source words that are not Vietnamese vocabulary
  * rt_*_masked           : chrF++ after removing copied words from BOTH source and back-translation,
                            i.e. how much meaning survives that is NOT explained by verbatim copying
  * loop flag, digit mismatch, banned RPA/EN hits (AGENTS.md table as in hygiene_v23), unattested
    foreign tokens (data-derived), and hygiene_v25 english/rpa detectors when available
  * shadow tag            : max word-Jaccard (and substring containment) of the test source/reference vs
                            the given --train jsonl(s): exact / shadow (>=0.80 or contained) / near (>=0.60)

Writes a markdown + JSON report comparing models side by side.

Examples:
  python -X utf8 evaluation/rescore_v25_copy_aware.py --auto-dir evaluation/daily_qa_round \
      --models v22_apex,v23_apex_soup50,v24_apex \
      --train qwen25_hmong_mvn_package/data_v21_platinum/train_v22_apex.jsonl \
      --out-prefix evaluation/daily_qa_round/rescore_v25_baseline
  python -X utf8 evaluation/rescore_v25_copy_aware.py --input v24=evaluation/daily_qa_round/v24_apex_iq4_police24.json ...
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import pickle
import re
import statistics
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PKG = ROOT / "qwen25_hmong_mvn_package"
sys.path.insert(0, str(PKG / "g4_v23"))
sys.path.insert(0, str(PKG / "g4_v25"))
import hygiene_v23 as hyg23  # noqa: E402

try:  # task A interface (optional)
    import hygiene_v25 as hyg25  # type: ignore  # noqa: E402
except Exception:  # pragma: no cover
    hyg25 = None

AUTH_JSONL = PKG / "data_v21_platinum" / "untapped_authentic_mvn.jsonl"
STAGE2_JSONL = PKG / "data_v21_platinum" / "stage2_vov4_mined_qe.jsonl"
DEFAULT_TRAIN = PKG / "data_v21_platinum" / "train_v22_apex.jsonl"
CACHE_DIR = Path(os.environ.get("MONGLINK_V25_CACHE", str(Path(os.environ.get("TEMP", ".")) / "monglink_v25_cache")))

UNATTESTED_MAX = 3          # < 3 authentic hits => unattested
LOAN_MIN_AUTH = 20          # fallback allowed_loan: >= 20 authentic hits of the loan itself
VI_VOCAB_MIN = 3

WORD_RE = re.compile(r"[^\W_]+(?:[-'][^\W_]+)*", re.UNICODE)
HY_EOS = "<｜hy_place▁holder▁no▁2｜>"
HY_AST = "<｜hy_Assistant｜>"

# ---------------------------------------------------------------------------------------------
# chrF++
# ---------------------------------------------------------------------------------------------
try:
    from sacrebleu.metrics import CHRF as _CHRF

    _CHRFPP = _CHRF(word_order=2)
    CHRF_IMPL = "sacrebleu CHRF(word_order=2)"

    def chrfpp(hyp: str, ref: str) -> float:
        return float(_CHRFPP.sentence_score(hyp or "", [ref or ""]).score)

    def chrfpp_corpus(hyps: list[str], refs: list[str]) -> float:
        return float(_CHRFPP.corpus_score(hyps, [refs]).score)
except Exception:  # pragma: no cover - local fallback
    CHRF_IMPL = "local chrF++ (char 6, word 2, beta 2)"

    def _ngr(seq, n):
        return Counter(tuple(seq[i:i + n]) for i in range(len(seq) - n + 1))

    _PUNCTS = set("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")

    def _words(sent):
        # same as sacrebleu CHRF._remove_punctuation: split one leading/trailing punctuation mark off each word
        out = []
        for w in sent.split():
            if len(w) > 1 and w[-1] in _PUNCTS:
                out += [w[:-1], w[-1]]
            elif len(w) > 1 and w[0] in _PUNCTS:
                out += [w[0], w[1:]]
            else:
                out.append(w)
        return out

    def _stats(hyp, ref):
        st = []
        hc, rc = "".join(hyp.split()), "".join(ref.split())
        for n in range(1, 7):
            h, r = _ngr(hc, n), _ngr(rc, n)
            st.append((sum((h & r).values()), sum(h.values()), sum(r.values())))
        hw, rw = _words(hyp), _words(ref)
        for n in range(1, 3):
            h, r = _ngr(hw, n), _ngr(rw, n)
            st.append((sum((h & r).values()), sum(h.values()), sum(r.values())))
        return st

    def _f(st, beta=2.0):
        ps, rs = [], []
        for m, h, r in st:
            if h > 0 and r > 0:
                ps.append(m / h)
                rs.append(m / r)
        if not ps:
            return 0.0
        p, r = sum(ps) / len(ps), sum(rs) / len(rs)
        if p + r == 0:
            return 0.0
        return 100 * (1 + beta ** 2) * p * r / (beta ** 2 * p + r)

    def chrfpp(hyp, ref):
        return _f(_stats(hyp or "", ref or ""))

    def chrfpp_corpus(hyps, refs):
        tot = None
        for h, r in zip(hyps, refs):
            st = _stats(h or "", r or "")
            tot = st if tot is None else [tuple(a + b for a, b in zip(x, y)) for x, y in zip(tot, st)]
        return _f(tot or [])


# ---------------------------------------------------------------------------------------------
# Tokenisation helpers
# ---------------------------------------------------------------------------------------------
def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def words_with_meta(text: str) -> list[dict]:
    """Word tokens with original casing and sentence-initial flag."""
    t = nfc(text)
    out = []
    prev_end = 0
    for m in WORD_RE.finditer(t):
        before = t[prev_end:m.start()]
        initial = (not out) or bool(re.search(r"[.!?:;\n\"“(]\s*$", before))
        out.append({"w": m.group(0), "k": m.group(0).casefold(), "initial": initial})
        prev_end = m.end()
    return out


def is_excluded(tok: dict, src_name_keys: set[str]) -> bool:
    w = tok["w"]
    if any(ch.isdigit() for ch in w):
        return True
    letters = [c for c in w if c.isalpha()]
    if len(letters) >= 2 and all(c.isupper() for c in letters):  # acronym (OTP, CCCD, QR, AI)
        return True
    if any(c.isupper() for c in w[1:]):  # internal caps (VNeID)
        return True
    if w[:1].isupper() and not tok["initial"]:  # capitalised name mid-sentence
        return True
    if tok["k"] in src_name_keys:
        return True
    return False


def name_keys(src_toks: list[dict]) -> set[str]:
    """Tokens capitalised mid-sentence in the source (person/place names)."""
    return {t["k"] for t in src_toks if t["w"][:1].isupper() and not t["initial"]}


def norm_key(s: str) -> str:
    return " ".join(m.group(0).casefold() for m in WORD_RE.finditer(nfc(s)))


# ---------------------------------------------------------------------------------------------
# Authentic MVN index (hygiene_v25.AuthIndex if available, else local fallback)
# ---------------------------------------------------------------------------------------------
class _FallbackAuth:
    source = "fallback(untapped_authentic_mvn minus _vi_)"

    def __init__(self, uni: Counter, bi: Counter, n_lines: int):
        self.uni, self.bi, self.n_lines = uni, bi, n_lines

    def count(self, ngram: str) -> int:
        k = norm_key(ngram)
        return self.bi.get(k, 0) if " " in k else self.uni.get(k, 0)

    @classmethod
    def load_or_build(cls, cache_path: Path):
        if cache_path.exists() and cache_path.stat().st_mtime >= AUTH_JSONL.stat().st_mtime:
            with gzip.open(cache_path, "rb") as f:
                uni, bi, n = pickle.load(f)
            return cls(uni, bi, n)
        uni, bi, n = Counter(), Counter(), 0
        with AUTH_JSONL.open(encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if "_vi_" in str(r.get("source", "")):
                    continue
                toks = norm_key(r.get("mvn", "")).split()
                n += 1
                uni.update(toks)
                bi.update(f"{a} {b}" for a, b in zip(toks, toks[1:]))
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(cache_path, "wb") as f:
            pickle.dump((uni, bi, n), f)
        return cls(uni, bi, n)


class AuthAdapter:
    """Uniform .count(ngram) / .allowed(ngram) over hygiene_v25.AuthIndex or the local fallback."""

    def __init__(self):
        self.h25 = None
        self.source = None
        if hyg25 is not None and hasattr(hyg25, "AuthIndex"):
            try:
                self.h25 = hyg25.AuthIndex.load_or_build()  # task-A default cache (data_v25_hy_mt3/cache, gitignored)
                self.source = "hygiene_v25.AuthIndex"
            except Exception as e:  # pragma: no cover
                print(f"[warn] hygiene_v25.AuthIndex failed ({e!r}); using fallback", flush=True)
                self.h25 = None
        self.fb = _FallbackAuth.load_or_build(CACHE_DIR / "auth_index_fallback.pkl.gz")
        if self.source is None:
            self.source = _FallbackAuth.source
        self._loan_cache: dict[str, bool] = {}

    def count(self, ngram: str) -> int:
        if self.h25 is not None:
            fn = getattr(self.h25, "auth_hits", None)
            if callable(fn):
                return int(fn(ngram))
            k = norm_key(ngram)
            for attr in (("bigram", "bigrams", "bi", "bigram_counts") if " " in k else ("unigram", "unigrams", "uni", "unigram_counts")):
                d = getattr(self.h25, attr, None)
                if isinstance(d, dict):
                    return int(d.get(k, 0))
        return self.fb.count(ngram)

    def allowed_loan(self, ngram: str) -> bool:
        k = norm_key(ngram)
        if k in self._loan_cache:
            return self._loan_cache[k]
        ok = None
        if self.h25 is not None and hasattr(hyg25, "allowed_loan"):
            ok = bool(hyg25.allowed_loan(k, self.h25))
        if ok is None:
            ok = self.count(k) >= LOAN_MIN_AUTH
        self._loan_cache[k] = ok
        return ok

    def attested(self, ngram: str) -> bool:
        return self.count(ngram) >= UNATTESTED_MAX or self.allowed_loan(ngram)


class ViVocab:
    """
    A word counts as Vietnamese if it occurs >= VI_VOCAB_MIN times on the Vietnamese side of parallel data AND its
    relative frequency there is >= half its relative frequency in authentic MVN (filters MVN words that leaked into
    Vietnamese training targets, e.g. 'côx', 'cur', 'hu').
    """

    def __init__(self, vi_counts: Counter, auth: "AuthAdapter"):
        self.vi = vi_counts
        self.vi_total = max(1, sum(vi_counts.values()))
        self.auth = auth
        self.auth_total = max(1, sum(auth.fb.uni.values()))
        self._c: dict[str, bool] = {}

    def is_vi(self, w: str) -> bool:
        h = self.auth.h25
        if h is not None and hasattr(h, "is_vietnamese"):
            return bool(h.is_vietnamese(w))
        if w not in self._c:
            c = self.vi.get(w, 0)
            self._c[w] = c >= VI_VOCAB_MIN and (c / self.vi_total) >= 0.5 * (self.auth.fb.uni.get(w, 0) / self.auth_total)
        return self._c[w]

    def __len__(self):
        return len(self.vi)


def build_vi_vocab(train_paths: list[Path]) -> Counter:
    """Vietnamese word vocabulary from the Vietnamese SIDE of parallel data (data-derived, cached)."""
    key = "_".join(sorted(p.stem for p in train_paths)) or "none"
    cache = CACHE_DIR / f"vi_vocab_{key}.pkl.gz"
    srcs = [STAGE2_JSONL, *train_paths]
    if cache.exists() and all(cache.stat().st_mtime >= p.stat().st_mtime for p in srcs if p.exists()):
        with gzip.open(cache, "rb") as f:
            return pickle.load(f)
    vocab = Counter()
    if STAGE2_JSONL.exists():
        with STAGE2_JSONL.open(encoding="utf-8") as fh:
            for line in fh:
                vocab.update(norm_key(json.loads(line).get("vi", "")).split())
    for p in train_paths:
        for side_vi, _ in iter_train_sides(p, want_vi=True):
            vocab.update(norm_key(side_vi).split())
    cache.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(cache, "wb") as f:
        pickle.dump(vocab, f)
    return vocab


# ---------------------------------------------------------------------------------------------
# Training-set shadow index
# ---------------------------------------------------------------------------------------------
def _split_prompt(prompt: str) -> tuple[str | None, str]:
    body = prompt.split(HY_AST)[0]
    for inst, d in ((hyg23.INST_V2M, "vi_to_mvn"), (hyg23.INST_M2V, "mvn_to_vi")):
        i = body.rfind(inst + "\n")
        if i >= 0:
            return d, body[i + len(inst) + 1:]
    return None, body


def iter_train_sides(path: Path, want_vi: bool = False):
    """Yields (text, side) for every train row side. With want_vi=True yields only Vietnamese sides."""
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except Exception:
                continue
            direction = r.get("direction")
            if "prompt" in r:
                d, src = _split_prompt(r["prompt"])
                direction = direction or d
                tgt = (r.get("completion") or "").replace(HY_EOS, "")
            else:
                src, tgt = r.get("vi") or r.get("src") or "", r.get("mvn") or r.get("tgt") or ""
                direction = direction or "vi_to_mvn"
            if want_vi:
                if direction == "vi_to_mvn":
                    yield src, "vi"
                elif direction == "mvn_to_vi":
                    yield tgt, "vi"
            else:
                yield src, "src"
                yield tgt, "tgt"


class ShadowIndex:
    def __init__(self, train_paths: list[Path]):
        import numpy as np
        from scipy import sparse

        self.np, self.sparse = np, sparse
        self.paths = train_paths
        texts = []
        for p in train_paths:
            texts.extend(t for t, _ in iter_train_sides(p))
        keys = [norm_key(t) for t in texts if t and t.strip()]
        self.keys = keys
        self.exact = set(keys)
        # short-string edit-distance candidates: every unique train side, bucketed by character length
        self.by_len: dict[int, list[str]] = defaultdict(list)
        for k in self.exact:
            if len(k) <= 96:
                self.by_len[len(k)].append(k)
        import array
        grams = array.array("q")
        for k in keys:
            w = k.split()
            for n in (5, 6):
                for i in range(len(w) - n + 1):
                    grams.append(hash(" ".join(w[i:i + n])))
        self.grams = np.unique(np.frombuffer(grams, dtype=np.int64)) if len(grams) else np.zeros(0, dtype=np.int64)
        self.blob = "\n" + "\n".join(" " + k + " " for k in keys) + "\n"
        self.vocab: dict[str, int] = {}
        rows, cols = [], []
        self.sizes = []
        for i, k in enumerate(keys):
            ts = set(k.split())
            self.sizes.append(len(ts))
            for t in ts:
                j = self.vocab.setdefault(t, len(self.vocab))
                rows.append(i)
                cols.append(j)
        self.sizes = np.asarray(self.sizes, dtype=np.float32)
        self.T = sparse.csr_matrix((np.ones(len(rows), dtype=np.float32), (rows, cols)), shape=(len(keys), max(1, len(self.vocab))))
        self.TT = self.T.T.tocsr()
        self.n_rows = len(keys)

    def query(self, text: str) -> dict:
        np = self.np
        k = norm_key(text)
        out = {"n_words": len(k.split()), "max_jaccard": 0.0, "min_edit": None, "exact": False, "contained": False,
               "shared_ngram": None, "nearest": None}
        if not k:
            return out
        words = k.split()
        ts = set(words)
        idx = [self.vocab[t] for t in ts if t in self.vocab]
        if idx:
            q = np.zeros(self.T.shape[1], dtype=np.float32)
            q[idx] = 1.0
            inter = self.T @ q
            nz = inter.nonzero()[0]
            if len(nz):
                jac = inter[nz] / (len(ts) + self.sizes[nz] - inter[nz])
                order = np.argsort(-jac)[:50]
                out["max_jaccard"] = round(float(jac[order[0]]), 4)
                out["nearest"] = self.keys[int(nz[order[0]])][:120]
                if len(words) < 6:  # short strings: normalised char edit distance among top Jaccard candidates
                    best = None
                    for j in order:
                        cand = self.keys[int(nz[j])]
                        if abs(len(cand) - len(k)) > 0.3 * max(len(k), 1):
                            continue
                        d = levenshtein(k, cand) / max(len(k), len(cand), 1)
                        if best is None or d < best:
                            best = d
                            out["nearest"] = cand[:120]
                    out["min_edit"] = round(best, 4) if best is not None else None
        if len(words) < 6:
            # exhaustive search (the Jaccard top-50 above misses near-duplicates hidden among tied candidates,
            # and strings sharing no whole word): any train side within normalised edit distance 0.30
            hit = self._closest_short(k, 0.30)
            if hit is not None and (out["min_edit"] is None or hit[1] < out["min_edit"]):
                out["min_edit"] = round(hit[1], 4)
                out["nearest"] = hit[0][:120]
        out["exact"] = k in self.exact
        out["contained"] = len(words) >= 6 and (" " + k + " ") in self.blob
        if len(words) >= 6:
            n = 5 if len(words) <= 9 else 6
            for i in range(len(words) - n + 1):
                g = " ".join(words[i:i + n])
                h = hash(g)
                pos = np.searchsorted(self.grams, h)
                if pos < len(self.grams) and self.grams[pos] == h:
                    out["shared_ngram"] = g
                    break
        return out


def _closest_short(self, k: str, cutoff: float):
    """Closest train side with levenshtein/max(len) <= cutoff, or None. Length bound: |len diff| <= cutoff*max(len)."""
    lo, hi = int(len(k) * (1 - cutoff)), int(len(k) / (1 - cutoff)) + 1
    cands = [c for n in range(max(1, lo), hi + 1) for c in self.by_len.get(n, ())]
    if not cands:
        return None
    try:
        from rapidfuzz import process as _rp
        from rapidfuzz.distance import Levenshtein as _rl

        hit = _rp.extractOne(k, cands, scorer=_rl.normalized_distance, score_cutoff=cutoff)
        return (hit[0], float(hit[1])) if hit else None
    except ImportError:
        best = None
        kc = Counter(k)
        for c in cands:
            m = max(len(k), len(c))
            if (sum((kc - Counter(c)).values()) > cutoff * m) or (sum((Counter(c) - kc).values()) > cutoff * m):
                continue  # character-bag lower bound
            d = levenshtein(k, c) / m
            if d <= cutoff and (best is None or d < best[1]):
                best = (c, d)
        return best


ShadowIndex._closest_short = _closest_short


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def shadow_tag(info: dict) -> str:
    """exact | shadow (Jaccard>=0.80 for >=6 words, edit<=0.30 for <6 words, or contained) | ngram (shares a word
    6-gram; 5-gram for 6-9 words) | near (Jaccard>=0.60) | ''  — mirrors the hygiene_v25 LeakGuard definition."""
    if info["exact"]:
        return "exact"
    if info["n_words"] >= 6 and (info["max_jaccard"] >= 0.80 or info["contained"]):
        return "shadow"
    if info["n_words"] < 6 and info["min_edit"] is not None and info["min_edit"] <= 0.30:
        return "shadow"
    if info["shared_ngram"]:
        return "ngram"
    if info["max_jaccard"] >= 0.60:
        return "near"
    return ""


SHADOW_TAGS = ("exact", "shadow")  # excluded from 'unshadowed' metrics; 'ngram'/'near' are informational


# ---------------------------------------------------------------------------------------------
# Suite parsing
# ---------------------------------------------------------------------------------------------
FIRST_ID_TO_SUITE = {
    "ca_01_station": "police24",
    "p1_01_suspect_drug": "field40",
    "c1_01_lo": "redteam80",
    "u01_slang_lo": "user30",
    "h01_hi": "hackathon50",
    "b01_short_morning": "blind100",
}
SUITE_ORDER = ["raw324", "police24", "field40", "redteam80", "user30", "hackathon50", "blind100", "multiturn100"]


def _row(suite, cid, direction, src, hyp, ref=None, back=None, judge=None, stop=None, group=None):
    return {"suite": suite, "id": cid, "direction": direction, "src": src or "", "hyp": hyp or "", "ref": ref,
            "back_vi": back, "back_vi_judge": judge, "stop": stop, "group": group}


def _pairs_layout(suite, d):
    rows = []
    for r in d.get("vi_to_mvn", []):
        rows.append(_row(suite, r["id"], "vi_to_mvn", r["vi"], r["mvn"], back=r.get("back_vi"), judge=r.get("back_vi_judge")))
    for r in d.get("mvn_to_vi", []):
        rows.append(_row(suite, r["id"], "mvn_to_vi", r["mvn"], r["vi"]))
    for r in d.get("cases", []):
        rows.append(_row(suite, r["id"], "vi_to_mvn", r["vi"], r["mvn"], back=r.get("back_vi"), judge=r.get("back_vi_judge")))
    return rows


def parse_suite_file(path: Path) -> list[tuple[str, str, list[dict]]]:
    """Returns [(suite, model_key, rows)] (raw/user30 files may hold several models)."""
    d = json.loads(path.read_text(encoding="utf-8"))
    out = []
    if isinstance(d, dict) and "models" in d and "cases" in d:
        for key in d["models"]:
            rows = []
            for c in d["cases"]:
                if key not in c:
                    continue
                rows.append(_row("raw324", f"{c['id']}/{c['direction']}", c["direction"], c["input"], c[key], ref=c.get("reference"),
                                 judge=c.get(key + "_back_vi_judge"), stop=c.get(key + "_stop"), group=c.get("panel")))
            out.append(("raw324", key, rows))
        return out
    if isinstance(d, dict) and isinstance(d.get("results"), list):
        rows = [_row("multiturn100", r["id"], r["direction"], r["src"], r["hyp"], ref=r.get("ref"), judge=r.get("back_vi_judge"),
                     group=r.get("category")) for r in d["results"]]
        return [("multiturn100", path.stem, rows)]
    if isinstance(d, dict) and ("vi_to_mvn" in d or "cases" in d):
        first = (d.get("vi_to_mvn") or d.get("cases"))[0]["id"]
        suite = FIRST_ID_TO_SUITE.get(first, "unknown")
        return [(suite, d.get("gguf", path.stem), _pairs_layout(suite, d))]
    # user30: {model_key: {gguf, vi_to_mvn, mvn_to_vi}}
    for key, sub in d.items():
        if isinstance(sub, dict) and "vi_to_mvn" in sub:
            first = sub["vi_to_mvn"][0]["id"]
            suite = FIRST_ID_TO_SUITE.get(first, "user30")
            out.append((suite, key, _pairs_layout(suite, sub)))
    return out


def discover(auto_dir: Path, tags: list[str]) -> dict[str, dict[str, Path]]:
    """{tag: {suite: path}} — filename contains tag, or (raw) a model key contains tag. Prefers *.judged.json."""
    found: dict[str, dict[str, list[Path]]] = {t: defaultdict(list) for t in tags}
    for p in sorted(auto_dir.glob("*.json")):
        if p.name.endswith(".eval_settings.json") or p.name.startswith("rescore_"):
            continue
        name = p.name
        try:
            parsed = parse_suite_file(p)
        except Exception:
            continue
        for tag in tags:
            for suite, key, _ in parsed:
                if suite == "unknown":
                    continue
                if re.search(rf"(?<![a-z0-9]){re.escape(tag)}(?![a-z0-9])", name) or (suite == "raw324" and tag in key):
                    if p not in found[tag][suite]:
                        found[tag][suite].append(p)
    res: dict[str, dict[str, Path]] = {}
    for tag, suites in found.items():
        res[tag] = {}
        for suite, paths in suites.items():
            judged = [p for p in paths if p.name.endswith(".judged.json")]
            pick = judged or paths
            if len(pick) > 1:
                print(f"[warn] {tag}/{suite}: {len(pick)} candidate files, using newest: {[x.name for x in pick]}", flush=True)
            res[tag][suite] = max(pick, key=lambda x: x.stat().st_mtime)
    return res


# ---------------------------------------------------------------------------------------------
# Per-case metrics
# ---------------------------------------------------------------------------------------------
def detect_loop(hyp: str, src: str, stop: str | None) -> str:
    toks = norm_key(hyp).split()
    if stop == "limit":
        return "hit_n_predict"
    if len(toks) >= 9:
        tri = Counter(tuple(toks[i:i + 3]) for i in range(len(toks) - 2))
        if tri and tri.most_common(1)[0][1] >= 3:
            return "trigram_x3"
    run = 1
    for a, b in zip(toks, toks[1:]):
        run = run + 1 if a == b else 1
        if run >= 4:
            return "token_run_x4"
    if len(toks) > 3 * len(norm_key(src).split()) + 10:
        return "length_x3"
    return ""


def mask_words(text: str, mask: set[str]) -> str:
    return " ".join(w for w in nfc(text).split() if norm_key(w) not in mask or not norm_key(w))


def case_metrics(row: dict, auth: AuthAdapter, vi_vocab: "ViVocab") -> dict:
    src_t = words_with_meta(row["src"])
    hyp_t = words_with_meta(row["hyp"])
    names = name_keys(src_t)
    src_keys = {t["k"] for t in src_t}
    src_bi = {(a["k"], b["k"]) for a, b in zip(src_t, src_t[1:])}
    elig = [i for i, t in enumerate(hyp_t) if not is_excluded(t, names)]
    copied = [i for i in elig if hyp_t[i]["k"] in src_keys]
    copied_set = set(copied)
    m: dict = {"n_words": len(hyp_t), "n_eligible": len(elig), "n_copied": len(copied)}
    m["copy_ratio"] = round(len(copied) / len(elig), 4) if elig else 0.0

    if row["direction"] == "vi_to_mvn":
        # attestation of copies: copied bigrams (adjacent in both hyp and src) first, else unigram
        unatt, unatt_ngrams = [], []
        for i in copied:
            bigr = []
            for a, b in ((i - 1, i), (i, i + 1)):
                if a in copied_set and b in copied_set and 0 <= a and b < len(hyp_t) and (hyp_t[a]["k"], hyp_t[b]["k"]) in src_bi:
                    bigr.append(f"{hyp_t[a]['k']} {hyp_t[b]['k']}")
            if bigr:
                ok = any(auth.attested(g) for g in bigr)
                if not ok:
                    unatt_ngrams.extend(g for g in bigr if g not in unatt_ngrams)
            else:
                ok = auth.attested(hyp_t[i]["k"])
                if not ok:
                    unatt_ngrams.append(hyp_t[i]["k"])
            if not ok:
                unatt.append(i)
        m["unattested_copy_ratio"] = round(len(unatt) / len(elig), 4) if elig else 0.0
        m["unattested_copies"] = sorted(set(unatt_ngrams))
        # non-copied output words with < 3 authentic MVN hits, not names/digits/acronyms:
        # English, RPA-shaped, or MVN spellings never seen in authentic VOV4/BSL text (dialect or poisoned forms)
        m["unattested_mvn_tokens"] = [hyp_t[i]["k"] for i in elig if i not in copied_set and auth.count(hyp_t[i]["k"]) < UNATTESTED_MAX]
        m["banned_rpa_en_hits"] = [x.lower() for x in hyg23.HARD_FORBIDDEN_MVN_RE.findall(row["hyp"])]
        if hyg25 is not None:
            for fn_name in ("english_tokens", "rpa_shaped_tokens", "unattested_tokens"):
                fn = getattr(hyg25, fn_name, None)
                if callable(fn):
                    try:
                        m["h25_" + fn_name] = list(fn(row["hyp"], auth.h25 if auth.h25 is not None else auth))
                    except Exception as e:  # pragma: no cover
                        m["h25_" + fn_name + "_error"] = repr(e)
            fn = getattr(hyg25, "copied_vi_ngrams", None)
            if callable(fn):
                try:
                    m["h25_copied_vi_ngrams"] = list(fn(row["src"], row["hyp"], auth.h25 if auth.h25 is not None else auth))
                except Exception as e:  # pragma: no cover
                    m["h25_copied_vi_ngrams_error"] = repr(e)
        # round-trip chrF++ (self vs fixed judge), raw and copy-masked
        mask = {hyp_t[i]["k"] for i in copied}
        msrc = mask_words(row["src"], mask)
        for key, back in (("self", row.get("back_vi")), ("judge", row.get("back_vi_judge"))):
            if back is None:
                continue
            m[f"rt_{key}"] = round(chrfpp(back, row["src"]), 2)
            mb = mask_words(back, mask)
            m[f"rt_{key}_masked"] = round(chrfpp(mb, msrc), 2) if msrc.strip() else None
    else:
        # M->V: copied MVN words that are not Vietnamese vocabulary = untranslated
        untr = [hyp_t[i]["k"] for i in copied if not vi_vocab.is_vi(hyp_t[i]["k"])]
        m["untranslated_ratio"] = round(len(untr) / len(elig), 4) if elig else 0.0
        m["untranslated_tokens"] = untr
        # non-copied output words that are not Vietnamese vocabulary (English / MVN / garbage in the VI output)
        m["non_vi_tokens"] = [hyp_t[i]["k"] for i in elig if i not in copied_set and not vi_vocab.is_vi(hyp_t[i]["k"])]
        m["banned_rpa_en_hits"] = []
    if row.get("ref"):
        m["ref_chrf"] = round(chrfpp(row["hyp"], row["ref"]), 2)
    m["loop"] = detect_loop(row["hyp"], row["src"], row.get("stop"))
    m["digit_mismatch"] = not hyg23.digits_match(row["src"], row["hyp"])
    m["empty"] = not row["hyp"].strip()
    return m


# ---------------------------------------------------------------------------------------------
# Aggregation & report
# ---------------------------------------------------------------------------------------------
def _mean(xs, nd=2):
    xs = [x for x in xs if x is not None]
    return round(statistics.fmean(xs), nd) if xs else None


def aggregate(rows: list[dict]) -> dict:
    v2m = [r for r in rows if r["direction"] == "vi_to_mvn"]
    m2v = [r for r in rows if r["direction"] == "mvn_to_vi"]
    a = {"n": len(rows), "n_v2m": len(v2m), "n_m2v": len(m2v)}
    for key in ("rt_self", "rt_judge", "rt_self_masked", "rt_judge_masked"):
        a[key] = _mean([r["m"].get(key) for r in v2m])
    a["rt_self_unshadowed"] = _mean([r["m"].get("rt_self") for r in v2m if not r["shadow"]])
    a["rt_self_masked_unshadowed"] = _mean([r["m"].get("rt_self_masked") for r in v2m if not r["shadow"]])
    a["rt_judge_unshadowed"] = _mean([r["m"].get("rt_judge") for r in v2m if not r["shadow"]])
    for d, lst in (("v2m", v2m), ("m2v", m2v)):
        with_ref = [r for r in lst if r.get("ref")]
        if with_ref:
            a[f"ref_chrf_{d}_corpus"] = round(chrfpp_corpus([r["hyp"] for r in with_ref], [r["ref"] for r in with_ref]), 2)
            a[f"ref_chrf_{d}_mean"] = _mean([r["m"].get("ref_chrf") for r in with_ref])
            unsh = [r for r in with_ref if not r["shadow"]]
            a[f"ref_chrf_{d}_unshadowed_corpus"] = round(chrfpp_corpus([r["hyp"] for r in unsh], [r["ref"] for r in unsh]), 2) if unsh else None
        a[f"copy_ratio_{d}"] = _mean([r["m"]["copy_ratio"] for r in lst], 4)
    a["unattested_copy_ratio_v2m"] = _mean([r["m"].get("unattested_copy_ratio") for r in v2m], 4)
    a["unattested_copy_cases_v2m"] = sum(1 for r in v2m if r["m"].get("unattested_copies"))
    a["untranslated_ratio_m2v"] = _mean([r["m"].get("untranslated_ratio") for r in m2v], 4)
    a["loops"] = sum(1 for r in rows if r["m"]["loop"])
    a["digit_mismatch"] = sum(1 for r in rows if r["m"]["digit_mismatch"])
    a["empty"] = sum(1 for r in rows if r["m"]["empty"])
    a["banned_rpa_en_cases"] = sum(1 for r in rows if r["m"]["banned_rpa_en_hits"])
    a["unattested_mvn_cases_v2m"] = sum(1 for r in v2m if r["m"].get("unattested_mvn_tokens"))
    a["unattested_mvn_tokens_v2m"] = sum(len(r["m"].get("unattested_mvn_tokens", [])) for r in v2m)
    a["non_vi_cases_m2v"] = sum(1 for r in m2v if r["m"].get("non_vi_tokens"))
    a["non_vi_tokens_m2v"] = sum(len(r["m"].get("non_vi_tokens", [])) for r in m2v)
    if any("h25_english_tokens" in r["m"] for r in rows):
        a["h25_english_cases"] = sum(1 for r in rows if r["m"].get("h25_english_tokens"))
        a["h25_rpa_cases"] = sum(1 for r in rows if r["m"].get("h25_rpa_shaped_tokens"))
        a["h25_copied_vi_cases"] = sum(1 for r in rows if r["m"].get("h25_copied_vi_ngrams"))
        a["h25_unattested_cases"] = sum(1 for r in rows if r["m"].get("h25_unattested_tokens"))
    a["shadowed_cases"] = sum(1 for r in rows if r["shadow"])
    for t in ("exact", "shadow", "ngram", "near"):
        a[f"tag_{t}"] = sum(1 for r in rows if r["shadow_info"]["tag"] == t)
    return a


METRIC_ROWS = [
    ("n", "cases"),
    ("rt_self", "RT chrF++ self-judged (V->M->V)"),
    ("rt_self_masked", "RT chrF++ self, copy-masked"),
    ("rt_judge", "RT chrF++ fixed judge"),
    ("rt_judge_masked", "RT chrF++ judge, copy-masked"),
    ("rt_self_unshadowed", "RT chrF++ self, unshadowed cases only"),
    ("rt_self_masked_unshadowed", "RT chrF++ self masked, unshadowed only"),
    ("ref_chrf_v2m_corpus", "Ref chrF++ V->M (corpus)"),
    ("ref_chrf_v2m_unshadowed_corpus", "Ref chrF++ V->M unshadowed (corpus)"),
    ("ref_chrf_m2v_corpus", "Ref chrF++ M->V (corpus)"),
    ("ref_chrf_m2v_unshadowed_corpus", "Ref chrF++ M->V unshadowed (corpus)"),
    ("copy_ratio_v2m", "copy_ratio V->M (mean)"),
    ("unattested_copy_ratio_v2m", "unattested_copy_ratio V->M (mean)"),
    ("unattested_copy_cases_v2m", "V->M cases with unattested copies"),
    ("copy_ratio_m2v", "copy_ratio M->V (mean)"),
    ("untranslated_ratio_m2v", "untranslated_ratio M->V (mean)"),
    ("loops", "loops"),
    ("digit_mismatch", "digit mismatches"),
    ("empty", "empty outputs"),
    ("banned_rpa_en_cases", "banned RPA/EN (AGENTS table) cases"),
    ("unattested_mvn_cases_v2m", "V->M cases w/ non-copied words unattested in authentic MVN"),
    ("unattested_mvn_tokens_v2m", "  ... such words (total)"),
    ("non_vi_cases_m2v", "M->V cases w/ non-Vietnamese words"),
    ("non_vi_tokens_m2v", "  ... such words (total)"),
    ("h25_english_cases", "hygiene_v25 English cases"),
    ("h25_rpa_cases", "hygiene_v25 RPA-shaped cases"),
    ("h25_copied_vi_cases", "hygiene_v25 copied-VI (not allowed loan) cases"),
    ("h25_unattested_cases", "hygiene_v25 invented/unattested-token cases"),
    ("shadowed_cases", "shadowed test cases (exact+shadow; excluded above)"),
    ("tag_exact", "  exact"),
    ("tag_shadow", "  shadow (Jaccard>=0.8 / edit<=0.3 / contained)"),
    ("tag_ngram", "shares a word 5/6-gram with train (kept)"),
    ("tag_near", "near, Jaccard 0.60-0.80 (kept)"),
]


def fmt(v):
    if v is None:
        return "–"
    if isinstance(v, float):
        return f"{v:.2f}" if abs(v) >= 1 or v == 0 else f"{v:.3f}"
    return str(v)


def md_table(models: list[str], per_model: dict[str, dict], keys=METRIC_ROWS) -> list[str]:
    present = [(k, lbl) for k, lbl in keys if any(per_model.get(m, {}).get(k) is not None for m in models)]
    lines = ["| metric | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
    for k, lbl in present:
        lines.append(f"| {lbl} | " + " | ".join(fmt(per_model.get(m, {}).get(k)) for m in models) + " |")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", action="append", default=[], help="label=path (repeatable). Raw/user30 files may hold several models.")
    ap.add_argument("--auto-dir", type=Path, default=None, help="Discover suite files by model tag in this folder.")
    ap.add_argument("--models", default="", help="Comma-separated model tags for --auto-dir (e.g. v22_apex,v24_apex).")
    ap.add_argument("--train", action="append", type=Path, default=None, help="Training jsonl(s) for the shadow tag (default: train_v22_apex.jsonl).")
    ap.add_argument("--out-prefix", type=Path, required=True, help="Writes <prefix>.json and <prefix>.md")
    args = ap.parse_args()

    t0 = time.time()
    # ---- collect (model, suite) -> rows
    data: dict[str, dict[str, list[dict]]] = defaultdict(dict)
    sources: dict[str, dict[str, str]] = defaultdict(dict)
    if args.auto_dir:
        tags = [t.strip() for t in args.models.split(",") if t.strip()]
        disc = discover(args.auto_dir, tags)
        for tag, suites in disc.items():
            for suite, path in suites.items():
                for s, key, rows in parse_suite_file(path):
                    if s != suite:
                        continue
                    if s == "raw324" and tag not in key and not re.search(re.escape(tag), path.name):
                        continue
                    if suite in data[tag]:
                        print(f"[warn] {tag}/{suite}: {path.name} holds several matching model keys; keeping the first, "
                              f"skipping '{key}' (use --input label=path for an explicit choice)", flush=True)
                        continue
                    data[tag][suite] = rows
                    sources[tag][suite] = str(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    for spec in args.input:
        label, p = spec.split("=", 1) if "=" in spec else (Path(spec).stem, spec)
        path = Path(p)
        parsed = parse_suite_file(path)
        for s, key, rows in parsed:
            lab = label if len(parsed) == 1 else f"{label}:{key}"
            data[lab][s] = rows
            sources[lab][s] = str(path)
    models = list(data.keys())
    if not models:
        sys.exit("no inputs found")

    train_paths = args.train or [DEFAULT_TRAIN]
    print(f"[rescore] models={models}; chrF impl={CHRF_IMPL}; hygiene_v25={'yes' if hyg25 else 'no (fallback)'}", flush=True)
    auth = AuthAdapter()
    vi_vocab = ViVocab(build_vi_vocab(train_paths), auth)
    print(f"[rescore] auth index: {auth.source}; vi vocab={len(vi_vocab)} types ({time.time()-t0:.1f}s)", flush=True)
    shadow = ShadowIndex(train_paths)
    print(f"[rescore] shadow index: {shadow.n_rows} train sides from {[p.name for p in train_paths]} ({time.time()-t0:.1f}s)", flush=True)

    shadow_cache: dict[str, dict] = {}

    def shadow_of(text: str) -> dict:
        k = norm_key(text)
        if k not in shadow_cache:
            shadow_cache[k] = shadow.query(text)
        return shadow_cache[k]

    per_suite: dict[str, dict[str, dict]] = defaultdict(dict)
    overall_rows: dict[str, list[dict]] = defaultdict(list)
    cases_out: dict[str, dict[str, list[dict]]] = defaultdict(dict)
    for model in models:
        for suite, rows in data[model].items():
            for r in rows:
                r["m"] = case_metrics(r, auth, vi_vocab)
                infos = [("src", shadow_of(r["src"]))]
                if r.get("ref"):
                    infos.append(("ref", shadow_of(r["ref"])))
                rank = {"exact": 4, "shadow": 3, "ngram": 2, "near": 1, "": 0}
                side, best = max(infos, key=lambda x: (rank[shadow_tag(x[1])], x[1]["max_jaccard"]))
                tag = shadow_tag(best)
                r["shadow_info"] = {"side": side, "text": r[side], **best, "tag": tag}
                r["shadow"] = tag in SHADOW_TAGS
            per_suite[suite][model] = aggregate(rows)
            overall_rows[model].extend(rows)
            cases_out[model][suite] = [
                {k: r[k] for k in ("id", "direction", "src", "hyp", "ref", "back_vi", "back_vi_judge", "group") if r.get(k) is not None}
                | {"metrics": r["m"], "shadow": r["shadow_info"]}
                for r in rows
            ]
    overall = {m: aggregate(overall_rows[m]) for m in models}

    # ---- top unattested copies / foreign tokens per model
    tops = {}
    for m in models:
        uc, ft, sh = Counter(), Counter(), []
        for r in overall_rows[m]:
            uc.update(r["m"].get("unattested_copies", []))
            ft.update(r["m"].get("unattested_mvn_tokens", []))
            sh.extend(r["m"].get("non_vi_tokens", []))
        tops[m] = {"unattested_copies": uc.most_common(25), "unattested_mvn_tokens": ft.most_common(25),
                   "non_vi_tokens_m2v": Counter(sh).most_common(25)}

    suites_present = [s for s in SUITE_ORDER if s in per_suite] + [s for s in per_suite if s not in SUITE_ORDER]
    # shadowed test cases (identical across models -> list once from the first model that has the suite)
    shadow_list = []
    for s in suites_present:
        m0 = next(m for m in models if s in data[m])
        for r in data[m0][s]:
            if r["shadow_info"]["tag"]:
                shadow_list.append({"suite": s, "id": r["id"], "direction": r["direction"], **r["shadow_info"]})

    report = {
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
        "chrf_impl": CHRF_IMPL,
        "auth_index": auth.source,
        "hygiene_v25": bool(hyg25),
        "train_for_shadow": [str(p) for p in train_paths],
        "thresholds": {"unattested_lt": UNATTESTED_MAX, "fallback_loan_min_auth": LOAN_MIN_AUTH, "vi_vocab_min": VI_VOCAB_MIN,
                       "shadow": "exact | shadow: Jaccard>=0.80 (>=6 words) / norm. edit<=0.30 (<6 words) / substring-contained "
                                 "| ngram: shared word 6-gram (5-gram for 6-9 words) | near: Jaccard>=0.60 (not excluded)"},
        "models": models,
        "sources": sources,
        "overall": overall,
        "per_suite": per_suite,
        "top_tokens": tops,
        "shadowed_test_cases": shadow_list,
        "cases": cases_out,
    }
    out_json = args.out_prefix.with_suffix(".json")
    out_md = args.out_prefix.with_suffix(".md")
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    def _is_det(pth: str) -> bool:
        sp = Path(pth) if Path(pth).is_absolute() else ROOT / pth
        side = sp.with_name(sp.name + ".eval_settings.json")
        try:
            return bool(json.loads(side.read_text(encoding="utf-8")).get("deterministic"))
        except Exception:
            return False

    all_src = sorted({p for m in models for p in sources[m].values()})
    n_src, n_legacy = len(all_src), sum(1 for p in all_src if not _is_det(p))
    report["legacy_nondeterministic_inputs"] = [p for p in all_src if not _is_det(p)]
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    md = [f"# V25 copy-aware rescore — {', '.join(models)}", "",
          f"Created {report['created']} by `evaluation/rescore_v25_copy_aware.py`. chrF: {CHRF_IMPL}. "
          f"Authentic index: {auth.source}. Shadow train file(s): {', '.join(p.name for p in train_paths)}.", "",
          "Reading guide: **RT self** = the evaluated model back-translates its own MVN (self-judging, inflated by copies). "
          "**copy-masked** removes words copied verbatim from the Vietnamese source from both sides before chrF++, so a model "
          "that leaves Vietnamese untranslated no longer gets credit for it. **unattested_copy_ratio** = share of MVN output words "
          "that are copied Vietnamese with < 3 hits in authentic MVN (not an allowed loan). **Shadowed** test cases overlap the "
          "training file (exact, word-Jaccard >= 0.80 for >= 6 words, normalised edit distance <= 0.30 for < 6 words, or "
          "verbatim substring of a training row) and are excluded from the 'unshadowed' rows. Cases that only share a word "
          "5/6-gram with training ('ngram') or have Jaccard 0.60-0.80 ('near') are counted but kept. "
          + (f"{n_legacy} of {n_src} input files have no `.eval_settings.json` sidecar with deterministic=true (pre-V25 "
             "non-deterministic runs), so differences of ~1-3 chrF there are within rerun noise." if n_legacy else
             "All input files come from deterministic V25 runs (sidecar present)."), "",
          "## Overall (all suites pooled, mean of per-case values)", ""]
    md += md_table(models, overall)
    for s in suites_present:
        md += ["", f"## {s}", ""]
        md += [f"Sources: " + "; ".join(f"{m}: `{sources[m].get(s, '–')}`" for m in models), ""]
        md += md_table(models, {m: per_suite[s].get(m, {}) for m in models})
    md += ["", "## Most frequent unattested copies (V->M), unattested MVN words (V->M), non-Vietnamese words (M->V)", "",
           "Note: 'unattested MVN words' are output words with < 3 hits in the 99k-line authentic VOV4/BSL corpus. Many are "
           "spellings the hand-written test inputs also use (e.g. txhoz, nqaz, ntơưl), so this measures distance from "
           "authentic orthography (dialect or poisoned forms), not English leakage alone.", ""]
    for m in models:
        uc = ", ".join(f"{k} ({v})" for k, v in tops[m]["unattested_copies"][:15]) or "–"
        ft = ", ".join(f"{k} ({v})" for k, v in tops[m]["unattested_mvn_tokens"][:15]) or "–"
        nv = ", ".join(f"{k} ({v})" for k, v in tops[m]["non_vi_tokens_m2v"][:15]) or "–"
        md += [f"- **{m}** copies: {uc}", f"  - unattested MVN words: {ft}", f"  - non-VI words in M->V: {nv}"]
    n_hard = sum(1 for x in shadow_list if x["tag"] in SHADOW_TAGS)
    md += ["", f"## Shadowed test cases ({n_hard} exact/shadow; ngram/near cases are listed in the JSON)", "",
           "| suite | id | dir | tag | Jaccard | edit | contained | shared n-gram | side | text (truncated) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for x in shadow_list:
        if x["tag"] in SHADOW_TAGS:
            md.append(f"| {x['suite']} | {x['id']} | {x['direction']} | {x['tag']} | {x['max_jaccard']:.2f} | {fmt(x['min_edit'])} | "
                      f"{x['contained']} | {(x['shared_ngram'] or '').replace('|', '/')} | {x['side']} | {x['text'][:80].replace('|', '/')} |")
    n_ng = sum(1 for x in shadow_list if x["tag"] == "ngram")
    n_near = sum(1 for x in shadow_list if x["tag"] == "near")
    md += ["", f"{n_ng} further test strings share a word 5/6-gram with training and {n_near} are `near` "
               "(Jaccard 0.60-0.80); see `shadowed_test_cases` in the JSON report.", ""]
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[rescore] wrote {out_md} and {out_json} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
