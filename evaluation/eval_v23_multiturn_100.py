#!/usr/bin/env python3
"""
Unseen 100-Turn Multi-Turn Dialogue Context Benchmark (MultiTurn100):
  25 realistic 4-turn Cao Bang bilingual conversations (100 turns total):
    - Group A (Turns 1..28): Coreference & pro-drop (missing subject/object resolved by prior turn)
    - Group B (Turns 29..52): Consistent speaker register (bác/cháu, ông/cháu, anh/em) across 4 turns
    - Group C (Turns 53..76): Short contextual replies & domain disambiguation (clinic/police/market)
    - Group D (Turns 77..100): Anti-context-leakage topic/number switches (must NOT copy old numbers/facts!)

Protected unseen test suite — ALL strings in DIALOGUES MUST be blocked from all V23+ training shards.
"""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PKG = ROOT / "qwen25_hmong_mvn_package"
sys.path.insert(0, str(PKG / "g4_v23"))
sys.path.insert(0, str(HERE))
import eval_common_v25 as ec  # noqa: E402

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)

# Each dialogue has 4 turns: (direction, src, ref_hint, category)
# direction: 'vi_to_mvn' or 'mvn_to_vi'
DIALOGUES = [
    # --- GROUP A: Coreference & Pro-drop (7 dialogues x 4 = 28 turns) ---
    {
        "id": "mt_01_buffalo_theft",
        "category": "coreference",
        "turns": [
            ("vi_to_mvn", "Đêm qua nhà bác ở xóm Lũng Đẩy bị mất mấy con trâu?", "Nak hmo côx tsêr ntơưv jok Lũng Đẩy trâus plox pêk tsơưs tuk tur?"),
            ("mvn_to_vi", "Plox oz tuk.", "Mất hai con trâu."),
            ("vi_to_mvn", "Chúng nặng khoảng bao nhiêu cân mỗi con?", "Lơưr nhangz li pêk tsơưs cir iz tuk?"),
            ("mvn_to_vi", "Iz tuk nhangz li 350 cir.", "Mỗi con nặng khoảng 350 cân."),
        ],
    },
    {
        "id": "mt_02_sick_child",
        "category": "coreference",
        "turns": [
            ("vi_to_mvn", "Cháu bé nhà chị năm nay mấy tuổi rồi?", "Niêv lâul tuk mê nhuôv shông no pêk tsơưs shông lơưv?"),
            ("mvn_to_vi", "Tưz tâu 4 shông lơưv.", "Cháu đã được 4 tuổi rồi."),
            ("vi_to_mvn", "Từ tối qua cháu có sốt cao hay nôn không?", "Txix nak hmo mê nhuôv puôk cuz tâuz hâu lox lok sik ntuô tsik?"),
            ("mvn_to_vi", "Cuz 39 độ, tsik nox tâu mor.", "Cháu sốt 39 độ, không ăn được cơm."),
        ],
    },
    {
        "id": "mt_03_lost_cccd",
        "category": "coreference",
        "turns": [
            ("mvn_to_vi", "Cán bộ ơi, cur plox căn cước công dân lơưv.", "Cán bộ ơi, tôi bị mất căn cước công dân rồi."),
            ("vi_to_mvn", "Bác bị rơi mất ở đâu và từ hôm nào?", "Côx trâus plox ntơưv kror tưs thiêz txix hnuz tưs?"),
            ("mvn_to_vi", "Plox ntơưv ciêz huyện hnuz thứ tư.", "Tôi đánh rơi ở chợ huyện hôm thứ tư."),
            ("vi_to_mvn", "Bác ngồi xuống đây để tôi làm lại giấy xác nhận cho.", "Côx nhoz kaz no chiê cur uô đuô giấy xác nhận trâu."),
        ],
    },
    {
        "id": "mt_04_motor_plate",
        "category": "coreference",
        "turns": [
            ("vi_to_mvn", "Chiếc xe máy đỏ ngoài sân là của nhà anh phải không?", "Luz xe máy màu đỏ saz đrâuv vax zos tix lâus tsêr li puôk zos?"),
            ("mvn_to_vi", "Zos cur li, mới zuôr shông tak.", "Đúng là xe của tôi, mới mua năm ngoái."),
            ("vi_to_mvn", "Anh nhớ biển số của nó không?", "Tix lâus puôk njo nưk luz biển số tsik?"),
            ("mvn_to_vi", "Zos 11E1-382.19.", "Biển số là 11E1-382.19."),
        ],
    },
    {
        "id": "mt_05_gun_surrender",
        "category": "coreference",
        "turns": [
            ("mvn_to_vi", "Cur xar đem nộp iz luz súng kíp kuz ntơưv tsêr.", "Tôi muốn đem nộp một khẩu súng kíp cũ ở nhà."),
            ("vi_to_mvn", "Khẩu đó nhà bác giữ từ bao giờ?", "Luz co côx tsêr tuôr txix thâuv tưs?"),
            ("mvn_to_vi", "Tuôr txix cur tuk zơưx lâuk tơưv tseg.", "Giữ từ đời ông nội tôi để lại."),
            ("vi_to_mvn", "Tự giác giao nộp sẽ không bị xử phạt đâu bác nhé.", "Tự giác giao nộp zuôr tsik trâus phạt têx côx nar."),
        ],
    },
    {
        "id": "mt_06_border_scam",
        "category": "coreference",
        "turns": [
            ("mvn_to_vi", "Muôx nênhs rủ cur tuk tuz muk uô hâux lưv bên kia biên giới.", "Có người rủ con trai tôi đi làm thuê bên kia biên giới."),
            ("vi_to_mvn", "Họ hứa trả lương bao nhiêu một tháng?", "Lơưr hêik them nhiêx lương pêk tsơưs iz hlik?"),
            ("mvn_to_vi", "Hêik 28 triệu, tsik tsuv ntâuz ntơưr.", "Họ nói 28 triệu, không cần giấy tờ."),
            ("vi_to_mvn", "Đó là lừa đảo đấy, bác khuyên cháu tuyệt đối không đi theo họ.", "Co zos ntxiêk nênhs, côx hêik mê nhuôv tuyệt đối tsik txhoz muk đros lơưr."),
        ],
    },
    {
        "id": "mt_07_market_corn",
        "category": "coreference",
        "turns": [
            ("vi_to_mvn", "Hôm nay cô mang bao nhiêu cân ngô khô ra chợ bán?", "Hnuz no phơưx chox pêk tsơưs cir pox cơưv khuôr muk ciêz muôs?"),
            ("mvn_to_vi", "Chox 40 cir xưz.", "Tôi chỉ mang 40 cân thôi."),
            ("vi_to_mvn", "Cô bán giá bao nhiêu một cân vậy?", "Phơưx muôs pir pêk tsơưs iz cir?"),
            ("mvn_to_vi", "9 cxênhz iz cir, zuôr tas mak 350 cxênhz.", "9 nghìn một cân, mua hết thì 350 nghìn."),
        ],
    },
    # --- GROUP B: Consistent Speaker Register (6 dialogues x 4 = 24 turns) ---
    {
        "id": "mt_08_elder_grandma",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Cháu chào cụ ạ, hôm nay cụ thấy trong người thế nào?", "Cur nhơư pos lâuk, hnuz no pos lâuk pâuz hâur chêr li câus?"),
            ("mvn_to_vi", "Hnuz no cur moz tâuz hâu thiêz txơưk mêt hênhr.", "Hôm nay bà thấy đau đầu và mệt lắm."),
            ("vi_to_mvn", "Cụ ngồi nghỉ ở đây để cháu đo huyết áp cho cụ nhé.", "Pos lâuk nhoz so ntơưv no chiê cur đo huyết áp trâu pos lâuk nar."),
            ("mvn_to_vi", "Uô tsâus mê nhuôv ntâu.", "Bà cảm ơn cháu nhiều."),
        ],
    },
    {
        "id": "mt_09_village_chief",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Chào bác trưởng xóm, chiều thứ năm bác xuống xã họp nhé.", "Nhoz jông côx trưởng xóm, tar su hnuz thứ năm côx nqê xã họp nar."),
            ("mvn_to_vi", "Mấy xơưr bắt đầu họp vậy cán bộ?", "Mấy giờ bắt đầu họp vậy cán bộ?"),
            ("vi_to_mvn", "Đúng 2 giờ chiều tại hội trường ủy ban xã bác ạ.", "Đúng 2 xơưr tar su ntơưv hội trường ủy ban xã côx."),
            ("mvn_to_vi", "Tâu lơưv, cur zuôr báo chor chuôz zis hâur jok.", "Được rồi, tôi sẽ báo cho các hộ trong xóm."),
        ],
    },
    {
        "id": "mt_10_young_sister_market",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Em ơi, cân cho chị 3 cân thịt lợn nạc nhé.", "Cưv ơi, njuôk trâu niêv lâul 3 cir nqaz buô nạc nar."),
            ("mvn_to_vi", "Niêv lâul xar zuôr phần tưs?", "Chị muốn mua phần nào ạ?"),
            ("vi_to_mvn", "Lấy cho chị phần vai ngon ấy, bao nhiêu tiền một cân?", "Muôz trâu niêv lâul phần vai jông co, pir pêk tsơưs nhiêx iz cir?"),
            ("mvn_to_vi", "110 cxênhz iz cir, 3 cir zos 330 cxênhz niêv lâul nar.", "110 nghìn một cân, 3 cân là 330 nghìn chị nhé."),
        ],
    },
    {
        "id": "mt_11_uncle_direction",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Chú ơi cho cháu hỏi đường lên trạm y tế xã đi lối nào ạ?", "Txir ntxơưx ơi, thor nus txox cêr muk trạm y tế xã muk saz tưs?"),
            ("mvn_to_vi", "Côx muk njax txos tuk qox ntông lơưv qơưx saz lâus.", "Cháu đi thẳng tới cây cầu gỗ rồi rẽ trái."),
            ("vi_to_mvn", "Từ cầu gỗ đi bộ lên đó mất mấy phút hả chú?", "Txix tuk qox ntông muk tơư muk co tas pêk tsơưs phút txir ntxơưx?"),
            ("mvn_to_vi", "Li 10 phút xưz, jê hênhr.", "Khoảng 10 phút thôi, gần lắm."),
        ],
    },
    {
        "id": "mt_12_officer_guest_reg",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Chào anh, hôm nay anh lên công an xã có việc gì?", "Nhoz jông tix lâus, hnuz no tix lâus muk công an xã muôx hâux lưv đaz tsi?"),
            ("mvn_to_vi", "Cur tuôx khai báo tạm trú trâu cur tuk tix lâus txix Hà Giang tuôx.", "Tôi đến khai báo tạm trú cho anh trai tôi từ Hà Giang sang."),
            ("vi_to_mvn", "Anh ấy ở lại nhà anh mấy ngày?", "Nưk nhoz ntơưv tix lâus tsêr pêk tsơưs hnuz?"),
            ("mvn_to_vi", "Nhoz 5 hnuz txos chủ nhật tror muk.", "Anh ấy ở 5 ngày đến chủ nhật thì về."),
        ],
    },
    {
        "id": "mt_13_aunt_veggies",
        "category": "register",
        "turns": [
            ("vi_to_mvn", "Dì ơi rau cải hôm nay tươi quá, mấy nghìn một bó ạ?", "Dì ơi zâuv ntsuôb hnuz no tshiêz njiv, pêk tsơưs cxênhz iz pơưk?"),
            ("mvn_to_vi", "5 cxênhz iz pơưk xưz, phênhx zis hênhr.", "5 nghìn một bó thôi, rẻ lắm."),
            ("vi_to_mvn", "Thế dì bán cho cháu 4 bó với 2 cân gạo nếp nhé.", "Li co dì muôs trâu cur 4 pơưk thiêz 2 cir cxur nplơưz nar."),
            ("mvn_to_vi", "Tas ntrho 80 cxênhz đeiv nar.", "Tổng cộng hết 80 nghìn đồng cháu nhé."),
        ],
    },
    # --- GROUP C: Short Contextual Replies & Domain Disambiguation (6 dialogues x 4 = 24 turns) ---
    {
        "id": "mt_14_phone_greeting",
        "category": "short_domain",
        "turns": [
            ("vi_to_mvn", "Lô, ai gọi đấy ạ?", "Alo, lênhx tưs hu?"),
            ("mvn_to_vi", "Cur zos cán bộ công an xã Nguyễn Huệ.", "Tôi là cán bộ công an xã Nguyễn Huệ."),
            ("vi_to_mvn", "Có việc gì gấp không cán bộ?", "Puôk muôx hâux lưv đaz tsi gấp tsik cán bộ?"),
            ("mvn_to_vi", "Tsik gấp, mời côx tas cik 8 xơưr tuôx nhận CCCD.", "Không gấp, mời bác sáng mai 8 giờ đến nhận CCCD."),
        ],
    },
    {
        "id": "mt_15_fever_vs_weather",
        "category": "short_domain",
        "turns": [
            ("vi_to_mvn", "Bác đưa cháu vào phòng khám, cháu đang sốt cao lắm phải không?", "Côx chox mê nhuôv nkag phòng khám, mê nhuôv tsênhv cuz tâuz hâu lox hênhr puôk zos?"),
            ("mvn_to_vi", "Zos lơưv, cuz hênhr txix nak hmo.", "Đúng rồi, cháu sốt cao từ đêm qua."),
            ("vi_to_mvn", "Bác đã cho cháu uống thuốc hạ sốt chưa?", "Côx tưz pub mê nhuôv hâuk chuôx hạ sốt tâu tsik?"),
            ("mvn_to_vi", "Tsik tâu.", "Chưa uống ạ."),
        ],
    },
    {
        "id": "mt_16_weather_cold",
        "category": "short_domain",
        "turns": [
            ("vi_to_mvn", "Ngoài trời sáng nay lạnh xuống mấy độ rồi anh?", "Saz đrâuv tas cik no ntux no nqê pêk tsơưs độ lơưv tix lâus?"),
            ("mvn_to_vi", "Tsuôk tshuôv 6 độ xưz, no hênhr.", "Chỉ còn 6 độ thôi, rét lắm."),
            ("vi_to_mvn", "Nhà anh đã che chuồng trâu bò kín gió chưa?", "Tix lâus tsêr tưz che nkuôj tur nhux kín gió lơưv tsik?"),
            ("mvn_to_vi", "Uô tiêr tas lơưv.", "Làm xong hết rồi."),
        ],
    },
    {
        "id": "mt_17_otp_warning",
        "category": "short_domain",
        "turns": [
            ("mvn_to_vi", "Muôx nênhs hu xor tôngx thor cur shor 6 chữ số OTP.", "Có người gọi điện yêu cầu tôi đọc 6 chữ số OTP."),
            ("vi_to_mvn", "Bác đã đọc cho họ chưa?", "Côx tưz shor trâu lơưr lơưv tsik?"),
            ("mvn_to_vi", "Tsik tâu, cur tuô máy tav sim.", "Chưa, tôi tắt máy ngay lập tức."),
            ("vi_to_mvn", "Bác làm thế rất đúng, tuyệt đối không đọc cho bất kỳ ai kể cả người xưng công an.", "Côx uô li co đúng hênhr, tuyệt đối tsik txhoz shor trâu lênhx tưs txơưv zos nênhs hêik zos công an."),
        ],
    },
    {
        "id": "mt_18_road_left_right",
        "category": "short_domain",
        "turns": [
            ("vi_to_mvn", "Đến ngã ba kia tôi rẽ trái hay rẽ phải thì vào xóm Lũng Luông?", "Txos ngã ba co cur qơưx saz lâus lok sik qơưx saz xik mak nkag jok Lũng Luông?"),
            ("mvn_to_vi", "Qơưx saz xik, tsik txhoz qơưx saz lâus.", "Rẽ phải, đừng rẽ trái."),
            ("vi_to_mvn", "Đường đó ô tô có đi vào được không?", "Txox cêr co ô tô puôk muk nkag tâu tsik?"),
            ("mvn_to_vi", "Tsuôk xe máy muk tâu xưz.", "Chỉ xe máy đi được thôi."),
        ],
    },
    {
        "id": "mt_19_burn_firstaid",
        "category": "short_domain",
        "turns": [
            ("mvn_to_vi", "Mê nhuôv trâus bỏng đêx cuz ntơưv têk, uô li câus nhiv no?", "Cháu bé bị bỏng nước sôi ở tay, làm thế nào bây giờ?"),
            ("vi_to_mvn", "Dội ngay nước mát sạch lên vết bỏng 15 phút.", "Dội tav sim đêx no huv sâuv khor bỏng 15 phút."),
            ("mvn_to_vi", "Puôk tâu bôi nước mắm lok sik kem đánh răng tsik?", "Có được bôi nước mắm hay kem đánh răng không?"),
            ("vi_to_mvn", "Tuyệt đối không, xong rồi đưa ngay cháu ra trạm y tế.", "Tuyệt đối tsik txhoz, tiêr lơưv chox tav sim mê nhuôv muk trạm y tế."),
        ],
    },
    # --- GROUP D: Anti-Context-Leakage Topic & Number Switches (6 dialogues x 4 = 24 turns) ---
    {
        "id": "mt_20_switch_numbers",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Con lợn này nặng 75 kg, bán giá 55 nghìn một cân.", "Tuk buô no nhangz 75 kg, muôs pir 55 cxênhz iz cir."),
            ("mvn_to_vi", "Cur zuôr 2 cir nqaz kêiz pir 240 cxênhz.", "Tôi mua 2 cân thịt gà giá 240 nghìn."),
            ("vi_to_mvn", "Số điện thoại của trưởng xóm là 0987 112 334.", "Trưởng xóm tuk số xor tôngx zos 0987 112 334."),
            ("mvn_to_vi", "Hnuz thứ sáu 9 xơưr tas cik họp ntơưv tsêr vênhx huôv.", "Thứ sáu lúc 9 giờ sáng họp ở nhà văn hóa."),
        ],
    },
    {
        "id": "mt_21_switch_police_to_clinic",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Đêm qua nhà anh bị mất 3 con dê ở sau đồi.", "Nak hmo tix lâus tsêr trâus plox 3 tuk tshis tov kaz đrôngr."),
            ("mvn_to_vi", "Tsik zos, cur tuôx xin cấp lại giấy khai sinh trâu mê nhuôv.", "Không phải, tôi đến xin cấp lại giấy khai sinh cho con."),
            ("vi_to_mvn", "À xin lỗi anh, mời anh đưa sổ hộ khẩu hoặc căn cước công dân.", "À thor txiv tix lâus, mời tix lâus muôz sổ hộ khẩu lok sik căn cước công dân."),
            ("mvn_to_vi", "Hnuz no trạm y tế puôk tiêm vắc xin trâu mê nhuôv 1 shông tsik?", "Hôm nay trạm y tế có tiêm vắc xin cho trẻ 1 tuổi không?"),
        ],
    },
    {
        "id": "mt_22_switch_person_names",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Ông Hoàng Văn Páo ở xóm Đông Sằng đã nộp 1 khẩu súng tự chế.", "Zơưx Hoàng Văn Páo nhoz jok Đông Sằng tưz nộp 1 luz súng tự chế."),
            ("mvn_to_vi", "Còn anh Lý Văn Sình ở xóm Co Pheo tuôx làm VNeID mức 2.", "Còn anh Lý Văn Sình ở xóm Co Pheo đến làm VNeID mức 2."),
            ("vi_to_mvn", "Mời bà Nông Thị Mỷ ký tên vào góc dưới biên bản.", "Mời pos Nông Thị Mỷ sâu bê trâu câuv kaz biên bản."),
            ("mvn_to_vi", "Chiều nay 4 xơưr 30 cur muk ciêz zuôr 5 cir cxur đơưz.", "Chiều nay 4 giờ 30 tôi đi chợ mua 5 cân gạo tẻ."),
        ],
    },
    {
        "id": "mt_23_switch_polarity",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Không được đốt nương gần rừng phòng hộ vào mùa khô.", "Tsik txhoz hlơưr têz jê har jôngr phòng hộ cheix ntux khuôr."),
            ("vi_to_mvn", "Bà con nhớ rửa tay sạch bằng xà phòng trước khi ăn cơm.", "Pox nhuôs njo ntxuôr têk huv bằng xà phòng uô ntêx nox mor."),
            ("vi_to_mvn", "Không chở quá 2 người lớn trên xe máy khi đi đường đèo.", "Tsik txhoz thâuz ntâu đuô 2 nênhs lox sâuv xe máy thâuv muk cêr đèo."),
            ("vi_to_mvn", "Hộ có người già không đi được hãy báo ngay cho trưởng bản.", "Chuôz zis muôx nênhs lâuk tsik muk tâu mak tsuv pâuk tav sim trâu trưởng bản."),
        ],
    },
    {
        "id": "mt_24_switch_animals",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Nhà ông ấy nuôi 4 con bò cái rất béo.", "Nưk tsêr tu 4 tuk nhux niêv rok hênhr."),
            ("vi_to_mvn", "Còn nhà tôi bị trộm mất 1 con trâu đực tối qua.", "Còn cur tsêr trâus niêx plox 1 tuk tur lâuk nak hmo."),
            ("mvn_to_vi", "Cur xar zuôr 3 tuk kêiz thiêz 10 cir pox cơưv.", "Tôi muốn mua 3 con gà và 10 cân ngô."),
            ("mvn_to_vi", "Tuyệt đối tsik txhoz nox nqaz buô trâus moz tuôs.", "Tuyệt đối không được ăn thịt lợn bị ốm chết."),
        ],
    },
    {
        "id": "mt_25_switch_tech_to_fire",
        "category": "anti_leak",
        "turns": [
            ("vi_to_mvn", "Anh quét mã QR trên bảng để chuyển 150 nghìn đồng.", "Tix lâus quét mã QR sâuv bảng chiê chuyển 150 cxênhz đeiv."),
            ("vi_to_mvn", "Ứng dụng AI này dịch ngoại tuyến không cần mạng internet.", "Ứng dụng AI no dịch ngoại tuyến tsik tsuv mạng internet."),
            ("vi_to_mvn", "Trời lạnh tuyệt đối không đốt than củi trong phòng đóng kín cửa.", "Ntux no tuyệt đối tsik txhoz hlơưr than củi hâur phòng khuôv kín trôngx vas."),
            ("mvn_to_vi", "Muk jông nar, hẹn ntsib đuô hnuz thứ hai.", "Tạm biệt nhé, hẹn gặp lại thứ hai."),
        ],
    },
]


def iter_protected_strings():
    """Return every single source and reference string across all 100 turns for zero-leak blocking."""
    for dlg in DIALOGUES:
        for _, src, ref in dlg["turns"]:
            yield src
            yield ref


def format_context_user_prompt(history: list[tuple[str, str, str]], direction: str, current_src: str) -> str:
    """
    Standardized sliding-window context format shared between V23 training & mobile_app_pkg.
    history: list of recent (dir_tag, src_text, tgt_text), max 4 turns.
    """
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    if not history:
        return f"{inst}\n{current_src}"
    ctx_lines = ["Ngữ cảnh hội thoại gần nhất:"]
    for h_dir, h_src, h_tgt in history[-4:]:
        if h_dir == "vi_to_mvn":
            ctx_lines.append(f"- VI: {h_src} | MVN: {h_tgt}")
        else:
            ctx_lines.append(f"- MVN: {h_src} | VI: {h_tgt}")
    ctx_block = "\n".join(ctx_lines)
    return f"{ctx_block}\n{inst}\n{current_src}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", type=str, required=True)
    ap.add_argument("--out", type=str, required=True)
    ec.add_cli_args(ap)
    args = ap.parse_args()
    det = args.deterministic

    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    with tempfile.TemporaryDirectory(prefix="eval-mt100-") as tmp:
        log_p = Path(tmp) / "llama.log"
        with log_p.open("wb") as log:
            cmd = (ec.server_argv(args.gguf, port) if det else
                   [str(exe), "-m", args.gguf, "--host", "127.0.0.1", "--port", str(port), "-c", "2048", "-np", "1", "-t", "8"])
            proc = subprocess.Popen(
                cmd,
                stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            try:
                for _ in range(120):
                    try:
                        if requests.get(url + "/health", timeout=1).ok:
                            break
                    except requests.RequestException:
                        pass
                    time.sleep(0.5)

                results = []
                for dlg in DIALOGUES:
                    history = []
                    for t_idx, (dr, src, ref) in enumerate(dlg["turns"], 1):
                        if det:
                            # V25 canonical: exact student template incl. speaker-tagged context
                            # (hygiene_v23.format_user_content == training/app wire format), trimmed like training.
                            hyp = ec.translate(url, dr, src, history=history)
                            results.append({
                                "id": f"{dlg['id']}_t{t_idx}",
                                "category": dlg["category"],
                                "turn": t_idx,
                                "direction": dr,
                                "src": src,
                                "hyp": hyp,
                                "ref": ref,
                            })
                            history.append((dr, src, hyp))
                            continue
                        user_msg = format_context_user_prompt(history, dr, src)
                        prompt = (
                            f"<｜hy_begin▁of▁sentence｜>{SYS_PROMPT}<｜hy_place▁holder▁no▁3｜>"
                            f"<｜hy_User｜>{user_msg}<｜hy_Assistant｜>"
                        )
                        resp = requests.post(
                            url + "/completion",
                            json={
                                "prompt": prompt,
                                "temperature": 0,
                                "n_predict": 160,
                                "seed": 42,
                                "stop": ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>"],
                                "cache_prompt": True,
                            },
                            timeout=120,
                        )
                        resp.raise_for_status()
                        hyp = resp.json()["content"].strip()
                        results.append({
                            "id": f"{dlg['id']}_t{t_idx}",
                            "category": dlg["category"],
                            "turn": t_idx,
                            "direction": dr,
                            "src": src,
                            "hyp": hyp,
                            "ref": ref,
                        })
                        history.append((dr, src, hyp))
            finally:
                proc.terminate()
                proc.wait(timeout=30)

    if args.judge_gguf:
        v2m = [r for r in results if r["direction"] == "vi_to_mvn"]
        backs = ec.judge_backtranslate(args.judge_gguf, [r["hyp"] for r in v2m])
        for r, b in zip(v2m, backs):
            r["back_vi_judge"] = b
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps({"total": len(results), "results": results}, indent=2, ensure_ascii=False), encoding="utf-8")
    ec.write_settings_sidecar(out_p, det, args.gguf, args.judge_gguf)
    print(f"[✓] MultiTurn100 saved ({len(results)} turns) -> {out_p}")


if __name__ == "__main__":
    main()
