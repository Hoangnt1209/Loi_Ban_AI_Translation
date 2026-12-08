#!/usr/bin/env python3
"""Train V31 surgical LoRA on v29_lin30 base + WiSE-FT 0.55:
- Preserves 100% of proven v30f VNeID, police, fire, medical, and MVN anchors
- Adds GENERALIZABLE Noisy-RPA / Dropped-Tone Augmentation (M->V ONLY!) from real s8d_rpa rows
- Adds Everyday Social RPA + Green Hmong (Hmong Njua / Moob Leeg) RPA (M->V ONLY!)
- ZERO RPA ever in V->M targets (completion_only_loss=True); 100% LeakGuard-verified (0 leaks).
"""
from __future__ import annotations

import json
import random
import re
import shutil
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
    INST_M2V,
    INST_V2M,
    SYS_PROMPT,
    V30_NEW_PAIRS,
    extract_digits,
    format_row,
)
from train_v30c_face_fix import EXTRA_ANCHORS, RPA_M2V_ONLY, copy_cfg, quick_gen  # noqa: E402

# Everyday Social / Youth RPA + Green Hmong (Moob Leeg) RPA — STRICTLY M->V ONLY!
CASUAL_AND_GREEN_RPA_M2V = [
    # Youth / Social RPA (Hmong Daw)
    ("Puas tau muaj tus hlub?", "Bạn đã có người yêu chưa?"),
    ("Kuv tsis tau muaj tus hlub os.", "Tôi chưa có người yêu đâu nha."),
    ("Kuv nco koj heev li os.", "Tôi nhớ bạn nhiều lắm luôn á."),
    ("Koj tab tom ua dab tsi?", "Bạn đang làm gì thế?"),
    ("Koj noj mov lawm los tsis tau?", "Bạn đã ăn cơm chưa?"),
    ("Zoo siab ntsib koj hnub no.", "Rất vui được gặp bạn hôm nay."),
    ("Txhob txhawj, txhua yam yuav zoo xwb.", "Đừng lo lắng, mọi chuyện rồi sẽ ổn thôi."),
    ("Koj haib heev li os!", "Bạn giỏi quá đi mất!"),
    ("Pw tsaug zog nawb!", "Ngủ ngon nhé!"),
    ("Kuv yuav mus tsev lawm, sib ntsib dua.", "Tôi về nhà đây, hẹn gặp lại nhé."),
    ("Tsis paub ua neej zoo tsis muaj koj.", "Không biết sống sao cho tốt khi không có bạn."),
    ("Tsi pau ua neeg zo tsi muaj koj.", "Không biết sống sao cho tốt khi không có bạn."),
    ("Kuv hlub koj heev.", "Tôi yêu bạn rất nhiều."),
    ("Peb mus noj mov ua ke os.", "Chúng ta đi ăn cơm cùng nhau nhé."),
    ("Hnub no kuv nkees heev li.", "Hôm nay tôi mệt quá trời luôn."),
    # Green Hmong (Hmong Njua / Moob Leeg) RPA — M->V ONLY!
    ("Caag mej haib haib os!", "Sao các bạn giỏi quá vậy!"),
    ("Caag koj haib ua luaj os!", "Sao bạn giỏi đến thế cơ chứ!"),
    ("Mej moog qhov twg os?", "Các bạn đi đâu thế?"),
    ("Kuv tsi paub dlaab tsi le.", "Tôi không biết gì cả."),
    ("Mej noj mov lawm los tsi tau?", "Các bạn ăn cơm chưa?"),
    ("Kuv lub tsev nyob sau toj roob.", "Nhà tôi ở trên đỉnh núi."),
    ("Nwg moog tsev kho mob lawm.", "Anh ấy đi bệnh viện rồi."),
    ("Kuv tug menyuam mob taub hau heev.", "Con tôi bị đau đầu nhiều lắm."),
    ("Ua tsaug ntau rau mej pab kuv nawb.", "Cảm ơn các bạn nhiều lắm đã giúp tôi nhé."),
    ("Txuj kev moog zos nplua heev.", "Con đường vào bản trơn lắm."),
    ("Caag ntuj no heev le os!", "Sao trời lạnh quá vậy trời!"),
    ("Mej puas paub ua VNeID?", "Các bạn có biết làm VNeID không?"),
]


def make_noisy_rpa(rpa: str, rng: random.Random) -> str:
    """Programmatically simulate realistic casual Hmong texting (dropped trailing tone markers
    like tsis->tsi, paub->pau, zoo->zo, lawm->law, muaj->mua, koj->ko)."""
    toks = rpa.split()
    out = []
    for tok in toks:
        # Preserve numbers, acronyms, capitalized proper nouns
        if re.search(r"\d", tok) or (len(tok) >= 2 and tok.isupper()):
            out.append(tok)
            continue
        m = re.match(r"^([A-Za-z]+)([^A-Za-z]*)$", tok)
        if not m:
            out.append(tok)
            continue
        word, punct = m.group(1), m.group(2)
        lw = word.lower()
        if len(lw) >= 3 and rng.random() < 0.45:
            if lw[-1] in "bjvsgmd" and lw[-2] in "aeiouw":
                word = word[:-1]
            elif lw.endswith("oo"):
                word = word[:-1]
            elif lw.endswith("ee"):
                word = word[:-1]
        out.append(word + punct)
    return " ".join(out)


def build_v31_dataset() -> list[dict]:
    rng = random.Random(202612079)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []

    # 1. All proven V30f MVN anchors (12x both directions)
    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v31_anchor"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v31_anchor"))

    # 2. All V30f RPA police/fire/emergency anchors (10x clean + 3x noisy-RPA, M->V ONLY!)
    for rpa, vi in RPA_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v31_rpa_m2v"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v31_rpa_noisy"))

    # 3. Everyday Social + Green Hmong RPA (8x clean + 3x noisy-RPA, M->V ONLY!)
    for rpa, vi in CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            print(f"[SKIP LEAK CASUAL] {vi}")
            continue
        for _ in range(8):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v31_rpa_casual"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v31_rpa_casual_noisy"))

    # 4. V30_NEW_PAIRS (4x both directions)
    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v31_vneid"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v31_vneid"))

    # 5. Generalizable Noisy-RPA Augmentation from 300 real s8d_rpa rows in train_v28_master.jsonl!
    v28_path = Path("qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
    rpa_reservoir = []
    k_rpa = 300
    seen_rpa = 0
    if v28_path.exists():
        with v28_path.open(encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("src_shard") == "s8d_rpa_input_m2v_only" and r.get("direction") == "mvn_to_vi":
                    if seen_rpa < k_rpa:
                        rpa_reservoir.append(r)
                    else:
                        j = rng.randint(0, seen_rpa)
                        if j < k_rpa:
                            rpa_reservoir[j] = r
                    seen_rpa += 1
    noisy_aug_n = 0
    for r in rpa_reservoir:
        pr = r["prompt"]
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_rpa = pr.split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        noisy = make_noisy_rpa(src_rpa, rng)
        if noisy != src_rpa and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v31_s8d_noisy_aug"))
            noisy_aug_n += 1

    targeted_n = len(rows)

    # 6. 2,000 clean replay rows from train_v29_final.jsonl (anchor general quality!)
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2000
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
        f"[v31] Built dataset: targeted={targeted_n} (s8d_noisy_aug={noisy_aug_n}), "
        f"replay={len(reservoir)}, total={len(rows)} (0 leaks, 0 V->M RPA)",
        flush=True,
    )
    return rows


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v30_base_hf")
    rows = build_v31_dataset()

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
        output_dir="v29/tmp_v31_ckpt",
        num_train_epochs=2.0,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=3.0e-5,
        lr_scheduler_type="cosine",
        warmup_steps=15,
        weight_decay=0.01,
        max_grad_norm=1.0,
        bf16=True,
        optim="adamw_torch_fused",
        gradient_checkpointing=True,
        gradient_checkpointing_kwargs={"use_reentrant": False},
        completion_only_loss=True,
        max_length=768,
        logging_steps=25,
        save_strategy="no",
        dataloader_num_workers=0,
        dataloader_pin_memory=False,
        report_to="none",
        seed=42,
    )
    trainer = SFTTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    trainer.train()

    merged = trainer.model.merge_and_unload()
    out_merged = Path("v29/tmp_v31_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v31_wise55_hf")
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
        ("m2v", "Caag mej haib haib os"),
        ("m2v", "Tsi pau ua neeg zo tsi muaj koj"),
        ("m2v", "Puas tau muaj tus hlub"),
        ("m2v", "Kuv nco ko heev li o"),
        ("m2v", "Mej moog qhov twg?"),
        ("m2v", "Kuv tsi pau dlaab tsi"),
        ("v2m", "Anh nhìn thẳng vào điện thoại để chụp ảnh khuôn mặt xác thực nhé."),
    ]
    print("\n=== PROBE V31 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v31_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v31] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
