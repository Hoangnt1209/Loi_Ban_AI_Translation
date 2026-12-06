"""Official interactive & single-shot CLI translator for any Lời Bản Hy-MT3 GGUF (zero hardcoding)."""
import argparse, json, os, subprocess, sys, time, urllib.request

LLAMA_SERVER = os.path.expandvars(r"%TEMP%\monglink-llama-server-b12816\llama-server.exe")
DEFAULT_GGUF = r"monglink_v23\hmong-hy-mt3-1.8b-v28_v23_lin35_lora-imatrix-q5_k_m.gguf"

BOS = "<｜hy_begin▁of▁sentence｜>"
SYS = "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
SYS_END = "<｜hy_place▁holder▁no▁3｜>"
USR = "<｜hy_User｜>"
AST = "<｜hy_Assistant｜>"
EOS = "<｜hy_place▁holder▁no▁2｜>"

def fmt_prompt(direction: str, src: str) -> str:
    if direction == "vi_to_mvn":
        inst = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
    else:
        inst = "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    return f"{BOS}{SYS}{SYS_END}{USR}{inst}\n{src}{AST}"

def query(port: int, prompt: str, n_pred: int = 220) -> str:
    body = json.dumps({
        "prompt": prompt,
        "n_predict": n_pred,
        "temperature": 0.0,
        "top_k": 1,
        "top_p": 1.0,
        "repeat_penalty": 1.0,
        "seed": 42,
        "stop": [EOS, "<｜hy_place▁holder▁no▁8｜>", USR],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/completion",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8")).get("content", "").strip()

def main():
    ap = argparse.ArgumentParser(description="Lời Bản Official CLI Translator (pure GGUF inference)")
    ap.add_argument("--gguf", default=DEFAULT_GGUF, help="Path to Hy-MT3 GGUF model")
    ap.add_argument("--dir", choices=["vi_to_mvn", "mvn_to_vi"], default="vi_to_mvn")
    ap.add_argument("--text", default=None, help="Single sentence to translate (omit for interactive REPL)")
    ap.add_argument("--no-back", action="store_true", help="Disable M->V back-translation on V->M")
    ap.add_argument("--port", type=int, default=8099)
    ap.add_argument("--ngl", type=int, default=99, help="GPU layers (0 for CPU-only)")
    args = ap.parse_args()

    if not os.path.exists(args.gguf):
        print(f"ERROR: GGUF not found: {args.gguf}", file=sys.stderr)
        sys.exit(1)

    proc = subprocess.Popen(
        [LLAMA_SERVER, "-m", args.gguf, "--port", str(args.port), "-c", "2048", "-ngl", str(args.ngl), "-fa", "off"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(80):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{args.port}/health", timeout=1)
                break
            except Exception:
                time.sleep(0.25)

        def run_one(d: str, s: str):
            t0 = time.perf_counter()
            out = query(args.port, fmt_prompt(d, s))
            ms = (time.perf_counter() - t0) * 1000
            print(f"OUT ({ms:.0f}ms): {out}")
            if d == "vi_to_mvn" and not args.no_back:
                back = query(args.port, fmt_prompt("mvn_to_vi", out))
                print(f"BACK-VI   : {back}")

        if args.text:
            run_one(args.dir, args.text)
            return

        d = args.dir
        print(f"=== LỜI BẢN CLI ({os.path.basename(args.gguf)}) ===")
        print("Commands: /v2m (Việt->Mông), /m2v (Mông MVN/RPA->Việt), /q (quit)")
        while True:
            try:
                line = input(f"\n[{d}] > ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not line or line in ("/q", "/quit", "exit"):
                break
            if line == "/v2m":
                d = "vi_to_mvn"
                print("Switched -> Việt -> Mông MVN")
                continue
            if line == "/m2v":
                d = "mvn_to_vi"
                print("Switched -> Mông (MVN/RPA) -> Việt")
                continue
            run_one(d, line)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    main()
