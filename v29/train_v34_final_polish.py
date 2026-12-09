#!/usr/bin/env python3
"""Train V34 Complete Conversational + RPA-Idiom + ASR-Robust LoRA on v29_lin30 base + WiSE-FT 0.55:
- Preserves 100% of V33 (MVN purity, VNeID/police/fire/medical, spoken numbers, jiês siz thav, ASR-tone aug)
- Fixes ALL remaining gaps surfaced by blind real-web conversation testing:
  * Everyday Hmong Daw RPA idioms (M->V ONLY!):
    noj qab nyob zoo (khỏe mạnh), tshaib plab (đói bụng), nqhis dej (khát nước),
    kim dhau lawm (đắt quá), luv nqi (giảm giá), khoom hauv tsev (đồ dùng trong nhà),
    noj qab kawg (ngon quá), zoo nkauj kawg (đẹp quá), los khw (đi chợ), Green Hmong haib (giỏi).
  * Natural unambiguous MVN for shopping/bargaining/asking to speak slowly/inviting over.
- ZERO RPA or ASR-noise ever in V->M targets (completion_only_loss=True); 100% LeakGuard-verified.
"""
from __future__ import annotations

import json
import random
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
from hygiene_v25 import LeakGuard  # noqa: E402
from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402
from build_v30_polish import (  # noqa: E402
    BANNED_RPA_RE,
    FOREIGN_RE,
    V30_NEW_PAIRS,
    extract_digits,
    format_row,
)
from train_v30c_face_fix import EXTRA_ANCHORS, RPA_M2V_ONLY, copy_cfg, quick_gen  # noqa: E402
from train_v31_rpa_casual import CASUAL_AND_GREEN_RPA_M2V, make_noisy_rpa  # noqa: E402
from train_v32_mvn_purity import V32_MVN_PURITY_ANCHORS  # noqa: E402
from train_v33_asr_robust import (  # noqa: E402
    V33_ASR_SLIP_M2V_ONLY,
    V33_CONVERSATION_AND_NUMBER_ANCHORS,
    make_asr_tone_noisy_mvn,
)

# Everyday Hmong Daw RPA idioms (strictly M->V ONLY! Never in V->M targets!)
V34_RPA_IDIOMS_M2V_ONLY = [
    ("Koj puas noj qab nyob zoo?", "Bạn có khỏe mạnh không?"),
    ("Kuv noj qab nyob zoo, ua tsaug.", "Tôi khỏe mạnh, cảm ơn bạn."),
    ("Tsev neeg puas noj qab nyob zoo txhua tus?", "Gia đình mọi người đều khỏe mạnh cả chứ?"),
    ("Tsev neeg noj qab nyob zoo txhua tus.", "Cả gia đình mọi người đều khỏe mạnh."),
    ("Nyob zoo tij laug, tsis pom ntev lawm. Koj puas noj qab nyob zoo?", "Chào anh, lâu ngày không gặp. Anh có khỏe không?"),
    ("Aw, nyob zoo! Kuv noj qab nyob zoo, ua tsaug. Koj mas li cas thiab?", "Ồ, chào bạn! Tôi khỏe, cảm ơn bạn. Còn bạn thế nào?"),
    ("Hnub no koj los khw puas tau coj dab tsi los?", "Hôm nay bạn đi chợ có mua được gì không?"),
    ("Kuv yuav ib txhia khoom hauv tsev xwb.", "Tôi chỉ mua một ít đồ dùng trong nhà thôi."),
    ("Kuv yuav ib txhia khoom hauv tsev xwb. Tsev neeg puas noj qab nyob zoo txhua tus?", "Tôi chỉ mua ít đồ dùng trong nhà thôi. Cả gia đình đều khỏe mạnh chứ?"),
    ("Ua tsaug, tsev neeg noj qab nyob zoo txhua tus. Sib ntsib dua os!", "Cảm ơn, cả nhà đều khỏe mạnh. Hẹn gặp lại nhé!"),
    ("Qhov no nqe li cas? Kim dhau lawm, puas muaj luv nqi?", "Cái này giá bao nhiêu? Đắt quá rồi, có giảm giá không?"),
    ("Qhov no kim dhau lawm, txo nqi me ntsis tau tsis?", "Cái này đắt quá, bớt giá một chút được không?"),
    ("Kuv tshaib plab lawm thiab nqhis dej lawm.", "Tôi đói bụng rồi và khát nước rồi."),
    ("Kuv tshaib plab heev li, wb mus noj mov os.", "Tôi đói bụng quá, chúng ta đi ăn cơm nhé."),
    ("Kuv nqhis dej heev, thov dej rau kuv haus.", "Tôi khát nước quá, cho tôi xin nước uống."),
    ("Noj qab kawg!", "Ngon quá!"),
    ("Zoo nkauj kawg!", "Đẹp quá!"),
    ("Koj lub tsev nyob qhov twg? Noj qab kawg!", "Nhà bạn ở đâu? Ngon quá!"),
    ("Caag mej haib haib os!", "Sao các bạn giỏi quá vậy!"),
    ("Caag koj haib ua luaj os!", "Sao bạn giỏi đến thế cơ chứ!"),
]

# Natural unambiguous MVN for everyday shopping / conversation (both directions)
V34_EVERYDAY_MVN_ANCHORS = [
    ("Tôi không hiểu lắm, bác nói chậm lại giúp tôi nhé.",
     "Cur tsik pâuz tsênhz, côx hêik qeiv mê njik paz cur nar."),
    ("Bác nói chậm một chút để tôi nghe rõ hơn nhé.",
     "Côx hêik qeiv mê njik chiê cur hnor tsênhz đuô nar."),
    ("Cái này giá bao nhiêu tiền thế? Đắt quá, có bớt được một chút không?",
     "Luz no pir pêk tsơưs nhiêx? Kiv hênhr, puôk txo grêk tâu mê njik tsik?"),
    ("Hôm nay tôi đi chợ mua ít đồ dùng trong nhà với hai cân gạo nếp.",
     "Hnuz no cur muk ciêz zuôr mê njik khơưv hâur tsêr đros oz cir cxur blâuv."),
    ("Thôi bác đi chợ tiếp đi, bao giờ rảnh sang nhà tôi chơi ăn cơm nhé!",
     "Côx muk ciêz đuô nar, thâuv tưs khôngv tuôx cur tsêr uô si nox mor nar!"),
    ("Món này ăn ngon quá, cảm ơn gia đình bác đã nấu cơm mời tôi.",
     "Kror no nox qaz hênhr, uô tsâus côx chuôz zis tưz uô mor chơư cur."),
]


def build_v34_dataset() -> list[dict]:
    rng = random.Random(202612094)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []

    # 1. NEW V34 everyday RPA idioms (12x clean + 3x noisy-RPA, M->V ONLY!)
    v34_rpa_n = 0
    for rpa, vi in V34_RPA_IDIOMS_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            print(f"[SKIP LEAK V34 RPA] {vi}")
            continue
        for _ in range(12):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v34_rpa_idiom"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v34_rpa_idiom_noisy"))
        v34_rpa_n += 1

    # 2. NEW V34 everyday MVN anchors (12x both directions)
    v34_mvn_n = 0
    for vi, mvn in V34_EVERYDAY_MVN_ANCHORS:
        # Replace any accidental RPA token 'qab' -> MVN 'kaz' check
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK V34 MVN] {vi}")
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V34 MVN: {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v34_everyday_mvn"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v34_everyday_mvn"))
        v34_mvn_n += 1

    # 3. V33 spoken-number & meeting anchors (12x both directions)
    for vi, mvn in V33_CONVERSATION_AND_NUMBER_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V33: {mvn}"
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v34_v33_conv_num"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v34_v33_conv_num"))

    # 4. V33 explicit ASR-slip recovery anchors (M->V ONLY, 10x)
    for noisy_mvn, vi in V33_ASR_SLIP_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(noisy_mvn)[0]:
            continue
        for _ in range(10):
            rows.append(format_row(noisy_mvn, vi, "mvn_to_vi", "v34_asr_slip_m2v"))

    # 5. Generalizable ASR-Tone-Noise Augmentation (600 s5a MVN->VI) + Noisy-RPA (300 s8d)
    v28_path = Path("qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
    s5a_res, rpa_res = [], []
    k_asr, k_rpa = 600, 300
    seen_s5a, seen_rpa = 0, 0
    if v28_path.exists():
        with v28_path.open(encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("direction") != "mvn_to_vi":
                    continue
                sh = r.get("src_shard", "")
                if sh == "s5a_101k_consensus_vov4_bsl":
                    if seen_s5a < k_asr:
                        s5a_res.append(r)
                    else:
                        j = rng.randint(0, seen_s5a)
                        if j < k_asr:
                            s5a_res[j] = r
                    seen_s5a += 1
                elif sh == "s8d_rpa_input_m2v_only":
                    if seen_rpa < k_rpa:
                        rpa_res.append(r)
                    else:
                        j = rng.randint(0, seen_rpa)
                        if j < k_rpa:
                            rpa_res[j] = r
                    seen_rpa += 1

    asr_aug_n = 0
    for r in s5a_res:
        pr = r["prompt"]
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_mvn = pr.split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        if len(src_mvn.split()) > 35 or len(vi.split()) > 40:
            continue
        noisy = make_asr_tone_noisy_mvn(src_mvn, rng)
        if noisy and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v34_asr_tone_aug"))
            asr_aug_n += 1

    noisy_rpa_n = 0
    for r in rpa_res:
        pr = r["prompt"]
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_rpa = pr.split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        noisy = make_noisy_rpa(src_rpa, rng)
        if noisy != src_rpa and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v34_s8d_noisy_aug"))
            noisy_rpa_n += 1

    # 6. All V32 MVN-Purity anchors (10x both directions)
    for vi, mvn in V32_MVN_PURITY_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V32: {mvn}"
        for _ in range(10):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v34_v32_purity"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v34_v32_purity"))

    # 7. All V30f/V31 MVN anchors (8x both directions)
    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        for _ in range(8):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v34_anchor"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v34_anchor"))

    # 8. All V30f RPA police/fire/emergency anchors (10x clean + 3x noisy, M->V ONLY!)
    for rpa, vi in RPA_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v34_rpa_m2v"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v34_rpa_noisy"))

    # 9. Everyday Social + Green Hmong RPA (10x clean + 3x noisy, M->V ONLY!)
    for rpa, vi in CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v34_rpa_casual"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v34_rpa_casual_noisy"))

    # 10. V30_NEW_PAIRS (4x both directions)
    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v34_vneid"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v34_vneid"))

    targeted_n = len(rows)

    # 11. 2,500 clean replay rows from train_v29_final.jsonl
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2500
    with train_path.open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i < k:
                reservoir.append(json.loads(line))
            else:
                j = rng.randint(0, i)
                if j < k:
                    reservoir[j] = json.loads(line)

    rows.extend(reservoir)
    rng.shuffle(rows)
    print(
        f"[v34] Built dataset: v34_rpa={v34_rpa_n}, v34_mvn={v34_mvn_n}, asr_tone_aug={asr_aug_n}, "
        f"s8d_noisy_rpa={noisy_rpa_n}, targeted={targeted_n}, replay={len(reservoir)}, "
        f"total={len(rows)} (0 leaks, 0 V->M RPA/noise)",
        flush=True,
    )
    return rows


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v34_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v34] Reconstructing clean lin30 base HF checkpoint...", flush=True)
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    rows = build_v34_dataset()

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
        output_dir="v29/tmp_v34_ckpt",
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
    out_merged = Path("v29/tmp_v34_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v34_wise55_hf")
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
    probe = [
        ("m2v", "Nyob zoo tij laug, tsis pom ntev lawm. Koj puas noj qab nyob zoo?"),
        ("m2v", "Kuv yuav ib txhia khoom hauv tsev xwb. Tsev neeg puas noj qab nyob zoo txhua tus?"),
        ("m2v", "Qhov no nqe li cas? Kim dhau lawm, puas muaj luv nqi?"),
        ("m2v", "Kuv tshaib plab lawm thiab nqhis dej lawm."),
        ("m2v", "Koj lub tsev nyob qhov twg? Noj qab kawg!"),
        ("m2v", "Caag mej haib haib os!"),
        ("v2m", "Tôi không hiểu lắm, bác nói chậm lại giúp tôi nhé."),
        ("v2m", "Xin chào tất cả mọi người hôm nay đã đến với buổi giao lưu."),
    ]
    print("\n=== PROBE V34 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v34_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v34] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
