"""Evaluate both actual Q8 GGUFs with the same llama.cpp runtime and greedy decoding."""

import argparse, concurrent.futures, hashlib, json, os, socket, subprocess, sys, tempfile, time
from pathlib import Path
import requests
from peft import PeftModel
from transformers import AutoTokenizer
from stage1_published_base import HERE, PACKAGE, read, system_prompt, scores, load_base

D = HERE / "daily_qa_round"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def evaluate(model, cases, key, work, max_tokens=80, system_text=None, slots=8):
    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    with (work / (key + ".log")).open("wb") as log:
        proc = subprocess.Popen(
            [
                str(exe),
                "-m",
                str(model),
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "-c",
                str(1024 * slots),
                "-np",
                str(slots),
                "-t",
                "8",
                "-tb",
                "12",
            ],
            stdout=log,
            stderr=log,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            for _ in range(120):
                if proc.poll() is not None:
                    raise RuntimeError((work / (key + ".log")).read_bytes()[-2000:])
                try:
                    if requests.get(url + "/health", timeout=1).ok:
                        break
                except requests.RequestException:
                    pass
                time.sleep(0.5)

            def answer(r):
                inst = (
                    "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                    if r["direction"] == "vi_to_mvn"
                    else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
                )
                system = system_prompt() if system_text is None else system_text
                prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{inst}\n{r['input']}<|im_end|>\n<|im_start|>assistant\n"
                resp = requests.post(
                    url + "/completion",
                    json=dict(
                        prompt=prompt,
                        temperature=0,
                        n_predict=max_tokens,
                        seed=42,
                        stop=["<|im_end|>", "<|endoftext|>"],
                        cache_prompt=True,
                    ),
                    timeout=240,
                )
                resp.raise_for_status()
                answer = resp.json()
                return (
                    answer["content"].strip(),
                    answer["stop_type"],
                    answer["tokens_predicted"],
                )

            with concurrent.futures.ThreadPoolExecutor(max_workers=slots) as pool:
                for r, val in zip(cases, pool.map(answer, cases)):
                    r[key], r[key + "_stop"], r[key + "_tokens"] = val
        finally:
            proc.terminate()
            proc.wait(timeout=30)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("arm")
    p.add_argument("--max-tokens", type=int, default=80)
    p.add_argument("--slots", type=int, choices=(1, 8), default=8)
    p.add_argument("--dialogue-panel",action="store_true",help="Run the service, daily and calendar groups from an archived trial.")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--sonla", action="store_true")
    source.add_argument("--tuyenquang", action="store_true")
    source.add_argument("--trial-dir",type=Path,help="Compare an archived BF16 trial adapter and its exact development panel against the deployment Q8.")
    args = p.parse_args()
    arm = args.arm
    suffix = "" if arm == "service" else "_" + arm
    suffix += "" if args.max_tokens == 80 else "_" + str(args.max_tokens)
    output = D / f"q8_results{suffix}.json"
    base = Path(os.environ["TEMP"]) / "monglink-sailor2-attention-blend-hf"
    if arm in {"v37_service", "v37_vov_replay", "v37_vov_matched"}:
        base = Path(read(D / "v37_bf16.json")["base"])
    current = PACKAGE / "models/gguf/hmong-sailor2-1b-attention-merge-q8_0.gguf"
    cases = [
        {k: r[k] for k in ("id", "group", "direction", "input", "reference")}
        for r in read(D / "results.json")["cases"]
    ]
    adapter = D / ("adapter_" + arm)
    if args.trial_dir:
        if sha(base/"model.safetensors")!=read(args.trial_dir/"manifest.json")["base_sha256"]:
            raise ValueError("Trial and merge base weights differ")
        adapter = args.trial_dir/("adapter_"+arm)
        cases=[{k:r[k] for k in ("id","group","direction","input","reference")}
               for r in read(args.trial_dir/(arm+".json"))["cases"]]
        output=args.trial_dir/f"q8_{arm}_{args.max_tokens}.json"
    elif args.sonla:
        from sonla_written_probe import cases as source_cases
        cases = source_cases()
        output = D / f"sonla_{arm}_q8_{args.max_tokens}.json"
    elif args.tuyenquang:
        from screen_tuyenquang_dialogues import cases as source_cases
        cases = source_cases()
        output = D / f"tuyenquang_{arm}_q8_{args.max_tokens}.json"
    if args.slots != 8:
        output = output.with_stem(output.stem + f"_slots{args.slots}")
    if args.dialogue_panel:
        if not args.trial_dir:
            p.error("--dialogue-panel requires --trial-dir")
        cases=[r for r in cases if r["group"].split("/")[0] in {"service","daily","calendar"}]
        output=output.with_stem(output.stem+"_dialogue")
    with tempfile.TemporaryDirectory(prefix="daily-qa-q8-") as tmp:
        work = Path(tmp)
        hf = work / "hf"
        model = PeftModel.from_pretrained(
            load_base(base), adapter
        ).merge_and_unload()
        model.save_pretrained(hf)
        AutoTokenizer.from_pretrained(base, local_files_only=True).save_pretrained(hf)
        del model
        converter = (
            Path(os.environ["TEMP"])
            / "monglink-llama-cpp-converter/convert_hf_to_gguf.py"
        )
        candidate = work / "candidate.gguf"
        subprocess.run(
            [
                sys.executable,
                str(converter),
                str(hf),
                "--outtype",
                "q8_0",
                "--outfile",
                str(candidate),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        meta = {}
        for key, path in [("current", current), (arm, candidate)]:
            meta[key] = dict(sha256=sha(path), bytes=path.stat().st_size)
            evaluate(path, cases, key, work, args.max_tokens, slots=args.slots)
            meta[key]["scores"] = scores(cases, key)
            print(key, meta[key]["scores"], flush=True)
            output.write_text(
                json.dumps(
                    dict(max_tokens=args.max_tokens, slots=args.slots, models=meta, cases=[
                        {k:v for k,v in r.items() if k not in ("input","reference")} for r in cases
                    ] if args.sonla or args.tuyenquang else cases),
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf8",
            )


if __name__ == "__main__":
    main()
