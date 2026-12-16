#!/usr/bin/env python3
"""P0 Baseline & Tokenizer Fertility Evaluation for IJCNN 2027 Paper.

Produces a complete, reproducible P0 report (`paper_ijcnn2027/results/p0_baseline_report.json` & `.md`):
  1. Exact model IDs, HF commit revision, prompt templates, and deterministic greedy decoding config.
  2. Tokenizer fertility (`subwords / words`), multi-token split rate (>=2, >=3), UNK rate, and
     sequence token-length distribution (mean / p50 / p95 / max) across:
       - Vietnamese (VI)
       - Standard Vietnamese Hmong (MVN 206-CP: VOV4Live15 / Validation / Daily / Service)
       - Regional MVN (SonLa / TuyenQuang)
       - Community RPA (External PakornHmongDaw50 native RPA + converted Raw324 RPA)
  3. Full Zero-Shot `tencent/Hy-MT3-1.8B` (BF16) AND `V23-CPT` (`model-005.safetensors`, BF16) on:
       - Raw324 (324 cases, 12 subgroups: V->M and M->V) with BOTH `chrF++` (word_order=2), `chrF` (word_order=0), and `BLEU`
       - Matched Cross-Orthography `RPA -> VI` (162 cases converted from Raw324 MVN inputs -> exact same VI references!)
       - Zero-Shot official minimal prompt sanity check (VOV4Live15 V->M & M->V & RPA->VI) to verify no prompt-template bias
  4. Qualitative failure samples (`SRC | REF | Zero-Shot | V23-CPT`) for native-speaker error verification.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from sacrebleu.metrics import BLEU, CHRF
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))

import eval_v4_raw_q8 as raw_eval  # noqa: E402
from rpa_mvn_phonetic import mvn_to_rpa_text  # noqa: E402

HF_MODEL_ID = "tencent/Hy-MT3-1.8B"
HF_REVISION = "3e6f986e50bc409f31168973183bf653b236174d"
HF_LOCAL_DIR = Path.home() / f".cache/huggingface/hub/models--tencent--Hy-MT3-1.8B/snapshots/{HF_REVISION}"
V23_CPT_PATH = ROOT / "monglink_v23/model-005.safetensors"
OUT_DIR = ROOT / "paper_ijcnn2027/results"

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)
INST_V2M = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
INST_M2V = "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
INST_RPA2V = "Dịch từ tiếng Mông (RPA) sang tiếng Việt:"


def build_student_prompt(inst: str, src: str) -> str:
    return (
        "<｜hy_begin▁of▁sentence｜>"
        f"{SYS_PROMPT}"
        "<｜hy_place▁holder▁no▁3｜><｜hy_User｜>"
        f"{inst}\n{src}"
        "<｜hy_Assistant｜>"
    )


def build_minimal_prompt(direction: str, src: str) -> str:
    if direction == "vi_to_mvn":
        u = f"Translate the following Vietnamese sentence into Hmong (Vietnamese Hmong script - MVN). Output only the translation:\n{src}"
    elif direction == "rpa_to_vi":
        u = f"Translate the following Hmong (RPA) sentence into Vietnamese. Output only the translation:\n{src}"
    else:
        u = f"Translate the following Hmong sentence into Vietnamese. Output only the translation:\n{src}"
    return f"<｜hy_begin▁of▁sentence｜><｜hy_User｜>{u}<｜hy_Assistant｜>"


def compute_fertility(tok, texts: list[str]) -> dict:
    unk_id = tok.unk_token_id
    tot_words = 0
    tot_subwords_wordwise = 0
    split_ge2 = 0
    split_ge3 = 0
    unk_count = 0
    seq_lens = []

    for t in texts:
        t = (t or "").strip()
        if not t:
            continue
        ids = tok.encode(t, add_special_tokens=False)
        seq_lens.append(len(ids))
        if unk_id is not None:
            unk_count += sum(1 for i in ids if i == unk_id)
        words = t.split()
        for w in words:
            w_ids = tok.encode(" " + w, add_special_tokens=False)
            n = max(1, len(w_ids))
            tot_words += 1
            tot_subwords_wordwise += n
            if n >= 2:
                split_ge2 += 1
            if n >= 3:
                split_ge3 += 1

    tot_seq_toks = sum(seq_lens)
    return {
        "num_sentences": len(seq_lens),
        "num_words": tot_words,
        "fertility_seq": round(tot_seq_toks / max(1, tot_words), 3),
        "fertility_wordwise": round(tot_subwords_wordwise / max(1, tot_words), 3),
        "pct_words_ge2_tokens": round(100.0 * split_ge2 / max(1, tot_words), 2),
        "pct_words_ge3_tokens": round(100.0 * split_ge3 / max(1, tot_words), 2),
        "unk_token_id": unk_id,
        "unk_count": unk_count,
        "unk_rate_pct": round(100.0 * unk_count / max(1, tot_seq_toks), 4),
        "seq_len_mean": round(float(np.mean(seq_lens)), 2),
        "seq_len_p50": round(float(np.percentile(seq_lens, 50)), 1),
        "seq_len_p95": round(float(np.percentile(seq_lens, 95)), 1),
        "seq_len_max": int(max(seq_lens)) if seq_lens else 0,
    }


@torch.inference_mode()
def generate_batch(model, tok, prompts: list[str], batch_size: int = 16, max_new_tokens: int = 160) -> list[str]:
    outputs: list[str] = []
    eos_ids = [120020]
    if tok.eos_token_id is not None and tok.eos_token_id not in eos_ids:
        eos_ids.append(int(tok.eos_token_id))
    for i in range(0, len(prompts), batch_size):
        chunk = prompts[i : i + batch_size]
        enc = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=512, add_special_tokens=False)
        enc = {k: v.to(model.device) for k, v in enc.items()}
        in_len = enc["input_ids"].shape[1]
        gen = model.generate(
            **enc,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            eos_token_id=eos_ids,
            pad_token_id=tok.pad_token_id,
            use_cache=True,
        )
        for j in range(len(chunk)):
            out_ids = gen[j, in_len:]
            txt = tok.decode(out_ids, skip_special_tokens=True).strip()
            # Keep first non-empty line if model emits trailing commentary after newline
            if "\n" in txt:
                first_line = next((ln.strip() for ln in txt.splitlines() if ln.strip()), "")
                txt = first_line
            outputs.append(txt)
    return outputs


def score_corpus(hyps: list[str], refs: list[str]) -> dict:
    chrf_pp = CHRF(word_order=2)
    chrf_0 = CHRF(word_order=0)
    bleu = BLEU()
    blank = sum(1 for h in hyps if not (h or "").strip())
    return {
        "n": len(refs),
        "blank": blank,
        "chrf_pp": round(chrf_pp.corpus_score(hyps, [refs]).score, 2),
        "chrf": round(chrf_0.corpus_score(hyps, [refs]).score, 2),
        "bleu": round(bleu.corpus_score(hyps, [refs]).score, 2),
    }


def eval_model_suite(model, tok, cases: list[dict], rpa_cases: list[dict], tag: str) -> dict:
    t0 = time.time()
    prompts = [
        build_student_prompt(INST_V2M if c["direction"] == "vi_to_mvn" else INST_M2V, c["input"])
        for c in cases
    ]
    hyps = generate_batch(model, tok, prompts, batch_size=16, max_new_tokens=160)

    rpa_prompts = [build_student_prompt(INST_RPA2V, c["rpa_source"]) for c in rpa_cases]
    rpa_hyps = generate_batch(model, tok, rpa_prompts, batch_size=16, max_new_tokens=160)

    # Subgroup scores
    groups: dict[str, tuple[list[str], list[str]]] = {}
    by_dir: dict[str, tuple[list[str], list[str]]] = {"vi_to_mvn": ([], []), "mvn_to_vi": ([], [])}
    for c, h in zip(cases, hyps):
        g = c["subgroup"]
        groups.setdefault(g, ([], []))
        groups[g][0].append(h)
        groups[g][1].append(c["reference"])
        by_dir[c["direction"]][0].append(h)
        by_dir[c["direction"]][1].append(c["reference"])

    sg_scores = {g: score_corpus(hs, rs) for g, (hs, rs) in sorted(groups.items())}
    macro12_chrf_pp = round(sum(v["chrf_pp"] for v in sg_scores.values()) / len(sg_scores), 2)
    macro12_chrf = round(sum(v["chrf"] for v in sg_scores.values()) / len(sg_scores), 2)
    macro12_bleu = round(sum(v["bleu"] for v in sg_scores.values()) / len(sg_scores), 2)

    dir_scores = {d: score_corpus(hs, rs) for d, (hs, rs) in by_dir.items()}
    rpa_score = score_corpus(rpa_hyps, [c["reference"] for c in rpa_cases])

    # VOV4Live15 RPA -> VI subset
    vov_rpa_h = [h for c, h in zip(rpa_cases, rpa_hyps) if c["split"] == "VOV4Live15"]
    vov_rpa_r = [c["reference"] for c in rpa_cases if c["split"] == "VOV4Live15"]
    vov_rpa_score = score_corpus(vov_rpa_h, vov_rpa_r)

    elapsed = round(time.time() - t0, 1)
    print(
        f"\n=== [{tag}] DONE in {elapsed}s ===\n"
        f"  Raw324 MacroAvg12 : chrF++={macro12_chrf_pp:.2f} | chrF={macro12_chrf:.2f} | BLEU={macro12_bleu:.2f}\n"
        f"  VI -> MVN (n=162) : chrF++={dir_scores['vi_to_mvn']['chrf_pp']:.2f} | BLEU={dir_scores['vi_to_mvn']['bleu']:.2f}\n"
        f"  MVN -> VI (n=162) : chrF++={dir_scores['mvn_to_vi']['chrf_pp']:.2f} | BLEU={dir_scores['mvn_to_vi']['bleu']:.2f}\n"
        f"  RPA -> VI (n=162) : chrF++={rpa_score['chrf_pp']:.2f} | BLEU={rpa_score['bleu']:.2f}\n"
        f"  VOV4Live15 MVN->VI={sg_scores['VOV4Live15/mvn_to_vi']['chrf_pp']:.2f} | "
        f"RPA->VI={vov_rpa_score['chrf_pp']:.2f} | V->M={sg_scores['VOV4Live15/vi_to_mvn']['chrf_pp']:.2f}",
        flush=True,
    )
    return {
        "elapsed_sec": elapsed,
        "macro12_chrf_pp": macro12_chrf_pp,
        "macro12_chrf": macro12_chrf,
        "macro12_bleu": macro12_bleu,
        "by_direction": dir_scores,
        "rpa_to_vi_162": rpa_score,
        "vov4live15_rpa_to_vi": vov_rpa_score,
        "subgroups": sg_scores,
        "hyps": hyps,
        "rpa_hyps": rpa_hyps,
    }


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert HF_LOCAL_DIR.exists(), f"Missing cached Hy-MT3-1.8B at {HF_LOCAL_DIR}"

    cases = raw_eval.load_all_cases(["daily_qa", "tuyenquang", "sonla", "vov4_live_15"])
    for c in cases:
        c["split"] = c["subgroup"].split("/")[0]
    print(f"[P0] Loaded Raw324 cases: {len(cases)} ({len({c['subgroup'] for c in cases})} subgroups)", flush=True)

    # Build matched RPA -> VI cases from all 162 mvn_to_vi cases
    rpa_cases = []
    for c in cases:
        if c["direction"] == "mvn_to_vi":
            rpa_cases.append({
                "id": c["id"],
                "split": c["split"],
                "mvn_source": c["input"],
                "rpa_source": mvn_to_rpa_text(c["input"]),
                "reference": c["reference"],
            })

    # Load external native PakornHmongDaw50 RPA texts
    pk50 = json.loads((ROOT / "evaluation/pakorn_hmong_daw_50/manifest.json").read_text(encoding="utf-8"))
    pk_rpa_texts = [it["rpa_ref"] for it in pk50 if it.get("rpa_ref")]

    tok = AutoTokenizer.from_pretrained(str(HF_LOCAL_DIR), trust_remote_code=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = 120002

    # 1. Tokenizer Fertility Diagnostics
    vi_texts = [c["input"] for c in cases if c["direction"] == "vi_to_mvn"]
    mvn_std_texts = [c["input"] for c in cases if c["direction"] == "mvn_to_vi" and c["split"] in ("VOV4Live15", "validation", "daily", "service")]
    mvn_reg_texts = [c["input"] for c in cases if c["direction"] == "mvn_to_vi" and c["split"] in ("SonLa", "TuyenQuang")]
    rpa_conv_texts = [c["rpa_source"] for c in rpa_cases]

    fertility = {
        "vietnamese_raw162": compute_fertility(tok, vi_texts),
        "mvn_standard_117": compute_fertility(tok, mvn_std_texts),
        "mvn_regional_45": compute_fertility(tok, mvn_reg_texts),
        "rpa_converted_162": compute_fertility(tok, rpa_conv_texts),
        "rpa_native_pakorn50": compute_fertility(tok, pk_rpa_texts),
    }
    print("\n=== TOKENIZER FERTILITY (Hy-MT3-1.8B vocab=120,818) ===", flush=True)
    for k, v in fertility.items():
        print(
            f"  {k:22s}: fert_seq={v['fertility_seq']:.3f} | fert_word={v['fertility_wordwise']:.3f} | "
            f">=2tok={v['pct_words_ge2_tokens']:5.1f}% | >=3tok={v['pct_words_ge3_tokens']:5.1f}% | "
            f"unk={v['unk_count']} | len_mean={v['seq_len_mean']} (p95={v['seq_len_p95']})",
            flush=True,
        )

    # 2. Load Base Zero-Shot Hy-MT3-1.8B (BF16 on GPU)
    print(f"\n[P0] Loading Base Zero-Shot {HF_MODEL_ID} (BF16)...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(
        str(HF_LOCAL_DIR),
        torch_dtype=torch.bfloat16,
        device_map="cuda",
        trust_remote_code=True,
    )
    model.eval()

    zs_res = eval_model_suite(model, tok, cases, rpa_cases, "Hy-MT3-1.8B Zero-Shot (Student Prompt)")

    # Quick sanity check: Zero-Shot with minimal English prompt on VOV4Live15 (15 V->M, 15 M->V, 15 RPA->VI)
    vov_v2m = [c for c in cases if c["split"] == "VOV4Live15" and c["direction"] == "vi_to_mvn"]
    vov_m2v = [c for c in cases if c["split"] == "VOV4Live15" and c["direction"] == "mvn_to_vi"]
    vov_rpa = [c for c in rpa_cases if c["split"] == "VOV4Live15"]
    zs_min_v2m = score_corpus(
        generate_batch(model, tok, [build_minimal_prompt("vi_to_mvn", c["input"]) for c in vov_v2m], 15, 160),
        [c["reference"] for c in vov_v2m],
    )
    zs_min_m2v = score_corpus(
        generate_batch(model, tok, [build_minimal_prompt("mvn_to_vi", c["input"]) for c in vov_m2v], 15, 160),
        [c["reference"] for c in vov_m2v],
    )
    zs_min_rpa = score_corpus(
        generate_batch(model, tok, [build_minimal_prompt("rpa_to_vi", c["rpa_source"]) for c in vov_rpa], 15, 160),
        [c["reference"] for c in vov_rpa],
    )
    print(
        f"  [Zero-Shot Minimal EN Prompt on VOV4Live15] V->M chrF++={zs_min_v2m['chrf_pp']:.2f} | "
        f"MVN->VI chrF++={zs_min_m2v['chrf_pp']:.2f} | RPA->VI chrF++={zs_min_rpa['chrf_pp']:.2f}",
        flush=True,
    )

    # 3. Load V23-CPT weights in-place (monglink_v23/model-005.safetensors) and run identical suite!
    print(f"\n[P0] Loading V23-CPT weights from {V23_CPT_PATH}...", flush=True)
    cpt_sd = load_file(str(V23_CPT_PATH), device="cpu")
    missing, unexpected = model.load_state_dict(cpt_sd, strict=False)
    print(f"  Loaded V23-CPT: missing={len(missing)}, unexpected={len(unexpected)}", flush=True)
    del cpt_sd
    torch.cuda.empty_cache()

    cpt_res = eval_model_suite(model, tok, cases, rpa_cases, "Hy-MT3-1.8B V23-CPT (Continued Pre-Training)")

    # 4. Collect qualitative failure examples (6 V->M + 6 M->V from VOV4Live15 & Daily)
    qual_samples = []
    for idx, c in enumerate(cases):
        if c["split"] in ("VOV4Live15", "daily") and len([x for x in qual_samples if x["direction"] == c["direction"]]) < 6:
            qual_samples.append({
                "id": c["id"],
                "split": c["split"],
                "direction": c["direction"],
                "source": c["input"],
                "reference": c["reference"],
                "zero_shot": zs_res["hyps"][idx],
                "v23_cpt": cpt_res["hyps"][idx],
            })

    rpa_qual = []
    for idx, c in enumerate(rpa_cases[:6]):
        rpa_qual.append({
            "id": c["id"],
            "split": c["split"],
            "mvn_source": c["mvn_source"],
            "rpa_source": c["rpa_source"],
            "reference": c["reference"],
            "zero_shot_rpa": zs_res["rpa_hyps"][idx],
            "v23_cpt_rpa": cpt_res["rpa_hyps"][idx],
        })

    # Save clean JSON (without huge raw arrays duplicated)
    summary = {
        "model_id": HF_MODEL_ID,
        "hf_revision": HF_REVISION,
        "v23_cpt_file": str(V23_CPT_PATH),
        "decoding_config": {
            "dtype": "bfloat16",
            "do_sample": False,
            "max_new_tokens": 160,
            "eos_token_id": 120020,
            "batch_size": 16,
        },
        "test_counts": {
            "raw324_total": len(cases),
            "vi_to_mvn": 162,
            "mvn_to_vi": 162,
            "matched_rpa_to_vi": len(rpa_cases),
            "pakorn_native_rpa_fertility": len(pk_rpa_texts),
        },
        "tokenizer_fertility": fertility,
        "zero_shot_student_prompt": {k: v for k, v in zs_res.items() if k not in ("hyps", "rpa_hyps")},
        "zero_shot_minimal_en_vov4live15": {
            "vi_to_mvn": zs_min_v2m,
            "mvn_to_vi": zs_min_m2v,
            "rpa_to_vi": zs_min_rpa,
        },
        "v23_cpt_student_prompt": {k: v for k, v in cpt_res.items() if k not in ("hyps", "rpa_hyps")},
        "qualitative_samples": qual_samples,
        "rpa_qualitative_samples": rpa_qual,
    }
    json_out = OUT_DIR / "p0_baseline_report.json"
    json_out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[✓] Saved full P0 baseline JSON -> {json_out}", flush=True)


if __name__ == "__main__":
    main()
