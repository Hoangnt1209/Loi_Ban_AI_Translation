#!/usr/bin/env python3
"""
Live Field-Readiness Evaluation for Công an xã Nguyễn Huệ - Công an tỉnh Cao Bằng.
Runs 24 real-world bidirectional police/community turns through PURE RAW Q8_0 GGUF
(zero hardcoding, zero glossary hints, greedy temperature=0) AND also runs round-trip
back-translation (VI -> MVN -> VI) so Vietnamese officers can directly verify meaning preservation!
"""
import argparse
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paired_diagnostic import system_prompt
import eval_common_v25 as ec

_DET = True  # set from --deterministic in main()

FIELD_CASES_VI_TO_MVN = [
    ("ca_01_station", "Mời bác sáng mai tám giờ lên đồn công an xã Nguyễn Huệ để làm căn cước công dân."),
    ("ca_02_vneid", "Cán bộ công an xã xuống xóm Lũng Luông hướng dẫn bà con cài đặt định danh điện tử VNeID mức hai."),
    ("ca_03_tamtru", "Nhà anh có khách từ tỉnh khác đến ở lại thì phải khai báo tạm trú với công an xã."),
    ("ca_04_tamvang", "Nếu con trai bác đi làm ăn xa trên ba tháng thì nhớ báo tạm vắng tại trụ sở công an xã."),
    ("ca_05_bienban", "Bác đọc lại biên bản làm việc rồi ký tên xác nhận vào góc dưới giúp tôi."),
    ("ca_06_giaymoi", "Công an xã gửi giấy mời trưởng xóm Đông Sằng chiều thứ năm đến trụ sở họp giao ban."),
    ("ca_07_daibieu", "Kính mời các đại biểu, cán bộ, chiến sĩ và bà con xóm Lũng Nặm đến nhà văn hóa dự buổi tuyên truyền pháp luật."),
    ("ca_08_patrol", "Hôm nay tổ tuần tra công an xã đi nắm tình hình an ninh trật tự tại xóm Co Pheo và xóm Công Án."),
    ("ca_09_weapons", "Bà con còn giữ súng tự chế, vũ khí hoặc pháo nổ thì tự giác giao nộp cho đồn công an sẽ không bị xử phạt."),
    ("ca_10_drugs", "Tuyệt đối không trồng cây thuốc phiện, không mua bán hay sử dụng ma túy, phát hiện phải báo ngay cho công an xã."),
    ("ca_11_border", "Bà con không nghe theo lời rủ rê xuất nhập cảnh trái phép sang bên kia biên giới làm thuê."),
    ("ca_12_theft", "Đêm qua nhà anh ở xóm Lũng Gà bị mất trộm mấy con trâu và mất vào khoảng mấy giờ?"),
    ("ca_13_dispute", "Hai gia đình có tranh chấp đất nương thì giữ bình tĩnh, không đánh nhau, để công an xã và trưởng xóm hòa giải."),
    ("ca_14_alcohol", "Uống rượu bia rồi thì tuyệt đối không lái xe máy và không gây mất trật tự, bạo lực gia đình."),
    ("ca_15_scam", "Công an xã không bao giờ gọi điện thoại yêu cầu bà con chuyển tiền hoặc đọc mã OTP ngân hàng."),
    ("ca_16_fire", "Mùa khô hanh kéo dài, bà con xóm Lũng Luông tuyệt đối không đốt nương gần rừng phòng hộ."),
    ("ca_17_htx", "Hợp tác xã và các đại biểu thống nhất thực hiện đúng quyết định của ủy ban nhân dân xã Nguyễn Huệ."),
    ("ca_18_lost_doc", "Anh bị rơi mất căn cước công dân và giấy phép lái xe ở đâu, để cán bộ lập biên bản xác nhận."),
]

FIELD_CASES_MVN_TO_VI = [
    ("cb_01_station", "Tas cik ntơưl cur muk đồn công an xã Nguyễn Huệ uô căn cước công dân thiêz đăng cir tạm trú."),
    ("cb_02_theft", "Nak hmo tsêr cur ntơưv jok Lũng Nặm trâus nênhs niêx oz tuk tur, thov công an xã nqê seiz paz."),
    ("cb_03_guest", "Hnuz no cur chuôz zis ntơưv jok Công Án muôx nênhs txêik tuôx nhoz, cur lok khai báo tạm trú trâu công an xã."),
    ("cb_04_scam", "Muôx nênhs txơưr hu xor tôngx hais tiêk zos công an xã đòi cur xaz mã OTP, cur tưz tuô máy tav sim."),
    ("cb_05_weapons", "Cur xar muk đồn công an xã giao nộp iz luz súng tự chế qơưk ntơưv tsêr."),
    ("cb_06_meeting", "Tar su no khôngv mak cur đros chor đại biểu thiêz pox nhuôs jok Đông Sằng muk tsêr vênhx huôv họp."),
]


def query(url, sys_text, text, direction, max_tokens=160, prompt_style="chatml"):
    if _DET:
        return ec.translate(url, direction, text, prompt_style=prompt_style)
    inst = (
        "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
        if direction == "vi_to_mvn"
        else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    )
    if prompt_style == "hy_mt":
        prompt = f"<｜hy_begin▁of▁sentence｜>{sys_text}<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{text}<｜hy_Assistant｜>"
        stops = ["<｜hy_place▁holder▁no▁2｜>", "<｜hy_place▁holder▁no▁8｜>"]
    else:
        prompt = f"<|im_start|>system\n{sys_text}<|im_end|>\n<|im_start|>user\n{inst}\n{text}<|im_end|>\n<|im_start|>assistant\n"
        stops = ["<|im_end|>", "<|endoftext|>"]
    resp = requests.post(
        url + "/completion",
        json={"prompt": prompt, "temperature": 0, "n_predict": max_tokens, "seed": 42, "stop": stops, "cache_prompt": True},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["content"].strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--gguf", type=Path, required=True)
    p.add_argument("--prompt-style", choices=["chatml", "hy_mt"], default=None,
                   help="default: hy_mt (student template) with --deterministic, chatml with --no-deterministic (legacy)")
    p.add_argument("--output", type=Path, required=True)
    ec.add_cli_args(p)
    args = p.parse_args()
    global _DET
    _DET = args.deterministic
    if args.prompt_style is None:
        args.prompt_style = "hy_mt" if _DET else "chatml"

    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    sys_text = system_prompt()

    with tempfile.TemporaryDirectory(prefix="eval-police-") as tmp:
        log_p = Path(tmp) / "srv.log"
        with log_p.open("wb") as log:
            cmd = (ec.server_argv(args.gguf, port) if _DET else
                   [str(exe), "-m", str(args.gguf), "--host", "127.0.0.1", "--port", str(port), "-c", "1024", "-np", "1", "-t", "8", "-tb", "12"])
            proc = subprocess.Popen(
                cmd,
                stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            try:
                for _ in range(120):
                    if proc.poll() is not None:
                        raise RuntimeError(log_p.read_bytes()[-1500:].decode("utf-8", errors="replace"))
                    try:
                        if requests.get(url + "/health", timeout=1).ok:
                            break
                    except requests.RequestException:
                        pass
                    time.sleep(0.5)

                results = {"gguf": args.gguf.name, "vi_to_mvn": [], "mvn_to_vi": []}
                print(f"=== CÔNG AN XÃ NGUYỄN HUỆ FIELD TEST ({args.gguf.name}) ===\n", flush=True)
                for cid, vi in FIELD_CASES_VI_TO_MVN:
                    mvn = query(url, sys_text, vi, "vi_to_mvn", prompt_style=args.prompt_style)
                    rt_vi = query(url, sys_text, mvn, "mvn_to_vi", prompt_style=args.prompt_style)
                    results["vi_to_mvn"].append({"id": cid, "vi": vi, "mvn": mvn, "back_vi": rt_vi})
                    print(f"[{cid}]\n  VI  : {vi}\n  MVN : {mvn}\n  BACK: {rt_vi}", flush=True)

                print("\n--- CITIZEN MVN -> OFFICER VI ---\n", flush=True)
                for cid, mvn in FIELD_CASES_MVN_TO_VI:
                    vi = query(url, sys_text, mvn, "mvn_to_vi", prompt_style=args.prompt_style)
                    results["mvn_to_vi"].append({"id": cid, "mvn": mvn, "vi": vi})
                    print(f"[{cid}]\n  MVN: {mvn}\n  VI : {vi}", flush=True)

            finally:
                proc.terminate()
                proc.wait(timeout=30)
    if args.judge_gguf:
        backs = ec.judge_backtranslate(args.judge_gguf, [r["mvn"] for r in results["vi_to_mvn"]])
        for r, b in zip(results["vi_to_mvn"], backs):
            r["back_vi_judge"] = b
    args.output.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ec.write_settings_sidecar(args.output, _DET, args.gguf, args.judge_gguf, prompt_style=args.prompt_style)


if __name__ == "__main__":
    main()
