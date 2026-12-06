#!/usr/bin/env python3
"""
V25 shard 6: back-translation distillation of NEW authentic MVN (s6a web sentences + s6b short clauses).
Runs on Colab RTX PRO 6000 (96 GB) BEFORE the student SFT. Same recipe as V23 s5a_101k:

  teachers  : Hy-MT3-7B LoRA teacher (both directions) + Qwen2.5-14B-Instruct LoRA verifier (MVN->VI only),
              trained on the clean V25 training file (single-turn rows). Skipped when --teacher7 / --verifier
              point to existing merged models (e.g. a Drive copy of the V23 teachers).
  translate : pass 1 teacher MVN->VI, pass 2 verifier MVN->VI, pass 3 teacher round-trip VI->MVN (vLLM, cached)
  filter    : dual-teacher agreement + round-trip chrF + hygiene (CJK, digits, polarity poison, copy, length
              ratio, LeakGuard on the Vietnamese side). The Hmong side is the untouched human text.
  merge     : write s6 pairs in the allowed directions (Báo Sơn La 'ia' spelling variant -> MVN->VI only),
              append to the V25 training file -> train_v25_s6.jsonl (+ manifest, leak assertion).

Usage (Colab):
  python g4_v25/distill_s6_colab.py --stage all --train-file data_v25_hy_mt3/train_v25.jsonl --work-dir /content/v25_s6
"""
from __future__ import annotations

import argparse
import gc
import json
import random
import shutil
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "g4_v23"))
import hygiene_v25 as H  # noqa: E402
import hygiene_v23 as hyg  # noqa: E402

POOL_DIR = H.V25_DATA / "s6_pool"
OUT_DIR = H.V25_DATA / "s6_distilled"

# QE thresholds (s5a_101k used agree >= 62, rt >= 58 / 52 for >= 35 words). Short clauses get a stricter
# agreement bar: two teachers disagreeing on a 2-6 word fragment usually means the fragment is ambiguous alone.
QE = {
    "sentence": {"agree": 62.0, "rt": 58.0, "rt_long": 52.0},
    "clause": {"agree": 70.0, "rt": 55.0, "rt_long": 55.0},
}
MAX_VI_MVN_CHRF = 60.0     # Vietnamese output that still looks like the MVN input = untranslated copy
LEN_RATIO = (0.4, 2.6)     # VI words / MVN words


def pipe():
    import run_v23_pipeline as P  # g4_v23: build_safe_cfg, load_bf16_model, make_length_bucket_trainer, run_vllm_batch
    return P


def load_pairs(train_file: Path) -> list[dict]:
    rows = []
    for r in H.iter_jsonl(train_file):
        p = H.parse_training_row(r)
        if p and p["direction"] in ("vi_to_mvn", "mvn_to_vi") and not p["history"] and p["vi"] and p["mvn"]:
            rows.append(p)
    return rows


# ------------------------------------------------------------------ teachers
def train_teacher7(rows, out_dir: Path, ckpt_dir: Path, smoke: bool):
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoTokenizer
    from trl import SFTConfig
    P = pipe()
    base = hyg.DEFAULT_TEACHER7_ID
    tok = AutoTokenizer.from_pretrained(base)
    eos = tok.eos_token or hyg.HY7_EOS
    ds = Dataset.from_list([{
        "prompt": hyg.format_chat_prompt(tok, r["direction"], r["vi"] if r["direction"] == "vi_to_mvn" else r["mvn"]),
        "completion": (r["mvn"] if r["direction"] == "vi_to_mvn" else r["vi"]) + eos} for r in rows])
    print(f"[teacher7] {base} rows={len(ds):,}", flush=True)
    model = P.load_bf16_model(base)
    cfg = P.build_safe_cfg(SFTConfig, output_dir=str(ckpt_dir), num_train_epochs=1, max_steps=15 if smoke else -1,
                           max_length=512, per_device_train_batch_size=8, gradient_accumulation_steps=8,
                           learning_rate=1.2e-4, lr_scheduler_type="cosine", warmup_ratio=0.03, bf16=True,
                           optim="adamw_torch_fused", gradient_checkpointing=False, completion_only_loss=True,
                           logging_steps=25, save_strategy="no" if smoke else "steps", save_steps=500,
                           save_total_limit=1, report_to="none", dataloader_num_workers=4, dataloader_pin_memory=True)
    peft = LoraConfig(r=64, lora_alpha=128, target_modules="all-linear", lora_dropout=0.0, task_type="CAUSAL_LM")
    tr = P.make_length_bucket_trainer(model=model, args=cfg, train_dataset=ds, processing_class=tok, peft_config=peft)
    tr.train(resume_from_checkpoint=(not smoke) and any(ckpt_dir.glob("checkpoint-*")))
    out_dir.mkdir(parents=True, exist_ok=True)
    tr.model.merge_and_unload().save_pretrained(out_dir, safe_serialization=True)
    tok.save_pretrained(out_dir)
    shutil.rmtree(ckpt_dir, ignore_errors=True)
    del tr, model
    gc.collect(); torch.cuda.empty_cache()


def train_verifier14(rows, out_dir: Path, ckpt_dir: Path, smoke: bool):
    import torch
    from datasets import Dataset
    from peft import LoraConfig
    from transformers import AutoTokenizer
    from trl import SFTConfig
    P = pipe()
    base = hyg.DEFAULT_VERIFIER14_ID
    tok = AutoTokenizer.from_pretrained(base)
    m2v = [r for r in rows if r["direction"] == "mvn_to_vi"]
    ds = Dataset.from_list([{
        "prompt": f"<|im_start|>system\n{hyg.SYS_PROMPT}<|im_end|>\n<|im_start|>user\n"
                  f"{hyg.format_user_content('mvn_to_vi', r['mvn'])}<|im_end|>\n<|im_start|>assistant\n",
        "completion": r["vi"] + "<|im_end|>"} for r in m2v])
    print(f"[verifier14] {base} rows={len(ds):,} (MVN->VI only)", flush=True)
    model = P.load_bf16_model(base)
    cfg = P.build_safe_cfg(SFTConfig, output_dir=str(ckpt_dir), num_train_epochs=1, max_steps=12 if smoke else -1,
                           max_length=448, per_device_train_batch_size=4, gradient_accumulation_steps=16,
                           learning_rate=1.0e-4, lr_scheduler_type="cosine", warmup_ratio=0.03, bf16=True,
                           optim="adamw_torch_fused", gradient_checkpointing=True, completion_only_loss=True,
                           logging_steps=25, save_strategy="no" if smoke else "steps", save_steps=500,
                           save_total_limit=1, report_to="none", dataloader_num_workers=4, dataloader_pin_memory=True)
    peft = LoraConfig(r=64, lora_alpha=128, target_modules="all-linear", lora_dropout=0.0, task_type="CAUSAL_LM")
    tr = P.make_length_bucket_trainer(model=model, args=cfg, train_dataset=ds, processing_class=tok, peft_config=peft)
    tr.train(resume_from_checkpoint=(not smoke) and any(ckpt_dir.glob("checkpoint-*")))
    out_dir.mkdir(parents=True, exist_ok=True)
    tr.model.merge_and_unload().save_pretrained(out_dir, safe_serialization=True)
    tok.save_pretrained(out_dir)
    shutil.rmtree(ckpt_dir, ignore_errors=True)
    del tr, model
    gc.collect(); torch.cuda.empty_cache()


# ------------------------------------------------------------------ translate
def load_pool(smoke: bool) -> list[dict]:
    pool = []
    for fn in ("s6a_web_new_sentences.jsonl", "s6b_short_clauses.jsonl"):
        pool += list(H.iter_jsonl(POOL_DIR / fn))
    if smoke:
        random.Random(1).shuffle(pool)
        pool = pool[:200]
    return pool


def translate(pool, teacher7: str, verifier: str, cache: Path):
    if cache.exists():
        return [json.loads(l) for l in cache.open(encoding="utf-8") if l.strip()]
    from transformers import AutoTokenizer
    P = pipe()
    t7 = AutoTokenizer.from_pretrained(teacher7)
    t14 = AutoTokenizer.from_pretrained(verifier)
    eos7 = t7.eos_token or hyg.HY7_EOS
    eos14 = t14.eos_token or "<|im_end|>"
    print(f"[translate] pass1 {teacher7} MVN->VI x{len(pool):,}", flush=True)
    vi7 = P.run_vllm_batch(teacher7, [hyg.format_chat_prompt(t7, "mvn_to_vi", r["mvn"]) for r in pool], [eos7])
    print(f"[translate] pass2 {verifier} MVN->VI", flush=True)
    vi14 = P.run_vllm_batch(verifier, [hyg.format_chat_prompt(t14, "mvn_to_vi", r["mvn"]) for r in pool], [eos14])
    print(f"[translate] pass3 {teacher7} round-trip VI->MVN", flush=True)
    rt = P.run_vllm_batch(teacher7, [hyg.format_chat_prompt(t7, "vi_to_mvn", H.norm_text(v)) for v in vi7], [eos7])
    out = []
    with cache.open("w", encoding="utf-8") as f:
        for r, a, b, c in zip(pool, vi7, vi14, rt):
            r = {**r, "vi_7b": H.norm_text(a), "vi_14b": H.norm_text(b), "mvn_rt": H.norm_text(c)}
            out.append(r)
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return out


# ------------------------------------------------------------------ filter + merge
def qe_filter(rows):
    from sacrebleu.metrics import CHRF
    chrf = CHRF()
    guard = H.LeakGuard(H.load_protected_strings())
    kept, rejected, stats = [], [], Counter()
    for r in rows:
        kind = r.get("kind", "sentence")
        mvn, vi, vi14, rt = r["mvn"], r["vi_7b"], r["vi_14b"], r["mvn_rt"]
        nw_m, nw_v = len(mvn.split()), len(vi.split())
        why = ""
        if not vi or H.has_cjk_thai(vi):
            why = "empty_or_cjk"
        elif not hyg.digits_match(vi, mvn):
            why = "digits"
        elif hyg.is_semantically_poisoned(vi, mvn):
            why = "polarity_poison"
        elif chrf.sentence_score(vi, [mvn]).score > MAX_VI_MVN_CHRF:
            why = "untranslated_copy"
        elif not (LEN_RATIO[0] <= nw_v / max(1, nw_m) <= LEN_RATIO[1]):
            why = "length_ratio"
        elif guard.check(vi)[0]:
            why = "leak_vi"
        else:
            th = QE[kind]
            agree = chrf.sentence_score(vi, [vi14]).score if vi14 else 0.0
            rts = chrf.sentence_score(rt, [mvn]).score if rt else 0.0
            r["qe_agree"], r["qe_rt"] = round(agree, 1), round(rts, 1)
            if agree < th["agree"]:
                why = "qe_disagree"
            elif rts < (th["rt_long"] if nw_m >= 35 else th["rt"]):
                why = "qe_roundtrip"
        stats[f"{kind}:{why or 'kept'}"] += 1
        (rejected if why else kept).append({**r, "reject": why} if why else r)
    return kept, rejected, stats


def merge(kept, train_file: Path, out_file: Path, smoke: bool):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    guard = H.LeakGuard(H.load_protected_strings())
    existing = set()
    for r in H.iter_jsonl(train_file):
        p = H.parse_training_row(r)
        if p and p["mvn"]:
            existing.add(H.norm_key(p["mvn"]))
    pairs, dirs = [], Counter()
    for r in kept:
        if H.norm_key(r["mvn"]) in existing:
            continue
        for d in r.get("directions") or ["mvn_to_vi", "vi_to_mvn"]:
            pairs.append({"direction": d, "vi": r["vi_7b"], "mvn": r["mvn"], "source": f"v25_s6_{r['source']}",
                          "kind": r.get("kind", "sentence")})
            dirs[d] += 1
    shard = OUT_DIR / ("_smoke_s6_pairs.jsonl" if smoke else "s6_web_backtranslated_pairs.jsonl")
    with shard.open("w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    leak_hits = sum(guard.check(p["vi"])[0] or guard.check(p["mvn"])[0] for p in pairs)
    assert leak_hits == 0, f"leak_hits={leak_hits}"
    n_train = 0
    with out_file.open("w", encoding="utf-8") as f:
        for r in H.iter_jsonl(train_file):
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n_train += 1
        for p in pairs:
            src = p["vi"] if p["direction"] == "vi_to_mvn" else p["mvn"]
            tgt = p["mvn"] if p["direction"] == "vi_to_mvn" else p["vi"]
            f.write(json.dumps({"prompt": H.format_student_prompt(p["direction"], src),
                                "completion": tgt + H.HY18_EOS, "src_shard": p["source"],
                                "direction": p["direction"]}, ensure_ascii=False) + "\n")
    short = sum(len((p["vi"] if p["direction"] == "vi_to_mvn" else p["mvn"]).split()) <= 4 for p in pairs)
    return {"s6_pairs": len(pairs), "s6_directions": dict(dirs), "s6_short_src_le4": short,
            "train_rows_before": n_train, "train_rows_after": n_train + len(pairs), "leak_hits": leak_hits,
            "shard": str(shard), "merged_train_file": str(out_file)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["teachers", "translate", "filter", "all"], default="all")
    ap.add_argument("--train-file", default=str(H.V25_DATA / "train_v25.jsonl"))
    ap.add_argument("--out-train-file", default=str(H.V25_DATA / "train_v25_s6.jsonl"))
    ap.add_argument("--work-dir", default="/content/v25_s6")
    ap.add_argument("--teacher7", default="", help="existing merged Hy-MT3-7B teacher dir (skip training)")
    ap.add_argument("--verifier", default="", help="existing merged Qwen2.5-14B verifier dir (skip training)")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    work = Path(a.work_dir); work.mkdir(parents=True, exist_ok=True)
    global OUT_DIR
    if a.smoke:
        OUT_DIR = work / "s6_distilled_smoke"  # never touch the real data dir in smoke runs
    train_file = Path(a.train_file)
    t7 = a.teacher7 or str(work / "models/hy_mt3_7b_v25_teacher")
    v14 = a.verifier or str(work / "models/qwen25_14b_v25_verifier")

    if a.stage in ("teachers", "all"):
        rows = None
        if not (Path(t7) / "config.json").exists():
            rows = load_pairs(train_file)
            if a.smoke:
                rows = rows[:400]
            train_teacher7(rows, Path(t7), work / "ckpts/teacher7", a.smoke)
        if not (Path(v14) / "config.json").exists():
            rows = rows or load_pairs(train_file)
            if a.smoke:
                rows = rows[:400]
            train_verifier14(rows, Path(v14), work / "ckpts/verifier14", a.smoke)
    cache = work / ("_smoke_translations.jsonl" if a.smoke else "s6_translations.jsonl")
    if a.stage in ("translate", "all"):
        translate(load_pool(a.smoke), t7, v14, cache)
    if a.stage in ("filter", "all"):
        rows = [json.loads(l) for l in cache.open(encoding="utf-8") if l.strip()]
        kept, rejected, stats = qe_filter(rows)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        with (OUT_DIR / "s6_rejected.jsonl").open("w", encoding="utf-8") as f:
            for r in rejected:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        res = merge(kept, train_file, Path(a.out_train_file) if not a.smoke else work / "_smoke_train.jsonl", a.smoke)
        res["qe_stats"] = dict(sorted(stats.items()))
        res["thresholds"] = {"QE": QE, "MAX_VI_MVN_CHRF": MAX_VI_MVN_CHRF, "LEN_RATIO": LEN_RATIO}
        res["samples_kept"] = [{k: r[k] for k in ("mvn", "vi_7b", "vi_14b", "kind")} for r in random.Random(3).sample(kept, min(40, len(kept)))]
        json.dump(res, open(OUT_DIR / "manifest_s6_distilled.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(json.dumps({k: v for k, v in res.items() if k != "samples_kept"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
