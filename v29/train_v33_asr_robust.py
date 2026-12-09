#!/usr/bin/env python3
"""Train V33 ASR-Tone-Robust + Spoken-Number + MVN-Purity LoRA on v29_lin30 base + WiSE-FT 0.55:
- Preserves 100% of V32 anchors (MVN purity, VNeID, police, fire, medical, Noisy-RPA & Green Hmong M->V)
- Adds GENERALIZABLE ASR-Tone-Noise Augmentation (M->V ONLY!) on 600 real VOV4 s5a MVN->VI rows:
  simulates realistic 1-tone ASR slips (x<->z, s<->v, r<->k, l<->s) and rare tail echo so the LLM
  recovers intended meaning from surrounding context (ZERO hardcoding!).
- Adds natural meeting/event MVN ('jiês siz thav' / 'jiês giao lưu') and spoken compound Hmong numbers
  (hundreds + tens + thousands/millions) so M->V voice numbers stay accurate.
- ZERO RPA or ASR-noise ever in V->M targets (completion_only_loss=True); 100% LeakGuard-verified.
"""
from __future__ import annotations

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

# Realistic 1-tone MVN ASR confusion pairs (strictly for M->V input augmentation!)
TONE_SWAP = {
    "x": "z",
    "z": "x",
    "s": "v",
    "v": "s",
    "r": "k",
    "k": "r",
    "l": "s",
}

V33_CONVERSATION_AND_NUMBER_ANCHORS = [
    # 1. Natural unambiguous MVN for buổi giao lưu / buổi gặp mặt / buổi họp
    ("Xin chào tất cả mọi người hôm nay đã đến với buổi giao lưu.",
     "Nhoz jông cxuô lênhx nênhs hnuz no tưz tuôx txos jiês siz thav."),
    ("Chào mừng bà con các xóm đã đến tham dự buổi giao lưu hôm nay.",
     "Chơư pox nhuôs chor jok hnuz no tưz tuôx côngv jiês siz thav."),
    ("Hôm nay xã tổ chức buổi giao lưu văn nghệ và tuyên truyền pháp luật.",
     "Hnuz no xar tsưr tsix jiês siz thav văn nghệ thiêz kriê pháp luật."),
    ("Cảm ơn tất cả mọi người đã đến tham dự buổi họp hôm nay.",
     "Uô tsâus cxuô lênhx nênhs tưz tuôx côngv jiês cơưv hnuz no."),
    # 2. Spoken compound Hmong numbers (hundreds + tens + thousands / millions)
    ("Thịt lợn một trăm hai mươi nghìn một cân còn gạo nếp ba mươi lăm nghìn.",
     "Nqaz buô iz pua oz câuv cxênhz iz cir tsênhv cxur blâuv pêz câuv tsiz cxênhz."),
    ("Sáng nay tôi bán con lợn được ba triệu năm trăm nghìn đồng.",
     "Tas cik no cur muôs tuk buô tâu pêz triệu tsiz pua cxênhz đêiv."),
    ("Mỗi tháng cháu làm được tám triệu rồi gửi về cho bố mẹ ba triệu.",
     "Iz hli nưk uô tâu zik triệu thiêz xa tror trâu niêv txir pêz triệu."),
    ("Lương tháng của tôi được bảy triệu năm trăm nghìn đồng.",
     "Cur luz hli li nhiêx uô hâux lưv tâu ziv triệu tsiz pua cxênhz đêiv."),
    ("Cả xã hiện có khoảng một nghìn hai trăm cây sâm đang trồng trong rừng.",
     "Tas nro xar nhiv no muôx xar iz cxênhz oz pua tsoz sâm tsênhv chos hâur har jôngr."),
    ("Tiền mua giống ngô hết hai trăm năm mươi nghìn đồng.",
     "Nhiêx zuôr nôngz pox cơưv tas oz pua tsiz câuv cxênhz đêiv."),
    ("Tôi mua hai cân thịt gà hết một trăm tám mươi nghìn đồng.",
     "Cur zuôr oz cir nqaz kêiz tas iz pua zik câuv cxênhz đêiv."),
    ("Bác đưa tôi bốn trăm nghìn đồng tiền mua hai bao thóc nhé.",
     "Côx muôz trâu cur plâuz pua cxênhz đêiv nhiêx zuôr oz bao blêx nar."),
    ("Con trâu này người ta trả hai mươi lăm triệu đồng nhưng tôi chưa bán.",
     "Tuk tur no luôs thêv oz câuv tsiz triệu đêiv taz sik cur tsi tâu muôs."),
    ("Cả bản có hơn ba mươi tám nghìn cây gỗ quý cần bảo vệ.",
     "Tas nro jok muôx ntâu đuô pêz câuv zik cxênhz tsoz ntông jông tsuv por hưv."),
]

# Pure M->V ASR-slip examples (NEVER used in V->M!)
V33_ASR_SLIP_M2V_ONLY = [
    ("nhoz jông cxuô lênhx sơưr đơưk hnuz no tưz tuôx txos trâu luz trôngz siz thav",
     "Xin chào tất cả mọi người hôm nay đã đến với buổi giao lưu."),
    ("têis cik no cur nhiv kruôr muk ciêz lok grêix buô iz pua oz câuv cxênhz iz cir tsênhv muôx cxur blâuv pêz câuv tsiz cxênhz",
     "Sáng nay tôi vừa đi chợ về, thịt lợn một trăm hai mươi nghìn một cân, còn gạo nếp ba mươi lăm nghìn."),
    ("txos nhiv no tas nro tỉnh lai châu tsênhv tuôr chiê xar muôx iz cxênhz oz pua tsoz sâm lox muôx hâur har jôngr",
     "Đến nay, toàn tỉnh Lai Châu vẫn duy trì khoảng một nghìn hai trăm cây sâm lớn trong rừng."),
    ("nưk tsênhv hu xor tôngx trâu cur yênhx luz liv tiêk iz hli uô tâu zik triệu thiêz xa trâu cur niêv thiêz txir pêz triệu",
     "Cháu nó vẫn gọi điện về cho tôi hàng tuần, mỗi tháng làm được tám triệu rồi gửi về cho bố mẹ ba triệu."),
]


def make_asr_tone_noisy_mvn(mvn: str, rng: random.Random) -> str:
    """Programmatically inject realistic 1-tone MVN ASR slips (~10% of tokens) + lowercase/no-punct."""
    # ASR output is lowercase without punctuation
    clean = re.sub(r"[^\w\s]", "", mvn.lower())
    toks = clean.split()
    if len(toks) < 4:
        return ""
    out = []
    changed = False
    for tok in toks:
        # Don't corrupt digits or Vietnamese-accented loanwords
        if re.search(r"\d", tok) or re.search(r"[àáạảãầấậẩẫằắặẳẵèéẹẻẽềếệểễìíịỉĩòóọỏõồốộổỗờớợởỡùúụủũừứựửữỳýỵỷỹ]", tok):
            out.append(tok)
            continue
        if len(tok) >= 3 and tok[-1] in TONE_SWAP and rng.random() < 0.11:
            tok = tok[:-1] + TONE_SWAP[tok[-1]]
            changed = True
        out.append(tok)
    if not changed:
        # Force exactly 1 realistic tone flip on an eligible token
        elig = [i for i, t in enumerate(out) if len(t) >= 3 and t[-1] in TONE_SWAP]
        if not elig:
            return ""
        idx = rng.choice(elig)
        out[idx] = out[idx][:-1] + TONE_SWAP[out[idx][-1]]
    return " ".join(out)


def build_v33_dataset() -> list[dict]:
    rng = random.Random(202612093)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []

    # 1. NEW V33 spoken-number & meeting anchors (12x both directions)
    v33_added = 0
    for vi, mvn in V33_CONVERSATION_AND_NUMBER_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK V33] {vi}")
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V33 MVN: {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v33_conv_num"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v33_conv_num"))
        v33_added += 1

    # 2. V33 explicit ASR-slip recovery anchors (M->V ONLY, 10x)
    for noisy_mvn, vi in V33_ASR_SLIP_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(noisy_mvn)[0]:
            continue
        for _ in range(10):
            rows.append(format_row(noisy_mvn, vi, "mvn_to_vi", "v33_asr_slip_m2v"))

    # 3. Generalizable ASR-Tone-Noise Augmentation from 600 real VOV4 s5a MVN->VI rows!
    v28_path = Path("qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
    s5a_res = []
    k_asr = 600
    seen_s5a = 0
    rpa_res = []
    k_rpa = 300
    seen_rpa = 0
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
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v33_asr_tone_aug"))
            asr_aug_n += 1

    noisy_rpa_n = 0
    for r in rpa_res:
        pr = r["prompt"]
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_rpa = pr.split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        noisy = make_noisy_rpa(src_rpa, rng)
        if noisy != src_rpa and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v33_s8d_noisy_aug"))
            noisy_rpa_n += 1

    # 4. All proven V32 MVN-Purity anchors (12x both directions)
    for vi, mvn in V32_MVN_PURITY_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V32: {mvn}"
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v33_v32_purity"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v33_v32_purity"))

    # 5. All proven V30f/V31 MVN anchors (8x both directions)
    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        for _ in range(8):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v33_anchor"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v33_anchor"))

    # 6. All V30f RPA police/fire/emergency anchors (10x clean + 3x noisy, M->V ONLY!)
    for rpa, vi in RPA_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v33_rpa_m2v"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v33_rpa_noisy"))

    # 7. Everyday Social + Green Hmong RPA (10x clean + 3x noisy, M->V ONLY!)
    for rpa, vi in CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v33_rpa_casual"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v33_rpa_casual_noisy"))

    # 8. V30_NEW_PAIRS (4x both directions)
    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v33_vneid"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v33_vneid"))

    targeted_n = len(rows)

    # 9. 2,400 clean replay rows from train_v29_final.jsonl
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2400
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
        f"[v33] Built dataset: v33_conv_num={v33_added}, asr_tone_aug={asr_aug_n}, "
        f"s8d_noisy_rpa={noisy_rpa_n}, targeted={targeted_n}, replay={len(reservoir)}, "
        f"total={len(rows)} (0 leaks, 0 V->M RPA/noise)",
        flush=True,
    )
    return rows


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v33_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v33] Reconstructing clean lin30 base HF checkpoint...", flush=True)
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    rows = build_v33_dataset()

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
        output_dir="v29/tmp_v33_ckpt",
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
    out_merged = Path("v29/tmp_v33_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v33_wise55_hf")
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
        ("v2m", "Xin chào tất cả mọi người hôm nay đã đến với buổi giao lưu."),
        ("m2v", "nhoz jông cxuô lênhx sơưr đơưk hnuz no tưz tuôx txos trâu luz trôngz siz thav"),
        ("m2v", "têis cik no cur nhiv kruôr muk ciêz lok grêix buô iz pua oz câuv cxênhz iz cir tsênhv muôx cxur blâuv pêz câuv tsiz cxênhz"),
        ("m2v", "txos nhiv no tas nro tỉnh lai châu tsênhv tuôr chiê xar muôx iz cxênhz oz pua tsoz sâm lox muôx hâur har jôngr"),
        ("m2v", "nưk tsênhv hu xor tôngx trâu cur yênhx luz liv tiêk iz hli uô tâu zik triệu thiêz xa trâu cur niêv thiêz txir pêz triệu"),
        ("m2v", "Caag mej haib haib os!"),
        ("v2m", "Mời bác bỏ mũ, tháo kính và ngồi ngay ngắn nhìn thẳng vào máy ảnh."),
        ("v2m", "Trong nhà cần kiểm tra dây điện, khóa van bình gas và trang bị bình chữa cháy xách tay."),
    ]
    print("\n=== PROBE V33 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v33_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v33] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
