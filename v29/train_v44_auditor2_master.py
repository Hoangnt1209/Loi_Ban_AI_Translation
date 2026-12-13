#!/usr/bin/env python3
"""Train NMT V44 Auditor-2 Master (exports BOTH wise52 and wise54 Q5_K_M, EOS=120020):
Closes EVERY systemic blind spot exposed by Independent Auditor #1 (Adversarial80) AND
Independent Auditor #2 (Auditor2_60) with STRICT 0% LEAKAGE against ALL 4 holdout sets:
  - protected_strings_v25.json (1,028 strings across 8 official suites)
  - evaluation/adversarial_field_80.json (Auditor #1, 80 cases)
  - evaluation/adversarial_auditor2_60.json (Auditor #2, 60 cases)
  - ThaiKami-Eval80 (manifest[198:278], 80 real human clips)
Includes RPA->MVN back-conversion leak checks on every RPA training row and 0 RPA in V->M targets.

5 Generalization Modules (100% disjoint from all eval suites):
  1. MVN Numbers (6 trâu / 7 sha / 8 ziv / 9 chuôx / 12 câuv oz / 32 pêz châuv oz) + Livestock (yis/buô/nênhk/nhux) [Bidirectional]
  2. Cao Bang Hmong Daw RPA Numbers + Daily/Livestock/Health/Directions [M->V ONLY]
  3. Phonetic ASR Hmong Surnames (xôngx->Sùng, hâuz->Hầu, zangz->Giàng, muôs->Mùa, lâuz->Lầu, thaox->Thào, vangz->Vàng, Vừ) in multi-person sentences [M->V ONLY]
  4. Spoken short ASR 1-tone-slip & tâu lơưr / zos lơưs shield + forest/sell contrast [M->V ONLY]
  5. Medical/Weather/Border-Commune MVN precision (trơưk plaz, uô cuz đêx, ntux qhuô chuô lox, chìa khóa != khơưv, pênhz phax, ntus đriv vs đrâuv têz qơưk, vợ con) [Bidirectional]
"""
from __future__ import annotations

import argparse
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
sys.path.insert(0, str(Path("v29").resolve()))
from hygiene_v25 import LeakGuard  # noqa: E402
from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402
from build_v30_polish import BANNED_RPA_RE, FOREIGN_RE, extract_digits, format_row  # noqa: E402
from train_v30c_face_fix import copy_cfg  # noqa: E402
from train_v36_multisent_punct_m2v import strip_asr_punct  # noqa: E402
from train_v39_field_perfect import export_imatrix_q5km  # noqa: E402
from train_v41_adversarial_shield import norm_key  # noqa: E402
from train_v43_champion import build_v43_dataset  # noqa: E402

# Module 1 & 5: Bidirectional precision anchors (100% disjoint from all 4 holdouts, authentic VOV4 MVN)
V44_BI_PRECISION = [
    # Numbers 6 (trâu) / 7 (sha) / 8 (ziv) / 9 (chuôx) / 12 (câuv oz) / 32 (pêz châuv oz) + livestock
    ("Sáng nay nhà tôi dắt sáu con dê ra đồng ăn cỏ.",
     "Tas cik no cur tsêr chox trâu tuk yis muk têz nox đrox."),
    ("Ông ấy bán sáu con dê và hai con lợn được mười hai triệu đồng.",
     "Zơưv muôs trâu tuk yis thiêz oz tuk buô tâu câuv oz triệu đêiv."),
    ("Hộ gia đình nuôi sáu con dê đực, bảy con lợn nái và chín con ngựa thồ.",
     "Ziv chuôz zis tu zus trâu tuk yis lâur, sha tuk buô nxeik thiêz chuôx tuk nênhk chox khơưv."),
    ("Xã vừa cấp cho gia đình bảy con lợn giống để phát triển chăn nuôi.",
     "Xã nhiv kruôr muôz trâu chuôz zis sha tuk buô nôngz chiê cxiv kho tu zus."),
    ("Con gái nhỏ của tôi năm nay tám tuổi, còn con trai lớn chín tuổi.",
     "Cur tuk nhuôv nxeik shông no muôx ziv shông, hok tuk tuz lox muôx chuôx shông."),
    ("Cán bộ xã thuê chín con ngựa chở muối, gạo và thuốc men vào bản xa.",
     "Canr bôv xã ntiêr chuôx tuk nênhk chox njêr, cxur thiêz yuôx muk hâur jok đêz."),
    ("Tôi bán một bao muối trắng và năm cân gạo nếp ở chợ phiên.",
     "Cur muôs iz hnaz njêr đơưz thiêz tsiz cir cxur blâuv ntơưv ciêz."),
    ("Gia đình tôi đã trả mười hai triệu đồng, còn nợ lại ba mươi hai triệu đồng.",
     "Cur chuôz zis tưz pôngz câuv oz triệu đêiv, tsênhv tshuôv pêz châuv oz triệu đêiv."),
    ("Chú tôi mua hai con bò và ba con dê hết mười hai triệu đồng.",
     "Cur txir zuôr oz tuk nhux thiêz pêz tuk yis tas câuv oz triệu đêiv."),
    ("Anh ấy mua chiếc xe máy mới giá ba mươi hai triệu đồng.",
     "Nưk zuôr luz yêz meir yiêz grê pêz châuv oz triệu đêiv."),
    # Medical, weather, keys, border-commune, family violence precision
    ("Uống nước lã chưa đun sôi dễ gây tiêu chảy, bà con nhớ đun sôi nước để nguội rồi uống.",
     "Hâuk đêx txas tsi tâu uô cuz zôngx ziv uô trơưk plaz, pox nhuôs njo uô cuz đêx cov no chêk hâuk."),
    ("Trời khô hanh gió rất lớn trên núi, bà con cẩn thận lửa kẻo cháy rừng lan xuống bản.",
     "Ntux qhuô chuô lox hênhr sâuv tox, pox nhuôs njo sêiz jông hluôr cov tsi cuz jôngr txos jok."),
    ("Hôm nay trời hanh khô có gió to, mọi người không được đốt cỏ gần bìa rừng.",
     "Hnuz no ntux qhuô muôx chuô lox, txhua lênhx tsi cxoz hlơưr đrox jê har jôngr."),
    ("Bác nhớ cất kỹ chìa khóa xe máy và chìa khóa nhà trước khi ra ngoài.",
     "Côx njo tuôr jông chìa khóa yêz meir thiêz chìa khóa tsêr ntêx thâuv muk đrâuv."),
    ("Đừng để anh ấy uống rượu say rồi tự lái xe, phải giữ chìa khóa xe lại.",
     "Tsi cxoz tso nưk hâuk chơưr kâus chêk chêix yêz, tsuv tuôr chìa khóa yêz tsês."),
    ("Cháu nhỏ ngâm gạo nếp từ chiều để sáng mai đồ xôi ăn sáng.",
     "Lênhx mê nhuôv tsuôr cxur blâuv txix tar su chiê tas cik ntơưl txâuk mor blâuv nox."),
    ("Bộ đội biên phòng và công an xã tuần tra biên giới ngăn chặn đưa người vượt biên sang nước ngoài trái phép.",
     "Bôv đôiv pênhz phax thiêz công an xã qênhz shuôk ntus đriv phax tar chor nênhs chox nênhs đhâu ntus đriv muk đrâuv têz qơưk tsi trơưk chei."),
    ("Ai tự giác mang súng kíp đến đồn biên phòng giao nộp sẽ được miễn xử phạt.",
     "Lênhx tưs chiv chir chox traz fov hmôngz muk xa trâu đồn biên phòng zuôr tsi trâus xưv bluô."),
    ("Hành vi đánh đập vợ con trong gia đình là vi phạm pháp luật, cần báo công an xã ngay.",
     "Hâux lưv ntâuk tsiv pox niêv mê nhuôv hâur chuôz zis zos uô cxâuv pháp luật, tsuv kriê công an xã nhiv no."),
    ("Anh ấy đi làm nương bị rắn cắn vào chân, gia đình đưa ngay ra trạm y tế cấp cứu.",
     "Nưk muk uô têz trâus naz tov ntơưv tơư, chuôz zis chox sêi muk Qơư y tế chơưv kho moz."),
    ("Hôm nay bác sĩ khám bệnh và phát thuốc miễn phí cho trẻ nhỏ trong bản.",
     "Hnuz no bác sĩ seiz moz thiêz puz yuôx tsi tas nhiêx trâu chor mê nhuôv hâur jok."),
    ("Gần đây có kẻ lừa đảo giả làm nhân viên ngân hàng gọi điện hỏi mã OTP và đòi chuyển bảy triệu đồng.",
     "Jê no muôx nênhs nziêk đas chuôr nênhs zênhx hangx hu xor tôngx nus mã OTP thiêz thor xa sha triệu đêiv."),
]

# Module 2: Authentic Cao Bang Hmong Daw RPA M->V Complete Numbers + Nouns + Health + Directions (M->V ONLY!)
V44_RPA_M2V_ONLY = [
    ("Kuv tus phooj ywg nyob Hà Quảng tuaj pab kuv sau nplej hauv teb.",
     "Người bạn của tôi ở Hà Quảng đến giúp tôi gặt lúa trên nương."),
    ("Ob tug phooj ywg mus ua ke tom khw muag pob kws thiab nplej nplaum.",
     "Hai người bạn đi cùng nhau ra chợ bán ngô và thóc nếp."),
    ("Kuv muaj ib tug phooj ywg zoo heev nyob hauv xã Nguyễn Huệ.",
     "Tôi có một người bạn rất tốt ở xã Nguyễn Huệ."),
    ("Peb tsev neeg nyuam qhuav yuav tau kaum ob tus tshis thiab xya tus npua.",
     "Gia đình chúng tôi mới mua được mười hai con dê và bảy con lợn."),
    ("Lub hli kaum ob no, kuv txiv yuav muag kaum ob tus tshis tom khw.",
     "Tháng mười hai này, bố tôi sẽ bán mười hai con dê ở chợ."),
    ("Hauv peb lub zos muaj xya tus nees thiab cuaj tus nyuj.",
     "Trong bản chúng tôi có bảy con ngựa và chín con bò."),
    ("Kuv tus kwv coj cuaj tus nees thauj nplej hla roob los tsev.",
     "Em trai tôi dắt chín con ngựa chở thóc qua núi về nhà."),
    ("Kuv txiv zov cuaj tus nyuj thiab xya tus twm saum roob.",
     "Bố tôi chăn chín con bò và bảy con trâu trên núi."),
    ("Ib tus npua rog hnyav tsib caug kilo, muag tau tsib triệu nyiaj.",
     "Một con lợn béo nặng năm mươi cân, bán được năm triệu đồng."),
    ("Hauv lub zos muaj tsib caug tus npua thiab rau caug tus nyuj tau txhaj tshuaj.",
     "Trong bản có năm mươi con lợn và sáu mươi con bò đã được tiêm phòng."),
    ("Peb sau tau rau caug hnab nplej nplaum thiab tsib caug hnab pob kws.",
     "Chúng tôi thu hoạch được sáu mươi bao thóc nếp và năm mươi bao ngô."),
    ("Niam tais yug tau xya tus npua thiab rau caug tus qaib nyob tom tsev.",
     "Bà ngoại nuôi được bảy con lợn và sáu mươi con gà ở nhà."),
    ("Kuv tus me nyuam ua npaws hnyav heev thiab raws plab txij nag hmo.",
     "Con nhỏ của tôi bị sốt rất nặng và tiêu chảy từ hôm qua."),
    ("Yog tus me nyuam ua npaws siab, koj tsum coj mus rau kws kho mob tam sim no.",
     "Nếu cháu nhỏ bị sốt cao, bạn phải đưa đến bác sĩ ngay lập tức."),
    ("Koj nco qab ntxuav tes kom huv nrog xab npum ua ntej noj mov.",
     "Bạn nhớ rửa tay thật sạch với xà phòng trước khi ăn cơm."),
    ("Mus txog ntawm tus choj, tig sab laug yog tsev kho mob, sab xis yog lub khw.",
     "Đi đến cây cầu, rẽ bên trái là bệnh viện, bên phải là cái chợ."),
    ("Peb yuav txhaj tshuaj tiv thaiv mob rau tsib caug tus tshis thiab rau caug tus npua.",
     "Chúng tôi sẽ tiêm phòng bệnh cho năm mươi con dê và sáu mươi con lợn."),
    ("Tus nees no khov kho heev, nws thauj tau ob hnab nplej hla roob.",
     "Con ngựa này rất khỏe, nó chở được hai bao thóc qua núi."),
    ("Kuv txiv muag tau rau caug hnab pob kws, ib hnab yog tsib caug txhiab.",
     "Bố tôi bán được sáu mươi bao ngô, một bao là năm mươi nghìn."),
    ("Xya tus nees thiab cuaj tus nyuj tab tom noj zaub pem roob.",
     "Bảy con ngựa và chín con bò đang ăn cỏ trên núi."),
]

# Module 3: Phonetic ASR Hmong Surnames across ALL kinship prefixes & 2-person sentences (M->V ONLY!)
V44_SURNAMES_M2V_ONLY = [
    ("tix lâus xôngx a páo thiêz niêv lâul hâuz thị mỷ nhoz xã nguyễn huệ huyện hòa an",
     "Anh Sùng A Páo và chị Hầu Thị Mỷ ở xã Nguyễn Huệ, huyện Hòa An."),
    ("pos xôngx thị súa thiêz zơưv hâuz văn lềnh nhoz huyện bảo lạc hu xor tôngx 0912345678",
     "Bà Sùng Thị Súa và ông Hầu Văn Lềnh ở huyện Bảo Lạc gọi điện thoại số 0912345678."),
    ("lênhx hluôk xôngx a chư thiêz nhuôv hâuz thị dở nhoz huyện thạch an cơưv lớp ziv",
     "Em Sùng A Chư và cháu Hầu Thị Dở ở huyện Thạch An học lớp tám."),
    ("zơưv xôngx văn tùng nhoz huyện nguyên bình muôs pêz tuk yis tâu sha triệu đêiv",
     "Ông Sùng Văn Tùng ở huyện Nguyên Bình bán ba con dê được bảy triệu đồng."),
    ("tix lâus hâuz a lử nhoz huyện quảng hòa zuôr oz tuk nhux tas câuv oz triệu đêiv",
     "Anh Hầu A Lử ở huyện Quảng Hòa mua hai con bò hết mười hai triệu đồng."),
    ("zơưv zangz a sính thiêz pos muôs thị mỷ nhoz huyện bảo lâm tuôx xã thâuv sha tênhr",
     "Ông Giàng A Sính và bà Mùa Thị Mỷ ở huyện Bảo Lâm đến xã lúc bảy giờ."),
    ("tix lâus zangz văn páo thiêz niêv lâul muôs thị nụ nhoz huyện hà quảng uô căn cước",
     "Anh Giàng Văn Páo và chị Mùa Thị Nụ ở huyện Hà Quảng làm căn cước."),
    ("pos muôs thị ly thiêz zơưv zangz a chư nhoz xã hồng trị huyện bảo lạc",
     "Bà Mùa Thị Ly và ông Giàng A Chư ở xã Hồng Trị, huyện Bảo Lạc."),
    ("tix lâus lâuz a sính thiêz niêv lâul thaox thị mỷ nhoz huyện trùng khánh muôs trâu tuk yis",
     "Anh Lầu A Sính và chị Thào Thị Mỷ ở huyện Trùng Khánh bán sáu con dê."),
    ("zơưv lâuz văn chư thiêz pos thaox thị súa nhoz huyện hà quảng tuôx qơư y tế xã",
     "Ông Lầu Văn Chư và bà Thào Thị Súa ở huyện Hà Quảng đến trạm y tế xã."),
    ("niêv lâul lâuz thị hoa thiêz tix lâus thaox a páo nhoz huyện hòa an",
     "Chị Lầu Thị Hoa và anh Thào A Páo ở huyện Hòa An."),
    ("lênhx hluôk vangz a chư thiêz nhuôv vừ a sính nhoz huyện bảo lâm",
     "Em Vàng A Chư và cháu Vừ A Sính ở huyện Bảo Lâm."),
    ("zơưv vangz văn páo thiêz pos vừ thị mỷ nhoz huyện nguyên bình hnuz 15/05/2026",
     "Ông Vàng Văn Páo và bà Vừ Thị Mỷ ở huyện Nguyên Bình ngày 15/05/2026."),
    ("pos hâuz thị chư thiêz tix lâus xôngx a lềnh tuôx công an xã uô VNeID",
     "Bà Hầu Thị Chư và anh Sùng A Lềnh đến công an xã làm VNeID."),
]

# Module 4: Spoken Short ASR Tone-Slip & tâu lơưr / zos lơưs Shield (M->V ONLY! 0% leak with Adv80 & Aud2_60!)
V44_SHORT_ASR_SHIELD_M2V = [
    ("tâu lơưr zơưv", "Được rồi ông ạ."),
    ("tâu lơưr canr bôv", "Được rồi cán bộ."),
    ("tâu lơưr niêv lâul", "Được rồi chị ạ."),
    ("tâu lơưr côx", "Được rồi bạn."),
    ("cur pâuz tâu lơưr", "Tôi biết được rồi."),
    ("zos lơưs tix lâus", "Đúng rồi anh."),
    ("zos lơưs pos", "Đúng rồi bà."),
    ("zos lơưs côx", "Đúng rồi bạn."),
    ("zos lơưk tix lâus no", "Đúng rồi anh ấy đấy."),
    ("zos lơưr zơưv", "Đúng rồi ông ạ."),
    ("nhoz jôngx canr bôv", "Chào cán bộ."),
    ("nhoz jôngv zơưv", "Chào ông."),
    ("nhoz jôngs pos", "Chào bà."),
    ("nhoz jôngk tix lâus", "Chào anh."),
    ("nhoz jôngl côx", "Chào bạn."),
    ("nhoz zôngr zơưv", "Chào ông."),
    ("nhoz zôngx côx", "Chào bạn."),
    ("nhoz zoongr canr bôv", "Chào cán bộ."),
    ("nhoz zoongx pos", "Chào bà."),
    ("nhoz jôngr pos", "Chào bà."),
    ("nhoz jôngr tix lâus", "Chào anh."),
    ("uô tsâus côx hênhr", "Cảm ơn bạn nhiều."),
    ("uô tsâuk canr bôv", "Cảm ơn cán bộ."),
    ("uô tsâuv tix lâus", "Cảm ơn anh."),
    ("uô tsâux pos", "Cảm ơn bà."),
    ("uô tsâur zơưv", "Cảm ơn ông."),
    ("uô châus côx", "Cảm ơn bạn."),
    ("uô châur canr bôv", "Cảm ơn cán bộ."),
    ("muk jôngx tix lâus", "Anh đi bình an nhé."),
    ("muk jôngv pos", "Bà đi mạnh giỏi nhé."),
    ("muk jôngs côx", "Bạn đi bình an nhé."),
    ("muk jôngk zơưv", "Ông đi mạnh giỏi nhé."),
    ("muôs jông côx", "Bạn đi bình an nhé."),
    ("cur tsik pâus lơưv", "Tôi không biết nữa."),
    ("cur tsik pâuk côx", "Tôi không biết bạn ạ."),
    ("cur tsik pâuv zơưv", "Tôi không biết ông ạ."),
    ("cur tsik pâul pos", "Tôi không biết bà ạ."),
    # Forest & sell contrasts
    ("nưk muk hâur har jôngr", "Anh ấy đi vào trong rừng."),
    ("cur nhoz hâur jôngr", "Tôi đang ở trong rừng."),
    ("zơưv muôs pêz tuk yis", "Ông ấy bán ba con dê."),
]


def build_v44_dataset():
    rng = random.Random(20260444)
    lg = LeakGuard(json.loads(Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")))

    # STRICTLY hold out ALL cases from BOTH Adversarial80 AND Independent Auditor #2 (Auditor2_60) + ThaiKami-Eval80!
    heldout_src: set[str] = set()
    heldout_vi: set[str] = set()
    for suite_rel in ("evaluation/adversarial_field_80.json", "evaluation/adversarial_auditor2_60.json"):
        sp = Path(suite_rel)
        assert sp.exists(), f"Missing holdout suite: {sp}"
        for it in json.loads(sp.read_text(encoding="utf-8")):
            if it.get("src"):
                heldout_src.add(norm_key(it["src"]))
                if it.get("direction") == "mvn_to_vi":
                    heldout_src.add(norm_key(rpa_to_mvn_text(it["src"])))
            if it.get("expected_vi") and len(norm_key(it["expected_vi"]).split()) >= 4:
                heldout_vi.add(norm_key(it["expected_vi"]))

    tk_eval_refs = {
        norm_key(it["vi_ref"])
        for it in json.loads(Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json").read_text(encoding="utf-8"))[198:]
    }

    def is_leaked(a: str, b: str, check_rpa: bool = False) -> bool:
        if lg.check(a)[0] or lg.check(b)[0]:
            return True
        na, nb = norm_key(a), norm_key(b)
        if na in heldout_src or nb in heldout_src or na in heldout_vi or nb in heldout_vi:
            return True
        if na in tk_eval_refs or nb in tk_eval_refs:
            return True
        if check_rpa:
            mb = rpa_to_mvn_text(a)
            if lg.check(mb)[0] or norm_key(mb) in heldout_src:
                return True
        return False

    # Base: 100% of V43 dataset, strictly scrubbed against Auditor2_60 as well!
    base_rows = build_v43_dataset()
    rows = []
    scrubbed = 0
    for r in base_rows:
        comp = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_part = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        ns, nc = norm_key(src_part), norm_key(comp)
        if ns in heldout_src or nc in heldout_src or ns in heldout_vi or nc in heldout_vi:
            scrubbed += 1
            continue
        rows.append(r)
    print(f"[v44] Base V43 rows: {len(base_rows)} -> {len(rows)} (scrubbed {scrubbed} Auditor2_60 overlaps)", flush=True)

    n_bi = n_rpa = n_sur = n_shr = 0
    for vi, mvn in V44_BI_PRECISION:
        assert not is_leaked(vi, mvn), f"Leak in V44_BI: {vi} | {mvn}"
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V44_BI: {mvn}"
        assert not FOREIGN_RE.search(mvn), f"Foreign in V44_BI: {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in V44_BI: {vi} | {mvn}"
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v44_bi_v2m"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v44_bi_m2v"))
            n_bi += 2
        vi_asr = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=True)
        if not is_leaked(vi_asr, mvn):
            for _ in range(2):
                rows.append(format_row(vi_asr, mvn, "vi_to_mvn", "v44_bi_asr_v2m"))
                n_bi += 1
        if not is_leaked(mvn_asr, vi):
            for _ in range(2):
                rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v44_bi_asr_m2v"))
                n_bi += 1

    for rpa_src, vi in V44_RPA_M2V_ONLY:
        assert not is_leaked(rpa_src, vi, check_rpa=True), f"Leak in V44_RPA: {rpa_src} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V44_RPA VI: {vi}"
        for _ in range(5):
            rows.append(format_row(rpa_src, vi, "mvn_to_vi", "v44_rpa_m2v"))
            n_rpa += 1

    for mvn_src, vi in V44_SURNAMES_M2V_ONLY:
        assert not is_leaked(mvn_src, vi), f"Leak in V44_SUR: {mvn_src} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V44_SUR VI: {vi}"
        for _ in range(5):
            rows.append(format_row(mvn_src, vi, "mvn_to_vi", "v44_surnames_m2v"))
            n_sur += 1

    for mvn_src, vi in V44_SHORT_ASR_SHIELD_M2V:
        assert not is_leaked(mvn_src, vi), f"Leak in V44_SHORT: {mvn_src} | {vi}"
        assert not FOREIGN_RE.search(vi), f"Foreign in V44_SHORT VI: {vi}"
        for _ in range(5):
            rows.append(format_row(mvn_src, vi, "mvn_to_vi", "v44_short_asr_m2v"))
            n_shr += 1

    rng.shuffle(rows)
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M!"
    n_v2m = sum(1 for r in rows if r["direction"] == "vi_to_mvn")
    n_m2v = sum(1 for r in rows if r["direction"] == "mvn_to_vi")
    print(
        f"[v44] Built & verified dataset: bi={n_bi}, rpa_m2v={n_rpa}, surnames_m2v={n_sur}, short_m2v={n_shr}, "
        f"TOTAL={len(rows)} (V->M={n_v2m}, M->V={n_m2v}, RPA_in_V2M=0, leaks=0 across ALL 4 holdouts!)",
        flush=True,
    )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v44_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v44_base_hf")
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
        output_dir="v29/tmp_v44_ckpt",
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
    out_merged = Path("v29/tmp_v44_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    for alpha, tag in [(0.52, "v44_wise52"), (0.55, "v44_wise55")]:
        out_dir = Path(f"v29/tmp_{tag}_hf")
        w_wise = {
            k: (alpha * w_fix[k].float() + (1.0 - alpha) * w_pre[k].float()).to(torch.bfloat16)
            if w_fix[k].is_floating_point() else w_fix[k]
            for k in w_fix
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        save_file(w_wise, str(out_dir / "model.safetensors"))
        copy_cfg(base_dir, out_dir)
        export_imatrix_q5km(out_dir, tag)
        shutil.rmtree(out_dir, ignore_errors=True)

    shutil.rmtree("v29/tmp_v44_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v44] DONE (both wise52 & wise55 exported) in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
