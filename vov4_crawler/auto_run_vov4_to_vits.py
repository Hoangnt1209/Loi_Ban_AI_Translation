"""Master Pipeline Tự Động: VOV4 Crawler -> Demucs Align -> Đạt Chuẩn Giờ -> Auto Fine-tune Piper VITS

Mục tiêu:
1. Vừa xử lý 1.013 bài VOV4 có sẵn (Demucs + MMS align trên RTX 5070 Ti).
2. Vừa tải thêm các bài mới trên web VOV4 vào hàng đợi.
3. Liên tục đếm thời lượng giọng Nam VOV4 sạch (music_ratio < 0.08, score >= 0.82, không dính số, F0 chuẩn Nam).
4. Khi đạt ngưỡng TARGET_HOURS (mặc định 4.0 giờ):
   - Tự động đóng gói Single-Speaker Dataset (id|text).
   - Tự động tiền xử lý Piper tokens.
   - Tự động kích hoạt huấn luyện Piper VITS Single-Speaker trên RTX 5070 Ti!
"""
import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(HERE, "data")
ARTICLES_FILE = os.path.join(DATA, "articles.jsonl")
AUDIO_DIR = os.path.join(DATA, "audio")
OUT = os.path.join(DATA, "segments")
SEG_FILE = os.path.join(OUT, "segments.jsonl")
DONE_FILE = os.path.join(OUT, "done.txt")

PIPER_DIR = os.path.join(ROOT, "hmong_piper_vn")
DATASET_VOV4_PURE = os.path.join(PIPER_DIR, "dataset_vov4_pure")
BASE_CKPT = os.path.join(PIPER_DIR, "base_single_speaker_medium.ckpt")
BASE_CKPT_URL = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/en/en_US/lessac/medium/epoch=2164-step=1355540.ckpt"

TARGET_HOURS_DEFAULT = 6.5


def get_clean_vov4_male_stats():
    """Tính toán chính xác số câu và tổng thời lượng giọng Nam VOV4 đạt chuẩn TTS."""
    if not os.path.exists(SEG_FILE):
        return 0, 0.0, 0

    rows = []
    with open(SEG_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    art_f0s = {}
    for r in rows:
        if r.get("f0_hz", 0) > 0:
            art_f0s.setdefault(r["article"], []).append(r["f0_hz"])

    art_median = {a: statistics.median(v) for a, v in art_f0s.items()}
    art_p75 = {a: sorted(v)[int(len(v) * 0.75)] for a, v in art_f0s.items()}

    clean_cnt = 0
    clean_dur = 0.0

    for r in rows:
        if r.get("has_digit"):
            continue
        art_id = r["article"]
        med = art_median.get(art_id, 999.0)
        p75 = art_p75.get(art_id, 999.0)
        is_male_art = (med <= 135.0 and p75 <= 140.0)
        f0 = r.get("f0_hz", 0)

        # Lọc chuẩn phát thanh viên Nam sạch cho TTS
        if (
            is_male_art
            and 70.0 <= f0 <= 140.0
            and r.get("music_ratio", 1.0) < 0.08
            and r.get("score", 0) >= 0.82
        ):
            clean_cnt += 1
            clean_dur += r.get("duration", 0.0)

    return clean_cnt, clean_dur, len(rows)


def download_base_checkpoint_if_needed():
    """Tải base checkpoint single-speaker medium của Piper nếu chưa có."""
    if os.path.exists(BASE_CKPT) and os.path.getsize(BASE_CKPT) > 800 * 1024 * 1024:
        print(f"[✓] Đã có Base Checkpoint Single-Speaker: {BASE_CKPT}")
        return True

    print(f"[*] Đang tải Base Checkpoint Single-Speaker từ HuggingFace ({BASE_CKPT_URL})...")
    part = BASE_CKPT + ".part"
    try:
        urllib.request.urlretrieve(BASE_CKPT_URL, part)
        os.replace(part, BASE_CKPT)
        print(f"[✓] Tải thành công Base Checkpoint ({os.path.getsize(BASE_CKPT) / 1024 / 1024:.1f} MB)")
        return True
    except Exception as e:
        print(f"[!] Lỗi tải Base Checkpoint: {e}")
        return False


def build_and_trigger_piper_training(target_dur):
    """Đóng gói dữ liệu VOV4 Nam thành Single-Speaker Dataset và bắt đầu train."""
    print("=" * 65)
    print("🚀 BƯỚC: ĐÓNG GÓI BỘ DỮ LIỆU VOV4 NAM THUẦN CHỦNG (SINGLE-SPEAKER)")
    print("=" * 65)

    os.makedirs(os.path.join(DATASET_VOV4_PURE, "wav"), exist_ok=True)

    rows = []
    with open(SEG_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    art_f0s = {}
    for r in rows:
        if r.get("f0_hz", 0) > 0:
            art_f0s.setdefault(r["article"], []).append(r["f0_hz"])
    art_median = {a: statistics.median(v) for a, v in art_f0s.items()}
    art_p75 = {a: sorted(v)[int(len(v) * 0.75)] for a, v in art_f0s.items()}

    piper_lines = []
    copied = 0

    for r in rows:
        if r.get("has_digit"):
            continue
        art_id = r["article"]
        med = art_median.get(art_id, 999.0)
        p75 = art_p75.get(art_id, 999.0)
        is_male_art = (med <= 135.0 and p75 <= 140.0)
        f0 = r.get("f0_hz", 0)

        if (
            is_male_art
            and 70.0 <= f0 <= 140.0
            and r.get("music_ratio", 1.0) < 0.08
            and r.get("score", 0) >= 0.82
        ):
            sid = r["id"]
            wav22_src = os.path.join(OUT, "wav22", f"{sid}.wav")
            if not os.path.exists(wav22_src):
                continue
            wav_dst = os.path.join(DATASET_VOV4_PURE, "wav", f"{sid}.wav")
            if not os.path.exists(wav_dst):
                try:
                    os.link(wav22_src, wav_dst)
                except Exception:
                    shutil.copyfile(wav22_src, wav_dst)
            text_vn = re.sub(r"\s+", " ", r["text"]).strip()
            # LJSpeech single-speaker format: id|text
            piper_lines.append(f"{sid}|{text_vn}\n")
            copied += 1

    meta_file = os.path.join(DATASET_VOV4_PURE, "metadata.csv")
    with open(meta_file, "w", encoding="utf-8") as f:
        f.writelines(piper_lines)

    print(f"[✓] Đã tạo dataset: {copied} câu tại {DATASET_VOV4_PURE}")
    print(f"[✓] File metadata: {meta_file}")

    # Chuẩn bị thư mục huấn luyện trên Linux ext4 (/home/adaptive/)
    TRAIN_WORK_DIR = os.path.expanduser("~/piper_vov4_work")
    os.makedirs(TRAIN_WORK_DIR, exist_ok=True)

    VENV_ACTIVATE = os.path.expanduser("~/venvs/piper_vn/bin/activate")

    print("=" * 65)
    print("⚙️ BƯỚC: TIỀN XỬ LÝ TOKEN & MEL SPECTROGRAM (PIPER PREPROCESS)")
    print("=" * 65)
    cmd_preprocess = (
        f"source {VENV_ACTIVATE} && "
        f"python3 -m piper_train.preprocess "
        f"--language hmn "
        f"--single-speaker "
        f"--input-dir {DATASET_VOV4_PURE} "
        f"--output-dir {TRAIN_WORK_DIR} "
        f"--dataset-format ljspeech "
        f"--phoneme-type text "
        f"--sample-rate 22050 "
        f"--max-workers 8"
    )
    res = subprocess.run(["bash", "-c", cmd_preprocess], check=False)
    if res.returncode != 0:
        print("[!] Preprocess gặp lỗi. Hãy kiểm tra lại.")
        return False

    print("=" * 65)
    print("🔥 BƯỚC: KHỞI ĐỘNG HUẤN LUYỆN PIPER VITS SINGLE-SPEAKER TRÊN RTX 5070 Ti")
    print("=" * 65)

    cmd_train = (
        f"source {VENV_ACTIVATE} && "
        f"python3 -m piper_train "
        f"--dataset-dir {TRAIN_WORK_DIR} "
        f"--accelerator gpu "
        f"--devices 1 "
        f"--batch-size 16 "
        f"--validation-split 0.02 "
        f"--num-test-examples 0 "
        f"--max_epochs 3000 "
        f"--checkpoint-epochs 5 "
        f"--precision 16 "
        f"--resume_from_checkpoint {BASE_CKPT}"
    )

    # Ghi script chạy ra file để dễ quản lý và chạy ngầm
    run_script = os.path.join(PIPER_DIR, "run_train_vov4_single.sh")
    with open(run_script, "w", encoding="utf-8") as f:
        f.write("#!/usr/bin/env bash\n")
        f.write("set -e\n")
        f.write(cmd_train + "\n")
    os.chmod(run_script, 0o755)

    print(f"[✓] Đã tạo lệnh huấn luyện: {run_script}")
    print("[*] Bắt đầu huấn luyện...")
    subprocess.run(["bash", run_script], check=True)
    return True


def run_processing_pipeline(target_hours):
    """Vòng lặp xử lý Demucs + MMS align liên tục cho đến khi đạt target_hours."""
    # Tải trước base checkpoint trong lúc chờ
    ThreadPoolExecutor().submit(download_base_checkpoint_if_needed)

    # Đọc done
    done = set()
    if os.path.exists(DONE_FILE):
        done = set(open(DONE_FILE).read().split())

    # Đọc articles
    recs = {}
    for line in open(ARTICLES_FILE, encoding="utf-8"):
        r = json.loads(line)
        recs[r["id"]] = r

    # Lọc danh sách bài có audio sẵn
    audio_files = set(f.split("_")[0] for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3"))

    SKIP_CATEGORIES = {
        "cer-lov-jev-hnuz-ciez-ca-nhac-chu-nhat",
        "suoz-gaux-cxuo-menhx-cxux-tsous-nenhs-ca-nhac-cac-dan-toc-thieu-so",
    }

    todo = [
        r for r in recs.values()
        if r.get("audio") and r.get("n_words", 0) >= 50
        and r.get("category") not in SKIP_CATEGORIES
        and r["id"] not in done
        and r["id"] in audio_files
    ]

    print("=" * 65)
    print("🎧 PIPELINE XỬ LÝ DỮ LIỆU VOV4 CHO PIPER VITS")
    print("=" * 65)
    print(f"[*] Mục tiêu thời lượng giọng Nam sạch: {target_hours:.2f} giờ")
    print(f"[*] Hàng đợi bài audio có sẵn trên máy: {len(todo)} bài")

    curr_cnt, curr_dur, tot_seg = get_clean_vov4_male_stats()
    print(f"[*] Hiện có: {curr_cnt} câu sạch ({curr_dur/3600:.2f} giờ) / Tổng: {tot_seg} segments")
    print("=" * 65)

    if curr_dur >= target_hours * 3600:
        print(f"[🎉] ĐÃ ĐẠT ĐỦ MỤC TIÊU {curr_dur/3600:.2f}h >= {target_hours:.2f}h!")
        build_and_trigger_piper_training(curr_dur)
        return

    # Import modules xử lý từ process.py
    sys.path.insert(0, HERE)
    from process import process_article

    class ProcessArgs:
        min_score = 0.80
        min_dur = 1.5
        max_dur = 20.0
        max_audio_min = 40.0
        music_margin_db = 20.0

    args = ProcessArgs()

    os.makedirs(os.path.join(OUT, "wav16"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "wav22"), exist_ok=True)

    with open(SEG_FILE, "a", encoding="utf-8") as fout, open(DONE_FILE, "a") as fd:
        for idx, r in enumerate(todo, 1):
            try:
                t0 = time.time()
                n = process_article(r, args, fout)
                dt = time.time() - t0
                fd.write(r["id"] + "\n")
                fd.flush()
            except Exception as e:
                print(f"[!] Lỗi xử lý bài {r['id']}: {e}")
                continue

            # Kiểm tra tiến độ mỗi 5 bài
            if idx % 5 == 0 or idx == len(todo):
                # Cho phép người dùng đổi mục tiêu thời lượng động qua file target_hours.txt
                target_file = os.path.join(HERE, "target_hours.txt")
                if os.path.exists(target_file):
                    try:
                        with open(target_file, "r") as tf:
                            target_hours = float(tf.read().strip())
                    except Exception:
                        pass

                clean_cnt, clean_dur, total_seg = get_clean_vov4_male_stats()
                progress_pct = min(100.0, (clean_dur / (target_hours * 3600)) * 100.0)
                print(
                    f"[{idx:4d}/{len(todo)}] Bài {r['id']} ({n:2d} câu, {dt:.1f}s) | "
                    f"VOV4 Nam Sạch: {clean_cnt:4d} câu ({clean_dur/3600:.2f}h / {target_hours:.2f}h - {progress_pct:.1f}%) | "
                    f"Tổng segments: {total_seg}"
                )

                # Ghi tiến độ ra file json để bên ngoài dễ theo dõi
                with open(os.path.join(HERE, "vov4_live_progress.json"), "w", encoding="utf-8") as pf:
                    json.dump({
                        "processed_articles": idx,
                        "total_todo": len(todo),
                        "clean_male_count": clean_cnt,
                        "clean_male_hours": round(clean_dur / 3600, 3),
                        "target_hours": target_hours,
                        "progress_percent": round(progress_pct, 1),
                        "total_segments": total_seg,
                        "last_updated": time.strftime("%Y-%m-%d %H:%M:%S"),
                    }, pf, indent=2)

                # Khi đã đạt target_hours -> DỪNG VÀ KÍCH HOẠT HUẤN LUYỆN
                if clean_dur >= target_hours * 3600:
                    print("\n" + "=" * 65)
                    print(f"🎉🎉🎉 ĐẠT CHỈ TIÊU DỮ LIỆU: {clean_dur/3600:.2f} GIỜ GIỌNG NAM VOV4 SẠCH!")
                    print("=" * 65)
                    build_and_trigger_piper_training(clean_dur)
                    return

    # Nếu xử lý hết 1.013 bài mà vẫn chưa đến target (ví dụ được 3.5h), vẫn tiến hành train
    clean_cnt, clean_dur, total_seg = get_clean_vov4_male_stats()
    print(f"\n[✓] Đã xử lý toàn bộ audio có sẵn! Đạt: {clean_dur/3600:.2f} giờ ({clean_cnt} câu). Bắt đầu train!")
    build_and_trigger_piper_training(clean_dur)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-hours", type=float, default=TARGET_HOURS_DEFAULT,
                        help="Số giờ giọng Nam VOV4 sạch mục tiêu để bắt đầu train (mặc định: 4.0h)")
    args = parser.parse_args()
    run_processing_pipeline(args.target_hours)


if __name__ == "__main__":
    main()

