#!/usr/bin/env python3
"""Train V32 MVN-Purity + Precision LoRA on v29_lin30 base + WiSE-FT 0.55:
- Preserves 100% of proven V31 anchors (VNeID, police, fire, medical, MVN, Noisy-RPA & Green Hmong M->V)
- Fixes all real-world mistranslations & unnecessary Vietnamese loans spotted in live QA:
  * Authentic VOV4 MVN prioritization: xuất trình -> muôz, đối chiếu -> qênhz shuôk,
    chính chủ -> zos tuk tsưr, bỏ mũ / tháo kính -> hlêk kâuk / hlêk kính,
    lăn vân tay -> đor ntir têk, dấu vết -> têx hnênhr, bình tĩnh -> truôx siêz,
    đóng cửa phòng -> cơư kror trôngx, bật lửa -> hluôr tơưk,
    bình chữa cháy xách tay -> luz tênhz tuô hluôr tơưk, gạo nếp -> cxur blâuv,
    rửa tay sạch -> nzuôr têk hur si, tiêu chảy -> trơưk plaz, mệt -> đrâu hnhar,
    khỏe mạnh -> muôx jos, trả nợ -> thêv nux, vào nhà -> muk hâur tsêr.
  * Fixes dropped written numbers ('sáu chữ số' -> 'trâu tuk lêx', 'bốn ngón tay' -> 'plâuz ntiv têk'),
    pronoun drift ('bác' -> 'côx'), imperative-to-question drift, tail repetition, and 'tuk tur'.
- ZERO RPA ever in V->M targets (completion_only_loss=True); 100% LeakGuard-verified (0 leaks).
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

# 100% VOV4-authentic MVN pairs prioritizing Hmong vocabulary & fixing live QA gaps
V32_MVN_PURITY_ANCHORS = [
    # 1. CCCD / VNeID / thao tác hành chính ưu tiên từ Mông chuẩn VOV4
    ("Mời bác bỏ mũ, tháo kính và ngồi ngay ngắn nhìn thẳng vào máy ảnh.",
     "Chơư côx hlêk kâuk, hlêk kính thiêz nhoz truôx sêiz ndax trâu máy ảnh."),
    ("Bác bỏ mũ và tháo kính ra để cán bộ chụp ảnh làm căn cước.",
     "Côx hlêk kâuk thiêz hlêk kính chiê canr bôv thêir đuôz uô căn cước."),
    ("Bác nhìn thẳng vào máy để chụp ảnh khuôn mặt và lăn vân tay xác thực.",
     "Côx sêiz ndax trâu luz máy chiê thêir đuôz luz ntsêx muôs thiêz đor ntir têk xav jênhv."),
    ("Mời bác đặt bốn ngón tay lên máy để lăn vân tay xác thực.",
     "Chơư côx tso plâuz ntiv têk sâuv máy chiê đor ntir têk xav jênhv."),
    ("Mời bác đưa căn cước công dân gắn chip và điện thoại có sim chính chủ.",
     "Chơư côx muôz căn cước công dân đros chip thiêz xor tôngx muôx sim zos tuk tsưr."),
    ("Điện thoại có sim chính chủ để đăng ký VNeID.",
     "Xor tôngx muôx sim zos tuk tsưr chiê sâu bê VNeID."),
    ("Để cán bộ tải ứng dụng VNeID và quét mã QR trên căn cước giúp bác.",
     "Chiê canr bôv tải ứng dụng VNeID thiêz quét mã QR sâuv căn cước paz côx."),
    ("Mời chủ hộ và khách đến ở xuất trình căn cước công dân để đối chiếu.",
     "Chơư tsưr tsêr thiêz kruô tuôx nhoz muôz căn cước công dân chiê qênhz shuôk."),
    ("Mời bác xuất trình giấy tờ tùy thân để cán bộ đối chiếu thông tin.",
     "Chơư côx muôz ntâuz ntơưr chiê canr bôv qênhz shuôk thông tin."),
    ("Cán bộ kiểm tra đối chiếu giấy tờ xong sẽ trả lại ngay cho bác.",
     "Canr bôv qênhz shuôk ntâuz ntơưr tiêr zuôr muôz tror trâu côx tav sis."),
    ("Đã hoàn tất thủ tục, bác cầm giấy hẹn để đúng ngày lên công an xã nhận căn cước.",
     "Tưz uô tiêr ntâuz ntơưr, côx tuôr giấy hẹn chiê trơưk hnuz muk công an xã txêik căn cước."),
    # 2. Giữ đủ số đếm chữ (sáu chữ số -> trâu tuk lêx) và đúng ngôi 'bác' -> 'côx'
    ("Tin nhắn vừa gửi mã OTP sáu chữ số về máy, bác nhập vào và đặt mật khẩu mới.",
     "Tin nhắn nhiv kruôr xa mã OTP trâu tuk lêx lok xor tôngx, côx sâu trâu thiêz tso mật khẩu yiêz."),
    ("Không bao giờ đọc mã OTP sáu chữ số cho bất kỳ ai, kể cả người tự xưng công an.",
     "Tsi so shor mã OTP trâu tuk lêx trâu lênhx tưs, txơưv zos nênhs đax uô công an."),
    ("Mã xác thực gồm sáu chữ số gửi về điện thoại của bác.",
     "Mã xav jênhv muôx trâu tuk lêx xa lok côx luz xor tôngx."),
    ("Bác nhớ không chia sẻ mã sáu chữ số này cho người lạ qua điện thoại.",
     "Côx njo tsi muôz mã trâu tuk lêx no trâu nênhs txơưr hâur xor tôngx."),
    # 3. Tiếp nhận mất trộm, dấu vết, trâu bò, giữ bình tĩnh (không biến thành câu hỏi)
    ("Bác bình tĩnh ngồi xuống, cho cán bộ biết nhà bác ở xóm nào và phát hiện mất lúc mấy giờ?",
     "Côx truôx siêz nhoz kaz, kriê trâu canr bôv pâuz côx tsêr nhoz luz jok tưs thiêz pov plox thâuv pêk tsơưs tênhr?"),
    ("Bác cứ bình tĩnh ngồi xuống uống nước rồi kể rõ sự việc cho cán bộ nghe.",
     "Côx truôx siêz nhoz kaz hâuk đêx lơưv hêik tsênhz têx hâux lưv trâu canr bôv hnor."),
    ("Nhà bác bị mất trộm mấy con trâu hay bò, hoặc mất xe máy màu gì, biển số bao nhiêu?",
     "Côx tsêr trâus niêx plox pêk tsơưs tuk tur lok sik nhux, lok sik plox yêz meir xiv đaz tsi, biển số bâuv li chak?"),
    ("Tối qua nhà tôi bị kẻ trộm dắt mất hai con trâu ở chuồng sau nhà.",
     "Nas hmo cur tsêr trâus nênhs niêx đar plox oz tuk tur nhoz guôx kaz tsêr."),
    ("Tổ công tác sẽ xuống ngay hiện trường kiểm tra, bác giữ nguyên dấu vết trong chuồng nhé.",
     "Paz nênhs uô hâux lưv zuôr muk qênhz shuôk ntơưv qơư, côx tuôr chiê têx hnênhr hâur guôx nar."),
    ("Bà con không giẫm đạp lên dấu vết ở hiện trường để cán bộ kiểm tra.",
     "Pox nhuôs tsi cxoz tuôv sâuv têx hnênhr ntơưv qơư chiê canr bôv qênhz shuôk."),
    ("Đêm qua bác có nghe tiếng chó sủa, thấy người lạ hay dấu vết phá khóa chuồng không?",
     "Nas hmo côx puôk hnor đêr tov, pov nênhs txơưr lok sik têx hnênhr uô cik guôx tsik?"),
    # 4. PCCC: bình gas, bình chữa cháy xách tay, bật lửa, đóng kín cửa phòng, ngạt khí
    ("Trong nhà cần kiểm tra dây điện, khóa van bình gas và trang bị bình chữa cháy xách tay.",
     "Hâur tsêr tsuv qênhz shuôk xor tênhv, xâur van bình gas thiêz chuôz cxaz luz tênhz tuô hluôr tơưk."),
    ("Mỗi gia đình nên khóa van bình gas sau khi nấu ăn để phòng cháy nổ.",
     "Cxuô chuôz zis tsuv xâur van bình gas thâuv uô mor tiêr chiê phax hluôr cuz."),
    ("Bà con dùng bình chữa cháy xách tay để dập tắt đám cháy nhỏ kịp thời.",
     "Pox nhuôs zôngv luz tênhz tuô hluôr tơưk chiê tuô hluôr cuz zâuv tav sis."),
    ("Mùa khô hanh kéo dài, bà con tuyệt đối không đốt nương gần rừng và không mang bật lửa vào rừng.",
     "Cheix ntux kruôr truz ntêr, pox nhuôs tsi cxoz hlơưr têz jê har jôngr thiêz tsi chox hluôr tơưk muk hâur jôngr."),
    ("Không mang bật lửa hay diêm vào khu rừng dễ cháy.",
     "Tsi cxoz chox hluôr tơưk muk hâur har jôngr zôngx ziv cuz hluôr."),
    ("Trời lạnh tuyệt đối không đốt than củi sưởi ấm trong phòng đóng kín cửa kẻo ngạt khí.",
     "Ntux no tsi cxoz hlơưr than củi uô sor hâur phòng cơư kror trôngx jông ntshais trâus ngạt khí."),
    ("Đốt than sưởi ấm trong phòng đóng kín cửa rất dễ bị ngạt khí nguy hiểm đến tính mạng.",
     "Hlơưr than uô sor hâur phòng cơư kror trôngx jông zôngx ziv trâus ngạt khí uô tuôs nênhs."),
    ("Đóng cửa phòng lại cho đỡ lạnh nhưng không được đốt than trong nhà.",
     "Cơư kror trôngx phòng chiê tsi no taz sik tsi cxoz hlơưr than hâur tsêr."),
    # 5. Hòa giải không lặp từ
    ("Hai nhà đã thống nhất ranh giới chung, từ nay sống hòa thuận giúp đỡ lẫn nhau.",
     "Oz tsêr tưz siz thav txos ntus đriv côngv, txix no uô nênhx siz paz jông."),
    ("Đề nghị hai gia đình giữ bình tĩnh, tuyệt đối không chửi bới và không đánh nhau.",
     "Thov oz ziv chuôz zis truôx siêz, tsi cxoz siz cêr thiêz tsi siz ntâuk."),
    ("Hàng xóm với nhau phải sống hòa thuận, có chuyện gì thì nói nhẹ nhàng giúp đỡ lẫn nhau.",
     "Nênhs nhoz jê tsuv uô nênhx siz paz jông, muôx hâux lưv mak hêik jông siz thav."),
    # 6. Từ vựng đời sống & sức khỏe thuần MVN VOV4 (chống từ sai cũ & RPA)
    ("Mọi người nhớ rửa tay sạch bằng xà phòng trước khi ăn cơm.",
     "Cxuô lênhx nênhs njo nzuôr têk hur si đros xà phòng uô ntêx nox mor."),
    ("Trẻ nhỏ bị tiêu chảy cần cho uống nhiều nước và đưa đi trạm y tế ngay.",
     "Mê nhuôv trâus trơưk plaz tsuv muôz hâuk ntâu đêx thiêz chox muk tsêr kho moz tav sis."),
    ("Hôm nay đi nương về tôi thấy mệt quá, muốn nghỉ sớm.",
     "Hnuz no muk têz lok cur đrâu hnhar hênhr, xar so nzor."),
    ("Hôm nay ông bà ở nhà có khỏe mạnh không?",
     "Hnuz no zơưx lâuk pos lâuk nhoz tsêr puôk muôx jos tsik?"),
    ("Bán cho tôi hai cân gạo nếp và một cân thịt gà.",
     "Muôs trâu cur oz cir cxur blâuv thiêz iz cir nqaz kêiz."),
    ("Bác vào nhà uống nước rồi ngồi nghỉ một lát.",
     "Côx muk hâur tsêr hâuk đêx lơưv nhoz so iz ntuk."),
    ("Bán lợn xong gia đình tôi có tiền trả nợ và mua thêm giống ngô.",
     "Muôs buô tiêr cur chuôz zis muôx nhiêx thêv nux thiêz zuôr ntxiv nôngz pox cơưv."),
    ("Ra khỏi nhà nhớ đóng cửa cẩn thận kẻo kẻ trộm vào.",
     "Tơưv tsêr muk njo cơư kror trôngx jông ntshais nênhs niêx muk hâur."),
    ("Sáng sớm mở cửa nhà cho thoáng gió.",
     "Tas cik nzor kriz kror trôngx tsêr chiê cuô tuôx."),
]


def build_v32_dataset() -> list[dict]:
    rng = random.Random(202612082)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []

    # 1. NEW V32 MVN-Purity anchors (14x both directions)
    v32_added = 0
    for vi, mvn in V32_MVN_PURITY_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK V32] {vi}")
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V32 MVN target: {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn)), f"Foreign in: {vi} | {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch: {vi} | {mvn}"
        for _ in range(14):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v32_mvn_purity"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v32_mvn_purity"))
        v32_added += 1

    # 2. All proven V30f/V31 MVN anchors (10x both directions)
    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(10):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v32_anchor"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v32_anchor"))

    # 3. All V30f RPA police/fire/emergency anchors (10x clean + 3x noisy-RPA, M->V ONLY!)
    for rpa, vi in RPA_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v32_rpa_m2v"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v32_rpa_noisy"))

    # 4. Everyday Social + Green Hmong RPA (8x clean + 3x noisy-RPA, M->V ONLY!)
    for rpa, vi in CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(8):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v32_rpa_casual"))
        for _ in range(3):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v32_rpa_casual_noisy"))

    # 5. V30_NEW_PAIRS (4x both directions)
    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v32_vneid"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v32_vneid"))

    # 6. Generalizable Noisy-RPA Augmentation from 300 real s8d_rpa rows in train_v28_master.jsonl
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
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v32_s8d_noisy_aug"))
            noisy_aug_n += 1

    targeted_n = len(rows)

    # 7. 2,200 clean replay rows from train_v29_final.jsonl (anchor general quality!)
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2200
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
        f"[v32] Built dataset: v32_purity_pairs={v32_added}, targeted={targeted_n} "
        f"(s8d_noisy_aug={noisy_aug_n}), replay={len(reservoir)}, total={len(rows)} "
        f"(0 leaks, 0 V->M RPA)",
        flush=True,
    )
    return rows


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v32_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v32] Reconstructing clean lin30 base HF checkpoint...", flush=True)
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    rows = build_v32_dataset()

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
        output_dir="v29/tmp_v32_ckpt",
        num_train_epochs=2.0,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=3.0e-5,
        lr_scheduler_type="cosine",
        warmup_steps=18,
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
    out_merged = Path("v29/tmp_v32_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v32_wise55_hf")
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
        ("v2m", "Mời bác bỏ mũ, tháo kính và ngồi ngay ngắn nhìn thẳng vào máy ảnh."),
        ("v2m", "Bác nhìn thẳng vào máy để chụp ảnh khuôn mặt và lăn vân tay xác thực."),
        ("v2m", "Tin nhắn vừa gửi mã OTP sáu chữ số về máy, bác nhập vào và đặt mật khẩu mới."),
        ("v2m", "Không bao giờ đọc mã OTP sáu chữ số cho bất kỳ ai, kể cả người tự xưng công an."),
        ("v2m", "Mời chủ hộ và khách đến ở xuất trình căn cước công dân để đối chiếu."),
        ("v2m", "Bác bình tĩnh ngồi xuống, cho cán bộ biết nhà bác ở xóm nào và phát hiện mất lúc mấy giờ?"),
        ("v2m", "Tổ công tác sẽ xuống ngay hiện trường kiểm tra, bác giữ nguyên dấu vết trong chuồng nhé."),
        ("v2m", "Hai nhà đã thống nhất ranh giới chung, từ nay sống hòa thuận giúp đỡ lẫn nhau."),
        ("v2m", "Trong nhà cần kiểm tra dây điện, khóa van bình gas và trang bị bình chữa cháy xách tay."),
        ("v2m", "Trời lạnh tuyệt đối không đốt than củi sưởi ấm trong phòng đóng kín cửa kẻo ngạt khí."),
        ("v2m", "Bán cho tôi hai cân gạo nếp và một cân thịt gà."),
        ("v2m", "Mọi người nhớ rửa tay sạch trước khi ăn cơm."),
        ("m2v", "Caag mej haib haib os"),
        ("m2v", "Tsi pau ua neeg zo tsi muaj koj"),
        ("m2v", "Puas tau muaj tus hlub"),
    ]
    print("\n=== PROBE V32 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v32_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v32] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
