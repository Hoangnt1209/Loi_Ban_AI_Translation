#!/usr/bin/env python3
"""Evaluate any Hy-MT3 / HY-MT1.5 GGUF on the strictly held-out Adversarial80 field benchmark."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
import urllib.request
from pathlib import Path

import sacrebleu

LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")
SUITE_PATH = Path("evaluation/adversarial_field_80.json")


def norm_digits(s: str) -> list[str]:
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    return sorted(re.findall(r"\d+", s))


def translate(port: int, src: str, direction: str) -> str:
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.",
            },
            {"role": "user", "content": f"{inst}\n{src}"},
        ],
        "temperature": 0.0,
        "max_tokens": 256,
    }
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))["choices"][0]["message"]["content"].strip()


def wait_server(port: int, timeout_s=30) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
                return True
        except Exception:
            time.sleep(0.25)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=18094)
    args = ap.parse_args()

    cases = json.loads(SUITE_PATH.read_text(encoding="utf-8"))
    proc = subprocess.Popen(
        [str(LLAMA_SERVER), "-m", args.gguf, "--host", "127.0.0.1", "--port", str(args.port), "-ngl", "99", "-c", "512", "--no-webui"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_server(args.port), "llama-server failed to start"
        t0 = time.perf_counter()
        results = []
        by_cat = {}
        m2v_hyps, m2v_refs = [], []
        v2m_back_hyps, v2m_refs = [], []

        for c in cases:
            cid, cat, d, src = c["id"], c["category"], c["direction"], c["src"]
            reasons = []
            if d == "mvn_to_vi":
                vi_out = translate(args.port, src, "mvn_to_vi")
                vl = vi_out.lower()
                if c.get("must_contain_any"):
                    if not any(kw.lower() in vl for kw in c["must_contain_any"]):
                        reasons.append(f"MISSING_ANY:{c['must_contain_any'][:3]}")
                for bad in c.get("must_not_contain", []):
                    if re.search(rf"(?<!\w){re.escape(bad.lower())}(?!\w)", vl):
                        reasons.append(f"FORBIDDEN:{bad}")
                if norm_digits(src) and norm_digits(src) != norm_digits(vi_out):
                    reasons.append(f"DIGITS:{norm_digits(src)}!={norm_digits(vi_out)}")
                m2v_hyps.append(vi_out)
                m2v_refs.append(c["expected_vi"])
                rec = {"id": cid, "category": cat, "direction": d, "src": src, "expected_vi": c["expected_vi"], "out": vi_out, "passed": len(reasons) == 0, "reasons": reasons}
            else:
                mvn_out = translate(args.port, src, "vi_to_mvn")
                back_vi = translate(args.port, mvn_out, "mvn_to_vi")
                ml, bl = mvn_out.lower(), back_vi.lower()
                for bad in c.get("must_not_mvn", []):
                    if re.search(rf"(?<!\w){re.escape(bad.lower())}(?!\w)", ml):
                        reasons.append(f"BAD_MVN:{bad}")
                if c.get("must_back_contain_any"):
                    if not any(kw.lower() in bl for kw in c["must_back_contain_any"]):
                        reasons.append(f"BACK_MISSING:{c['must_back_contain_any'][:3]}")
                if norm_digits(src) and (norm_digits(src) != norm_digits(mvn_out) or norm_digits(src) != norm_digits(back_vi)):
                    reasons.append(f"DIGITS:{norm_digits(src)}!=({norm_digits(mvn_out)},{norm_digits(back_vi)})")
                v2m_back_hyps.append(back_vi)
                v2m_refs.append(src)
                rec = {"id": cid, "category": cat, "direction": d, "src": src, "mvn": mvn_out, "back_vi": back_vi, "passed": len(reasons) == 0, "reasons": reasons}

            results.append(rec)
            st = by_cat.setdefault(cat, {"pass": 0, "total": 0})
            st["total"] += 1
            if rec["passed"]:
                st["pass"] += 1

        m2v_chrf = sacrebleu.corpus_chrf(m2v_hyps, [m2v_refs], word_order=2).score
        v2m_back_chrf = sacrebleu.corpus_chrf(v2m_back_hyps, [v2m_refs], word_order=2).score
        tot_pass = sum(1 for r in results if r["passed"])
        dt = time.perf_counter() - t0
        summary = {
            "gguf": Path(args.gguf).name,
            "total": len(results),
            "passed": tot_pass,
            "pass_rate_pct": round(tot_pass / len(results) * 100.0, 2),
            "m2v_chrf": round(m2v_chrf, 2),
            "v2m_back_chrf": round(v2m_back_chrf, 2),
            "by_category": by_cat,
            "elapsed_sec": round(dt, 1),
        }
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")

        print(f"=== ADVERSARIAL 80 REPORT: {summary['gguf']} ({dt:.1f}s) ===")
        print(f"  PASS RATE: {tot_pass}/80 ({summary['pass_rate_pct']:.1f}%) | M->V chrF++={m2v_chrf:.2f} | V->M->V back chrF++={v2m_back_chrf:.2f}")
        for cat, st in by_cat.items():
            print(f"    {cat:34s}: {st['pass']:2d}/{st['total']:2d}")
        print("\n--- ALL FAILURES (EXPOSED BLIND SPOTS) ---")
        for r in results:
            if not r["passed"]:
                if r["direction"] == "mvn_to_vi":
                    print(f"  [{r['id']}] {r['reasons']} | SRC={r['src']} => OUT={r['out']} (EXP={r['expected_vi']})")
                else:
                    print(f"  [{r['id']}] {r['reasons']} | SRC={r['src'][:70]} => MVN={r['mvn'][:70]} => BACK={r['back_vi'][:70]}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
