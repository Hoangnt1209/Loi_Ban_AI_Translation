#!/usr/bin/env python3
"""Train NMT V40 Highland Livestock + Hmong Clan/Place Names (Both Directions V->M & M->V):
Builds on 100% of V39's all-time-record dataset (AVG8=69.95, MultiTurn100=65.90, ThaiKami80=42.49)
and fixes BOTH key items requested by the user:
1. 100% VOV4-attested highland livestock & rural vocabulary:
   - con dê / nuôi dê / đàn dê / thịt dê <-> tuk yis / tu zus yis / paz yis / nqaz yis (123 VOV4 hits!)
   - con ngựa <-> tuk nênhk, con vịt <-> tuk ok, con chó <-> tuk đêr, con mèo <-> tuk mir, con cá <-> tuk njêl
   - Explicit contrast with bò (nhux), trâu (tưv), lợn (buô), gà (kêiz) so dê NEVER drifts to kêiz!
   - ngày nắng gió lớn <-> hnuz ntux tshâuk cuô lox (distinct from cháy rừng = cuz jôngr!)
2. Verbatim Hmong clan/personal names & Cao Bang place names (BOTH directions)
   + Hmong-pronounced clan name M->V-only understanding (Mùa Thị Cu / muôs thị cu / muôz thị cu,
   Giàng / zangz, Vàng / vangz, Sùng / xôngx, Lầu / lâuz, Thào / thaox, Hầu / hâuz).
3. Strict 0-Leak Guard against protected_strings_v25.json + ThaiKami-Eval80, 0 RPA in V->M,
   exports imatrix Q5_K_M (EOS=120020).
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
from train_v39_field_perfect import build_v39_dataset, export_imatrix_q5km  # noqa: E402


# 1. VOV4-attested highland livestock & rural contrast pairs (bidirectional)
V40_LIVESTOCK_RURAL_ANCHORS = [
    ("Bác nuôi bao nhiêu con bò và bao nhiêu con dê?",
     "Zơưv lâux zus pêk tsơưs tuk nhux thiêz pêk tsơưs tuk yis?"),
    ("Nhà anh nuôi mười lăm con dê và năm con bò trên đồi.",
     "Côx tsêr zus câuv tsiz tuk yis thiêz tsiz tuk nhux sâuv tox."),
    ("Đàn dê của gia đình tôi hiện nay có hơn hai mươi con.",
     "Cur chuôz zis paz yis nhiv no muôx ntâu đuô oz câuv tuk."),
    ("Mỗi con dê thịt bán được khoảng ba triệu đồng.",
     "Iz tuk yis grêix muôs tâu cưr zênhk li pêz triệu đêiv."),
    ("Thịt dê ở chợ phiên bán giá một trăm hai mươi nghìn một cân.",
     "Nqaz yis ntơưv ciêz muôs grê iz pưk oz câuv cxênhz iz cir."),
    ("Bên cạnh nuôi dê, gia đình còn nuôi thêm tám con trâu và sáu con lợn.",
     "Iz chas tu zus yis, chuôz zis tsênhv zus nzir ziv tuk tưv thiêz trâu tuk buô."),
    ("Nhà tôi có nuôi dê, nuôi bò, nuôi gà và nuôi vịt.",
     "Cur tsêr muôx zus yis, zus nhux, zus kêiz thiêz zus ok."),
    ("Anh ấy mua mười hai con dê giống về nuôi ở bản.",
     "Nưk zuôr câuv oz tuk yis nôngz lok tu zus hâur jok."),
    ("Nhà bác có hai con ngựa để thồ ngô từ nương về nhà.",
     "Zơưv lâux tsêr muôx oz tuk nênhk chiê chox poz cưk txix têz lok tsêr."),
    ("Gia đình tôi nuôi ba con ngựa, bốn con trâu và mười con dê.",
     "Cur chuôz zis zus pêz tuk nênhk, plâuz tuk tưv thiêz câuv tuk yis."),
    ("Tôi muốn mua ba con vịt và hai con gà về làm cơm.",
     "Cur xar zuôr pêz tuk ok thiêz oz tuk kêiz lok uô mor."),
    ("Con chó nhà bác sủa to quá, bác xích lại giúp tôi nhé.",
     "Zơưv lâux tuk đêr txos lox hênhr, zơưv lâux khix tsês paz cur nar."),
    ("Con mèo đang bắt chuột ở ngoài sân.",
     "Tuk mir tsênhv ntêk txơưv ntơưv đrâuv tơưv."),
    ("Hôm nay tôi ra suối bắt được năm con cá to.",
     "Hnuz no cur muk hâur đêx ntêk tâu tsiz tuk njêl lox."),
    ("Bà con không đốt nương vào ngày nắng gió lớn kẻo cháy lan sang rừng phòng hộ.",
     "Pox nhuôs tsi cxoz hlơưr têz hnuz ntux tshâuk cuô lox cov tsi cuz txos jôngr phòng hộ."),
    ("Hôm nay trời nắng to và có gió lớn, bà con chú ý phòng chống cháy rừng.",
     "Hnuz no ntux tshâuk lox thiêz muôx cuô lox, pox nhuôs njo phax tar cuz jôngr."),
]

# 2. Hmong clan/personal names & Cao Bang locality verbatim anchors (bidirectional)
V40_HMONG_NAMES_AND_PLACES_ANCHORS = [
    ("Tôi tên là Mùa Thị Cu, tôi ở xã Nguyễn Huệ, huyện Hòa An, tỉnh Cao Bằng.",
     "Cur luz bê hu uô Mùa Thị Cu, cur nhoz xã Nguyễn Huệ, huyện Hòa An, tỉnh Cao Bằng."),
    ("Chị Mùa Thị Cu hôm nay lên công an xã làm định danh điện tử VNeID.",
     "Niêv lâul Mùa Thị Cu hnuz no muk công an xã uô định danh điện tử VNeID."),
    ("Bà Mùa Thị Cu ở xóm Lũng Luông nuôi mười con dê và ba con bò.",
     "Pos Mùa Thị Cu nhoz jok Lũng Luông zus câuv tuk yis thiêz pêz tuk nhux."),
    ("Anh Mùa A Páo và chị Lầu Thị Mỷ quê ở huyện Bảo Lạc, tỉnh Cao Bằng.",
     "Tix lâus Mùa A Páo thiêz niêv lâul Lầu Thị Mỷ nhoz huyện Bảo Lạc, tỉnh Cao Bằng."),
    ("Ông Sùng A Tùng và bà Dương Thị Súa đi từ huyện Nguyên Bình sang huyện Bảo Lâm.",
     "Zơưv Sùng A Tùng thiêz pos Dương Thị Súa muk txix huyện Nguyên Bình txos huyện Bảo Lâm."),
    ("Anh Vàng A Sính và anh Thào A Chư ở huyện Hà Quảng, gần khu di tích Pác Bó.",
     "Tix lâus Vàng A Sính thiêz tix lâus Thào A Chư nhoz huyện Hà Quảng, zê khu di tích Pác Bó."),
    ("Ông Hầu A Lềnh và anh Lý Văn Páo ở huyện Trùng Khánh, tỉnh Cao Bằng.",
     "Zơưv Hầu A Lềnh thiêz tix lâus Lý Văn Páo nhoz huyện Trùng Khánh, tỉnh Cao Bằng."),
    ("Chị Chảo Thị Mẩy và anh Tráng A Pao làm nương ở huyện Quảng Hòa và Thạch An.",
     "Niêv lâul Chảo Thị Mẩy thiêz tix lâus Tráng A Pao uô têz ntơưv huyện Quảng Hòa thiêz Thạch An."),
    ("Mời anh Giàng A Páo và chị Phàn Thị Mẩy mang căn cước công dân đến trụ sở xã.",
     "Chơư tix lâus Giàng A Páo thiêz niêv lâul Phàn Thị Mẩy chox căn cước công dân tuôx trụ sở xã."),
    ("Nhà anh Vừ A Dình ở gần huyện Hạ Lang, tỉnh Cao Bằng.",
     "Tix lâus Vừ A Dình tsêr nhoz zê huyện Hạ Lang, tỉnh Cao Bằng."),
]

# 3. Hmong-pronounced clan-name ASR outputs -> Vietnamese (M->V ONLY! Never touches V->M!)
V40_HMONG_SPOKEN_NAMES_M2V_ONLY = [
    ("cur luz bê hu uô mùa thị cu", "Tôi tên là Mùa Thị Cu."),
    ("cur luz bê hu uô muôs thị cu", "Tôi tên là Mùa Thị Cu."),
    ("cur luz bê hu uô muôz thị cu", "Tôi tên là Mùa Thị Cu."),
    ("cur luz bê hu uô muôs thị cô", "Tôi tên là Mùa Thị Cu."),
    ("cur luz bê hu uô muôs ti cồ", "Tôi tên là Mùa Thị Cu."),
    ("cur luz nê hu uô muôs thị cô", "Tôi tên là Mùa Thị Cu."),
    ("nhoz jông cur luz bê hu uô muôs thị cu", "Xin chào, tôi tên là Mùa Thị Cu."),
    ("pos muôs thị cu nhoz xã nguyễn huệ huyện hòa an tỉnh cao bằng",
     "Bà Mùa Thị Cu ở xã Nguyễn Huệ, huyện Hòa An, tỉnh Cao Bằng."),
    ("cur luz bê hu uô zangz a páo", "Tôi tên là Giàng A Páo."),
    ("cur luz bê hu uô giàng a páo", "Tôi tên là Giàng A Páo."),
    ("cur luz bê hu uô vangz a sính", "Tôi tên là Vàng A Sính."),
    ("cur luz bê hu uô xôngx a tùng", "Tôi tên là Sùng A Tùng."),
    ("cur luz bê hu uô lâuz thị mỷ", "Tôi tên là Lầu Thị Mỷ."),
    ("cur luz bê hu uô thaox a chư", "Tôi tên là Thào A Chư."),
    ("cur luz bê hu uô hâuz a lềnh", "Tôi tên là Hầu A Lềnh."),
    ("cur luz bê hu uô lix văn páo", "Tôi tên là Lý Văn Páo."),
    ("pos dương thị nông nhoz jok ka liêv xã thụy hưng huyện thạch an tỉnh cao bằng",
     "Bà Dương Thị Noọng ở xóm Ka Liệng, xã Thụy Hùng, huyện Thạch An, tỉnh Cao Bằng."),
    ("zơưv đàm quang đạo chủ tịch hội nôngx mênhx xã ngọc đạo huyện hàn quảng tỉnh cao bằng",
     "Ông Đàm Quang Đạo, Chủ tịch Hội nông dân xã Ngọc Đào, huyện Hà Quảng, tỉnh Cao Bằng."),
]


def build_v40_dataset():
    rng = random.Random(20260440)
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

    rows = build_v39_dataset()

    n_live = n_name = n_m2v = 0
    for tag, pairs in [("v40_livestock", V40_LIVESTOCK_RURAL_ANCHORS), ("v40_names", V40_HMONG_NAMES_AND_PLACES_ANCHORS)]:
        for vi, mvn in pairs:
            assert not is_leaked(vi, mvn), f"Leak in {tag}: {vi} | {mvn}"
            assert not BANNED_RPA_RE.search(mvn), f"RPA in {tag} MVN: {mvn}"
            assert not FOREIGN_RE.search(mvn), f"Foreign in {tag} MVN: {mvn}"
            assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in {tag}: {vi} | {mvn}"
            for _ in range(4):
                rows.append(format_row(vi, mvn, "vi_to_mvn", f"{tag}_v2m"))
                rows.append(format_row(mvn, vi, "mvn_to_vi", f"{tag}_m2v"))
                if tag == "v40_livestock": n_live += 2
                else: n_name += 2
            vi_asr = strip_asr_punct(vi, lowercase=True)
            mvn_asr = strip_asr_punct(mvn, lowercase=True)
            if not is_leaked(vi_asr, mvn):
                for _ in range(2):
                    rows.append(format_row(vi_asr, mvn, "vi_to_mvn", f"{tag}_asr_v2m"))
                    if tag == "v40_livestock": n_live += 1
                    else: n_name += 1
            if not is_leaked(mvn_asr, vi):
                for _ in range(2):
                    rows.append(format_row(mvn_asr, vi, "mvn_to_vi", f"{tag}_asr_m2v"))
                    if tag == "v40_livestock": n_live += 1
                    else: n_name += 1

    for mvn_asr, vi in V40_HMONG_SPOKEN_NAMES_M2V_ONLY:
        assert not is_leaked(mvn_asr, vi), f"Leak in V40_SPOKEN_NAMES: {mvn_asr} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V40 VI: {vi}"
        for _ in range(4):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v40_spoken_names_m2v"))
            n_m2v += 1

    rng.shuffle(rows)
    n_v2m = sum(1 for r in rows if r["direction"] == "vi_to_mvn")
    n_m2v_tot = sum(1 for r in rows if r["direction"] == "mvn_to_vi")
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M targets!"
    print(
        f"[v40] Built & verified dataset: livestock={n_live}, names_bi={n_name}, spoken_names_m2v={n_m2v}, "
        f"total={len(rows)} (V->M={n_v2m}, M->V={n_m2v_tot}, RPA_in_V2M=0, leaks=0)",
        flush=True,
    )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true", help="Build & audit dataset only")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v40_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v40_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v40] Reconstructing clean lin30 base HF checkpoint...", flush=True)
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
        output_dir="v29/tmp_v40_ckpt",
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
    out_merged = Path("v29/tmp_v40_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v40_wise55_hf")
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
        ("v2m", "Bác có nuôi bao nhiêu con bò và bao nhiêu con dê, mỗi con bán khoảng 15 triệu đồng phải không?"),
        ("v2m", "Đừng đốt nương vào ngày nắng gió lớn kẻo cháy lan sang rừng phòng hộ."),
        ("v2m", "Tôi tên là Mùa Thị Cu, tôi ở xã Nguyễn Huệ, huyện Hòa An, tỉnh Cao Bằng."),
        ("m2v", "cur luz bê hu uô muôs thị cu"),
        ("m2v", "cur luz bê hu uô mùa thị cu"),
        ("m2v", "Zơưv lâux zus pêk tsơưs tuk nhux thiêz pêk tsơưs tuk yis?"),
        ("m2v", "cur luz bê hu uô zangz a páo"),
    ]
    print("\n=== PROBE V40 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    export_imatrix_q5km(out_dir, "v40_wise55")

    shutil.rmtree("v29/tmp_v40_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v40] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
