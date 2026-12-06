#!/usr/bin/env python3
"""
INDEPENDENT ADVERSARIAL AUDIT SCRIPT (ROUND 2) for Lời Bản V28 Master dataset.
Read-only verification over:
  - data_v28_master/train_v28_master.jsonl
  - data_v28_master/dev_v28_master.jsonl
  - data_v28_master/manifest_v28_master.json
  - g4_v25/rpa_mvn_phonetic.py
  - g4_v25/train_v25_colab.py
  - colab_v26_release/loi_ban_v28_master_colab.zip

NEVER modifies any training data or generator scripts.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import py_compile
import random
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PKG / "g4_v23"))

import hygiene_v25 as H  # noqa: E402
import hygiene_v23 as hyg  # noqa: E402
import build_v26_final_data as B26  # noqa: E402
import rpa_mvn_phonetic as RPA  # noqa: E402

DATA_DIR = PKG / "data_v28_master"
TRAIN_P = DATA_DIR / "train_v28_master.jsonl"
DEV_P = DATA_DIR / "dev_v28_master.jsonl"
MAN_P = DATA_DIR / "manifest_v28_master.json"
ZIP_P = PKG / "colab_v26_release" / "loi_ban_v28_master_colab.zip"

EXPLICIT_RPA_RE = re.compile(
    r"\b(koj|kuv|peb|lawv|tsis|lub|mus|xyoo|nyob|ntxuav|hlawv|yooj|yim|txias|"
    r"qhov|rooj|raws|plab|nplaum|niam|lawm|thaum|ntawm|tseem|neeg|tuag|muag|"
    r"txhoz|nkag|ntsiv|ntxiv|qab|vaj|zais|ntshav|tshiêz|tshuôv|phem|nkuôj|ntsuôb)\b",
    re.I,
)
BSL_TQ_RE = re.compile(r"\b(thiaz|nhiax|ubpx|đaiv|nhaz|sez|mul|cxiêz)\b", re.I)
CYRILLIC_RE = re.compile(r"[\u0400-\u04ff]")
OTHER_FOREIGN_SCRIPT_RE = re.compile(r"[\u0600-\u06ff\u0900-\u097f\uac00-\ud7af\u3040-\u30ff]")
MVN_206_SYL_RE = re.compile(
    r"^(?:hmn|hnh|mfl|nkh|nkr|nth|bl|ch|cx|đh|đr|fl|gr|hl|hm|hn|kh|kr|mn|mf|nd|ng|nh|nj|nq|nr|nt|nx|ny|nz|ph|pl|sh|th|tr|ts|tx|"
    r"b|c|đ|f|g|h|j|k|l|m|n|p|q|r|s|t|v|x|w|z|y)?"
    r"(?:uênh|iêng|oang|oai|ang|ăng|eng|ênh|inh|ông|ưng|ai|ao|âu|ei|eo|êi|êu|iê|oa|ôi|ơư|ui|uê|uô|a|â|e|ê|i|o|ô|ơ|u|ư)"
    r"[klrsvxz]?$"
)


def nwords(s: str) -> int:
    return len(H.norm_key(s).split())


def fine_bucket(n: int) -> str:
    if n <= 2:
        return "1-2"
    if n <= 4:
        return "3-4"
    if n <= 12:
        return "5-12"
    if n <= 30:
        return "13-30"
    return ">=31"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def main():
    t0 = time.time()
    print("=" * 94)
    print("INDEPENDENT ADVERSARIAL AUDIT (ROUND 2): LỜI BẢN V28 MASTER DATASET")
    print("=" * 94)

    # ------------------------------------------------------------------
    # [0] LOAD INFRASTRUCTURE INDEPENDENTLY
    # ------------------------------------------------------------------
    print("\n[0] Loading protected strings, AuthIndex, tokenizer, train & dev...")
    prot_live = H.load_protected_strings()
    snap_p = PKG / "data_v25_hy_mt3" / "protected_strings_v25.json"
    prot_snap = json.loads(snap_p.read_text(encoding="utf-8"))["keys"] if snap_p.exists() else []
    eval_groups = H.collect_protected_sources(ROOT)
    prot_direct = set()
    for vals in eval_groups.values():
        prot_direct.update(H.norm_key(s) for s in vals)
    prot_direct.discard("")
    prot_union = sorted(set(prot_live) | set(prot_snap) | prot_direct)
    guard = H.LeakGuard(prot_union)
    print(f"  protected_live={len(prot_live)} | snapshot={len(prot_snap)} | direct_eval={len(prot_direct)} | union={len(guard.keys)}")

    auth = H.AuthIndex.load_or_build()
    agents_forms = {t for _, rep in hyg.RPA_FIXUPS for t in H.norm_key(rep).split()}
    tok, tok_src = B26.load_tokenizer()
    print(f"  auth_lines={auth.n_lines} | auth_vocab={len(auth.uni)} | tok={tok_src}")

    train_rows = load_jsonl(TRAIN_P)
    dev_rows = load_jsonl(DEV_P)
    manifest = json.loads(MAN_P.read_text(encoding="utf-8"))
    print(f"  train_rows={len(train_rows):,} | dev_rows={len(dev_rows):,}")

    # ------------------------------------------------------------------
    # [1] ZERO TEST LEAKAGE (TRAIN + DEV + ADVERSARIAL RPA BACK-CONVERSION)
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[1] ZERO TEST LEAKAGE AUDIT (TRAIN, DEV, AND ADVERSARIAL RPA BACK-CONVERSION)")
    print("=" * 94)

    leak_train = Counter()
    leak_train_samples = defaultdict(list)
    leak_dev = Counter()
    leak_dev_samples = defaultdict(list)
    rpa_back_leak = Counter()
    rpa_back_leak_samples = defaultdict(list)

    all_train_texts: list[str] = []
    all_rpa_back_texts: list[str] = []
    all_dev_texts: list[str] = []

    parsed_dev = []
    for i, r in enumerate(dev_rows):
        p = H.parse_training_row(r)
        assert p is not None, f"Unparseable dev row {i}"
        parsed_dev.append((r, p))
        texts = [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2])]
        all_dev_texts.extend(texts)
        for t in texts:
            if not t:
                continue
            for kind, pkey, span in guard.check_all(t, first_only=False):
                leak_dev[kind] += 1
                if len(leak_dev_samples[kind]) < 5:
                    leak_dev_samples[kind].append({"row": i, "shard": r.get("src_shard"), "text": t[:120], "prot": pkey[:120]})

    parsed_train = []
    for i, r in enumerate(train_rows):
        p = H.parse_training_row(r)
        assert p is not None, f"Unparseable train row {i}"
        parsed_train.append((r, p))
        sh = r.get("src_shard", "")
        texts = [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2])]
        all_train_texts.extend(texts)
        for t in texts:
            if not t:
                continue
            for kind, pkey, span in guard.check_all(t, first_only=False):
                leak_train[kind] += 1
                if len(leak_train_samples[kind]) < 6:
                    leak_train_samples[kind].append({"row": i, "shard": sh, "text": t[:120], "prot": pkey[:120]})
        if sh == "s8d_rpa_input_m2v_only":
            rpa_src, vi_tgt = p["mvn"], p["vi"]
            back_ctx = RPA.rpa_to_mvn_text(rpa_src, vi_context=vi_tgt)
            back_raw = RPA.rpa_to_mvn_text(rpa_src, vi_context=None)
            all_rpa_back_texts.extend([back_ctx, back_raw])
            for tag_b, bt in (("back_with_ctx", back_ctx), ("back_no_ctx", back_raw)):
                for kind, pkey, span in guard.check_all(bt, first_only=False):
                    rpa_back_leak[f"{tag_b}:{kind}"] += 1
                    if len(rpa_back_leak_samples[kind]) < 6:
                        rpa_back_leak_samples[kind].append({"row": i, "rpa": rpa_src[:110], "back": bt[:110], "prot": pkey[:110]})

    mj_train, mj_t_txt, mj_t_prot = B26.max_jaccard(all_train_texts, guard.keys, floor=0.5)
    mj_rpa, mj_r_txt, mj_r_prot = B26.max_jaccard(all_rpa_back_texts, guard.keys, floor=0.5)
    mj_dev, mj_d_txt, mj_d_prot = B26.max_jaccard(all_dev_texts, guard.keys, floor=0.5)

    print(f"  train LeakGuard hits : {dict(leak_train)}")
    if leak_train:
        print(f"    samples: {dict(leak_train_samples)}")
    print(f"  dev LeakGuard hits   : {dict(leak_dev)}")
    print(f"  RPA back-conv leaks  : {dict(rpa_back_leak)}")
    if rpa_back_leak:
        print(f"    samples: {dict(rpa_back_leak_samples)}")
    print(f"  max Jaccard (train)  : {mj_train:.4f} | text={mj_t_txt!r} | prot={mj_t_prot!r}")
    print(f"  max Jaccard (rpa->m) : {mj_rpa:.4f} | text={mj_r_txt!r} | prot={mj_r_prot!r}")
    print(f"  max Jaccard (dev)    : {mj_dev:.4f} | text={mj_d_txt!r} | prot={mj_d_prot!r}")

    # ------------------------------------------------------------------
    # [2] ZERO CONTAMINATION ON ALL vi_to_mvn TARGETS (+ M->V, RESCUE, S8)
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[2] ZERO CONTAMINATION AUDIT (V->M, M->V, FORMAT, TOKENS, UNATTESTED VOCAB, LOAN SOUP)")
    print("=" * 94)

    contam = Counter()
    contam_samples = defaultdict(list)
    rpa_shaped_with_agents = Counter()

    full_strs = [r["prompt"] + r["completion"] for r in train_rows]
    tok_lens = B26.count_tokens(tok, full_strs)
    max_tok = max(tok_lens) if tok_lens else 0
    too_long = sum(1 for x in tok_lens if x > 1024)

    s8_target_shards = {"s8a_ultrashort_1_4w", "s8b_field_police_law_health", "s8c_long_propaganda"}
    s8_unattested = Counter()
    s8_low_tf_10 = Counter()
    s8_word_examples = {}
    loan_soup_counts = Counter()
    loan_soup_hits = defaultdict(list)

    for idx, ((r, p), tlen) in enumerate(zip(parsed_train, tok_lens)):
        sh = r.get("src_shard", "")
        d = r.get("direction", "")
        prompt = r.get("prompt", "")
        comp = r.get("completion", "")
        vi, mvn = p["vi"], p["mvn"]

        if not prompt.startswith(hyg.HY18_BOS + hyg.SYS_PROMPT + hyg.HY18_SYS_END):
            contam["bad_prompt_prefix"] += 1
        if not prompt.endswith(hyg.HY18_AST):
            contam["bad_prompt_suffix"] += 1
        if not comp.endswith(hyg.HY18_EOS) or comp.count(hyg.HY18_EOS) != 1:
            contam["bad_eos"] += 1
        if d != p["direction"]:
            contam["direction_prompt_mismatch"] += 1
        if sh == "s8d_rpa_input_m2v_only" and (d != "mvn_to_vi" or hyg.INST_V2M in prompt):
            contam["rpa_shard_in_v2m"] += 1

        all_t = [vi, mvn] + [x for h in p["history"] for x in (h[1], h[2])]
        if any(H.has_cjk_thai(t) for t in all_t):
            contam["cjk_thai"] += 1
        if any(CYRILLIC_RE.search(t) for t in all_t):
            contam["cyrillic"] += 1
        if any(OTHER_FOREIGN_SCRIPT_RE.search(t) for t in all_t):
            contam["other_foreign_script"] += 1
        if not hyg.digits_match(vi, mvn):
            contam["digit_mismatch"] += 1

        if d == "vi_to_mvn":
            rp_all = H.rpa_shaped_tokens(mvn, auth, vi)
            rp_strict = [t for t in rp_all if t not in agents_forms]
            if rp_strict:
                contam["v2m_rpa_shaped_strict"] += 1
                if len(contam_samples["v2m_rpa_shaped_strict"]) < 5:
                    contam_samples["v2m_rpa_shaped_strict"].append((sh, rp_strict, mvn[:90]))
            for tok_r in rp_all:
                if tok_r in agents_forms:
                    rpa_shaped_with_agents[tok_r] += 1
            if H.banned_rpa_table_hit(mvn) or hyg.clean_mvn_rpa(mvn) != mvn:
                contam["v2m_hard_forbidden"] += 1
            if EXPLICIT_RPA_RE.search(mvn):
                contam["v2m_explicit_rpa"] += 1
                if len(contam_samples["v2m_explicit_rpa"]) < 5:
                    contam_samples["v2m_explicit_rpa"].append((sh, EXPLICIT_RPA_RE.findall(mvn), mvn[:90]))
            if re.search(r"(?<!tav\s)\bsim\b", mvn, re.I) and sh in s8_target_shards:
                contam["s8_v2m_rpa_sim"] += 1
                if len(contam_samples["s8_v2m_rpa_sim"]) < 5:
                    contam_samples["s8_v2m_rpa_sim"].append((sh, vi[:70], mvn[:80]))
            if BSL_TQ_RE.search(mvn):
                contam["v2m_bsl_tq"] += 1
            wa = B26.check_web_attestation_poison(vi, mvn, emit_v2m=True)
            if wa:
                contam["v2m_web_poison"] += 1
                if len(contam_samples["v2m_web_poison"]) < 5:
                    contam_samples["v2m_web_poison"].append((sh, wa, mvn[:80]))
            if hyg.is_semantically_poisoned(vi, mvn):
                contam["v2m_semantic_poison"] += 1
            if H.english_tokens(mvn, auth, vi):
                contam["v2m_english"] += 1
            if B26.stripped_mvn(vi, mvn, auth):
                contam["v2m_stripped_mvn"] += 1
            if not B26.has_diacritics(mvn) and nwords(mvn) >= 3:
                contam["v2m_ascii_only_ge3w"] += 1

            # Rescued specific P0-5 regression checks
            if sh.endswith("__rescued"):
                if re.search(r"\bub\b", mvn, re.I):
                    contam["rescued_v2m_ub"] += 1
                    if len(contam_samples["rescued_v2m_ub"]) < 5:
                        contam_samples["rescued_v2m_ub"].append((sh, vi[:70], mvn[:80]))
                if re.search(r"\b(?:ngày\s+\d+|tháng\s+\d+)\b", mvn, re.I):
                    contam["rescued_v2m_raw_vi_date"] += 1
                    if len(contam_samples["rescued_v2m_raw_vi_date"]) < 5:
                        contam_samples["rescued_v2m_raw_vi_date"].append((sh, vi[:70], mvn[:80]))
                if re.search(r"\s+[A-ZĐ]$", mvn):
                    contam["rescued_v2m_trunc_1let"] += 1
                    if len(contam_samples["rescued_v2m_trunc_1let"]) < 5:
                        contam_samples["rescued_v2m_trunc_1let"].append((sh, mvn[-60:]))
                if re.search(r"[A-Za-zÀ-ỹ]+…$", vi) or re.search(r"[A-Za-zÀ-ỹ]+…$", mvn):
                    contam["rescued_v2m_midword_ellipsis"] += 1
                    if len(contam_samples["rescued_v2m_midword_ellipsis"]) < 5:
                        contam_samples["rescued_v2m_midword_ellipsis"].append((sh, vi[-50:], mvn[-50:]))

            # S8 unattested vocabulary audit
            if sh in s8_target_shards:
                vi_toks = {t for _, t, _ in H._tokens_with_case(vi)}
                for raw, t, _ in H._tokens_with_case(mvn):
                    if not t.isalpha() or H._is_acronym(raw) or H.has_vi_tone(t) or t in vi_toks:
                        continue
                    tf = auth.auth_tf(t)
                    if tf < 3:
                        s8_unattested[t] += 1
                        s8_word_examples.setdefault(t, (sh, vi[:70], mvn[:70]))
                    elif tf < 10:
                        s8_low_tf_10[t] += 1
                        s8_word_examples.setdefault(t, (sh, vi[:70], mvn[:70]))

            # Loanword soup check (excluding digits and acronyms from denominator!)
            if sh.endswith("__rescued") or sh in s8_target_shards:
                vt = {t for _, t, _ in H._tokens_with_case(vi)}
                mt = H._tokens_with_case(mvn)
                non_num = [(raw, t) for raw, t, _ in mt if t.isalpha() and not H._is_acronym(raw)]
                if non_num:
                    verb_vi = [t for raw, t in non_num if t in vt and (H.has_vi_tone(t) or auth.is_vietnamese(t))]
                    rat_vi = len(verb_vi) / len(non_num)
                    if rat_vi > 0.45:
                        loan_soup_counts[f"{sh}:vi_gt45"] += 1
                        if len(loan_soup_hits[f"{sh}:vi_gt45"]) < 6:
                            loan_soup_hits[f"{sh}:vi_gt45"].append((round(rat_vi, 2), vi[:85], mvn[:85]))
        else:
            if sh != "s8d_rpa_input_m2v_only":
                wa = B26.check_web_attestation_poison(vi, mvn, emit_v2m=False)
                if wa:
                    contam["m2v_non_rpa_web_poison"] += 1
                if hyg.is_semantically_poisoned(vi, mvn):
                    contam["m2v_non_rpa_semantic_poison"] += 1
                if sh.endswith("__rescued") and re.search(r"\s+[A-ZĐ]$", mvn):
                    contam["rescued_m2v_trunc_1let"] += 1
                    if len(contam_samples["rescued_m2v_trunc_1let"]) < 5:
                        contam_samples["rescued_m2v_trunc_1let"].append((sh, mvn[-60:]))
                if sh.endswith("__rescued") and (re.search(r"[A-Za-zÀ-ỹ]+…$", vi) or re.search(r"[A-Za-zÀ-ỹ]+…$", mvn)):
                    contam["rescued_m2v_midword_ellipsis"] += 1
                    if len(contam_samples["rescued_m2v_midword_ellipsis"]) < 5:
                        contam_samples["rescued_m2v_midword_ellipsis"].append((sh, vi[-50:], mvn[-50:]))
            else:
                if B26._WA_MVN_IN_VI_RE.search(vi):
                    contam["s8d_mvn_in_vi"] += 1
                if B26._WA_INLINE_TYPO_RE.search(vi) or B26._WA_INLINE_TYPO_RE.search(mvn):
                    contam["s8d_inline_typo"] += 1
                if B26._WA_REP_WORD_RE.search(vi) or B26._WA_REP_WORD_RE.search(mvn):
                    contam["s8d_rep_word_3x"] += 1
                if B26._WA_TATOEBA_NAMES_RE.search(vi) or B26._WA_TATOEBA_NAMES_RE.search(mvn):
                    contam["s8d_tatoeba"] += 1

    print(f"  max_tokens={max_tok} | too_long(>1024)={too_long}")
    print(f"  contamination counters: {dict(contam)}")
    for k, v in contam_samples.items():
        print(f"    sample[{k}]: {v[:4]}")
    if rpa_shaped_with_agents:
        print(f"  rpa_shaped tokens bypassed via agents_forms on V->M: {rpa_shaped_with_agents.most_common(10)}")
    print(f"  S8 unattested MVN words (auth_tf < 3): {dict(s8_unattested)}")
    for w in s8_unattested:
        print(f"    unatt '{w}': {s8_word_examples.get(w)}")
    print(f"  S8 low-tf MVN words (3 <= auth_tf < 10): {dict(s8_low_tf_10)}")
    for w in s8_low_tf_10:
        print(f"    low_tf '{w}' (tf={auth.auth_tf(w)}): {s8_word_examples.get(w)}")
    print(f"  Loanword soup (>45% non-num alpha VI) counts: {dict(loan_soup_counts)}")
    for k, samps in loan_soup_hits.items():
        print(f"    soup[{k}]:")
        for s in samps[:4]:
            print(f"      {s}")

    # ------------------------------------------------------------------
    # [3] DEV-TRAIN STRICT DISJOINTNESS (FULL dev[vi,mvn+hist] + RPA->MVN)
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[3] DEV-TRAIN STRICT DISJOINTNESS (dev[vi,mvn] + dev[history] + RPA->MVN)")
    print("=" * 94)

    dev_nohist = {}
    dev_full = {}
    dev_all_strs = []
    for i, (r, p) in enumerate(parsed_dev):
        dev_nohist[i] = [p["vi"], p["mvn"]]
        ts = [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2]) if x]
        dev_full[i] = ts
        dev_all_strs.extend(ts)
    oi_nohist = B26.OverlapIndex(dev_nohist)
    oi_full = B26.OverlapIndex(dev_full)
    dev_guard = H.LeakGuard(dev_all_strs)

    dt_ov = Counter()
    rpa_dt_ov = Counter()
    dt_samps = []
    for r, p in parsed_train:
        sh = r["src_shard"]
        ts = [p["vi"], p["mvn"]] + [x for h in p["history"] for x in (h[1], h[2]) if x]
        for t in ts:
            if oi_nohist.match(t):
                dt_ov["dev_vi_mvn_oi"] += 1
                break
        for t in ts:
            if oi_full.match(t):
                dt_ov["dev_full_oi"] += 1
                if len(dt_samps) < 5:
                    dt_samps.append((sh, t[:90]))
                break
            ks = {k for k, _, _ in dev_guard.check_all(t, first_only=False)}
            if ks & {"exact", "containment", "ngram"}:
                dt_ov["dev_full_guard"] += 1
                if len(dt_samps) < 5:
                    dt_samps.append((sh, t[:90]))
                break
        if sh == "s8d_rpa_input_m2v_only":
            for bt in (RPA.rpa_to_mvn_text(p["mvn"], vi_context=p["vi"]), RPA.rpa_to_mvn_text(p["mvn"])):
                if oi_full.match(bt):
                    rpa_dt_ov["rpa_back_dev_full_oi"] += 1
                    break
                ks = {k for k, _, _ in dev_guard.check_all(bt, first_only=False)}
                if ks & {"exact", "containment", "ngram"}:
                    rpa_dt_ov["rpa_back_dev_full_guard"] += 1
                    break

    print(f"  dev-train overlap (raw)      : {dict(dt_ov)}")
    if dt_samps:
        print(f"    samples: {dt_samps}")
    print(f"  dev-train overlap (RPA->MVN) : {dict(rpa_dt_ov)}")

    # ------------------------------------------------------------------
    # [4] COVERAGE, BALANCE, DIVERSITY, ROUND-1 REGRESSION & NEW t11..t17 CHECKS
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[4] COVERAGE, BALANCE, S7/S8 DIVERSITY & ROUND-1 BUG REGRESSION AUDIT")
    print("=" * 94)

    dir_ctr = Counter()
    shard_ctr = Counter()
    src_hist = Counter()
    comp_hist = Counter()
    rpa_hist = Counter()
    cross_shard_pairs = defaultdict(set)
    s8_vi_to_mvn = defaultdict(set)
    s8_mvn_to_vi = defaultdict(set)

    topic_res = {
        "tiết_canh_lợn_ốm": re.compile(r"tiết\s*canh|lợn\s*(?:bị\s*)?(?:ốm|bệnh|chết|dịch)|gia\s*súc\s*(?:ốm|chết|bệnh)|dịch\s*tả", re.I),
        "trộm_trâu_bò_cắp": re.compile(r"trộm|ăn\s*cắp|kẻ\s*gian|mất\s*(?:cắp|trâu|bò|xe)|tuần\s*tra", re.I),
        "bạo_lực_gia_đình": re.compile(r"bạo\s*lực\s*gia\s*đình|đánh\s*(?:đập\s*)?vợ|đánh\s*mắng|đánh\s*nhau|hòa\s*giải|mâu\s*thuẫn|tranh\s*chấp", re.I),
        "tiêu_chảy": re.compile(r"tiêu\s*chảy|đi\s*ngoài|trơưk\s*plaz|thox\s*plaz|raws\s*plab", re.I),
        "súng_vũ_khí_pháo_nổ": re.compile(r"súng|vũ\s*khí|pháo\s*nổ|thuốc\s*nổ|vật\s*liệu\s*nổ|bom|mìn|kích\s*điện", re.I),
        "VNeID_CCCD_tạm_trú": re.compile(r"vneid|cccd|căn\s*cước|tạm\s*trú|tạm\s*vắng|khai\s*sinh|hộ\s*khẩu", re.I),
        "tảo_hôn": re.compile(r"tảo\s*hôn|cận\s*huyết|lấy\s*(?:vợ|chồng)\s*sớm|kết\s*hôn\s*sớm", re.I),
        "lừa_đảo_OTP": re.compile(r"lừa\s*đảo|\botp\b|mật\s*khẩu|giả\s*danh|mua\s*bán\s*người|nziêk\s*đas", re.I),
        "thuốc_phiện_ma_túy": re.compile(r"ma\s*túy|ma\s*tuý|thuốc\s*phiện|cai\s*nghiện|zax\s*zênhz", re.I),
        "rượu_bia_PCCC_mưa_lũ": re.compile(r"rượu\s*bia|mũ\s*bảo\s*hiểm|cháy\s*(?:rừng|nhà)|đốt\s*nương|mưa\s*lũ|sạt\s*lở|lũ\s*quét|lũ\s*ống|pccc", re.I),
        "t11_vnd_currency": re.compile(r"việt\s*nam\s*đồng|\bvnđ\b", re.I),
        "t12_hướng_đó_kia_thẳng": re.compile(r"hướng\s*(?:này|đó|kia)|đi\s*thẳng|quay\s*lại", re.I),
        "t13_kẹt_lạc_núi": re.compile(r"(?:mắc\s*)?kẹt\s*(?:trên\s*núi|bên\s*kia)|lạc\s*(?:trong\s*rừng|trên\s*núi|rừng)", re.I),
        "t14_thuốc_nổ": re.compile(r"thuốc\s*nổ|vật\s*liệu\s*nổ|súng\s*tự\s*chế", re.I),
        "t15_heo_vịt_ẩm_thực": re.compile(r"con\s*heo|thịt\s*trâu\s*gác\s*bếp|mèn\s*mén|rượu\s*ngô|bắp\s*ngô|tưới\s*(?:cây|rau)", re.I),
        "t16_bằng_lái_đi_học": re.compile(r"bằng\s*lái|nồng\s*độ\s*cồn|cần\s*phải\s*đi\s*học|bỏ\s*học\s*sớm", re.I),
        "t17_cháy_nhà_tên_xóm": re.compile(r"cháy\s*nhà|ăn\s*trộm|ăn\s*cắp|giàng\s*a\s*mua|lũng\s*cú|pác\s*bó", re.I),
    }
    topic_uniq_pairs = defaultdict(set)
    topic_rows = Counter()

    for r, p in parsed_train:
        sh, d = r["src_shard"], r["direction"]
        vi, mvn = p["vi"], p["mvn"]
        src_s = vi if d == "vi_to_mvn" else mvn
        tgt_s = mvn if d == "vi_to_mvn" else vi
        dir_ctr[d] += 1
        shard_ctr[sh] += 1
        src_hist[fine_bucket(nwords(src_s))] += 1
        comp_hist[fine_bucket(nwords(tgt_s))] += 1
        if sh == "s8d_rpa_input_m2v_only":
            rpa_hist[fine_bucket(nwords(src_s))] += 1
        kv, km = H.norm_key(vi), H.norm_key(mvn)
        cross_shard_pairs[(d, kv, km)].add(sh)
        if sh in ("s8a_ultrashort_1_4w", "s8b_field_police_law_health"):
            s8_vi_to_mvn[kv].add(km)
            s8_mvn_to_vi[km].add(kv)
        combo = vi + " || " + mvn
        for tname, rx in topic_res.items():
            if rx.search(combo):
                topic_rows[tname] += 1
                topic_uniq_pairs[tname].add((kv, km))

    n_tot = len(train_rows)
    v2m_share = dir_ctr["vi_to_mvn"] / n_tot
    c_1_2 = comp_hist["1-2"] / n_tot
    c_1_4 = (comp_hist["1-2"] + comp_hist["3-4"]) / n_tot
    c_31p = comp_hist[">=31"] / n_tot
    s7_total = sum(v for k, v in shard_ctr.items() if k.startswith("s7_"))
    s7_ages = shard_ctr["s7_v26_cure_spelled_ages"]

    print(f"  Total train rows: {n_tot:,}")
    print(f"  Direction       : V->M={dir_ctr['vi_to_mvn']:,} ({v2m_share:.2%}) | M->V={dir_ctr['mvn_to_vi']:,} ({1-v2m_share:.2%})")
    print(f"  Comp length     : {dict(comp_hist)} | 1-2w={c_1_2:.2%}, 1-4w={c_1_4:.2%}, 31+w={c_31p:.2%}")
    print(f"  RPA M->V shard  : {shard_ctr['s8d_rpa_input_m2v_only']:,} rows | buckets={dict(rpa_hist)}")
    print(f"  s8c_long_prop   : {shard_ctr['s8c_long_propaganda']:,} rows")
    print(f"  S7 balance      : spelled_ages={s7_ages:,} / S7_total={s7_total:,} ({s7_ages/max(1,s7_total):.2%})")
    print("\n  Domain coverage (unique (vi,mvn) pairs | total rows):")
    for tname in topic_res:
        print(f"    {tname:24s}: {len(topic_uniq_pairs[tname]):6,d} uniq | {topic_rows[tname]:7,d} rows")

    cross_s8 = Counter()
    for (d, kv, km), shs in cross_shard_pairs.items():
        if len(shs) > 1 and any(s.startswith("s8") for s in shs):
            cross_s8[tuple(sorted(shs))] += 1
    print(f"\n  Cross-shard collisions involving S8: {dict(cross_s8)}")
    multi_v2m = [(k, sorted(v)) for k, v in s8_vi_to_mvn.items() if len(v) > 1]
    multi_m2v = [(k, sorted(v)) for k, v in s8_mvn_to_vi.items() if len(v) > 1]
    print(f"  S8a+S8b 1-to-many conflicts: VI->multi MVN={len(multi_v2m)} | MVN->multi VI={len(multi_m2v)}")
    for k, v in multi_v2m[:8]:
        print(f"    VI->MVN: {k!r} -> {v}")
    for k, v in multi_m2v[:8]:
        print(f"    MVN->VI: {k!r} -> {v}")

    # s8c diversity & agency-topic coherence check
    s8c_v2m = [p for r, p in parsed_train if r["src_shard"] == "s8c_long_propaganda" and r["direction"] == "vi_to_mvn"]
    s8c_sents = Counter()
    agency_mismatch = 0
    for p in s8c_v2m:
        for s in re.split(r"(?<=[.!?])\s+", p["vi"]):
            if s.strip():
                s8c_sents[s.strip()] += 1
        if "Trạm y tế" in p["vi"][:60] and any(k in p["vi"] for k in ("trộm", "OTP", "Zalo", "súng kíp", "tảo hôn", "biên giới", "tạm trú", "ma túy", "rượu bia", "bạo lực")):
            agency_mismatch += 1
        if "Đồn biên phòng" in p["vi"][:60] and any(k in p["vi"] for k in ("mang thai", "tiêu chảy", "vắc xin")):
            agency_mismatch += 1
    print(f"\n  s8c diversity   : {len(s8c_v2m)} V->M docs | {len(s8c_sents)} unique VI sentences | max_sent_rep={s8c_sents.most_common(1)[0][1] if s8c_sents else 0} | agency_mismatch={agency_mismatch}")

    # Round-1 lexical bug regressions + Round-2 NEW suspect patterns!
    print("\n  Round-1 Regression & Round-2 New Suspect Lexical Checks:")
    r2_checks = {
        "R1_s8a_ntek_as_muoi": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and re.search(r"\bmuối\b", p["vi"], re.I) and re.search(r"\bntêk\b", p["mvn"], re.I),
        "R1_s8_khouv_as_khoa": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bkhóa\b", p["vi"], re.I) and re.search(r"\bkhơưv\b", p["mvn"], re.I),
        "R1_s8_phongv_as_sung": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bphôngv\b", p["mvn"], re.I),
        "R1_s8_qir_as_garo_or_khoa": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bqir\b", p["mvn"], re.I),
        "R1_s8_touv_nyar": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\btơưv\s+nyar\b", p["mvn"], re.I),
        "R1_s8_moz_cou": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bmoz\s+cơư\b", p["mvn"], re.I),
        "R1_s8_oz_nenhx": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\boz\s+nênhx\b", p["mvn"], re.I),
        "R1_s8_hloz": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bhloz\b", p["mvn"], re.I),
        "R1_s8_douk_as_nho": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\bđơưk\b", p["mvn"], re.I) and re.search(r"nhổ|thuốc\s*phiện", p["vi"], re.I),
        "R1_s8_tuo_as_cua_bom": lambda r, p: r["src_shard"].startswith("s8") and re.search(r"\btuô\b", p["mvn"], re.I) and re.search(r"\bbom\b", p["vi"], re.I),
        "R1_s8a_chua_no_tau": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and re.search(r"^chưa\b", p["vi"], re.I) and not re.search(r"\btâu\b", p["mvn"], re.I),
        "R1_s8a_deiv_bare_dong": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and re.search(r"^\d+\s+đồng$", p["vi"], re.I),
        "R1_s8a_dung_di_no_muk": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and p["vi"].lower() == "đừng đi" and "muk" not in p["mvn"].lower(),
        "R1_s8a_ngoai_rung_haur": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and p["vi"].lower() == "ngoài rừng" and "hâur" in p["mvn"].lower(),
        "R1_rescued_s3e_rows": lambda r, p: r["src_shard"] == "s3e_tech_numbers_weekdays__rescued",
        # NEW ROUND-2 SUSPECTS IN t11..t17 & s8c:
        "R2_hluor_touk_as_thuoc_no": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"thuốc\s*nổ", p["vi"], re.I) and re.search(r"\bhluôr\s+tơưk\b", p["mvn"], re.I),
        "R2_vuv_qiv_as_vat_lieu_no": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"vật\s*liệu\s*nổ", p["vi"], re.I) and re.search(r"\bvưv\s+qiv\b", p["mvn"], re.I),
        "R2_trax_triev_as_sung": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\bsúng\b", p["vi"], re.I) and re.search(r"\btrax\s+triêv\b", p["mvn"], re.I),
        "R2_pongz_as_mac_ket": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\bkẹt\b", p["vi"], re.I) and re.search(r"\bpôngz\b", p["mvn"], re.I),
        "R2_lev_as_re_trai_phai": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\brẽ\b", p["vi"], re.I) and re.search(r"\blêv\b", p["mvn"], re.I),
        "R2_tsar_yez_vs_tsav_yez": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\btsar\s+yêz\b", p["mvn"], re.I),
        "R2_couv_jok_as_hop_ban": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\bcơưv\s+jok\b", p["mvn"], re.I),
        "R2_por_huv_tauz_missing_hau": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"\bpor\s+hưv\s+tâuz\b(?!\s+hâu)", p["mvn"], re.I),
        "R2_s8d_xar_verb_turned_into_xa": lambda r, p: r["src_shard"] == "s8d_rpa_input_m2v_only" and re.search(r"\b(?:kuv|koj|nws|peb|lawv|leej\s+twg|tus\s+twg|cov\s+neeg|txiv|(?<!poj\s)niam)\s+xã\s+(?:mus|yuav|ua|noj|haus|los|tuaj|paub|pom|hais|saib|coj|muab|cog|yug|kawm|nyeem|sau|xa|hu|tos|pab|qhia|qhib|ntxuav|hlawv|nrhiav|hnav|faus|nco|them|qiv|ntes|tuav|hloov|nug|siv)\b", p["mvn"], re.I),
        "R2_s8d_xa_without_vi_xa": lambda r, p: r["src_shard"] == "s8d_rpa_input_m2v_only" and re.search(r"\bxã\b", p["mvn"], re.I) and not re.search(r"\bxã\b", p["vi"], re.I),
        "R2_s8a_simple_age_hnuz_nhongs": lambda r, p: r["src_shard"] == "s8a_ultrashort_1_4w" and re.search(r"^\d+\s+tuổi$", p["vi"], re.I) and "hnuz nhôngs" in p["mvn"].lower(),
        "R2_s8b_xar_as_khoang": lambda r, p: r["src_shard"] == "s8b_field_police_law_health" and re.search(r"\bkhoảng\s+\d+", p["vi"], re.I) and re.search(r"\bxar\s+\d+", p["mvn"], re.I),
        "R2_s8_moz_dongs_nyar_dich_ta": lambda r, p: r["src_shard"] in s8_target_shards and re.search(r"dịch\s+tả", p["vi"], re.I) and re.search(r"\bmoz\s+đôngs\s+nyar\b", p["mvn"], re.I),
        # ROUND-5 CODE-AUDIT HARD REGRESSION CHECKS (ALL MUST BE 0!):
        "R5_tuor_dien_ngat_dien": lambda r, p: re.search(r"\b(?:ngắt|cắt|tắt)\s+(?:cầu\s+dao|nguồn\s+)?điện\b", p["vi"], re.I) and re.search(r"\btuôr\s+(?:điện|điển|tênhv)\b", p["mvn"], re.I),
        "R5_bongk_as_mua_da": lambda r, p: re.search(r"\bmưa\s+đá\b", p["vi"], re.I) and re.search(r"\bbôngk\b", p["mvn"], re.I),
        "R5_all_ntek_ntes_as_muoi": lambda r, p: re.search(r"\bmuối\b", p["vi"], re.I) and re.search(r"\b(?:ntêk|ntes)\b", p["mvn"], re.I),
        "R5_s8_m2v_queo_leak": lambda r, p: r["src_shard"].startswith("s8") and r["direction"] == "mvn_to_vi" and re.search(r"\bquẹo\b", p["vi"], re.I),
        "R5_s8a_mua_ban_place": lambda r, p: r["src_shard"] in ("s8a_ultrashort_1_4w", "s8d_rpa_input_m2v_only") and re.search(r"^(?:mua|bán)\s+(?:xã|bản|rừng|cầu|đường|chợ|nương)$", p["vi"], re.I),
        "R5_anh_chang_thi_do": lambda r, p: "anh Cháng Thị Dở" in p["vi"],
        "R5_s8d_imperative_kuv_nws": lambda r, p: r["src_shard"] == "s8d_rpa_input_m2v_only" and re.search(r"^(?:Kuv|Nws|Lawv|Kuv\s+niam|Kuv\s+txiv|Tus\s+thawj\s+zos|Cán\s+bộ\s+xã)\s+tsis\s+txhob\b", p["mvn"]),
        "R5_s8d_mangled_kiv": lambda r, p: r["src_shard"] == "s8d_rpa_input_m2v_only" and re.search(r"\bkiv\b(?!\s+cua\b)", p["mvn"], re.I),
        "R5_s8d_false_xa_cooccur": lambda r, p: r["src_shard"] == "s8d_rpa_input_m2v_only" and re.search(r"\b(?:kuv|koj|nws|lawv|yuav|tseem|tsis|dhau|pos|mob)\s+xã\b|\bxã\s+(?:pluag|\d+%)\b", p["mvn"], re.I),
        "R5_s8e_in_m2v": lambda r, p: r["src_shard"] == "s8e_southern_vi_v2m_only" and r["direction"] != "vi_to_mvn",
        "R5_s8e_urban_rural_nonsense": lambda r, p: r["src_shard"] == "s8e_southern_vi_v2m_only" and re.search(r"(?:nương\s+làm\s+rẫy|đường\s+đèo|trồng\s+nhiều\s+trái\s+bắp|Sài\s+Gòn\s+hay\s+Cần\s+Thơ\s+từ)\s+(?:ở\s+)?(?:Chợ\s+Bến\s+Thành|Đà\s+Nẵng|TP\.\s+Hồ\s+Chí\s+Minh)", p["vi"], re.I),
        "R5_trunc_400_no_punct": lambda r, p: any(395 <= len(s) <= 405 and not re.search(r"[.!?…\"”»]$", s) for s in (p["vi"], p["mvn"])),
        "R5_unbalanced_quote_strict": lambda r, p: (r["src_shard"].endswith("__rescued") or r["src_shard"] in ("v25_extra_clean", "legacy_purified_unlocked", "v9_7b_unlocked", "pairs_vi_mvn_unlocked", "quarantine_bsl_tq_m2v", "s8d_rpa_input_m2v_only")) and any(s.count('"') % 2 != 0 or s.count("“") != s.count("”") or s.count("«") != s.count("»") for s in (p["vi"], p["mvn"])),
        "R5_ocr_space_split_lower": lambda r, p: any(re.search(r"(?<![^\W\d_])[bcdfghklmnpqrstvwxzđ]\s+[àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ](?:\s+[a-zđà-ỹ])?(?![^\W\d_])", s) for s in (p["vi"], p["mvn"])),
    }
    r2_hit_counts = {}
    for cname, fn in r2_checks.items():
        hits = [(r["direction"], r["src_shard"], p["vi"][:85], p["mvn"][:85]) for r, p in parsed_train if fn(r, p)]
        r2_hit_counts[cname] = len(hits)
        print(f"    {cname:34s}: {len(hits):4d} rows | eg={hits[0] if hits else None}")

    # ------------------------------------------------------------------
    # [4B] ADVERSARIAL RPA CHECK ON s8d_rpa_input_m2v_only (INDEPENDENT OF RPA.find_rpa_mangles)
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[4B] ADVERSARIAL RPA QUALITY AUDIT ON s8d_rpa_input_m2v_only")
    print("=" * 94)
    s8d_rows = [(r, p) for r, p in parsed_train if r["src_shard"] == "s8d_rpa_input_m2v_only"]
    rpa_anom = Counter()
    rpa_anom_samps = defaultdict(list)
    for r, p in s8d_rows:
        rpa_s, vi_t = p["mvn"], p["vi"]
        # Run built-in mangle detector
        mg = RPA.find_rpa_mangles(rpa_s, vi_t)
        if mg:
            rpa_anom["find_rpa_mangles"] += 1
            if len(rpa_anom_samps["find_rpa_mangles"]) < 5:
                rpa_anom_samps["find_rpa_mangles"].append((mg, rpa_s[:90]))
        # Check -d endings other than ntawd / acronyms / VI words
        for tok_w in re.findall(r"[^\W_]+", unicodedata.normalize("NFC", rpa_s)):
            low = tok_w.casefold()
            if not tok_w.isalpha() or H.has_vi_tone(tok_w) or H._is_acronym(tok_w):
                continue
            if low.endswith("d") and len(low) >= 2 and low not in ("ntawd", "covid", "android", "id", "vnd", "cccd", "ubnd", "hdnd", "world", "good", "food", "red", "old", "bad", "card", "cloud", "band", "land", "hand", "road", "head", "lead", "read", "need", "seed", "wood", "cold", "gold", "hold", "bold", "word", "yard", "hard", "card", "fund", "wind", "mind", "kind", "find", "send", "end", "and", "add", "odd", "aid", "bid", "did", "hid", "kid", "lid", "mid", "rid", "pad", "sad", "mad", "dad", "had", "bed", "fed", "led", "wed", "god", "nod", "pod", "rod", "bud", "mud"):
                if low not in H.norm_key(vi_t).split():
                    rpa_anom["suspicious_rpa_d_ending"] += 1
                    if len(rpa_anom_samps["suspicious_rpa_d_ending"]) < 8:
                        rpa_anom_samps["suspicious_rpa_d_ending"].append((tok_w, rpa_s[:90], vi_t[:70]))
                    break
        # Check Hmong proper names preserved verbatim in RPA!
        for nm in ("Giàng A Mua", "Vàng A Páo", "Sùng A Sính", "Thào A Chư", "Lý Thị Mây", "Mùa A Dơ", "Hờ A Lử", "Lầu A Tủa", "Hầu A Pó", "Cháng Thị Dở", "Vừ A Dính", "Sùng Thị Hoa", "Lũng Cú", "Pác Bó", "Khuổi Lài", "Cốc Pàng", "Phiêng Phàng", "Bản Giốc", "Tà Xùa", "Lũng Pô"):
            if nm in vi_t and nm not in rpa_s:
                rpa_anom["proper_name_lost_in_rpa"] += 1
                if len(rpa_anom_samps["proper_name_lost_in_rpa"]) < 8:
                    rpa_anom_samps["proper_name_lost_in_rpa"].append((nm, rpa_s[:90], vi_t[:80]))
                break
        # Check 'xã' appearing as a verb (xar = muốn) or 'kilo' appearing for 'ký'
        if re.search(r"\b(?:đăng\s+kilo|kilo\s+tên|xã\s+(?:mus|yuav|ua|noj|haus|los|tuaj|paub|pom|hais|saib|coj|muab|nug|siv|tso))\b", rpa_s, re.I):
            rpa_anom["xar_or_cir_false_restore"] += 1
            if len(rpa_anom_samps["xar_or_cir_false_restore"]) < 8:
                rpa_anom_samps["xar_or_cir_false_restore"].append((rpa_s[:100], vi_t[:90]))
        # Check 'gói' in RPA when VI didn't mean gói (e.g. fov = bắn/vứt/đốt?)
        if re.search(r"\bgói\b", rpa_s, re.I) and not re.search(r"\b(?:gói|hộp|túi|bao)\b", vi_t, re.I):
            rpa_anom["fov_false_restore_goi"] += 1
            if len(rpa_anom_samps["fov_false_restore_goi"]) < 6:
                rpa_anom_samps["fov_false_restore_goi"].append((rpa_s[:100], vi_t[:90]))
        # Check 'kilo' in RPA when VI didn't mean kg/cân/tạ/tấn
        if re.search(r"\bkilo\b", rpa_s, re.I) and not re.search(r"(?:\b(?:cân|kilô|kilo|ki-lô|tạ|tấn|lạng|ký)\b|\d\s*kg\b|\bkg\b)", vi_t, re.I):
            rpa_anom["cir_false_restore_kilo"] += 1
            if len(rpa_anom_samps["cir_false_restore_kilo"]) < 6:
                rpa_anom_samps["cir_false_restore_kilo"].append((rpa_s[:100], vi_t[:90]))
        # Check TRUE false xar->xã (pronoun/yuav/tsis + xã + verb/num, or yuav xã <num>)
        if (re.search(r"\b(?:kuv|koj|nws|peb|lawv|leej\s+twg|tus\s+twg|tseem|tsis)\s+xã\s+(?:mus|yuav|ua|noj|haus|los|tuaj|paub|pom|hais|saib|coj|muab|cog|yug|kawm|nyeem|sau|xa|hu|tos|pab|qhia|qhib|ntxuav|hlawv|nrhiav|hnav|faus|nco|them|qiv|ntes|tuav|hloov|nug|siv|tso|txo|tsav|txov|npaj|koom|kav|tias|kom|tau|ntsoov)\b", rpa_s, re.I) or
                (re.search(r"\byuav\s+xã\s+\d", rpa_s, re.I) and not re.search(r"\bxã\b", vi_t, re.I)) or
                (re.search(r"\byuav\s+xã\s+\d+(?:\s+(?:txheeb|txhiab|leeg|yim|%|ha|m))", rpa_s, re.I))):
            rpa_anom["xar_false_restore_xa_strict"] += 1
            if len(rpa_anom_samps["xar_false_restore_xa_strict"]) < 6:
                rpa_anom_samps["xar_false_restore_xa_strict"].append((rpa_s[:100], vi_t[:90]))
        # Check unconverted MVN toneless vowels (ơưâêôăđ) or MVN-only codas/rhymes (tinhv, sixhơưv, đhau, kria, nanv, tyv)
        vi_lows_d = {w.casefold() for w in re.findall(r"[^\W_]+", unicodedata.normalize("NFC", vi_t))}
        for tok_w in re.findall(r"[^\W_]+", unicodedata.normalize("NFC", rpa_s)):
            low = tok_w.casefold()
            if not tok_w.isalpha() or H._is_acronym(tok_w) or low in vi_lows_d:
                continue
            if any(c in "ơưâêôăđ" for c in low) and not H.has_vi_tone(tok_w) and low not in ("đăng", "công", "văn", "quốc", "lực", "tổng", "chính", "đề", "phòng", "an", "ban"):
                rpa_anom["unconv_mvn_vowel_in_rpa"] += 1
                if len(rpa_anom_samps["unconv_mvn_vowel_in_rpa"]) < 6:
                    rpa_anom_samps["unconv_mvn_vowel_in_rpa"].append((tok_w, rpa_s[:90], vi_t[:70]))
                break
        # Check mangled MVN-spelled Sino-VI loanwords & raj riam (knife used as gun)
        if re.search(r"\b(?:xyuj\s+xeeb|tswv\s+tsij|xeeb\s+huaj|pheem\s+sau|haj\s+hum|cim\s+civ|phaj\s+tav|raj\s+riam)\b", rpa_s, re.I):
            rpa_anom["mangled_sino_vi_or_raj_riam"] += 1
            if len(rpa_anom_samps["mangled_sino_vi_or_raj_riam"]) < 6:
                rpa_anom_samps["mangled_sino_vi_or_raj_riam"].append((rpa_s[:100], vi_t[:90]))

    print(f"  RPA anomalies across {len(s8d_rows):,} s8d rows: {dict(rpa_anom)}")
    for k, samps in rpa_anom_samps.items():
        print(f"    [{k}]:")
        for s in samps[:5]:
            print(f"      {s}")

    # Also check proper name preservation across ALL V->M and M->V rows for t17 names/hamlets!
    name_lost_v2m = 0
    name_lost_samps = []
    for r, p in parsed_train:
        if r["src_shard"] == "s8b_field_police_law_health":
            for nm in ("Giàng A Mua", "Vàng A Páo", "Sùng A Sính", "Thào A Chư", "Lý Thị Mây", "Mùa A Dơ", "Hờ A Lử", "Lầu A Tủa", "Hầu A Pó", "Cháng Thị Dở", "Vừ A Dính", "Sùng Thị Hoa", "Lũng Cú", "Pác Bó", "Nà Pó", "Khuổi Lài", "Cốc Pàng", "Nà Tấu", "Phiêng Phàng", "Bản Giốc", "Nà Mười", "Khuổi Nậm", "Tà Xùa", "Lũng Pô"):
                if nm in p["vi"] and nm not in p["mvn"]:
                    name_lost_v2m += 1
                    if len(name_lost_samps) < 5:
                        name_lost_samps.append((nm, p["vi"][:70], p["mvn"][:70]))
    print(f"  Proper name preservation in s8b (VI->MVN lost): {name_lost_v2m} {name_lost_samps}")

    # ------------------------------------------------------------------
    # [4C] CORPUS CONCORDANCE GROUND-TRUTH FOR ALL NEW t11..t17 & ROUND-2 MVN WORDS!
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[4C] AUTHINDEX + s5a/stage2 CONCORDANCE PROOF FOR NEW ROUND-2 MVN WORDS (t11..t17)")
    print("=" * 94)
    loan = auth.loan
    sw = {"và", "của", "các", "là", "có", "được", "trong", "cho", "với", "người", "tại", "đã", "không", "từ", "đến", "về", "một", "những", "này", "để", "ở", "khi", "theo", "trên", "nhiều", "ra", "vào", "làm", "đi"}
    probe_r2 = [
        ("khóa", "xâur"),
        ("chìa khóa", "zuôv six"),
        ("buộc", "khi"),
        ("súng", "trax triêv"),
        ("vật liệu nổ", "vưv qiv"),
        ("thuốc nổ", "hluôr tơưk"),
        ("muối", "njêr"),
        ("vịt", "ok"),
        ("trâu", "tưv"),
        ("phá bỏ", "tuô fêik"),
        ("đập phá", "ruôr"),
        ("tưới", "zưs đêx"),
        ("kẻ trộm", "tuz saz"),
        ("ăn trộm", "nhiês"),
        ("thầy cô", "cưk kriê"),
        ("bị kẹt", "pôngz"),
        ("rẽ", "lêv"),
        ("rẽ", "qơưx"),
        ("rẽ", "cheik"),
        ("đi thẳng", "ndax đrêiv"),
        ("quay lại", "tror tis"),
        ("kia", "tor"),
        ("lái xe", "tsar yêz"),
        ("lái xe", "tsav yêz"),
        ("họp bản", "cơưv jok"),
        ("gác bếp", "kror chuz"),
        ("bếp lửa", "kror chuz"),
        ("mèn mén", "mor poz cưk"),
        ("quần áo", "trik yo"),
        ("cho ăn", "tsuôr"),
        ("phơi", "jiêz"),
        ("cắt cỏ", "txiêr tâux"),
        ("chăn trâu", "jor tưv"),
        ("béo", "tros"),
        ("ho", "hnôngk"),
        ("cháy", "chis cuz"),
        ("dừng", "nhoz tsês"),
        ("tai nạn", "txiêz nanv"),
        ("giao thông", "zoz thôngz"),
        ("bỏ học", "tso ntơưr tsês"),
        ("thử", "siv"),
        ("mời", "chơư"),
    ]
    for vi_w, mv_w in probe_r2:
        v_ids = loan.pair_ids(H.norm_key(vi_w))
        mv_pad = " " + H.norm_key(mv_w) + " "
        cooc = sum(1 for idx_p in v_ids if mv_pad in loan.pairs_mvn[idx_p])
        mv_tok = H.norm_key(mv_w)
        mv_tf_auth = auth.auth_hits(mv_tok)
        mv_pairs = [idx_p for idx_p in range(len(loan.pairs_mvn)) if mv_pad in loan.pairs_mvn[idx_p]]
        top_vi_ctx = Counter()
        for idx_p in mv_pairs[:500]:
            top_vi_ctx.update(set(loan.pairs_vi[idx_p].split()))
        top_vi_clean = [(w, c) for w, c in top_vi_ctx.most_common(30) if w not in sw][:6]
        print(f"  VI={vi_w:13s} <-> MVN={mv_w:15s} | auth={mv_tf_auth:6d} | v_p={len(v_ids):5d} | cooc={cooc:4d} | m_p={len(mv_pairs):5d} | top_VI={top_vi_clean}")

    # ------------------------------------------------------------------
    # [5] 74 FRESH RANDOM SAMPLES (NEW t11..t17 + __rescued + s8a + s8c + s8d)
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[5] 74 FRESH RANDOM SAMPLES FOR HUMAN-GRADE LINGUISTIC & PHONETIC INSPECTION")
    print("=" * 94)
    rng = random.Random(20262802)

    s8b_pool = [x for x in parsed_train if x[0]["src_shard"] == "s8b_field_police_law_health"]
    new_subgroups = {
        "NEW t11 (VND/VNĐ)": [x for x in s8b_pool if re.search(r"Việt Nam đồng|\bVNĐ\b", x[1]["vi"])],
        "NEW t12 (Directions hướng đó/kia/thẳng)": [x for x in s8b_pool if re.search(r"hướng (?:này|đó|kia)|đi thẳng|quay lại|ngã ba", x[1]["vi"], re.I)],
        "NEW t13 (Mountain/Flood kẹt/lạc núi)": [x for x in s8b_pool if re.search(r"kẹt trên núi|lạc trong rừng|lạc trên núi|kẹt bên kia|kẹt vì mưa", x[1]["vi"], re.I)],
        "NEW t14 (Thuốc nổ / súng tự chế)": [x for x in s8b_pool if re.search(r"thuốc nổ|vật liệu nổ|súng tự chế", x[1]["vi"], re.I)],
        "NEW t15 (Heo/gà/vịt + ẩm thực + tưới cây)": [x for x in s8b_pool if re.search(r"con heo|con vịt|thịt trâu gác bếp|mèn mén|rượu ngô|tưới cây|tưới rau|câu cá|phơi thóc|chăn trâu", x[1]["vi"], re.I)],
        "NEW t16 (Bằng lái / nồng độ cồn / đi học)": [x for x in s8b_pool if re.search(r"bằng lái|nồng độ cồn|cần phải đi học|bỏ học sớm|đi học đúng tuổi", x[1]["vi"], re.I)],
        "NEW t17 (Cháy nhà / ăn trộm / tên & xóm)": [x for x in s8b_pool if re.search(r"cháy nhà|ăn trộm|ăn cắp|Giàng A Mua|Lũng Cú|Pác Bó|Khuổi Lài|Vàng A Páo|Lý Thị Mây", x[1]["vi"], re.I)],
    }
    for gname, gpool in new_subgroups.items():
        print(f"\n--- {gname} (pool={len(gpool):,}) ---")
        for idx_s, (r, p) in enumerate(rng.sample(gpool, min(4, len(gpool))), 1):
            d = r["direction"]
            src_s, tgt_s = (p["vi"], p["mvn"]) if d == "vi_to_mvn" else (p["mvn"], p["vi"])
            print(f"  [{idx_s:2d}] ({d}) SRC: {src_s}")
            print(f"            TGT: {tgt_s}")

    core_groups = {
        "(a) __rescued": ([x for x in parsed_train if x[0]["src_shard"].endswith("__rescued")], 12),
        "(b) s8a_ultrashort_1_4w": ([x for x in parsed_train if x[0]["src_shard"] == "s8a_ultrashort_1_4w"], 10),
        "(c) s8c_long_propaganda": ([x for x in parsed_train if x[0]["src_shard"] == "s8c_long_propaganda"], 12),
        "(d) s8d_rpa_input_m2v_only": ([x for x in parsed_train if x[0]["src_shard"] == "s8d_rpa_input_m2v_only"], 12),
    }
    for gname, (gpool, k_pick) in core_groups.items():
        print(f"\n--- {gname} (pool={len(gpool):,}) ---")
        for idx_s, (r, p) in enumerate(rng.sample(gpool, min(k_pick, len(gpool))), 1):
            d, sh = r["direction"], r["src_shard"]
            src_s, tgt_s = (p["vi"], p["mvn"]) if d == "vi_to_mvn" else (p["mvn"], p["vi"])
            hist_tag = f" [HIST={len(p['history'])}]" if p["history"] else ""
            print(f"  [{idx_s:2d}] ({d}, {sh}{hist_tag})")
            print(f"       SRC: {src_s}")
            print(f"       TGT: {tgt_s}")

    # ------------------------------------------------------------------
    # [6] CODE SYNTAX, train_v25_colab.py --quants & SELF-CONTAINED ZIP TEST
    # ------------------------------------------------------------------
    print("\n" + "=" * 94)
    print("[6] CODE SYNTAX, --quants, ZIP INTEGRITY & STANDALONE COLAB IMPORT TEST")
    print("=" * 94)

    for pyf in [HERE / "train_v25_colab.py", HERE / "rpa_mvn_phonetic.py", HERE / "build_v28_master_data.py", HERE / "soup_hy_mt3_v26_v23.py"]:
        py_compile.compile(str(pyf), doraise=True)
        print(f"  py_compile OK  : {pyf.name}")

    spec = importlib.util.spec_from_file_location("train_v25_colab_mod", str(HERE / "train_v25_colab.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    a_def = mod.parse_args(["--stage", "export"])
    print(f"  QUANTS={mod.QUANTS} | --quants default={a_def.quants!r}")

    with zipfile.ZipFile(ZIP_P, "r") as zf:
        bad = zf.testzip()
        names = zf.namelist()
        print(f"  ZIP testzip() == None : {bad is None} | members ({len(names)}):")
        disk_map = {
            "qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl": TRAIN_P,
            "qwen25_hmong_mvn_package/data_v28_master/dev_v28_master.jsonl": DEV_P,
            "qwen25_hmong_mvn_package/data_v28_master/manifest_v28_master.json": MAN_P,
            "qwen25_hmong_mvn_package/g4_v25/train_v25_colab.py": HERE / "train_v25_colab.py",
            "qwen25_hmong_mvn_package/g4_v25/hygiene_v25.py": HERE / "hygiene_v25.py",
            "qwen25_hmong_mvn_package/g4_v25/rpa_mvn_phonetic.py": HERE / "rpa_mvn_phonetic.py",
            "qwen25_hmong_mvn_package/g4_v25/soup_hy_mt3_v26_v23.py": HERE / "soup_hy_mt3_v26_v23.py",
            "qwen25_hmong_mvn_package/g4_v23/hygiene_v23.py": PKG / "g4_v23" / "hygiene_v23.py",
            "qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json": PKG / "data_v25_hy_mt3" / "protected_strings_v25.json",
        }
        for m in names:
            zi = zf.getinfo(m)
            dp = disk_map.get(m)
            if dp and dp.exists():
                ok_h = (sha256_bytes(zf.read(m)) == sha256_file(dp))
                print(f"    {m:68s} {zi.file_size:11,d} B | sha256_match={ok_h}")
            else:
                print(f"    {m:68s} {zi.file_size:11,d} B | extra/config")

        # Standalone Colab import test: extract ONLY scripts/json (skip huge 130MB jsonl) into temp dir & run train_v25_colab.py --help!
        with tempfile.TemporaryDirectory(prefix="v28_zip_test_") as td:
            for m in names:
                if not m.endswith(".jsonl"):
                    zf.extract(m, td)
            script_p = Path(td) / "qwen25_hmong_mvn_package" / "g4_v25" / "train_v25_colab.py"
            res = subprocess.run(
                [sys.executable, "-c",
                 f"import sys; sys.path.insert(0, r'{script_p.parent}'); import train_v25_colab as T; "
                 f"p = T.H.load_protected_strings(); print('COLAB_IMPORT_OK quants=', T.QUANTS, 'protected=', len(p))"],
                capture_output=True, text=True, cwd=td,
            )
            print(f"  Standalone Colab import test rc={res.returncode}: {res.stdout.strip()} {res.stderr.strip()[:200]}")

    print(f"\nRound-2 Audit complete in {time.time() - t0:.1f}s.")

    # ------------------------------------------------------------------
    # [7] FINAL ADVERSARIAL VERDICT (PASS / FAIL)
    # ------------------------------------------------------------------
    failures = []
    if leak_train or leak_dev or rpa_back_leak or max(mj_train, mj_rpa, mj_dev) >= 0.80:
        failures.append(f"LEAKAGE: train={dict(leak_train)} dev={dict(leak_dev)} rpa_back={dict(rpa_back_leak)} mj=({mj_train:.3f},{mj_rpa:.3f},{mj_dev:.3f})")
    if dt_ov or rpa_dt_ov:
        failures.append(f"DEV_OVERLAP: raw={dict(dt_ov)} rpa={dict(rpa_dt_ov)}")
    if any(contam.get(k, 0) > 0 for k in (
        "bad_prompt_prefix", "bad_prompt_suffix", "bad_eos", "direction_prompt_mismatch", "rpa_shard_in_v2m",
        "cjk_thai", "cyrillic", "other_foreign_script", "digit_mismatch",
        "v2m_rpa_shaped_strict", "v2m_hard_forbidden", "v2m_explicit_rpa", "s8_v2m_rpa_sim",
        "v2m_bsl_tq", "v2m_web_poison", "v2m_semantic_poison", "v2m_english", "v2m_stripped_mvn",
        "v2m_ascii_only_ge3w", "rescued_v2m_ub", "rescued_v2m_raw_vi_date", "rescued_v2m_trunc_1let",
        "rescued_m2v_trunc_1let", "rescued_v2m_midword_ellipsis", "rescued_m2v_midword_ellipsis",
        "m2v_non_rpa_web_poison", "m2v_non_rpa_semantic_poison", "s8d_mvn_in_vi", "s8d_inline_typo",
        "s8d_rep_word_3x", "s8d_tatoeba",
    )) or too_long > 0 or s8_unattested or loan_soup_counts:
        failures.append(f"CONTAMINATION: contam={dict(contam)} too_long={too_long} s8_unatt={dict(s8_unattested)} soup={dict(loan_soup_counts)}")
    p0_r2_keys = (
        "R1_s8a_ntek_as_muoi", "R1_s8_khouv_as_khoa", "R1_s8_phongv_as_sung", "R1_s8_qir_as_garo_or_khoa",
        "R1_s8_touv_nyar", "R1_s8_moz_cou", "R1_s8_oz_nenhx", "R1_s8_douk_as_nho", "R1_s8_tuo_as_cua_bom",
        "R1_s8a_chua_no_tau", "R1_s8a_deiv_bare_dong", "R1_s8a_dung_di_no_muk", "R1_s8a_ngoai_rung_haur",
        "R1_rescued_s3e_rows",
        "R2_hluor_touk_as_thuoc_no", "R2_vuv_qiv_as_vat_lieu_no", "R2_trax_triev_as_sung",
        "R2_pongz_as_mac_ket", "R2_por_huv_tauz_missing_hau", "R2_s8d_xar_verb_turned_into_xa",
        "R2_s8d_xa_without_vi_xa", "R2_s8a_simple_age_hnuz_nhongs", "R2_s8b_xar_as_khoang", "R2_s8_moz_dongs_nyar_dich_ta",
        "R5_tuor_dien_ngat_dien", "R5_bongk_as_mua_da", "R5_all_ntek_ntes_as_muoi",
        "R5_s8_m2v_queo_leak", "R5_s8a_mua_ban_place", "R5_anh_chang_thi_do",
        "R5_s8d_imperative_kuv_nws", "R5_s8d_mangled_kiv", "R5_s8d_false_xa_cooccur",
        "R5_s8e_in_m2v", "R5_s8e_urban_rural_nonsense", "R5_trunc_400_no_punct",
        "R5_unbalanced_quote_strict", "R5_ocr_space_split_lower",
    )
    bad_r2 = {k: r2_hit_counts[k] for k in p0_r2_keys if r2_hit_counts.get(k, 0) > 0}
    if bad_r2:
        failures.append(f"S8_LEXICAL_SEMANTIC_BUGS: {bad_r2}")
    max_mult = max(Counter((r["prompt"], r["completion"]) for r in train_rows).values())
    print(f"  Max exact row multiplicity: {max_mult} (limit <= 3)")
    if max_mult > 3:
        failures.append(f"MAX_EXACT_ROW_MULT: {max_mult} > 3")
    rpa_fail_keys = ("find_rpa_mangles", "proper_name_lost_in_rpa", "fov_false_restore_goi",
                     "cir_false_restore_kilo", "xar_false_restore_xa_strict", "unconv_mvn_vowel_in_rpa",
                     "mangled_sino_vi_or_raj_riam")
    bad_rpa = {k: rpa_anom[k] for k in rpa_fail_keys if rpa_anom.get(k, 0) > 0}
    if bad_rpa:
        failures.append(f"RPA_S8D_DEFECTS: {bad_rpa}")

    print("\n" + "=" * 94)
    if failures:
        print("VERDICT: FAIL")
        for fmsg in failures:
            print(f"  [FAIL] {fmsg}")
        sys.exit(1)
    else:
        print("VERDICT: PASS")
    print("=" * 94)


if __name__ == "__main__":
    main()
