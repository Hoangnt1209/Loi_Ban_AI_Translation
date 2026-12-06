#!/usr/bin/env python3
"""
Blind 100 Unseen NMT Audit Suite (V21+) — ZERO overlap with any training shard or the 548 existing test cases.
Covers all 8 core NMT quality criteria:
  - 25 Ultra-Short 1-3 word conversational turns (V->M + back_vi)
  - 25 Polarity / Antonym / Negation traps (V->M + back_vi)
  - 15 Multi-Sentence Long Paragraphs 40-90 words (V->M + back_vi)
  - 15 Numbers / Math / Dates / Entities / Modern Tech (V->M + back_vi)
  - 20 ASR-Noise / Multi-Dialect / Emergency M->V (M->V)
Runs automated hygiene gates: digits_ok, rpa_count, cjk_count, english_leak_count, antonym_collapse_count.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.request
from collections import Counter

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
LLAMA_SERVER = pathlib.Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")

SYS_PROMPT = (
    "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam "
    "(Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import eval_common_v25 as ec  # noqa: E402

_DET = True  # set from --deterministic in main()
CJK_THAI_RE = re.compile(r"[\u4e00-\u9fff\u0e00-\u0e7f]")
RPA_RE = re.compile(
    r"\b(?:yooj\s+yim|ntxuav|hlawv|raws\s+plab|niam\s+txiv|txiv\s+ntxawm|phauj|"
    r"nplaum|pheej\s+yig|hnyav|qub|khoom|tseg|qhov\s+trôngr|saz\s+pêz|saz\s+laug|rowng|charger)\b",
    re.I,
)
EN_LEAK_RE = re.compile(r"\b(?:the|and|for|with|this|that|please|hello|thank|village|charger|government)\b", re.I)
DIGITS_RE = re.compile(r"\d+(?:[.,]\d+)?")

VI_TO_MVN = [
    # --- A. 25 Ultra-Short (1-3 words) ---
    ("b01_short_morning", "Chào buổi sáng"),
    ("b02_short_goodnight", "Ngủ ngon nhé"),
    ("b03_short_goodbye", "Chào tạm biệt"),
    ("b04_short_careful", "Đi cẩn thận"),
    ("b05_short_wrong", "Không đúng"),
    ("b06_short_agree", "Đồng ý luôn"),
    ("b07_short_full", "No quá rồi"),
    ("b08_short_sleepy", "Buồn ngủ quá"),
    ("b09_short_very_tired", "Quá mệt rồi"),
    ("b10_short_very_healthy", "Rất khỏe mạnh"),
    ("b11_short_freezing", "Rét lắm rồi"),
    ("b12_short_boiling", "Nóng lắm rồi"),
    ("b13_short_stand", "Đứng dậy đi"),
    ("b14_short_come_in", "Vào đây đi"),
    ("b15_short_go_out", "Ra ngoài đi"),
    ("b16_short_slow_down", "Đi chậm thôi"),
    ("b17_short_wait_me", "Đợi tôi với"),
    ("b18_short_finished", "Xong hết rồi"),
    ("b19_short_give_up", "Thôi chịu thua"),
    ("b20_short_how_many", "Mấy người vậy?"),
    ("b21_short_whose", "Của ai đấy?"),
    ("b22_short_how_much", "Giá bao nhiêu?"),
    ("b23_short_cheap", "Rẻ thế nhỉ!"),
    ("b24_short_expensive", "Đắt quá trời!"),
    ("b25_short_pain", "Đau đầu quá"),

    # --- B. 25 Polarity / Antonym / Direction / Negation Traps ---
    ("b26_right_not_left", "Qua cầu treo thì rẽ phải, tuyệt đối không rẽ trái."),
    ("b27_west_not_east", "Khe suối sạt lở nằm ở phía tây xóm, không phải phía đông."),
    ("b28_open_not_closed", "Trạm y tế sáng nay mở cửa bình thường, không đóng cửa."),
    ("b29_sell_not_buy", "Hôm nay nhà tôi mang lợn ra chợ bán chứ không mua."),
    ("b30_exp_not_cheap", "Chiếc chăn bông này đắt lắm, không rẻ như chợ huyện."),
    ("b31_short_not_surplus", "Đếm tiền xong tôi bị thiếu 40 nghìn, không hề thừa."),
    ("b32_duck_not_chicken", "Bán cho tôi 2 con vịt béo, không lấy thịt gà."),
    ("b33_beef_not_pork", "Hôm nay tôi mua 1 cân thịt bò, không mua thịt lợn."),
    ("b34_after_not_before", "Phải uống thuốc này sau bữa ăn, không uống trước khi ăn."),
    ("b35_never_drink_drive", "Đã uống rượu thì tuyệt đối không điều khiển xe máy."),
    ("b36_no_stranger_open", "Ban đêm nếu không phải người nhà thì tuyệt đối không mở cửa."),
    ("b37_no_scold_fight", "Có tranh chấp ranh giới thì hòa giải, không chửi bới hay đánh nhau."),
    ("b38_secret_logging", "Trên đỉnh núi phía tây có người lén chặt gỗ rừng phòng hộ."),
    ("b39_forbid_poppy", "Pháp luật nghiêm cấm, không cho phép trồng cây thuốc phiện."),
    ("b40_new_not_old", "Đây là sổ hộ khẩu mới, không phải cuốn sổ cũ rách."),
    ("b41_heavy_not_light", "Bao ngô này nặng 45 cân, không nhẹ đâu."),
    ("b42_dry_not_wet", "Thu rơm khô cất vào kho trước khi trời mưa làm ướt."),
    ("b43_turn_off_light", "Ra khỏi nhà văn hóa nhớ tắt điện, đừng để bật suốt đêm."),
    ("b44_not_sick_anymore", "Cháu bé đã hết sốt và ăn no rồi, không còn mệt nữa."),
    ("b45_no_fee_vneid", "Cài đặt VNeID mức 2 hoàn toàn miễn phí, không thu một đồng nào."),
    ("b46_handwash_soap", "Bố mẹ phải rửa tay bằng xà phòng để phòng bệnh tiêu chảy."),
    ("b47_no_charcoal_room", "Trời rét tuyệt đối không đốt than củi trong phòng đóng kín cửa."),
    ("b48_snake_left_leg", "Bị rắn cắn ở chân trái thì ngồi yên, không chạy để buộc garô ngay."),
    ("b49_rice_sticky_plain", "Cho cháu mua 3 cân gạo nếp và 5 cân gạo tẻ nhé cô."),
    ("b50_easy_slippery", "Đường đèo dốc trời mưa trơn lắm, rất dễ bị ngã xe."),

    # --- C. 15 Numbers / Math / Weekdays / Tech ---
    ("b51_weekday_sat", "Tôi vay chú 350 nghìn, sáng thứ bảy tôi mang trả đủ."),
    ("b52_weekday_sun", "Chủ nhật tuần này lúc 8 giờ sáng mời bà con họp xóm."),
    ("b53_phone_num", "Số điện thoại trực ban công an xã là 0987 654 321."),
    ("b54_plate_num", "Xe tải biển số 11C-045.89 bị hỏng máy trên đèo."),
    ("b55_math_change", "Tôi đưa bác tờ 500 nghìn, mua hàng hết 185 nghìn, bác thối lại 315 nghìn."),
    ("b56_math_millions", "Bán 2 con bò được 28 triệu 500 nghìn đồng, gửi ngân hàng 20 triệu."),
    ("b57_pct_discount", "Cửa hàng giảm giá 20% phân bón, còn 240 nghìn một bao."),
    ("b58_temp_decimal", "Nhiệt độ cơ thể cháu là 38,6 độ, cần uống thuốc hạ sốt ngay."),
    ("b59_battery_charger", "Pin điện thoại chỉ còn 4%, anh cho tôi cắm nhờ cục sạc một tý."),
    ("b60_ai_offline", "Ứng dụng AI này dịch tiếng Việt sang tiếng Mông ngoại tuyến không cần mạng."),
    ("b61_qr_card", "Bác quét mã QR trên bảng này để chuyển khoản hoặc quẹt thẻ ngân hàng."),
    ("b62_zalo_photo", "Kết bạn Zalo với cán bộ xã để gửi ảnh chụp căn cước công dân."),
    ("b63_otp_warning", "Tuyệt đối không đọc mã OTP gồm 6 chữ số cho người lạ qua điện thoại."),
    ("b64_time_window", "Tổ lưu động làm việc từ 7 giờ 30 sáng đến 16 giờ 45 chiều thứ tư."),
    ("b65_age_limit", "Trẻ em dưới 6 tuổi được khám chữa bệnh miễn phí bằng thẻ bảo hiểm y tế."),

    # --- D. 15 Multi-Sentence Long Paragraphs ---
    ("b66_long_storm", "Thông báo khẩn tới bà con các bản vùng thấp: tối nay dự báo có mưa lớn kèm gió giật mạnh và nguy cơ lũ quét. Các hộ gần khe suối cần di dời ngay người già, trẻ nhỏ và gia súc lên nhà văn hóa trước 20 giờ. Tuyệt đối không lội qua suối khi nước dâng cao."),
    ("b67_long_burn", "Khi gặp người bị bỏng nước sôi, phải dội ngay nước mát sạch lên vết bỏng trong 15 phút để làm dịu. Tuyệt đối không bôi nước mắm hay kem đánh răng lên vết bỏng vì rất dễ gây nhiễm trùng, sau đó đưa ngay đến trạm y tế xã."),
    ("b68_long_winter", "Mùa đông năm nay trời rét đậm xuống dưới 6 độ, bà con nhớ che chắn chuồng trâu bò kín gió, đốt củi sưởi ấm vào ban đêm và dự trữ đủ rơm khô. Không thả rông trâu bò lên rừng kẻo trâu bò bị chết cóng."),
    ("b69_long_traffic", "Công an xã nhắc nhở bà con đi xe máy phải đội mũ bảo hiểm cài quai đúng quy định, mang theo giấy phép lái xe hạng A1 và đăng ký xe. Không chở quá 2 người và không phóng nhanh vượt ẩu trên đường đèo dốc kẻo gây tai nạn."),
    ("b70_long_scam", "Cảnh báo thủ đoạn lừa đảo qua mạng xã hội: kẻ gian giả danh nhân viên ngân hàng gọi điện báo khóa tài khoản rồi yêu cầu bấm vào đường link lạ trên Zalo và đọc mã OTP. Bà con tuyệt đối không làm theo và báo ngay cho công an xã."),
    ("b71_long_border", "Cảnh báo lừa đảo việc nhẹ lương cao qua biên giới: nhiều thanh niên bị rủ rê đi làm lương 35 triệu mỗi tháng nhưng thực tế bị thu giữ giấy tờ và ép làm việc trái phép. Gia đình cần nhắc nhở con em không tin lời người lạ trên Facebook."),
    ("b72_long_market", "Sáng nay tôi mang 40 cân ngô ra chợ bán giá 8 nghìn một cân thu được 320 nghìn đồng. Sau đó tôi mua 1 con gà 2 cân giá 220 nghìn và 2 bao muối hết 40 nghìn, còn thừa đúng 60 nghìn đồng mang về cho vợ."),
    ("b73_long_vaccine", "Trạm y tế xã thông báo ngày 15 tháng 11 tổ chức tiêm vắc xin phòng bệnh miễn phí cho trẻ em từ 12 tháng đến 5 tuổi. Bố mẹ nhớ mang sổ tiêm chủng đến trạm từ 8 giờ sáng và cho cháu ăn no trước khi đi tiêm."),
    ("b74_long_theft", "Tôi tên là Hoàng Văn Sùng ở xóm Lũng Nặm. Khoảng 2 giờ sáng nay tôi nghe tiếng chó sủa dữ dội nên cầm đèn pin chạy ra chuồng kiểm tra thì thấy khóa cửa bị phá, mất 1 con trâu đực và 1 xe máy biển số 11B1-789.12."),
    ("b75_long_gun", "Công an xã đang mở đợt vận động thu hồi vũ khí và vật liệu nổ. Hộ gia đình nào còn cất giấu súng kíp, súng tự chế hoặc pháo nổ hãy tự giác đem nộp tại trụ sở công an xã trước ngày 25 tháng 12 để không bị xử phạt."),
    ("b76_long_land", "Nếu hai gia đình có tranh chấp ranh giới đất nương thì cần giữ bình tĩnh, không chửi bới hay đánh nhau. Hãy báo ngay trưởng xóm và công an xã đến đo đạc thực địa và lập biên bản hòa giải đúng pháp luật."),
    ("b77_long_hygiene", "Để phòng bệnh tiêu chảy và tay chân miệng cho trẻ nhỏ, bố mẹ phải rửa tay sạch bằng xà phòng trước khi cho con ăn và sau khi đi vệ sinh. Thực hiện ăn chín uống nước đun sôi và ngủ màn để tránh muỗi đốt."),
    ("b78_long_vneid", "Thông báo lịch hỗ trợ lưu động: thứ năm tuần này từ 8 giờ sáng đến 16 giờ chiều, công an xã xuống nhà văn hóa xóm Đông Sằng hỗ trợ kích hoạt VNeID mức 2 và tích hợp bảo hiểm y tế. Bà con mang theo CCCD gắn chíp và điện thoại có sim chính chủ."),
    ("b79_long_fire", "Mùa khô hanh kéo dài có gió to, bà con các xóm gần rừng phòng hộ tuyệt đối không đốt nương rẫy và không mang bật lửa vào rừng. Nếu phát hiện đám cháy phải hô hoán và báo ngay cho trưởng xóm cùng công an xã."),
    ("b80_long_guest", "Nhà anh có người thân hoặc khách từ tỉnh khác đến ngủ lại qua đêm thì phải mang căn cước công dân lên công an xã khai báo tạm trú. Nếu con cái đi làm ăn xa trên 3 tháng cũng nhớ báo tạm vắng đầy đủ."),
]

MVN_TO_VI = [
    ("bm81_short_tired", "Txơưk mêt njiv lơưv!"),
    ("bm82_short_cold", "No njiv!"),
    ("bm83_short_bye", "Muk jông nar!"),
    ("bm84_short_giveup", "Tsik tâu lơưv, cur tsik pâuz uô đuô."),
    ("bm85_short_cheap", "Luz tsơưv no phênhx zis njiv, tsik kiv."),
    ("bm86_left_right", "Muk txos tuk qox côx qơưx saz lâus, tsik qơưx saz xik."),
    ("bm87_east_west", "Khor cuz jôngr nhoz saz hnuz pôngz, tsik zos saz hnuz tuôx."),
    ("bm88_closed_open", "Trạm y tế hnuz no khuôv trôngx vas lơưv, tsik kriz."),
    ("bm89_cb_dialect_1", "Pêv puôk mul khư hnuz no zưv nqaz caz?"),
    ("bm90_cb_dialect_2", "Tix lâus puôk mul khư tas cik ntơưl tsik?"),
    ("bm91_cb_dialect_3", "Cax nhaz luz jos tưs, cur tuôx xưv cax."),
    ("bm92_asr_nodiac_1", "tas cik ntourl zik xour cur muk don cong an xa uo can cuoc cong dan"),
    ("bm93_asr_nodiac_2", "nak hmo muox nenhs txour nkag haur nkuoj dar plox 2 tuk tur lauk"),
    ("bm94_asr_nodiac_3", "cur tuk me nhuov cuz tauz hau 39 do txix nak hmo thov paz hu tram y te"),
    ("bm95_asr_nodiac_4", "muox nenhs txour hu xor tongx thor cur shor ma otp ngan hang cur tsik ntouv"),
    ("bm96_asr_nodiac_5", "hnuz no cur muos 20 cir pox couv pir 9 cxenhz iz cir tau 180 cxenhz"),
    ("bm97_weekday_sat", "Cur qiv côx 250 cxênhz, hnuz thứ bảy cur tror thêv txâuk."),
    ("bm98_ai_app", "Ứng dụng AI no dịch luk Hmôngz ngoại tuyến tsik tsuv mạng."),
    ("bm99_firstaid_long", "Thâuv mê nhuôv trâus cuz đêx cuz tsuv tav sim zôngv đêx no huv ntxuôr sâuv khor cuz hâur 15 phút chiê txo cuz. Tuyệt đối tsik txhoz bôi kem đánh răng lok sik nước mắm sâuv khor cuz viv zôngx ziv uô trâu nhiễm trùng, đhau co co tav sim muk trạm y tế."),
    ("bm100_police_long", "Công an xã pâuk trâu pox nhuôs jok Co Pheo: tsik txhoz hâuk chơưr lơưv tsav xe máy, tsik txhoz siz cêr lok sik siz ntâuk, muôx kror đaz tsi tsuv pâuk tav sim trâu công an xã."),
]


def digits_multiset(s: str) -> Counter:
    s2 = re.sub(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b", r"\1\2\3", s)
    s2 = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s2)
    return Counter(DIGITS_RE.findall(s2))


def chat_call(port: int, direction: str, text: str, max_tokens: int = 220) -> str:
    if _DET:
        # V25 canonical: /completion + exact student template, no repeat penalty, cache_prompt false
        return ec.translate(f"http://127.0.0.1:{port}", direction, text)
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    payload = json.dumps({
        "messages": [
            {"role": "system", "content": SYS_PROMPT},
            {"role": "user", "content": f"{inst}\n{text}"},
        ],
        "temperature": 0.0,
        "max_tokens": max_tokens,
        "repeat_penalty": 1.12,
    }).encode("utf-8")
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        d = json.loads(resp.read().decode("utf-8"))
        return d["choices"][0]["message"]["content"].strip()


def wait_server(port: int, timeout: int = 90):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("llama-server failed to start")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8091)
    ec.add_cli_args(ap)
    args = ap.parse_args()
    global _DET
    _DET = args.deterministic

    cmd = (ec.server_argv(args.gguf, args.port) if _DET else
           [str(LLAMA_SERVER), "-m", args.gguf, "--port", str(args.port), "-ngl", "99", "-c", "2048", "--jinja"])
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    t0 = time.perf_counter()
    try:
        wait_server(args.port, timeout=180 if _DET else 90)
        v2m_res = []
        rpa_cnt = cjk_cnt = en_cnt = dig_ok = collapse_cnt = 0
        for cid, vi in VI_TO_MVN:
            mvn = chat_call(args.port, "vi_to_mvn", vi, max_tokens=240)
            back = chat_call(args.port, "mvn_to_vi", mvn, max_tokens=240)
            dok = digits_multiset(vi) == digits_multiset(mvn)
            if dok:
                dig_ok += 1
            rpa = RPA_RE.findall(mvn)
            cjk = bool(CJK_THAI_RE.search(mvn) or CJK_THAI_RE.search(back))
            en = bool(EN_LEAK_RE.search(mvn) or EN_LEAK_RE.search(back))
            # Check antonym collapse
            col = (
                ("trái" in vi.lower() and "phải" in vi.lower() and (mvn.lower().count("saz xik") >= 2 or mvn.lower().count("saz lâus") >= 2))
                or ("đông" in vi.lower() and "tây" in vi.lower() and (mvn.lower().count("saz hnuz tuôx") >= 2 or mvn.lower().count("saz hnuz pôngz") >= 2))
                or ("chửi bới" in vi.lower() and "đánh nhau" in vi.lower() and mvn.lower().count("siz ntâuk") >= 2)
            )
            if rpa: rpa_cnt += 1
            if cjk: cjk_cnt += 1
            if en: en_cnt += 1
            if col: collapse_cnt += 1
            v2m_res.append({
                "id": cid, "vi": vi, "mvn": mvn, "back_vi": back,
                "digits_ok": dok, "rpa": rpa, "cjk": cjk, "en": en, "collapse": col,
            })

        m2v_res = []
        for cid, mvn in MVN_TO_VI:
            vi = chat_call(args.port, "mvn_to_vi", mvn, max_tokens=240)
            cjk = bool(CJK_THAI_RE.search(vi))
            en = bool(EN_LEAK_RE.search(vi))
            if cjk: cjk_cnt += 1
            if en: en_cnt += 1
            m2v_res.append({"id": cid, "mvn": mvn, "vi": vi, "cjk": cjk, "en": en})

        if args.judge_gguf:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except Exception:
                proc.kill()
            backs = ec.judge_backtranslate(args.judge_gguf, [r["mvn"] for r in v2m_res])
            for r, b in zip(v2m_res, backs):
                r["back_vi_judge"] = b
        out = {
            "gguf": pathlib.Path(args.gguf).name,
            "elapsed_sec": round(time.perf_counter() - t0, 1),
            "summary": {
                "digits_ok": f"{dig_ok}/{len(VI_TO_MVN)}",
                "rpa_cases": rpa_cnt,
                "cjk_cases": cjk_cnt,
                "en_leak_cases": en_cnt,
                "antonym_collapse_cases": collapse_cnt,
            },
            "vi_to_mvn": v2m_res,
            "mvn_to_vi": m2v_res,
        }
        pathlib.Path(args.out).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        ec.write_settings_sidecar(args.out, _DET, args.gguf, args.judge_gguf)
        print(f"[✓] Blind 100 done in {out['elapsed_sec']}s | {out['summary']} -> {args.out}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
