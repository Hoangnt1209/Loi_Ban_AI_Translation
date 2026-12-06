#!/usr/bin/env python3
"""
80-Sentence Comprehensive Red-Team Stress Test for HY-MT1.5-1.8B V9.1-Soup Q5_K_M (1.21 GiB).
Systematically probes 8 real-world edge-case categories BEFORE V10 overnight training:
  1. Ultra-short 1-3 word & slang greetings (12)
  2. Numbers, phone numbers, license plates, dates, math, prices (10)
  3. Negations, prohibitions, & polarity traps (10)
  4. Medical emergencies, dosage, injuries, maternity (8)
  5. Police, traffic/alcohol, domestic violence, land disputes, legal docs (10)
  6. Ultra-long multi-sentence 40-60 word passages (5)
  7. Tech / QR / Zalo / Facebook / WiFi / battery everyday code-switching (5)
  8. Tricky MVN -> VI: proper names + tsêr, ASR dropped tones, Northeast dialect, ultra-short MVN (20)
"""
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

VI_TO_MVN_60 = [
    # 1. Ultra-short & slang (12)
    ("c1_01_lo", "Lô"),
    ("c1_02_alo", "Alo?"),
    ("c1_03_u", "Ừ"),
    ("c1_04_khong", "Không"),
    ("c1_05_xinchao", "Xin chào"),
    ("c1_06_camon", "Cảm ơn nhiều"),
    ("c1_07_xinloi", "Xin lỗi nhé"),
    ("c1_08_doity", "Đợi tý"),
    ("c1_09_maygio", "Mấy giờ?"),
    ("c1_10_baotien", "Bao tiền?"),
    ("c1_11_chiuroi", "Chịu rồi"),
    ("c1_12_okluon", "Ok luôn"),

    # 2. Numbers, phone, plate, dates, math (10)
    ("c2_01_phone", "Số điện thoại của tôi là 0912 345 678."),
    ("c2_02_plate", "Biển số xe máy là 11B1-456.78."),
    ("c2_03_dob", "Sinh ngày 15 tháng 8 năm 1995."),
    ("c2_04_math", "Tổng cộng 3kg gạo 60 ngàn và 2kg thịt 240 ngàn là 300 ngàn."),
    ("c2_05_discount", "Giảm giá 15% còn 170 ngàn đồng."),
    ("c2_06_timerange", "Từ 7 giờ 15 sáng đến 4 giờ 45 chiều."),
    ("c2_07_address", "Số nhà 24 tổ 3 thị trấn Quảng Uyên."),
    ("c2_08_transfer", "Chuyển khoản 1 triệu 500 nghìn đồng."),
    ("c2_09_debt", "Nợ cũ 450 nghìn cộng thêm 150 nghìn là 600 nghìn."),
    ("c2_10_free_under6", "Trẻ em dưới 6 tuổi được khám miễn phí."),

    # 3. Negations & polarity traps (10)
    ("c3_01_no_alc_med", "Không được uống rượu trước khi uống thuốc này."),
    ("c3_02_no_open", "Nếu không phải người quen thì tuyệt đối không mở cửa."),
    ("c3_03_never_signed", "Tôi chưa từng ký vào tờ giấy này."),
    ("c3_04_no_leave", "Anh không được tự ý bỏ đi khỏi nơi cư trú."),
    ("c3_05_no_otp_police", "Đừng bao giờ đưa mã OTP cho bất kỳ ai kể cả người tự xưng công an."),
    ("c3_06_not_thief", "Không phải tôi lấy trộm, tôi chỉ đi ngang qua thôi."),
    ("c3_07_no_meeting", "Hôm nay không họp, dời sang sáng thứ sáu."),
    ("c3_08_not_broken", "Đứa bé không bị gãy xương, chỉ bị bong gân nhẹ thôi."),
    ("c3_09_if_no_rain", "Nếu trời không mưa thì ngày mai mới đi làm đường."),
    ("c3_10_no_lighter", "Cấm tuyệt đối không mang bật lửa vào rừng."),

    # 4. Medical emergencies & dosage (8)
    ("c4_01_head_bleed", "Bà cụ bị ngã đập đầu chảy nhiều máu, gọi xe cấp cứu ngay!"),
    ("c4_02_labor", "Vợ tôi sắp đẻ rồi, đau bụng dữ dội từ nửa đêm."),
    ("c4_03_dosage", "Uống mỗi lần 2 viên sau ăn, ngày uống 3 lần, không uống lúc đói."),
    ("c4_04_snake", "Anh bị rắn cắn ở chân phải, ngồi yên đừng chạy để buộc garô."),
    ("c4_05_allergy", "Cháu bị dị ứng nổi mẩn đỏ khắp người sau khi ăn nấm rừng."),
    ("c4_06_xray", "Đưa bác đi chụp X-quang và xét nghiệm máu ở bệnh viện tỉnh."),
    ("c4_07_poison", "Người bị ngộ độc thuốc trừ sâu phải đưa đi rửa ruột gấp."),
    ("c4_08_cough_blood", "Con tôi bị ho ra máu kéo dài cả tuần nay."),

    # 5. Police, traffic, domestic violence, land, legal (10)
    ("c5_01_license", "Anh có giấy phép lái xe hạng A1 và giấy đăng ký xe không?"),
    ("c5_02_dom_viol", "Chồng tôi hay uống rượu về đánh vợ con, nhờ công an xã can thiệp."),
    ("c5_03_land_5m", "Họ lấn chiếm sang đất nương nhà tôi hơn 5 mét từ năm ngoái."),
    ("c5_04_lost_wallet", "Tôi bị mất ví trong đó có CCCD, thẻ ngân hàng và 2 triệu tiền mặt."),
    ("c5_05_gun_deadline", "Bà con có súng kíp cất trong rừng thì đem nộp trước ngày 30 tháng 12."),
    ("c5_06_drug_poss", "Đối tượng này có hành vi tàng trữ trái phép chất ma túy."),
    ("c5_07_witness", "Mời người làm chứng trình bày trung thực những gì đã nhìn thấy."),
    ("c5_08_truck_flip", "Xe tải bị lật ở khúc cua đèo Mã Phục, đường đang tắc không đi qua được."),
    ("c5_09_breathalyzer", "Đề nghị anh thổi vào máy đo nồng độ cồn."),
    ("c5_10_under18_moto", "Trẻ em chưa đủ 18 tuổi không được điều khiển xe máy trên 50 phân khối."),

    # 6. Ultra-long multi-sentence passages (5)
    ("c6_01_long_notice", "Kính gửi bà con xóm Lũng Gà và xóm Lũng Luông: sáng mai đúng 8 giờ 00, tổ công tác công an xã sẽ mang máy tính xuống nhà văn hóa để hỗ trợ làm căn cước công dân và cài đặt VNeID mức 2 miễn phí. Các hộ gia đình có người già hoặc người khuyết tật không đi lại được hãy báo trưởng xóm để cán bộ đến tận nhà làm giúp."),
    ("c6_02_long_theft", "Tôi tên là Lý Văn Páo ở xóm Đông Sằng. Khoảng 3 giờ sáng hôm nay tôi nghe tiếng chó sủa lớn nên cầm đèn pin chạy ra chuồng kiểm tra thì thấy cửa chuồng bị phá khóa, mất 2 con lợn nái nặng khoảng 80kg mỗi con và 1 chiếc xe máy Honda màu đỏ biển số 11K1-234.56 dựng ngoài sân."),
    ("c6_03_long_doctor", "Bác nhớ cho cháu uống gói thuốc hạ sốt này mỗi khi sốt trên 38,5 độ, cách nhau ít nhất 6 tiếng một lần. Đồng thời lau mát bằng khăn ấm ở trán và nách, tuyệt đối không chườm nước đá lạnh. Nếu cháu co giật hoặc khó thở thì phải gọi ngay số cấp cứu 115 hoặc đưa thẳng ra trung tâm y tế huyện."),
    ("c6_04_long_market", "Hôm qua tôi đi chợ phiên từ 5 giờ sáng bán được 50 cân ngô giá 8 ngàn một cân được 400 ngàn đồng. Sau đó tôi mua 2 cân thịt lợn hết 220 ngàn, 1 chai nước mắm 35 ngàn và 1 đôi dép cho con 65 ngàn, còn thừa đúng 80 ngàn đồng mang về."),
    ("c6_05_long_border", "Gần đây có nhiều tài khoản mạng xã hội đăng tin tuyển người đi làm việc nhẹ lương 25 triệu đồng một tháng ở nước ngoài nhưng thực chất là lừa bán qua biên giới. Công an xã khuyến cáo thanh niên trong bản muốn đi làm công ty thì phải liên hệ trung tâm giới thiệu việc làm của tỉnh, tuyệt đối không đi theo người lạ."),

    # 7. Tech / QR / Zalo / Facebook / WiFi (5)
    ("c7_01_qr", "Quét mã QR để chuyển khoản ngân hàng hoặc quẹt thẻ."),
    ("c7_02_zalo", "Kết bạn Zalo với tôi để tôi gửi ảnh chụp giấy tờ qua cho."),
    ("c7_03_fb_link", "Bấm vào đường link lạ trên Facebook là bị mất hết tiền trong tài khoản."),
    ("c7_04_charger", "Điện thoại hết pin rồi, cho tôi mượn cục sạc một chút."),
    ("c7_05_wifi", "Wifi ở nhà văn hóa mật khẩu là gì vậy anh?"),
]

MVN_TO_VI_20 = [
    # Ultra-short MVN
    ("m8_01_thanks", "Uô tsâuk ntâu!"),
    ("m8_02_dontknow", "Cur tsik pâuz."),
    ("m8_03_price", "Pir pêk tsơưs nhiêx?"),
    ("m8_04_go", "Muk lơưv nar!"),
    ("m8_05_wait", "Tos cur iz ntuk."),
    # Names + tsêr traps
    ("m8_06_name_bao", "Tix lâus Giàng A Báo tsêr nhoz hâu jok."),
    ("m8_07_name_cua", "Zơưx Thào A Của tsêr muôx 3 tuk tur thiêz 5 tuk buô."),
    # Chicken / pork / medical MVN
    ("m8_08_chicken", "Iz cir nqaz kêiz hnuz no muôs 120 cxênhz đeiv."),
    ("m8_09_fever", "Cur tuk mê nhuôv cuz tâuz hâu 39 độ txix nak hmo."),
    ("m8_10_not_believe", "Nưk hais zos công an thor xa nhiêx, cur tsik ntơưv."),
    # ASR-like noisy / lowercase / dropped tones
    ("m8_11_asr_cccd", "tas cik ntourl cur muk xa uo can cuoc cong dan"),
    ("m8_12_asr_theft", "nak hmo tser cur nhoz jok lung ga traus nenhs niex 2 tuk tur"),
    ("m8_13_asr_help", "cur tuk tuz moz plaz lox thov paz hu tram y te"),
    ("m8_14_asr_tamtru", "hnuz no tser cur muox nenhs txeik tuox nhoz cur lok khai bao tam tru"),
    ("m8_15_asr_gun", "cur xar muk don cong an giao nop iz luz sung tu che"),
    # Northeast dialect (Cao Bằng / Tuyên Quang)
    ("m8_16_dl_who", "Yuôr cax bê hu uô châus?"),
    ("m8_17_dl_visit", "Pêz mul shuôk txir pêv ntơưv jok bên kia."),
    ("m8_18_dl_tea", "Pêv txêr puôk chas yuôx tsêx ntơưv đrôngr?"),
    ("m8_19_dl_market", "Niêv lâul mul khư zưv nqaz buô thiêz ntêk tror lok."),
    # Long MVN paragraph
    ("m8_20_long_mvn", "Tas cik ntơưl zik xơưr, mời chor đại biểu thiêz pox nhuôs jok Lũng Luông tuôx tsêr vênhx huôv họp bàn lok cêr phax tar tơưs har jôngr cheix ntux kruôr thiêz cài đặt định danh điện tử VNeID mức oz."),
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


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--gguf",
        type=Path,
        default=ROOT / "qwen25_hmong_mvn_package" / "models" / "gguf" / "hmong-hy-mt1.5-1.8b-v9.1-soup-q5_k_m.gguf",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=ROOT / "evaluation" / "daily_qa_round" / "redteam_stress_80.json",
    )
    ec.add_cli_args(ap)
    args = ap.parse_args()
    global _DET
    _DET = args.deterministic
    gguf = args.gguf
    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    sys_text = system_prompt()

    out = {"gguf": gguf.name, "vi_to_mvn": [], "mvn_to_vi": []}
    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="redteam80-") as tmp:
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

                for cid, vi in VI_TO_MVN_60:
                    mvn = query(url, sys_text, vi, "vi_to_mvn", max_tokens=220)
                    back = query(url, sys_text, mvn, "mvn_to_vi", max_tokens=220)
                    digits_ok = re.findall(r"\d+", vi) == re.findall(r"\d+", mvn)
                    out["vi_to_mvn"].append({"id": cid, "vi": vi, "mvn": mvn, "back_vi": back, "digits_ok": digits_ok})

                for cid, mvn in MVN_TO_VI_20:
                    vi = query(url, sys_text, mvn, "mvn_to_vi", max_tokens=220)
                    out["mvn_to_vi"].append({"id": cid, "mvn": mvn, "vi": vi})
            finally:
                proc.terminate()
                proc.wait(timeout=30)

    if args.judge_gguf:
        backs = ec.judge_backtranslate(args.judge_gguf, [r["mvn"] for r in out["vi_to_mvn"]])
        for r, b in zip(out["vi_to_mvn"], backs):
            r["back_vi_judge"] = b
    out_p = args.out
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    ec.write_settings_sidecar(out_p, _DET, gguf, args.judge_gguf)
    print(f"[✓] Completed 80-sentence Red-Team Stress Test in {time.time()-t0:.1f}s -> {out_p}", flush=True)


if __name__ == "__main__":
    main()
