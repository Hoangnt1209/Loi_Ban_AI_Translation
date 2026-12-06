#!/usr/bin/env python3
"""
V25 hygiene, leak guard and data-derived lexical gates (Hy-MT3-1.8B, Colab RTX PRO 6000 run).

Shared interface (other V25 scripts rely on these exact names):
  load_protected_strings() -> list[str]
      Normalised (hygiene_v23.norm_key) protected test strings: protected_blocklist_v23.json
      + every source/reference literal in the evaluation suite scripts
      + every input/reference of the Raw324 result JSONs (evaluation/daily_qa_round/*.json)
      + any future blind suite file evaluation/**/blind_v25*.json(l) / evaluation/**/protected_*.json(l).
      Falls back to the frozen snapshot data_v25_hy_mt3/protected_strings_v25.json when evaluation/ is absent
      (e.g. on Colab).
  LeakGuard(protected).check(text) -> (leaked: bool, reason: str)
      reason = "<kind>: <matched protected string>" with kind in
      exact | containment | jaccard | edit | ngram ; "" when clean.
  AuthIndex.load_or_build(cache_path) -> AuthIndex
      unigram / bigram counts (and an n-gram counter for n>=3) over authentic monolingual MVN
      (untapped_authentic_mvn.jsonl minus '_vi_' sources), Vietnamese-side vocabulary of the
      parallel corpora, and LoanStats (copy rates / aligned native forms) over purified pairs.
  english_tokens(mvn, auth) / rpa_shaped_tokens(mvn, auth) / unattested_tokens(mvn, auth)
  copied_vi_ngrams(vi, mvn, auth) -> list[str]  (copied Vietnamese n-grams that are NOT allowed loans)
  allowed_loan(ngram, stats) -> bool
  format_student_prompt(direction, src, history=None)  (== hygiene_v23.format_hy18_prompt)

Every lexical gate here is derived from corpus statistics (no hand-typed translation lists).
The heuristics are documented next to each detector and in the module-level constants.
"""
from __future__ import annotations

import ast
import glob
import io
import json
import math
import os
import pickle
import re
import sys
import unicodedata
import zipfile
from array import array
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PKG = ROOT / "qwen25_hmong_mvn_package"
V21_DIR = PKG / "data_v21_platinum"
V25_DATA = PKG / "data_v25_hy_mt3"
EVAL_DIR = ROOT / "evaluation"
V23_BACKUP_DIR = ROOT / "monglink_v23"

for _p in (HERE, PKG / "g4_v23", HERE.parent / "g4_v23"):
    if (_p / "hygiene_v23.py").exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import hygiene_v23 as hyg  # noqa: E402  (single source of truth for normalisation + prompt format)

norm_key = hyg.norm_key
norm_text = hyg.norm_text
tok_set = hyg.tok_set
SYS_PROMPT = hyg.SYS_PROMPT
INST_V2M = hyg.INST_V2M
INST_M2V = hyg.INST_M2V
HY18_EOS = hyg.HY18_EOS
HY18_EOS_ID = hyg.HY18_EOS_ID

WORD_RE = re.compile(r"[^\W_]+")
VI_TONE_MARKS = {"̀", "́", "̃", "̉", "̣"}  # grave, acute, tilde, hook, dot below
VOWEL_BASES = set("aeiouyw")

# ---------------------------------------------------------------- thresholds (documented, data-derived gates)
JACCARD_THRESH = 0.80          # AGENTS.md: word-set Jaccard for >= 6 words
EDIT_THRESH = 0.30             # normalised char Levenshtein for < 6 words
MIN_CONTAIN_WORDS = 4          # containment either way only when the contained side has >= 4 words
AUTH_ATTESTED_MIN = 3          # token with < 3 authentic hits is "unattested"
VI_WORD_MIN_TF = 5             # Vietnamese lexicon: tf >= 5 on VI sides ...
VI_VS_MVN_RATE = 2.0           # ... and relative VI rate >= 2x its relative authentic-MVN rate
ONSET_MIN_TF = 50              # an onset/coda is "attested" if >= 50 corpus tokens carry it
RHYME_RARE_SHARE = 2e-5        # an MVN rhyme is "rare" if < 0.002% of native authentic tokens carry it
RARE_CODA_SHARE = 5e-4         # a single-letter coda is RPA-like if < 0.05% of native authentic tokens end in it
LOAN_COPY_RATE = 0.84          # allowed_loan: copy rate >= 84% in purified training targets (recovers VOV4-attested 'tạm trú' at 84.5%)
LOAN_NATIVE_AUTH_MIN = 20      # ... and no aligned native form with >= 20 authentic hits
LOAN_SELF_AUTH_MIN = 20        # ... OR the loan itself has >= 20 authentic hits
NATIVE_MIN_COOC = 3            # aligned native form: co-occurs in >= 3 non-copy pairs,
NATIVE_MIN_SHARE = 0.30        # appears in >= 30% of the non-copy translations of the VI n-gram,
NATIVE_MIN_DICE = 0.20         # and Dice(vi n-gram, MVN form) >= 0.20 (filters function words / spurious
                               #   co-occurrence; observed gap: spurious 0.152-0.159 vs real >= 0.25)
TONE_LETTER_SHARE = 0.003      # MVN tone letters = single-letter codas carried by >= 0.3% of native tokens
NATIVE_SAMPLE = 3000           # cap on non-copy pairs inspected per n-gram


# ====================================================================== prompt format
def format_student_prompt(direction: str, src: str, history=None) -> str:
    """Exact HY-MT1.5-1.8B / Hy-MT3-1.8B student prompt (identical to hygiene_v23.format_hy18_prompt)."""
    return hyg.format_hy18_prompt(direction, src, history)


# ====================================================================== generic IO helpers
def find_v23_member(name: str) -> tuple[Path, str] | None:
    """Locate a file from the V23 Colab backup: extracted copy first, else inside monglink_v23/*.zip."""
    for d in (V23_BACKUP_DIR, V23_BACKUP_DIR / "monglink_v23_backup", V25_DATA / "v23_inputs"):
        if (d / name).exists():
            return (d / name, "")
    for z in sorted(glob.glob(str(V23_BACKUP_DIR / "*.zip"))):
        try:
            with zipfile.ZipFile(z) as zf:
                member = "monglink_v23_backup/" + name
                if member in zf.namelist():
                    return (Path(z), member)
        except zipfile.BadZipFile:
            continue
    return None


def iter_jsonl(path, member: str = ""):
    """Yield dict rows from a .jsonl file or from a member inside a zip (streamed, nothing extracted)."""
    if member:
        with zipfile.ZipFile(path) as zf, zf.open(member) as fb:
            for line in io.TextIOWrapper(fb, encoding="utf-8"):
                if line.strip():
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError:
                        continue
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue


def _src_signature(path, member: str = "") -> list:
    st = os.stat(path)
    return [str(path), member, st.st_size, int(st.st_mtime)]


_HIST_RE = re.compile(r"^-\s*(?:(Cán bộ|Bà con)\s*)?\((VI|MVN)\):\s*(.*?)\s*\|\s*(MVN|VI):\s*(.*)$")
_HIST_OLD_RE = re.compile(r"^-\s*(VI|MVN):\s*(.*?)\s*\|\s*(MVN|VI):\s*(.*)$")


def parse_training_row(r: dict) -> dict | None:
    """Normalise any repo training-row format into
    {"direction", "vi", "mvn", "history": [(dir, src, tgt)], "kind": pair|prompt|mono}.
    Formats: {direction,vi,mvn[,history]} pairs; {prompt,completion} student rows (single/multi-turn);
    {mvn} monolingual rows."""
    if "prompt" in r and "completion" in r:
        p = r.get("prompt") or ""
        c = (r.get("completion") or "").replace(HY18_EOS, "").replace("<|im_end|>", "").replace("<|eos|>", "").strip()
        user = p.split(hyg.HY18_USR, 1)[-1].split(hyg.HY18_AST, 1)[0]
        if INST_V2M in user:
            direction, inst = "vi_to_mvn", INST_V2M
        elif INST_M2V in user:
            direction, inst = "mvn_to_vi", INST_M2V
        else:
            return {"direction": "mono", "vi": "", "mvn": c, "history": [], "kind": "prompt"}
        ctx, src = user.rsplit(inst, 1)
        src = src.strip()
        history = []
        for line in ctx.splitlines():
            line = line.strip()
            m = _HIST_RE.match(line)
            if m:
                lang_a, a, b = m.group(2), m.group(3), m.group(5)
            else:
                m = _HIST_OLD_RE.match(line)
                if not m:
                    continue
                lang_a, a, b = m.group(1), m.group(2), m.group(4)
            history.append(("vi_to_mvn" if lang_a == "VI" else "mvn_to_vi", a, b))
        if direction == "vi_to_mvn":
            return {"direction": direction, "vi": src, "mvn": c, "history": history, "kind": "prompt"}
        return {"direction": direction, "vi": c, "mvn": src, "history": history, "kind": "prompt"}
    if "mvn" in r and "vi" in r:
        hist = []
        for h in r.get("history") or []:
            if isinstance(h, (list, tuple)) and len(h) >= 3:
                hist.append((h[0], h[1], h[2]))
        return {"direction": r.get("direction", "vi_to_mvn"), "vi": r.get("vi") or "", "mvn": r.get("mvn") or "",
                "history": hist, "kind": "pair"}
    if "mvn" in r:
        return {"direction": "mono", "vi": "", "mvn": r.get("mvn") or "", "history": [], "kind": "mono"}
    return None


# ====================================================================== protected strings
SUITE_SCRIPTS = [
    "eval_police_field_24.py",
    "field_propaganda_stress_40.py",
    "redteam_stress_80.py",
    "run_user_live_stress_30.py",
    "hackathon_judge_stress_50.py",
    "eval_v21_blind_100.py",
    "eval_v23_multiturn_100.py",
    "eval_v4_raw_q8.py",
]
_ID_LIKE_RE = re.compile(r"[a-z0-9]+(?:_[a-z0-9]+)+")
_SKIP_DICT_KEYS = {"id", "category", "panel", "group", "subgroup", "direction"}
PROTECTED_SNAPSHOT = V25_DATA / "protected_strings_v25.json"
REF_FIELDS = ("input", "reference", "src", "ref", "source", "target", "vi", "mvn")


def _strings_in_node(node, out: list):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        s = node.value
        if s.strip() and not _ID_LIKE_RE.fullmatch(s.strip()):
            out.append(s)
    elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        for el in node.elts:
            _strings_in_node(el, out)
    elif isinstance(node, ast.Dict):
        for k, v in zip(node.keys, node.values):
            if isinstance(k, ast.Constant) and k.value in _SKIP_DICT_KEYS:
                continue
            _strings_in_node(v, out)


def suite_script_strings(path: Path) -> list[str]:
    """All test literals in top-level UPPERCASE list/tuple/dict assignments of a suite script (AST, no import)."""
    src = path.read_text(encoding="utf-8-sig")
    tree = ast.parse(src)
    out: list[str] = []
    for node in tree.body:
        targets = []
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        names = [t.id for t in targets if isinstance(t, ast.Name)]
        if not names or not all(n.isupper() for n in names):
            continue
        if isinstance(value, (ast.List, ast.Tuple, ast.Dict)) and not isinstance(value, ast.Constant):
            # only data containers that hold tuples/dicts (case tables), not regex/prompt constants
            elts = value.elts if hasattr(value, "elts") else value.values
            if elts and all(isinstance(e, (ast.Tuple, ast.Dict, ast.List)) for e in elts):
                _strings_in_node(value, out)
    return out


def _json_case_strings(obj) -> list[str]:
    """input/reference of Raw324-style result files and src/ref of MultiTurn100 result files (no model outputs)."""
    out = []
    if not isinstance(obj, dict):
        return out
    cases = obj.get("cases")
    if isinstance(cases, list):
        for c in cases:
            if isinstance(c, dict) and "input" in c and "reference" in c:
                out += [c["input"], c["reference"]]
    res = obj.get("results")
    if isinstance(res, list):
        for c in res:
            if isinstance(c, dict) and "src" in c and "ref" in c:
                out += [c["src"], c["ref"]]
    return [s for s in out if isinstance(s, str)]


def _blind_file_strings(path: Path) -> list[str]:
    out = []
    rows = []
    try:
        if path.suffix == ".jsonl":
            rows = list(iter_jsonl(path))
        else:
            obj = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(obj, dict):
                for v in obj.values():
                    if isinstance(v, list):
                        rows += v
                if isinstance(obj.get("exact_keys"), list):
                    out += [s for s in obj["exact_keys"] if isinstance(s, str)]
            elif isinstance(obj, list):
                rows = obj
    except Exception:
        return out
    for r in rows:
        if isinstance(r, str):
            out.append(r)
        elif isinstance(r, dict):
            out += [r[k] for k in REF_FIELDS if isinstance(r.get(k), str)]
    return out


def collect_protected_sources(root: Path = ROOT) -> dict[str, list[str]]:
    """Raw (un-normalised) protected strings grouped by origin."""
    ev = root / "evaluation"
    groups: dict[str, list[str]] = {}
    bl = PKG / "g4_v23" / "protected_blocklist_v23.json"
    if bl.exists():
        groups["blocklist_v23"] = list(json.loads(bl.read_text(encoding="utf-8"))["exact_keys"])
    for name in SUITE_SCRIPTS:
        p = ev / name
        if p.exists():
            groups["script:" + name] = suite_script_strings(p)
    raw = []
    for fp in sorted(glob.glob(str(ev / "daily_qa_round" / "*.json"))):
        try:
            obj = json.loads(Path(fp).read_text(encoding="utf-8"))
        except Exception:
            continue
        raw += _json_case_strings(obj)
    groups["daily_qa_round_cases"] = raw
    extra = []
    for pat in ("**/blind_v25*.json", "**/blind_v25*.jsonl", "**/protected_*.json", "**/protected_*.jsonl"):
        for fp in glob.glob(str(ev / pat), recursive=True):
            extra += _blind_file_strings(Path(fp))
    env = os.environ.get("MONGLINK_EXTRA_PROTECTED", "")
    for fp in filter(None, env.split(os.pathsep)):
        if Path(fp).exists():
            extra += _blind_file_strings(Path(fp))
    if extra:
        groups["future_blind"] = extra
    return groups


def load_protected_strings(root: Path = ROOT, snapshot: Path | None = PROTECTED_SNAPSHOT) -> list[str]:
    """Sorted unique normalised protected strings. Uses evaluation/ when present, else the frozen snapshot."""
    if (root / "evaluation").exists():
        keys = set()
        for strs in collect_protected_sources(root).values():
            keys.update(norm_key(s) for s in strs)
        keys.discard("")
        if snapshot is not None and Path(snapshot).exists():
            # never shrink: union with the frozen snapshot (a suite file may have been moved/renamed)
            try:
                keys.update(json.loads(Path(snapshot).read_text(encoding="utf-8"))["keys"])
            except Exception:
                pass
        return sorted(keys)
    if snapshot is not None and Path(snapshot).exists():
        return sorted(json.loads(Path(snapshot).read_text(encoding="utf-8"))["keys"])
    raise FileNotFoundError("No evaluation/ directory and no protected_strings_v25.json snapshot")


def write_protected_snapshot(path: Path = PROTECTED_SNAPSHOT, root: Path = ROOT) -> dict:
    groups = collect_protected_sources(root)
    keys = load_protected_strings(root, snapshot=path if Path(path).exists() else None)
    per_group = {g: len({norm_key(s) for s in v} - {""}) for g, v in groups.items()}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps({"count": len(keys), "per_source": per_group, "keys": keys},
                                     ensure_ascii=False, indent=1), encoding="utf-8")
    return {"count": len(keys), "per_source": per_group}


# ====================================================================== leak guard
try:
    from rapidfuzz import process as _rf_process
    from rapidfuzz.distance import Levenshtein as _rf_lev
except Exception:  # pragma: no cover - fallback for minimal environments
    _rf_process = None
    _rf_lev = None


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


class LeakGuard:
    """Zero-leak gate against protected test strings.

    Kinds (checked in this order; .check returns the first):
      exact        normalised key equal to a protected key
      containment  protected (>= MIN_CONTAIN_WORDS words) is a contiguous word span of the text,
                   or the text (>= MIN_CONTAIN_WORDS words) is a contiguous word span of a protected string
      jaccard      word-set Jaccard >= 0.80, both sides >= 6 distinct words (prefix-filtered index)
      edit         both sides < 6 words and normalised char Levenshtein <= 0.30
      ngram        shares any word 6-gram with a protected string of >= 6 words,
                   or any word 5-gram with a protected string of 6-9 words
    """

    KINDS = ("exact", "containment", "jaccard", "edit", "ngram")

    def __init__(self, protected=None, jaccard_thresh: float = JACCARD_THRESH, edit_thresh: float = EDIT_THRESH,
                 min_contain_words: int = MIN_CONTAIN_WORDS, cache_size: int = 2_000_000):
        if protected is None:
            protected = load_protected_strings()
        keys = sorted({norm_key(p) for p in protected} - {""})
        self.keys = keys
        self.exact = {k: i for i, k in enumerate(keys)}
        self.words = [k.split() for k in keys]
        self.jt = jaccard_thresh
        self.et = edit_thresh
        self.mcw = min_contain_words
        self._cache: dict[str, list] = {}
        self._cache_size = cache_size
        mcw = min_contain_words
        # containment: protected inside text, anchored on its first mcw words
        self._anchor = defaultdict(list)
        # containment: text inside protected (all proper contiguous sub-spans of >= mcw words)
        self._subspan: dict[str, int] = {}
        # word n-gram index
        self._ng6 = defaultdict(list)
        self._ng5 = defaultdict(list)
        for i, w in enumerate(self.words):
            n = len(w)
            if n >= mcw:
                self._anchor[" ".join(w[:mcw])].append(i)
                for a in range(n):
                    for b in range(a + mcw, n + 1):
                        if b - a < n:
                            self._subspan.setdefault(" ".join(w[a:b]), i)
            if n >= 6:
                for j in range(n - 5):
                    self._ng6[" ".join(w[j:j + 6])].append(i)
            if 6 <= n <= 9:
                for j in range(n - 4):
                    self._ng5[" ".join(w[j:j + 5])].append(i)
        # Jaccard prefix-filter index (global order = ascending protected document frequency)
        df = Counter()
        self.sets = [set(w) for w in self.words]
        for s in self.sets:
            df.update(s)
        self._rank = {t: (c, t) for t, c in df.items()}
        self._pref = defaultdict(list)
        for i, s in enumerate(self.sets):
            if len(s) >= 6:
                for t in self._prefix(s):
                    self._pref[t].append(i)
        # edit-distance candidates (< 6 words)
        self._short = [k for k, w in zip(keys, self.words) if len(w) < 6]
        self._short_idx = [self.exact[k] for k in self._short]

    def _prefix(self, s: set) -> list:
        n = len(s)
        plen = n - math.ceil(self.jt * n - 1e-9) + 1
        return sorted(s, key=lambda t: self._rank.get(t, (0, t)))[:plen]

    # -------------------------------------------------------------- detail API
    def check_all(self, text: str, first_only: bool = False) -> list[tuple[str, str, str]]:
        """List of (kind, protected_key, matched_span) hits (at most one per kind). matched_span is the shared
        material: the whole normalised text (exact/jaccard/edit), the contained string (containment) or the
        shared word n-gram (ngram)."""
        nk = norm_key(text)
        if not nk:
            return []
        ck = (nk, first_only)
        hit = self._cache.get(ck)
        if hit is not None:
            return hit
        res: list[tuple[str, str, str]] = []

        def done():
            if len(self._cache) < self._cache_size:
                self._cache[ck] = res
            return res

        if nk in self.exact:
            res.append(("exact", nk, nk))
            if first_only:
                return done()
        w = nk.split()
        n = len(w)
        # containment
        cont = None
        span = nk
        if n >= self.mcw:
            if nk in self._subspan:
                cont = self.keys[self._subspan[nk]]
            else:
                for j in range(n - self.mcw + 1):
                    ids = self._anchor.get(" ".join(w[j:j + self.mcw]))
                    if not ids:
                        continue
                    for i in ids:
                        pw = self.words[i]
                        if len(pw) < n and w[j:j + len(pw)] == pw:
                            cont = span = self.keys[i]
                            break
                    if cont:
                        break
        if cont:
            res.append(("containment", cont, span))
            if first_only:
                return done()
        # jaccard
        ts = set(w)
        lt = len(ts)
        if lt >= 6:
            cands = set()
            for t in self._prefix(ts):
                cands.update(self._pref.get(t, ()))
            best = None
            for i in cands:
                b = self.sets[i]
                lb = len(b)
                if min(lt, lb) / max(lt, lb) < self.jt:
                    continue
                inter = len(ts & b)
                if inter / (lt + lb - inter) >= self.jt and self.keys[i] != nk:
                    best = self.keys[i]
                    break
            if best:
                res.append(("jaccard", best, nk))
                if first_only:
                    return done()
        # edit distance (short strings)
        if n < 6 and self._short:
            match = None
            if _rf_process is not None:
                r = _rf_process.extractOne(nk, self._short, scorer=_rf_lev.normalized_distance,
                                           score_cutoff=self.et)
                if r is not None and r[0] != nk:
                    match = r[0]
                elif r is not None and r[0] == nk:
                    match = None
            else:
                L = len(nk)
                for k in self._short:
                    if k == nk or abs(len(k) - L) > self.et * max(len(k), L):
                        continue
                    if _levenshtein(nk, k) / max(len(k), L) <= self.et:
                        match = k
                        break
            if match:
                res.append(("edit", match, nk))
                if first_only:
                    return done()
        # n-grams
        if n >= 5:
            ng = gram = None
            for j in range(n - 4):
                g5 = " ".join(w[j:j + 5])
                ids = self._ng5.get(g5)
                if ids:
                    ng, gram = self.keys[ids[0]], g5
                    break
                if j + 6 <= n:
                    g6 = g5 + " " + w[j + 5]
                    ids = self._ng6.get(g6)
                    if ids:
                        ng, gram = self.keys[ids[0]], g6
                        break
            if ng:
                res.append(("ngram", ng, gram))
        return done()

    def check(self, text: str) -> tuple[bool, str]:
        hits = self.check_all(text, first_only=True)
        if not hits:
            return False, ""
        kind, key, _ = hits[0]
        return True, f"{kind}: {key[:120]}"

    def check_row(self, parsed: dict) -> tuple[bool, str]:
        """Check vi, mvn and every history string of a parse_training_row() dict."""
        texts = [parsed.get("vi", ""), parsed.get("mvn", "")]
        for h in parsed.get("history") or []:
            texts += [h[1], h[2]]
        for t in texts:
            if t:
                leaked, why = self.check(t)
                if leaked:
                    return True, why
        return False, ""


# ====================================================================== orthography helpers
def has_vi_tone(tok: str) -> bool:
    return any(ch in VI_TONE_MARKS for ch in unicodedata.normalize("NFD", tok))


def _base(ch: str) -> str:
    return unicodedata.normalize("NFD", ch)[0]


def fold_diacritics(s: str) -> str:
    """Strip every diacritic (and đ->d): used to recognise diacritic-stripped copies of Vietnamese."""
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def syllable_parts(t: str) -> tuple[str, str, str, int]:
    """(onset, nucleus, coda, n_vowel_groups) of a lowercase NFC token.
    Vowels = base letters a e i o u y w (w = RPA vowel); 'y' before a vowel at token start is an onset."""
    isv = [_base(c) in VOWEL_BASES for c in t]
    if len(t) > 1 and t[0] == "y" and isv[1]:
        isv[0] = False
    if not any(isv):
        return t, "", "", 0
    first = isv.index(True)
    last = len(t) - 1 - isv[::-1].index(True)
    groups = 0
    prev = False
    for v in isv:
        if v and not prev:
            groups += 1
        prev = v
    return t[:first], t[first:last + 1], t[last + 1:], groups


# ====================================================================== authentic index + loan stats
def _pair_sources() -> list[tuple[str, object, str]]:
    """(tag, path, zip_member) of parallel sources used for VI vocabulary and LoanStats."""
    out = [("legacy_purified", V21_DIR / "legacy_purified" / "stage1_clean_base.jsonl", ""),
           ("stage2_vov4_mined_qe", V21_DIR / "stage2_vov4_mined_qe.jsonl", "")]
    s5a = find_v23_member("s5a_101k_consensus_vov4_bsl.jsonl")
    if s5a:
        out.append(("s5a_101k_consensus", s5a[0], s5a[1]))
    return [(t, p, m) for t, p, m in out if Path(p).exists()]


HUMAN_MVN_PAIR_TAGS = {"stage2_vov4_mined_qe", "s5a_101k_consensus"}  # MVN side is human-written (not filtered)


def _vocab_only_sources() -> list[tuple[str, object, str]]:
    """Extra sources whose VI side only feeds the Vietnamese lexicon (synthetic MVN not trusted for stats)."""
    out = []
    for d in ("new_v21_shards", "new_v22_shards"):
        for fp in sorted(glob.glob(str(V21_DIR / d / "*.jsonl"))):
            out.append((f"{d}/{Path(fp).name}", Path(fp), ""))
    return out


class LoanStats:
    """Copy rates of VI n-grams into MVN targets + aligned native forms, over purified pairs
    (legacy_purified + stage2 human-MVN + s5a human-MVN consensus), de-duplicated.
    Purification applied here: pairs whose MVN side is pure ASCII (>= 3 words; diacritic-stripped ASR-noise
    rows) or contains an RPA-shaped / English token are skipped.
    A copy = the VI n-gram verbatim, without diacritics, or MVN-respelled (each syllable = folded VI syllable
    + one MVN tone letter; tone letters derived from native authentic codas), e.g. xã -> xar."""

    def __init__(self):
        self.pairs_vi: list[str] = []
        self.pairs_mvn: list[str] = []
        self.pairs_mvn_fold: list[str] = []
        self.vi_post: dict[str, array] = {}
        self.mvn_df: Counter = Counter()
        self.tone_letters = ""
        self.skipped_ascii = 0
        self.skipped_rpa_en = 0
        self._memo: dict[str, dict] = {}

    @classmethod
    def build(cls, sources, auth: "AuthIndex | None" = None) -> "LoanStats":
        self = cls()
        if auth is not None:
            auth._derive()
            self.tone_letters = auth.tone_letters()
        seen = set()
        post = defaultdict(list)
        for tag, path, member in sources:
            for r in iter_jsonl(path, member):
                vi, mvn = r.get("vi"), r.get("mvn")
                if not vi or not mvn:
                    continue
                kv, km = norm_key(vi), norm_key(mvn)
                if not kv or not km or (kv, km) in seen:
                    continue
                seen.add((kv, km))
                if km.isascii() and len(km.split()) >= 3 and not kv.isascii():
                    self.skipped_ascii += 1
                    continue
                if auth is not None and tag not in HUMAN_MVN_PAIR_TAGS and any(
                        c == "english" or (c.startswith("rpa:") and not c.startswith("rpa:rpa_onset"))
                        for _, c in token_classes(mvn, auth, vi)):
                    # rpa_onset hybrids (txh/ntx/nts/tsh...) are contested AGENTS-table spellings: not filtered here
                    self.skipped_rpa_en += 1
                    continue
                pid = len(self.pairs_vi)
                self.pairs_vi.append(" " + kv + " ")
                self.pairs_mvn.append(" " + km + " ")
                self.pairs_mvn_fold.append(" " + fold_diacritics(km) + " ")
                for t in set(kv.split()):
                    post[t].append(pid)
                mw = km.split()
                feats = set(mw)
                feats.update(" ".join(mw[i:i + 2]) for i in range(len(mw) - 1))
                self.mvn_df.update(feats)
        self.vi_post = {t: array("i", ids) for t, ids in post.items()}
        return self

    def pair_ids(self, g: str) -> list[int]:
        toks = g.split()
        lists = [self.vi_post.get(t) for t in toks]
        if not lists or any(l is None for l in lists):
            return []
        lists.sort(key=len)
        cand = set(lists[0])
        for l in lists[1:]:
            cand &= set(l)
            if not cand:
                return []
        pad = " " + g + " "
        if len(toks) == 1:
            return sorted(cand)
        return sorted(i for i in cand if pad in self.pairs_vi[i])

    def stats(self, g: str, auth: "AuthIndex | None" = None, need_native: bool = True) -> dict:
        m = self._memo.get(g)
        if m is not None and (m.get("native_done") or not need_native):
            return m
        ids = self.pair_ids(g)
        pad = " " + g + " "
        fpad = " " + fold_diacritics(g) + " "
        multi = " " in g
        resp = None
        if self.tone_letters:
            tl = re.escape(self.tone_letters)
            resp = re.compile(" " + " ".join(re.escape(fold_diacritics(t)) + f"[{tl}]?" for t in g.split()) + " ")

        def copied(i):
            if pad in self.pairs_mvn[i] or (multi and fpad in self.pairs_mvn_fold[i]):
                return True
            return bool(resp is not None and resp.search(self.pairs_mvn_fold[i]))

        flags = [copied(i) for i in ids]
        n, c = len(ids), sum(flags)
        m = {"vi_pairs": n, "copies": c, "copy_rate": (c / n) if n else 0.0, "native": None, "native_done": False}
        if need_native and n:
            nocopy = [i for i, f in zip(ids, flags) if not f]
            if len(nocopy) > NATIVE_SAMPLE:
                step = len(nocopy) / NATIVE_SAMPLE
                nocopy = [nocopy[int(k * step)] for k in range(NATIVE_SAMPLE)]
            co = Counter()
            gtoks = set(g.split()) | {fold_diacritics(t) for t in g.split()}
            tls = set(self.tone_letters)
            gtoks |= {fold_diacritics(t) + x for t in g.split() for x in tls}
            for i in nocopy:
                mw = self.pairs_mvn[i].split()
                feats = set(mw)
                feats.update(" ".join(mw[k:k + 2]) for k in range(len(mw) - 1))
                co.update(feats)
            best = None
            nn = len(nocopy)
            for form, cc in co.items():
                if cc < NATIVE_MIN_COOC or cc / nn < NATIVE_MIN_SHARE:
                    continue
                ft = form.split()
                if any(has_vi_tone(t) or t in gtoks or fold_diacritics(t) in gtoks or t.isdigit() for t in ft):
                    continue
                dice = 2 * cc / (nn + self.mvn_df.get(form, cc))
                if dice < NATIVE_MIN_DICE:
                    continue
                if best is None or dice > best[1]:
                    best = (form, dice, cc / nn)
            if best:
                m["native"] = {"form": best[0], "dice": round(best[1], 3), "share": round(best[2], 3),
                               "auth_hits": auth.auth_hits(best[0]) if auth is not None else None}
            m["native_done"] = True
        self._memo[g] = m
        return m


class AuthIndex:
    VERSION = 9

    def __init__(self):
        self.signature: list = []
        self.n_lines = 0
        self.total_tokens = 0
        self.uni: Counter = Counter()
        self.bi: Counter = Counter()
        self.corpus = ""
        self.vi_tf: Counter = Counter()
        self.vi_total = 0
        self.loan: LoanStats | None = None
        self.sources: dict = {}
        self._derived = False
        self._ngram_memo: dict[str, int] = {}

    # ---------------------------------------------------------------- build / cache
    @staticmethod
    def _signature() -> list:
        sig = [AuthIndex.VERSION]
        mono = V21_DIR / "untapped_authentic_mvn.jsonl"
        if mono.exists():
            sig.append(_src_signature(mono))
        for tag, p, m in _pair_sources() + _vocab_only_sources():
            sig.append(_src_signature(p, m))
        return sig

    @classmethod
    def build(cls) -> "AuthIndex":
        self = cls()
        mono = V21_DIR / "untapped_authentic_mvn.jsonl"
        lines = []
        kept = dropped = 0
        for r in iter_jsonl(mono):
            if "_vi_" in (r.get("source") or ""):
                dropped += 1
                continue
            k = norm_key(r.get("mvn") or "")
            if not k:
                continue
            kept += 1
            w = k.split()
            self.uni.update(w)
            self.bi.update(" ".join(w[i:i + 2]) for i in range(len(w) - 1))
            lines.append(" " + k + " ")
        self.n_lines = kept
        self.total_tokens = sum(self.uni.values())
        self.corpus = "\n".join(lines)
        self.sources["authentic_mono"] = {"path": str(mono), "lines_kept": kept, "dropped_vi_sources": dropped}
        pair_src = _pair_sources()
        for tag, p, m in pair_src + _vocab_only_sources():
            n = 0
            for r in iter_jsonl(p, m):
                vi = r.get("vi")
                if vi:
                    self.vi_tf.update(norm_key(vi).split())
                    n += 1
            self.sources["vi_vocab:" + tag] = n
        self.vi_total = sum(self.vi_tf.values())
        self._derive()
        self.loan = LoanStats.build(pair_src, auth=self)
        self.sources["loan_pairs"] = {"sources": [t for t, _, _ in pair_src], "unique_pairs": len(self.loan.pairs_vi),
                                      "skipped_ascii_mvn_pairs": self.loan.skipped_ascii,
                                      "skipped_rpa_or_english_pairs": self.loan.skipped_rpa_en,
                                      "tone_letters": self.loan.tone_letters}
        self.signature = cls._signature()
        return self

    @classmethod
    def load_or_build(cls, cache_path=None, rebuild: bool = False) -> "AuthIndex":
        cache_path = Path(cache_path) if cache_path else V25_DATA / "cache" / "auth_index_v25.pkl"
        if cache_path.exists() and not rebuild:
            try:
                with open(cache_path, "rb") as f:
                    obj = pickle.load(f)
                if isinstance(obj, cls) and obj.signature == cls._signature():
                    obj._derive()
                    return obj
            except Exception:
                pass
        obj = cls.build()
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        gi = cache_path.parent / ".gitignore"
        if not gi.exists():
            gi.write_text("*\n", encoding="utf-8")
        with open(cache_path, "wb") as f:
            pickle.dump(obj, f, protocol=pickle.HIGHEST_PROTOCOL)
        obj._derive()
        return obj

    def __getstate__(self):
        st = dict(self.__dict__)
        for k in ("_onset_mvn", "_onset_any", "_coda_any", "_rhyme_tf", "_derived", "_ngram_memo",
                  "_rare_coda1", "_coda_mvn", "_native_total", "_fold_tf", "_cls_memo"):
            st.pop(k, None)
        return st

    def __setstate__(self, st):
        self.__dict__.update(st)
        self._derived = False
        self._ngram_memo = {}

    # ---------------------------------------------------------------- derived orthographic statistics
    def _derive(self):
        """Orthographic statistics over NATIVE authentic MVN tokens (no VI tone mark, not in the corpus
        Vietnamese lexicon, monosyllabic) and over the Vietnamese lexicon."""
        if self._derived:
            return
        onset_mvn, onset_vi, coda_mvn, coda_vi, rhyme = Counter(), Counter(), Counter(), Counter(), Counter()
        native_total = 0
        for t, c in self.uni.items():
            if not t.isalpha() or has_vi_tone(t) or self.is_vietnamese(t):
                continue
            on, nu, co, g = syllable_parts(t)
            if g != 1:
                continue
            native_total += c
            onset_mvn[on] += c
            coda_mvn[co] += c
            rhyme[nu + co] += c
        for t, c in self.vi_tf.items():
            if not t.isalpha():
                continue
            on, nu, co, g = syllable_parts(t)
            if g != 1:
                continue
            onset_vi[on] += c
            coda_vi[co] += c
        self._native_total = native_total
        self._onset_mvn = {o for o, c in onset_mvn.items() if c >= ONSET_MIN_TF}
        self._onset_any = self._onset_mvn | {o for o, c in onset_vi.items() if c >= ONSET_MIN_TF}
        self._coda_any = {o for o, c in coda_mvn.items() if c >= ONSET_MIN_TF} | \
                         {o for o, c in coda_vi.items() if c >= ONSET_MIN_TF}
        # single-letter codas that native MVN practically never uses (share < RARE_CODA_SHARE)
        self._rare_coda1 = {chr(x) for x in range(ord("a"), ord("z") + 1)
                            if chr(x) not in VOWEL_BASES and coda_mvn.get(chr(x), 0) < RARE_CODA_SHARE * native_total}
        self._coda_mvn = coda_mvn
        self._rhyme_tf = rhyme
        fold_tf = Counter()
        for t, c in self.uni.items():
            ft = fold_diacritics(t)
            if ft != t:
                fold_tf[ft] += c
        self._fold_tf = fold_tf
        self._derived = True

    def tone_letters(self) -> str:
        """MVN tone letters, derived: single consonant codas carried by >= TONE_LETTER_SHARE of native tokens."""
        self._derive()
        return "".join(sorted(c for c, n in self._coda_mvn.items()
                              if len(c) == 1 and c not in VOWEL_BASES and n >= TONE_LETTER_SHARE * self._native_total))

    def hmong_like_onset(self, on: str) -> str:
        """'' if not Hmong-like; 'mvn' if attested in native MVN; 'rpa' if unattested but formed by the
        Hmong prenasal/aspiration combinatorics on an attested MVN onset ('n'+X, X+'h', 'n'+X+'h')."""
        self._derive()
        if on in self._onset_mvn:
            return "mvn"
        core = on
        if core.startswith("n") and len(core) > 1:
            core = core[1:]
        if core.endswith("h") and len(core) > 1:
            core = core[:-1]
        if core != on and core and core in self._onset_mvn:
            return "rpa"
        return ""

    # ---------------------------------------------------------------- queries
    def auth_tf(self, tok: str) -> int:
        return self.uni.get(tok, 0)

    def auth_hits(self, ngram: str) -> int:
        """Occurrences of a (normalised) n-gram in authentic MVN."""
        g = norm_key(ngram)
        n = len(g.split())
        if n == 0:
            return 0
        if n == 1:
            return self.uni.get(g, 0)
        if n == 2:
            return self.bi.get(g, 0)
        v = self._ngram_memo.get(g)
        if v is None:
            v = self.corpus.count(" " + g + " ")
            self._ngram_memo[g] = v
        return v

    def is_vietnamese(self, tok: str) -> bool:
        """Vietnamese lexicon membership, derived from corpora: VI tone mark, or frequent on VI sides
        (tf >= 5) with a relative VI rate >= 2x its relative authentic-MVN rate."""
        t = tok.casefold()
        if has_vi_tone(t):
            return True
        vt = self.vi_tf.get(t, 0)
        if vt < VI_WORD_MIN_TF:
            return False
        vr = vt / max(1, self.vi_total)
        mr = self.uni.get(t, 0) / max(1, self.total_tokens)
        return vr >= VI_VS_MVN_RATE * mr

    def rhyme_rare(self, rhyme: str) -> bool:
        self._derive()
        return self._rhyme_tf.get(rhyme, 0) < RHYME_RARE_SHARE * self._native_total

    def loan_stats(self, g: str, need_native: bool = True) -> dict:
        return self.loan.stats(norm_key(g), self, need_native) if self.loan else \
            {"vi_pairs": 0, "copies": 0, "copy_rate": 0.0, "native": None}


# ====================================================================== data-derived detectors
def _tokens_with_case(text: str) -> list[tuple[str, str, bool]]:
    """(raw, lower, sentence_initial) tokens of NFC text."""
    t = unicodedata.normalize("NFC", text or "")
    out = []
    for m in WORD_RE.finditer(t):
        before = t[:m.start()].rstrip()
        sent_init = (not before) or before[-1] in ".!?:;\"“-–—\n(["
        out.append((m.group(0), m.group(0).casefold(), sent_init))
    return out


def _is_acronym(raw: str) -> bool:
    return sum(ch.isupper() for ch in raw) >= 2


def _rpa_signature(t: str, auth: AuthIndex) -> str:
    """RPA-shaped (orthographic, data-derived from native authentic MVN token statistics):
    one vowel group, coda of at most one letter (RPA tone letters are single consonants), a Hmong-like onset
    (attested in MVN, or prenasal/aspirated combination of an attested onset -- e.g. RPA-only clusters),
    AND at least one of:
      - onset is such an RPA-only combination           -> 'rpa_onset'
      - single-letter coda that native MVN ~never uses   -> 'rare_coda'  (derived: < RARE_CODA_SHARE)
      - nucleus contains 'w' (vowel letter absent in MVN) -> 'w_vowel'
      - plain-Latin rhyme (nucleus+coda) rare in native MVN -> 'rare_rhyme' (derived: < RHYME_RARE_SHARE)
    Hand-checked precision on a random 60-token sample (full corpora, before the ASCII-rhyme and
    stripped>=3 refinements): rpa_onset ~100%, rare_coda 5/6, w_vowel 1/2, rare_rhyme ~15% (mostly MVN typos,
    hence the refinements); see leak_audit_v25.json detector_samples for the post-refinement sample."""
    auth._derive()
    on, nu, co, g = syllable_parts(t)
    if g != 1 or len(co) > 1:
        return ""
    kind = auth.hmong_like_onset(on)
    if not kind:
        return ""
    if kind == "rpa":
        return f"rpa_onset:{on}"
    if co and co in auth._rare_coda1:
        return f"rare_coda:{co}"
    if "w" in nu:
        return "w_vowel"
    if (nu + co).isascii() and auth.rhyme_rare(nu + co):  # RPA is plain Latin: MVN-vowel rhymes are typos
        return f"rare_rhyme:{nu + co}"
    return ""


def rpa_signature(tok: str, auth: AuthIndex) -> str:
    """Public: signature string of an RPA-shaped token ('' if not RPA-shaped)."""
    return _rpa_signature(tok.casefold(), auth)


_STRONG_RPA = ("rpa_onset", "rare_coda", "w_vowel")


def _hmong_syllable(p: str, auth: AuthIndex) -> bool:
    on, nu, co, g = syllable_parts(p)
    return g == 1 and len(co) <= 1 and bool(auth.hmong_like_onset(on))


def _split_joined(t: str, auth: AuthIndex) -> str:
    """Polysyllabic ASCII token written without its space:
       'joined_mvn' = two authentic syllables (each >= 20 hits) that co-occur as a bigram (>= 3 hits);
       'rpa:joined' = two Hmong-shaped syllables written solid (RPA compounds), the first with a strong RPA
                      signature (rpa_onset / rare_coda / w_vowel), the second authentic or RPA-shaped and opening
                      with a consonant."""
    for k in range(1, len(t)):
        a, b = t[:k], t[k:]
        if syllable_parts(a)[3] != 1 or syllable_parts(b)[3] != 1:
            continue
        if auth.auth_tf(a) >= LOAN_SELF_AUTH_MIN and auth.auth_tf(b) >= LOAN_SELF_AUTH_MIN \
                and auth.bi.get(a + " " + b, 0) >= 3:
            return "joined_mvn"
    for k in range(1, len(t)):
        a, b = t[:k], t[k:]
        if not (_hmong_syllable(a, auth) and _hmong_syllable(b, auth)):
            continue
        sa, sb = _rpa_signature(a, auth), _rpa_signature(b, auth)
        ok_b = sb or auth.auth_tf(b) >= AUTH_ATTESTED_MIN
        # first syllable must itself be strongly RPA-shaped and the second must open with a consonant
        if sa.startswith(_STRONG_RPA) and ok_b and syllable_parts(b)[0]:
            return "rpa:joined"
    return ""


def classify_token(raw: str, auth: AuthIndex) -> str:
    """Data-derived class of one MVN-side token (memoised):
      ''                    fine: attested (>= 3 authentic hits), Vietnamese (copies are judged by
                            copied_vi_ngrams), digit/mixed, acronym (>= 2 capitals)
      'stripped'            ASCII token unattested itself whose diacritic-folded form matches >= 3 authentic
                            tokens (MVN written without diacritics, e.g. ASR-noise rows)
      'rpa:<signature>'     RPA-shaped (see _rpa_signature) or an RPA compound written solid ('rpa:joined')
      'joined_mvn'          two authentic MVN syllables written without the space
      'english'             ASCII, len >= 3, never (< 2x) on any VI side, and not a possible VI/MVN
                            syllable: >= 2 vowel groups (VI/MVN orthographic words are monosyllables) or an
                            onset/coda cluster unattested in authentic MVN and in the VI lexicon, or no vowel
      'name'                capitalised unattested token that is not English-shaped / or seen on VI sides
      'unattested'          everything else with < 3 authentic hits (invented / hallucinated MVN-looking words)
    """
    memo = auth.__dict__.setdefault("_cls_memo", {})
    v = memo.get(raw)
    if v is not None:
        return v
    t = raw.casefold()
    auth._derive()
    if not t.isalpha() or _is_acronym(raw) or has_vi_tone(t) \
            or auth.auth_tf(t) >= AUTH_ATTESTED_MIN or auth.is_vietnamese(t):
        v = ""
    elif t.isascii() and auth._fold_tf.get(t, 0) >= AUTH_ATTESTED_MIN:
        v = "stripped"
    elif raw[:1].isupper() and auth.vi_tf.get(t, 0) >= 2:
        v = "name"  # capitalised and used on VI sides: a proper name copied from the source
    else:
        sig = _rpa_signature(t, auth)
        if sig:
            v = "rpa:" + sig
        else:
            on, nu, co, g = syllable_parts(t)
            v = _split_joined(t, auth) if (g >= 2 and t.isascii()) else ""
            if not v:
                foreign_shape = g == 0 or g >= 2 or on not in auth._onset_any or co not in auth._coda_any
                if t.isascii() and len(t) >= 3 and foreign_shape and auth.vi_tf.get(t, 0) < 2:
                    v = "english"
                elif raw[:1].isupper():
                    v = "name"
                else:
                    v = "unattested"
    memo[raw] = v
    return v


def token_classes(mvn: str, auth: AuthIndex, vi: str | None = None) -> list[tuple[str, str]]:
    """[(raw_token, class)] for every non-fine token of an MVN string. If the paired VI text is given,
    tokens that also occur verbatim on the VI side (source copies such as names) are not reported."""
    vi_set = {t for _, t, _ in _tokens_with_case(vi)} if vi else set()
    out = []
    for raw, t, _ in _tokens_with_case(mvn):
        c = classify_token(raw, auth)
        if c and t not in vi_set:
            out.append((raw, c))
    return out


def rpa_shaped_tokens(mvn: str, auth: AuthIndex, vi: str | None = None) -> list[str]:
    """Hmong-RPA-shaped tokens (lowercased): classify_token class 'rpa:*'. Use rpa_signature() for the kind."""
    return [r.casefold() for r, c in token_classes(mvn, auth, vi) if c.startswith("rpa:")]


def english_tokens(mvn: str, auth: AuthIndex, vi: str | None = None) -> list[str]:
    """English / foreign Latin-script tokens inside MVN without any offline wordlist (classify_token 'english'):
    ASCII alphabetic, len >= 3, not an acronym, < 3 authentic hits, not in the corpus Vietnamese lexicon and seen
    < 2x on any VI side, not RPA-shaped / diacritic-stripped / space-joined MVN, and not a possible VI/MVN syllable
    (polysyllabic, or onset/coda cluster unattested in authentic MVN and VI). Precision: see leak_audit_v25.json."""
    return [r for r, c in token_classes(mvn, auth, vi) if c == "english"]


def unattested_tokens(mvn: str, auth: AuthIndex, vi: str | None = None) -> list[str]:
    """Weak class: lowercase-initial tokens with < 3 authentic hits that are not RPA/English/stripped/joined."""
    return [r.casefold() for r, c in token_classes(mvn, auth, vi) if c == "unattested"]


def stripped_tokens(mvn: str, auth: AuthIndex, vi: str | None = None) -> list[str]:
    return [r.casefold() for r, c in token_classes(mvn, auth, vi) if c == "stripped"]


def allowed_loan(ngram: str, stats) -> bool:
    """A Vietnamese n-gram may be copied into MVN iff
         (copy rate >= 85% in purified training targets AND no aligned native form with >= 20 authentic hits)
      OR the loan itself has >= 20 authentic MVN hits.
    `stats` is an AuthIndex (preferred) or a LoanStats."""
    auth = stats if isinstance(stats, AuthIndex) else None
    loan = stats.loan if auth is not None else stats
    g = norm_key(ngram)
    if not g:
        return True
    if auth is not None and auth.auth_hits(g) >= LOAN_SELF_AUTH_MIN:
        return True
    if loan is None:
        return False
    st = loan.stats(g, auth, need_native=False)
    if st["vi_pairs"] == 0 or st["copy_rate"] < LOAN_COPY_RATE:
        return False
    st = loan.stats(g, auth, need_native=True)
    nat = st["native"]
    if nat and (nat.get("auth_hits") or 0) >= LOAN_NATIVE_AUTH_MIN:
        return False
    return True


def _viet_only(raw: str, t: str, auth: AuthIndex) -> bool:
    """Token that cannot be authentic MVN orthography: carries a VI tone mark, or is a corpus Vietnamese word
    with < 20 authentic hits."""
    if has_vi_tone(t):
        return True
    return auth.is_vietnamese(t) and auth.auth_tf(t) < LOAN_SELF_AUTH_MIN


_loan_memo: dict[tuple[int, str], bool] = {}


def _allowed_cached(g: str, auth: AuthIndex) -> bool:
    k = (id(auth), g)
    v = _loan_memo.get(k)
    if v is None:
        v = allowed_loan(g, auth)
        _loan_memo[k] = v
    return v


def copied_vi_ngrams(vi: str, mvn: str, auth: AuthIndex, max_n: int = 4) -> list[str]:
    """Vietnamese word n-grams (n <= 4) copied verbatim from the VI side into the MVN side that are NOT
    allowed loans. Digits, acronyms and proper names (capitalised, not sentence-initial) are skipped.
    Each copied span is covered greedily by the longest allowed loan; uncovered Vietnamese-only tokens are
    reported as the longest copied n-gram starting there."""
    if not vi or not mvn:
        return []
    vt = [t for _, t, _ in _tokens_with_case(vi)]
    vgrams = set()
    for n in range(1, max_n + 1):
        for i in range(len(vt) - n + 1):
            vgrams.add(" ".join(vt[i:i + n]))
    mt = _tokens_with_case(mvn)
    skip = [t.isdigit() or not t.isalpha() and any(c.isdigit() for c in t) or _is_acronym(raw)
            or (raw[:1].isupper() and not s0) for raw, t, s0 in mt]
    low = [t for _, t, _ in mt]
    out = []
    i = 0
    while i < len(mt):
        if skip[i] or low[i] not in vgrams:
            i += 1
            continue
        # longest copied n-gram starting at i (inside the VI n-gram set, no skipped tokens)
        L = 1
        while L < max_n and i + L < len(mt) and not skip[i + L] and " ".join(low[i:i + L + 1]) in vgrams:
            L += 1
        span = low[i:i + L]
        vo = [_viet_only(mt[i + k][0], span[k], auth) for k in range(L)]
        if not any(vo):
            i += 1
            continue
        # meaningful copied units starting here (>= 2 tokens, >= 5 VI pairs in LoanStats, carrying a
        # Vietnamese-only token), shortest first
        units = [n for n in range(2, L + 1)
                 if any(vo[:n]) and auth.loan_stats(" ".join(span[:n]), need_native=False)["vi_pairs"] >= 5]
        # cover by the longest allowed loan carrying a Vietnamese-only token. A single token is covered by its
        # own allowance only when it does not open a longer meaningful copied unit: e.g. 'giới' / 'xe' may be
        # attested on their own, but the collocations 'biên giới' / 'xe máy' are judged as units.
        # A multi-token cover must itself be a meaningful unit (>= 5 VI pairs) or authentically attested: a rare
        # superstring (e.g. 'chìa khóa xe máy', 2 pairs, both copies) would otherwise license itself with a 100%
        # copy rate and hide a non-allowed collocation inside it ('xe máy').
        covered = 0
        for n in range(L, 0, -1):
            if n >= 2:
                cover_ok = n in units or auth.auth_hits(" ".join(span[:n])) >= LOAN_SELF_AUTH_MIN
            else:
                cover_ok = not units
            if any(vo[:n]) and cover_ok and _allowed_cached(" ".join(span[:n]), auth):
                covered = n
                break
        if covered:
            i += covered
            continue
        # report the shortest meaningful unit, else the token itself if it is Vietnamese-only
        if units:
            rep = units[0]
        elif vo[0]:
            rep = 1
        else:
            i += 1
            continue
        out.append(" ".join(span[:rep]))
        i += rep
    return out


# ====================================================================== legacy gates re-exported
def banned_rpa_table_hit(mvn: str) -> bool:
    """AGENTS.md banned RPA table (as already encoded in hygiene_v23)."""
    return bool(hyg.HARD_FORBIDDEN_MVN_RE.search(mvn or ""))


def has_cjk_thai(s: str) -> bool:
    return bool(hyg.CJK_THAI_RE.search(s or ""))


is_semantically_poisoned = hyg.is_semantically_poisoned
digits_match = hyg.digits_match


# ====================================================================== self test
def _self_test(verbose: bool = True) -> int:
    fails = 0

    def ok(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
        if verbose:
            print(("PASS " if cond else "FAIL ") + msg)

    # prompt format
    for d in ("vi_to_mvn", "mvn_to_vi"):
        ok(format_student_prompt(d, "xin chào") == hyg.format_hy18_prompt(d, "xin chào"), f"format_student_prompt {d}")
    h = [("vi_to_mvn", "Chào bác", "Nhoz jông", "officer")]
    ok(format_student_prompt("mvn_to_vi", "Zos", h) == hyg.format_hy18_prompt("mvn_to_vi", "Zos", h), "prompt w/ history")

    # leak guard on synthetic protected strings
    prot = ["Alo lênhx tưs hu",
            "Bà con tuyệt đối không đốt nương gần rừng phòng hộ trong mùa khô",
            "Cảm ơn bác",
            "Cán bộ ơi tôi nghi thằng nhà cuối bản hay hút chích ma túy",
            "Một hai ba bốn năm sáu bảy"]
    g = LeakGuard(prot)
    ok(g.check("alo, lênhx tưs hu?")[1].startswith("exact"), "exact (punct/case-insensitive)")
    ok(g.check("Nak hmo alo lênhx tưs hu nhaz")[1].startswith("containment"), "containment protected-in-text")
    ok(g.check("tuyệt đối không đốt nương gần rừng")[1].startswith("containment"), "containment text-in-protected")
    ok(g.check("Bà con tuyệt đối không đốt nương gần rừng trong mùa khô phòng hộ")[1].startswith(("jaccard", "containment")),
       "jaccard reorder")
    ok(g.check("Cám ơn bác")[1].startswith("edit"), "edit distance short")
    ok(g.check("Hôm qua cán bộ ơi tôi nghi thằng nhà bên cạnh")[1].startswith("ngram"), "6-gram shared")
    ok(g.check("số đếm: một hai ba bốn năm rồi thôi")[1].startswith("ngram"), "5-gram (6-9 word protected)")
    ok(not g.check("Hnuz no ntux no hênhr")[0], "clean text passes")
    ok(not g.check("cảm ơn")[0], "2-word prefix not leaked (edit > 0.30)")

    # protected corpus loads
    try:
        p = load_protected_strings()
        ok(len(p) > 1000, f"load_protected_strings -> {len(p)} keys")
    except FileNotFoundError as e:
        ok(False, str(e))

    # syllable parsing
    ok(syllable_parts("zôngx") == ("z", "ô", "ngx", 1), "syllable_parts zôngx")
    ok(syllable_parts("friday")[3] == 2, "friday polysyllabic")
    ok(syllable_parts("yooj")[0] == "y", "y onset")
    if verbose:
        print(f"self-test: {fails} failure(s)")
    return fails


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", default=True)
    ap.add_argument("--with-index", action="store_true", help="also build/load AuthIndex and probe detectors")
    ap.add_argument("--write-snapshot", action="store_true", help="write data_v25_hy_mt3/protected_strings_v25.json")
    a = ap.parse_args()
    rc = _self_test()
    if a.write_snapshot:
        print(write_protected_snapshot())
    if a.with_index:
        auth = AuthIndex.load_or_build()
        print("auth lines", auth.n_lines, "tokens", auth.total_tokens, "loan pairs", len(auth.loan.pairs_vi))
        for s in ["Hnuz Friday cur muk ciêz", "Nab tom cur", "Tshaib plaz lơưv", "Nres tav sim", "Zoo hênhr",
                  "Cur muk 5 meters", "Côx muôx account tsik?"]:
            print(s, "| en:", english_tokens(s, auth), "| rpa:", rpa_shaped_tokens(s, auth),
                  "| unatt:", unattested_tokens(s, auth))
        for vi, mvn in [("Bà con không vượt biên giới", "Pêx xênhv tsik txhoz đhâu biên giới"),
                        ("Công an xã làm căn cước công dân", "Công an xã uô căn cước công dân")]:
            print(vi, "->", mvn, "| copies:", copied_vi_ngrams(vi, mvn, auth))
    sys.exit(1 if rc else 0)
