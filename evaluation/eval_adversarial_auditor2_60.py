#!/usr/bin/env python3
"""Strict semantic & orthographic evaluator for Independent Blind Stress Auditor #2 (Auditor2_60).
Checks AND-of-ORs semantic concepts, forbidden false-friends, MVN 206-CP purity (0 RPA/khơưv/ntxuôr/nplơưz),
exact digit preservation, and chrF++ on both M->V and V->M->V round-trips.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from pathlib import Path

import requests
from sacrebleu.metrics import CHRF

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")
SUITE_PATH = ROOT / "evaluation/adversarial_auditor2_60.json"

PROMPT_TMPL = (
    "<｜hy_begin▁of▁sentence｜>Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt "
    "và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
    "<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>"
)


def extract_digits(s: str) -> list[str]:
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    return sorted(re.findall(r"\d+", s))


def check_and_or(text_low: str, spec, prefix: str) -> list[str]:
    errs = []
    if not spec:
        return errs
    # Plain list of strings = single OR group; list of lists = AND of OR groups
    groups = spec if isinstance(spec[0], list) else [spec]
    for grp in groups:
        if not any(re.search(rf"(?<!\w){re.escape(tok.lower())}(?!\w)", text_low) for tok in grp):
            errs.append(f"{prefix}_MISSING:{grp}")
    return errs


def check_forbidden(text_low: str, forb, prefix: str) -> list[str]:
    errs = []
    for tok in (forb or []):
        if re.search(rf"(?<!\w){re.escape(tok.lower())}(?!\w)", text_low):
            errs.append(f"{prefix}_FORBIDDEN:{tok}")
    return errs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8096)
    args = ap.parse_args()

    cases = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    t0 = time.time()
    proc = subprocess.Popen(
        [str(LLAMA_SERVER), "-m", args.gguf, "--port", str(args.port), "-ngl", "99", "-c", "2048", "-np", "1", "--log-disable"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(90):
            try:
                if requests.get(f"http://127.0.0.1:{args.port}/health", timeout=1).json().get("status") == "ok":
                    break
            except Exception:
                pass
            time.sleep(0.3)

        def gen(src: str, direction: str) -> str:
            inst = (
                "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                if direction == "vi_to_mvn"
                else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
            )
            r = requests.post(
                f"http://127.0.0.1:{args.port}/completion",
                json={
                    "prompt": PROMPT_TMPL.format(inst=inst, src=src),
                    "n_predict": 220, "temperature": 0.0,
                    "stop": ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_User｜>", "\n\n"],
                },
                timeout=30,
            ).json()
            return (r.get("content") or "").strip()

        results = []
        m2v_h, m2v_r, v2m_h, v2m_r = [], [], [], []
        by_cat = {}
        passed = 0

        for c in cases:
            cat = c["category"]
            by_cat.setdefault(cat, {"pass": 0, "total": 0})
            by_cat[cat]["total"] += 1
            reasons = []
            if c["direction"] == "mvn_to_vi":
                out = gen(c["src"], "mvn_to_vi")
                low = out.lower()
                reasons += check_and_or(low, c.get("must_contain_any"), "VI")
                reasons += check_forbidden(low, c.get("must_not_contain"), "VI")
                # Check explicit numeric digits present in src appear in out
                sd = extract_digits(c["src"])
                if sd and not all(d in extract_digits(out) for d in sd):
                    reasons.append(f"DIGITS_MISSING:{sd}->{extract_digits(out)}")
                m2v_h.append(out)
                m2v_r.append(c["expected_vi"])
                rec = {**c, "out": out, "passed": len(reasons) == 0, "reasons": reasons}
            else:
                mvn = gen(c["src"], "vi_to_mvn")
                back = gen(mvn, "mvn_to_vi")
                reasons += check_and_or(back.lower(), c.get("must_contain_any"), "BACK")
                reasons += check_forbidden(back.lower(), c.get("must_not_contain"), "BACK")
                reasons += check_and_or(mvn.lower(), c.get("mvn_must_contain_any"), "MVN")
                reasons += check_forbidden(mvn.lower(), c.get("mvn_must_not_contain"), "MVN")
                sd = extract_digits(c["src"])
                if sd and (extract_digits(mvn) != sd or extract_digits(back) != sd):
                    reasons.append(f"DIGITS:{sd}!=({extract_digits(mvn)},{extract_digits(back)})")
                v2m_h.append(back)
                v2m_r.append(c["expected_vi"])
                rec = {**c, "mvn": mvn, "back_vi": back, "passed": len(reasons) == 0, "reasons": reasons}
            if rec["passed"]:
                passed += 1
                by_cat[cat]["pass"] += 1
            results.append(rec)

        chrf = CHRF(word_order=2)
        m2v_sc = round(chrf.corpus_score(m2v_h, [m2v_r]).score, 2)
        v2m_sc = round(chrf.corpus_score(v2m_h, [v2m_r]).score, 2)
        summary = {
            "gguf": Path(args.gguf).name,
            "total": len(cases),
            "passed": passed,
            "pass_rate_pct": round(100.0 * passed / len(cases), 2),
            "m2v_chrf": m2v_sc,
            "v2m_back_chrf": v2m_sc,
            "by_category": by_cat,
            "elapsed_sec": round(time.time() - t0, 1),
        }
        Path(args.out).write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"=== AUDITOR2_60 STRICT REPORT: {summary['gguf']} ({summary['elapsed_sec']}s) ===")
        print(f"  PASS RATE: {passed}/{len(cases)} ({summary['pass_rate_pct']}%) | M->V chrF++={m2v_sc} | V->M->V back chrF++={v2m_sc}")
        for k, v in by_cat.items():
            print(f"    {k:<32}: {v['pass']:2d}/{v['total']}")
        print("\n--- ALL FAILURES ---")
        for r in results:
            if not r["passed"]:
                if r["direction"] == "mvn_to_vi":
                    print(f"  [{r['id']}] {r['reasons']} | SRC={r['src'][:70]} => OUT={r['out'][:90]}")
                else:
                    print(f"  [{r['id']}] {r['reasons']} | MVN={r['mvn'][:80]} || BACK={r['back_vi'][:80]}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
