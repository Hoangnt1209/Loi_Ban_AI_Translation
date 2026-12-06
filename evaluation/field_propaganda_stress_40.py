#!/usr/bin/env python3
"""
40-Sentence Brand-New UNSEEN Real-World Reliability Stress Test:
Tests EVERY high-priority domain requested by the user (100% disjoint from V10 training!):
  1. Tố giác / nghi ngờ nghiện ma túy & giấu súng (8)
  2. Tuyên truyền giao nộp súng, vật liệu nổ & phòng chống ma túy (8)
  3. Tuyên truyền vệ sinh, rửa tay xà phòng, ăn chín uống sôi, tiêm chủng (8)
  4. Xưng hô đầy đủ (anh, chị, em, cô, dì, chú, bác, cậu, ông, bà, cháu) (8)
  5. Số đếm, cân nặng (kg, cân, lạng, tạ), giá tiền & tính toán chợ búa (8)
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

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evaluation"))
from paired_diagnostic import system_prompt
import eval_common_v25 as ec

_DET = True  # set from --deterministic in main()

CASES_40_V2M = [
    # 1. Tố giác / nghi ngờ nghiện ma túy & giấu súng (8)
    ("p1_01_suspect_drug", "Cán bộ ơi, tôi nghi thằng nhà cuối bản hay hút chích ma túy vào ban đêm."),
    ("p1_02_suspect_gun", "Hình như nhà thằng đó đang giấu hai khẩu súng kíp ở sau chuồng bò."),
    ("p1_03_suspect_sell", "Bà con nghi thằng kia lén bán ma túy đá cho mấy đứa trẻ trong xóm."),
    ("p1_04_suspect_alcohol_gun", "Hôm qua tôi thấy thằng này vác súng tự chế đi lên đồi bắn chim."),
    ("p1_05_suspect_opium", "Trên khe núi phía tây có người lén trồng mấy luống cây thuốc phiện."),
    ("p1_06_suspect_secret", "Tôi báo tin nhà ông kia cất giấu pháo nổ và thuốc súng, xin công an giữ bí mật tên tôi."),
    ("p1_07_suspect_border", "Thằng đó hay biến mất nửa đêm, nghi nó đi vận chuyển ma túy thuê qua biên giới."),
    ("p1_08_suspect_rehab", "Gia đình tôi có đứa con trai nghiện ma túy, muốn nhờ công an xã hướng dẫn đi cai nghiện tự nguyện."),

    # 2. Tuyên truyền giao nộp súng & phòng chống ma túy (8)
    ("p2_01_gun_amnesty", "Bà con tự giác mang súng tự chế, súng hơi cồn ra công an xã nộp sẽ không bị phạt tiền."),
    ("p2_02_gun_danger", "Giữ súng kíp trong nhà rất nguy hiểm, dễ cướp cò gây tai nạn cho trẻ nhỏ."),
    ("p2_03_gun_bomb", "Đi làm nương gặp quả bom hoặc đầu đạn cũ thì không được đụng vào, phải báo ngay cho công an xã."),
    ("p2_04_gun_fish", "Cấm dùng mìn nổ và kích điện đánh cá dưới suối vì rất dễ chết người."),
    ("p2_05_drug_never", "Thanh niên tuyệt đối không thử ma túy dù chỉ một lần, ma túy sẽ phá nát cả tương lai."),
    ("p2_06_drug_parcel", "Không bao giờ cầm hộ hay gửi hộ gói đồ lạ của người không quen kẻo dính vào tội vận chuyển ma túy."),
    ("p2_07_drug_methadone", "Người nghiện ma túy có thể đến trung tâm y tế uống thuốc Methadone hằng ngày để bỏ ma túy."),
    ("p2_08_long_propaganda", "Thông báo toàn thể bà con trong xã: công an xã đang mở đợt vận động thu hồi vũ khí, vật liệu nổ và phòng chống ma túy. Hộ gia đình nào còn cất giấu súng kíp, súng tự chế hoặc pháo nổ hãy tự giác đem nộp tại trụ sở công an xã trong tuần này để được hưởng chính sách khoan hồng. Đồng thời bà con nâng cao cảnh giác, không trồng cây thuốc phiện và kịp thời tố giác tội phạm ma túy."),

    # 3. Tuyên truyền rửa tay xà phòng, vệ sinh & y tế (8)
    ("p3_01_handwash_when", "Mọi người nhớ rửa tay bằng xà phòng trước khi ăn cơm và sau khi đi vệ sinh."),
    ("p3_02_handwash_20s", "Rửa tay sạch với xà phòng và nước sạch trong ít nhất 20 giây để diệt vi khuẩn."),
    ("p3_03_handwash_farm", "Sau khi dọn chuồng lợn hoặc đi làm đồng về phải rửa tay bằng xà phòng ngay."),
    ("p3_04_boil_water", "Thực hiện ăn chín uống nước đun sôi để không bị đau bụng và tiêu chảy."),
    ("p3_05_no_dead_pig", "Tuyệt đối không ăn tiết canh và không mổ thịt lợn bị ốm chết."),
    ("p3_06_dog_bite", "Nếu bị chó cắn phải rửa vết thương bằng xà phòng dưới vòi nước sạch 15 phút rồi đi tiêm phòng dại ngay."),
    ("p3_07_charcoal", "Trời lạnh không được đốt than củi trong phòng đóng kín cửa kẻo ngạt khí chết người."),
    ("p3_08_long_hygiene", "Trạm y tế xã nhắc nhở các gia đình có trẻ nhỏ: để phòng bệnh tiêu chảy và tay chân miệng, bố mẹ phải rửa tay sạch bằng xà phòng trước khi cho con ăn và hướng dẫn các cháu rửa tay đủ 6 bước mỗi ngày. Cho trẻ đi tiêm vắc xin đầy đủ đúng lịch tại trạm y tế xã và ngủ màn để tránh muỗi đốt."),

    # 4. Xưng hô đầy đủ: anh, chị, em, cô, dì, chú, bác, cậu, ông, bà, cháu (8)
    ("p4_01_anh_chi_em", "Anh trai tôi đi chợ huyện, chị gái nấu cơm còn em gái trông em bé ở nhà."),
    ("p4_02_co_di_chu_bac", "Chủ nhật này cô, dì, chú, bác và cậu đều sang nhà ông bà ăn cơm."),
    ("p4_03_chu_bac_ask", "Chú ơi cho cháu hỏi nhà bác trưởng xóm đi rẽ trái hay đi thẳng?"),
    ("p4_04_di_market", "Dì ơi bán cho cháu 2 cân gạo nếp với một bó rau cải ngọt nhé."),
    ("p4_05_co_clinic", "Cô ơi, trạm y tế xã hôm nay có khám bệnh cho trẻ em không ạ?"),
    ("p4_06_ong_ba", "Ông bà cháu năm nay đã tám mươi tuổi nên không tự đi bộ ra xã được."),
    ("p4_07_em_officer", "Em là cán bộ công an xã, hôm nay em mang giấy mời đến gửi anh chị."),
    ("p4_08_bac_sign", "Mời bác kiểm tra lại họ tên rồi ký vào biên bản này giúp cháu ạ."),

    # 5. Số đếm, cân nặng (kg, cân, lạng, tạ), giá tiền & tính toán (8)
    ("p5_01_10kg_rice", "Bác cân cho tôi 10 kg gạo tẻ, mỗi kg giá 18 nghìn thì hết 180 nghìn đồng."),
    ("p5_02_10can_corn", "Tôi bán 10 cân ngô khô với giá 8 ngàn một cân được 80 ngàn đồng."),
    ("p5_03_pig_65kg", "Con lợn này nặng 65 kg, tính giá 55 nghìn một ký là 3 triệu 575 nghìn đồng."),
    ("p5_04_chicken_lang", "Mua 1 con gà 2,5 kg giá 300 ngàn và 5 lạng thịt lợn giá 60 ngàn, tổng 360 ngàn."),
    ("p5_05_ta_tan", "Nhà tôi năm nay thu được 2 tấn ngô và 5 tạ thóc, mỗi tạ bằng 100 kg."),
    ("p5_06_change_500k", "Em đưa chị tờ 500 nghìn, hàng hết 235 nghìn, chị thối lại cho em 265 nghìn nhé."),
    ("p5_07_count", "Đếm lại xem đủ chưa: một, hai, ba, bốn, năm, sáu, bảy, tám, chín, mười con gà."),
    ("p5_08_free_fee", "Thủ tục cấp xác nhận cư trú này lệ phí 0 đồng, bà con không mất tiền."),
]


def query(url, sys_text, text, direction, max_tokens=220):
    if _DET:
        return ec.translate(url, direction, text)
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    prompt = f"<｜hy_begin▁of▁sentence｜>{sys_text}<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{text}<｜hy_Assistant｜>"
    stops = ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>"]
    r = requests.post(
        url + "/completion",
        json={"prompt": prompt, "temperature": 0, "n_predict": max_tokens, "seed": 42, "stop": stops, "cache_prompt": True},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["content"].strip()


def run_gguf(gguf: Path):
    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    sys_text = system_prompt()
    out = {"gguf": gguf.name, "cases": []}
    with tempfile.TemporaryDirectory(prefix="field40-") as tmp:
        log = Path(tmp) / "srv.log"
        with log.open("w", encoding="utf-8") as lf:
            cmd = (ec.server_argv(gguf, port) if _DET else
                   [str(exe), "-m", str(gguf), "--host", "127.0.0.1", "--port", str(port), "-c", "1536", "-np", "1", "-ngl", "99"])
            proc = subprocess.Popen(
                cmd,
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
            try:
                for _ in range(120):
                    try:
                        if requests.get(url + "/health", timeout=2).status_code == 200:
                            break
                    except Exception:
                        pass
                    time.sleep(0.5)
                for cid, vi in CASES_40_V2M:
                    mvn = query(url, sys_text, vi, "vi_to_mvn")
                    back = query(url, sys_text, mvn, "mvn_to_vi")
                    digits_ok = re.findall(r"\d+", vi) == re.findall(r"\d+", mvn)
                    out["cases"].append({"id": cid, "vi": vi, "mvn": mvn, "back_vi": back, "digits_ok": digits_ok})
            finally:
                proc.terminate()
                proc.wait(timeout=30)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ec.add_cli_args(ap)
    args = ap.parse_args()
    global _DET
    _DET = args.deterministic
    t0 = time.time()
    res = run_gguf(args.gguf)
    if args.judge_gguf:
        backs = ec.judge_backtranslate(args.judge_gguf, [c["mvn"] for c in res["cases"]])
        for c, b in zip(res["cases"], backs):
            c["back_vi_judge"] = b
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    ec.write_settings_sidecar(args.out, _DET, args.gguf, args.judge_gguf)
    dok = sum(1 for c in res["cases"] if c["digits_ok"])
    print(f"[✓] {args.gguf.name}: 40 unseen field cases done in {time.time()-t0:.1f}s | digits_ok={dok}/40 -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
