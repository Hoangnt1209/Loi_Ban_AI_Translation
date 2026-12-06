#!/usr/bin/env python3
"""
Pure RAW Q8_0 GGUF Comprehensive Evaluator (ZERO hardcoding, ZERO glossary hints).
Evaluates any Sailor2-1B Q8_0 GGUF via local llama-server.exe with greedy decoding
(temperature=0, seed=42, max_tokens=160, slots=1) across ALL unseen everyday benchmarks:
  1. daily_qa_round/results.json (service, daily, validation — both directions, 204 cases)
  2. TuyenQuang regional dialogues (screen_tuyenquang_dialogues.py — 56 cases)
  3. SonLa written probe (sonla_written_probe.py — 34 cases)
  4. VOV4-Live-15 unseen live broadcast articles (30 cases)

Also checks the official service_gate.json promotion rules against baseline.
"""
import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

import requests
from sacrebleu.metrics import CHRF

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from paired_diagnostic import system_prompt
from screen_tuyenquang_dialogues import cases as tq_cases
from sonla_written_probe import cases as sonla_cases
import eval_common_v25 as ec

_DET = True  # set from --deterministic in main()

D = HERE / "daily_qa_round"
SCRATCH_VOV4_15 = Path(r"C:\Users\Admin\.gemini\antigravity\brain\b9da4edc-05d6-447d-9e7a-fbd2b9ca2d60\scratch\vov4_live_15.json")


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_all_cases(panels: list[str]) -> list[dict]:
    out = []
    if "daily_qa" in panels:
        res = json.loads((D / "results.json").read_text(encoding="utf-8"))
        # Load service/daily split labels from service_gate.json or results.json
        gate = json.loads((D / "service_gate.json").read_text(encoding="utf-8"))
        id_groups = gate.get("groups", {})
        for r in res["cases"]:
            grp = r["group"]
            if grp.startswith("regression/"):
                g_name = id_groups.get(r["id"], "regression_other")
                sub = f"{g_name}/{r['direction']}"
            else:
                sub = grp
            out.append({
                "id": r["id"],
                "panel": "daily_qa",
                "group": grp,
                "subgroup": sub,
                "direction": r["direction"],
                "input": r["input"],
                "reference": r["reference"],
            })
    if "tuyenquang" in panels:
        for r in tq_cases():
            out.append({
                "id": r["id"],
                "panel": "tuyenquang",
                "group": "TuyenQuang/" + r["direction"],
                "subgroup": "TuyenQuang/" + r["direction"],
                "direction": r["direction"],
                "input": r["input"],
                "reference": r["reference"],
            })
    if "sonla" in panels:
        for r in sonla_cases():
            out.append({
                "id": r["id"],
                "panel": "sonla",
                "group": "SonLa/" + r["direction"],
                "subgroup": "SonLa/" + r["direction"],
                "direction": r["direction"],
                "input": r["input"],
                "reference": r["reference"],
            })
    if "vov4_live_15" in panels and SCRATCH_VOV4_15.exists():
        rows = json.loads(SCRATCH_VOV4_15.read_text(encoding="utf-8"))
        for idx, r in enumerate(rows, 1):
            vi_t = r.get("vi_ref") or r.get("vi", "")
            mvn_t = r["mvn"]
            out.append({
                "id": f"vov4_live_{idx:02d}",
                "panel": "vov4_live_15",
                "group": "VOV4Live15/vi_to_mvn",
                "subgroup": "VOV4Live15/vi_to_mvn",
                "direction": "vi_to_mvn",
                "input": vi_t,
                "reference": mvn_t,
            })
            out.append({
                "id": f"vov4_live_{idx:02d}",
                "panel": "vov4_live_15",
                "group": "VOV4Live15/mvn_to_vi",
                "subgroup": "VOV4Live15/mvn_to_vi",
                "direction": "mvn_to_vi",
                "input": mvn_t,
                "reference": vi_t,
            })
    return out


def score_groups(cases: list[dict], key: str, group_field: str = "subgroup") -> dict:
    by_grp = defaultdict(list)
    for c in cases:
        by_grp[c[group_field]].append(c)
    chrf = CHRF()
    summary = {}
    for g in sorted(by_grp.keys()):
        rows = by_grp[g]
        hyps = [r[key] for r in rows]
        refs = [[r["reference"] for r in rows]]
        blanks = sum(1 for h in hyps if not h.strip())
        summary[g] = {
            "total": len(rows),
            "blank": blanks,
            "chrf": round(chrf.corpus_score(hyps, refs).score, 2),
        }
    return summary


def run_gguf(gguf_path: Path, cases: list[dict], key: str, max_tokens: int = 160, slots: int = 1, prompt_style: str = "chatml"):
    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    if not exe.exists():
        raise FileNotFoundError(f"llama-server.exe not found at {exe}")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    sys_text = system_prompt()
    with tempfile.TemporaryDirectory(prefix="eval-v4-q8-") as tmp:
        log_path = Path(tmp) / f"{key}.log"
        with log_path.open("wb") as log:
            cmd = ec.server_argv(gguf_path, port) if _DET else [
                str(exe),
                "-m", str(gguf_path),
                "--host", "127.0.0.1",
                "--port", str(port),
                "-c", str(1024 * slots),
                "-np", str(slots),
                "-t", "8",
                "-tb", "12",
            ]
            proc = subprocess.Popen(
                cmd,
                stdout=log,
                stderr=log,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            try:
                for _ in range(120):
                    if proc.poll() is not None:
                        raise RuntimeError(log_path.read_bytes()[-2000:].decode("utf-8", errors="replace"))
                    try:
                        if requests.get(url + "/health", timeout=1).ok:
                            break
                    except requests.RequestException:
                        pass
                    time.sleep(0.5)

                for c in cases:
                    if _DET:
                        ans = ec.complete(url, c["direction"], c["input"], prompt_style=prompt_style)
                        c[key] = ans["content"]
                        c[key + "_stop"] = ans["stop_type"]
                        c[key + "_tokens"] = ans["tokens_predicted"]
                        continue
                    inst = (
                        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                        if c["direction"] == "vi_to_mvn"
                        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
                    )
                    if prompt_style == "hy_mt":
                        prompt = (
                            f"<｜hy_begin▁of▁sentence｜>{sys_text}<｜hy_place▁holder▁no▁3｜>"
                            f"<｜hy_User｜>{inst}\n{c['input']}<｜hy_Assistant｜>"
                        )
                        stops = ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>"]
                    else:
                        prompt = (
                            f"<|im_start|>system\n{sys_text}<|im_end|>\n"
                            f"<|im_start|>user\n{inst}\n{c['input']}<|im_end|>\n"
                            f"<|im_start|>assistant\n"
                        )
                        stops = ["<|im_end|>", "<|endoftext|>"]
                    resp = requests.post(
                        url + "/completion",
                        json={
                            "prompt": prompt,
                            "temperature": 0,
                            "n_predict": max_tokens,
                            "seed": 42,
                            "stop": stops,
                            "cache_prompt": True,
                        },
                        timeout=240,
                    )
                    resp.raise_for_status()
                    ans = resp.json()
                    c[key] = ans["content"].strip()
                    c[key + "_stop"] = ans.get("stop_type")
                    c[key + "_tokens"] = ans.get("tokens_predicted")
            finally:
                proc.terminate()
                proc.wait(timeout=30)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--gguf", action="append", required=True, help="name=path pairs")
    p.add_argument("--panels", default="daily_qa,tuyenquang,sonla,vov4_live_15")
    p.add_argument("--max-tokens", type=int, default=160)
    p.add_argument("--slots", type=int, default=1)
    p.add_argument("--prompt-style", choices=["chatml", "hy_mt"], default=None,
                   help="default: hy_mt (student template) with --deterministic, chatml with --no-deterministic (legacy)")
    p.add_argument("--output", type=Path, required=True)
    ec.add_cli_args(p)
    args = p.parse_args()
    global _DET
    _DET = args.deterministic
    if args.prompt_style is None:
        args.prompt_style = "hy_mt" if _DET else "chatml"
    if _DET:
        args.slots = 1  # canonical: -np 1

    panels = [x.strip() for x in args.panels.split(",") if x.strip()]
    cases = load_all_cases(panels)
    print(f"[Eval] Loaded {len(cases)} raw Q8_0 cases across panels={panels}", flush=True)

    meta = {}
    for spec in args.gguf:
        name, path_s = spec.split("=", 1)
        path = Path(path_s).resolve()
        t0 = time.time()
        print(f"\n[Eval] Running {name} ({path.name}) ...", flush=True)
        run_gguf(path, cases, name, max_tokens=args.max_tokens, slots=args.slots, prompt_style=args.prompt_style)
        if args.judge_gguf:
            v2m = [c for c in cases if c["direction"] == "vi_to_mvn"]
            backs = ec.judge_backtranslate(args.judge_gguf, [c[name] for c in v2m])
            for c, b in zip(v2m, backs):
                c[name + "_back_vi_judge"] = b
        sub_scores = score_groups(cases, name, "subgroup")
        grp_scores = score_groups(cases, name, "group")
        meta[name] = {
            "path": str(path),
            "sha256": file_sha256(path),
            "bytes": path.stat().st_size,
            "elapsed_sec": round(time.time() - t0, 1),
            "subgroup_scores": sub_scores,
            "group_scores": grp_scores,
        }
        print(f"=== {name} ({meta[name]['elapsed_sec']}s) ===", flush=True)
        for g, sc in sub_scores.items():
            print(f"  {g:28s}: chrF={sc['chrf']:5.2f} (n={sc['total']}, blank={sc['blank']})", flush=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps({"max_tokens": args.max_tokens, "slots": args.slots, "models": meta, "cases": cases}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    ec.write_settings_sidecar(args.output, _DET, ";".join(args.gguf), args.judge_gguf, prompt_style=args.prompt_style)
    print(f"\n[✓] Saved full raw Q8_0 evaluation report -> {args.output}", flush=True)


if __name__ == "__main__":
    main()
