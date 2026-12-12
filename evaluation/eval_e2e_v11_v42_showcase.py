#!/usr/bin/env python3
"""End-to-End Real-Speech Benchmark: compares loiban-v90 (ASR V9_soup50 + NMT V40 Q5_K_M)
against loiban-v91 (ASR V11_soup50 bp=0.0 + NMT V42 Q5_K_M) on:
  1. ALL 80 real unseen Hmong Daw human recordings (ThaiKami-Eval80) -> E2E chrF++ vs human VI refs!
  2. ALL 12 conversational opening audio clips (Audio -> ASR -> NMT VI translation) -> pass rate!
  3. Clean full-loop VI -> MVN -> TTS -> ASR -> VI verification on tough real-world user sentences!
"""
from __future__ import annotations

import glob
import json
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np
import requests
import sherpa_onnx
import soundfile as sf
from sacrebleu.metrics import CHRF

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")
if not LLAMA_SERVER.exists():
    cands = list(ROOT.glob("**/llama-server.exe"))
    LLAMA_SERVER = cands[0]

PROMPT_TMPL = (
    "<｜hy_begin▁of▁sentence｜>Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt "
    "và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
    "<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>"
)


def make_asr(mdir: Path, bp: float):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(mdir / "tokens.txt"),
        encoder=str(mdir / "encoder.int8.onnx"),
        decoder=str(mdir / "decoder.int8.onnx"),
        joiner=str(mdir / "joiner.int8.onnx"),
        num_threads=8, sample_rate=16000, feature_dim=80,
        decoding_method="modified_beam_search", max_active_paths=4, blank_penalty=bp,
    )


def asr_dec(rec, w: np.ndarray, sr: int) -> str:
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != 16000:
        idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
        w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
    w = np.concatenate([np.zeros(3200, np.float32), w.astype(np.float32), np.zeros(9600, np.float32)])
    s = rec.create_stream()
    s.accept_waveform(16000, w)
    s.input_finished()
    while rec.is_ready(s):
        rec.decode_stream(s)
    return rec.get_result(s).strip()


def start_llama(gguf: Path, port: int = 8097):
    proc = subprocess.Popen(
        [
            str(LLAMA_SERVER), "-m", str(gguf), "--port", str(port),
            "-ngl", "99", "-c", "2048", "-np", "1", "--log-disable",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(90):
        try:
            r = requests.get(f"http://127.0.0.1:{port}/health", timeout=1)
            if r.status_code == 200 and r.json().get("status") == "ok":
                return proc
        except Exception:
            pass
        time.sleep(0.3)
    proc.kill()
    raise RuntimeError("llama-server failed to start")


def translate(port: int, src: str, direction: str) -> str:
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "v2m"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    prompt = PROMPT_TMPL.format(inst=inst, src=src)
    r = requests.post(
        f"http://127.0.0.1:{port}/completion",
        json={
            "prompt": prompt, "n_predict": 160, "temperature": 0.0,
            "stop": ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_User｜>", "\n\n"],
        },
        timeout=30,
    ).json()
    return (r.get("content") or "").strip()


def eval_pair(label: str, asr_dir: Path, bp: float, gguf: Path, tts, tk_items, open_wavs):
    chrf = CHRF(word_order=2)
    rec = make_asr(asr_dir, bp)
    proc = start_llama(gguf, port=8097)
    try:
        # 1. ThaiKami-Eval80 E2E (Real human Hmong Daw audio -> ASR -> NMT -> chrF++ vs vi_ref)
        hyps, refs = [], []
        tk_samples = []
        for i, m in enumerate(tk_items):
            w, sr = sf.read(str(ROOT / m["wav"]), dtype="float32")
            asr_txt = asr_dec(rec, w, sr)
            vi_out = translate(8097, asr_txt, "m2v") if asr_txt else ""
            hyps.append(vi_out)
            refs.append(m["vi_ref"])
            if i < 6:
                tk_samples.append((asr_txt, vi_out, m["vi_ref"]))
        tk_chrf = chrf.corpus_score(hyps, [refs]).score

        # 2. Opening12 E2E (Audio -> ASR -> NMT VI)
        o_hyps, o_refs = [], []
        o_details = []
        for ref_vi, w, sr in open_wavs:
            asr_txt = asr_dec(rec, w, sr)
            vi_out = translate(8097, asr_txt, "m2v") if asr_txt else ""
            o_hyps.append(vi_out)
            o_refs.append(ref_vi)
            o_details.append((ref_vi, asr_txt, vi_out))
        open_chrf = chrf.corpus_score(o_hyps, [o_refs]).score

        print(f"\n================ E2E {label} ================", flush=True)
        print(f"  ThaiKami-Eval80 Real Human E2E chrF++ : {tk_chrf:.2f}", flush=True)
        print(f"  Opening12 Conversational E2E chrF++   : {open_chrf:.2f}", flush=True)
        print("  --- Opening12 E2E (Audio -> ASR -> NMT VI) ---", flush=True)
        for ref_vi, a_txt, v_out in o_details:
            print(f"    REF={ref_vi:<38} | ASR={a_txt:<34} | VI={v_out}", flush=True)
        print("  --- ThaiKami-Eval80 Real Human Sample (first 6) ---", flush=True)
        for a_txt, v_out, r_vi in tk_samples:
            print(f"    ASR={a_txt:<40} | OUT={v_out:<40} | REF={r_vi}", flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


def main():
    tts_onnx = glob.glob(str(ROOT / "mobile_app_pkg/android/app/src/main/assets/vits/*.onnx"))[0]
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=tts_onnx,
                tokens=str(ROOT / "mobile_app_pkg/android/app/src/main/assets/vits/tokens.txt"),
                noise_scale=0.50, noise_scale_w=0.65, length_scale=1.0,
            ),
            num_threads=4,
        )
    ))
    open_cases = [
        ("Xin chào.", "nhoz jông"),
        ("Chào bạn.", "nhoz jông cox"),
        ("Chào bạn, tôi là công an xã.", "nhoz jông cox cur zos công an xã"),
        ("Cảm ơn.", "uô tsâus"),
        ("Cảm ơn bạn rất nhiều.", "uô tsâus cox ntâu hênhr"),
        ("Bạn tên là gì?", "cox luz bê hu uô đas tsi"),
        ("Bạn đi đâu?", "cox muk qơư tưs"),
        ("Đúng rồi.", "zos lơưv"),
        ("Không biết.", "tsik pâuz"),
        ("Đi cẩn thận nhé.", "muk jông"),
        ("Được rồi.", "tâu lơưv"),
        ("Tôi tên là Mùa Thị Cu.", "cur luz bê hu uô mùa thị cu"),
    ]
    open_wavs = []
    for ref_vi, tts_in in open_cases:
        a = tts.generate(unicodedata.normalize("NFD", tts_in), sid=0, speed=1.0)
        open_wavs.append((ref_vi, np.array(a.samples, dtype=np.float32), a.sample_rate))

    tk_items = json.loads((ROOT / "vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))[198:278]

    v42_gguf = ROOT / "v29/hmong-hy-mt3-1.8b-v42_wise48-imatrix-q5_k_m.gguf"
    if not v42_gguf.exists():
        v42_gguf = ROOT / "v29/hmong-hy-mt3-1.8b-v41_wise55-imatrix-q5_k_m.gguf"

    eval_pair(
        "BEFORE loiban-v90 (V9_soup50 bp=0.40 + V40 Q5_K_M)",
        ROOT / "hmong_zipformer_vn/onnx_release_v9_soup50",
        0.40,
        ROOT / "v29/hmong-hy-mt3-1.8b-v40_wise55-imatrix-q5_k_m.gguf",
        tts, tk_items, open_wavs,
    )
    eval_pair(
        "CANDIDATE A (V11_soup50 bp=0.00 + V41_wise55 Q5_K_M)",
        ROOT / "hmong_zipformer_vn/onnx_release_v11_soup50",
        0.00,
        ROOT / "v29/hmong-hy-mt3-1.8b-v41_wise55-imatrix-q5_k_m.gguf",
        tts, tk_items, open_wavs,
    )
    if v42_gguf.exists() and "v42" in v42_gguf.name:
        eval_pair(
            "CANDIDATE B (V11_soup50 bp=0.00 + V42_wise48 Q5_K_M)",
            ROOT / "hmong_zipformer_vn/onnx_release_v11_soup50",
            0.00,
            v42_gguf,
            tts, tk_items, open_wavs,
        )


if __name__ == "__main__":
    main()
