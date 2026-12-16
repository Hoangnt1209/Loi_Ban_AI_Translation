#!/usr/bin/env python3
"""Run 3-Axis Evaluation on External Baseline (NLLB-200-600M) & Deployed Champion Q5_K_M (IJCNN 2027)."""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "paper_ijcnn2027/scripts"))
import eval_3axis_harness as h3  # noqa: E402

LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")
CHAMPION_GGUF = ROOT / "v29/hmong-hy-mt3-1.8b-v44_wise52-imatrix-q5_k_m.gguf"
OUT_JSON = ROOT / "paper_ijcnn2027/results/nllb_and_champion_3axis.json"

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)


def run_nllb_600m(auth) -> dict:
    model_id = "facebook/nllb-200-distilled-600M"
    print(f"\n[1/2] Loading {model_id} on CUDA BF16...", flush=True)
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id, torch_dtype=torch.bfloat16).to("cuda").eval()
    print(f"  Loaded in {time.time()-t0:.1f}s", flush=True)

    vi_id = tok.convert_tokens_to_ids("vie_Latn")
    hmn_id = tok.convert_tokens_to_ids("hmn_Latn")

    def translate_batch(items: list[tuple[str, str]], bs: int = 32) -> list[str]:
        outs = [""] * len(items)
        # Group by direction for clean forced_bos_token_id & src_lang
        for d, src_lang, bos_id in [("vi_to_mvn", "vie_Latn", hmn_id), ("mvn_to_vi", "hmn_Latn", vi_id)]:
            idxs = [i for i, (dd, _) in enumerate(items) if dd == d]
            if not idxs:
                continue
            tok.src_lang = src_lang
            for s in range(0, len(idxs), bs):
                sub_idxs = idxs[s : s + bs]
                texts = [items[i][1] for i in sub_idxs]
                enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=256).to("cuda")
                with torch.no_grad():
                    gen = model.generate(
                        **enc,
                        forced_bos_token_id=bos_id,
                        max_new_tokens=160,
                        do_sample=False,
                        num_beams=1,
                    )
                dec = tok.batch_decode(gen, skip_special_tokens=True)
                for idx, txt in zip(sub_idxs, dec):
                    outs[idx] = txt.strip()
        return outs

    t1 = time.time()
    res = h3.evaluate_model_3axis(
        name="NLLB-200-distilled-600M (vie_Latn <-> hmn_Latn)",
        translate_batch_fn=translate_batch,
        auth=auth,
        include_adv80=True,
        save_sent_scores=True,
    )
    res["elapsed_s"] = round(time.time() - t1, 1)
    del model
    torch.cuda.empty_cache()
    return res


def wait_server(port: int, timeout_s: int = 45) -> bool:
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            if urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).status == 200:
                return True
        except Exception:
            time.sleep(0.25)
    return False


def run_gguf_3axis(name: str, gguf_path: Path, auth, port: int = 18096) -> dict:
    print(f"\n[2/2] Evaluating GGUF {name} ({gguf_path.name}) via llama-server GPU...", flush=True)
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
                "cache_prompt": True,
            }
            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/completion",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))["content"].strip()

        def translate_batch(items: list[tuple[str, str]]) -> list[str]:
            return [translate_one(d, s) for d, s in items]

        t0 = time.time()
        res = h3.evaluate_model_3axis(
            name=name,
            translate_batch_fn=translate_batch,
            auth=auth,
            include_adv80=True,
            save_sent_scores=True,
        )
        res["elapsed_s"] = round(time.time() - t0, 1)
        res["gguf_size_mb"] = round(gguf_path.stat().st_size / (1024 * 1024), 1)
        return res
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


def print_summary(res: dict):
    a1 = res["axis1_orthographic"]
    a2 = res["axis2_phonological"]
    a3 = res["axis3_dialectal"]
    print(f"\n--- {res['model']} ({res.get('elapsed_s')}s) ---")
    print(
        f"  Axis 1 (Orthographic): Raw324 Macro12={a1['raw324_macro_avg12_chrf']:.2f} | "
        f"VI->MVN={a1['vi_to_mvn_chrf']:.2f} (BLEU {a1['vi_to_mvn_bleu']:.2f}) | "
        f"MVN->VI={a1['mvn_to_vi_chrf']:.2f} (BLEU {a1['mvn_to_vi_bleu']:.2f}) | "
        f"RPA->VI={a1['rpa_to_vi_chrf']:.2f} (BLEU {a1['rpa_to_vi_bleu']:.2f}) | "
        f"V->M RPA Leak={a1['v2m_rpa_leak_count']}/{a1['v2m_rpa_leak_total']} ({a1['v2m_rpa_leak_pct']:.2f}%)"
    )
    adv = a2["adversarial80"]
    print(
        f"  Axis 2 (Phonological): 1-Tone-Slip MVN->VI={a2['tone_slip_1_mvn_to_vi_chrf']:.2f} "
        f"(drop {a2['tone_slip_drop_vs_clean_mvn']:+.2f}) | "
        f"Adversarial80={adv['passed']}/{adv['total']} ({adv['pass_rate_pct']:.1f}%)"
    )
    print(
        f"  Axis 3 (Dialectal)   : VOV4(V->M/M->V/RPA)={a3['vov4_live_15_vi_to_mvn']['chrf']}/"
        f"{a3['vov4_live_15_mvn_to_vi']['chrf']}/{a3['vov4_live_15_rpa_to_vi']['chrf']} | "
        f"SonLa(M->V)={a3['sonla_mvn_to_vi']['chrf']} | TQ(M->V)={a3['tuyenquang_mvn_to_vi']['chrf']} | "
        f"Digits={res['digits_exact_match']['ok']}/{res['digits_exact_match']['total']} ({res['digits_exact_match']['pct']}%)"
    )


def main():
    auth = h3._load_auth()
    nllb_res = run_nllb_600m(auth)
    print_summary(nllb_res)

    champ_res = run_gguf_3axis("Hy-MT3-1.8B Asymmetric+Merged (Q5_K_M Champion)", CHAMPION_GGUF, auth)
    print_summary(champ_res)

    out = {"nllb_200_600m": nllb_res, "champion_q5_k_m": champ_res}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[✓] Saved -> {OUT_JSON}")


if __name__ == "__main__":
    main()
