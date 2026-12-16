#!/usr/bin/env python3
"""Controlled Importance-Matrix-Guided GGUF Quantization Study (A4, IJCNN 2027).

Compares 7 controlled quantization variants from the EXACT same BF16/F16 weights (`v29_final_sft_best`):
  1. F16 Reference (GGUF F16)
  2. Q5_K_M Uncalibrated
  3. Q5_K_M Plain-Text imatrix (240 dev pairs, no chat template)
  4. Q5_K_M Chat-Template imatrix (EXACT same 240 dev pairs, student chat template)
  5. Q4_K_M Uncalibrated
  6. Q4_K_M Plain-Text imatrix
  7. Q4_K_M Chat-Template imatrix

Explicitly logs llama.cpp tensor coverage (confirming supported quantizable tensors vs skipped
`output.weight`/`token_embd.weight`), enforces `tokenizer.ggml.eos_token_id = 120020`, evaluates
all 7 models on the exact 3-Axis Benchmark + Adversarial80 + PoliceField24 round-trip + throughput
(prefill ms, decode tok/s, GGUF size MB), and deletes all temporary F16/quant GGUFs on exit.
Saves `paper_ijcnn2027/results/imatrix_quant_a4.json`.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))
sys.path.insert(0, str(ROOT / "paper_ijcnn2027/scripts"))

import eval_3axis_harness as h3  # noqa: E402
import hygiene_v25 as hyg  # noqa: E402

BASE_MODEL_DIR = Path(
    r"C:\Users\Admin\.cache\huggingface\hub\models--tencent--Hy-MT3-1.8B\snapshots\3e6f986e50bc409f31168973183bf653b236174d"
)
CKPT_V29 = ROOT / "v29/v29_final_sft_best.safetensors"
DEV_V28 = ROOT / "qwen25_hmong_mvn_package/data_v28_master/dev_v28_master.jsonl"
OUT_JSON = ROOT / "paper_ijcnn2027/results/imatrix_quant_a4.json"

CONVERT_DIR = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-cpp-converter-clean")
CONVERT_PY = CONVERT_DIR / "convert_hf_to_gguf.py"
SET_META_PY = CONVERT_DIR / "gguf-py/gguf/scripts/gguf_set_metadata.py"
LLAMA_IMATRIX = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-imatrix.exe")
LLAMA_QUANT = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-quantize.exe")
LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)


def run_cmd(cmd: list[str], label: str, cwd: Path | None = None) -> str:
    import os
    env = os.environ.copy()
    gguf_py = str(CONVERT_DIR / "gguf-py")
    env["PYTHONPATH"] = gguf_py + os.pathsep + str(CONVERT_DIR) + os.pathsep + env.get("PYTHONPATH", "")
    print(f"  [cmd] {label}: {' '.join(cmd[:6])}...", flush=True)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(cwd) if cwd else None, env=env)
    if p.returncode != 0:
        raise RuntimeError(f"{label} failed (rc={p.returncode}):\n{p.stderr[-1500:]}")
    return (p.stdout or "") + "\n" + (p.stderr or "")


def build_matched_calib_files(tmp_dir: Path) -> tuple[Path, Path, dict]:
    """Build matched 240-pair Plain-Text vs Chat-Template calibration files from disjoint dev set."""
    rows_v2m, rows_m2v, rows_rpa = [], [], []
    with DEV_V28.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            sh = r.get("src_shard", "")
            if sh == "s8d_rpa_input_m2v_only" and len(rows_rpa) < 40:
                rows_rpa.append(r)
            elif r["direction"] == "vi_to_mvn" and len(rows_v2m) < 100:
                rows_v2m.append(r)
            elif r["direction"] == "mvn_to_vi" and len(rows_m2v) < 100:
                rows_m2v.append(r)
            if len(rows_v2m) >= 100 and len(rows_m2v) >= 100 and len(rows_rpa) >= 40:
                break
    selected = rows_v2m + rows_m2v + rows_rpa

    plain_lines = []
    chat_lines = []
    for r in selected:
        parsed = hyg.parse_training_row(r)
        if not parsed:
            continue
        vi, mvn, d = parsed["vi"], parsed["mvn"], parsed["direction"]
        if d == "vi_to_mvn":
            plain_lines.append(f"{vi}\n{mvn}")
        else:
            plain_lines.append(f"{mvn}\n{vi}")
        chat_lines.append(r["prompt"] + r["completion"])

    plain_path = tmp_dir / "calib_plain_240.txt"
    chat_path = tmp_dir / "calib_chat_240.txt"
    plain_path.write_text("\n\n".join(plain_lines), encoding="utf-8")
    chat_path.write_text("\n".join(chat_lines), encoding="utf-8")

    stats = {
        "n_pairs": len(plain_lines),
        "n_v2m": len(rows_v2m),
        "n_m2v": len(rows_m2v),
        "n_rpa_m2v": len(rows_rpa),
        "plain_chars": len(plain_path.read_text(encoding="utf-8")),
        "chat_chars": len(chat_path.read_text(encoding="utf-8")),
    }
    return plain_path, chat_path, stats


def wait_server(port: int, timeout_s: int = 45) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
                return True
        except Exception:
            time.sleep(0.25)
    return False


def eval_gguf_variant(name: str, gguf_path: Path, auth, port: int = 18098) -> dict:
    print(f"\n--- [A4] Evaluating {name} ({gguf_path.stat().st_size / (1024**2):.1f} MB) ---", flush=True)
    proc = subprocess.Popen(
        [
            str(LLAMA_SERVER),
            "-m", str(gguf_path),
            "--host", "127.0.0.1",
            "--port", str(port),
            "-ngl", "99",
            "-c", "1024",
            "--no-webui",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        assert wait_server(port), f"llama-server failed to start for {gguf_path}"
        prefill_ms_list = []
        decode_tps_list = []

        def translate_one(d: str, src: str) -> str:
            inst = (
                "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                if d == "vi_to_mvn"
                else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
            )
            prompt = (
                f"<｜hy_begin▁of▁sentence｜>{SYS_PROMPT}"
                f"<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>"
            )
            payload = {
                "prompt": prompt,
                "temperature": 0.0,
                "n_predict": 200,
                "seed": 42,
                "stop": ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>"],
                "cache_prompt": False,
            }
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/completion",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                js = json.loads(resp.read().decode("utf-8"))
            tm = js.get("timings") or {}
            if tm.get("prompt_ms"):
                prefill_ms_list.append(float(tm["prompt_ms"]))
            if tm.get("predicted_per_second"):
                decode_tps_list.append(float(tm["predicted_per_second"]))
            return js["content"].strip()

        t0 = time.time()
        res = h3.evaluate_model_3axis(
            name=name,
            translate_batch_fn=lambda items: [translate_one(d, s) for d, s in items],
            auth=auth,
            include_adv80=True,
            save_sent_scores=True,
        )
        res["gguf_size_mb"] = round(gguf_path.stat().st_size / (1024 * 1024), 1)
        res["elapsed_s"] = round(time.time() - t0, 1)
        res["gpu_mean_prefill_ms"] = round(sum(prefill_ms_list) / max(1, len(prefill_ms_list)), 2)
        res["gpu_mean_decode_tps"] = round(sum(decode_tps_list) / max(1, len(decode_tps_list)), 1)
        a1 = res["axis1_orthographic"]
        a2 = res["axis2_phonological"]
        print(
            f"  [{name}] {res['gguf_size_mb']:.1f} MB | Macro12={a1['raw324_macro_avg12_chrf']:.2f} | "
            f"V->M={a1['vi_to_mvn_chrf']:.2f} | M->V={a1['mvn_to_vi_chrf']:.2f} | "
            f"RPA->V={a1['rpa_to_vi_chrf']:.2f} | Adv80={a2['adversarial80']['passed']}/80 | "
            f"RPA_Leak={a1['v2m_rpa_leak_pct']:.1f}% | prefill={res['gpu_mean_prefill_ms']}ms | dec={res['gpu_mean_decode_tps']} tok/s",
            flush=True,
        )
        return res
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


def main():
    auth = h3._load_auth()
    tmp_root = Path(tempfile.mkdtemp(prefix="ijcnn_a4_quant_"))
    print(f"[A4] Working in temporary directory: {tmp_root}", flush=True)
    try:
        # 1. Stage lightweight HF folder pointing to base config/tokenizer + v29_final_sft_best.safetensors
        hf_stage = tmp_root / "hf_v29"
        hf_stage.mkdir()
        for fn in BASE_MODEL_DIR.iterdir():
            if fn.is_file() and not fn.name.endswith(".safetensors"):
                shutil.copy2(fn, hf_stage / fn.name)
        shutil.copy2(CKPT_V29, hf_stage / "model.safetensors")

        # 2. Convert HF -> F16 GGUF once & enforce EOS=120020
        f16_gguf = tmp_root / "v29_tmp_f16.gguf"
        run_cmd([sys.executable, str(CONVERT_PY), str(hf_stage), "--outfile", str(f16_gguf), "--outtype", "f16"], "convert_hf_to_gguf (F16)")
        run_cmd([sys.executable, str(SET_META_PY), str(f16_gguf), "tokenizer.ggml.eos_token_id", "120020", "--force"], "set EOS 120020 on F16")

        # Free copied safetensors right away
        shutil.rmtree(hf_stage, ignore_errors=True)

        # 3. Build matched calibration files & compute imatrix_plain / imatrix_chat
        plain_txt, chat_txt, calib_stats = build_matched_calib_files(tmp_root)
        imat_plain = tmp_root / "imatrix_plain.dat"
        imat_chat = tmp_root / "imatrix_chat.dat"

        log_plain = run_cmd(
            [str(LLAMA_IMATRIX), "-m", str(f16_gguf), "-f", str(plain_txt), "-o", str(imat_plain), "-ngl", "99", "-c", "512", "--chunks", "40"],
            "llama-imatrix (plain-text)",
        )
        log_chat = run_cmd(
            [str(LLAMA_IMATRIX), "-m", str(f16_gguf), "-f", str(chat_txt), "-o", str(imat_chat), "-ngl", "99", "-c", "512", "--chunks", "40"],
            "llama-imatrix (chat-template)",
        )

        # 4. Quantize all 6 controlled variants + enforce EOS=120020
        variants = [("F16_Reference", f16_gguf)]
        quant_logs = {}
        for qtype in ("Q5_K_M", "Q4_K_M"):
            for mode, imat in [("Uncalibrated", None), ("PlainText_imatrix", imat_plain), ("ChatTemplate_imatrix", imat_chat)]:
                vname = f"{qtype}_{mode}"
                out_g = tmp_root / f"v29_{vname}.gguf"
                cmd = [str(LLAMA_QUANT)]
                if imat is not None:
                    cmd += ["--imatrix", str(imat)]
                cmd += [str(f16_gguf), str(out_g), qtype]
                qlog = run_cmd(cmd, f"quantize {vname}")
                run_cmd([sys.executable, str(SET_META_PY), str(out_g), "tokenizer.ggml.eos_token_id", "120020", "--force"], f"set EOS 120020 ({vname})")
                # Record tensor coverage summary lines (output.weight / token_embd.weight vs imatrix tensors)
                not_used = [ln.strip() for ln in qlog.splitlines() if "not found" in ln or "output.weight" in ln or "token_embd" in ln or "imatrix" in ln.lower()]
                quant_logs[vname] = not_used[:12]
                variants.append((vname, out_g))

        # 5. Evaluate all 7 variants on identical 3-Axis Benchmark + Adversarial80
        results = {}
        for vname, gpath in variants:
            results[vname] = eval_gguf_variant(vname, gpath, auth)

        payload = {
            "source_checkpoint": str(CKPT_V29.name),
            "calibration_stats": calib_stats,
            "tensor_coverage_notes": quant_logs,
            "variants": results,
        }
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n[✓] A4 Controlled Quantization Study Complete -> {OUT_JSON}")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
        print(f"[✓] Cleaned up temporary directory {tmp_root}", flush=True)


if __name__ == "__main__":
    main()
