#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate 2,000 realistic, high-quality code-switching and medical/proper-name
training pairs in Vietnamese <-> Chữ Mông Việt Nam (MVN).
Addresses:
1. Medical / Health / Hospital / Pharmacy terms (moz, kho moz, trạm y tế, bệnh viện).
2. Standalone proper names (Vàng A Páo, Giàng A Lử, Thào Thị Dợ...).
3. Real-world administrative & government terms (công an xã, ủy ban xã, trưởng thôn, CCCD...).
4. Local districts & towns (Đồng Văn, Mèo Vạc, Sa Pa, Bắc Hà, Mù Cang Chải, Hà Giang, Lào Cai...).
"""

import json
import random
import os

random.seed(42)

# Clans and given names
MALE_NAMES = [
    ("Vàng", "A Páo"), ("Vàng", "A Sính"), ("Vàng", "A Súa"), ("Vàng", "Văn Pao"),
    ("Giàng", "A Lử"), ("Giàng", "A Chá"), ("Giàng", "A Tủa"), ("Giàng", "A Phềnh"),
    ("Thào", "A Páo"), ("Thào", "A Dơ"), ("Thào", "A Sùng"), ("Thào", "A Khang"),
    ("Mùa", "A Súa"), ("Mùa", "A Lử"), ("Mùa", "A Tráng"), ("Mùa", "A Dơ"),
    ("Sùng", "A Tủa"), ("Sùng", "A Lử"), ("Sùng", "A Dũng"), ("Sùng", "A Vang"),
    ("Lầu", "A Vừ"), ("Lầu", "A Say"), ("Lầu", "A Páo"), ("Lầu", "A Sính"),
    ("Cư", "A Súa"), ("Hờ", "A Lử"), ("Tráng", "A Páo"), ("Lý", "A Chá")
]

FEMALE_NAMES = [
    ("Thào", "Thị Dợ"), ("Thào", "Thị Mỷ"), ("Thào", "Thị Pa"),
    ("Vàng", "Thị May"), ("Vàng", "Thị Cúc"), ("Vàng", "Thị Dở"),
    ("Giàng", "Thị Mỷ"), ("Giàng", "Thị Dợ"), ("Giàng", "Thị Hoa"),
    ("Mùa", "Thị Bầu"), ("Mùa", "Thị Say"), ("Mùa", "Thị Chứ"),
    ("Sùng", "Thị Mỷ"), ("Sùng", "Thị Cúc"), ("Lầu", "Thị Mỷ")
]

ALL_NAMES = [f"{ho} {ten}" for ho, ten in MALE_NAMES] + [f"{ho} {ten}" for ho, ten in FEMALE_NAMES]

DISTRICTS = [
    ("huyện Đồng Văn", "huyện Đồng Văn"),
    ("huyện Mèo Vạc", "huyện Mèo Vạc"),
    ("huyện Yên Minh", "huyện Yên Minh"),
    ("huyện Quản Bạ", "huyện Quản Bạ"),
    ("thị xã Sa Pa", "thị xã Sa Pa"),
    ("huyện Bắc Hà", "huyện Bắc Hà"),
    ("huyện Bát Xát", "huyện Bát Xát"),
    ("huyện Mù Cang Chải", "huyện Mù Cang Chải"),
    ("huyện Trạm Tấu", "huyện Trạm Tấu"),
    ("huyện Điện Biên Đông", "huyện Điện Biên Đông"),
    ("huyện Thuận Châu", "huyện Thuận Châu"),
    ("tỉnh Hà Giang", "tỉnh Hà Giang"),
    ("tỉnh Lào Cai", "tỉnh Lào Cai"),
    ("tỉnh Lai Châu", "tỉnh Lai Châu"),
    ("tỉnh Sơn La", "tỉnh Sơn La"),
    ("tỉnh Điện Biên", "tỉnh Điện Biên")
]

pairs = []

# ==============================================================================
# SECTION 1: Y tế, Bệnh viện, Thuốc men, Khám bệnh (550 pairs)
# ==============================================================================
med_templates = [
    # 1. Bác bị đau ở đâu...
    (
        lambda name, place, time: (
            f"{name} bị đau ở chỗ nào, nên đi đến trạm y tế xã khám sớm.",
            f"{name} muôx moz hâur kror qơư tưr, cov muk trâu trạm y tế xã kho moz nzor."
        )
    ),
    (
        lambda name, place, time: (
            f"Bác có đau ở đâu không, để tôi đưa đến bệnh viện huyện khám bệnh.",
            f"Cox puôk muôx moz hâur qơư tưr tsik, chiê cur đros cox muk trâu bệnh viện huyện kho moz."
        )
    ),
    (
        lambda name, place, time: (
            f"{name} bị sốt và đau đầu từ hôm qua, đã uống thuốc chưa?",
            f"{name} trâus khiêmx thiêz hâu moz txix nas hmo tuôx, tưz hâu cxuôx lơưv tsik?"
        )
    ),
    (
        lambda name, place, time: (
            f"Khi đến trạm y tế khám bệnh, bà con nhớ mang theo thẻ bảo hiểm y tế.",
            f"Thâuv muk trâu trạm y tế kho moz, pêx xênhv ndo kaz gra thẻ bảo hiểm y tế trơưk."
        )
    ),
    (
        lambda name, place, time: (
            f"Bác sĩ ở bệnh viện huyện dặn phải uống thuốc đều đặn và nghỉ ngơi.",
            f"Bác sĩ nhoz bệnh viện huyện por kriê tiêk tsuv hâu cxuôx trâus cai thiêz so jông."
        )
    ),
    (
        lambda name, place, time: (
            f"Cháu bé nhà {name} đã được tiêm phòng vaccine đợt này chưa?",
            f"Tuk nênhs mê ntơưv tsêr {name} tưz tâu tiêm vaccine ntu no lơưv tsik?"
        )
    ),
    (
        lambda name, place, time: (
            f"Nếu bị đau bụng hoặc khó thở thì phải ra trạm y tế xã ngay nhé.",
            f"Zos tiêk plâuz moz lok zos heik siav phivsov chêk tsuv muk trâu trạm y tế xã chiangx chiangx mos."
        )
    ),
    (
        lambda name, place, time: (
            f"Trạm y tế xã thông báo ngày mai có đoàn bác sĩ về bản khám bệnh miễn phí.",
            f"Trạm y tế xã por tsaz tiêk nux sok muôx đoanx bác sĩ tuôx trâu luz jok kho moz tsik khao tiêx."
        )
    ),
    (
        lambda name, place, time: (
            f"Gói thuốc này uống mỗi ngày hai lần sau bữa ăn nhé bác.",
            f"Luz hnaz cxuôx no iz hnuz hâu oz jâuv tov kaz nzor mor mos zơưs."
        )
    ),
    (
        lambda name, place, time: (
            f"{name} đưa con đi bệnh viện đa khoa tỉnh khám từ sáng sớm rồi.",
            f"{name} đros tuz muk bệnh viện đa khoa tỉnh kho moz txix sơưr nzor nzor lơưv."
        )
    ),
    (
        lambda name, place, time: (
            f"Bác cảm thấy trong người thế nào rồi, đã đỡ đau chưa?",
            f"Cox hnor hâur nênhs li chas lơưv, tưz ziv moz lơưv tsik?"
        )
    ),
    (
        lambda name, place, time: (
            f"Trạm xá ở gần ủy ban xã, đi xe máy khoảng mười phút là tới.",
            f"Trạm xá nhoz jê ủy ban xã, muk xe máy cưr zênhk câuk phênhz zos txos."
        )
    )
]

for _ in range(550):
    t_func = random.choice(med_templates)
    name = random.choice(ALL_NAMES)
    dist_vn, dist_mvn = random.choice(DISTRICTS)
    vi, mvn = t_func(name, dist_vn, "")
    pairs.append({"vi": vi, "mvn": mvn, "category": "medical_health"})

# ==============================================================================
# SECTION 2: Tên riêng đứng độc lập & Gia đình, Bản làng (550 pairs)
# ==============================================================================
proper_templates = [
    (
        lambda name, dist: (
            f"{name} nói đã đến {dist} để làm căn cước công dân rồi.",
            f"{name} hêik tiêk tưz muk {dist} chiê uô căn cước công dân lơưv."
        )
    ),
    (
        lambda name, dist: (
            f"{name} đã gửi ảnh giấy tờ qua Zalo cho cán bộ xã rồi.",
            f"{name} tưz xa ảnh giấy tờ trâu Zalo trâu cán bộ xã lơưv."
        )
    ),
    (
        lambda name, dist: (
            f"{name} đang ở trên nương ngô, chiều tối mới về nhà.",
            f"{name} tsênhv nhoz sâuv têx jêx, ziz hmo mav tror kaz muk tsêr."
        )
    ),
    (
        lambda name, dist: (
            f"{name} vừa mua chiếc xe máy mới ở chợ huyện hôm qua.",
            f"{name} zơưv môngv iz luz xe máy cxiêz ntơưv chợ huyện nas hmo."
        )
    ),
    (
        lambda name, dist: (
            f"{name} hỏi đường từ bản mình ra trung tâm {dist} bao nhiêu cây số.",
            f"{name} nus txox cêr txix luz jok muk trâu trung tâm {dist} muôx pêk tsơưs cây số."
        )
    ),
    (
        lambda name, dist: (
            f"{name} bảo rằng gia đình đã nhận được tiền trợ cấp của nhà nước rồi.",
            f"{name} hêik tiêk tsêr nênhs tưz tâu tiêx trợ cấp ntơưv nhà nước lơưv."
        )
    ),
    (
        lambda name, dist: (
            f"{name} đi cùng trưởng thôn lên ủy ban xã để nộp hồ sơ.",
            f"{name} đros trưởng thôn muk trâu ủy ban xã chiê xa hồ sơ."
        )
    ),
    (
        lambda name, dist: (
            f"{name} đã cài đặt ứng dụng MongLink trên điện thoại để dịch tiếng Việt.",
            f"{name} tưz cài đặt app MongLink sâuv điện thoại chiê cxêik luk Nhaz Lax."
        )
    ),
    (
        lambda name, dist: (
            f"{name} nói tiếng Mông rất rõ ràng và chuẩn mực.",
            f"{name} hêik luk hmôngz mênhx pêv thiêz jông li chak."
        )
    ),
    (
        lambda name, dist: (
            f"{name} nhắc bà con tối nay nhớ đi họp thôn đầy đủ.",
            f"{name} por pêx xênhv ziz hmo ndo kaz muk hojp thôn cov tênhv."
        )
    ),
    (
        lambda name, dist: (
            f"{name} muốn hỏi thủ tục làm giấy khai sinh cho con tại xã.",
            f"{name} xav nus thủ tục uô giấy khai sinh trâu tuz nhoz xã."
        )
    )
]

for _ in range(550):
    t_func = random.choice(proper_templates)
    name = random.choice(ALL_NAMES)
    dist_vn, _ = random.choice(DISTRICTS)
    vi, mvn = t_func(name, dist_vn)
    pairs.append({"vi": vi, "mvn": mvn, "category": "proper_names"})

# ==============================================================================
# SECTION 3: Công an xã, UBND xã, Căn cước, Thủ tục (500 pairs)
# ==============================================================================
admin_templates = [
    (
        lambda name, dist: (
            f"Công an xã thông báo bà con mang theo sổ hộ khẩu và căn cước công dân.",
            f"Công an xã por tsaz pêx xênhv gra sổ hộ khẩu thiêz căn cước công dân trơưk."
        )
    ),
    (
        lambda name, dist: (
            f"Bà con đến trụ sở UBND xã vào giờ hành chính để làm thủ tục nhé.",
            f"Pêx xênhv tuôx trâu UBND xã thâuv sixhơưv uô hâuxlưv chiê uô thủ tục mos."
        )
    ),
    (
        lambda name, dist: (
            f"Công an xã đang hướng dẫn bà con kích hoạt tài khoản định danh VNeID.",
            f"Công an xã tsênhv kriê pêx xênhv kích hoạt tài khoản định danh VNeID."
        )
    ),
    (
        lambda name, dist: (
            f"Nếu bác mất thẻ căn cước thì lên công an xã xin cấp lại.",
            f"Zos tiêk cox plơưs thẻ căn cước chêk muk công an xã thor uô đuô."
        )
    ),
    (
        lambda name, dist: (
            f"Trưởng thôn thông báo ngày mai bà con cùng nhau đi dọn đường liên thôn.",
            f"Trưởng thôn por tsaz nux sok pêx xênhv đros muk phax cêr jêx jos."
        )
    ),
    (
        lambda name, dist: (
            f"Ủy ban xã đang xét duyệt danh sách hộ nghèo và hộ cận nghèo năm nay.",
            f"Ủy ban xã tsênhv sêiz danh sách hộ nghèo thiêz cận nghèo shông no."
        )
    ),
    (
        lambda name, dist: (
            f"Bác ký tên hoặc điểm chỉ vào góc dưới của tờ giấy khai sinh này.",
            f"Cox cok bê lok zos chiv têk trâu đêiv chêk câuv ntơưv giấy khai sinh no."
        )
    ),
    (
        lambda name, dist: (
            f"Cán bộ xã đã kiểm tra thông tin và hẹn tuần sau lấy kết quả.",
            f"Cán bộ xã tưz sêiz chor xor thiêz têngv chêix tuôv tov kaz tuôx muôz."
        )
    ),
    (
        lambda name, dist: (
            f"Anh đem giấy tờ này ra công chứng ở bộ phận một cửa của huyện nhé.",
            f"Cox muôz chor giấy tờ no muk công chứng ntơưv bộ phận một cửa ntơưv huyện mos."
        )
    ),
    (
        lambda name, dist: (
            f"Công an xã trực hai tư trên hai tư giờ để đảm bảo an ninh trật tự cho bà con.",
            f"Công an xã nhoz uô hâuxlưv txix hmo txos hnuz chiê paz pêx xênhv nhoz an toanx."
        )
    )
]

for _ in range(500):
    t_func = random.choice(admin_templates)
    name = random.choice(ALL_NAMES)
    dist_vn, _ = random.choice(DISTRICTS)
    vi, mvn = t_func(name, dist_vn)
    pairs.append({"vi": vi, "mvn": mvn, "category": "police_commune_admin"})

# ==============================================================================
# SECTION 4: Nông nghiệp, Địa danh Tây Bắc, Đời sống thường ngày (450 pairs)
# ==============================================================================
life_templates = [
    (
        lambda name, dist: (
            f"Mùa này bà con ở {dist} đang thu hoạch ngô và gặt lúa trên nương.",
            f"Ntu no pêx xênhv nhoz {dist} tsênhv txok jêx thiêz cxov blêx sâuv têx."
        )
    ),
    (
        lambda name, dist: (
            f"Hôm nay trời nắng đẹp, bà con mang ngô ra sân phơi khô.",
            f"Hnuz no nhangx hnuz jông, pêx xênhv muôz jêx tơưv muk phơi cxưx."
        )
    ),
    (
        lambda name, dist: (
            f"Mùa đông ở {dist} trời rất rét và có sương mù dày đặc.",
            f"Ntu no nhoz {dist} njiêk li chak thiêz muôx pa njiêk zos chêx."
        )
    ),
    (
        lambda name, dist: (
            f"Chợ phiên ở trung tâm {dist} họp vào mỗi sáng chủ nhật hàng tuần.",
            f"Chợ phiên nhoz trung tâm {dist} hojp trâu sơưr nzor hnuz chủ nhật txhuô tuôv."
        )
    ),
    (
        lambda name, dist: (
            f"Nhà bác đã lắp đường dây điện lưới quốc gia và bắt wifi chưa?",
            f"Cox tsêr tưz muôx đax điênx quốc gia thiêz wifi lơưv tsik?"
        )
    ),
    (
        lambda name, dist: (
            f"Trường mầm non và trường tiểu học của xã vừa được xây thêm phòng học mới.",
            f"Trường mầm non thiêz tiểu học ntơưv xã tưz uô tâu chor phongx cơưv cxiêz."
        )
    ),
    (
        lambda name, dist: (
            f"Đường đi từ xã vào bản đã được đổ bê tông sạch sẽ, đi xe máy rất dễ.",
            f"Txox cêr txix xã muk luz jok tưz đok bê tông jông lơưv, muk xe máy phễ li chak."
        )
    ),
    (
        lambda name, dist: (
            f"Bà con nhớ che chắn chuồng trại và giữ ấm cho đàn trâu bò trong mùa đông.",
            f"Pêx xênhv ndo kaz kho tsêr nyux cxơưx cov ấm hâur ntu njiêk no."
        )
    )
]

for _ in range(450):
    t_func = random.choice(life_templates)
    name = random.choice(ALL_NAMES)
    dist_vn, _ = random.choice(DISTRICTS)
    vi, mvn = t_func(name, dist_vn)
    pairs.append({"vi": vi, "mvn": mvn, "category": "life_agriculture_districts"})

random.shuffle(pairs)
print(f"Generated {len(pairs)} synthetic code-switching pairs.")

# Write output file
out_path = r"c:\Users\Admin\Documents\learn\voice_recognition\pairs_codeswitching_2k.jsonl"
with open(out_path, "w", encoding="utf-8") as f:
    for i, p in enumerate(pairs):
        row = {
            "source_id": f"codeswitch-{i+1:05d}",
            "vi": p["vi"],
            "mvn": p["mvn"],
            "split": "train" if i < 1850 else "dev",
            "category": p["category"],
            "synthetic": True,
            "native_verified": False,
        }
        f.write(json.dumps(row, ensure_ascii=False) + "\n")

print(f"Saved to {out_path} ({len(pairs)} items).")

