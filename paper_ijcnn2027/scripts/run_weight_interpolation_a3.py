#!/usr/bin/env python3
"""Controlled 1D Weight Interpolation & Linear Mode Connectivity Barrier Study (A3, IJCNN 2027).

Evaluates pairwise FP32 linear interpolation theta(alpha) = (1 - alpha) * theta_A + alpha * theta_B
for alpha in {0.00, 0.25, 0.35, 0.50, 0.65, 1.00} between two fine-tuned checkpoints sharing
the exact same V23-CPT initialization (`monglink_v23/model-005.safetensors`):
  - theta_A (alpha=0.0): `v29/v29_final_sft_best.safetensors` (Clean Concordance-Gated + Asymmetric SFT)
  - theta_B (alpha=1.0): `monglink_v23/v23_apex_soup50_hf/model.safetensors` (Domain-Rich Merged Baseline)

Measures at every alpha:
  1. Validation NLL loss on 500 unseen `dev_v28_master.jsonl` pairs -> exact Linear Loss Barrier!
  2. Per-direction (VI->MVN, MVN->VI, RPA->VI, 1-Tone-Slip) & per-dialect (VOV4, SonLa, TQ, DailyQA) chrF++
  3. Target orthographic purity (V->M RPA leakage %), Adversarial80 pass rate, Digit exact match
  4. Two-sided Paired Bootstrap Significance Test (B=2000) comparing best interior alpha* vs both endpoints.
Saves `paper_ijcnn2027/results/weight_interpolation_a3.json`.
"""
from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))
sys.path.insert(0, str(ROOT / "paper_ijcnn2027/scripts"))

import eval_3axis_harness as h3  # noqa: E402
import hygiene_v25 as hyg  # noqa: E402

BASE_MODEL_DIR = Path(
    r"C:\Users\Admin\.cache\huggingface\hub\models--tencent--Hy-MT3-1.8B\snapshots\3e6f986e50bc409f31168973183bf653b236174d"
)
CKPT_A = ROOT / "v29/v29_final_sft_best.safetensors"
CKPT_B = ROOT / "monglink_v23/v23_apex_soup50_hf/model.safetensors"
DEV_V28 = ROOT / "qwen25_hmong_mvn_package/data_v28_master/dev_v28_master.jsonl"
OUT_JSON = ROOT / "paper_ijcnn2027/results/weight_interpolation_a3.json"

EOS_ID = 120020
ALPHAS = [0.00, 0.25, 0.35, 0.50, 0.65, 1.00]


def load_dev_500() -> list[tuple[str, str]]:
    v2m, m2v = [], []
    with DEV_V28.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            if r["direction"] == "vi_to_mvn" and len(v2m) < 250:
                v2m.append((r["prompt"], r["completion"]))
            elif r["direction"] == "mvn_to_vi" and len(m2v) < 250:
                m2v.append((r["prompt"], r["completion"]))
            if len(v2m) >= 250 and len(m2v) >= 250:
                break
    return v2m + m2v


@torch.no_grad()
def compute_dev_nll(model, tok, dev_rows: list[tuple[str, str]], bs: int = 8) -> dict:
    """Compute exact completion-only mean token NLL on 500 unseen dev pairs."""
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else EOS_ID
    total_nll_all = 0.0
    total_tok_all = 0
    total_nll_v2m = 0.0
    total_tok_v2m = 0
    total_nll_m2v = 0.0
    total_tok_m2v = 0

    ce = torch.nn.CrossEntropyLoss(ignore_index=-100, reduction="sum")

    for i in range(0, len(dev_rows), bs):
        sub = dev_rows[i : i + bs]
        is_v2m_flags = [i + k < 250 for k in range(len(sub))]
        ids_list, lbl_list = [], []
        for p, c in sub:
            p_ids = tok.encode(p, add_special_tokens=False)
            c_ids = tok.encode(c, add_special_tokens=False)
            if not c_ids or c_ids[-1] != EOS_ID:
                c_ids = c_ids + [EOS_ID]
            ids = (p_ids + c_ids)[:384]
            plen = min(len(p_ids), len(ids))
            lbl = [-100] * plen + ids[plen:]
            ids_list.append(ids)
            lbl_list.append(lbl)
        max_l = max(len(x) for x in ids_list)
        inp = torch.full((len(sub), max_l), pad_id, dtype=torch.long, device="cuda")
        att = torch.zeros((len(sub), max_l), dtype=torch.long, device="cuda")
        lbl = torch.full((len(sub), max_l), -100, dtype=torch.long, device="cuda")
        for j, (ids, ls) in enumerate(zip(ids_list, lbl_list)):
            n = len(ids)
            inp[j, :n] = torch.tensor(ids, dtype=torch.long)
            att[j, :n] = 1
            lbl[j, :n] = torch.tensor(ls, dtype=torch.long)

        with torch.amp.autocast("cuda", dtype=torch.bfloat16):
            logits = model(input_ids=inp, attention_mask=att).logits
        shift_logits = logits[:, :-1, :].float()
        shift_labels = lbl[:, 1:]

        for j in range(len(sub)):
            valid = int((shift_labels[j] != -100).sum().item())
            if valid == 0:
                continue
            loss_sum = float(ce(shift_logits[j], shift_labels[j]).item())
            total_nll_all += loss_sum
            total_tok_all += valid
            if is_v2m_flags[j]:
                total_nll_v2m += loss_sum
                total_tok_v2m += valid
            else:
                total_nll_m2v += loss_sum
                total_tok_m2v += valid

    return {
        "nll_all": round(total_nll_all / max(1, total_tok_all), 4),
        "nll_v2m": round(total_nll_v2m / max(1, total_tok_v2m), 4),
        "nll_m2v": round(total_nll_m2v / max(1, total_tok_m2v), 4),
        "eval_tokens": total_tok_all,
    }


def paired_bootstrap_p(scores_a: list[float], scores_b: list[float], n_boot: int = 2000, seed: int = 42) -> dict:
    a = np.asarray(scores_a, dtype=np.float64)
    b = np.asarray(scores_b, dtype=np.float64)
    diff = a - b
    obs = float(diff.mean())
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diff), size=(n_boot, len(diff)))
    boot_means = diff[idx].mean(axis=1)
    p_one = float((boot_means <= 0.0).mean()) if obs > 0 else float((boot_means >= 0.0).mean())
    return {
        "mean_diff": round(obs, 3),
        "ci95_low": round(float(np.percentile(boot_means, 2.5)), 3),
        "ci95_high": round(float(np.percentile(boot_means, 97.5)), 3),
        "p_value_two_sided": round(min(1.0, 2.0 * p_one), 5),
    }


def main():
    auth = h3._load_auth()
    tok = AutoTokenizer.from_pretrained(str(BASE_MODEL_DIR))
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = EOS_ID
    dev_500 = load_dev_500()

    print("[A3] Loading endpoint state dicts into CPU RAM...", flush=True)
    sd_a = load_file(str(CKPT_A), device="cpu")
    sd_b = load_file(str(CKPT_B), device="cpu")
    assert set(sd_a.keys()) == set(sd_b.keys()), "State dict key mismatch between A and B!"

    # Measure L2 weight distance between A and B for scientific reporting
    sq_diff = 0.0
    sq_a = 0.0
    for k in sd_a:
        if sd_a[k].is_floating_point():
            da = sd_a[k].float()
            db = sd_b[k].float()
            sq_diff += float(((da - db) ** 2).sum().item())
            sq_a += float((da ** 2).sum().item())
    rel_l2 = (sq_diff ** 0.5) / max(1e-9, sq_a ** 0.5)
    print(f"  Relative L2 parameter distance ||theta_A - theta_B|| / ||theta_A|| = {rel_l2:.5f}", flush=True)

    print("[A3] Loading base model skeleton onto CUDA BF16...", flush=True)
    model = AutoModelForCausalLM.from_pretrained(str(BASE_MODEL_DIR), torch_dtype=torch.bfloat16).to("cuda").eval()
    model.config.use_cache = True

    sweep = {}
    for alpha in ALPHAS:
        t0 = time.time()
        tag = f"alpha_{alpha:.2f}"
        print(f"\n--- [A3] Evaluating {tag} (theta = {(1-alpha):.2f}*A + {alpha:.2f}*B) ---", flush=True)
        blended = {}
        for k in sd_a:
            if sd_a[k].is_floating_point():
                w = (1.0 - alpha) * sd_a[k].float() + alpha * sd_b[k].float()
                blended[k] = w.to(torch.bfloat16)
            else:
                blended[k] = sd_a[k]
        missing, unexpected = model.load_state_dict(blended, strict=False)
        assert set(missing) <= {"lm_head.weight"} and len(unexpected) == 0, f"Blend mismatch: {missing[:3]} / {unexpected[:3]}"
        model.tie_weights()
        del blended

        dev_loss = compute_dev_nll(model, tok, dev_500)

        def translate_batch(items: list[tuple[str, str]], bs: int = 16) -> list[str]:
            outs = []
            for i in range(0, len(items), bs):
                sub = items[i : i + bs]
                prompts = [hyg.format_student_prompt(d, s) for d, s in sub]
                enc = tok(prompts, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
                in_len = enc["input_ids"].shape[1]
                with torch.no_grad(), torch.amp.autocast("cuda", dtype=torch.bfloat16):
                    gen = model.generate(
                        **enc,
                        max_new_tokens=160,
                        do_sample=False,
                        eos_token_id=EOS_ID,
                        pad_token_id=tok.pad_token_id,
                    )
                for row_ids in gen[:, in_len:]:
                    txt = tok.decode(row_ids, skip_special_tokens=False)
                    for stop in (hyg.HY18_EOS, "<｜hy_place▁holder▁no▁8｜>", "<｜hy_end▁of▁sentence｜>"):
                        if stop in txt:
                            txt = txt.split(stop, 1)[0]
                    outs.append(txt.strip())
            return outs

        res = h3.evaluate_model_3axis(
            name=tag,
            translate_batch_fn=translate_batch,
            auth=auth,
            include_adv80=True,
            save_sent_scores=True,
        )
        res["alpha"] = alpha
        res["dev_nll"] = dev_loss
        res["elapsed_s"] = round(time.time() - t0, 1)
        sweep[tag] = res

        a1 = res["axis1_orthographic"]
        a2 = res["axis2_phonological"]
        print(
            f"  [{tag}] DevNLL={dev_loss['nll_all']:.4f} (V2M={dev_loss['nll_v2m']:.4f}, M2V={dev_loss['nll_m2v']:.4f}) | "
            f"Macro12={a1['raw324_macro_avg12_chrf']:.2f} | V->M={a1['vi_to_mvn_chrf']:.2f} | M->V={a1['mvn_to_vi_chrf']:.2f} | "
            f"RPA->V={a1['rpa_to_vi_chrf']:.2f} | 1-Slip={a2['tone_slip_1_mvn_to_vi_chrf']:.2f} | "
            f"RPA_Leak={a1['v2m_rpa_leak_pct']:.1f}% | Adv80={a2['adversarial80']['passed']}/80 ({res['elapsed_s']}s)",
            flush=True,
        )

    # Compute Linear Mode Connectivity Loss Barrier:
    # B = max_alpha L(alpha) - 0.5 * (L(0) + L(1))  (negative or ~0 => flat/convex low-loss basin!)
    l0 = sweep["alpha_0.00"]["dev_nll"]["nll_all"]
    l1 = sweep["alpha_1.00"]["dev_nll"]["nll_all"]
    interior_losses = [sweep[f"alpha_{a:.2f}"]["dev_nll"]["nll_all"] for a in ALPHAS[1:-1]]
    max_int = max(interior_losses)
    min_int = min(interior_losses)
    loss_barrier = round(max_int - 0.5 * (l0 + l1), 5)
    loss_dip_vs_best_end = round(min_int - min(l0, l1), 5)

    # Find best interior alpha by Raw324 MacroAvg12 + RPA->VI average
    best_int_tag = max(
        [f"alpha_{a:.2f}" for a in ALPHAS[1:-1]],
        key=lambda t: (
            sweep[t]["axis1_orthographic"]["raw324_macro_avg12_chrf"]
            + sweep[t]["axis1_orthographic"]["rpa_to_vi_chrf"]
        )
        / 2.0,
    )

    sig = {}
    for end_tag in ("alpha_0.00", "alpha_1.00"):
        key = f"{best_int_tag}_vs_{end_tag}"
        sig[key] = {}
        for sp in ("v2m", "m2v", "rpa_m2v", "slip_m2v"):
            sig[key][sp] = paired_bootstrap_p(
                sweep[best_int_tag]["sent_chrf"][sp],
                sweep[end_tag]["sent_chrf"][sp],
            )
        # Combined Raw324 (v2m + m2v, n=324)
        sig[key]["raw324_all"] = paired_bootstrap_p(
            sweep[best_int_tag]["sent_chrf"]["v2m"] + sweep[best_int_tag]["sent_chrf"]["m2v"],
            sweep[end_tag]["sent_chrf"]["v2m"] + sweep[end_tag]["sent_chrf"]["m2v"],
        )

    payload = {
        "endpoint_a": str(CKPT_A.name),
        "endpoint_b": "v23_apex_soup50_hf/model.safetensors",
        "shared_ancestor": "V23-CPT (monglink_v23/model-005.safetensors)",
        "relative_l2_distance": round(rel_l2, 5),
        "linear_mode_connectivity": {
            "nll_alpha_0": l0,
            "nll_alpha_1": l1,
            "min_interior_nll": min_int,
            "max_interior_nll": max_int,
            "loss_barrier_vs_midpoint": loss_barrier,
            "loss_dip_vs_best_endpoint": loss_dip_vs_best_end,
            "best_interior_tag": best_int_tag,
        },
        "sweep": sweep,
        "paired_bootstrap_significance": sig,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[✓] A3 Weight Interpolation Complete! Loss barrier={loss_barrier:+.5f}, dip={loss_dip_vs_best_end:+.5f}, best={best_int_tag}")
    print(f"[✓] Saved -> {OUT_JSON}")

    del model, sd_a, sd_b
    gc.collect()
    torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
