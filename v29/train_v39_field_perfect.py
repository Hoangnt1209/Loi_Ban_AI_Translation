#!/usr/bin/env python3
"""Train NMT V39 Field Perfection (Both Directions V->M & M->V) on clean lin30 base + WiSE-FT:
Builds on 100% of V38's verified 10,069-row dataset and fixes EVERY remaining defect caught in
the honest full-loop TTS -> ASR -> NMT audit:
1. 'bao nhiêu / mấy' <-> authentic VOV4 'pêk tsơưs' / 'bâuv li châus' (NEVER 'paz' for 'bao nhiêu'!).
   Explicit contrast with 'paz' = 'giúp / bó' so the model never confuses quantity vs help.
2. Exact Hmong numerals 1..10 & 11..99 including BOTH 'sha' (VOV4) and 'xangv' (dialectal) = 7
   vs 'chuôx' = 9, 'ziv' = 8, 'trâu' = 6, 'plâuz' = 4 in grades, ages, livestock counts, prices.
3. Spoken Hmong ASR M->V-only robustness (completion_only_loss=True, NEVER contaminates V->M):
   - Spoken 'co' / 'cox' as subject/pronoun ('nhoz jông co', 'cox tuôx ...', 'co tsês muôx ...')
   - Spoken VNeID / OTP phonetic ASR forms ('vê nơ i đê', 'vn y đê', 'vne id', 'ô tê pê') -> VNeID / OTP (NEVER 'Việt Nam'!)
   - Unpunctuated long spoken Hmong & Vietnamese passages (30-65w) with zero garbage/filler words.
4. Strict 0-Leak Guard against ALL 1,028 protected_strings_v25.json + ThaiKami-Eval80 held-out refs,
   0 RPA in V->M targets, exact digit preservation, exports imatrix Q5_K_M (EOS=120020).
"""
from __future__ import annotations

import argparse
import json
import os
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
sys.path.insert(0, str(Path("v29").resolve()))
from hygiene_v25 import LeakGuard  # noqa: E402
from build_v30_polish import BANNED_RPA_RE, FOREIGN_RE, extract_digits, format_row  # noqa: E402
from train_v30c_face_fix import copy_cfg, quick_gen  # noqa: E402
from train_v36_multisent_punct_m2v import strip_asr_punct  # noqa: E402
from train_v38_field_fidelity import build_v38_dataset  # noqa: E402


# 1. Bidirectional 'bao nhiêu / mấy' <-> authentic VOV4 'pêk tsơưs' / 'bâuv li châus'
V39_QUANTITY_AND_NUMERAL_ANCHORS = [
    ("Nhà anh nuôi bao nhiêu con trâu và bao nhiêu con lợn?",
     "Côx tsêr tu pêk tsơưs tuk tưv thiêz pêk tsơưs tuk buô?"),
    ("Gia đình bác có bao nhiêu con bò và bao nhiêu con gà?",
     "Zơưv lâux chuôz zis muôx pêk tsơưs tuk nhux thiêz pêk tsơưs tuk kêiz?"),
    ("Nhà bạn có mấy con lợn nái và mấy con lợn con?",
     "Côx tsêr muôx pêk tsơưs tuk niêv buô thiêz pêk tsơưs tuk mê nhuôv buô?"),
    ("Giá bán thịt trâu hiện nay là bao nhiêu một cân?",
     "Gri muôs nqaz tưv nhiv no zos pêk tsơưs nhiêx iz cir?"),
    ("Một cân gạo nếp hôm nay bán bao nhiêu tiền vậy chị?",
     "Iz cir cxur blâuv hnuz no muôs pêk tsơưs nhiêx niêv lâul?"),
    ("Hôm nay nhà mình có bao nhiêu người ở nhà?",
     "Hnuz no pêz tsêr muôx pêk tsơưs lênhx nênhs nhoz tsêr?"),
    ("Trong bản có bao nhiêu hộ trồng ngô và trồng chè?",
     "Hâur luz jok muôx pêk tsơưs ziv nênhs chos poz cưk thiêz chos ciêv?"),
    ("Từ nhà bạn ra trụ sở ủy ban xã xa bao nhiêu cây số?",
     "Txix côx tsêr muk txos công an xã ntêr pêk tsơưs cây số?"),
    ("Con lợn này nặng bao nhiêu cân, bác định bán bao nhiêu tiền?",
     "Tuk buô no hnhar pêk tsơưs cir, zơưv lâux xar muôs pêk tsơưs nhiêx?"),
    ("Bác mua bao nhiêu cân muối và bao nhiêu chai dầu ăn?",
     "Zơưv lâux zuôr pêk tsơưs cir ntzêr thiêz pêk tsơưs lơưv roj nox?"),
    ("Năm nay gia đình thu hoạch được bao nhiêu bao thóc?",
     "Shông no chuôz zis sau tâu pêk tsơưs nhaz blêx?"),
    ("Em có thể giúp tôi khiêng bao thóc này vào nhà không?",
     "Côx puôk paz cur zưr luz nhaz blêx no muk hâur tsêr?"),
    ("Bó rau cải này bán bao nhiêu tiền một bó?",
     "Paz jâuz no muôs pêk tsơưs nhiêx iz paz?"),
    # Exact VOV4 'sha' (7) vs 'chuôx' (9) vs 'ziv' (8) vs 'trâu' (6) vs 'plâuz' (4)
    ("Cháu đang học lớp bảy ở trường xã, em trai học lớp bốn.",
     "Nhuôv tsênhv cơưv lớp sha ntơưv trường xã, cưr tix cơưv lớp plâuz."),
    ("Con gái tôi học lớp chín, sang năm cháu lên lớp mười.",
     "Cur tus nhuôv nxeik cơưv lớp chuôx, shông tov nưk đêv lớp câuv."),
    ("Sáng nay khoảng bảy giờ tôi đi làm nương, chiều năm giờ về.",
     "Tas cik no cưr zênhk li sha tênhr cur muk uô têz, shâu ntux tsiz tênhr tror lok."),
    ("Trong bản có bảy hộ nghèo và chín hộ cận nghèo cần hỗ trợ.",
     "Hâur luz jok muôx sha ziv nênhs pluôs thiêz chuôx ziv nênhs tsik tâu jông tsuv paz."),
    ("Em gái tôi mười bảy tuổi, anh trai mười chín tuổi.",
     "Cur tus nuk muôk muôx câuv sha shông, tix lâus muôx câuv chuôx shông."),
    ("Bà nội tôi năm nay bảy mươi tuổi, ông nội bảy mươi tư tuổi.",
     "Cur pos shông no muôx sha châuv shông, cur zơưv muôx sha châuv plâuz shông."),
    ("Tôi đến Hà Nội sáng nay bằng xe khách từ Cao Bằng.",
     "Tas cik no cur cêz xêr khách txix Cao Bằng tuôx Hà Nội."),
    ("Bạn đến Hà Nội khi nào và ở lại mấy ngày?",
     "Côx tuôx Hà Nội thâuv tưs thiêz nhoz ntơưv no pêk tsơưs hnuz?"),
]

# 2. Spoken Hmong ASR M->V-only robustness (NEVER affects V->M targets!)
V39_SPOKEN_ASR_M2V_ONLY = [
    # Spoken 'co' / 'cox' pronoun & greeting robustness
    ("nhoz jông co", "Xin chào bạn."),
    ("nhoz jông cox", "Xin chào bạn."),
    ("nhoz jông co luz bê hu li chak", "Xin chào bạn, tên bạn là gì?"),
    ("nhoz jông cox cox luz bê hu li chak", "Xin chào bạn, bạn tên là gì?"),
    ("nhoz jông côx côx luz bê hu li châus", "Xin chào bạn, bạn tên là gì?"),
    ("cox tuôx hà nội thâuv tưs", "Bạn đến Hà Nội khi nào?"),
    ("cox tul hà nội thâuv tưs", "Bạn tới Hà Nội khi nào?"),
    ("co tuôx hà nội thâuv tưs", "Bạn đến Hà Nội khi nào?"),
    ("co zos tus nênhs jông hênhr", "Bạn là người rất tốt."),
    ("co zos tus shux xênhz jông", "Bạn là một học sinh ngoan."),
    ("co zos tus nênhs cur nhiêv", "Bạn là người tôi quý mến."),
    ("co tsês muôx pês tsơưs tuk tưv thiêz pêk tsơưs tuk buô",
     "Nhà bạn có bao nhiêu con trâu và bao nhiêu con lợn?"),
    ("co tsêr muôx pêk tsơưs lênhx nênhs nhoz tsêr",
     "Nhà bạn có mấy người ở nhà?"),
    ("cox muk saz xik đhâu ntơư mak cheik saz lâus txos trôngx vas",
     "Bạn đi sang bên phải, sau đó rẽ bên trái là tới cổng."),
    ("hnuz no cur tuôx ntơưv no chiê paz cox đăng cir",
     "Hôm nay tôi đến đây để giúp bạn đăng ký."),
    # Spoken phonetic VNeID / OTP / CCCD ASR outputs -> NEVER 'Việt Nam'!
    ("cur zos công an xar nguyễn huệ hnuz no tuôx kriê pox nhuôs đăngk cir định danh điện tử vn y đê",
     "Tôi là Công an xã Nguyễn Huệ, hôm nay đến hướng dẫn bà con đăng ký định danh điện tử VNeID."),
    ("hnuz no cur tuôx ntơưv no chiê paz cox đăngk cir vê nơ i đê",
     "Hôm nay tôi đến đây để giúp bạn đăng ký VNeID."),
    ("hnuz no cur tuôx ntơưv no chiê paz cox đăngk cir vne id",
     "Hôm nay tôi đến đây để giúp bạn đăng ký VNeID."),
    ("hnuz no cur tuôx ntơưv no chiê paz cox đăngk cir vi no ê đê",
     "Hôm nay tôi đến đây để giúp bạn đăng ký VNeID."),
    ("hnuz no cur tuôx ntơưv no chiê paz cox đăngk cir vidl đê",
     "Hôm nay tôi đến đây để giúp bạn đăng ký VNeID."),
    ("pox nhuôs tsik cxoz muôz mã ô tê pê trâu nênhs txơưr hu xor tôngx",
     "Bà con tuyệt đối không cung cấp mã OTP cho người lạ gọi điện."),
    ("pox nhuôs tsik cxoz muôz mã uô t trâu nênhs txơưr hu xor tôngx chiê tsik trâus nziêk đas pox nhiêx",
     "Bà con không cung cấp mã OTP cho người lạ gọi điện để tránh bị lừa đảo mất tiền."),
    # Number & dialectal grade disambiguation (sha = xangv = xangz = 7 vs chuôx = 9)
    ("cur luz bê hu uô Giàng A Páo shông no cur muôx câuv plâuz shông cur tsênhv cơưv ntơưr lớp sha nhoz trường xã niêv thiêz txir uô têz uô kôngz nhoz jok tsi muôx nhiax ntâu",
     "Tôi tên là Giàng A Páo, năm nay mười bốn tuổi. Em đang học lớp bảy ở trường xã. Bố mẹ em làm nương rẫy ở bản, thu nhập không nhiều."),
    ("nưk muôx câuv sha shông tsênhv cơưv lớp xangv nhoz trường xã",
     "Cháu mười bảy tuổi, đang học lớp bảy ở trường xã."),
    ("nưk muôx câuv plâuz shông tsênhv cơưv lớp xangz nhoz trường xã",
     "Cháu mười bốn tuổi, đang học lớp bảy ở trường xã."),
    ("nưk muôx câuv trâu shông tsênhv cơưv lớp chuôx nhoz trường xã",
     "Cháu mười sáu tuổi, đang học lớp chín ở trường xã."),
    # Real everyday ASR slips (tas cik no / nas hmo / tuôx)
    ("têis cik no cur tuôx hà nội", "Sáng nay tôi đến Hà Nội."),
    ("cur tuôx hà nội nas hmo", "Tôi đến Hà Nội hôm qua."),
    ("hnuz kêix cur tuôx hà nội", "Hôm qua tôi đến Hà Nội."),
]


def build_v39_dataset():
    rng = random.Random(20260439)
    lg = LeakGuard(json.loads(Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))

    tk_refs = set()
    tk_manifest = Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json")
    if tk_manifest.exists():
        for it in json.loads(tk_manifest.read_text(encoding="utf-8"))[198:]:
            tk_refs.add(it["vi_ref"].strip().lower())

    def is_leaked(a: str, b: str) -> bool:
        if lg.check(a)[0] or lg.check(b)[0]:
            return True
        if a.strip().lower() in tk_refs or b.strip().lower() in tk_refs:
            return True
        return False

    # Start from 100% of V38's verified zero-leak dataset (~10,069 rows)
    rows = build_v38_dataset()

    n_qty = 0
    for vi, mvn in V39_QUANTITY_AND_NUMERAL_ANCHORS:
        assert not is_leaked(vi, mvn), f"Leak in V39_QUANTITY: {vi} | {mvn}"
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V39 MVN: {mvn}"
        assert not FOREIGN_RE.search(mvn), f"Foreign in V39 MVN: {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch: {vi} | {mvn}"
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v39_qty_num_v2m"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v39_qty_num_m2v"))
            n_qty += 2
        # Unpunctuated ASR-style versions (2x each)
        vi_asr = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=True)
        if not is_leaked(vi_asr, mvn):
            for _ in range(2):
                rows.append(format_row(vi_asr, mvn, "vi_to_mvn", "v39_qty_num_asr_v2m"))
                n_qty += 1
        if not is_leaked(mvn_asr, vi):
            for _ in range(2):
                rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v39_qty_num_asr_m2v"))
                n_qty += 1

    n_asr = 0
    for mvn_asr, vi in V39_SPOKEN_ASR_M2V_ONLY:
        assert not is_leaked(mvn_asr, vi), f"Leak in V39_ASR_M2V: {mvn_asr} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V39 VI: {vi}"
        for _ in range(4):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v39_spoken_asr_m2v"))
            n_asr += 1

    rng.shuffle(rows)

    n_v2m = sum(1 for r in rows if r["direction"] == "vi_to_mvn")
    n_m2v = sum(1 for r in rows if r["direction"] == "mvn_to_vi")
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M targets!"
    print(
        f"[v39] Built & verified dataset: v39_qty_num={n_qty}, v39_spoken_asr_m2v={n_asr}, "
        f"total={len(rows)} (V->M={n_v2m}, M->V={n_m2v}, RPA_in_V2M=0, leaks=0)",
        flush=True,
    )
    return rows


def export_imatrix_q5km(hf_dir: Path, tag: str) -> Path:
    temp_dir = Path(os.environ["TEMP"])
    conv = temp_dir / "llama-conv-fresh" / "convert_hf_to_gguf.py"
    if not conv.exists():
        conv = temp_dir / "monglink-llama-cpp-converter" / "convert_hf_to_gguf.py"
    set_meta = temp_dir / "monglink-llama-cpp-converter" / "gguf-py" / "gguf" / "scripts" / "gguf_set_metadata.py"
    quant = temp_dir / "monglink-llama-server-b12816" / "llama-quantize.exe"
    imatrix = Path("v29/v31_wise55_q5km.imatrix").resolve()
    assert conv.exists() and set_meta.exists() and quant.exists() and imatrix.exists(), (
        f"Missing GGUF tools: conv={conv.exists()} set_meta={set_meta.exists()} quant={quant.exists()} imatrix={imatrix.exists()}"
    )

    f16_path = Path(f"v29/{tag}_tmp_f16.gguf")
    subprocess.run([sys.executable, str(conv), str(hf_dir), "--outfile", str(f16_path), "--outtype", "f16"], check=True)
    subprocess.run([sys.executable, str(set_meta), str(f16_path), "tokenizer.ggml.eos_token_id", "120020", "--force"], check=True)

    out_p = Path(f"v29/hmong-hy-mt3-1.8b-{tag}-imatrix-q5_k_m.gguf")
    subprocess.run([str(quant), "--imatrix", str(imatrix), str(f16_path), str(out_p), "Q5_K_M"], check=True)
    subprocess.run([sys.executable, str(set_meta), str(out_p), "tokenizer.ggml.eos_token_id", "120020", "--force"], check=True)
    print(f"[✓] Exported {out_p} ({out_p.stat().st_size / (1024*1024):.2f} MB, EOS=120020)", flush=True)

    if f16_path.exists():
        f16_path.unlink()
        print(f"[✓] Deleted temporary {f16_path}", flush=True)
    return out_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true", help="Build & audit dataset only")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v39_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v39_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v39] Reconstructing clean lin30 base HF checkpoint...", flush=True)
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
        output_dir="v29/tmp_v39_ckpt",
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
    out_merged = Path("v29/tmp_v39_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v39_wise55_hf")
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
        ("v2m", "Chào bạn"),
        ("v2m", "Bạn tới Hà Nội khi nào?"),
        ("v2m", "Nhà anh có nuôi bao nhiêu con trâu và bao nhiêu con lợn, giá bán hiện nay là bao nhiêu một cân?"),
        ("m2v", "nhoz jông co"),
        ("m2v", "nhoz jông co luz bê hu li chak"),
        ("m2v", "cox tul hà nội thâuv tưs"),
        ("m2v", "cur zos công an xar nguyễn huệ hnuz no tuôx kriê pox nhuôs đăngk cir định danh điện tử vn y đê"),
        ("m2v", "co tsês muôx pês tsơưs tuk tưv thiêz pêk tsơưs tuk buô"),
        ("m2v", "cur luz bê hu uô Giàng A Páo shông no cur muôx câuv plâuz shông cur tsênhv cơưv ntơưr lớp sha nhoz trường xã niêv thiêz txir uô têz uô kôngz nhoz jok tsi muôx nhiax ntâu"),
    ]
    print("\n=== PROBE V39 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    export_imatrix_q5km(out_dir, "v39_wise55")

    shutil.rmtree("v29/tmp_v39_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v39] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
