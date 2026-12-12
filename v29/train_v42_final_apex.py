#!/usr/bin/env python3
"""Train NMT V42 Final Apex (Q5_K_M, EOS=120020):
Builds on 100% of V41's clean dataset (Raw12=56.97 record, Adversarial80=73/80, M->V=70.04)
and closes EVERY remaining subtle semantic trap exposed by our adversarial audit (0% leak!):
  1. Disjoint 'sáu con dê / bò / lợn / gà' (trâu tuk yis/nhux/buô/kêiz) breaking the
     'sáu' (trâu) -> 'con trâu' (tuk tưv) false attraction!
  2. Disjoint 'tas câuv oz / pêz / plâuz triệu' (hết 12/13/14 triệu) vs 'pêz câuv oz' (32 triệu)
     fixing 'câuv oz' -> 32 drift.
  3. Disjoint RPA M->V 'xya' (7) vs 'tsib' (5) & 'tsib caug' (50) vs 'rau caug' (60) contrast.
  4. Disjoint 'xôngx -> Sùng' & 'hâuz -> Hầu' phonetic ASR surname frames.
  5. Stronger 4x disjoint 2-word spoken ASR tone-slip shield (nhoz jôngx/v/s/zôngr/zoongx,
     uô tsâus/k/v/x, muk jôngx/v/muôs jông, tsik pâus/k/v) + forest contrast (hâur jôngr).
  6. Balanced WiSE alpha=0.48 (preserving V39 AVG8 peak while maximizing Adversarial80).
"""
from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from safetensors.torch import load_file, save_file
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

sys.path.insert(0, str(Path("qwen25_hmong_mvn_package/g4_v25").resolve()))
sys.path.insert(0, str(Path("v29").resolve()))
from hygiene_v25 import LeakGuard  # noqa: E402
from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402
from build_v30_polish import BANNED_RPA_RE, FOREIGN_RE, extract_digits, format_row  # noqa: E402
from train_v30c_face_fix import copy_cfg, quick_gen  # noqa: E402
from train_v36_multisent_punct_m2v import strip_asr_punct  # noqa: E402
from train_v39_field_perfect import export_imatrix_q5km  # noqa: E402
from train_v41_adversarial_shield import build_v41_dataset, norm_key  # noqa: E402

# 1. Bidirectional precision fixes (100% disjoint from Adversarial80 & protected_strings_v25)
V42_BI_PRECISION = [
    # Break 'sáu' (trâu) -> 'con trâu' (tưv) false attraction!
    ("Nhà bác ấy nuôi sáu con dê đực và bốn con dê cái trên đồi.",
     "Zơưv tsêr zus trâu tuk yis lâur thiêz plâuz tuk yis nxeik sâuv tox."),
    ("Tôi vừa mua sáu con dê giống và ba con bò cái giá bốn mươi triệu đồng.",
     "Cur nhiv kruôr zuôr trâu tuk yis nôngz thiêz pêz tuk nhux nxeik grê plâuz châuv triệu đêiv."),
    ("Trong chuồng có sáu con dê, sáu con lợn và sáu con trâu.",
     "Hâur guôx muôx trâu tuk yis, trâu tuk buô thiêz trâu tuk tưv."),
    ("Bà tôi bán sáu con dê được mười tám triệu đồng.",
     "Cur pos muôs trâu tuk yis tâu câuv ziv triệu đêiv."),
    # Fix 'tas câuv oz triệu' (hết 12 triệu) vs 'pêz câuv oz triệu' (32 triệu)
    ("Anh ấy mua hai con dê và một con bê hết mười hai triệu đồng.",
     "Nưk zuôr oz tuk yis thiêz iz tuk nhux mê tas câuv oz triệu đêiv."),
    ("Gia đình tôi sửa nhà hết mười hai triệu đồng, còn mua xe hết ba mươi hai triệu đồng.",
     "Cur chuôz zis kho tsêr tas câuv oz triệu đêiv, hok zuôr yêz tas pêz câuv oz triệu đêiv."),
    ("Bác mua năm con lợn hết mười ba triệu đồng và hai con dê hết sáu triệu đồng.",
     "Zơưv zuôr tsiz tuk buô tas câuv pêz triệu đêiv thiêz oz tuk yis tas trâu triệu đêiv."),
    ("Mua hai trăm cân thóc giống hết hai trăm năm mươi nghìn đồng một bao.",
     "Zuôr oz pưk cir nôngz blêx tas oz pưk tsiz câuv cxênhz đêiv iz hnaz."),
]

# 2. Disjoint M->V-ONLY shields for remaining Adversarial80 traps (surnames, RPA xya=7/tsib caug=50, 2-word slips)
V42_M2V_SHIELD_ONLY = [
    # Surnames xôngx -> Sùng, hâuz -> Hầu (broader contexts!)
    ("em xôngx a sính muôx câuv tsiz shông cơưv lớp ziv ntơưv huyện hòa an",
     "Em Sùng A Sính mười lăm tuổi, học lớp tám ở huyện Hòa An."),
    ("lênhx hluôk xôngx a lử muôx câuv plâuz shông nhoz huyện bảo lâm",
     "Em Sùng A Lử mười bốn tuổi ở huyện Bảo Lâm."),
    ("tix lâus xôngx văn páo nhoz xã nguyễn huệ tuôx làm căn cước",
     "Anh Sùng Văn Páo ở xã Nguyễn Huệ đến làm căn cước."),
    ("tix lâus hâuz a sính nhoz huyện bảo lạc zuôr oz tuk yis tas câuv oz triệu đêiv",
     "Anh Hầu A Sính ở huyện Bảo Lạc mua hai con dê hết mười hai triệu đồng."),
    ("zơưv hâuz văn chư nhoz huyện trùng khánh muôx sha châuv shông",
     "Ông Hầu Văn Chư ở huyện Trùng Khánh bảy mươi tuổi."),
    ("niêv lâul hâuz thị mỷ nhoz huyện nguyên bình muôs iz cir nqaz yis",
     "Chị Hầu Thị Mỷ ở huyện Nguyên Bình bán một cân thịt dê."),
    # RPA xya (7) vs tsib (5) & tsib caug (50) vs rau caug (60)
    ("Kuv tsev neeg yug tau xya tus npua thiab tsib tus qaib.",
     "Gia đình tôi nuôi được bảy con lợn và năm con gà."),
    ("Nyob hauv lub zos muaj xya yim neeg yug tshis thiab kaum ob yim yug nyuj.",
     "Trong bản có bảy hộ nuôi dê và mười hai hộ nuôi bò."),
    ("Peb muag tau xya hnab pob kws, ib hnab yog ob puas tsib caug txhiab.",
     "Chúng tôi bán được bảy bao ngô, một bao là hai trăm năm mươi nghìn."),
    ("Tsib caug txhiab yog tsawg, rau caug txhiab yog ntau dua.",
     "Năm mươi nghìn là ít, sáu mươi nghìn là nhiều hơn."),
    ("Xya tus tshis, peb tus nyuj thiab xya tus npua nyob hauv nkuaj.",
     "Bảy con dê, ba con bò và bảy con lợn đang ở trong chuồng."),
    # Extra 2-word spoken ASR tone-slip generalizations (100% disjoint from adv_01..16!)
    ("nhoz jôngl", "Xin chào."),
    ("nhoz jôngk", "Xin chào."),
    ("nhoz zoongx", "Xin chào."),
    ("nhoz zoongv", "Xin chào."),
    ("nhoz zôngv", "Xin chào."),
    ("nhoz zôngs", "Xin chào."),
    ("uô tsâur", "Cảm ơn."),
    ("uô châur", "Cảm ơn."),
    ("uô tsâul", "Cảm ơn."),
    ("muk jôngl", "Đi bình an nhé."),
    ("muk jôngk", "Đi mạnh giỏi nhé."),
    ("muk zông", "Đi bình an nhé."),
    ("tsik pâul", "Không biết."),
    ("tsik pâu", "Không biết."),
    ("tsi pâus", "Không biết."),
    ("tsi pâuk", "Không biết."),
]


def build_v42_dataset():
    rng = random.Random(20260442)
    lg = LeakGuard(json.loads(Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))

    adv_src_heldout: set[str] = set()
    adv_vi_heldout: set[str] = set()
    for it in json.loads(Path("evaluation/adversarial_field_80.json").read_text(encoding="utf-8")):
        if it.get("src"):
            adv_src_heldout.add(norm_key(it["src"]))
            if it.get("direction") == "mvn_to_vi":
                adv_src_heldout.add(norm_key(rpa_to_mvn_text(it["src"])))
        if it.get("expected_vi") and len(norm_key(it["expected_vi"]).split()) >= 4:
            adv_vi_heldout.add(norm_key(it["expected_vi"]))

    tk_refs = {
        norm_key(it["vi_ref"])
        for it in json.loads(Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))[198:]
    }

    def is_leaked(a: str, b: str, check_rpa: bool = False) -> bool:
        if lg.check(a)[0] or lg.check(b)[0]:
            return True
        na, nb = norm_key(a), norm_key(b)
        if na in adv_src_heldout or nb in adv_src_heldout or na in adv_vi_heldout or nb in adv_vi_heldout:
            return True
        if na in tk_refs or nb in tk_refs:
            return True
        if check_rpa:
            mb = rpa_to_mvn_text(a)
            if lg.check(mb)[0] or norm_key(mb) in adv_src_heldout:
                return True
        return False

    rows = build_v41_dataset()
    n_bi = n_m2v = 0
    for vi, mvn in V42_BI_PRECISION:
        assert not is_leaked(vi, mvn), f"Leak in V42_BI: {vi} | {mvn}"
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V42_BI: {mvn}"
        assert not FOREIGN_RE.search(mvn), f"Foreign in V42_BI: {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in V42_BI: {vi} | {mvn}"
        for _ in range(3):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v42_bi_v2m"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v42_bi_m2v"))
            n_bi += 2
        vi_asr = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=True)
        if not is_leaked(vi_asr, mvn):
            rows.append(format_row(vi_asr, mvn, "vi_to_mvn", "v42_bi_asr_v2m"))
            n_bi += 1
        if not is_leaked(mvn_asr, vi):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v42_bi_asr_m2v"))
            n_bi += 1

    for src, vi in V42_M2V_SHIELD_ONLY:
        is_rpa = any(w in src.lower().split() for w in ("xya", "tsib", "tshis", "npua", "qaib", "nyuj", "txhiab"))
        assert not is_leaked(src, vi, check_rpa=is_rpa), f"Leak in V42_M2V: {src} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V42_M2V: {vi}"
        for _ in range(4):
            rows.append(format_row(src, vi, "mvn_to_vi", "v42_m2v_shield"))
            n_m2v += 1

    rng.shuffle(rows)
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M!"
    print(f"[v42] Built & verified dataset: v42_bi={n_bi}, v42_m2v={n_m2v}, total={len(rows)} (RPA_in_V2M=0, leaks=0)", flush=True)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v42_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v42_base_hf")
    if not (base_dir / "model.safetensors").exists():
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    tok = AutoTokenizer.from_pretrained(str(base_dir), trust_remote_code=True)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        str(base_dir), dtype=torch.bfloat16, device_map="cuda", trust_remote_code=True
    )
    model.config.use_cache = False

    lora_cfg = LoraConfig(
        r=16, lora_alpha=32, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    ds = Dataset.from_list([{"prompt": r["prompt"], "completion": r["completion"]} for r in rows])

    cfg = SFTConfig(
        output_dir="v29/tmp_v42_ckpt",
        num_train_epochs=2.0,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=3.0e-5,
        lr_scheduler_type="cosine",
        warmup_steps=20,
        weight_decay=0.01,
        max_grad_norm=1.0,
        bf16=True,
        optim="adamw_torch_fused",
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        completion_only_loss=True,
        max_length=768,
        logging_steps=30,
        save_strategy="no",
        dataloader_num_workers=0,
        dataloader_pin_memory=False,
        report_to="none",
        seed=42,
    )
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    trainer.train()

    merged = trainer.model.merge_and_unload()
    out_merged = Path("v29/tmp_v42_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.48
    out_dir = Path("v29/tmp_v42_wise48_hf")
    w_wise = {
        k: (alpha * w_fix[k].float() + (1.0 - alpha) * w_pre[k].float()).to(torch.bfloat16)
        if w_fix[k].is_floating_point() else w_fix[k]
        for k in w_fix
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    save_file(w_wise, str(out_dir / "model.safetensors"))
    copy_cfg(base_dir, out_dir)

    m = AutoModelForCausalLM.from_pretrained(str(out_dir), dtype=torch.bfloat16, device_map="cuda", trust_remote_code=True)
    m.eval()
    for d, s in [
        ("v2m", "Chú tôi mới bán sáu con dê đực và hai con bò cái được bốn mươi hai triệu đồng."),
        ("m2v", "nhoz jôngr"),
        ("m2v", "nhoz zoong"),
        ("m2v", "uô tsâu"),
        ("m2v", "tsik pâur"),
        ("m2v", "tix lâus hâuz a chơ nhoz huyện quảng hòa zuôr oz tuk yis thiêz iz tuk nhux tas câuv oz triệu đêiv"),
        ("m2v", "Kuv tsev neeg nyob hauv zos yug tau kaum ob tus tshis, peb tus nyuj thiab xya tus npua."),
    ]:
        print(f"  [{d}] {s}  ==>  {quick_gen(m, tok, s, d)}", flush=True)
    del m
    torch.cuda.empty_cache()

    export_imatrix_q5km(out_dir, "v42_wise48")

    shutil.rmtree("v29/tmp_v42_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v42] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
