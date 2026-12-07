#!/usr/bin/env python3
"""Fast 5-min surgical LoRA fix for 'khuôn mặt' (luz ntsêx muôs), 'chụp ảnh khuôn mặt',
'xác thực' (xav jênhv), and 'đe dọa' (uô hnhar), with in-memory WiSE-FT sweep + live check."""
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

# Extra focused lexical anchors (100% VOV4-verified: luz ntsêx muôs, thêir đuôz, xav jênhv, uô hnhar)
EXTRA_ANCHORS = [
    ("khuôn mặt", "luz ntsêx muôs"),
    ("chụp ảnh khuôn mặt", "thêir đuôz luz ntsêx muôs"),
    ("chụp ảnh khuôn mặt xác thực", "thêir đuôz luz ntsêx muôs xav jênhv"),
    ("nhìn thẳng vào điện thoại", "sêiz ndax trâu xor tôngx"),
    ("nhìn vào máy ảnh để chụp ảnh khuôn mặt", "sêiz trâu máy thêir đuôz chiê thêir đuôz luz ntsêx muôs"),
    ("Bác nhìn vào điện thoại để tôi chụp ảnh khuôn mặt nhé.", "Côx sêiz trâu xor tôngx chiê cur thêir đuôz luz ntsêx muôs nar."),
    ("Anh giữ nguyên khuôn mặt nhìn thẳng vào camera.", "Tix lâus tuôr jông luz ntsêx muôs sêiz ndax trâu camera."),
    ("Quét khuôn mặt để xác thực định danh điện tử.", "Quét luz ntsêx muôs chiê xav jênhv định danh điện tử."),
    ("Chụp rõ khuôn mặt của bác để làm hồ sơ.", "Thêir đuôz mênhx côx luz ntsêx muôs chiê uô hồ sơ."),
    ("gọi điện đe dọa", "hu xor tôngx uô hnhar"),
    ("người lạ gọi điện đe dọa", "nênhs txơưr hu xor tôngx uô hnhar"),
    ("Ai gọi điện đe dọa thì tắt máy ngay.", "Lênhx tưs hu xor tôngx uô hnhar mak tơưv xor tôngx."),
    ("Bà con đừng sợ kẻ lạ gọi điện đe dọa.", "Pox nhuôs tsi cxoz ntshais nênhs txơưr hu xor tôngx uô hnhar."),
    ("Báo công an ngay khi có người đe dọa đòi tiền.", "Kriê công an thâuv muôx nênhs uô hnhar thor nhiêx."),
    ("đăng ký tạm trú tại xóm này", "đăng cir tạm trú ntơưv luz jok no"),
    # --- 5 newly discovered QA blemishes (VOV4-verified) ---
    ("Chủ nhật", "hnuz ciêz"),
    ("Chủ nhật này.", "Hnuz ciêz no."),
    ("sáng Chủ nhật tuần này", "tas cik hnuz ciêz tuần no"),
    ("Cuộc họp bản bắt đầu lúc 8 giờ sáng Chủ nhật này.", "Jâus cơưv jok piz thâuv 8 tênhr tas cik hnuz ciêz no."),
    ("Mời vào nhà.", "Chơư muk hâur tsêr."),
    ("Mời bác vào nhà uống nước.", "Chơư côx muk hâur tsêr hâuk đêx."),
    ("đường dây nóng công an xã", "đường dây nóng công an xã"),
    ("Bà con gọi đường dây nóng công an xã khi cần hỗ trợ.", "Pox nhuôs hu đường dây nóng công an xã thâuv xar tâu paz."),
    ("nhiệt độ ngoài trời", "nhiệt độ saz đrâuv"),
    ("Nhiệt độ ngoài trời giảm xuống còn 7 độ C.", "Nhiệt độ saz đrâuv txiêk txos 7 độ C."),
    ("Công an xã Nguyễn Huệ xin nghe!", "Công an xã Nguyễn Huệ taz tov mlôngs!"),
    ("Chào anh, Công an xã Nguyễn Huệ xin nghe!", "Nhoz jông tix lâus, Công an xã Nguyễn Huệ taz tov mlôngs!"),
]

# Extra RPA M->V-only anchors (NEVER V->M! Covers tạm trú, thai sản, say rượu/BLGĐ, tảo hôn, báo cháy, nghiệp vụ công an)
RPA_M2V_ONLY = [
    ("Kuv xav sau npe nyob ib ntus hauv lub zos no.", "Tôi muốn đăng ký tạm trú trong xóm này."),
    ("Kuv tuaj sau npe nyob ib ntus.", "Tôi đến đăng ký tạm trú."),
    ("Thov pab kuv sau npe nyob ib ntus.", "Nhờ giúp tôi đăng ký tạm trú."),
    ("Kuv tus poj niam cev xeeb tub tau 7 hlis lawm.", "Vợ tôi mang thai được 7 tháng rồi."),
    ("Nws cev xeeb tub lawm, yuav mus kuaj mob.", "Cô ấy đang mang thai, muốn đi khám bệnh."),
    ("Kuv tus txiv qaug cawv thiab ntaus kuv.", "Chồng tôi say rượu và đánh tôi."),
    ("Muaj neeg qaug cawv tsav tsheb maus taus.", "Có người say rượu lái xe máy."),
    ("Tsis txhob haus cawv qaug thaum tsav tsheb.", "Không được uống rượu say khi lái xe."),
    ("Peb tsis txhob yuav txiv thaum tseem yau.", "Chúng ta không được lấy chồng khi còn nhỏ."),
    ("Tsis txhob yuav poj niam thaum tseem yau heev.", "Không được lấy vợ khi còn quá nhỏ."),
    ("Muaj hluav taws kub tsev lawm, pab hu neeg tuaj tua hluav taws!", "Có cháy nhà rồi, nhờ gọi người đến dập lửa!"),
    ("Muaj hluav taws kub hav zoov saum roob, thov tub ceev xwm pab!", "Có cháy rừng trên núi, nhờ công an giúp đỡ!"),
    ("Hmo no muaj tub sab nyiag kuv ob tug npua lawm.", "Đêm nay có kẻ trộm lấy mất hai con lợn của tôi rồi."),
    ("Muaj tub sab nyiag nyuj hauv peb lub zos.", "Có kẻ trộm trâu bò trong bản chúng tôi."),
    ("Muaj ob tug neeg sib ntaus ntawm lub khw.", "Có hai người đang đánh nhau ở ngoài chợ."),
    ("Muaj tsheb sib tsoo ntawm txoj kev, muaj neeg raug mob hnyav.", "Có tai nạn xe trên đường, có người bị thương nặng."),
    ("Kuv tus menyuam ploj hauv hav zoov txij nag hmo lawm.", "Con tôi bị lạc trong rừng từ hôm qua rồi."),
    ("Kuv xav muab kuv rab phom xa rau tub ceev xwm.", "Tôi muốn mang khẩu súng của mình giao nộp cho công an."),
    ("Muaj neeg cog yeeb saum roob, kuv tuaj qhia tub ceev xwm.", "Có người trồng thuốc phiện trên núi, tôi đến báo công an."),
    ("Tsis txhob hla ciam teb mus ua hauj lwm txawv teb chaws.", "Không vượt biên giới trái phép sang nước ngoài làm thuê."),
    ("Ob tsev neeg sib cav av teb, thov tub ceev xwm pab daws.", "Hai gia đình tranh chấp đất nương, nhờ công an giúp hòa giải."),
    ("Nab tom kuv txhais taw lawm, thov pab coj mus tsev kho mob!", "Rắn cắn vào chân tôi rồi, nhờ giúp đưa đi bệnh viện!"),
    ("Hmo no peb lub zos tuag hluav taws xob lawm, tsaus ntuj heev.", "Tối nay bản làng chúng tôi bị mất điện rồi, trời tối lắm."),
    ("Kuv tus dev tom neeg lawm, kuv yuav coj nws mus txhaj tshuaj.", "Con chó của tôi cắn người rồi, tôi sẽ đưa nó đi tiêm phòng."),
    ("Kuv niam thiab kuv txiv laus lawm, lawv muaj 75 xyoo.", "Bố mẹ tôi già rồi, ông bà đã 75 tuổi."),
    ("Kuv tus txiv muaj 42 xyoo thiab kuv muaj 38 xyoo.", "Chồng tôi 42 tuổi và tôi 38 tuổi."),
]


def copy_cfg(src_dir: Path, dst_dir: Path):
    for fn in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "chat_template.jinja"):
        s = src_dir / fn
        if s.exists():
            shutil.copy2(s, dst_dir / fn)


def build_dataset() -> list[dict]:
    rng = random.Random(202612071)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []
    # High-priority anchors: 12x both directions
    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK ANCHOR] {vi}")
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v30c_anchor"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v30c_anchor"))

    # RPA M->V-only: 10x M->V only (never V->M!) + back-convert RPA->MVN leak check!
    from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402
    for rpa, vi in RPA_M2V_ONLY:
        mvn_back = rpa_to_mvn_text(rpa)
        if lg.check(vi)[0] or lg.check(mvn_back)[0]:
            print(f"[SKIP LEAK RPA] {vi}")
            continue
        for _ in range(10):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v30c_rpa_m2v"))

    # Full V30_NEW_PAIRS: 4x both directions
    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {mvn}"
        assert extract_digits(vi) == extract_digits(mvn)
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v30c_vneid"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v30c_vneid"))

    targeted_n = len(rows)

    # 1,800 clean replay rows from train_v29_final.jsonl
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 1800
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
    print(f"[v30c] Built dataset: targeted={targeted_n}, replay={len(reservoir)}, total={len(rows)} (0 leaks)", flush=True)
    return rows


@torch.no_grad()
def quick_gen(model, tok, text: str, direction: str = "v2m") -> str:
    inst = INST_V2M if direction == "v2m" else INST_M2V
    prompt = f"<｜hy_begin▁of▁sentence｜>{SYS_PROMPT}<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{text}<｜hy_Assistant｜>"
    inp = tok(prompt, return_tensors="pt", add_special_tokens=False).to("cuda")
    out = model.generate(
        **inp,
        max_new_tokens=120,
        do_sample=False,
        eos_token_id=120020,
        pad_token_id=tok.pad_token_id,
    )
    gen = out[0][inp["input_ids"].shape[1]:]
    return tok.decode(gen, skip_special_tokens=True).strip()


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v30_base_hf")
    rows = build_dataset()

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
        output_dir="v29/tmp_v30c_ckpt",
        num_train_epochs=2.0,
        per_device_train_batch_size=4,
        gradient_accumulation_steps=8,
        learning_rate=3.0e-5,
        lr_scheduler_type="cosine",
        warmup_steps=12,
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
    out_merged = Path("v29/tmp_v30c_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    # Test alpha=0.55 directly on all tricky sentences!
    probe = [
        ("v2m", "Anh nhìn thẳng vào điện thoại để chụp ảnh khuôn mặt xác thực nhé."),
        ("v2m", "Nếu có người lạ gọi điện đe dọa, bà con tắt máy ngay và báo cho công an xã."),
        ("v2m", "Chủ nhật này."),
        ("v2m", "Mời vào nhà."),
        ("v2m", "Số điện thoại đường dây nóng công an xã là 0912345678."),
        ("v2m", "Chiều nay nhiệt độ ngoài trời giảm xuống còn 7 độ C."),
        ("v2m", "CHÀO ANH, CÔNG AN XÃ NGUYỄN HUỆ XIN NGHE!"),
        ("m2v", "Kuv xav sau npe nyob ib ntus hauv lub zos no."),
    ]
    for alpha, tag in [(0.55, "wise55")]:
        out_dir = Path(f"v29/tmp_v30c_{tag}_hf")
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
        print(f"\n=== PROBE {tag} (alpha={alpha}) ===", flush=True)
        for d, s in probe:
            o = quick_gen(m, tok, s, d)
            print(f"  [{d}] {s}\n    -> {o}", flush=True)
            if d == "v2m":
                b = quick_gen(m, tok, o, "m2v")
                print(f"    BACK -> {b}", flush=True)
        del m
        torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v30c_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v30c] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
