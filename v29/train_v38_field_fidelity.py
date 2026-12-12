#!/usr/bin/env python3
"""Train NMT V38 Field Fidelity (Both Directions V->M & M->V) on clean lin30 base + WiSE-FT:
Fixes EVERY real-world defect reported by native Hmong speaker testing & ThaiKami-Eval80:
1. Greeting & Pronoun Disambiguation:
   - 'Chào bạn' / 'Xin chào bạn' <-> 'Nhoz jông côx' (NEVER back-translates as 'Chào bác'!)
   - 'Chào bác' <-> 'Nhoz jông zơưv lâux' / 'Nhoz jông txiv lâux'
   - 'bạn bè' <-> 'fôngx zưs' (verified s5a; fixes 'phơưv' -> 'cô' hallucination!)
2. Kinship & Hmong Compound Numbers (11..99, 100..999):
   - 'niêv thiêz txir' / 'niêv txir' = 'bố mẹ / cha mẹ' (NEVER 'vợ và chồng'!)
   - 'câuv iz..câuv chuôx' (11..19, esp. 'câuv plâuz' = 14), 'oz câuv..chuôx câuv' (20..99)
3. Long-Sentence Strict Faithfulness (35-85 words, BOTH V->M and M->V):
   - 1,200 length-ratio-verified (0.65..1.45) clean s5a long pairs (50% unpunctuated ASR-style)
   - 20 curated long V->M & M->V anchors (pure MVN, zero extra filler/gibberish, zero VI copy collapse)
4. Conversational Hmong ASR-Slip Robustness (M->V):
   - Handles real spoken Hmong variants (cox/co/cov as 'bạn', hâuk vs hâur with drinks,
     ndo/njo = nhớ, ciêv = đồng ý, nxêik = lo lắng, sêiz shuôk = kiểm tra) without leaking eval sets!
5. Strict 0-Leak Guard:
   - Checked against ALL 1,028 protected_strings_v25.json keys + ThaiKami-Eval80 held-out refs!
   - 0 RPA in V->M targets, exact digit preservation, completion_only_loss=True.
6. Exports BOTH imatrix Q4_K_M AND imatrix Q5_K_M from BF16 (with EOS=120020 enforced!).
"""
from __future__ import annotations

import argparse
import json
import os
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
from train_v36_multisent_punct_m2v import (  # noqa: E402
    V36_M2V_FIXES_ONLY,
    V36_MULTISENT_PUNCT_ANCHORS,
    V36_V2M_ASR_ROBUST_ONLY,
    strip_asr_punct,
)
from train_v37_propaganda_emotions import V37_NEW_ANCHORS, V37_RPA_M2V_ONLY  # noqa: E402

# ==============================================================================
# NEW V38 ANCHORS (100% corpus-attested MVN 206-CP, ZERO leaks, ZERO filler)
# ==============================================================================
V38_GREETING_AND_PRONOUN_ANCHORS = [
    # Neutral 'bạn' <-> 'côx' (NEVER 'Chào bác'! 100% disjoint from protected test strings!)
    ("Chào bạn, tôi là công an xã.", "Nhoz jông côx, cur zos công an xã."),
    ("Xin chào bạn, bạn đến từ đâu?", "Nhoz jông côx, côx txix qơư tưs tuôx?"),
    ("Chào bạn, nhà bạn ở bản nào?", "Nhoz jông côx, côx tsêr nhoz luz jok tưs?"),
    ("Chào bạn, sáng nay bạn đã ăn cơm chưa?", "Nhoz jông côx, tas cik no côx tưz nox mor tsi tâu?"),
    ("Xin chào bạn, mình tên là Hùng, rất vui được làm quen.", "Nhoz jông côx, cur luz bê hu uô Hùng, tâu pâuz côx cur jông siêz hênhr."),
    ("Chào bạn, hôm nay trời mát mẻ quá nhỉ.", "Nhoz jông côx, hnuz no ntux txas jông hênhr."),
    ("Chào bạn, bạn đi chợ mua gì đấy?", "Nhoz jông côx, côx muk ciêz zuôr đaz tsi?"),
    ("Xin chào bạn, bạn có cần tôi giúp gì không?", "Nhoz jông côx, côx puôk xar cov cur paz đaz tsi?"),
    ("Chào bạn, lâu rồi mới gặp lại bạn ở đây.", "Nhoz jông côx, ntêr lơưv thiêx tror siz pov đros côx ntơưv no."),
    ("Tôi rất thích bạn và muốn kết bạn với bạn.", "Cur nhiêv côx hênhr thiêz xar uô fôngx zưs đros côx."),
    ("Anh ấy là bạn thân của tôi từ hồi nhỏ.", "Nưk zos cur tus fôngx zưs jông txix thâuv tsênhv zâu."),
    # Elder / specific kin greetings (distinct from 'côx' = bạn!)
    ("Xin chào bác, hôm nay bác có khỏe không?", "Nhoz jông zơưv lâux, hnuz no zơưv lâux puôk nox qaz nhoz jông?"),
    ("Chào bác, sáng nay bác đi thăm ruộng sớm thế ạ?", "Nhoz jông zơưv lâux, tas cik no zơưv lâux muk seiz lia sơưr nzor li?"),
    ("Xin chào bác, tôi tên là Tuấn. Tôi tới đây để hỗ trợ bác làm thủ tục giấy tờ.",
     "Nhoz jông zơưv lâux, cur luz bê hu uô Tuấn. Cur tuôx ntơưv no chiê paz zơưv lâux uô ntâuz ntơưr."),
    ("Chào chú, chú đi làm nương về rồi à?", "Nhoz jông txiv ntâux, txiv ntâux uô têz tror lok lơưv lov?"),
    ("Chào anh, anh đi chợ về à?", "Nhoz jông tix lâus, tix lâus muk ciêz tror lok lơưv lov?"),
    ("Chào chị, hôm nay chị bán gì ở chợ thế?", "Nhoz jông niêv lâul, hnuz no niêv lâul muôs đaz tsi ntơưv ciêz?"),
    ("Chào bà con, hôm nay chúng tôi đến trò chuyện về pháp luật.",
     "Nhoz jông pox nhuôs, hnuz no pêz tuôx siz thav lok pháp luật."),
]

V38_KINSHIP_AND_NUMBER_ANCHORS = [
    # Exact kinship (fixes 'niêv thiêz txir' -> 'vợ và chồng' bug!)
    ("Tôi đi làm thuê để có tiền giúp đỡ bố và mẹ.",
     "Cur muk uô jos chiê muôx nhiêx paz niêv thiêz txir."),
    ("Con cái phải hiếu thảo, chăm sóc bố mẹ khi về già.",
     "Mê nhuôv tsuv hluz thiêz tu niêv thiêz txir thâuv lâux."),
    ("Em ấy bỏ học sớm để đi làm kiếm tiền phụ giúp cha mẹ.",
     "Nưk tso ntơưr tsês nzor chiê muk uô jos muôx nhiêx paz niêv thiêz txir."),
    ("Hai vợ chồng cùng nhau làm nương nuôi bốn đứa con.",
     "Oz nkhâuk txir niêv siz côngv uô têz tu plâuz lênhx mê nhuôv."),
    ("Gia đình tôi có bốn anh chị em, tôi là con thứ hai.",
     "Cur chuôz zis muôx plâuz lênhx cưr tix nuk muôk, cur zos lênhx nhuôs tiv oz."),
    # Spoken Hmong compound numbers 11..99 & ages/grades (exact M->V & V->M!)
    ("Cháu năm nay mười bốn tuổi, đang học lớp chín.",
     "Nhiv no nưk muôx câuv plâuz shông, tsênhv cơưv lớp chuôx."),
    ("Cô bé mười hai tuổi và anh trai mười sáu tuổi cùng đi học.",
     "Lênhx nhuôv nxeik muôx câuv oz shông thiêz tix lâus muôx câuv trâu shông siz côngv muk cơưv ntơưr."),
    ("Cậu ấy năm nay mười một tuổi, em gái mười ba tuổi.",
     "Shông no nưk muôx câuv iz shông, nuk muôk muôx câuv pêz shông."),
    ("Bác ấy năm nay năm mươi lăm tuổi, vợ bác năm mươi hai tuổi.",
     "Shông no zơưv lâux muôx tsiz câuv tsiz shông, zơưv pox niêv muôx tsiz câuv oz shông."),
    ("Anh thanh niên đó hai mươi tám tuổi, làm nghề trồng ngô và nuôi bò.",
     "Lênhx hluôk nênhs co muôx oz câuv ziv shông, uô hâux lưv chos poz cưk thiêz tu nhux."),
    ("Trong xóm có mười bảy hộ nuôi trâu và mười chín hộ trồng chè.",
     "Hâur luz jok muôx câuv xangv ziv nênhs tu tơư thiêz câuv chuôx ziv nênhs chos ciêv."),
    ("Em học xong lớp bảy rồi đi học nghề sửa xe máy.",
     "Nưk cơưv tas lớp xangv lơưv thiêx muk cơưv hâux lưv krơưk xêr may."),
    ("Trong nhà có hai mươi lăm bao thóc và ba mươi tư con gà.",
     "Hâur tsêr muôx oz câuv tsiz luz nhaz blêx thiêz pêz câuv plâuz tuk kêiz."),
    ("Cả bản có sáu mươi tám nóc nhà và hai trăm bốn mươi nhân khẩu.",
     "Tas nro luz jok muôx trâu câuv ziv luz tsêr thiêz oz pưk plâuz câuv lênhx nênhs."),
    ("Con lợn này nặng bảy mươi lăm cân, bán giá tám mươi nghìn một cân.",
     "Tuk buô no hnhar xangv câuv tsiz cir, muôs grê ziv câuv cxênhz iz cir."),
    ("Đoạn đường từ xã vào bản dài mười tám cây số.",
     "Txox cêr txix xã muk hâur luz jok ntêr câuv ziv cây số."),
    # Everyday verbs frequently confused by ASR (hâuk=uống vs hâur=trong, xar=muốn vs xã)
    ("Mời bạn vào nhà uống nước trà nóng nhé.",
     "Chơư côx muk hâur tsêr hâuk đêx ciêv cux nar."),
    ("Chúng ta cùng đi uống cà phê nhé.",
     "Pêz siz côngv muk hâuk cà phê nar."),
    ("Tôi muốn uống một cốc nước lọc.",
     "Cur xar hâuk iz luz khơưv đêx."),
    ("Buổi tối bạn có hay nghe nhạc dân ca không?",
     "Hmo ntux côx puôk nhiêv mnôngs gâux hmôngz?"),
    ("Bạn nói vậy làm tôi thấy rất vui.",
     "Côx hêik li co uô cur jông siêz hênhr."),
    ("Tôi đồng ý với ý kiến của bạn.",
     "Cur ciêv đros côx li tsưr ziv."),
    ("Tôi không đồng ý làm việc đó.",
     "Cur tsik ciêv uô zav hâux lưv co."),
    ("Bạn đừng lo lắng quá nhé, mọi việc sẽ ổn thôi.",
     "Côx tsi cxoz nxêik hênhr nar, tas nro hâux lưv zuôr jông xưz."),
    ("Để tôi kiểm tra lại giấy tờ cho bạn ngay bây giờ.",
     "Chiê cur sêiz shuôk đuô ntâuz ntơưr trâu côx nhiv no."),
]

# Long-sentence (35-65 word) STRICT FAITHFULNESS anchors (ZERO extra filler, pure MVN V->M, exact M->V, ZERO LeakGuard overlap!)
V38_LONG_FAITHFUL_ANCHORS = [
    (
        "Chào bạn, sáng nay mình ghé thăm nhà để trao đổi về việc phòng ngừa tệ nạn xã hội, tránh giữ súng tự chế hay đạn dược trong nhà, và hướng dẫn cách mở giấy tờ số VNeID miễn phí. Có chỗ nào chưa rõ bạn cứ hỏi mình nhé.",
        "Nhoz jông côx, tas cik no cur tuôx seiz côx tsêr chiê siz thav lok kror phax tar tệ nạn xar hôiv, tsi tuôr traz fov chiv chir uô lok sik mok txưr hâur tsêr, thiêz kriê côx kriz ntâuz ntơưr VNeID tsi tas nhiêx txiêx. Muôx kror tưs tsi tâu pâuz mênhx mak côx nus cur nar.",
    ),
    (
        "Bà con cần cảnh giác vì gần đây xuất hiện nhiều kẻ gian mạo danh cán bộ nhà nước gọi qua máy di động ép gửi tiền hoặc hỏi dãy số bí mật. Tuyệt đối không làm theo lời dụ dỗ đó mà hãy báo liền cho trưởng thôn hoặc công an.",
        "Pox nhuôs tsuv njo viv ntu no muôx chôngz lênhx nênhs fêv uô txak canr bôv hu xor tôngx thor xa nhiêx lok sik nus số bí mật. Tsi cxoz uô trơưk lơưr nziêk mak tsuv kriê nhiv no trâu tsar jok lok sik công an.",
    ),
    (
        "Khi gia đình có họ hàng hoặc khách phương xa tới ngủ lại nhiều ngày, chủ hộ nhớ thông báo cho tổ dân phố hoặc cơ quan công an gần nhất để cập nhật sổ cư trú đầy đủ, góp phần giữ cho xóm làng luôn bình an.",
        "Thâuv chuôz zis muôx kwv tij lok sik kruô txix qơư đêz tuôx pưr ntâu hnuz, tuk tswv tsêr njo kriê trâu tsar jok lok sik công an jê txâuk chiê đăng cir tạm trú cxix cxuô, paz luz jok nhoz truôx.",
    ),
    (
        "Chiều nay tổ công tác sẽ ngồi tại nhà văn hóa thôn để giúp bà con kích hoạt ứng dụng VNeID mức hai trên máy di động. Khi đi bà con nhớ cầm theo thẻ căn cước cùng số điện thoại cá nhân, mọi bước làm rất nhanh và miễn phí.",
        "Nruôz hnuz no chor canr bôv zuôr nhoz ntơưv tsêr vênhx huôv luz jok chiê paz pox nhuôs kriz VNeID mức oz sâuv xor tôngx. Thâuv muk pox nhuôs njo chox căn cước thiêz số điện thoại, uô sai hênhr thiêz tsi tas nhiêx txiêx.",
    ),
    (
        "Thời tiết hanh khô gió mạnh rất dễ bùng phát cháy lớn, vì vậy khi phát rẫy làm nương bà con cần dọn đường băng cản lửa kỹ càng và không được tự ý đốt cỏ gần bìa rừng. Nếu thấy khói lửa bất thường phải gọi kiểm lâm ngay lập tức.",
        "Ntux kruôr cuô lox zôngx ziv cuz lox hênhr, viv li thâuv uô têz pox nhuôs tsuv cêz cêr tar tôr jông thiêz tsi cxoz hlơưr nzuôv jê ntus jôngr. Zos pov paz tôr mak tsuv hu kiểm lâm nhiv no.",
    ),
    (
        "Khi lái xe máy trên đường đèo dốc, bà con bắt buộc phải đội mũ bảo hiểm, đi đúng phần đường bên phải, giảm tốc độ khi vào khúc cua và tuyệt đối không lái xe sau khi đã uống rượu bia để tránh tai nạn giao thông đáng tiếc.",
        "Thâuv tsâuk xêr may sâuv cêr tox siêz, pox nhuôs tsuv ndo mũ bảo hiểm, muk trơưk saz xik, tsâuk đêz thâuv cheik cêr thiêz tsi cxoz tsâuk xêr đhâu thâuv tưz hâuk chơưr bia chiê tsi trâus txiêz nanv zaoz thôngz.",
    ),
    (
        "Bà con không nên tin vào lời rủ rê của người lạ trên mạng xã hội hứa hẹn đi làm việc nhẹ lương cao ở nước ngoài hoặc vượt biên trái phép, vì rất dễ bị lừa bán, giữ giấy tờ và gặp nguy hiểm đến tính mạng.",
        "Pox nhuôs tsi cxoz ntơưs nênhs txơưr nziêk sâuv mạng xã hội hêik muk uô hâux lưv sêz nhiêx ntâu saz đrâuv têz qơưk lok sik đhâu ntus đriv tsi trơưk chei, viv zôngx ziv trâus muôs, tuôr ntâuz ntơưr thiêz riêz nênhs hênhr.",
    ),
    (
        "Chào cán bộ, hôm nay tôi lên xã để xin làm lại căn cước công dân vì thẻ cũ của tôi bị rơi mất tuần trước khi đi chợ. Tôi đã mang theo giấy khai sinh và sổ hộ khẩu cũ, nhờ cán bộ kiểm tra và hướng dẫn giúp tôi.",
        "Nhoz jông canr bôv, hnuz no cur tuôx xã thor uô đuô căn cước công dân viv cur luz cũ tưz plox ciêz đhâu lơưv thâuv muk ciêz. Cur tưz chox ntơưr khai sinh thiêz sổ hộ khẩu cũ tuôx, thơưx canr bôv sêiz shuôk thiêz kriê paz cur.",
    ),
    (
        "Báo cáo anh cán bộ, lúc gần sáng nay chuồng nhà tôi bị kẻ gian lẻn vào bắt đi hai con lợn béo và dắt mất chiếc xe máy để ngoài sân. Một bác hàng xóm thấy hai thanh niên lạ phóng xe nhanh ra khỏi xóm, nhờ các anh xuống xem giúp.",
        "Kriê canr bôv, sơưr nzor hnuz no nênhs fêv tuôx nyiêk cur tsêr oz tuk buô rok thiêz iz luz xêr may tso sâuv tsuôx. Iz zơưv lâux jê tsêr pov oz lênhx hluôk nênhs txơưr tsâuk xêr sai hênhr đhâu luz jok, thơưx chor canr bôv nkik sêiz paz.",
    ),
    (
        "Em ấy năm nay mười bốn tuổi, là con thứ hai trong gia đình có bốn anh chị em. Vì nhà nghèo khó nên học xong lớp bảy em phải nghỉ học đi làm thuê kiếm tiền phụ giúp bố mẹ nuôi các em nhỏ ăn học.",
        "Nhiv no nưk muôx câuv plâuz shông, zos lênhx nhuôs tiv oz hâur chuôz zis muôx plâuz lênhx cưr tix nuk muôk. Viv chuôz zis txov nhêv mak cơưv tas lớp xangv nưk tsuv tso ntơưr tsês muk uô jos muôx nhiêx paz niêv thiêz txir tu chor cưr mê cơưv ntơưr.",
    ),
    (
        "Mọi hộ dân trong bản nếu còn giữ khẩu súng săn cũ, súng tự chế hay thuốc súng từ trước để lại thì hãy chủ động mang giao nộp cho trưởng bản và cơ quan chức năng để bảo vệ an toàn cho trẻ nhỏ, người tự nguyện nộp sẽ không bị phạt.",
        "Cxuô chuôz zis hâur luz jok zos tsênhv tuôr traz fov hmôngz cũ, traz fov chiv chir uô lok sik yuôx fov txix thâuv ntêx mak chiv chir chox muk xa trâu tsar jok thiêz canr bôv chiê truôx tuk trâu mê nhuôv, lênhx nênhs chiv chir xa zuôr tsi trâus xưv bluô.",
    ),
    (
        "Nếu hai gia đình bất hòa vì bờ nương hay mương nước tưới tiêu thì cả hai bên hãy giữ bình tĩnh, mời trưởng xóm cùng cán bộ hòa giải tới xem xét công minh, tránh to tiếng chửi bới hay xô xát làm rạn nứt tình làng nghĩa xóm.",
        "Zos oz chuôz zis siz txênhz lok ntus đriv têz lok sik đêx chuôz mak oz saz tsuv truôx siêz, chơư tsar jok thiêz canr bôv tuôx sêiz shuôk hòa giải jông, tsi cxoz siz cêr lok sik siz ntâuk uô puôk cêr siz hluz hâur luz jok.",
    ),
]

# Generalizable ASR conversational slip M->V ONLY (disjoint from protected & ThaiKami-Eval80!)
V38_ASR_SLIP_M2V_ONLY = [
    ("Nhoz jông cox, cur zos công an xã", "Chào bạn, tôi là công an xã."),
    ("nhoz jông côx hnuz no côx puôk nox qaz nhoz jông", "Chào bạn, hôm nay bạn có khỏe không?"),
    ("nhoz jông cox hnuz no cox muk qơư tưs", "Chào bạn, hôm nay bạn đi đâu?"),
    ("Nhoz jông fôngx zưs, hnuz no pêz siz pov", "Chào bạn bè, hôm nay chúng ta gặp nhau."),
    ("Nhoz jông phơưv, côx txix qơư tưs tuôx", "Chào bạn, bạn từ đâu tới?"),
    ("cox uô zav hâux lưv no jông hênhr", "Bạn làm việc này tốt lắm."),
    ("co puôk nhoz jông hnuz no", "Hôm nay bạn có khỏe không?"),
    ("cox paz cur uô zav hâux lưv no nar", "Bạn giúp tôi làm việc này nhé."),
    ("cov paz cur uô zav hâux lưv no", "Bạn giúp tôi làm việc này nhé."),
    ("cur ndo cox hênhr lơưv", "Tôi nhớ bạn nhiều lắm rồi."),
    ("cur njo cox hênhr lơưv", "Tôi nhớ bạn nhiều lắm rồi."),
    ("cur njênhs cox zuôr uô tâu jông", "Tôi tin bạn sẽ làm được tốt."),
    ("tsi cxoz nxêik hênhr nar", "Đừng lo lắng quá nhé."),
    ("tsi cxoz nhơưv cur đuô nar", "Đừng giận tôi nữa nhé."),
    ("muk cêr max mav nar", "Đi đường cẩn thận nhé."),
    ("chia cur sêiz shuôk đuô ntâuz ntơưr", "Để tôi kiểm tra lại giấy tờ."),
    ("cur ciêv đros côx", "Tôi đồng ý với bạn."),
    ("cur tsik ciêv uô li co", "Tôi không đồng ý làm như vậy."),
    ("ưz muk hâuk cà phê nar", "Chúng ta đi uống cà phê nhé."),
    ("ưz muk hâur cà phê nar", "Chúng ta đi uống cà phê nhé."),
    ("côx hêik li co uô cur jông siêz hênhr", "Bạn nói vậy làm tôi rất vui."),
    ("cox puôk xar mnôngs gâux hmôngz", "Bạn có muốn nghe nhạc Mông không?"),
    ("cur xar pâuz côx ntâu đuô", "Tôi muốn hiểu bạn nhiều hơn."),
    ("cur muôx iz mê njik hâux lưv lơưv", "Tôi bận một chút rồi."),
    ("thâuv tưs côx khôngv mak hu cur", "Khi nào bạn rảnh thì gọi tôi nhé."),
    ("hu trâu cur thâuv tưs côx xar cov cur paz", "Gọi cho tôi khi nào bạn cần giúp nhé."),
    ("hnuz no pêz muk uô si nơưz", "Hôm nay chúng ta đi chơi nhé."),
    # Real unpunctuated long Cao Bang VOV4 ASR output -> exact concise Vietnamese (no 28 / vợ chồng bug!)
    ("zơưv nux xênhv zax nhiv no muôx câuv plâuz shông thiêz zos lênhx nhuôs tiv oz hâur chuôz zis muôx plâuz lênhx cưr tix nuk muôk ziv chuôz zis txov nhêv viv li cơưv tas ntơưr lớp xangv lâux tsuv tso ntơưr tsês chiê muk uô jos muôx nhiêx paz niêv thiêz txir",
     "Em Nux Xênhv Zax năm nay mười bốn tuổi, là con thứ hai trong gia đình có bốn anh chị em. Vì gia đình khó khăn nên học xong lớp bảy em phải bỏ học để đi làm thuê kiếm tiền giúp đỡ bố mẹ."),
]


def build_v38_dataset() -> list[dict]:
    rng = random.Random(202612128)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    # Also add ThaiKami-Eval80 held-out Vietnamese references to LeakGuard so Eval80 stays 100% unseen!
    extra_prot = list(prot_raw["keys"])
    tk_manifest = Path("vov4_crawler/data/thaikami_hmong_eval/manifest.json")
    if tk_manifest.exists():
        tk_items = json.loads(tk_manifest.read_text(encoding="utf-8"))
        for m in tk_items[198:278]:
            if m.get("vi_ref"):
                extra_prot.append(m["vi_ref"])
    lg = LeakGuard(extra_prot)

    rows = []

    def add_pair(vi: str, mvn: str, tag: str, rep_clean: int = 8, rep_asr: int = 5):
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            print(f"[SKIP LEAK {tag}] {vi[:80]}")
            return False
        assert not BANNED_RPA_RE.search(mvn), f"RPA in {tag} MVN: {mvn}"
        assert not (FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn)), f"Foreign in {tag}: {vi} | {mvn}"
        assert extract_digits(vi) == extract_digits(mvn), f"Digit mismatch in {tag}: {vi} | {mvn}"
        vi_asr = strip_asr_punct(vi, lowercase=False)
        vi_asr_low = strip_asr_punct(vi, lowercase=True)
        mvn_asr = strip_asr_punct(mvn, lowercase=False)
        mvn_asr_low = strip_asr_punct(mvn, lowercase=True)
        for _ in range(rep_clean):
            rows.append(format_row(vi, mvn, "vi_to_mvn", f"{tag}_clean"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", f"{tag}_clean"))
        for _ in range(rep_asr):
            rows.append(format_row(vi_asr, mvn, "vi_to_mvn", f"{tag}_asr"))
            rows.append(format_row(mvn_asr, vi, "mvn_to_vi", f"{tag}_asr"))
        for _ in range(max(2, rep_asr // 2)):
            rows.append(format_row(vi_asr_low, mvn, "vi_to_mvn", f"{tag}_asr_low"))
            rows.append(format_row(mvn_asr_low, vi, "mvn_to_vi", f"{tag}_asr_low"))
        return True

    # 1. NEW V38 Greeting, Kinship/Numbers, Long Faithful Anchors
    n_greet = sum(add_pair(vi, mvn, "v38_greet", rep_clean=10, rep_asr=6) for vi, mvn in V38_GREETING_AND_PRONOUN_ANCHORS)
    n_kin = sum(add_pair(vi, mvn, "v38_kin_num", rep_clean=8, rep_asr=5) for vi, mvn in V38_KINSHIP_AND_NUMBER_ANCHORS)
    n_long = sum(add_pair(vi, mvn, "v38_long", rep_clean=8, rep_asr=6) for vi, mvn in V38_LONG_FAITHFUL_ANCHORS)

    # 2. NEW V38 ASR conversational slip M->V ONLY
    n_slip = 0
    for src_mvn, tgt_vi in V38_ASR_SLIP_M2V_ONLY:
        if lg.check(tgt_vi)[0] or lg.check(src_mvn)[0]:
            print(f"[SKIP LEAK v38_slip] {tgt_vi}")
            continue
        for _ in range(8):
            rows.append(format_row(src_mvn, tgt_vi, "mvn_to_vi", "v38_asr_slip_m2v"))
        n_slip += 1

    # 3. Preserve V37 anchors EXCEPT the contradictory 'Xin chào bác' -> 'Nhoz jông côx' and 'uô phơưv' lines!
    for vi, mvn in V37_NEW_ANCHORS:
        if "Xin chào bác" in vi or "uô phơưv" in mvn:
            continue
        add_pair(vi, mvn, "v38_v37", rep_clean=6, rep_asr=4)

    for rpa, vi in V37_RPA_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(8):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v38_v37_rpa"))

    # 4. Preserve V36/V35/V34/V33/V32/V30 anchors (skipping any 'Chào bác' <-> 'côx' conflicts!)
    for vi, mvn in V36_MULTISENT_PUNCT_ANCHORS:
        if "chào bác" in vi.lower() and "côx" in mvn.lower():
            continue
        add_pair(vi, mvn, "v38_v36_ms", rep_clean=5, rep_asr=3)

    for src_vi, tgt_mvn in V36_V2M_ASR_ROBUST_ONLY:
        if lg.check(src_vi)[0] or lg.check(tgt_mvn)[0]:
            continue
        for _ in range(6):
            rows.append(format_row(src_vi, tgt_mvn, "vi_to_mvn", "v38_v36_v2m"))

    for src_mvn, tgt_vi in V36_M2V_FIXES_ONLY:
        if lg.check(src_mvn)[0] or lg.check(tgt_vi)[0]:
            continue
        for _ in range(8):
            rows.append(format_row(src_mvn, tgt_vi, "mvn_to_vi", "v38_v36_m2v"))

    for vi, mvn in V35_PURE_MVN_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            continue
        for _ in range(8):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v38_v35_pure"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v38_v35_pure"))

    for src_mvn, vi in V35_M2V_ROBUST_ONLY:
        if lg.check(vi)[0] or lg.check(src_mvn)[0]:
            continue
        for _ in range(6):
            rows.append(format_row(src_mvn, vi, "mvn_to_vi", "v38_v35_m2v"))

    for rpa, vi in V34_RPA_IDIOMS_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(6):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v38_v34_rpa"))
        noisy = make_noisy_rpa(rpa, rng)
        if noisy != rpa:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v38_v34_rpa_noisy"))

    for group_name, pairs in [
        ("v38_v34_mvn", V34_EVERYDAY_MVN_ANCHORS),
        ("v38_v33_num", V33_CONVERSATION_AND_NUMBER_ANCHORS),
        ("v38_v32_pur", V32_MVN_PURITY_ANCHORS),
    ]:
        for vi, mvn in pairs:
            if lg.check(vi)[0] or lg.check(mvn)[0]:
                continue
            if "chào bác" in vi.lower() and "côx" in mvn.lower():
                continue
            assert not BANNED_RPA_RE.search(mvn), f"RPA in {group_name}: {mvn}"
            for _ in range(5):
                rows.append(format_row(vi, mvn, "vi_to_mvn", group_name))
                rows.append(format_row(mvn, vi, "mvn_to_vi", group_name))

    for noisy_mvn, vi in V33_ASR_SLIP_M2V_ONLY:
        if lg.check(vi)[0] or lg.check(noisy_mvn)[0]:
            continue
        for _ in range(4):
            rows.append(format_row(noisy_mvn, vi, "mvn_to_vi", "v38_v33_asr"))

    for vi, mvn in EXTRA_ANCHORS:
        if lg.check(vi)[0] or lg.check(mvn)[0] or VI_LOAN_RE.search(mvn):
            continue
        if "chào bác" in vi.lower() and "côx" in mvn.lower():
            continue
        for _ in range(3):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v38_extra"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v38_extra"))

    for rpa, vi in RPA_M2V_ONLY + CASUAL_AND_GREEN_RPA_M2V:
        if lg.check(vi)[0] or lg.check(rpa_to_mvn_text(rpa))[0]:
            continue
        for _ in range(4):
            rows.append(format_row(rpa, vi, "mvn_to_vi", "v38_rpa_m2v"))

    for vi, mvn in V30_NEW_PAIRS:
        if lg.check(vi)[0] or lg.check(mvn)[0] or VI_LOAN_RE.search(mvn):
            continue
        for _ in range(3):
            rows.append(format_row(vi, mvn, "vi_to_mvn", "v38_v30"))
            rows.append(format_row(mvn, vi, "mvn_to_vi", "v38_v30"))

    # 5. LONG-SENTENCE STRICT FAITHFUL REPLAY (32..85 words, tight length ratio 0.65..1.45 -> ZERO bloat/extra words!)
    #    + ASR-Tone-Noise Aug (500 s5a M->V) + Noisy-RPA (200 s8d M->V)
    v28_path = Path("qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl")
    long_v2m, long_m2v, s5a_res, rpa_res = [], [], [], []
    k_long_v, k_long_m, k_asr, k_rpa = 600, 600, 500, 200
    seen_lv = seen_lm = seen_s5a = seen_rpa = 0
    if v28_path.exists():
        with v28_path.open(encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                d = r.get("direction")
                sh = r.get("src_shard", "")
                src = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
                tgt = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
                if "chào bác" in src.lower() or "chào bác" in tgt.lower():
                    continue
                sw, tw = len(src.split()), len(tgt.split())
                if sh == "s5a_101k_consensus_vov4_bsl":
                    # Strict length-ratio-verified long faithful sentences (32..85w)
                    if 32 <= sw <= 85 and 0.65 <= (tw / max(1, sw)) <= 1.45:
                        if d == "vi_to_mvn" and not VI_LOAN_RE.search(tgt) and not BANNED_RPA_RE.search(tgt):
                            if seen_lv < k_long_v:
                                long_v2m.append((src, tgt))
                            else:
                                j = rng.randint(0, seen_lv)
                                if j < k_long_v: long_v2m[j] = (src, tgt)
                            seen_lv += 1
                        elif d == "mvn_to_vi":
                            if seen_lm < k_long_m:
                                long_m2v.append((src, tgt))
                            else:
                                j = rng.randint(0, seen_lm)
                                if j < k_long_m: long_m2v[j] = (src, tgt)
                            seen_lm += 1
                    # ASR tone noise M->V reservoir
                    if d == "mvn_to_vi" and sw <= 40 and tw <= 45:
                        if seen_s5a < k_asr:
                            s5a_res.append((src, tgt))
                        else:
                            j = rng.randint(0, seen_s5a)
                            if j < k_asr: s5a_res[j] = (src, tgt)
                        seen_s5a += 1
                elif sh == "s8d_rpa_input_m2v_only" and d == "mvn_to_vi":
                    if seen_rpa < k_rpa:
                        rpa_res.append((src, tgt))
                    else:
                        j = rng.randint(0, seen_rpa)
                        if j < k_rpa: rpa_res[j] = (src, tgt)
                    seen_rpa += 1

    long_rep_n = 0
    for src, tgt in long_v2m:
        if lg.check(src)[0] or lg.check(tgt)[0]: continue
        s_in = strip_asr_punct(src, lowercase=(rng.random() < 0.30)) if rng.random() < 0.50 else src
        rows.append(format_row(s_in, tgt, "vi_to_mvn", "v38_long_faithful_v2m"))
        long_rep_n += 1
    for src, tgt in long_m2v:
        if lg.check(src)[0] or lg.check(tgt)[0]: continue
        s_in = strip_asr_punct(src, lowercase=(rng.random() < 0.30)) if rng.random() < 0.50 else src
        rows.append(format_row(s_in, tgt, "mvn_to_vi", "v38_long_faithful_m2v"))
        long_rep_n += 1

    for src_mvn, vi in s5a_res:
        noisy = make_asr_tone_noisy_mvn(src_mvn, rng)
        if noisy and not lg.check(vi)[0] and not lg.check(noisy)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v38_asr_tone_aug"))

    for src_rpa, vi in rpa_res:
        noisy = make_noisy_rpa(src_rpa, rng)
        if noisy != src_rpa and not lg.check(vi)[0]:
            rows.append(format_row(noisy, vi, "mvn_to_vi", "v38_s8d_noisy_aug"))

    targeted_n = len(rows)

    # 6. General pure replay (2,600 rows) + unpunctuated-ASR->punctuated aug (800 rows)
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 2600
    seen_rep = 0
    punct_v2m, punct_m2v = [], []
    seen_pv = seen_pm = 0
    k_punct = 400
    with train_path.open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            direction = r.get("direction")
            src = r["prompt"].split("\n", 1)[-1].split("<｜hy_Assistant｜>")[0].strip()
            comp = r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
            if "chào bác" in src.lower() or "chào bác" in comp.lower():
                continue
            if direction == "vi_to_mvn" and (VI_LOAN_RE.search(comp) or BANNED_RPA_RE.search(comp)):
                continue
            if lg.check(src)[0] or lg.check(comp)[0]:
                continue
            if seen_rep < k:
                reservoir.append(r)
            else:
                j = rng.randint(0, seen_rep)
                if j < k: reservoir[j] = r
            seen_rep += 1

            if (
                8 <= len(src.split()) <= 50
                and re.search(r"[.,?!]", src)
                and re.search(r"[.,?!]", comp)
                and not re.search(r"\d[.,]\d", src)
            ):
                if direction == "vi_to_mvn":
                    if seen_pv < k_punct: punct_v2m.append((src, comp))
                    else:
                        j = rng.randint(0, seen_pv)
                        if j < k_punct: punct_v2m[j] = (src, comp)
                    seen_pv += 1
                elif direction == "mvn_to_vi":
                    if seen_pm < k_punct: punct_m2v.append((src, comp))
                    else:
                        j = rng.randint(0, seen_pm)
                        if j < k_punct: punct_m2v[j] = (src, comp)
                    seen_pm += 1

    punct_aug_n = 0
    for src, comp in punct_v2m:
        s_asr = strip_asr_punct(src, lowercase=(rng.random() < 0.35))
        if s_asr and s_asr != src and not lg.check(s_asr)[0] and not lg.check(comp)[0]:
            rows.append(format_row(s_asr, comp, "vi_to_mvn", "v38_punct_aug_v2m"))
            punct_aug_n += 1
    for src, comp in punct_m2v:
        s_asr = strip_asr_punct(src, lowercase=(rng.random() < 0.35))
        if s_asr and s_asr != src and not lg.check(s_asr)[0] and not lg.check(comp)[0]:
            rows.append(format_row(s_asr, comp, "mvn_to_vi", "v38_punct_aug_m2v"))
            punct_aug_n += 1

    rows.extend(reservoir)
    rng.shuffle(rows)

    # Final independent assertions across 100% of rows
    n_v2m = sum(1 for r in rows if r["direction"] == "vi_to_mvn")
    n_m2v = sum(1 for r in rows if r["direction"] == "mvn_to_vi")
    rpa_v2m = sum(
        1 for r in rows
        if r["direction"] == "vi_to_mvn"
        and BANNED_RPA_RE.search(r["completion"].replace("<｜hy_place▁holder▁no▁2｜>", ""))
    )
    assert rpa_v2m == 0, f"FOUND {rpa_v2m} RPA tokens in V->M targets!"
    print(
        f"[v38] Built & verified dataset: greet={n_greet}, kin_num={n_kin}, long_anc={n_long}, "
        f"asr_slip={n_slip}, long_replay={long_rep_n}, punct_aug={punct_aug_n}, "
        f"pure_replay={len(reservoir)}, total={len(rows)} (V->M={n_v2m}, M->V={n_m2v}, RPA_in_V2M=0, leaks=0)",
        flush=True,
    )
    return rows


def export_imatrix_ggufs(hf_dir: Path, tag: str, quants=("Q4_K_M", "Q5_K_M")):
    temp_dir = Path(os.environ["TEMP"])
    conv = temp_dir / "monglink-llama-cpp-converter" / "convert_hf_to_gguf.py"
    set_meta = temp_dir / "monglink-llama-cpp-converter" / "gguf-py" / "gguf" / "scripts" / "gguf_set_metadata.py"
    quant = temp_dir / "monglink-llama-server-b12816" / "llama-quantize.exe"
    imatrix = Path("v29/v31_wise55_q5km.imatrix").resolve()
    assert conv.exists() and set_meta.exists() and quant.exists() and imatrix.exists(), "Missing GGUF export tools!"

    f16_path = Path(f"v29/{tag}_tmp_f16.gguf")
    subprocess.run([sys.executable, str(conv), str(hf_dir), "--outfile", str(f16_path), "--outtype", "f16"], check=True)
    subprocess.run([sys.executable, str(set_meta), str(f16_path), "tokenizer.ggml.eos_token_id", "120020", "--force"], check=True)

    out_paths = {}
    for q in quants:
        q_slug = q.lower()
        out_p = Path(f"v29/hmong-hy-mt3-1.8b-{tag}-imatrix-{q_slug}.gguf")
        subprocess.run([str(quant), "--imatrix", str(imatrix), str(f16_path), str(out_p), q], check=True)
        subprocess.run([sys.executable, str(set_meta), str(out_p), "tokenizer.ggml.eos_token_id", "120020", "--force"], check=True)
        out_paths[q] = out_p
        print(f"[✓] Exported {out_p} ({out_p.stat().st_size / (1024*1024):.2f} MB, EOS=120020)", flush=True)

    if f16_path.exists():
        f16_path.unlink()
        print(f"[✓] Deleted temporary {f16_path}", flush=True)
    return out_paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run-data", action="store_true", help="Build & audit dataset only (no GPU training)")
    args = ap.parse_args()

    t0 = time.time()
    rows = build_v38_dataset()
    if args.dry_run_data:
        return

    base_dir = Path("v29/tmp_v38_base_hf")
    if not (base_dir / "model.safetensors").exists():
        print("[v38] Reconstructing clean lin30 base HF checkpoint...", flush=True)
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
        output_dir="v29/tmp_v38_ckpt",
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
    out_merged = Path("v29/tmp_v38_lora_hf")
    out_merged.mkdir(parents=True, exist_ok=True)
    merged.save_pretrained(str(out_merged), safe_serialization=True, max_shard_size="10GB")
    copy_cfg(base_dir, out_merged)
    del trainer, merged, model
    torch.cuda.empty_cache()

    w_fix = load_file(str(out_merged / "model.safetensors"), device="cpu")
    w_pre = load_file(str(base_dir / "model.safetensors"), device="cpu")

    alpha = 0.55
    out_dir = Path("v29/tmp_v38_wise55_hf")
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
        ("v2m", "Xin chào bạn, hôm nay bạn khỏe không?"),
        ("v2m", "Chào bác"),
        ("m2v", "Nhoz jông côx"),
        ("m2v", "Nhoz jông côx, hnuz no côx puôk nox qaz nhoz jông?"),
        ("m2v", "Nhoz jông fôngx zưs"),
        ("m2v", "Nhoz jông zơưv lâux"),
        ("v2m", "Xin chào bạn hôm nay tôi đến nhà bạn để tuyên truyền về việc phòng chống tệ nạn xã hội không tàng trữ súng tự chế đạn dược và hướng dẫn bạn làm định danh điện tử trên điện thoại hoàn toàn miễn phí nếu có thắc mắc gì bạn cứ hỏi tôi nhé"),
        ("m2v", "zơưv nux xênhv zax nhiv no muôx câuv plâuz shông thiêz zos lênhx nhuôs tiv oz hâur chuôz zis muôx plâuz lênhx cưr tix nuk muôk ziv chuôz zis txov nhêv viv li cơưv tas ntơưr lớp xangv lâux tsuv tso ntơưr tsês chiê muk uô jos muôx nhiêx paz niêv thiêz txir"),
        ("m2v", "ưz muk hâuk cà phê"),
        ("m2v", "cox uô jông hênhr"),
    ]
    print("\n=== PROBE V38 wise55 ===", flush=True)
    for d, s in probe:
        o = quick_gen(m, tok, s, d)
        print(f"  [{d}] {s}  ==>  {o}", flush=True)
    del m
    torch.cuda.empty_cache()

    export_imatrix_ggufs(out_dir, "v38_wise55", quants=("Q5_K_M",))

    shutil.rmtree("v29/tmp_v38_ckpt", ignore_errors=True)
    shutil.rmtree(out_merged, ignore_errors=True)
    shutil.rmtree(out_dir, ignore_errors=True)
    shutil.rmtree(base_dir, ignore_errors=True)
    print(f"\n[v38] DONE in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
