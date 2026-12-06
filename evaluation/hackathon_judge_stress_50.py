#!/usr/bin/env python3
"""
Hackathon Judge Live Stress Test (50 completely UNSEEN cases — NEVER in any training set!):
Designed to simulate the toughest unscripted live judge probes:
  - 20 Ultra-Short 1-3 word probes (greetings, yes/no, slang, questions, states)
  - 15 Polarity / Antonym / Direction / Animal / Number reversal traps
  - 10 Multi-Sentence Long Paragraphs (police, medical, scam, market math, weather)
  -  5 Noisy ASR & Cao Bang Dialect M->V probes
"""
import argparse, json, re, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evaluation"))
import eval_common_v25 as ec  # noqa: E402

_DET = True  # set from --deterministic in main()
LLAMA_SERVER = Path(r"C:\Users\Admin\AppData\Local\Temp\monglink-llama-server-b12816\llama-server.exe")

HY_SYS = "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."

VI_TO_MVN = [
    # === A. 20 Ultra-Short 1-3 Word Judge Probes ===
    ("h01_hi", "Chào bạn"),
    ("h02_bye", "Tạm biệt"),
    ("h03_see_you", "Hẹn gặp lại"),
    ("h04_yes", "Đúng rồi"),
    ("h05_no_way", "Không được"),
    ("h06_hungry", "Đói bụng rồi"),
    ("h07_thirsty", "Khát nước quá"),
    ("h08_tired", "Mệt quá rồi"),
    ("h09_cold", "Lạnh quá"),
    ("h10_hot", "Nóng quá"),
    ("h11_who", "Ai đấy?"),
    ("h12_where", "Ở đâu vậy?"),
    ("h13_when", "Khi nào?"),
    ("h14_why", "Tại sao?"),
    ("h15_what", "Cái gì vậy?"),
    ("h16_sit", "Mời ngồi xuống"),
    ("h17_stop", "Dừng lại ngay!"),
    ("h18_hurry", "Nhanh lên nào"),
    ("h19_done", "Làm xong rồi"),
    ("h20_not_yet", "Vẫn chưa xong"),

    # === B. 15 Polarity / Antonym / Number / Animal Traps ===
    ("h21_left_not_right", "Đi đến ngã ba thì rẽ trái, không rẽ phải."),
    ("h22_buy_not_sell", "Hôm nay tôi đi mua thóc chứ không phải đi bán thóc."),
    ("h23_cheap_not_exp", "Cái áo này rẻ lắm, không đắt đâu."),
    ("h24_surplus_not_short", "Trả tiền xong tôi còn thừa 35 nghìn, không bị thiếu."),
    ("h25_closed_not_open", "Ủy ban xã hôm nay đóng cửa rồi, không mở cửa đâu."),
    ("h26_chicken_not_pork", "Tôi muốn mua 2 cân thịt gà, không lấy thịt lợn."),
    ("h27_no_alcohol", "Lái xe máy thì không được uống một giọt rượu nào."),
    ("h28_east_not_west", "Đám cháy rừng ở sườn núi phía đông, không phải phía tây."),
    ("h29_before_not_after", "Phải rửa tay trước khi ăn, đừng để ăn xong mới rửa."),
    ("h30_borrow_return", "Tôi mượn bác 200 nghìn, thứ bảy tôi trả đủ."),
    ("h31_fever_drop", "Cháu đã hạ sốt xuống 37 độ rồi, không còn sốt cao nữa."),
    ("h32_free_no_fee", "Làm định danh điện tử VNeID hoàn toàn miễn phí, không thu tiền."),
    ("h33_no_fire", "Tuyệt đối không đốt nương khi trời có gió to."),
    ("h34_phone_charge", "Pin điện thoại còn 5%, cho tôi cắm nhờ cục sạc một tý."),
    ("h35_ai_app", "Ứng dụng AI này dịch tiếng Mông ngoại tuyến không cần mạng."),

    # === C. 10 Multi-Sentence Long Paragraphs ===
    ("h36_long_flood", "Cảnh báo khẩn cấp tới bà con các xóm vùng thấp: đêm nay dự báo có mưa rất to kèm nguy cơ lũ quét và sạt lở đất. Các hộ sống gần khe suối cần di dời ngay người già, trẻ nhỏ và gia súc lên nhà văn hóa xóm trước 19 giờ tối nay. Tuyệt đối không đi qua ngầm tràn khi nước chảy xiết."),
    ("h37_long_vneid", "Thông báo lịch hỗ trợ lưu động: thứ tư tuần này từ 7 giờ 30 sáng đến 16 giờ 30 chiều, công an xã sẽ xuống xóm Co Pheo hỗ trợ bà con kích hoạt VNeID mức 2 và tích hợp thẻ bảo hiểm y tế. Khi đi bà con mang theo căn cước công dân gắn chíp và điện thoại có lắp sim chính chủ."),
    ("h38_long_scam_bank", "Gần đây xuất hiện nhiều đối tượng gọi điện giả danh nhân viên ngân hàng thông báo tài khoản bị khóa và yêu cầu đọc mã OTP gồm 6 chữ số. Bà con tuyệt đối không làm theo, không bấm vào đường link lạ trên Zalo hay Facebook và báo ngay cho công an xã khi nghi ngờ bị lừa đảo."),
    ("h39_long_market_calc", "Sáng nay tôi mang ra chợ 30 cân ngô bán giá 9 nghìn một cân thu được 270 nghìn đồng. Sau đó tôi mua 1 con vịt nặng 2 cân giá 140 nghìn và 1 bao muối 30 nghìn, còn thừa đúng 100 nghìn đồng mang về cho vợ."),
    ("h40_long_vaccine", "Trạm y tế xã thông báo ngày 20 tháng 12 tổ chức tiêm vắc xin sởi miễn phí cho toàn bộ trẻ em từ 9 tháng đến 5 tuổi. Bố mẹ nhớ mang sổ tiêm chủng của cháu đến trạm từ 8 giờ sáng và cho cháu ăn no trước khi đi tiêm."),
    ("h41_long_traffic", "Công an xã nhắc nhở bà con đi xe máy ra đường phải đội mũ bảo hiểm cài quai đúng quy cách, mang đầy đủ giấy phép lái xe và giấy đăng ký xe. Không chở quá 2 người, không phóng nhanh vượt ẩu trên đường đèo dốc kẻo gây tai nạn."),
    ("h42_long_land_peace", "Nếu hai gia đình xảy ra tranh chấp ranh giới đất nương thì cần giữ bình tĩnh, không chửi bới hay đánh nhau. Hãy báo trưởng xóm và công an xã đến đo đạc, lập biên bản hòa giải đúng quy định pháp luật."),
    ("h43_long_firstaid", "Khi gặp người bị bỏng nước sôi, cần dội ngay nước mát sạch lên vết bỏng trong 15 phút để giảm nhiệt. Tuyệt đối không bôi nước mắm hay kem đánh răng lên vết bỏng vì rất dễ gây nhiễm trùng, sau đó đưa ngay đến trạm y tế."),
    ("h44_long_border_job", "Cảnh báo thủ đoạn lừa đảo việc nhẹ lương cao qua biên giới: nhiều thanh niên bị rủ rê đi làm lương 30 triệu đồng mỗi tháng nhưng thực tế bị giữ giấy tờ và ép làm việc trái phép. Bà con hãy cảnh giác và khuyên con em không tin lời người lạ trên mạng."),
    ("h45_long_livestock", "Mùa đông năm nay nhiệt độ xuống dưới 8 độ, bà con cần che chắn chuồng trâu bò kín gió, đốt lửa sưởi ấm vào ban đêm và dự trữ đủ rơm khô. Không thả rông trâu bò lên rừng khi trời rét đậm rét hại kẻo trâu bò bị chết cóng."),
]

MVN_TO_VI = [
    ("hm46_dialect_market", "Tix lâus puôk mul khư tas cik tsik?"),
    ("hm47_asr_noisy_theft", "nak hmo muox nenhs txour nkag haur nkuoj dar plox 2 tuk nhux"),
    ("hm48_chicken_not_pig", "Cur xar zuôr 2 cir nqaz caz, tsik zuôr nqaz buô."),
    ("hm49_short_greet_tired", "Nhoz jông côx, hnuz no uô têz txơưk mêt njiv."),
    ("hm50_long_police_mvn", "Công an xã pâuk trâu pox nhuôs jok Lũng Gà: tsik txhoz hâuk chơưr lơưv tsav xe máy, tsik txhoz nqa súng tự chế muk jôngr tuô nôngk, muôx kror đaz tsi tsuv pâuk tav sim trâu công an xã."),
]


def make_prompt(direction: str, src: str) -> str:
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    return f"<｜hy_begin▁of▁sentence｜>{HY_SYS}<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>"


def query_server(port: int, prompt: str, max_tokens: int = 240) -> str:
    payload = json.dumps({
        "prompt": prompt, "n_predict": max_tokens, "temperature": 0.0, "seed": 42,
        "stop": ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>", "<｜hy_User｜>"],
    }).encode("utf-8")
    req = urllib.request.Request(f"http://127.0.0.1:{port}/completion", data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8")).get("content", "").strip()


def translate_det_or_legacy(port: int, direction: str, src: str) -> str:
    if _DET:
        return ec.translate(f"http://127.0.0.1:{port}", direction, src)
    return query_server(port, make_prompt(direction, src))


def wait_ready(port: int):
    for _ in range(90):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                if json.loads(r.read().decode("utf-8")).get("status") == "ok":
                    return
        except Exception:
            time.sleep(0.5)
    raise RuntimeError("llama-server failed to start")


def extract_nums(s: str) -> list[str]:
    return re.findall(r"\d+(?:[.,]\d+)?", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=18945)
    ec.add_cli_args(ap)
    args = ap.parse_args()
    global _DET
    _DET = args.deterministic

    cmd = (ec.server_argv(args.gguf, args.port) if _DET else
           [str(LLAMA_SERVER), "-m", args.gguf, "--port", str(args.port), "-c", "1024", "-ngl", "99", "--no-warmup"])
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        wait_ready(args.port)
        t0 = time.perf_counter()
        v2m_out, m2v_out = [], []
        digits_ok_cnt = 0
        for cid, vi in VI_TO_MVN:
            mvn = translate_det_or_legacy(args.port, "vi_to_mvn", vi)
            back = translate_det_or_legacy(args.port, "mvn_to_vi", mvn)
            dok = extract_nums(vi) == extract_nums(back)
            if dok:
                digits_ok_cnt += 1
            v2m_out.append({"id": cid, "vi": vi, "mvn": mvn, "back_vi": back, "digits_ok": dok})
        for cid, mvn in MVN_TO_VI:
            vi = translate_det_or_legacy(args.port, "mvn_to_vi", mvn)
            m2v_out.append({"id": cid, "mvn": mvn, "vi": vi})
        el = time.perf_counter() - t0
        res = {
            "gguf": Path(args.gguf).name,
            "elapsed_sec": round(el, 1),
            "digits_ok": f"{digits_ok_cnt}/{len(VI_TO_MVN)}",
            "vi_to_mvn": v2m_out,
            "mvn_to_vi": m2v_out,
        }
    finally:
        proc.terminate()
        proc.wait(timeout=10)
    if args.judge_gguf:
        backs = ec.judge_backtranslate(args.judge_gguf, [r["mvn"] for r in res["vi_to_mvn"]])
        for r, b in zip(res["vi_to_mvn"], backs):
            r["back_vi_judge"] = b
    Path(args.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    ec.write_settings_sidecar(args.out, _DET, args.gguf, args.judge_gguf)
    print(f"[✓] Hackathon Judge Stress 50 done in {el:.1f}s | digits_ok={digits_ok_cnt}/{len(VI_TO_MVN)} -> {args.out}")


if __name__ == "__main__":
    main()
