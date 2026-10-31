import json, os, re, statistics

HERE = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler"
SEG_FILE = os.path.join(HERE, "data", "segments", "segments.jsonl")
PIPER_META = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/dataset/metadata.csv"

rows = [json.loads(line) for line in open(SEG_FILE, encoding="utf-8") if line.strip()]

art_f0s = {}
for r in rows:
    if r.get("f0_hz", 0) > 0:
        art_f0s.setdefault(r["article"], []).append(r["f0_hz"])

art_median = {a: statistics.median(v) for a, v in art_f0s.items()}
art_p75 = {a: sorted(v)[int(len(v) * 0.75)] for a, v in art_f0s.items()}

# 1. Total male segments in segments.jsonl (ASR quality, any music level)
male_all_cnt = 0
male_all_dur = 0.0

# 2. Clean male segments (TTS quality: music_ratio < 0.05, score >= 0.85, 75 <= f0 <= 135)
male_clean_strict_cnt = 0
male_clean_strict_dur = 0.0

# 3. Clean male segments relaxed (music_ratio < 0.08, score >= 0.80, 70 <= f0 <= 140)
male_clean_relaxed_cnt = 0
male_clean_relaxed_dur = 0.0

for r in rows:
    art_id = r["article"]
    med = art_median.get(art_id, 999.0)
    p75 = art_p75.get(art_id, 999.0)
    is_male_art = (med <= 135.0 and p75 <= 140.0)
    f0 = r.get("f0_hz", 0)
    
    if is_male_art and 70.0 <= f0 <= 140.0:
        male_all_cnt += 1
        male_all_dur += r["duration"]
        
        if r.get("music_ratio", 1.0) < 0.05 and r.get("score", 0) >= 0.85 and not r.get("has_digit"):
            male_clean_strict_cnt += 1
            male_clean_strict_dur += r["duration"]
            
        if r.get("music_ratio", 1.0) < 0.08 and r.get("score", 0) >= 0.80 and not r.get("has_digit"):
            male_clean_relaxed_cnt += 1
            male_clean_relaxed_dur += r["duration"]

print("=== KẾT QUẢ ĐÃ XỬ LÝ (250 BÀI VOV4 ĐÃ ALIGN) ===")
print(f"1. Tổng giọng Nam VOV4 (gồm cả câu có nhạc nền nhẹ cho ASR):")
print(f"   -> {male_all_cnt} câu | {male_all_dur/3600:.2f} giờ ({male_all_dur/60:.1f} phút)")

print(f"\n2. Giọng Nam VOV4 sạch hoàn toàn (Chuẩn khắt khe TTS: không nhạc <5%, khớp >85%):")
print(f"   -> {male_clean_strict_cnt} câu | {male_clean_strict_dur/3600:.2f} giờ ({male_clean_strict_dur/60:.1f} phút)")

print(f"\n3. Giọng Nam VOV4 sạch mở rộng (Chuẩn TTS: nhạc <8%, khớp >80%):")
print(f"   -> {male_clean_relaxed_cnt} câu | {male_clean_relaxed_dur/3600:.2f} giờ ({male_clean_relaxed_dur/60:.1f} phút)")

# Check metadata.csv currently linked in piper
if os.path.exists(PIPER_META):
    vov_piper_cnt = 0
    with open(PIPER_META, encoding="utf-8") as f:
        for line in f:
            if line.startswith("vov4_"):
                vov_piper_cnt += 1
    print(f"\n4. Đang nằm trong hmong_piper_vn/dataset/metadata.csv:")
    print(f"   -> {vov_piper_cnt} câu")

