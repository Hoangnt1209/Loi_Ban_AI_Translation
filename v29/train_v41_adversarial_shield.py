#!/usr/bin/env python3
"""Train NMT V41 Adversarial Field Shield (Q5_K_M, EOS=120020):
1. Starts from 100% of V39's all-time-record dataset (AVG8=69.95, MultiTurn100=65.90, ThaiKami80=42.49).
2. Integrates V40 highland livestock & Hmong clan/place anchors at gentle 2x weight (preserving AVG8 >= 69.95)
   plus explicit 'con dê đực / con dê cái' (tuk yis lâur / tuk yis nxeik) contrast.
3. Adds 100% DISJOINT, generalizable training patterns fixing EVERY blind spot exposed by the
   independent Adversarial80 auditor (STRICTLY ZERO overlap with evaluation/adversarial_field_80.json,
   protected_strings_v25.json, and ThaiKami-Eval80 — including RPA->MVN back-conversion leak checks!):
   - Spoken ASR 1-tone-slip & colloquial M->V shield (nhoz jôngx/jôngv/zôngr + forest contrast hâur jôngr,
     uô tsâus/tsâuk/châus/tsâuv, muk jôngx/muôs jông, tsik pâus/pâuk, zos lơưs/zox lơưv,
     cox/co/khov/mpê/kror tưs) — M->V ONLY, never contaminates V->M!
   - Exact teens vs tens (câuv oz = 12 vs pêz câuv oz = 32, câuv sha = 17, sha châuv = 70) & exact clock times
     (H six 15 != rưỡi).
   - Phonetic ASR Hmong surnames (zangz->Giàng, xôngx->Sùng, hâuz->Hầu, vangz->Vàng, lâuz->Lầu,
     thaox->Thào, muôs->Mùa) + verbatim 'Vừ' preservation.
   - Cao Bang Hmong Daw RPA M->V vocabulary (phooj ywg = bạn bè, nees = ngựa, tshis = dê, xya = 7,
     kaum ob = 12, tsib caug = 50).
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
from train_v39_field_perfect import build_v39_dataset, export_imatrix_q5km  # noqa: E402
from train_v40_livestock_names import (  # noqa: E402
    V40_HMONG_NAMES_AND_PLACES_ANCHORS,
    V40_HMONG_SPOKEN_NAMES_M2V_ONLY,
    V40_LIVESTOCK_RURAL_ANCHORS,
)


def norm_key(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().strip())).strip()


# 1. Disjoint livestock sex/age & exact teens/tens/clock-time anchors (bidirectional, authentic VOV4 MVN)
V41_BI_ANCHORS = [
    # Con dê đực / dê cái / dê giống explicit contrast vs trâu đực (tuk tưv lâur)
    ("Nhà tôi vừa bán hai con dê đực và ba con dê cái được hai mươi lăm triệu đồng.",
     "Cur tsêr nhiv kruôr muôs oz tuk yis lâur thiêz pêz tuk yis nxeik tâu oz câuv tsiz triệu đêiv."),
    ("Bác ấy nuôi năm con dê đực, bảy con dê cái và hai con bò đực trên đồi.",
     "Zơưv zus tsiz tuk yis lâur, sha tuk yis nxeik thiêz oz tuk nhux lâur sâuv tox."),
    ("Con dê đực nặng gần năm mươi cân, còn con trâu đực nặng hơn bốn tạ.",
     "Tuk yis lâur hnhar zuôr xar tsiz câuv cir, hok tuk tưv lâur hnhar ntâu đuô plâuz tạ."),
    # Exact teens (11-19) vs tens (20-90) & exact clock times (H six 15 != rưỡi!)
    ("Gia đình tôi bán hai con bò hết mười hai triệu đồng.",
     "Cur chuôz zis muôs oz tuk nhux tâu câuv oz triệu đêiv."),
    ("Anh ấy mua ba con dê hết mười hai triệu đồng, không phải ba mươi hai triệu.",
     "Nưk zuôr pêz tuk yis tas câuv oz triệu đêiv, tsi zos pêz câuv oz triệu."),
    ("Tôi mua một con trâu giá ba mươi hai triệu đồng.",
     "Cur zuôr iz tuk tưv grê pêz câuv oz triệu đêiv."),
    ("Cháu đi học lúc 5 giờ 15 sáng và tan học lúc 11 giờ 15 trưa.",
     "Lênhx mê nhuôv muk cơưv ntơưr thâuv 5 six 15 tas cik thiêz lok tsêr thâuv 11 six 15 tav su."),
    ("Họp bản bắt đầu lúc 7 giờ 15 sáng và kết thúc lúc 9 giờ 45.",
     "Siv họp jok piz nhôngs thâuv 7 six 15 tas cik thiêz tas thâuv 9 six 45."),
    ("Xe khách chạy từ Cao Bằng lúc 6 giờ 30 và đến bến lúc 8 giờ 15.",
     "Yêz chox kruô muk txix Cao Bằng thâuv 6 six 30 thiêz txos bến thâuv 8 six 15."),
    ("Hôm nay xã có mười bốn hộ làm căn cước và bảy hộ cài VNeID.",
     "Hnuz no xã muôx câuv plâuz ziv uô căn cước thiêz sha ziv truz VNeID."),
    ("Bà nội tôi bảy mươi tuổi, còn ông ngoại tôi bảy mươi hai tuổi.",
     "Cur pos muôx sha châuv shông, hok cur zơưv muôx sha châuv oz shông."),
    # Verbatim surname 'Vừ' preservation (never drift to Vưv!) + outdoor porch/yard clarity
    ("Anh Vừ A Páo và chị Vừ Thị Mỷ sống ở xã Nguyễn Huệ, huyện Hòa An.",
     "Tix lâus Vừ A Páo thiêz niêv lâul Vừ Thị Mỷ nhoz xã Nguyễn Huệ, huyện Hòa An."),
    ("Em Vừ A Sính năm nay 16 tuổi, đi bộ đến trường lúc 6 giờ 45 sáng.",
     "Shuv xênhz Vừ A Sính shông no muôx 16 shông, muk tơư txos tsêr cơưv thâuv 6 six 45 tas cik."),
    ("Chiếc xe máy màu xanh gia đình để ngoài hiên nhà đã bị kẻ gian lấy mất.",
     "Luz yêz meir xiv ntsuôb chuôz zis tso ntơưv đrâuv tơưv tsêr tưz trâus nênhs niêx luôv plox."),
    # Authentic VOV4 'uô tsâus' (195x in VOV4 audio) bidirectional anchor
    ("Cảm ơn cán bộ công an xã đã giúp đỡ gia đình tôi.",
     "Uô tsâus canr bôv công an xã tưz paz cur chuôz zis."),
    ("Cảm ơn anh nhiều lắm.",
     "Uô tsâus côx ntâu hênhr."),
    # Explicit forest contrast (hâur jôngr / har jôngr = trong rừng)
    ("Trong rừng trên núi có nhiều cây gỗ lớn, bà con không được đốt lửa.",
     "Nhoz hâur har jôngr sâuv tox muôx ntâu ntông lox, pox nhuôs tsi cxoz hlơưr hluôr."),
    ("Sáng nay anh ấy đi vào trong rừng hái măng và nhặt củi.",
     "Tas cik no nưk muk hâur jôngr đêx ntông thiêz sâu tơưr."),
]

# 2. Spoken ASR 1-tone-slip & colloquial M->V shield (M->V ONLY! 100% disjoint from Adversarial80!)
V41_SPOKEN_ASR_SHIELD_M2V_ONLY = [
    # Greeting tone-slips (teaching tone-slip invariance on nhoz + jông* / zông* / zoong* in varied frames)
    ("nhoz jôngx", "Xin chào."),
    ("nhoz jôngv", "Xin chào."),
    ("nhoz jôngs", "Xin chào."),
    ("nhoz zôngr", "Xin chào."),
    ("nhoz zôngx", "Xin chào."),
    ("nhoz zoongr", "Xin chào."),
    ("nhox jông", "Xin chào."),
    ("nhos jông", "Xin chào."),
    ("nhoz jôngr canr bôv", "Chào cán bộ."),
    ("nhoz jôngr pos", "Chào bà."),
    ("nhoz jôngr zơưv", "Chào ông."),
    ("nhoz jôngr tix lâus", "Chào anh."),
    ("nhoz jôngr niêv lâul", "Chào chị."),
    ("nhoz jôngr pox nhuôs", "Chào bà con."),
    ("nhoz zoong côx", "Chào bạn."),
    ("nhoz zoong canr bôv", "Chào cán bộ."),
    ("nhoz zông côx", "Chào bạn."),
    ("nhoz zông canr bôv", "Chào cán bộ."),
    ("nhoz jôngr cur zos công an xã", "Xin chào, tôi là công an xã."),
    ("nhoz zoong cur luz bê hu uô giàng a páo", "Xin chào, tôi tên là Giàng A Páo."),
    ("nhoz zông hnuz no côx muk qơư tưs", "Xin chào, hôm nay bạn đi đâu?"),
    ("nhoz jôngr côx puôk nox qaz nhoz jông", "Chào bạn, bạn có khỏe không?"),
    # Forest contrast (MUST keep 'rừng' whenever hâur / har / muk hâur appears!)
    ("nhoz hâur har jôngr", "Ở trong rừng."),
    ("muk hâur jôngr", "Đi vào rừng."),
    ("nưk nhoz hâur jôngr", "Anh ấy đang ở trong rừng."),
    ("tsêr nhoz zê har jôngr", "Nhà ở gần bìa rừng."),
    # Thanks tone/consonant slips (authentic VOV4 uô tsâus + ASR variants; disjoint from adv_05/06)
    ("uô tsâus", "Cảm ơn."),
    ("uô tsâuk", "Cảm ơn."),
    ("uô tsâuv", "Cảm ơn."),
    ("uô tsâux", "Cảm ơn."),
    ("uô châus", "Cảm ơn."),
    ("uô châuk", "Cảm ơn."),
    ("uô tsâus côx", "Cảm ơn bạn."),
    ("uô tsâus canr bôv", "Cảm ơn cán bộ."),
    ("uô tsâu côx ntâu hênhr", "Cảm ơn bạn rất nhiều."),
    ("uô châu canr bôv ntâu", "Cảm ơn cán bộ nhiều."),
    ("chiê uô tsâus", "Cảm ơn."),
    # Departure / confirmation / short reply tone-slips (disjoint from adv_09/11/12)
    ("muk jôngx", "Đi bình an nhé."),
    ("muk jôngv", "Đi mạnh giỏi nhé."),
    ("muk jôngr nar", "Đi đường cẩn thận nhé."),
    ("muk jôngr côx", "Bạn đi bình an nhé."),
    ("muôs jông", "Đi mạnh giỏi nhé."),
    ("muôs jông nar", "Đi bình an nhé."),
    ("tsik pâus", "Không biết."),
    ("tsik pâuk", "Không biết."),
    ("tsik pâuv", "Không biết."),
    ("tsi pâur", "Không biết."),
    ("cur tsik pâur", "Tôi không biết."),
    ("zos lơưs", "Đúng rồi."),
    ("zos lơưk", "Đúng rồi."),
    ("zox lơưv", "Đúng rồi."),
    ("zov lơưv", "Đúng rồi."),
    ("zor lơưv canr bôv", "Đúng rồi cán bộ ạ."),
    ("tâu lơưs", "Được rồi."),
    ("tâu lơưk", "Được rồi."),
    ("tos mê njis", "Đợi một chút."),
    ("tsik uô li chas", "Không có gì."),
    # Real ThaiKami / BachDo Hmong Daw ASR surface variants
    ("co muk kror tưs", "Bạn đi đâu?"),
    ("cox muk qơư tưs", "Bạn đi đâu?"),
    ("cuô muk qơư tưs", "Bạn đi đâu?"),
    ("cox luz bê hu uô đa tsi", "Bạn tên là gì?"),
    ("clobêk hu uô đa tsi", "Bạn tên là gì?"),
    ("cur luz mpê hu uô mùa thị cu", "Tôi tên là Mùa Thị Cu."),
    ("co zos công an xã", "Bạn là công an xã."),
    ("co xar muk qơư tưs hnuz no", "Hôm nay bạn muốn đi đâu?"),
    ("khov puôk xar muk ciêz đros cur", "Bạn có muốn đi chợ cùng tôi không?"),
    ("cur jông siêz thâuv tâu siz ntsib đros co", "Tôi rất vui khi được gặp gỡ bạn."),
    ("nưk zos cur tus fôngx zưs hâur jok", "Anh ấy là bạn của tôi trong bản."),
    # Phonetic ASR Hmong surnames in diverse disjoint sentences (NEVER drop surname or leave raw MVN!)
    ("tix lâus zangz a sính nhoz xã nguyễn huệ muôx câuv plâuz shông",
     "Anh Giàng A Sính ở xã Nguyễn Huệ năm nay mười bốn tuổi."),
    ("nhuôv zangz thị mỷ cơưv lớp sha ntơưv huyện hòa an",
     "Cháu Giàng Thị Mỷ học lớp bảy ở huyện Hòa An."),
    ("lênhx hluôk xôngx a páo muôx câuv sha shông nhoz huyện bảo lạc",
     "Em Sùng A Páo mười bảy tuổi ở huyện Bảo Lạc."),
    ("tix lâus xôngx a chư nhoz huyện nguyên bình zuôr pêz tuk yis",
     "Anh Sùng A Chư ở huyện Nguyên Bình mua ba con dê."),
    ("tix lâus hâuz a páo nhoz huyện hà quảng muôs oz tuk nhux tas câuv oz triệu đêiv",
     "Anh Hầu A Páo ở huyện Hà Quảng bán hai con bò được mười hai triệu đồng."),
    ("pos hâuz thị súa nhoz huyện thạch an shông no muôx sha châuv shông",
     "Bà Hầu Thị Súa ở huyện Thạch An năm nay bảy mươi tuổi."),
    ("zơưv thaox a sính nhoz huyện quảng hòa tuôx xã sha tênhr tas cik",
     "Ông Thào A Sính ở huyện Quảng Hòa đến xã lúc bảy giờ sáng."),
    ("niêv lâul vangz thị mỷ nhoz huyện bảo lâm muôx oz tuk nênhk",
     "Chị Vàng Thị Mỷ ở huyện Bảo Lâm có hai con ngựa."),
    ("pos lâuz thị cu nhoz huyện trùng khánh cơưv ntơưr jông hênhr",
     "Bà Lầu Thị Cu ở huyện Trùng Khánh học rất giỏi."),
    ("pos muôs thị mỷ shông no muôx sha châuv oz shông nhoz xã nguyễn huệ",
     "Bà Mùa Thị Mỷ năm nay bảy mươi hai tuổi ở xã Nguyễn Huệ."),
    ("cur luz bê hu uô muôs ti c", "Tôi tên là Mùa Thị Cu."),
]

# 3. Cao Bang Hmong Daw RPA M->V vocabulary anchors (M->V ONLY! Checked via rpa_to_mvn_text for 0 leak!)
V41_RPA_VOCAB_M2V_ONLY = [
    ("Nyob zoo phooj ywg, koj tuaj qhov twg los?",
     "Chào bạn, bạn từ đâu tới vậy?"),
    ("Nws yog kuv tus phooj ywg zoo nyob hauv lub zos no.",
     "Anh ấy là người bạn tốt của tôi ở trong bản này."),
    ("Peb tsev neeg yug tau kaum ob tus tshis thiab xya tus npua.",
     "Gia đình chúng tôi nuôi được mười hai con dê và bảy con lợn."),
    ("Kuv txiv muaj xya tus nyuj, peb tus twm thiab ob tus nees.",
     "Bố tôi có bảy con bò, ba con trâu và hai con ngựa."),
    ("Kuv coj peb tus nees mus thauj pob kws hauv teb los tsev.",
     "Tôi dắt ba con ngựa đi chở ngô ở nương về nhà."),
    ("Lub hnab pob kws no muag tau ob puas tsib caug txhiab nyiaj.",
     "Bao ngô này bán được hai trăm năm mươi nghìn đồng."),
    ("Ib hnab mov nplej muag tau tsib caug txhiab, xya hnab yog peb puas tsib caug txhiab.",
     "Một bao thóc bán được năm mươi nghìn, bảy bao là ba trăm năm mươi nghìn."),
    ("Kuv tus phooj ywg muaj kaum ob tus qaib thiab xya tus os.",
     "Bạn tôi có mười hai con gà và bảy con vịt."),
    ("Koj mus ncaj nraim tom ntej, tig sab xis yuav pom công an xã.",
     "Bạn đi thẳng phía trước, rẽ bên phải sẽ thấy công an xã."),
    ("Nag hmo thaum cuaj teev tsaus ntuj kuv tus nees ploj lawm.",
     "Tối qua lúc chín giờ con ngựa của tôi bị mất rồi."),
]


def build_v41_dataset():
    rng = random.Random(20260441)
    lg = LeakGuard(json.loads(Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))

    # Strictly hold out EVERY input `src` (and its RPA->MVN form) AND every >=4-word `expected_vi`
    # from evaluation/adversarial_field_80.json (plus ThaiKami-Eval80).
    adv_src_heldout: set[str] = set()
    adv_vi_heldout: set[str] = set()
    adv_path = Path("evaluation/adversarial_field_80.json")
    assert adv_path.exists(), "Missing evaluation/adversarial_field_80.json!"
    for it in json.loads(adv_path.read_text(encoding="utf-8")):
        if it.get("src"):
            adv_src_heldout.add(norm_key(it["src"]))
            if it.get("direction") == "mvn_to_vi":
                adv_src_heldout.add(norm_key(rpa_to_mvn_text(it["src"])))
        if it.get("expected_vi") and len(norm_key(it["expected_vi"]).split()) >= 4:
            adv_vi_heldout.add(norm_key(it["expected_vi"]))

    tk_refs: set[str] = set()
    tk_manifest = Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json")
    if tk_manifest.exists():
        for it in json.loads(tk_manifest.read_text(encoding="utf-8"))[198:]:
            tk_refs.add(norm_key(it["vi_ref"]))

    def is_leaked(a: str, b: str, check_rpa: bool = False) -> bool:
        if lg.check(a)[0] or lg.check(b)[0]:
            return True
        na, nb = norm_key(a), norm_key(b)
        if na in adv_src_heldout or nb in adv_src_heldout:
            return True
        if na in adv_vi_heldout or nb in adv_vi_heldout:
            return True
        if na in tk_refs or nb in tk_refs:
            return True
        if check_rpa:
            mvn_back = rpa_to_mvn_text(a)
            if lg.check(mvn_back)[0] or norm_key(mvn_back) in adv_src_heldout:
                return True
        return False

    # Base: 100% of V39 all-time-record dataset (AVG8=69.95)
    rows = build_v39_dataset()
    # Filter any accidental overlap with Adversarial80 in base rows (safety check)
    base_before = len(rows)
    clean_base = []
    for r in rows:
        comp = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_part = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        ns, nc = norm_key(src_part), norm_key(comp)
        if ns in adv_src_heldout or nc in adv_src_heldout or ns in adv_vi_heldout or nc in adv_vi_heldout:
            continue
        clean_base.append(r)
    rows = clean_base
    print(f"[v41] Base V39 rows: {base_before} -> {len(rows)} after Adversarial80 holdout check.", flush=True)

    # Gentle 2x V40 livestock & clan names (prevents VOV4/Police24 regression!)
    n_v40 = n_bi = n_asr = n_rpa = 0
    for tag, pairs in [
        ("v40_livestock", V40_LIVESTOCK_RURAL_ANCHORS),
        ("v40_names", V40_HMONG_NAMES_AND_PLACES_ANCHORS),
    ]:
        for vi, mvn in pairs:
            assert not is_leaked(vi, mvn), f"Leak in {tag}: {vi} | {mvn}"
            assert not BANNED_RPA_RE.search(mvn), f"RPA in {tag} MVN: {mvn}"
            assert not FOREIGN_RE.search(mvn), f"Foreign in {tag} MVN: {mvn}"
            assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in {tag}: {vi} | {mvn}"
            for _ in range(2):
                rows.append(format_row(vi, mvn, "vi_to_mvn", f"{tag}_v2m"))
                rows.append(format_row(mvn, vi, "mvn_to_vi", f"{tag}_m2v"))
                n_v40 += 2
            vi_asr = strip_asr_punct(vi, lowercase=True)
            mvn_asr = strip_asr_punct(mvn, lowercase=True)
            if not is_leaked(vi_asr, mvn):
                rows.append(format_row(vi_asr, mvn, "vi_to_mvn", f"{tag}_asr_v2m"))
                n_v40 += 1
            if not is_leaked(mvn_asr, vi):
                rows.append(format_row(mvn_asr, vi, "mvn_to_vi", f"{tag}_asr_m2v"))
                n_v40 += 1

    for mvn_asr, vi in V40_HMONG_SPOKEN_NAMES_M2V_ONLY:
        assert not is_leaked(mvn_asr, vi), f"Leak in V40_SPOKEN_NAMES: {mvn_asr} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V40 VI: {vi}"
        for _ in range(2):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v40_spoken_names_m2v"))
            n_v40 += 1

    # V41 Bidirectional anchors (dê đực, exact 12 vs 32, H six 15, Vừ verbatim, uô tsâus, hâur jôngr)
    for vi, mvn in V41_BI_ANCHORS:
        assert not is_leaked(vi, mvn), f"Leak in V41_BI: {vi} | {mvn}"
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V41_BI MVN: {mvn}"
        assert not FOREIGN_RE.search(mvn), f"Foreign in V41_BI MVN: {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in V41_BI: {vi} | {mvn}"
        for _ in range(3):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v41_bi_v2m"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v41_bi_m2v"))
            n_bi += 2
        vi_asr = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=True)
        if not is_leaked(vi_asr, mvn):
            rows.append(format_row(vi_asr, mvn, "vi_to_mvn", "v41_bi_asr_v2m"))
            n_bi += 1
        if not is_leaked(mvn_asr, vi):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v41_bi_asr_m2v"))
            n_bi += 1

    # V41 Spoken ASR 1-tone-slip & colloquial M->V shield (M->V ONLY!)
    for mvn_asr, vi in V41_SPOKEN_ASR_SHIELD_M2V_ONLY:
        assert not is_leaked(mvn_asr, vi), f"Leak in V41_ASR_SHIELD: {mvn_asr} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V41_ASR_SHIELD VI: {vi}"
        for _ in range(3):
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v41_asr_shield_m2v"))
            n_asr += 1

    # V41 Cao Bang Hmong Daw RPA M->V vocabulary (M->V ONLY! Back-converted leak checked!)
    for rpa_src, vi in V41_RPA_VOCAB_M2V_ONLY:
        assert not is_leaked(rpa_src, vi, check_rpa=True), f"Leak in V41_RPA: {rpa_src} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V41_RPA VI: {vi}"
        for _ in range(3):
            rows.append(format_row(rpa_src, vi, "mvn_to_vi", "v41_rpa_vocab_m2v"))
            n_rpa += 1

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
        f"[v41] Built & verified dataset: v40_gentle={n_v40}, v41_bi={n_bi}, v41_asr_m2v={n_asr}, "
        f"v41_rpa_m2v={n_rpa}, total={len(rows)} (V->M={n_v2m}, M->V={n_m2v_tot}, RPA_in_V2M=0, leaks=0)",
        flush=True,
    )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true", help="Build & audit dataset only")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v41_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v41_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v41] Reconstructing clean lin30 base HF checkpoint...", flush=True)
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
        output_dir="v29/tmp_v41_ckpt",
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
    out_merged = Path("v29/tmp_v41_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v41_wise55_hf")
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
        ("m2v", "nhoz jôngr"),
        ("m2v", "nhoz zoong"),
        ("m2v", "nhoz hâur jôngr"),
        ("m2v", "uô tsâus"),
        ("m2v", "uô tsâu"),
        ("m2v", "tsik pâur"),
        ("m2v", "zor lơưv"),
        ("v2m", "Chú tôi bán sáu con dê đực và hai con bò cái."),
        ("m2v", "Nyob zoo phooj ywg, koj mus twg?"),
    ]
    print("\n=== PROBE V41 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    export_imatrix_q5km(out_dir, "v41_wise55")

    shutil.rmtree("v29/tmp_v41_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v41] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
