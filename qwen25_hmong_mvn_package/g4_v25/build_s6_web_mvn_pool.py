#!/usr/bin/env python3
"""
V25 shard-6 source pool: NEW authentic MVN text for back-translation distillation (Hmong side stays human).

  s6a_web_new_sentences  sentences from VOV4 Mông + Báo Sơn La Mông (2020-2026 crawl) that are NOT already in
                         untapped_authentic_mvn.jsonl / training shards (exact + 5-gram near-duplicate check)
  s6b_short_clauses      2-6 word clauses cut at punctuation from ALL authentic MVN sentences (old pool + s6a),
                         for the short-utterance gap; clauses inside quotation marks (spoken lines) first

No Vietnamese is generated here: the Vietnamese side is produced later by the fine-tuned teacher(s) with
round-trip / dual-teacher QE (same recipe as s5a_101k), then gated again by hygiene_v25.

Gates (all data-derived, from hygiene_v25): CJK/Thai, banned-RPA table, RPA-shaped / English tokens,
native-MVN token share, unattested-token share, LeakGuard (exact/containment/jaccard/edit/ngram) against every
protected test string. Output rows: {"mvn", "source", "url", "kind", "n_words", "quoted"}.

Usage:
  python -X utf8 qwen25_hmong_mvn_package/g4_v25/build_s6_web_mvn_pool.py --web-dir <crawl dir with vov4/ sl/>
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hygiene_v25 as H  # noqa: E402

OUT_DIR = H.V25_DATA / "s6_pool"
RAW_DIR = H.V25_DATA / "raw_web_v25"

VOV4_DATE = re.compile(r"^(Thứ \S+|Chủ nhật), \d\d:\d\d, \d\d/\d\d/\d{4}$")
SL_DATE = re.compile(r"^\d\d/\d\d/\d{4} - \d\d:\d\d$")
SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+|\s*;\s*|(?<=\.)/\.|\s+-\s+(?=[A-ZĐ])")
CLAUSE_SPLIT = re.compile(r"\s*[,;:()\[\]]\s*|\s*[“”\"«»]\s*|\s+-\s+|\.\.\.")
QUOTE_RE = re.compile(r"[“\"]([^”\"]{3,400})[”\"]")
LEAD_JUNK = re.compile(r"^(Băng|Bang)\s*:\s*", re.I)

MIN_NATIVE_SENT = 0.60      # share of tokens that are attested native MVN (>= 3 authentic hits, not Vietnamese)
MIN_NATIVE_CLAUSE = 0.80
MAX_UNATTESTED_SHARE = 0.10
NEAR_DUP_SHARE = 0.80       # >= 80% of a sentence's word 5-grams already in the pool -> near duplicate
SENT_MIN_W, SENT_MAX_W = 4, 60
CLAUSE_MIN_W, CLAUSE_MAX_W = 2, 6


def body_lines(text: str, site: str) -> list[str]:
    L = [l.strip() for l in text.split("\n")]
    date_re = VOV4_DATE if site == "vov4" else SL_DATE
    s = next((i for i, l in enumerate(L) if date_re.match(l)), None)
    if s is None:
        return []
    out = []
    for l in L[s + 1:]:
        if site == "vov4" and l.startswith("Tags:"):
            break
        if site == "sl" and (l == "-->" or l.startswith("Phênhz, saz lax")):
            break
        if l in ("VOV Tây Bắc", "VOV4", "") or (site == "sl" and l.startswith("thứ ")):
            continue
        out.append(LEAD_JUNK.sub("", l))
    # last short line is usually the byline (author names)
    while out and len(out[-1].split()) < 8:
        out.pop()
    return out


def native_share(text: str, auth) -> tuple[float, float, int]:
    toks = H.WORD_RE.findall(text)
    if not toks:
        return 0.0, 1.0, 0
    nat = unatt = 0
    for raw in toks:
        t = raw.casefold()
        if t.isdigit():
            continue
        if not H.has_vi_tone(t) and auth.auth_tf(t) >= H.AUTH_ATTESTED_MIN and not auth.is_vietnamese(t):
            nat += 1
        elif H.classify_token(raw, auth) == "unattested":
            unatt += 1
    words = [t for t in toks if not t.isdigit()] or toks
    return nat / len(words), unatt / len(words), len(toks)


def reject_reason(text: str, auth, guard, min_native: float) -> str:
    if H.has_cjk_thai(text):
        return "cjk_thai"
    if H.banned_rpa_table_hit(text):
        return "banned_rpa"
    if H.rpa_shaped_tokens(text, auth):
        return "rpa_shaped"
    if H.english_tokens(text, auth):
        return "english"
    nat, unatt, _ = native_share(text, auth)
    if nat < min_native:
        return "low_native_share"
    if unatt > MAX_UNATTESTED_SHARE:
        return "unattested_tokens"
    leaked, why = guard.check(text)
    if leaked:
        return "leak:" + why.split(":")[0]
    return ""


VARIANT_STD_MIN = 20        # standard (VOV4) counterpart must have >= 20 hits in VOV4 authentic text ...
VARIANT_SELF_MAX = 0        # ... and the variant itself 0 hits there


def variant_tokens(text: str, vov4_tf: Counter) -> list[str]:
    """Báo Sơn La writes the rhyme 'ia' where VOV4 and the official TT 34/2020 rhyme list write 'iê'
    (thiaz/thiêz, siaz/siêz, nhiax/nhiêx). Data-derived detector: a token containing 'ia' that never occurs in
    VOV4 text while its 'iê' counterpart is frequent there. Such rows are used for MVN->VI only (input robustness),
    never as VI->MVN targets, so the student keeps one (official) spelling."""
    out = []
    for t in H.norm_key(text).split():
        if "ia" in t and vov4_tf.get(t, 0) <= VARIANT_SELF_MAX and vov4_tf.get(t.replace("ia", "iê"), 0) >= VARIANT_STD_MIN:
            out.append(t)
    return out


def grams(key: str, n: int = 5) -> list[int]:
    w = key.split()
    return [hash(" ".join(w[i:i + n])) for i in range(len(w) - n + 1)]


def clean_unit(s: str) -> str:
    s = s.strip().strip("“”\"'«»-–—•*/ ").strip()
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\s+([,.!?;:])", r"\1", s)
    return s.rstrip(" ,;:")


def split_sentences(text: str) -> list[str]:
    out = []
    for s in SENT_SPLIT.split(text):
        s = clean_unit(s or "")
        if s:
            out.append(s)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--web-dir", required=True)
    ap.add_argument("--clause-cap", type=int, default=40000)
    ap.add_argument("--seed", type=int, default=25)
    args = ap.parse_args()
    random.seed(args.seed)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print("[s6] loading AuthIndex + protected strings ...", flush=True)
    auth = H.AuthIndex.load_or_build()
    guard = H.LeakGuard(H.load_protected_strings())

    # ---------------------------------------------------------------- existing authentic MVN (for novelty)
    pool_keys, pool_grams, old_sents = set(), set(), []
    vov4_tf = Counter()
    for r in H.iter_jsonl(H.V21_DIR / "untapped_authentic_mvn.jsonl"):
        if "_vi_" in (r.get("source") or ""):
            continue
        if (r.get("source") or "").startswith("vov4"):
            vov4_tf.update(H.norm_key(r.get("mvn") or "").split())
        for s in split_sentences(H.norm_text(r.get("mvn") or "")):
            k = H.norm_key(s)
            pool_keys.add(k)
            pool_grams.update(grams(k))
            old_sents.append((s, r.get("source") or "untapped"))
    n_train_keys = 0
    for fp in [H.V21_DIR / "legacy_purified" / "stage1_clean_base.jsonl"] + sorted(glob.glob(str(H.V21_DIR / "new_v2*_shards" / "*.jsonl"))):
        for r in H.iter_jsonl(fp):
            p = H.parse_training_row(r) or {}
            m = p.get("mvn") or r.get("mvn")
            if m:
                k = H.norm_key(m)
                pool_keys.add(k)
                pool_grams.update(grams(k))
                n_train_keys += 1
    print(f"[s6] existing: {len(old_sents):,} pool sentences, {n_train_keys:,} training MVN sides, "
          f"{len(pool_keys):,} keys, {len(pool_grams):,} 5-grams", flush=True)

    # ---------------------------------------------------------------- crawl -> raw archive + sentences
    stats = Counter()
    quarantine = []
    new_rows, seen = [], set()
    for site in ("vov4", "sl"):
        files = sorted(glob.glob(os.path.join(args.web_dir, site, "txt", "*.txt")))
        with gzip.open(RAW_DIR / f"{site}_pages.jsonl.gz", "wt", encoding="utf-8") as raw_f:
            for fp in files:
                text = open(fp, encoding="utf-8").read()
                url = text.split("\n", 1)[0].strip()
                body = body_lines(text, site)
                raw_f.write(json.dumps({"url": url, "body": body}, ensure_ascii=False) + "\n")
                stats[f"{site}_pages"] += 1
                stats[f"{site}_pages_with_body"] += bool(body)
                quoted_spans = {H.norm_key(q) for line in body for q in QUOTE_RE.findall(line)}
                for line in body:
                    for s in split_sentences(H.norm_text(line)):
                        nw = len(s.split())
                        stats["sent_total"] += 1
                        if not (SENT_MIN_W <= nw <= SENT_MAX_W):
                            stats["sent_len_out"] += 1
                            continue
                        k = H.norm_key(s)
                        if k in seen:
                            stats["sent_dup_crawl"] += 1
                            continue
                        seen.add(k)
                        if k in pool_keys:
                            stats["sent_dup_pool"] += 1
                            continue
                        g = grams(k)
                        if g and sum(x in pool_grams for x in g) / len(g) >= NEAR_DUP_SHARE:
                            stats["sent_near_dup_pool"] += 1
                            continue
                        why = reject_reason(s, auth, guard, MIN_NATIVE_SENT)
                        if why:
                            stats["sent_drop_" + why] += 1
                            quarantine.append({"mvn": s, "url": url, "kind": "sentence", "reason": why})
                            continue
                        quoted = any(k in q or q in k for q in quoted_spans if q)
                        var = variant_tokens(s, vov4_tf)
                        new_rows.append({"mvn": s, "source": f"web_{site}_2020_2026", "url": url, "kind": "sentence",
                                         "n_words": nw, "quoted": quoted, "variant_tokens": var,
                                         "directions": ["mvn_to_vi"] if var else ["mvn_to_vi", "vi_to_mvn"]})
    stats["s6a_kept"] = len(new_rows)
    print(f"[s6] s6a new sentences kept: {len(new_rows):,}", flush=True)

    # ---------------------------------------------------------------- short clauses from ALL authentic sentences
    clause_cnt, clause_meta = Counter(), {}
    sources = [(s, src, "", False) for s, src in old_sents] + [(r["mvn"], r["source"], r["url"], r["quoted"]) for r in new_rows]
    for s, src, url, quoted_sent in sources:
        quoted_keys = {H.norm_key(q) for q in QUOTE_RE.findall(s)}
        for c in CLAUSE_SPLIT.split(s):
            c = clean_unit(c or "")
            nw = len(c.split())
            if not (CLAUSE_MIN_W <= nw <= CLAUSE_MAX_W):
                continue
            k = H.norm_key(c)
            if not k or k in pool_keys:
                continue  # already a full training/pool sentence on its own
            if re.search(r"\d", c):
                continue  # numeric fragments ("9 paz", "yax 1") are meaningless alone; numbers live in s3e
            clause_cnt[k] += 1
            if k not in clause_meta:
                clause_meta[k] = {"mvn": c, "source": f"clause_{src}", "url": url, "kind": "clause",
                                  "n_words": nw, "quoted": quoted_sent or any(k in q for q in quoted_keys)}
    stats["clause_unique"] = len(clause_meta)
    clauses = []
    for k, m in clause_meta.items():
        why = reject_reason(m["mvn"], auth, guard, MIN_NATIVE_CLAUSE)
        if why:
            stats["clause_drop_" + why] += 1
            if len(quarantine) < 200000:
                quarantine.append({**m, "reason": why})
            continue
        nat_tokens = sum(1 for t in k.split() if auth.auth_tf(t) >= H.AUTH_ATTESTED_MIN and not auth.is_vietnamese(t))
        if nat_tokens < 2:
            stats["clause_drop_too_few_native"] += 1
            continue
        m["freq"] = clause_cnt[k]
        m["variant_tokens"] = variant_tokens(m["mvn"], vov4_tf)
        m["directions"] = ["mvn_to_vi"] if m["variant_tokens"] else ["mvn_to_vi", "vi_to_mvn"]
        clauses.append(m)
    stats["clause_pass"] = len(clauses)
    # spoken lines first, then a random sample (no frequency bias toward formulaic news phrases)
    random.shuffle(clauses)
    clauses.sort(key=lambda m: (not m["quoted"], len(m["directions"]) == 1))
    if len(clauses) > args.clause_cap:
        stats["clause_capped_out"] = len(clauses) - args.clause_cap
        clauses = clauses[:args.clause_cap]
    stats["s6b_kept"] = len(clauses)
    stats["s6b_quoted"] = sum(m["quoted"] for m in clauses)

    # ---------------------------------------------------------------- write
    def dump(name, rows):
        with open(OUT_DIR / name, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    dump("s6a_web_new_sentences.jsonl", new_rows)
    dump("s6b_short_clauses.jsonl", clauses)
    dump("quarantine_s6_pool.jsonl", quarantine)
    # final leak assertion (AGENTS.md: leak_hits == 0)
    leak_hits = sum(guard.check(r["mvn"])[0] for r in new_rows + clauses)
    assert leak_hits == 0, f"leak_hits={leak_hits}"
    manifest = {
        "stats": dict(stats),
        "leak_hits": leak_hits,
        "s6a_rows": len(new_rows), "s6b_rows": len(clauses),
        "s6a_by_source": dict(Counter(r["source"] for r in new_rows)),
        "s6b_len_hist": dict(sorted(Counter(m["n_words"] for m in clauses).items())),
        "s6a_m2v_only_variant": sum(len(r["directions"]) == 1 for r in new_rows),
        "s6b_m2v_only_variant": sum(len(r["directions"]) == 1 for r in clauses),
        "variant_examples": Counter(t for r in new_rows for t in r["variant_tokens"]).most_common(25),
        "gates": {"MIN_NATIVE_SENT": MIN_NATIVE_SENT, "MIN_NATIVE_CLAUSE": MIN_NATIVE_CLAUSE,
                  "MAX_UNATTESTED_SHARE": MAX_UNATTESTED_SHARE, "NEAR_DUP_SHARE": NEAR_DUP_SHARE,
                  "SENT_WORDS": [SENT_MIN_W, SENT_MAX_W], "CLAUSE_WORDS": [CLAUSE_MIN_W, CLAUSE_MAX_W]},
        "note": "Hmong side only (human-written). Vietnamese side must come from teacher distillation + QE; "
                "every resulting pair must pass hygiene_v25 again before entering a training shard.",
    }
    json.dump(manifest, open(OUT_DIR / "manifest_s6_pool.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(manifest, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
