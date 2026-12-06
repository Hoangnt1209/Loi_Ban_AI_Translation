#!/usr/bin/env python3
"""
V25 leak + lexical-poison audit over every existing training source (read-only; nothing is modified).

Scans:
  data_v21_platinum/train_v22_apex.jsonl, train_v21_platinum.jsonl, legacy_purified/stage1_clean_base.jsonl,
  new_v21_shards/*.jsonl, new_v22_shards/*.jsonl, untapped_authentic_mvn.jsonl, stage2_vov4_mined_qe.jsonl,
  and (streamed from monglink_v23/*.zip, never extracted) train_v23_platinum.jsonl,
  s5a_101k_consensus_vov4_bsl.jsonl, s5b_multiturn_dialogue.jsonl.

Writes data_v25_hy_mt3/leak_audit_v25.json with, per file:
  - leak counts per reason (exact / containment / jaccard / edit / ngram): row-level primary reason (strongest
    kind over all strings of the row incl. multi-turn history), row-level any-reason, unique protected strings hit,
    top protected strings, examples
  - lexical counts on the MVN side of each pair: english, rpa (by signature kind), stripped-diacritics, joined,
    unattested tokens, unattested VI copies (copied_vi_ngrams), banned-RPA-table hits, semantic poison,
    CJK/Thai, digit mismatch -- all rows and V->M targets separately, with top tokens and examples
  - random detector samples (english / rpa) for hand precision checks
Also writes data_v25_hy_mt3/protected_strings_v25.json (frozen protected snapshot for Colab).

Usage:
  python -X utf8 qwen25_hmong_mvn_package/g4_v25/audit_leaks_v25.py [--limit N] [--skip-zip] [--out PATH]
"""
from __future__ import annotations

import argparse
import glob
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hygiene_v25 as H  # noqa: E402

V21 = H.V21_DIR
OUT_DEFAULT = H.V25_DATA / "leak_audit_v25.json"
COMMON_SPAN_DF = 20  # a matched span shared by >= 20 distinct leaked texts (all sources) = common phrase
LEX_KEYS = ["english", "rpa", "stripped", "joined_mvn", "unattested", "unattested_copy", "banned_rpa_table",
            "semantic_poison", "cjk_thai", "digit_mismatch"]


def training_sources(skip_zip: bool = False) -> list[tuple[str, object, str]]:
    src = [("data_v21_platinum/train_v22_apex.jsonl", V21 / "train_v22_apex.jsonl", ""),
           ("data_v21_platinum/train_v21_platinum.jsonl", V21 / "train_v21_platinum.jsonl", ""),
           ("data_v21_platinum/legacy_purified/stage1_clean_base.jsonl",
            V21 / "legacy_purified" / "stage1_clean_base.jsonl", "")]
    for d in ("new_v21_shards", "new_v22_shards"):
        for fp in sorted(glob.glob(str(V21 / d / "*.jsonl"))):
            src.append((f"data_v21_platinum/{d}/{Path(fp).name}", Path(fp), ""))
    src += [("data_v21_platinum/untapped_authentic_mvn.jsonl", V21 / "untapped_authentic_mvn.jsonl", ""),
            ("data_v21_platinum/stage2_vov4_mined_qe.jsonl", V21 / "stage2_vov4_mined_qe.jsonl", "")]
    if not skip_zip:
        for name in ("train_v23_platinum.jsonl", "s5a_101k_consensus_vov4_bsl.jsonl", "s5b_multiturn_dialogue.jsonl"):
            loc = H.find_v23_member(name)
            if loc:
                tag = f"{Path(loc[0]).name}::{loc[1]}" if loc[1] else str(loc[0])
                src.append((tag, loc[0], loc[1]))
            else:
                print(f"[warn] {name} not found in monglink_v23/", flush=True)
    return [s for s in src if Path(s[1]).exists()]


class FileAudit:
    def __init__(self, name: str, max_examples: int):
        self.name = name
        self.mx = max_examples
        self.rows = 0
        self.parsed = 0
        self.by_dir = Counter()
        self.leak_rows = 0
        self.primary = Counter()
        self.any_kind = Counter()
        self.prot_hits = Counter()
        self.leak_examples = defaultdict(list)
        self.primary_spans = Counter()  # (primary kind, span) -> rows
        self.lex_rows = Counter()
        self.lex_rows_v2m = Counter()
        self.rpa_kinds = Counter()
        self.top_tokens = defaultdict(Counter)
        self.lex_examples = defaultdict(list)

    def add_leak(self, kinds: dict):
        """kinds: kind -> (field, text, protected, span)"""
        if not kinds:
            return
        self.leak_rows += 1
        prim = min(kinds, key=H.LeakGuard.KINDS.index)
        self.primary[prim] += 1
        self.primary_spans[(prim, kinds[prim][3])] += 1
        for k, (fld, txt, prot, span) in kinds.items():
            self.any_kind[k] += 1
            self.prot_hits[prot] += 1
            if len(self.leak_examples[k]) < self.mx:
                self.leak_examples[k].append({"field": fld, "text": txt[:220], "protected": prot[:180],
                                              "span": span[:120]})

    def split_specific(self, span_df: Counter) -> dict:
        spec, common = Counter(), Counter()
        for (k, span), n in self.primary_spans.items():
            (common if span_df.get(span, 0) >= COMMON_SPAN_DF else spec)[k] += n
        return {"specific": {k: spec.get(k, 0) for k in H.LeakGuard.KINDS},
                "common_phrase": {k: common.get(k, 0) for k in H.LeakGuard.KINDS},
                "rows_leaked_specific": sum(spec.values())}

    def to_json(self) -> dict:
        return {
            "rows": self.rows,
            "parsed_rows": self.parsed,
            "rows_by_direction": dict(self.by_dir),
            "leak": {
                "rows_leaked": self.leak_rows,
                "rows_by_primary_reason": {k: self.primary.get(k, 0) for k in H.LeakGuard.KINDS},
                "rows_by_any_reason": {k: self.any_kind.get(k, 0) for k in H.LeakGuard.KINDS},
                "unique_protected_hit": len(self.prot_hits),
                "top_protected": self.prot_hits.most_common(15),
                "examples": dict(self.leak_examples),
            },
            "lexical": {
                "rows_with": {k: self.lex_rows.get(k, 0) for k in LEX_KEYS},
                "vi_to_mvn_target_rows_with": {k: self.lex_rows_v2m.get(k, 0) for k in LEX_KEYS},
                "rpa_signature_kinds_tokens": dict(self.rpa_kinds),
                "top_tokens": {k: v.most_common(30) for k, v in self.top_tokens.items()},
                "examples": dict(self.lex_examples),
            },
        }


def lexical_row(p: dict, auth: H.AuthIndex) -> tuple[dict, list]:
    """Return ({category: [tokens]}, rpa_signatures) for the current pair (history excluded)."""
    mvn, vi = p.get("mvn") or "", p.get("vi") or ""
    out = {}
    rpa_sigs = []
    if not mvn:
        return out, rpa_sigs
    vi_arg = vi or None
    cls = H.token_classes(mvn, auth, vi_arg)
    for raw, c in cls:
        if c.startswith("rpa:"):
            out.setdefault("rpa", []).append(raw.casefold())
            rpa_sigs.append(c.split(":")[1])
        elif c in ("english", "stripped", "joined_mvn", "unattested"):
            out.setdefault(c, []).append(raw if c == "english" else raw.casefold())
    if vi:
        cp = H.copied_vi_ngrams(vi, mvn, auth)
        if cp:
            out["unattested_copy"] = cp
        if H.is_semantically_poisoned(vi, mvn):
            out["semantic_poison"] = ["*"]
        if not H.digits_match(vi, mvn):
            out["digit_mismatch"] = ["*"]
    if H.banned_rpa_table_hit(mvn):
        out["banned_rpa_table"] = [H.hyg.HARD_FORBIDDEN_MVN_RE.search(mvn).group(0).lower()]
    if H.has_cjk_thai(mvn) or H.has_cjk_thai(vi):
        out["cjk_thai"] = ["*"]
    return out, rpa_sigs


def audit_file(tag, path, member, guard: H.LeakGuard, auth: H.AuthIndex, limit: int, mx: int,
               lex_cache: dict, samples: dict, global_prot: Counter, global_leaked_texts: set,
               span_df: Counter) -> dict:
    fa = FileAudit(tag, mx)
    t0 = time.time()
    for r in H.iter_jsonl(path, member):
        if limit and fa.rows >= limit:
            break
        fa.rows += 1
        p = H.parse_training_row(r)
        if p is None:
            continue
        fa.parsed += 1
        src_tag = r.get("source") or ""
        vi_mono = p["kind"] == "mono" and "_vi_" in src_tag  # untapped '_vi_' lines are Vietnamese, not MVN
        if vi_mono:
            p = {"direction": "mono_vi", "vi": p["mvn"], "mvn": "", "history": [], "kind": "mono"}
        fa.by_dir[p["direction"]] += 1
        # ---- leaks (all strings of the row, incl. history)
        fields = [("mvn", p.get("mvn") or ""), ("vi", p.get("vi") or "")]
        for k, h in enumerate(p.get("history") or []):
            fields += [(f"history[{k}].src", h[1] or ""), (f"history[{k}].tgt", h[2] or "")]
        kinds = {}
        for fld, txt in fields:
            if not txt:
                continue
            hits = guard.check_all(txt)
            if not hits:
                continue
            for kind, prot, span in hits:
                kinds.setdefault(kind, (fld, txt, prot, span))
            nk = H.norm_key(txt)
            if nk not in global_leaked_texts:
                global_leaked_texts.add(nk)
                for _, prot, span in hits:
                    global_prot[prot] += 1
                for span in {sp for _, _, sp in hits}:
                    span_df[span] += 1
        fa.add_leak(kinds)
        # ---- lexical (current pair only)
        if p["direction"] in ("mono_vi",):
            continue
        key = (p.get("vi") or "", p.get("mvn") or "")
        res = lex_cache.get(key)
        if res is None:
            res = lexical_row(p, auth)
            lex_cache[key] = res
        cats, sigs = res
        v2m = p["direction"] == "vi_to_mvn"
        for c, toks in cats.items():
            fa.lex_rows[c] += 1
            if v2m:
                fa.lex_rows_v2m[c] += 1
            if toks != ["*"]:
                fa.top_tokens[c].update(toks)
            if len(fa.lex_examples[c]) < mx:
                fa.lex_examples[c].append({"direction": p["direction"], "tokens": toks[:6],
                                           "vi": (p.get("vi") or "")[:160], "mvn": (p.get("mvn") or "")[:160]})
            if c in ("english", "rpa"):
                for tkn in toks:
                    samples[c].append((tkn, (p.get("mvn") or "")[:140], (p.get("vi") or "")[:140], tag))
        fa.rpa_kinds.update(sigs)
    out = fa.to_json()
    out["_fa"] = fa
    out["seconds"] = round(time.time() - t0, 1)
    print(f"[{out['seconds']:7.1f}s] {tag}: rows={fa.rows} leaked_rows={fa.leak_rows} "
          f"primary={dict(fa.primary)} | rpa={fa.lex_rows['rpa']} en={fa.lex_rows['english']} "
          f"copy={fa.lex_rows['unattested_copy']}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(OUT_DEFAULT))
    ap.add_argument("--limit", type=int, default=0, help="max rows per file (0 = all)")
    ap.add_argument("--skip-zip", action="store_true")
    ap.add_argument("--max-examples", type=int, default=6)
    ap.add_argument("--samples", type=int, default=60, help="random english/rpa token samples to dump")
    ap.add_argument("--cache", default=None, help="AuthIndex cache path")
    a = ap.parse_args()

    t0 = time.time()
    snap = H.write_protected_snapshot()
    print(f"protected snapshot: {snap}", flush=True)
    protected = H.load_protected_strings()
    guard = H.LeakGuard(protected)
    auth = H.AuthIndex.load_or_build(a.cache)
    print(f"LeakGuard: {len(guard.keys)} protected keys; AuthIndex: {auth.n_lines} authentic lines "
          f"({time.time() - t0:.1f}s)", flush=True)

    rng = random.Random(25)
    samples = defaultdict(list)
    lex_cache: dict = {}
    global_prot: Counter = Counter()
    global_leaked: set = set()
    span_df: Counter = Counter()
    files = {}
    for tag, path, member in training_sources(a.skip_zip):
        files[tag] = audit_file(tag, path, member, guard, auth, a.limit, a.max_examples, lex_cache, samples,
                                global_prot, global_leaked, span_df)
    spec_tot = Counter()
    for f in files.values():
        fa = f.pop("_fa")
        f["leak"]["primary_split_by_span_frequency"] = fa.split_specific(span_df)
        spec_tot.update(f["leak"]["primary_split_by_span_frequency"]["specific"])

    det_samples = {}
    for c in ("english", "rpa"):
        uniq = {}
        for tkn, mvn, vi, tag in samples[c]:
            uniq.setdefault(tkn.casefold(), (tkn, mvn, vi, tag))
        pool = list(uniq.values())
        rng.shuffle(pool)
        det_samples[c] = {"unique_tokens": len(pool),
                          "random_sample": [{"token": t, "signature": H.rpa_signature(t, auth) if c == "rpa" else "",
                                             "mvn": m, "vi": v, "file": f} for t, m, v, f in pool[:a.samples]]}

    must_allow = ["công an xã", "cán bộ", "căn cước công dân", "trạm y tế", "vắc xin", "mạng xã hội", "tài khoản",
                  "triệu", "tỉnh", "huyện", "xã", "chiến sĩ", "đại biểu", "tạm trú", "tạm vắng", "mật khẩu",
                  "thuốc phiện", "xà phòng", "súng kíp"]
    must_flag = ["biên giới", "ma túy", "xe máy", "lừa đảo", "tai nạn", "cảnh báo", "trụ sở", "miễn phí",
                 "tuyên truyền", "vận chuyển", "đối tượng"]
    loan_check = {}
    for g in must_allow + must_flag:
        st = auth.loan_stats(g)
        loan_check[g] = {"expected": "allow" if g in must_allow else "flag", "allowed": H.allowed_loan(g, auth),
                         "auth_hits": auth.auth_hits(g), "vi_pairs": st["vi_pairs"],
                         "copy_rate": round(st["copy_rate"], 3), "native": st["native"]}

    totals = {"rows": 0, "leaked_rows": 0, "by_primary": Counter(), "lex": Counter(), "lex_v2m": Counter()}
    for f in files.values():
        totals["rows"] += f["rows"]
        totals["leaked_rows"] += f["leak"]["rows_leaked"]
        totals["by_primary"].update(f["leak"]["rows_by_primary_reason"])
        totals["lex"].update(f["lexical"]["rows_with"])
        totals["lex_v2m"].update(f["lexical"]["vi_to_mvn_target_rows_with"])
    report = {
        "generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "seconds": round(time.time() - t0, 1),
        "protected": {"count": len(guard.keys), "per_source": snap["per_source"],
                      "snapshot": str(H.PROTECTED_SNAPSHOT)},
        "leak_rules": {"exact": "normalised key equality",
                       "containment": f"protected (>= {H.MIN_CONTAIN_WORDS} words) is a word span of the text, or "
                                      f"the text (>= {H.MIN_CONTAIN_WORDS} words) is a word span of a protected string",
                       "jaccard": f"word-set Jaccard >= {H.JACCARD_THRESH}, both >= 6 words",
                       "edit": f"both < 6 words, normalised char Levenshtein <= {H.EDIT_THRESH}",
                       "ngram": "shared word 6-gram (5-gram if the protected string has 6-9 words)",
                       "row_primary_order": list(H.LeakGuard.KINDS)},
        "auth_index": auth.sources,
        "global": {"rows": totals["rows"], "leaked_rows": totals["leaked_rows"],
                   "leaked_rows_by_primary_reason": dict(totals["by_primary"]),
                   "unique_leaked_texts": len(global_leaked),
                   "unique_protected_strings_hit": len(global_prot),
                   "leaked_rows_by_primary_reason_specific_span": dict(spec_tot),
                   "common_span_rule": f"span shared by >= {COMMON_SPAN_DF} distinct leaked texts across all sources",
                   "top_common_spans": [(s, n) for s, n in span_df.most_common(40) if n >= COMMON_SPAN_DF],
                   "top_protected_by_unique_leaked_texts": global_prot.most_common(40),
                   "lexical_rows_with": dict(totals["lex"]),
                   "lexical_vi_to_mvn_target_rows_with": dict(totals["lex_v2m"])},
        "loan_rule_check": loan_check,
        "detector_samples": det_samples,
        "files": files,
    }
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out} in {time.time() - t0:.1f}s", flush=True)
    print(json.dumps(report["global"], ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()
