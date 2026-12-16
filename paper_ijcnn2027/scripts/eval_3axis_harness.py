#!/usr/bin/env python3
"""Reusable 3-Axis Evaluation Harness for IJCNN 2027 Paper.

Evaluates any translation callable `translate_fn(direction: str, src: str) -> str`
on three orthogonal linguistic axes + stress checks:
  Axis 1 — Orthographic Variation:
    - Raw324 VI->MVN (162), MVN->VI (162), RPA->VI (162, phonetic Decree 206-CP -> RPA input)
    - V->M Target Orthographic Compliance: RPA leakage rate (% of VI->MVN outputs containing RPA tokens)
  Axis 2 — Phonological Variation:
    - 1-Tone-Slip MVN->VI (162): deterministic 1-tone-coda perturbation on 1 content syllable per sentence
      (simulating ASR tone confusion / speaker tonal variation between Sa Pa Hoa & Cao Bang Daw)
    - Adversarial80 (`evaluation/adversarial_field_80.json`, pass rate %)
  Axis 3 — Dialectal Variation:
    - Per-dialect chrF++ breakdown on Raw324: VOV4Live15 (Broadcast Hoa), SonLa (Regional MVN),
      TuyenQuang (Regional MVN), DailyQA (Spoken colloquial), plus RPA (Lao/Thai/Cao Bang Daw)
  Structural Invariants:
    - Digit exact match rate (%) across all digit-bearing cases in Raw324 + Adversarial80
    - Per-case sentence chrF++ arrays saved for paired bootstrap significance tests (`B=1000`).
"""
from __future__ import annotations

import json
import pickle
import random
import re
import sys
from pathlib import Path
from typing import Callable

import sacrebleu

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))

import eval_v4_raw_q8 as ev4  # noqa: E402
import hygiene_v25 as hyg  # noqa: E402
import rpa_mvn_phonetic as rpa  # noqa: E402

AUTH_PKL = ROOT / "qwen25_hmong_mvn_package/data_v25_hy_mt3/cache/auth_index_v25.pkl"
ADV80_PATH = ROOT / "evaluation/adversarial_field_80.json"

MVN_TONES = ["z", "x", "s", "r", "v", "k", "l"]
TONE_SWAP = {"z": "s", "s": "z", "x": "v", "v": "x", "r": "k", "k": "r", "l": "s"}


def _load_auth() -> hyg.AuthIndex:
    with AUTH_PKL.open("rb") as pf:
        auth = pickle.load(pf)
    auth._derive()
    return auth


def perturb_one_tone_slip(mvn: str, seed: int) -> str:
    """Deterministically perturb 1 MVN tone-letter coda on a content syllable (>=3 chars)."""
    rng = random.Random(seed)
    toks = mvn.split()
    cands = []
    for i, t in enumerate(toks):
        core = re.sub(r"[^\w]", "", t, flags=re.UNICODE)
        if len(core) >= 3 and core[-1].lower() in TONE_SWAP and core[:-1].isalpha():
            cands.append(i)
    if not cands:
        return mvn
    idx = rng.choice(cands)
    tok = toks[idx]
    m = re.match(r"^([^\w]*)(\w+)([^\w]*)$", tok, flags=re.UNICODE)
    if not m:
        return mvn
    pre, word, post = m.groups()
    last = word[-1]
    repl = TONE_SWAP[last.lower()]
    if last.isupper():
        repl = repl.upper()
    toks[idx] = pre + word[:-1] + repl + post
    return " ".join(toks)


def load_3axis_cases() -> dict:
    """Load frozen Raw324 + RPA-input + 1-Tone-Slip + Adversarial80 suites."""
    cases = ev4.load_all_cases(["daily_qa", "tuyenquang", "sonla", "vov4_live_15"])
    v2m = [c for c in cases if c["direction"] == "vi_to_mvn"]
    m2v = [c for c in cases if c["direction"] == "mvn_to_vi"]
    rpa_m2v = []
    slip_m2v = []
    for idx, c in enumerate(m2v):
        rpa_src = rpa.mvn_to_rpa_text(c["input"])
        rpa_m2v.append({**c, "input": rpa_src, "orig_mvn": c["input"]})
        slip_src = perturb_one_tone_slip(c["input"], seed=1000 + idx)
        slip_m2v.append({**c, "input": slip_src, "orig_mvn": c["input"]})
    adv80 = json.loads(ADV80_PATH.read_text(encoding="utf-8"))
    return {
        "raw324": cases,
        "v2m": v2m,
        "m2v": m2v,
        "rpa_m2v": rpa_m2v,
        "slip_m2v": slip_m2v,
        "adv80": adv80,
    }


def corpus_chrf_bleu(hyps: list[str], refs: list[str]) -> tuple[float, float]:
    chrf = sacrebleu.corpus_chrf(hyps, [refs], word_order=2).score
    bleu = sacrebleu.corpus_bleu(hyps, [refs]).score
    return round(chrf, 2), round(bleu, 2)


def sent_chrf_list(hyps: list[str], refs: list[str]) -> list[float]:
    return [round(sacrebleu.sentence_chrf(h, [r], word_order=2).score, 3) for h, r in zip(hyps, refs)]


def eval_adversarial80(translate_fn: Callable[[str, str], str], adv80: list[dict]) -> dict:
    """Score Adversarial80 (direct M->V checks + round-trip V->M->V checks)."""
    passed = 0
    by_cat: dict[str, list[int]] = {}
    for c in adv80:
        d, src, cat = c["direction"], c["src"], c["category"]
        reasons = []
        if d == "mvn_to_vi":
            vi_out = translate_fn("mvn_to_vi", src)
            vl = vi_out.lower()
            if c.get("must_contain_any"):
                if not any(kw.lower() in vl for kw in c["must_contain_any"]):
                    reasons.append("MISSING_ANY")
            for bad in c.get("must_not_contain", []):
                if bad.lower() in vl:
                    reasons.append("FORBIDDEN")
            if not hyg.digits_match(src, vi_out):
                reasons.append("DIGIT_MISMATCH")
        else:
            mvn_out = translate_fn("vi_to_mvn", src)
            back_vi = translate_fn("mvn_to_vi", mvn_out)
            vl = back_vi.lower()
            if c.get("must_contain_any"):
                if not any(kw.lower() in vl for kw in c["must_contain_any"]):
                    reasons.append("RT_MISSING_ANY")
            for bad in c.get("must_not_contain", []):
                if bad.lower() in vl:
                    reasons.append("RT_FORBIDDEN")
            if not hyg.digits_match(src, mvn_out):
                reasons.append("V2M_DIGIT_MISMATCH")
        ok = 1 if not reasons else 0
        passed += ok
        by_cat.setdefault(cat, []).append(ok)
    return {
        "passed": passed,
        "total": len(adv80),
        "pass_rate_pct": round(100.0 * passed / max(1, len(adv80)), 2),
        "by_cat": {k: f"{sum(v)}/{len(v)}" for k, v in sorted(by_cat.items())},
    }


def evaluate_model_3axis(
    name: str,
    translate_batch_fn: Callable[[list[tuple[str, str]]], list[str]],
    auth: hyg.AuthIndex | None = None,
    include_adv80: bool = True,
    save_sent_scores: bool = False,
) -> dict:
    """Run complete 3-Axis evaluation using batched translation for high GPU throughput."""
    if auth is None:
        auth = _load_auth()
    suites = load_3axis_cases()
    v2m = suites["v2m"]
    m2v = suites["m2v"]
    rpa_m2v = suites["rpa_m2v"]
    slip_m2v = suites["slip_m2v"]

    # Batch translate all 4 Raw324-derived splits (162 * 4 = 648 prompts)
    v2m_hyps = translate_batch_fn([("vi_to_mvn", c["input"]) for c in v2m])
    m2v_hyps = translate_batch_fn([("mvn_to_vi", c["input"]) for c in m2v])
    rpa_hyps = translate_batch_fn([("mvn_to_vi", c["input"]) for c in rpa_m2v])
    slip_hyps = translate_batch_fn([("mvn_to_vi", c["input"]) for c in slip_m2v])

    v2m_refs = [c["reference"] for c in v2m]
    m2v_refs = [c["reference"] for c in m2v]

    v2m_chrf, v2m_bleu = corpus_chrf_bleu(v2m_hyps, v2m_refs)
    m2v_chrf, m2v_bleu = corpus_chrf_bleu(m2v_hyps, m2v_refs)
    rpa_chrf, rpa_bleu = corpus_chrf_bleu(rpa_hyps, m2v_refs)
    slip_chrf, slip_bleu = corpus_chrf_bleu(slip_hyps, m2v_refs)

    # Subgroup MacroAvg12 (matches ev4 standard 12-subgroup metric!)
    all_raw = v2m + m2v
    all_hyps = v2m_hyps + m2v_hyps
    sg_buckets: dict[str, tuple[list[str], list[str]]] = {}
    panel_dir_buckets: dict[tuple[str, str], tuple[list[str], list[str]]] = {}
    for c, h in zip(all_raw, all_hyps):
        sg = f"{c['direction']}|{c['subgroup']}"
        sg_buckets.setdefault(sg, ([], []))
        sg_buckets[sg][0].append(h)
        sg_buckets[sg][1].append(c["reference"])
        pd = (c["panel"], c["direction"])
        panel_dir_buckets.setdefault(pd, ([], []))
        panel_dir_buckets[pd][0].append(h)
        panel_dir_buckets[pd][1].append(c["reference"])

    sg_scores = {k: corpus_chrf_bleu(v[0], v[1])[0] for k, v in sg_buckets.items()}
    macro_avg12 = round(sum(sg_scores.values()) / max(1, len(sg_scores)), 2)

    panel_scores = {}
    for (panel, d), (hs, rs) in sorted(panel_dir_buckets.items()):
        c_sc, b_sc = corpus_chrf_bleu(hs, rs)
        panel_scores[f"{panel}_{d}"] = {"chrf": c_sc, "bleu": b_sc, "n": len(hs)}

    # RPA-input by dialect panel
    rpa_panel_buckets: dict[str, tuple[list[str], list[str]]] = {}
    for c, h in zip(rpa_m2v, rpa_hyps):
        rpa_panel_buckets.setdefault(c["panel"], ([], []))
        rpa_panel_buckets[c["panel"]][0].append(h)
        rpa_panel_buckets[c["panel"]][1].append(c["reference"])
    for panel, (hs, rs) in sorted(rpa_panel_buckets.items()):
        c_sc, b_sc = corpus_chrf_bleu(hs, rs)
        panel_scores[f"{panel}_rpa_to_vi"] = {"chrf": c_sc, "bleu": b_sc, "n": len(hs)}

    # Axis 1 Orthographic Purity: V->M RPA leakage (strict token-level & sentence-level!)
    rpa_leak_sents = 0
    rpa_leak_examples = []
    digit_total = 0
    digit_ok = 0
    for c, h in zip(v2m, v2m_hyps):
        rpa_toks = hyg.rpa_shaped_tokens(h, auth, c["input"])
        banned_hit = hyg.banned_rpa_table_hit(h)
        if rpa_toks or banned_hit:
            rpa_leak_sents += 1
            if len(rpa_leak_examples) < 5:
                rpa_leak_examples.append({"src": c["input"][:90], "hyp": h[:90], "rpa_toks": rpa_toks[:5]})
        if re.search(r"\d", c["input"]):
            digit_total += 1
            if hyg.digits_match(c["input"], h):
                digit_ok += 1
    for c, h in zip(m2v, m2v_hyps):
        if re.search(r"\d", c["input"]):
            digit_total += 1
            if hyg.digits_match(c["input"], h):
                digit_ok += 1

    rpa_leak_pct = round(100.0 * rpa_leak_sents / max(1, len(v2m)), 2)
    digit_acc_pct = round(100.0 * digit_ok / max(1, digit_total), 2)

    # Optional Adversarial80
    adv_res = None
    if include_adv80:
        adv80 = suites["adv80"]
        # Batch first pass
        first_prompts = [(c["direction"], c["src"]) for c in adv80]
        first_outs = translate_batch_fn(first_prompts)
        rt_indices = [i for i, c in enumerate(adv80) if c["direction"] == "vi_to_mvn"]
        rt_outs = translate_batch_fn([("mvn_to_vi", first_outs[i]) for i in rt_indices])
        rt_map = dict(zip(rt_indices, rt_outs))

        passed = 0
        by_cat: dict[str, list[int]] = {}
        for i, c in enumerate(adv80):
            d, src, cat = c["direction"], c["src"], c["category"]
            reasons = []
            if d == "mvn_to_vi":
                vi_out = first_outs[i]
                vl = vi_out.lower()
                if c.get("must_contain_any") and not any(kw.lower() in vl for kw in c["must_contain_any"]):
                    reasons.append("MISSING_ANY")
                for bad in c.get("must_not_contain", []):
                    if bad.lower() in vl:
                        reasons.append("FORBIDDEN")
                if not hyg.digits_match(src, vi_out):
                    reasons.append("DIGIT_MISMATCH")
            else:
                mvn_out = first_outs[i]
                back_vi = rt_map[i]
                vl = back_vi.lower()
                if c.get("must_contain_any") and not any(kw.lower() in vl for kw in c["must_contain_any"]):
                    reasons.append("RT_MISSING_ANY")
                for bad in c.get("must_not_contain", []):
                    if bad.lower() in vl:
                        reasons.append("RT_FORBIDDEN")
                if not hyg.digits_match(src, mvn_out):
                    reasons.append("V2M_DIGIT_MISMATCH")
            ok = 1 if not reasons else 0
            passed += ok
            by_cat.setdefault(cat, []).append(ok)
        adv_res = {
            "passed": passed,
            "total": len(adv80),
            "pass_rate_pct": round(100.0 * passed / max(1, len(adv80)), 2),
            "by_cat": {k: f"{sum(v)}/{len(v)}" for k, v in sorted(by_cat.items())},
        }

    out = {
        "model": name,
        "axis1_orthographic": {
            "raw324_macro_avg12_chrf": macro_avg12,
            "vi_to_mvn_chrf": v2m_chrf,
            "vi_to_mvn_bleu": v2m_bleu,
            "mvn_to_vi_chrf": m2v_chrf,
            "mvn_to_vi_bleu": m2v_bleu,
            "rpa_to_vi_chrf": rpa_chrf,
            "rpa_to_vi_bleu": rpa_bleu,
            "v2m_rpa_leak_count": rpa_leak_sents,
            "v2m_rpa_leak_total": len(v2m),
            "v2m_rpa_leak_pct": rpa_leak_pct,
            "v2m_rpa_leak_examples": rpa_leak_examples,
        },
        "axis2_phonological": {
            "tone_slip_1_mvn_to_vi_chrf": slip_chrf,
            "tone_slip_1_mvn_to_vi_bleu": slip_bleu,
            "tone_slip_drop_vs_clean_mvn": round(slip_chrf - m2v_chrf, 2),
            "adversarial80": adv_res,
        },
        "axis3_dialectal": panel_scores,
        "digits_exact_match": {
            "ok": digit_ok,
            "total": digit_total,
            "pct": digit_acc_pct,
        },
    }
    if save_sent_scores:
        out["sent_chrf"] = {
            "v2m": sent_chrf_list(v2m_hyps, v2m_refs),
            "m2v": sent_chrf_list(m2v_hyps, m2v_refs),
            "rpa_m2v": sent_chrf_list(rpa_hyps, m2v_refs),
            "slip_m2v": sent_chrf_list(slip_hyps, m2v_refs),
        }
    return out
