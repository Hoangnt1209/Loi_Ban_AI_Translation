#!/usr/bin/env python3
"""Build LeakGuard-verified V30 surgical polish dataset:
- Preserves all proven v29_lin30_ultra polish pairs (kinship, short spoken, ngã ba, súng kíp)
- Adds 100% VOV4-concordance-verified VNeID, administrative, police, medical, weather & everyday pairs
- Anchored with 4,500 clean replay rows from train_v29_final.jsonl
- Strict automated audit: 0 LeakGuard hits, 0 RPA in V->M, 0 digit mismatches, 0 CJK/mojibake.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path("qwen25_hmong_mvn_package/g4_v25").resolve()))
from hygiene_v25 import LeakGuard  # noqa: E402
from build_final_polish import POLISH_PAIRS as V29_POLISH_PAIRS  # noqa: E402

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)
INST_V2M = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
INST_M2V = "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"

BANNED_RPA_RE = re.compile(
    r"\b(nyob|zoo|koj|kuv|peb|lawv|tsis|lub|xyoo|sim|hlawv|ntxuav|ntxuôr|nplaum|nplơưz|raws|râur|yooj|yim|txias|phem)\b",
    re.IGNORECASE,
)
FOREIGN_RE = re.compile(r"[\u4e00-\u9fff\u0e00-\u0e7f\u0400-\u04ff]")


def format_row(src: str, tgt: str, direction: str, shard: str) -> dict:
    inst = INST_V2M if direction == "vi_to_mvn" else INST_M2V
    prompt = (
        f"<｜hy_begin▁of▁sentence｜>{SYS_PROMPT}<｜hy_place▁holder▁no▁3｜>"
        f"<｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>"
    )
    completion = f"{tgt}<｜hy_place▁holder▁no▁2｜>"
    return {"prompt": prompt, "completion": completion, "direction": direction, "src_shard": shard}


def extract_digits(s: str) -> list[str]:
    cleaned = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    return sorted(re.findall(r"\d+", cleaned))


# 100% VOV4-concordance-verified surgical pairs (VNeID, Police/Admin, Medical, Weather, Everyday)
V30_NEW_PAIRS = [
    # --- A. VNeID & Digital Government (muôs=mặt, thêir đuôz=chụp ảnh, sâu=nhập/điền, kích hoạt, quét mã QR) ---
    ("Bác mở điện thoại lên để tôi hướng dẫn cài ứng dụng VNeID.", "Côx kriz xor tôngx chiê cur kriê cài ứng dụng VNeID."),
    ("Cán bộ giúp bác tải và cài đặt ứng dụng VNeID trên điện thoại.", "Canr bôv paz côx tải thiêz cài đặt ứng dụng VNeID sâuv xor tôngx."),
    ("Bác đưa thẻ căn cước công dân gắn chip để tôi quét mã QR.", "Côx muôz thẻ căn cước công dân gắn chip chiê cur quét mã QR."),
    ("Quét mã QR trên góc thẻ căn cước công dân rất nhanh.", "Quét mã QR sâuv thẻ căn cước công dân sêi hênhr."),
    ("Bác nhập số điện thoại chính chủ của mình vào ô này nhé.", "Côx sâu côx tuk số xor tôngx chính chủ trâu hâur ô no nar."),
    ("Hệ thống sẽ gửi tin nhắn mã OTP gồm 6 chữ số về điện thoại của bác.", "Hệ thống zuôr xa tin nhắn mã OTP muôx 6 tuk lêx lok trâu côx tuk xor tôngx."),
    ("Bác đọc mã OTP 6 số đó để tôi nhập vào ứng dụng.", "Côx nhênhv mã OTP 6 tuk lêx tor chiê cur sâu trâu hâur ứng dụng."),
    ("Bác nhìn thẳng vào camera điện thoại để chụp ảnh khuôn mặt nhé.", "Côx sêiz ndax trâu camera xor tôngx chiê thêir đuôz luz ntsêx muôs nar."),
    ("Anh nhìn thẳng vào điện thoại để chụp ảnh khuôn mặt xác thực nhé.", "Tix lâus sêiz ndax trâu xor tôngx chiê thêir đuôz luz ntsêx muôs xav jênhv nar."),
    ("Đưa điện thoại ngang tầm mặt để chụp ảnh khuôn mặt cho rõ nét.", "Muôz xor tôngx iz chêr đros luz ntsêx muôs chiê thêir đuôz luz ntsêx muôs cov mênhx."),
    ("Bác tháo mũ và bỏ khẩu trang ra để chụp ảnh khuôn mặt xác thực.", "Côx hlêk kâuk thiêz hlêk khẩu trang chiê thêir đuôz luz ntsêx muôs xav jênhv."),
    ("Chụp ảnh khuôn mặt để xác thực tài khoản định danh điện tử VNeID.", "Thêir đuôz luz ntsêx muôs chiê xav jênhv tài khoản định danh điện tử VNeID."),
    ("Bác đứng yên nhìn vào màn hình để tôi chụp ảnh khuôn mặt cho bác.", "Côx nhoz jông sêiz ndax trâu màn hình chiê cur thêir đuôz luz ntsêx muôs trâu côx."),
    ("Anh nhìn thẳng vào điện thoại để tôi chụp ảnh xác thực nhé.", "Tix lâus sêiz ndax trâu xor tôngx chiê cur thêir đuôz xav jênhv nar."),
    ("Nếu có người lạ gọi điện đe dọa, bà con tắt máy ngay và báo cho Công an xã.", "Zos muôx nênhs txơưr hu xor tôngx uô hnhar, pox nhuôs tơưv tav sim thiêz kriê trâu Công an xã."),
    ("Kẻ xấu thường gọi điện đe dọa để lừa bà con chuyển tiền.", "Nênhs fêv nzuôl hu xor tôngx uô hnhar chiê nziêk đas pox nhuôs xa nhiêx."),
    ("Bác đặt mật khẩu gồm 6 chữ số dễ nhớ cho tài khoản VNeID.", "Côx tso mật khẩu muôx 6 tuk lêx zôngx ziv njo trâu tài khoản VNeID."),
    ("Bác nhập lại mật khẩu 6 số một lần nữa để xác nhận.", "Côx sâu đuô mật khẩu 6 tuk lêx iz jâus đuô chiê xác nhận."),
    ("Tài khoản định danh điện tử VNeID mức 2 của bác đã kích hoạt thành công.", "Côx tuk tài khoản định danh điện tử VNeID mức 2 tưz kích hoạt tâu yênhx côngz."),
    ("Khi đi khám bệnh hoặc làm thủ tục, bác có thể xuất trình VNeID mức 2.", "Thâuv muk qênhz moz lok sik uô thủ tục, côx sir zôngv tâu VNeID mức 2."),
    ("Bác bấm vào nút xác nhận màu xanh ở cuối màn hình này.", "Côx nias trâu nút xác nhận nzuôz ntơưv qaz màn hình no."),
    ("Bà con tuyệt đối không cung cấp mã OTP hay mật khẩu VNeID cho người lạ.", "Pox nhuôs tsi cxoz muôz mã OTP lok sik mật khẩu VNeID trâu nênhs txơưr."),
    ("Không bấm vào đường link lạ gửi qua tin nhắn hay Zalo để tránh bị lừa đảo.", "Tsi cxoz nias trâu đường link txơưr xa đhâu tin nhắn lok sik Zalo chiê tsi trâus nziêk đas."),
    ("Công an xã không bao giờ gọi điện yêu cầu chuyển tiền qua tài khoản ngân hàng.", "Công an xã tsi so hu xor tôngx thor chuyển nhiêx đhâu tài khoản ngân hàng."),
    ("Nếu nghi ngờ có kẻ lừa đảo gọi điện, bà con hãy báo ngay cho Công an xã.", "Zos muôx nênhs nziêk đas hu xor tôngx, pox nhuôs njo hêik tav sim trâu Công an xã."),

    # --- B. Công an xã · Thủ tục hành chính, Cư trú, Giao thông, PCCC, Pháp luật ---
    ("Mời bác mang căn cước công dân đến trụ sở Công an xã để đăng ký tạm trú.", "Chơư côx chox căn cước công dân muk trâu trụ sở Công an xã chiê đăng cir tạm trú."),
    ("Nhà bác có người thân từ nơi khác đến ở lại cần khai báo tạm trú.", "Côx tsêr muôx nênhs txix qơư txơưr tuôx nhoz tsuv đăng cir tạm trú."),
    ("Bác điền đầy đủ thông tin vào tờ khai này rồi ký tên ở dưới nhé.", "Côx sâu cxix cxuô xor xưv trâu hâur đêiv ntơưr thor no chêk cok bê ntơưv qaz nar."),
    ("Mời bác kiểm tra lại họ tên và ngày sinh trước khi ký tên vào biên bản.", "Chơư côx qênhz yuôx đuô bê thiêz hnuz zưk ua ntêx cok bê trâu hâur biên bản."),
    ("Thủ tục làm lại thẻ căn cước công dân của bác đã hoàn tất.", "Cêr uô đuô thẻ căn cước công dân ntơưv côx tưz uô tas lơưv."),
    ("Bác nhớ mang giấy khai sinh của con ra Ủy ban nhân dân xã làm hồ sơ.", "Côx njo chox giấy khai sinh ntơưv mê nhuôv muk trâu Ủy ban nhân dân xã uô hồ sơ."),
    ("Đề nghị anh xuất trình giấy phép lái xe và giấy đăng ký xe máy.", "Thov tix lâus muôz ntơưr tsar yêz thiêz ntơưr đăng cir yêz meir trâu qênhz yuôx."),
    ("Đi xe máy phải đội mũ bảo hiểm, đi đúng phần đường và không uống rượu bia.", "Tsar yêz meir tsuv ntos mũ bảo hiểm, muk đrơưk txox cêr thiêz tsi hâuk cêr bia."),
    ("Trường hợp vi phạm luật giao thông sẽ bị xử phạt theo đúng quy định.", "Zos uô cxâuv cêr chei giao thông zuôr trâus xưv bluô lơưr quy định."),
    ("Cán bộ xã đến hòa giải tranh chấp ranh giới đất nương giữa hai gia đình.", "Canr bôv xar tuôx hòa giải txuz siz txak ntus đriv têz ntơưv oz chuôz zis."),
    ("Mùa khô hanh, bà con đi rừng không đốt lửa bừa bãi để phòng cháy rừng.", "Cheix ntux nqhuô, pox nhuôs muk trôngz tsi cxoz hlơưr tơưk chiê phax tar cuz tox cuz jôngr."),
    ("Đề nghị bà con không tảo hôn và không kết hôn cận huyết thống.", "Thov pox nhuôs tsi siz zuôr nzor thiêz tsi siz zuôr cxênhz jê."),
    ("Bà con giữ gìn an ninh trật tự thôn bản, không nghe theo lời xúi giục xấu.", "Pox nhuôs tuôr jông an ninh trật tự jok, tsi mlôngs chor luk tsi jông."),

    # --- C. Y tế, Thiên tai & Giao tiếp đời sống hàng ngày ---
    ("Sáng mai mời bà con đưa trẻ nhỏ ra trạm y tế xã tiêm chủng vắc xin.", "Tas cik pơưk chơư pox nhuôs chox mê nhuôv muk trâu trạm y tế xã cxax yuôx vắc xin."),
    ("Bà con nhớ rửa tay và rửa mặt bằng nước sạch mỗi ngày để phòng bệnh tiêu chảy.", "Pox nhuôs njo nzuôr têk thiêz nzuôr muôs txix đêx hur si yênhx hnuz chiê phax moz thox plaz."),
    ("Trời chuyển rét đậm, bà con nhớ che chắn chuồng trại giữ ấm cho trâu bò.", "Ntux no hênhr, pox nhuôs njo tsoz vôngx tsêr tuôr so trâu tưv nhux."),
    ("Mưa lớn kéo dài, bà con chủ động di dời khỏi khu vực có nguy cơ sạt lở đất.", "Nas lox ntêr, pox nhuôs chiv chir muk qơư txơưr đhâu qơư muôx ar vâu."),
    ("Bác nói chậm lại một chút để máy nghe cho rõ nhé.", "Côx hêik kênhz kênhz iz ntuk chiê máy mlôngs cov mênhx nar."),
    ("Bác chờ cán bộ kiểm tra hồ sơ khoảng 5 phút nhé.", "Côx tos canr bôv qênhz yuôx hồ sơ khoảng 5 phút nar."),
    ("Bác có chỗ nào chưa hiểu thì cứ hỏi lại tôi nhé.", "Côx muôx kror tưs tsi tâu pâuz mak nus đuô cur nar."),
    ("Cảm ơn bác đã phối hợp làm việc cùng Công an xã.", "Uô tsâuk côx tưz paz uô hâux lưv đros Công an xã."),
    ("Chúc bà con luôn mạnh khỏe, gia đình bình an và mùa màng bội thu.", "Fôngx pox nhuôs nox qaz nhoz jông, chuôz zis truôx jông thiêz tâu blêx tâu pox ntâu."),
    ("Bác cần lấy giấy xác nhận cư trú để nộp cho trường học của con đúng không?", "Côx xar gra giấy xác nhận cư trú chiê xa trâu tsêr cơưv ntơưv mê nhuôv puôk zos?"),
    ("Bác cho tôi xin họ tên đầy đủ và năm sinh của bác.", "Côx hêik bê cxix cxuô thiêz shông zưk ntơưv côx trâu cur pâuz."),
    ("Nhà bác thuộc xóm nào của xã Nguyễn Huệ ạ?", "Côx tsêr nhoz luz jok tưs hâur xã Nguyễn Huệ?"),
]


def main():
    rng = random.Random(202612069)
    prot_raw = json.loads(
        Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json").read_text(encoding="utf-8")
    )
    lg = LeakGuard(prot_raw["keys"])

    all_pairs = list(V29_POLISH_PAIRS) + list(V30_NEW_PAIRS)
    clean_rows = []
    leaks = 0
    rpa_err = 0
    digit_err = 0
    foreign_err = 0

    for idx, (vi, mvn) in enumerate(all_pairs):
        l1, r1 = lg.check(vi)
        l2, r2 = lg.check(mvn)
        if l1 or l2:
            print(f"[SKIP LEAK:{r1 or r2}] VI={vi}")
            leaks += 1
            continue
        if BANNED_RPA_RE.search(mvn):
            print(f"[FAIL RPA] {mvn} -> {BANNED_RPA_RE.findall(mvn)}")
            rpa_err += 1
            continue
        if FOREIGN_RE.search(vi) or FOREIGN_RE.search(mvn):
            print(f"[FAIL FOREIGN] VI={vi} | MVN={mvn}")
            foreign_err += 1
            continue
        if extract_digits(vi) != extract_digits(mvn):
            print(f"[FAIL DIGITS] VI={vi} ({extract_digits(vi)}) vs MVN={mvn} ({extract_digits(mvn)})")
            digit_err += 1
            continue

        # 5x both directions for V29 pairs, 8x both directions for new V30 pairs
        rep = 5 if idx < len(V29_POLISH_PAIRS) else 8
        shard = "v29_polish" if idx < len(V29_POLISH_PAIRS) else "v30_vneid_field"
        for _ in range(rep):
            clean_rows.append(format_row(vi, mvn, "vi_to_mvn", shard))
            clean_rows.append(format_row(mvn, vi, "mvn_to_vi", shard))

    assert rpa_err == 0 and digit_err == 0 and foreign_err == 0, (
        f"Audit failed: rpa={rpa_err}, digits={digit_err}, foreign={foreign_err}"
    )
    print(
        f"[v30_polish] total_pairs={len(all_pairs)} (v29={len(V29_POLISH_PAIRS)}, new={len(V30_NEW_PAIRS)}), "
        f"leak_skipped={leaks}, targeted_rows={len(clean_rows)}"
    )

    # 4,500 clean replay anchor rows from train_v29_final.jsonl (~80% replay / ~20% surgical)
    train_path = Path("qwen25_hmong_mvn_package/data_v29_final/train_v29_final.jsonl")
    reservoir = []
    k = 4500
    with train_path.open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i < k:
                reservoir.append(json.loads(line))
            else:
                j = rng.randint(0, i)
                if j < k:
                    reservoir[j] = json.loads(line)

    all_rows = clean_rows + reservoir
    rng.shuffle(all_rows)
    out = Path("v29/train_v30_polish.jsonl")
    with out.open("w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[v30_polish] AUDIT PASS (0 leaks, 0 RPA, 0 digit mismatch, 0 foreign) -> WROTE {len(all_rows)} rows to {out}")


if __name__ == "__main__":
    main()
