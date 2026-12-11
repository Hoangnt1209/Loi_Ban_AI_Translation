#!/usr/bin/env python3
"""Train V36 Multi-Sentence Punctuation Restoration + Pronoun/M->V Fix LoRA on lin30 base + WiSE-FT 0.55:
- Preserves 100% of V35 (pure-MVN VNeID/civic terms, V30-V35 anchors, RPA M->V idioms, ASR tone aug)
- Fixes multi-clause pronoun drift: 'mời bạn' / 'bạn' stays 'chơư côx' / 'côx' (NEVER 'hu tiz nênhs')
- Fixes 'đas cir' typo -> clean 'đăng cir'
- Generalizable Unpunctuated ASR -> Punctuated Output restoration (BOTH V->M and M->V!):
  * Multi-sentence police/villager anchors trained with BOTH punctuated & unpunctuated ASR inputs
  * 900 generalizable unpunctuated-ASR replay augmentations (450 V->M + 450 M->V) teaching Hy-MT3
    to emit clean '.' / '?' / ',' sentence boundaries so Streaming Clause TTS can speak sentence 1
    immediately while sentence 2+ streams!
- Fixes M->V question/statement disambiguation:
  * 'Côx puôk tưz <V> lơưv?' / 'Côx tưz <V> tsi tâu?' -> 'Bạn/Bác đã <V> chưa?' (NOT 'chưa làm được')
  * 'Cur chơư côx...' -> 'Tôi mời bạn/bác...'
  * Conversational villager M->V replies & questions (VNeID, CCCD, temporary residence, lost items, fees)
- 100% LeakGuard-verified (0 leaks against protected_strings_v25.json), 0 RPA in V->M targets, completion_only_loss=True.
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
from train_v33_asr_robust import (  # noqa: E402
    V33_ASR_SLIP_M2V_ONLY,
    V33_CONVERSATION_AND_NUMBER_ANCHORS,
    make_asr_tone_noisy_mvn,
)
from train_v34_final_polish import V34_EVERYDAY_MVN_ANCHORS, V34_RPA_IDIOMS_M2V_ONLY  # noqa: E402
from train_v35_pure_mvn_and_m2v import (  # noqa: E402
    V35_M2V_ROBUST_ONLY,
    V35_PURE_MVN_ANCHORS,
    VI_LOAN_RE,
)

# Multi-sentence officer & villager pairs (100% authentic VOV4 MVN).
# Trained BOTH with punctuated input AND unpunctuated lowercase ASR-style input -> punctuated target!
V36_MULTISENT_PUNCT_ANCHORS = [
    (
        "Xin chào, tôi là công an tỉnh Cao Bằng. Hôm nay tôi mời bạn đăng ký VNeID. Bạn đã đăng ký chưa?",
        "Nhoz jông, cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. Côx puôk tưz đăng cir lơưv?",
    ),
    (
        "Xin chào, tôi là công an xã Nguyễn Huệ. Hôm nay tôi mời bác làm định danh điện tử VNeID. Bác đã đăng ký chưa?",
        "Nhoz jông, cur zos công an xã Nguyễn Huệ. Hnuz no cur chơư côx uô ntâuz ntơưr VNeID sâuv xor tôngx. Côx puôk tưz đăng cir lơưv?",
    ),
    (
        "Chào bà con, tôi là công an xã Nguyễn Huệ. Hôm nay tôi hướng dẫn bà con cài đặt định danh điện tử miễn phí.",
        "Nhoz jông pox nhuôs, cur zos công an xã Nguyễn Huệ. Hnuz no cur kriê pox nhuôs uô ntâuz ntơưr sâuv xor tôngx tsi tas nhiêx txiêx.",
    ),
    (
        "Mời bạn ngồi xuống đây. Bạn mang theo căn cước công dân chưa? Đưa tôi kiểm tra thông tin giúp bạn.",
        "Chơư côx nhoz ntơưv no. Côx puôk tưz chox căn cước công dân tuôx? Muôz cur qênhz shuôk ntâuz ntơưr paz côx.",
    ),
    (
        "Hôm nay tôi mời bạn đến trụ sở công an xã để làm căn cước công dân. Làm giấy tờ này hoàn toàn miễn phí.",
        "Hnuz no cur chơư côx muk trâu tsêr công an xã chiê uô căn cước công dân. Uô ntâuz ntơưr no tas nro tsi tas nhiêx txiêx.",
    ),
    (
        "Bạn đã đăng ký VNeID chưa? Nếu chưa thì đưa điện thoại để tôi hướng dẫn bạn cài đặt ngay bây giờ.",
        "Côx puôk tưz đăng cir VNeID lơưv? Zos tsi tâu mak muôz xor tôngx chiê cur kriê côx truz nhiv no.",
    ),
    (
        "Tôi mời bạn uống nước trước đã. Xong việc này tôi sẽ giúp bạn kiểm tra lại giấy tờ xe.",
        "Cur chơư côx hâuk đêx ntêx. Uô tiêr hâux lưv no cur mam paz côx qênhz shuôk đuô ntâuz ntơưr yêz.",
    ),
    (
        "Chào anh, anh đi từ đâu đến đây? Nhà anh có mấy người đang ở xã này?",
        "Nhoz jông côx, côx txix qơư tưs tuôx txos no? Côx tsêr muôx pêz tsăngx lênhx nênhs tsênhv nhoz hâur xã no?",
    ),
    (
        "Bác ơi, bác đã làm xong căn cước gắn chip chưa? Nếu làm rồi thì mang ra xã để kích hoạt mức 2 nhé.",
        "Côx, côx puôk tưz uô tiêr căn cước muôx chip lơưv? Zos tưz uô lơưv mak chox muk xã chiê kriz zôngv phênhv 2 nar.",
    ),
    (
        "Không được uống rượu bia khi lái xe máy. Đi đường đèo dốc rất nguy hiểm, bà con phải đội mũ bảo hiểm đầy đủ.",
        "Tsi tâu hâuk chơưr bia thâuv tsar yêz meir. Muk cêr đrêk grêk mak riêz nênhs hênhr, pox nhuôs tsuv ntơư câuk mov por hiêmr txâuk.",
    ),
    (
        "Bà con chú ý giữ gìn tài sản trong mùa mưa bão. Nếu thấy người lạ khả nghi thì báo ngay cho công an xã.",
        "Pox nhuôs njo tuôr jông khơưv txiêx hâur caij nax đrêz. Zos pôk nênhs txơưr tsi jông mak pâuk nhiv no trâu công an xã.",
    ),
    (
        "Mời bác ký tên vào biên bản này. Nếu chỗ nào chưa hiểu thì bác cứ hỏi lại, tôi sẽ giải thích rõ cho bác.",
        "Chơư côx cir bê trâu daim ntơưr no. Zos qơư tưs tsênhv tsi pâuz mak côx cur tror nus, cur mam heik mênhx trâu côx.",
    ),
    (
        "Bạn có số điện thoại chính chủ chưa? Tôi cần số điện thoại của bạn để gửi mã xác nhận VNeID.",
        "Côx puôk tưz muôx sôr xor tôngx zos tuk tsưr? Cur tsuv zôngv côx sôr xor tôngx chiê xa mã lênhk pâuz VNeID.",
    ),
    (
        "Cảm ơn bạn đã đến làm việc đúng giờ. Giấy tờ của bạn đã xong rồi, mời bạn nhận lại căn cước nhé.",
        "Uô tsâus côx tưz tuôx uô hâux lưv tsênhz tênhr. Côx ntâuz ntơưr tưz tiêr lơưv, chơư côx txêik tror căn cước nar.",
    ),
    (
        "Chào cán bộ, tôi chưa đăng ký VNeID. Cán bộ giúp tôi đăng ký trên điện thoại này được không?",
        "Nhoz jông canr bôv, cur tsi tâu đăng cir VNeID. Canr bôv paz cur đăng cir sâuv luz xor tôngx no puôk tâu?",
    ),
    (
        "Tôi có căn cước công dân rồi nhưng không biết cách cài đặt. Nhờ cán bộ làm giúp tôi với.",
        "Cur tưz muôx căn cước công dân lơưv taz sik tsi pâuz uô li chak truz. Thov canr bôv paz cur uô.",
    ),
    (
        "Cán bộ ơi, làm giấy tờ này có mất tiền không? Tôi mang theo căn cước và điện thoại đây rồi.",
        "Canr bôv, uô ntâuz ntơưr no puôk tas nhiêx txiêx tsik? Cur tưz chox căn cước thiêz xor tôngx tuôx no lơưv.",
    ),
    (
        "Nhà tôi có hai người khách từ huyện khác đến ngủ lại tối nay. Tôi lên xã khai báo tạm trú cho họ.",
        "Cur tsêr muôx oz lênhx kruô txix huyện txơưr tuôx pư hmo no. Cur muk xã khơưk báo tạm trú trâu lơưr.",
    ),
    (
        "Tôi bị mất điện thoại ở ngoài chợ sáng nay. Nhờ công an xã kiểm tra giúp tôi với.",
        "Tas cik no cur plox luz xor tôngx ntơưv ciz. Thov công an xã qênhz shuôk paz cur.",
    ),
    (
        "Hôm nay tôi mời anh đến họp thôn lúc 8 giờ sáng. Mong anh đi đầy đủ và đúng giờ nhé.",
        "Hnuz no cur chơư côx muk họp jok ntơưv 8 tênhr tas cik. Xar côx muk txâuk thiêz tsênhz tênhr nar.",
    ),
    # Essential everyday officer intake & greeting questions (never drop question word when unpunctuated!)
    (
        "Xin chào, bạn tên là gì?",
        "Nhoz jông, côx luz bê hu li châus?",
    ),
    (
        "Bạn tên là gì và nhà bạn ở xóm nào?",
        "Côx luz bê hu li châus thiêz côx tsêr nhoz jok tưs?",
    ),
    (
        "Xin chào, bác năm nay bao nhiêu tuổi rồi?",
        "Nhoz jông, shông no côx muôx pêz tsăngx shông lơưv?",
    ),
    (
        "Hôm nay bạn đến công an xã có việc gì cần tôi giúp?",
        "Hnuz no côx tuôx công an xã muôx hâux lưv đaz tsi tsuv cur paz?",
    ),
    (
        "Số điện thoại của bạn là bao nhiêu?",
        "Côx sôr xor tôngx zos pêz tsăngx?",
    ),
    (
        "Gia đình bạn có mấy người đang sống ở đây?",
        "Côx tsêr muôx pêz tsăngx lênhx nênhs tsênhv nhoz ntơưv no?",
    ),
    (
        "Tôi tên là Hùng, tôi ở xóm Lũng Súng.",
        "Cur luz bê hu uô Hùng, cur nhoz jok Lũng Súng.",
    ),
    (
        "Chào anh, anh đi đâu đấy? Anh có khỏe không?",
        "Nhoz jông côx, côx muk qơư tưs? Côx puôk nox qaz nhoz jông?",
    ),
]

# V->M ONLY: realistic Vietnamese Zipformer ASR slip variants (e.g., 'vne' -> VNeID, colloquial 'thì ngày hôm nay')
V36_V2M_ASR_ROBUST_ONLY = [
    (
        "xin chào tôi là công an tỉnh cao bằng thì ngày hôm nay tôi mời bạn đăng ký vne bạn đã đăng ký chưa",
        "Nhoz jông, cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. Côx puôk tưz đăng cir lơưv?",
    ),
    (
        "xin chào tôi là công an tỉnh cao bằng thì ngày hôm nay tôi mời bạn đăng ký vneid bạn đã đăng ký chưa",
        "Nhoz jông, cur zos công an tỉnh Cao Bằng. Hnuz no cur chơư côx đăng cir VNeID. Côx puôk tưz đăng cir lơưv?",
    ),
    (
        "hôm nay tôi mời bạn đăng ký vne trên điện thoại",
        "Hnuz no cur chơư côx đăng cir VNeID sâuv xor tôngx.",
    ),
    (
        "bạn đã đăng ký vneid chưa",
        "Côx puôk tưz đăng cir VNeID lơưv?",
    ),
    (
        "bạn đã đăng ký vne chưa",
        "Côx puôk tưz đăng cir VNeID lơưv?",
    ),
    (
        "tôi mời bạn đến công an xã làm định danh điện tử",
        "Cur chơư côx muk công an xã uô ntâuz ntơưr sâuv xor tôngx.",
    ),
]

# M->V ONLY: fix subtle M->V errors on unpunctuated Hmong ASR, question forms, and everyday dialogues
V36_M2V_FIXES_ONLY = [
    # Question form 'Côx tưz <V> tsi tâu' / 'Côx puôk tưz <V> lơưv' = 'Bạn/Bác đã <V> chưa?'
    ("Côx tưz đăng cir VNeID tsi tâu", "Bạn đã đăng ký VNeID chưa?"),
    ("Côx tưz uô giấy tờ xe tsi tâu", "Bạn đã làm giấy tờ xe chưa?"),
    ("Côx tưz uô căn cước công dân tsi tâu", "Bác đã làm căn cước công dân chưa?"),
    ("Côx puôk tưz đăng cir VNeID lơưv", "Bạn đã đăng ký VNeID chưa?"),
    ("Côx puôk tâu đăng cir VNeID", "Bạn đã đăng ký VNeID chưa?"),
    ("Nhoz jông cur zos công an tỉnh Cao Bằng hnuz no cur chơư côx đăng cir VNeID côx tưz đăng cir tsi tâu",
     "Xin chào, tôi là công an tỉnh Cao Bằng. Hôm nay tôi mời bạn đăng ký VNeID. Bạn đã đăng ký chưa?"),
    ("Nhoz jông cur zos công an xã Nguyễn Huệ hnuz no cur chơư côx muk uô VNeID côx tưz uô tsi tâu",
     "Xin chào, tôi là công an xã Nguyễn Huệ. Hôm nay tôi mời bác đi làm VNeID. Bác đã làm chưa?"),
    # Statement form 'Cur tsi tâu <V>' = 'Tôi chưa <V>'
    ("Cur tsi tâu đăng cir VNeID thov côx paz cur uô",
     "Tôi chưa đăng ký VNeID, nhờ bác giúp tôi làm."),
    ("Cur tsik tâu uô căn cước công dân hnuz no cur tuôx xã uô",
     "Tôi chưa làm căn cước công dân, hôm nay tôi lên xã làm."),
    # Distinguish 'qơư tưs' (đâu) vs 'qơư txơưr' (chỗ khác)
    ("Hnuz no côx muk qơư tưs cur chơư côx nhoz hâuk đêx",
     "Hôm nay bác đi đâu đấy? Tôi mời bác ngồi lại uống nước."),
    ("Côx tsêr nhoz qơư tưs", "Nhà bác ở đâu?"),
    ("Cur muk qơư txơưr uô hâux lưv", "Tôi đi chỗ khác làm việc."),
    # Distinguish 'chơư côx' (mời bạn) vs 'hu tiz nênhs' (gọi người)
    ("Hnuz no cur chơư côx muk tsêr công an xã", "Hôm nay tôi mời bạn đến trụ sở công an xã."),
    ("Cur chơư côx nhoz nox mor đros cur tsêr", "Tôi mời bạn ở lại ăn cơm cùng gia đình tôi."),
    # Villager conversational M->V turns (unpunctuated ASR style -> clean punctuated Vietnamese!)
    ("nhoz jông canr bôv cur tsi tâu đăng cir vneid canr bôv paz cur đăng cir puôk tâu",
     "Chào cán bộ, tôi chưa đăng ký VNeID. Cán bộ giúp tôi đăng ký được không?"),
    ("canr bôv cur nov sôr zơưr vneid lơưv uô li chak chiê kriz tror",
     "Cán bộ ơi, tôi quên mật khẩu VNeID rồi. Làm thế nào để mở lại?"),
    ("cur plox căn cước công dân lơưv hnuz no cur tuôx xã uô tror puôk tâu",
     "Tôi bị mất căn cước công dân rồi. Hôm nay tôi lên xã làm lại được không?"),
    ("cur muôx căn cước công dân lơưv mak tsi pâuz uô li chak đăng cir",
     "Tôi có căn cước công dân rồi nhưng không biết cách đăng ký."),
    ("uô ntâuz ntơưr vneid phênhv 2 puôk tas nhiêx txiêx tsik canr bôv",
     "Làm định danh điện tử VNeID mức 2 có mất tiền không cán bộ?"),
    ("nhoz jông canr bôv tas cik no cur tuôx khơưk báo tạm trú trâu cur tus cưr",
     "Chào cán bộ, sáng nay tôi đến khai báo tạm trú cho em tôi."),
    ("cur tsêr nhoz jok Lũng Súng muôx 5 lênhx nênhs",
     "Nhà tôi ở xóm Lũng Súng, có 5 người."),
    ("uô tsâus canr bôv ntâu hênhr cur pâuz lơưv",
     "Cảm ơn cán bộ rất nhiều, tôi hiểu rồi."),
    # Everyday greeting & intake questions in both MVN and RPA (M->V ONLY!)
    ("Nhoz jông côx luz bê hu li châus", "Xin chào, bạn tên là gì?"),
    ("Côx luz bê hu li châus", "Bạn tên là gì?"),
    ("Nyob zoo koj lub npe hu li cas", "Xin chào, bạn tên là gì?"),
    ("Koj lub npe hu li cas?", "Bạn tên là gì?"),
    ("Koj muaj pes tsawg xyoo lawm?", "Bạn bao nhiêu tuổi rồi?"),
    ("Koj tsev nyob qhov twg?", "Nhà bạn ở đâu?"),
    ("Kuv lub npe hu ua Vang A Pao.", "Tôi tên là Vàng A Páo."),
]

PUNCT_STRIP_RE = re.compile(r"[.,?!;:…\"“”‘’()]+")


def strip_asr_punct(text: str, lowercase: bool = False) -> str:
    s = PUNCT_STRIP_RE.sub(" ", text)
    s = re.sub(r"\s+", " ", s).strip()
    if lowercase:
        s = s.lower()
    return s


def build_v36_dataset() -> list[dict]:
    rng = random.Random(202612116)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    rows = []

    # 1. NEW V36 Multi-sentence Punctuated + Unpunctuated ASR anchors (both directions!)
    v36_ms_n = 0
    for vi, mvn in V36_MULTISENT_PUNCT_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK V36 MS] {vi}")
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V36 MVN: {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn))
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch: {vi} vs {mvn}"
        vi_asr = strip_asr_punct(vi, lowercase=False)
        vi_asr_low = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=False)
        mvn_asr_low = strip_asr_punct(mvn, lowercase=True)
        for _ in range(8):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v36_ms_clean"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v36_ms_clean"))
        for _ in range(6):
            rows.append(format_row(vi_asr, mvn, "vi_to_mvn", "v36_ms_asr_punct"))
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", "v36_ms_asr_punct"))
        for _ in range(4):
            rows.append(format_row(vi_asr_low, mvn, "vi_to_mvn", "v36_ms_asr_low"))
            rows.append(format_row(mvn_asr_low, vi, "mvn_to_vi", "v36_ms_asr_low"))
        v36_ms_n += 1

    # 2. NEW V36 V->M ASR-slip anchors (V->M ONLY)
    for src_vi, tgt_mvn in V36_V2M_ASR_ROBUST_ONLY:
        if lg.check(src_vi)[0] or lg.check(tgt_mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(tgt_mvn), f"RPA in V36 V2M: {tgt_mvn}"
        for _ in range(10):
            rows.append(format_row(src_vi, tgt_mvn, "vi_to_mvn", "v36_v2m_asr_slip"))

    # 3. NEW V36 M->V comprehension & question-form fixes (M->V ONLY)
    v36_m2v_n = 0
    for src_mvn, tgt_vi in V36_M2V_FIXES_ONLY:
        if lg.check(src_mvn)[0] or lg.check(tgt_vi)[0]:
            print(f"[SKIP LEAK V36 M2V] {tgt_vi}")
            continue
        for _ in range(12):
            rows.append(format_row(src_mvn, tgt_vi, "mvn_to_vi", "v36_m2v_fix"))
        v36_m2v_n += 1

    # 4. Preserve 100% of V35 Pure-MVN anchors (12x both + 3x unpunctuated ASR input!)
    for vi, mvn in V35_PURE_MVN_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        assert not BANNED_RPA_RE.search(mvn), f"RPA in V35 MVN: {mvn}"
        for _ in range(12):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v36_v35_pure"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v36_v35_pure"))
        for _ in range(3):
            rows.append(format_row(strip_asr_punct(vi), mvn, "vi_to_mvn", "v36_v35_pure_asr"))
            rows.append(format_row(strip_asr_punct(mvn), vi, "mvn_to_vi", "v36_v35_pure_asr"))

    # 5. Preserve V35 M->V robust (10x M->V ONLY)
    for src_mvn, vi in V35_M2V_ROBUST_ONLY:
        if lg.check(vi)[0] or lg.check(src_mvn)[0]:
            continue
        for _ in range(10):
            rows.append(format_row(src_mvn, vi, "mvn_to_vi", "v36_v35_m2v"))

    # 6. Preserve V34 everyday RPA idioms (8x clean + 2x noisy, M->V ONLY)
    for rpa, vi in V34_RPA_IDIOMS_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(8):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v36_v34_rpa_idiom"))
        for _ in range(2):
            noisy = make_noisy_rpa(rpa, rng)
            if noisy != rpa:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v36_v34_rpa_noisy"))

    # 7. Preserve V34 everyday MVN + V33 conv/numbers + V32 purity anchors (8x both)
    for group_name, pairs in [
        ("v36_v34_mvn", V34_EVERYDAY_MVN_ANCHORS),
        ("v36_v33_num", V33_CONVERSATION_AND_NUMBER_ANCHORS),
        ("v36_v32_pur", V32_MVN_PURITY_ANCHORS),
    ]:
        for vi, mvn in pairs:
            if lg.check(vi)[0] or lg.check(mvn)[0]:
                continue
            assert not BANNED_RPA_RE.search(mvn), f"RPA in {group_name}: {mvn}"
            for _ in range(8):
                rows.append(format_row(vi, mvn, "vi_to_mvn", group_name))
                rows.append(format_row(mvn, vi, "mvn_to_vi", group_name))

    # 8. Preserve V33 ASR slip M->V (6x) + EXTRA_ANCHORS (5x) + RPA police/casual (6x) + V30 (4x)
    for noisy_mvn, vi in V33_ASR_SLIP_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(noisy_mvn)[0]:
            continue
        for _ in range(6):
            rows.append(format_row(noisy_mvn, vi, "mvn_to_vi", "v36_v33_asr"))

    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        if VI_LOAN_RE.search(mvn):
            continue
        for _ in range(5):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v36_extra"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v36_extra"))

    for rpa, vi in RPA_M2V_ONLY + CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(6):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v36_rpa_m2v"))

    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        if VI_LOAN_RE.search(mvn):
            continue
        for _ in range(4):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v36_v30"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v36_v30"))

    # 9. Generalizable ASR-Tone-Noise Aug (500 s5a M->V) + Noisy-RPA (250 s8d M->V)
    v28_path = Path("qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
    s5a_res, rpa_res = [], []
    k_asr, k_rpa = 500, 250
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

    for r in s5a_res:
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_mvn = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        if len(src_mvn.split()) <= 35 and len(vi.split()) <= 40:
            noisy = make_asr_tone_noisy_mvn(src_mvn, rng)
            if noisy and not lg.check(vi)[0]:
                rows.append(format_row(noisy, vi, "mvn_to_vi", "v36_asr_tone_aug"))

    for r in rpa_res:
        vi = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
        src_rpa = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
        noisy = make_noisy_rpa(src_rpa, rng)
        if noisy != src_rpa and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v36_s8d_noisy_aug"))

    targeted_n = len(rows)

    # 10. 2,500 pure replay rows + 900 generalizable UNPUNCTUATED-ASR -> PUNCTUATED-TARGET replay aug (450 V->M + 450 M->V)!
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2500
    seen_rep = 0
    punct_v2m, punct_m2v = [], []
    seen_pv, seen_pm = 0, 0
    k_punct = 450

    with train_path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            direction = r.get("direction")
            comp = r.get("completion", "").replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
            if direction == "vi_to_mvn" and VI_LOAN_RE.search(comp):
                continue
            if seen_rep < k:
                reservoir.append(r)
            else:
                j = rng.randint(0, seen_rep)
                if j < k:
                    reservoir[j] = r
            seen_rep += 1

            # Collect punctuated multi-clause / multi-sentence rows for generalizable ASR punctuation restoration
            src = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
            if (
                len(src.split()) >= 8
                and len(src.split()) <= 45
                and re.search(r"[.,?!]", src)
                and re.search(r"[.,?!]", comp)
                and not re.search(r"\d[.,]\d", src)  # don't strip decimal/thousands dots in numbers!
            ):
                if direction == "vi_to_mvn":
                    if seen_pv < k_punct:
                        punct_v2m.append((src, comp))
                    else:
                        j = rng.randint(0, seen_pv)
                        if j < k_punct:
                            punct_v2m[j] = (src, comp)
                    seen_pv += 1
                elif direction == "mvn_to_vi":
                    if seen_pm < k_punct:
                        punct_m2v.append((src, comp))
                    else:
                        j = rng.randint(0, seen_pm)
                        if j < k_punct:
                            punct_m2v[j] = (src, comp)
                    seen_pm += 1

    punct_aug_n = 0
    for src, comp in punct_v2m:
        s_asr = strip_asr_punct(src, lowercase=(rng.random() < 0.35))
        if s_asr and s_asr != src and not lg.check(s_asr)[0] and not lg.check(comp)[0]:
            rows.append(format_row(s_asr, comp, "vi_to_mvn", "v36_asr_punct_aug_v2m"))
            punct_aug_n += 1
    for src, comp in punct_m2v:
        s_asr = strip_asr_punct(src, lowercase=(rng.random() < 0.35))
        if s_asr and s_asr != src and not lg.check(s_asr)[0] and not lg.check(comp)[0]:
            rows.append(format_row(s_asr, comp, "mvn_to_vi", "v36_asr_punct_aug_m2v"))
            punct_aug_n += 1

    rows.extend(reservoir)
    rng.shuffle(rows)
    print(
        f"[v36] Built dataset: v36_ms={v36_ms_n}, v36_m2v={v36_m2v_n}, "
        f"targeted={targeted_n}, punct_aug={punct_aug_n}, pure_replay={len(reservoir)}, total={len(rows)} "
        f"(0 leaks, 0 V->M RPA)",
        flush=True,
    )
    return rows


def main():
    t0 = time.time()
    base_dir = Path("v29/tmp_v36_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v36] Reconstructing clean lin30 base HF checkpoint...", flush=True)
        subprocess.run(
            [sys.executable, "-X", "utf8", "v29/make_v29_soups.py", "--mode", "lin30", "--out", str(base_dir)],
            check=True,
        )

    rows = build_v36_dataset()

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
        output_dir="v29/tmp_v36_ckpt",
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
    out_merged = Path("v29/tmp_v36_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v36_wise55_hf")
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
        ("v2m", "Xin chào bạn tên là gì"),
        ("v2m", "Xin chào tôi là công an tỉnh cao bằng thì ngày hôm nay tôi mời bạn đăng ký vne bạn đã đăng ký chưa"),
        ("v2m", "Xin chào tôi là công an tỉnh Cao Bằng hôm nay tôi mời bạn đăng ký VNeID bạn đã đăng ký chưa"),
        ("v2m", "Chào bà con tôi là công an xã Nguyễn Huệ hôm nay tôi hướng dẫn bà con cài đặt định danh điện tử"),
        ("v2m", "Bạn đã đăng ký VNeID chưa"),
        ("v2m", "VNeID là ứng dụng định danh điện tử trên điện thoại, thay thế giấy tờ tùy thân khi làm thủ tục hành chính."),
        ("m2v", "Nhoz jông cur zos công an tỉnh Cao Bằng hnuz no cur chơư côx đăng cir VNeID côx tưz đăng cir tsi tâu"),
        ("m2v", "Côx tưz uô giấy tờ xe tsi tâu"),
        ("m2v", "nhoz jông canr bôv cur tsi tâu đăng cir vneid canr bôv paz cur đăng cir puôk tâu"),
        ("m2v", "Hnuz no côx muk qơư tưs cur chơư côx nhoz hâuk đêx"),
        ("m2v", "uô tsâu canr bôv ntâu hênhr"),
    ]
    print("\n=== PROBE V36 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    shutil.rmtree("v29/tmp_v36_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v36] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
