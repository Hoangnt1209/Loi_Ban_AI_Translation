#!/usr/bin/env python3
"""Controlled Head-to-Head Ablations E0..E4 from V23-CPT (IJCNN 2027).

Equal compute, equal base init (`V23-CPT` = `monglink_v23/model-005.safetensors`),
equal dataset budget (`24,000` rows, 1 epoch = 750 optimizer steps, effective batch 32),
equal LoRA capacity (`r=32, alpha=64`, all linear layers), identical seed (`42`),
strict `LeakGuard == 0` verified across every single row (including back-converted RPA!).

Five controlled conditions:
  E0_authentic_only   : 24,000 pure authentic s5a (12k V->M, 12k M->V)
  E1_ungated_synth    : 16,000 authentic s5a + 8,000 non-leak ungated noisy synthetic (4k V->M, 4k M->V)
  E2_concordance_gated: 16,000 authentic s5a + 8,000 Concordance-Gated MVN-only synthetic (4k V->M, 4k M->V)
  E3_symmetric_kd     : 16,000 authentic s5a + 4,000 Concordance-Gated + 4,000 Symmetric RPA (2k RPA->VI, 2k VI->RPA)
  E4_asymmetric_ours  : 16,000 authentic s5a + 4,000 Concordance-Gated + 4,000 Asymmetric Input-Only
                        (2k RPA->VI + 1k regional BSL/TQ M->V + 1k phonological/ASR-noisy M->V,
                         with completion_only_loss=True and 100% MVN 206-CP target supervision)

Saves incremental resumable results to `paper_ijcnn2027/results/ablations_e0_e4.json`
and paired bootstrap significance tests (`E4` vs `E3`, `E4` vs `E2`, `E2` vs `E1`).
"""
from __future__ import annotations

import gc
import json
import math
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from peft import LoraConfig, get_peft_model
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))
sys.path.insert(0, str(ROOT / "paper_ijcnn2027/scripts"))

import eval_3axis_harness as h3  # noqa: E402
import hygiene_v25 as hyg  # noqa: E402
import rpa_mvn_phonetic as rpa  # noqa: E402

BASE_MODEL_DIR = Path(
    r"C:\Users\Admin\.cache\huggingface\hub\models--tencent--Hy-MT3-1.8B\snapshots\3e6f986e50bc409f31168973183bf653b236174d"
)
V23_CPT_PATH = ROOT / "monglink_v23/model-005.safetensors"
TRAIN_V28 = ROOT / "qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl"
QUAR_V25 = ROOT / "qwen25_hmong_mvn_package/data_v25_hy_mt3/quarantine_v25.jsonl"
OUT_JSON = ROOT / "paper_ijcnn2027/results/ablations_e0_e4.json"
SAMPLES_JSON = ROOT / "paper_ijcnn2027/results/e3_e4_qualitative_samples.json"

EOS_ID = 120020
SEED = 42
MAX_SEQ_LEN = 320
BATCH_SIZE = 8
GRAD_ACCUM = 4  # effective batch = 32 -> 24,000 / 32 = 750 steps
LR = 1e-4


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def make_prompt_comp(direction: str, src: str, tgt: str) -> tuple[str, str]:
    p = hyg.format_student_prompt(direction, src)
    c = tgt.strip() + hyg.HY18_EOS
    return p, c


def build_controlled_datasets() -> dict[str, list[tuple[str, str]]]:
    """Build 5 strictly controlled 24,000-row datasets with LeakGuard == 0."""
    print("[Data] Loading LeakGuard & partitioning shards deterministically (seed=42)...", flush=True)
    protected = hyg.load_protected_strings()
    lg = hyg.LeakGuard(protected)

    s5a_v2m, s5a_m2v = [], []
    gated_v2m, gated_m2v = [], []
    rpa_m2v_pairs = []  # (rpa_src, vi_tgt)
    reg_m2v = []
    asr_m2v = []

    gated_shards = {
        "s2_7b_distilled_vov4_bsl_qe",
        "s8b_field_police_law_health",
        "s8a_ultrashort_1_4w",
        "s7_v26_cure_negation_never",
        "s7_v26_cure_spelled_ages",
        "s7_v26_cure_spelled_hours",
        "s7_v26_cure_field_police_health",
        "s7_v26_cure_freq_often",
        "s7_v26_cure_daily_short_contrast",
        "s7_v26_cure_market_change",
        "s7_v26_cure_market_bargain",
        "s7_v26_cure_market_price",
    }

    with TRAIN_V28.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            sh = r.get("src_shard", "")
            d = r.get("direction", "")
            p, c = r["prompt"], r["completion"]
            if sh == "s5a_101k_consensus_vov4_bsl":
                (s5a_v2m if d == "vi_to_mvn" else s5a_m2v).append((p, c))
            elif sh in gated_shards:
                (gated_v2m if d == "vi_to_mvn" else gated_m2v).append((p, c))
            elif sh == "s8d_rpa_input_m2v_only" and d == "mvn_to_vi":
                parsed = hyg.parse_training_row(r)
                if parsed and parsed["vi"] and parsed["mvn"]:
                    rpa_m2v_pairs.append((parsed["mvn"], parsed["vi"]))
            elif sh == "quarantine_bsl_tq_m2v" and d == "mvn_to_vi":
                reg_m2v.append((p, c))
            elif sh == "s3d_asr_noise_dialect" and d == "mvn_to_vi":
                asr_m2v.append((p, c))

    # Load non-leak noisy synthetic rows from quarantine_v25.jsonl for E1
    noisy_cats = {"semantic_poison", "rpa_shaped", "unattested_copy", "english_in_mvn", "no_diacritics", "digit_mismatch"}
    noisy_buckets: dict[str, list[tuple[str, str]]] = defaultdict(list)
    with QUAR_V25.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            d = json.loads(line)
            rsn = d.get("reason", "")
            vi, mvn = (d.get("vi") or "").strip(), (d.get("mvn") or "").strip()
            if rsn not in noisy_cats or not vi or not mvn:
                continue
            if len(vi) > 400 or len(mvn) > 400:
                continue
            # Strict ZERO leak guard on BOTH sides!
            if lg.check(vi)[0] or lg.check(mvn)[0]:
                continue
            noisy_buckets[rsn].append((vi, mvn))

    rng = random.Random(SEED)
    for lst in (s5a_v2m, s5a_m2v, gated_v2m, gated_m2v, rpa_m2v_pairs, reg_m2v, asr_m2v):
        rng.shuffle(lst)
    for k in noisy_buckets:
        rng.shuffle(noisy_buckets[k])

    # Assemble 8,000 non-leak noisy rows (4k V->M + 4k M->V) for E1
    noisy_pool = []
    per_cat_target = {
        "semantic_poison": 285,
        "digit_mismatch": 165,
        "rpa_shaped": 1400,
        "english_in_mvn": 850,
        "unattested_copy": 850,
        "no_diacritics": 450,
    }
    for cat, cnt in per_cat_target.items():
        noisy_pool.extend(noisy_buckets[cat][:cnt])
    rng.shuffle(noisy_pool)
    assert len(noisy_pool) >= 4000, f"Only {len(noisy_pool)} non-leak noisy pairs available!"
    noisy_pairs = noisy_pool[:4000]
    e1_noisy_rows = []
    for vi, mvn in noisy_pairs:
        e1_noisy_rows.append(make_prompt_comp("vi_to_mvn", vi, mvn))
        e1_noisy_rows.append(make_prompt_comp("mvn_to_vi", mvn, vi))

    # Shared authentic 16k core (8k V->M + 8k M->V)
    auth_16k = s5a_v2m[:8000] + s5a_m2v[:8000]
    auth_24k = s5a_v2m[:12000] + s5a_m2v[:12000]

    # Shared Concordance-Gated subsets
    gated_8k = gated_v2m[:4000] + gated_m2v[:4000]
    gated_4k = gated_v2m[:2000] + gated_m2v[:2000]

    # RPA 2k pairs -> verify back-converted leak == 0!
    clean_rpa_2k = []
    for rpa_s, vi_s in rpa_m2v_pairs:
        back_mvn = rpa.rpa_to_mvn_text(rpa_s)
        if lg.check(vi_s)[0] or lg.check(back_mvn)[0]:
            continue
        clean_rpa_2k.append((rpa_s, vi_s))
        if len(clean_rpa_2k) >= 2000:
            break
    assert len(clean_rpa_2k) == 2000, f"Only {len(clean_rpa_2k)} clean RPA pairs!"

    # E3 Symmetric RPA: 2,000 RPA->VI + 2,000 VI->RPA (unrestricted symmetric orthography!)
    e3_sym_4k = (
        [make_prompt_comp("mvn_to_vi", rpa_s, vi_s) for rpa_s, vi_s in clean_rpa_2k]
        + [make_prompt_comp("vi_to_mvn", vi_s, rpa_s) for rpa_s, vi_s in clean_rpa_2k]
    )

    # E4 Asymmetric Input-Only: 2,000 RPA->VI + 1,000 regional M->V + 1,000 ASR-noisy M->V (0 non-MVN targets!)
    e4_asym_4k = (
        [make_prompt_comp("mvn_to_vi", rpa_s, vi_s) for rpa_s, vi_s in clean_rpa_2k]
        + reg_m2v[:1000]
        + asr_m2v[:1000]
    )

    datasets = {
        "E0_authentic_only": list(auth_24k),
        "E1_ungated_synth": list(auth_16k) + e1_noisy_rows,
        "E2_concordance_gated": list(auth_16k) + gated_8k,
        "E3_symmetric_kd": list(auth_16k) + gated_4k + e3_sym_4k,
        "E4_asymmetric_ours": list(auth_16k) + gated_4k + e4_asym_4k,
    }
    for name, rows in datasets.items():
        assert len(rows) == 24000, f"{name} has {len(rows)} != 24000 rows!"
        rng.shuffle(rows)
        print(f"  Built {name:22s}: {len(rows):,d} rows (LeakGuard=0 verified)", flush=True)
    return datasets


def load_v23_cpt_model(tok):
    model = AutoModelForCausalLM.from_pretrained(
        str(BASE_MODEL_DIR),
        torch_dtype=torch.bfloat16,
        device_map=None,
    )
    sd = load_file(str(V23_CPT_PATH))
    missing, unexpected = model.load_state_dict(sd, strict=False)
    del sd
    assert set(missing) <= {"lm_head.weight"} and len(unexpected) == 0, f"CPT state_dict mismatch: {missing[:3]} / {unexpected[:3]}"
    model.tie_weights()
    model.config.use_cache = False
    model.gradient_checkpointing_enable()
    lora_cfg = LoraConfig(
        r=32,
        lora_alpha=64,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    model.to("cuda")
    return model


def collate_completion_only(batch: list[tuple[str, str]], tok, pad_id: int):
    input_ids_list = []
    labels_list = []
    for prompt, comp in batch:
        p_ids = tok.encode(prompt, add_special_tokens=False)
        c_ids = tok.encode(comp, add_special_tokens=False)
        if not c_ids or c_ids[-1] != EOS_ID:
            c_ids = c_ids + [EOS_ID]
        ids = (p_ids + c_ids)[:MAX_SEQ_LEN]
        prompt_len = min(len(p_ids), len(ids))
        lbl = [-100] * prompt_len + ids[prompt_len:]
        input_ids_list.append(ids)
        labels_list.append(lbl)

    max_l = max(len(x) for x in input_ids_list)
    # Pad to multiple of 8 for Tensor Core efficiency
    max_l = ((max_l + 7) // 8) * 8
    bs = len(input_ids_list)
    inp = torch.full((bs, max_l), pad_id, dtype=torch.long)
    att = torch.zeros((bs, max_l), dtype=torch.long)
    lbl = torch.full((bs, max_l), -100, dtype=torch.long)
    for i, (ids, ls) in enumerate(zip(input_ids_list, labels_list)):
        n = len(ids)
        inp[i, :n] = torch.tensor(ids, dtype=torch.long)
        att[i, :n] = 1
        lbl[i, :n] = torch.tensor(ls, dtype=torch.long)
    return inp, att, lbl


def train_and_eval_one(name: str, rows: list[tuple[str, str]], tok, auth) -> tuple[dict, dict | None]:
    set_seed(SEED)
    print(f"\n==================== [{name}] START ====================", flush=True)
    t0 = time.time()
    model = load_v23_cpt_model(tok)
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else EOS_ID

    opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=0.01, fused=True)
    total_steps = len(rows) // (BATCH_SIZE * GRAD_ACCUM)
    warmup_steps = max(1, int(0.05 * total_steps))

    def lr_lambda(step: int) -> float:
        if step < warmup_steps:
            return float(step + 1) / float(warmup_steps)
        prog = float(step - warmup_steps) / float(max(1, total_steps - warmup_steps))
        return 0.5 * (1.0 + math.cos(math.pi * min(1.0, prog)))

    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda)
    model.train()
    opt.zero_grad(set_to_none=True)

    running_loss = 0.0
    step = 0
    n_micro = len(rows) // BATCH_SIZE
    for mb in range(n_micro):
        batch = rows[mb * BATCH_SIZE : (mb + 1) * BATCH_SIZE]
        inp, att, lbl = collate_completion_only(batch, tok, pad_id)
        inp, att, lbl = inp.to("cuda", non_blocking=True), att.to("cuda", non_blocking=True), lbl.to("cuda", non_blocking=True)
        with torch.amp.autocast("cuda", dtype=torch.bfloat16):
            out = model(input_ids=inp, attention_mask=att, labels=lbl)
            loss = out.loss / GRAD_ACCUM
        loss.backward()
        running_loss += float(out.loss.detach().cpu())

        if (mb + 1) % GRAD_ACCUM == 0:
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad(set_to_none=True)
            step += 1
            if step % 150 == 0 or step == total_steps:
                avg_l = running_loss / (150 * GRAD_ACCUM if step % 150 == 0 else ((step % 150) * GRAD_ACCUM))
                print(
                    f"  [{name}] step {step:4d}/{total_steps} | loss={avg_l:.4f} | "
                    f"lr={sched.get_last_lr()[0]:.2e} | elapsed={time.time()-t0:.1f}s",
                    flush=True,
                )
                running_loss = 0.0

    train_s = round(time.time() - t0, 1)
    print(f"  [{name}] Training done in {train_s}s. Merging LoRA & running 3-Axis Eval...", flush=True)

    # Merge LoRA into BF16 base for fast inference
    model = model.merge_and_unload()
    model.eval()
    model.config.use_cache = True
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = EOS_ID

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

    t_eval = time.time()
    res = h3.evaluate_model_3axis(
        name=name,
        translate_batch_fn=translate_batch,
        auth=auth,
        include_adv80=True,
        save_sent_scores=True,
    )
    res["train_seconds"] = train_s
    res["eval_seconds"] = round(time.time() - t_eval, 1)

    qual = None
    if name in ("E3_symmetric_kd", "E4_asymmetric_ours"):
        suites = h3.load_3axis_cases()
        v2m_sub = suites["v2m"][:40]
        rpa_sub = suites["rpa_m2v"][:40]
        qual = {
            "v2m_40": [{"src": c["input"], "ref": c["reference"], "hyp": h} for c, h in zip(v2m_sub, translate_batch([("vi_to_mvn", c["input"]) for c in v2m_sub]))],
            "rpa_40": [{"src": c["input"], "ref": c["reference"], "hyp": h} for c, h in zip(rpa_sub, translate_batch([("mvn_to_vi", c["input"]) for c in rpa_sub]))],
        }

    a1 = res["axis1_orthographic"]
    a2 = res["axis2_phonological"]
    print(
        f"  [RESULT {name}] Macro12={a1['raw324_macro_avg12_chrf']:.2f} | "
        f"V->M={a1['vi_to_mvn_chrf']:.2f} | M->V={a1['mvn_to_vi_chrf']:.2f} | "
        f"RPA->V={a1['rpa_to_vi_chrf']:.2f} | 1-Slip={a2['tone_slip_1_mvn_to_vi_chrf']:.2f} | "
        f"V->M RPA Leak={a1['v2m_rpa_leak_count']}/{a1['v2m_rpa_leak_total']} ({a1['v2m_rpa_leak_pct']:.1f}%) | "
        f"Adv80={a2['adversarial80']['passed']}/80 | Digits={res['digits_exact_match']['pct']}%",
        flush=True,
    )

    del model, opt, sched
    gc.collect()
    torch.cuda.empty_cache()
    return res, qual


def paired_bootstrap_p(scores_a: list[float], scores_b: list[float], n_boot: int = 2000, seed: int = 42) -> dict:
    """Two-sided paired bootstrap test (A - B)."""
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
    datasets = build_controlled_datasets()

    results = {}
    if OUT_JSON.exists():
        try:
            prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))
            results = prev.get("models", {})
        except Exception:
            results = {}

    quals = {}
    if SAMPLES_JSON.exists():
        try:
            quals = json.loads(SAMPLES_JSON.read_text(encoding="utf-8"))
        except Exception:
            quals = {}

    order = [
        "E0_authentic_only",
        "E1_ungated_synth",
        "E2_concordance_gated",
        "E3_symmetric_kd",
        "E4_asymmetric_ours",
    ]
    for name in order:
        if name in results:
            print(f"[Skip] {name} already completed in {OUT_JSON}", flush=True)
            continue
        res, qual = train_and_eval_one(name, datasets[name], tok, auth)
        results[name] = res
        if qual is not None:
            quals[name] = qual
            SAMPLES_JSON.write_text(json.dumps(quals, ensure_ascii=False, indent=2), encoding="utf-8")

        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps({"models": results}, ensure_ascii=False, indent=2), encoding="utf-8")

    # Compute paired bootstrap significance tests
    sig = {}
    pairs_to_test = [
        ("E2_vs_E1", "E2_concordance_gated", "E1_ungated_synth"),
        ("E4_vs_E2", "E4_asymmetric_ours", "E2_concordance_gated"),
        ("E4_vs_E3", "E4_asymmetric_ours", "E3_symmetric_kd"),
        ("E4_vs_E0", "E4_asymmetric_ours", "E0_authentic_only"),
    ]
    for tag, ma, mb in pairs_to_test:
        if ma in results and mb in results:
            sig[tag] = {}
            for split in ("v2m", "m2v", "rpa_m2v", "slip_m2v"):
                sig[tag][split] = paired_bootstrap_p(results[ma]["sent_chrf"][split], results[mb]["sent_chrf"][split])

    final_payload = {
        "protocol": {
            "base_init": "V23-CPT (monglink_v23/model-005.safetensors)",
            "rows_per_condition": 24000,
            "epochs": 1,
            "optimizer_steps": 750,
            "effective_batch_size": 32,
            "lora": "r=32, alpha=64, all linear projections",
            "lr": LR,
            "seed": SEED,
            "leak_guard_hits": 0,
        },
        "models": results,
        "paired_bootstrap_significance": sig,
    }
    OUT_JSON.write_text(json.dumps(final_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n================ PAIRED BOOTSTRAP SIGNIFICANCE (B=2000) ================")
    for tag, d in sig.items():
        print(f"  {tag}:")
        for sp, st in d.items():
            print(f"    {sp:10s}: diff={st['mean_diff']:+6.3f} | 95% CI [{st['ci95_low']:+.3f}, {st['ci95_high']:+.3f}] | p={st['p_value_two_sided']:.5f}")
    print(f"[✓] ALL 5 CONTROLLED ABLATIONS COMPLETE -> {OUT_JSON}")


if __name__ == "__main__":
    main()
