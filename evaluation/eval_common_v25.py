#!/usr/bin/env python3
"""
V25 canonical, deterministic llama-server evaluation settings shared by ALL suite scripts.

Why: before V25 the 8 suites each used their own server flags and request payloads
(cache_prompt=True, -np auto, /v1/chat/completions + repeat_penalty 1.12, different n_predict
and stop lists). With cache_prompt=True the shared system-prompt prefix is re-used from a KV
cache computed in a different batch layout, so greedy outputs changed between reruns
(only ~55/72 outputs reproduced). Everything below removes those sources of drift.

Canonical settings (do not edit without bumping EVAL_SETTINGS_VERSION):
  * Endpoint  : POST /completion with the EXACT student template
                (hygiene_v23.format_hy18_prompt, identical to hygiene_v25.format_student_prompt)
  * Sampling  : temperature 0, top_k 1, top_p 1, min_p 0, seed 42, repeat_penalty 1.0
                (repeat_last_n 0), no presence/frequency/DRY penalties
  * Cache     : cache_prompt false per request, --cache-ram 0 on the server
  * Server    : -np 1, -c 4096, -b 512, -ub 512, -t 8, -tb 8, -ngl 0, -fa off
  * n_predict : n_predict_for(src) = min(512, max(96, 64 + 4 * n_words(src)))
  * Stops     : <｜hy_place▁holder▁no▁2｜>, <｜hy_place▁holder▁no▁8｜>, <｜hy_User｜>
  * History   : multi-turn context trimmed exactly like build_multiturn_corpus.trim_history
                (max 4 turns, ~250 approx tokens) and formatted by hygiene_v23.format_user_content.

Also provides a fixed-judge back-translation helper (--judge-gguf): the M->V back-translation
of each V->M output is produced by an independent, fixed model instead of the evaluated model.

CLI (add judge back-translations to EXISTING suite result JSONs without re-running the model):
  python -X utf8 evaluation/eval_common_v25.py judge --judge-gguf <judge.gguf> \
      --in evaluation/daily_qa_round/<suite>.json --out <suite>_judged.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package" / "g4_v23"))
import hygiene_v23 as _hyg  # noqa: E402  (frozen V23 prompt formatter == V25 student template)

EVAL_SETTINGS_VERSION = "v25.1"

LLAMA_SERVER = Path(
    os.environ.get(
        "MONGLINK_LLAMA_SERVER",
        str(Path(os.environ.get("TEMP", r"C:\Users\Admin\AppData\Local\Temp")) / "monglink-llama-server-b12816" / "llama-server.exe"),
    )
)

STOPS_HY = ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>", "<｜hy_User｜>"]
STOPS_CHATML = ["<|im_end|>", "<|endoftext|>"]

SERVER_FLAGS = [
    "-c", "4096",
    "-np", "1",
    "-b", "512",
    "-ub", "512",
    "-t", "8",
    "-tb", "8",
    "-ngl", "99",
    "-fa", "off",
    "--cache-ram", "0",
    "--seed", "42",
    "--temp", "0",
    "--top-k", "1",
    "--repeat-penalty", "1.0",
]

SAMPLING = {
    "temperature": 0.0,
    "top_k": 1,
    "top_p": 1.0,
    "min_p": 0.0,
    "typical_p": 1.0,
    "seed": 42,
    "repeat_penalty": 1.0,
    "repeat_last_n": 0,
    "presence_penalty": 0.0,
    "frequency_penalty": 0.0,
    "dry_multiplier": 0.0,
    "mirostat": 0,
    "cache_prompt": False,
    "n_probs": 0,
}

N_PREDICT_MIN = 96
N_PREDICT_MAX = 512


def n_predict_for(src: str) -> int:
    """Single n_predict policy for every suite: long enough for 90-word paragraphs, short enough to cap loops."""
    return int(min(N_PREDICT_MAX, max(N_PREDICT_MIN, 64 + 4 * len((src or "").split()))))


def estimate_history_tokens(history: list) -> int:
    words = sum(len(str(x[1]).split()) + len(str(x[2]).split()) + 7 for x in history)
    return int(words * 1.45) + 14


def trim_history(history: list | None, max_turns: int = 4, max_toks: int = 250) -> list:
    """Identical to g4_v23/build_multiturn_corpus.trim_history (training-time context window)."""
    h = list((history or [])[-max_turns:])
    while h and estimate_history_tokens(h) > max_toks:
        h.pop(0)
    return h


def format_prompt(direction: str, src: str, history: list | None = None, prompt_style: str = "hy_mt") -> str:
    if prompt_style == "chatml":
        if history:
            raise ValueError("chatml prompt style does not support history")
        inst = _hyg.INST_V2M if direction == "vi_to_mvn" else _hyg.INST_M2V
        return (
            f"<|im_start|>system\n{_hyg.SYS_PROMPT}<|im_end|>\n"
            f"<|im_start|>user\n{inst}\n{src}<|im_end|>\n<|im_start|>assistant\n"
        )
    return _hyg.format_hy18_prompt(direction, src, trim_history(history) if history else None)


def build_payload(prompt: str, n_predict: int, prompt_style: str = "hy_mt") -> dict:
    p = dict(SAMPLING)
    p["prompt"] = prompt
    p["n_predict"] = int(n_predict)
    p["stop"] = list(STOPS_CHATML if prompt_style == "chatml" else STOPS_HY)
    return p


def server_argv(gguf: str | Path, port: int, host: str = "127.0.0.1") -> list[str]:
    return [str(LLAMA_SERVER), "-m", str(gguf), "--host", host, "--port", str(port), *SERVER_FLAGS]


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _post_json(url: str, payload: dict, timeout: float = 600) -> dict:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_health(url: str, proc: subprocess.Popen | None = None, timeout: float = 180, log_path: Path | None = None) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        if proc is not None and proc.poll() is not None:
            tail = log_path.read_bytes()[-2000:].decode("utf-8", errors="replace") if log_path and log_path.exists() else ""
            raise RuntimeError(f"llama-server exited early (code {proc.returncode}):\n{tail}")
        try:
            with urllib.request.urlopen(url + "/health", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError(f"llama-server at {url} not healthy after {timeout}s")


def complete(url: str, direction: str, src: str, history: list | None = None, prompt_style: str = "hy_mt",
             n_predict: int | None = None) -> dict:
    """Canonical request. Returns {'content', 'stop_type', 'tokens_predicted', 'n_predict'}."""
    if not (src or "").strip():
        return {"content": "", "stop_type": "empty_src", "tokens_predicted": 0, "n_predict": 0}
    npred = n_predict if n_predict is not None else n_predict_for(src)
    prompt = format_prompt(direction, src, history, prompt_style)
    d = _post_json(url.rstrip("/") + "/completion", build_payload(prompt, npred, prompt_style))
    return {
        "content": (d.get("content") or "").strip(),
        "stop_type": d.get("stop_type"),
        "tokens_predicted": d.get("tokens_predicted"),
        "n_predict": npred,
    }


def translate(url: str, direction: str, src: str, history: list | None = None, prompt_style: str = "hy_mt") -> str:
    return complete(url, direction, src, history, prompt_style)["content"]


class LlamaServer:
    """Context manager launching llama-server with the canonical deterministic flags."""

    def __init__(self, gguf: str | Path, port: int | None = None, prompt_style: str = "hy_mt"):
        self.gguf = Path(gguf)
        self.port = port or free_port()
        self.url = f"http://127.0.0.1:{self.port}"
        self.prompt_style = prompt_style
        self.proc = None
        self._tmp = None

    def __enter__(self):
        if not LLAMA_SERVER.exists():
            raise FileNotFoundError(f"llama-server not found: {LLAMA_SERVER}")
        self._tmp = tempfile.TemporaryDirectory(prefix="eval-v25-")
        self.log_path = Path(self._tmp.name) / "srv.log"
        self._log = self.log_path.open("wb")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.proc = subprocess.Popen(server_argv(self.gguf, self.port), stdout=self._log, stderr=self._log, creationflags=flags)
        wait_health(self.url, self.proc, log_path=self.log_path)
        return self

    def complete(self, direction: str, src: str, history: list | None = None) -> dict:
        return complete(self.url, direction, src, history, self.prompt_style)

    def translate(self, direction: str, src: str, history: list | None = None) -> str:
        return self.complete(direction, src, history)["content"]

    def __exit__(self, *exc):
        try:
            if self.proc is not None and self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait(timeout=10)
        finally:
            try:
                self._log.close()
            except Exception:
                pass
            try:
                self._tmp.cleanup()
            except Exception:
                pass
        return False


def judge_backtranslate(judge_gguf: str | Path, mvn_texts: list[str]) -> list[str]:
    """Back-translate MVN -> VI with a FIXED judge model (standalone, no history). Deduplicates inputs."""
    uniq = list(dict.fromkeys(t for t in mvn_texts if (t or "").strip()))
    cache: dict[str, str] = {}
    if uniq:
        with LlamaServer(judge_gguf) as srv:
            for t in uniq:
                cache[t] = srv.translate("mvn_to_vi", t)
    return [cache.get(t, "") for t in mvn_texts]


def add_cli_args(ap: argparse.ArgumentParser) -> None:
    ap.add_argument(
        "--deterministic", action=argparse.BooleanOptionalAction, default=True,
        help="Use eval_common_v25 canonical server flags + payload (default ON; --no-deterministic = legacy behaviour).",
    )
    ap.add_argument(
        "--judge-gguf", type=str, default=None,
        help="Optional FIXED judge GGUF: back-translates every V->M output into 'back_vi_judge'.",
    )


def file_sha256(path: Path, limit: int | None = None) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        read = 0
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
            read += len(chunk)
            if limit and read >= limit:
                break
    return h.hexdigest()


def settings_snapshot(deterministic: bool, gguf: str | Path | None = None, judge_gguf: str | Path | None = None,
                      prompt_style: str = "hy_mt") -> dict:
    return {
        "eval_settings_version": EVAL_SETTINGS_VERSION,
        "deterministic": bool(deterministic),
        "prompt_style": prompt_style,
        "llama_server": str(LLAMA_SERVER),
        "server_flags": SERVER_FLAGS if deterministic else "legacy (script-specific)",
        "sampling": SAMPLING if deterministic else "legacy (script-specific)",
        "stops": STOPS_CHATML if prompt_style == "chatml" else STOPS_HY,
        "n_predict_policy": f"min({N_PREDICT_MAX}, max({N_PREDICT_MIN}, 64 + 4*n_words(src)))" if deterministic else "legacy",
        "gguf": str(gguf) if gguf else None,
        "judge_gguf": str(judge_gguf) if judge_gguf else None,
        "judge_gguf_sha256_first64mb": file_sha256(Path(judge_gguf), 64 << 20) if judge_gguf and Path(judge_gguf).exists() else None,
        "created": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def write_settings_sidecar(out_path: str | Path, deterministic: bool, gguf=None, judge_gguf=None, prompt_style: str = "hy_mt") -> Path:
    """Writes <out>.eval_settings.json next to the suite output (suite JSON schema stays unchanged)."""
    out_path = Path(out_path)
    side = out_path.with_name(out_path.name + ".eval_settings.json")
    side.write_text(json.dumps(settings_snapshot(deterministic, gguf, judge_gguf, prompt_style), ensure_ascii=False, indent=2), encoding="utf-8")
    return side


# ---------------------------------------------------------------------------------------------
# Generic V->M row discovery (used by the judge CLI on existing result files)
# ---------------------------------------------------------------------------------------------
def iter_v2m_slots(data):
    """
    Yields (container_dict, mvn_text, out_key) for every V->M output in any suite JSON layout:
      * police/field40/redteam/user30/hackathon/blind100 rows: {'vi','mvn','back_vi'} -> 'back_vi_judge'
      * raw (eval_v4_raw_q8): cases with direction vi_to_mvn, per model key k -> f'{k}_back_vi_judge'
      * multiturn100: results rows with direction vi_to_mvn -> 'back_vi_judge' (from 'hyp')
    """
    if isinstance(data, dict) and "models" in data and "cases" in data:
        for c in data["cases"]:
            if c.get("direction") != "vi_to_mvn":
                continue
            for k in data["models"]:
                if k in c:
                    yield c, c[k], f"{k}_back_vi_judge"
        return
    if isinstance(data, dict) and "results" in data and isinstance(data["results"], list):
        for r in data["results"]:
            if r.get("direction") == "vi_to_mvn":
                yield r, r.get("hyp", ""), "back_vi_judge"
        return

    def walk(o):
        if isinstance(o, dict):
            if "vi" in o and "mvn" in o and "back_vi" in o:
                yield o, o["mvn"], "back_vi_judge"
                return
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)

    yield from walk(data)


def add_judge_to_data(data, judge_gguf: str | Path) -> int:
    slots = list(iter_v2m_slots(data))
    outs = judge_backtranslate(judge_gguf, [s[1] for s in slots])
    for (container, _, key), back in zip(slots, outs):
        container[key] = back
    return len(slots)


def _cli():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("judge", help="Add fixed-judge back-translations to existing suite result JSON(s).")
    j.add_argument("--judge-gguf", required=True)
    j.add_argument("--in", dest="inp", action="append", required=True)
    j.add_argument("--out", action="append", default=None, help="Output path per --in (default: <in>.judged.json)")
    s = sub.add_parser("settings", help="Print canonical settings as JSON.")
    s.add_argument("--gguf", default=None)
    args = ap.parse_args()
    if args.cmd == "settings":
        print(json.dumps(settings_snapshot(True, args.gguf), ensure_ascii=False, indent=2))
        return
    outs = args.out or []
    for i, inp in enumerate(args.inp):
        src = Path(inp)
        dst = Path(outs[i]) if i < len(outs) else src.with_name(src.stem + ".judged.json")
        data = json.loads(src.read_text(encoding="utf-8"))
        n = add_judge_to_data(data, args.judge_gguf)
        dst.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        write_settings_sidecar(dst, True, None, args.judge_gguf)
        print(f"[judge] {src.name}: {n} V->M outputs back-translated by {Path(args.judge_gguf).name} -> {dst}", flush=True)


if __name__ == "__main__":
    _cli()
