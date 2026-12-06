#!/usr/bin/env python3
"""
30-Sentence Real-World User Stress Test (Everyday slang, market math, proper names, police, dialect, ASR-style input).
Runs both HY-MT1.5-1.8B V9.1-Soup Q5_K_M (1.21 GiB) and Sailor2-1B V8.1a-Soup Q8_0 (1.06 GB)
with pure greedy decoding (temperature=0, zero hardcoding, zero hints) + round-trip VI->MVN->VI check!
"""
import json
import os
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

VI_TO_MVN_30 = [
    # 1. Siêu ngắn / khẩu ngữ
    ("u01_slang_lo", "Lô"),
    ("u02_hello", "Xin chào bạn"),
    ("u03_eat", "Bạn ăn cơm chưa?"),
    ("u04_where", "Đi đâu đấy?"),
    ("u05_slow", "Tôi không hiểu, bạn nói lại chậm thôi nhé."),
    # 2. Chợ búa / số lượng / tính tiền
    ("u06_2pigs", "Tôi muốn mua 2 con heo."),
    ("u07_chicken_math", "Giá của 2 con gà 2kg tổng 4kg là 200 ngàn đồng."),
    ("u08_bargain", "Bớt cho tôi 20 nghìn được không, đắt quá!"),
    ("u09_groceries", "Cân cho tôi nửa ký muối và 3 bó rau cải."),
    ("u10_change", "Anh có tiền lẻ thối lại cho tôi 50 ngàn không?"),
    # 3. Tên riêng / hỏi đường / đời sống
    ("u11_giang_a_bao", "Bạn có biết Giàng A Báo không?"),
    ("u12_sung_a_pao", "Nhà anh Sùng A Páo ở đầu bản hay cuối bản?"),
    ("u13_distance", "Từ đây đi xe máy ra trung tâm huyện mất bao nhiêu phút?"),
    ("u14_sick_kid", "Con trai tôi bị đau bụng và sốt cao từ tối qua, trạm y tế có mở cửa không?"),
    ("u15_rain", "Trời sắp mưa to rồi, mau thu quần áo và ngô vào nhà kẻo ướt."),
    # 4. Công an xã / khai báo / khẩn cấp
    ("u16_police_invite", "Công an xã mời bạn lên làm việc."),
    ("u17_cccd_check", "Cho tôi mượn căn cước công dân của anh để kiểm tra thông tin tạm trú."),
    ("u18_buffalo_theft", "Tối qua khoảng 11 giờ có người lạ vào chuồng dắt mất 1 con trâu đực của nhà tôi."),
    ("u19_scam_5m", "Số điện thoại này giả danh công an đòi chuyển 5 triệu đồng, bà con tuyệt đối đừng tin!"),
    ("u20_calm_fight", "Hai anh em bình tĩnh lại, đừng đánh nhau nữa, có chuyện gì nói rõ để công an xã giải quyết."),
]

MVN_TO_VI_10 = [
    ("m01_greet", "Nhoz jông côx, hnuz no côx muk qơư tưs?"),
    ("m02_buy_pigs", "Cur xar zưv oz tuk buô mê lok tus."),
    ("m03_chicken_price", "Iz cân nqaz caz pir pêk tsơưs nhiêx?"),
    ("m04_giang_a_bao", "Côx puôk pâuz Giàng A Báo tsêr nhoz qơư tưs?"),
    ("m05_cccd", "Tas cik ntơưl zik xơưr cur muk công an xã uô căn cước."),
    ("m06_sick", "Cur tuk mê nhuôv trâus môz kub lox, thov paz hu bác sĩ!"),
    ("m07_rain_road", "Nak hmo ntux lok nak lox, txox cêr muk jok npluôz njiv."),
    ("m08_dialect_market", "Pêv puôk mul khư hnuz no?"),
    ("m09_asr_dialect", "cax nhaz luz jok tưs cur tuôx xưv cax"),
    ("m10_scam_5m", "Muôx nênhs txơưr hu xor tôngx thor cur xaz 5 triệu đồng, cur tsik ntơưv."),
]


def query(url, sys_text, text, direction, prompt_style):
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
    r = requests.post(
        url + "/completion",
        json={"prompt": prompt, "temperature": 0, "n_predict": 140, "seed": 42, "stop": stops, "cache_prompt": True},
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["content"].strip()


def run_model(gguf_path: Path, prompt_style: str):
    exe = Path(os.environ["TEMP"]) / "monglink-llama-server-b12816/llama-server.exe"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    sys_text = system_prompt()

    out = {"gguf": gguf_path.name, "vi_to_mvn": [], "mvn_to_vi": []}
    with tempfile.TemporaryDirectory(prefix="stress30-") as tmp:
        log = Path(tmp) / "srv.log"
        with log.open("w", encoding="utf-8") as lf:
            cmd = (ec.server_argv(gguf_path, port) if _DET else
                   [str(exe), "-m", str(gguf_path), "--host", "127.0.0.1", "--port", str(port), "-c", "1024", "-np", "1", "-ngl", "99"])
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
                for cid, vi in VI_TO_MVN_30:
                    mvn = query(url, sys_text, vi, "vi_to_mvn", prompt_style)
                    back = query(url, sys_text, mvn, "mvn_to_vi", prompt_style)
                    out["vi_to_mvn"].append({"id": cid, "vi": vi, "mvn": mvn, "back_vi": back})
                for cid, mvn in MVN_TO_VI_10:
                    vi = query(url, sys_text, mvn, "mvn_to_vi", prompt_style)
                    out["mvn_to_vi"].append({"id": cid, "mvn": mvn, "vi": vi})
            finally:
                proc.terminate()
                proc.wait(timeout=30)
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--gguf", type=Path, default=None, help="Optional single HY-MT GGUF to evaluate")
    ap.add_argument("--out", type=Path, default=ROOT / "evaluation" / "daily_qa_round" / "user_live_stress_30.json")
    ec.add_cli_args(ap)
    args = ap.parse_args()
    global _DET
    _DET = args.deterministic

    gguf_dir = ROOT / "qwen25_hmong_mvn_package" / "models" / "gguf"
    if args.gguf is not None:
        key = args.gguf.stem
        res = {key: run_model(args.gguf, "hy_mt")}
        show_key = key
    else:
        res = {
            "hymt18b_v91_soup_q5": run_model(gguf_dir / "hmong-hy-mt1.5-1.8b-v9.1-soup-q5_k_m.gguf", "hy_mt"),
            "sailor2_1b_v81a_q8": run_model(gguf_dir / "hmong-sailor2-1b-v8.1a-soup-q8_0.gguf", "chatml"),
        }
        show_key = "hymt18b_v91_soup_q5"
    if args.judge_gguf:
        rows = [r for k in res for r in res[k]["vi_to_mvn"]]
        backs = ec.judge_backtranslate(args.judge_gguf, [r["mvn"] for r in rows])
        for r, b in zip(rows, backs):
            r["back_vi_judge"] = b
    out_p = args.out
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    ec.write_settings_sidecar(out_p, _DET, args.gguf, args.judge_gguf)

    print(f"=== LIVE 30-SENTENCE STRESS TEST: {res[show_key]['gguf']} ===")
    for r in res[show_key]["vi_to_mvn"]:
        print(f"[{r['id']}] VI: {r['vi']}")
        print(f"   MVN : {r['mvn']}")
        print(f"   BACK: {r['back_vi']}")
    print("\n--- MVN -> VI (10 cases) ---")
    for r in res[show_key]["mvn_to_vi"]:
        print(f"[{r['id']}] MVN: {r['mvn']}")
        print(f"   VI  : {r['vi']}")
    print(f"\n[✓] Saved full side-by-side results -> {out_p}")


if __name__ == "__main__":
    main()
