"""Gộp bộ dữ liệu đã làm sạch (Pakorn + VOV4) theo chuẩn Chữ Mông Việt Nam:

1. Cho Piper TTS (2 Giọng Nam riêng biệt, 22.05kHz Mono PCM_16):
   - speaker_id = 0: Giọng Nam Pakorn (1.394 câu trọn vẹn dấu câu, ~3.85 giờ)
   - speaker_id = 1: Giọng Nam phát thanh viên VOV4 (tts_male_ok == True, không dính nhạc nền, không có chữ số)
   Đầu ra: ../hmong_piper_vn/dataset/
     - metadata.csv (định dạng multi-speaker của Piper: id|speaker_id|text)
     - wav/<id>.wav (hardlink hoặc copy chuẩn 22.05kHz)

2. Cho Zipformer ASR (Đa giọng Nam + Nữ, 16kHz/22.05kHz, chữ thường không dấu câu):
   - Toàn bộ câu sạch từ Pakorn (Nam) + VOV4 (cả Nam lẫn Nữ, không chứa chữ số chưa đọc).
   Đầu ra: ../hmong_zipformer_vn/dataset/
     - manifests.jsonl (id, wav, text, speaker, duration)
"""
import argparse
import json
import os
import re
import shutil
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PAKORN_TTS = os.path.join(HERE, "data", "pakorn_vn", "pakorn_tts_vn.jsonl")
PAKORN_ASR = os.path.join(HERE, "data", "pakorn_vn", "pakorn_asr_vn.jsonl")
VOV4_SEG = os.path.join(HERE, "data", "segments", "segments.jsonl")

PIPER_DIR = os.path.join(ROOT, "hmong_piper_vn", "dataset")
ZIPF_DIR = os.path.join(ROOT, "hmong_zipformer_vn", "dataset")


def link_or_copy(src: str, dst: str):
    if os.path.exists(dst):
        return
    try:
        os.link(src, dst)
    except Exception:
        shutil.copyfile(src, dst)


def get_wav_duration(path: str) -> float:
    with wave.open(path, "rb") as w:
        return round(w.getnframes() / float(w.getframerate()), 3)


def clean_asr_text_vn(text: str) -> str:
    t = text.lower()
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tts-keep", help="file id từ filter_tts_segments.py; nếu có, chỉ các câu VOV4 này vào Piper (speaker 1)")
    args = ap.parse_args()
    tts_keep = None
    if args.tts_keep:
        tts_keep = set(open(args.tts_keep, encoding="utf-8").read().split())
        print(f"[*] Dùng danh sách lọc {args.tts_keep}: {len(tts_keep)} câu VOV4 cho Piper")

    os.makedirs(os.path.join(PIPER_DIR, "wav"), exist_ok=True)
    os.makedirs(ZIPF_DIR, exist_ok=True)

    piper_lines = []
    asr_records = []

    spk0_cnt, spk0_dur = 0, 0.0
    spk1_cnt, spk1_dur = 0, 0.0
    vov_asr_cnt, vov_asr_dur = 0, 0.0
    pak_asr_cnt, pak_asr_dur = 0, 0.0

    # 1. Nạp Pakorn cho Piper TTS (speaker_id = 0)
    if os.path.exists(PAKORN_TTS):
        for line in open(PAKORN_TTS, encoding="utf-8"):
            r = json.loads(line)
            uid = f"pakorn_{r['id']}"
            src = os.path.join(HERE, "data", "pakorn_raw", "wavs", f"{r['id']}.wav")
            if not os.path.exists(src):
                continue
            dst = os.path.join(PIPER_DIR, "wav", f"{uid}.wav")
            link_or_copy(src, dst)
            piper_lines.append(f"{uid}|0|{r['text_vn']}\n")
            spk0_cnt += 1
            spk0_dur += get_wav_duration(src)

    # 2. Nạp Pakorn cho Zipformer ASR
    if os.path.exists(PAKORN_ASR):
        for line in open(PAKORN_ASR, encoding="utf-8"):
            r = json.loads(line)
            src = os.path.join(HERE, "data", "pakorn_raw", "wavs", f"{r['id']}.wav")
            if not os.path.exists(src) or not r["text_asr"]:
                continue
            dur = get_wav_duration(src)
            asr_records.append({
                "id": f"pakorn_{r['id']}",
                "wav": src,
                "text": r["text_asr"],
                "speaker": "pakorn_male",
                "gender": "male",
                "duration": dur,
            })
            pak_asr_cnt += 1
            pak_asr_dur += dur

    # 3. Nạp VOV4 cho Piper TTS (speaker_id = 1, chỉ Giọng Nam sạch theo cả bài + câu) & Zipformer ASR (cả Nam + Nữ)
    if os.path.exists(VOV4_SEG):
        import statistics
        vov_rows = [json.loads(line) for line in open(VOV4_SEG, encoding="utf-8") if line.strip()]
        art_f0s = {}
        for r in vov_rows:
            if r.get("f0_hz", 0) > 0:
                art_f0s.setdefault(r["article"], []).append(r["f0_hz"])
        art_median = {a: statistics.median(v) for a, v in art_f0s.items()}
        art_p75 = {a: sorted(v)[int(len(v) * 0.75)] for a, v in art_f0s.items()}

        # Xóa các file vov4_*.wav cũ trong PIPER_DIR/wav để không bị sót file giọng Nữ
        for old_f in os.listdir(os.path.join(PIPER_DIR, "wav")):
            if old_f.startswith("vov4_"):
                try:
                    os.remove(os.path.join(PIPER_DIR, "wav", old_f))
                except OSError:
                    pass

        for r in vov_rows:
            if r.get("has_digit"):
                continue
            sid = r["id"]
            art_id = r["article"]
            text_vn = re.sub(r"\s+", " ", r["text"]).strip()
            text_asr = clean_asr_text_vn(text_vn)
            if len(text_asr.split()) < 3:
                continue

            is_pure_male_article = (
                art_median.get(art_id, 999.0) <= 130.0
                and art_p75.get(art_id, 999.0) <= 135.0
            )
            true_gender = "male" if is_pure_male_article else "female"

            # Đưa vào Zipformer ASR (dùng file 16kHz đã tách nhạc)
            wav16 = os.path.join(HERE, "data", "segments", "wav16", f"{sid}.wav")
            if os.path.exists(wav16):
                asr_records.append({
                    "id": sid,
                    "wav": wav16,
                    "text": text_asr,
                    "speaker": f"vov4_{true_gender}",
                    "gender": true_gender,
                    "duration": r["duration"],
                })
                vov_asr_cnt += 1
                vov_asr_dur += r["duration"]

            # Đưa vào Piper TTS CHỈ KHI cả bài phát thanh là Giọng Nam thuần (median <= 130Hz, p75 <= 135Hz) và câu sạch nhạc
            wav22 = os.path.join(HERE, "data", "segments", "wav22", f"{sid}.wav")
            if tts_keep is not None:
                use_for_tts = sid in tts_keep  # filter_tts_segments.py đã áp luật gốc + lọc bổ sung
            else:
                use_for_tts = (
                    is_pure_male_article
                    and 75.0 <= r.get("f0_hz", 0) <= 135.0
                    and r.get("music_ratio", 1.0) < 0.05
                    and r.get("score", 0) >= 0.85
                )
            if use_for_tts and os.path.exists(wav22):
                dst = os.path.join(PIPER_DIR, "wav", f"{sid}.wav")
                link_or_copy(wav22, dst)
                piper_lines.append(f"{sid}|1|{text_vn}\n")
                spk1_cnt += 1
                spk1_dur += r["duration"]

    with open(os.path.join(PIPER_DIR, "metadata.csv"), "w", encoding="utf-8") as f:
        f.writelines(piper_lines)

    with open(os.path.join(ZIPF_DIR, "manifests.jsonl"), "w", encoding="utf-8") as f:
        for r in asr_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print("============================================================")
    print("📊 THỐNG KÊ BỘ DỮ LIỆU ĐÃ ĐÓNG GÓI (CHỮ MÔNG VIỆT NAM)")
    print("============================================================")
    print(f"1. PIPER TTS (2 Giọng Nam - {PIPER_DIR}):")
    print(f"   - Speaker 0 (Pakorn Nam): {spk0_cnt:5d} câu ({spk0_dur/3600:.2f} giờ)")
    print(f"   - Speaker 1 (VOV4 Nam)  : {spk1_cnt:5d} câu ({spk1_dur/3600:.2f} giờ)")
    print(f"   => TỔNG PIPER TTS       : {spk0_cnt+spk1_cnt:5d} câu ({(spk0_dur+spk1_dur)/3600:.2f} giờ)")
    print(f"\n2. ZIPFORMER ASR (Đa giọng Nam + Nữ - {ZIPF_DIR}):")
    print(f"   - Pakorn (Nam)          : {pak_asr_cnt:5d} câu ({pak_asr_dur/3600:.2f} giờ)")
    print(f"   - VOV4 (Nam + Nữ)       : {vov_asr_cnt:5d} câu ({vov_asr_dur/3600:.2f} giờ)")
    print(f"   => TỔNG ZIPFORMER ASR   : {pak_asr_cnt+vov_asr_cnt:5d} câu ({(pak_asr_dur+vov_asr_dur)/3600:.2f} giờ)")
    print("============================================================")


if __name__ == "__main__":
    main()

