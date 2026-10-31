import json, os, re, statistics

VOV4_SEG = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler/data/segments/segments.jsonl"
vov_rows = [json.loads(line) for line in open(VOV4_SEG, encoding="utf-8") if line.strip()]

art_f0s = {}
for r in vov_rows:
    if r.get("f0_hz", 0) > 0:
        art_f0s.setdefault(r["article"], []).append(r["f0_hz"])

art_median = {a: statistics.median(v) for a, v in art_f0s.items()}
art_p75 = {a: sorted(v)[int(len(v) * 0.75)] for a, v in art_f0s.items()}

print(f"Total VOV4 segments: {len(vov_rows)}")

# Let's test combinations
for max_art_med in [130, 135, 140, 145]:
    for max_music in [0.05, 0.08, 0.10]:
        for min_score in [0.80, 0.85]:
            count = 0
            dur = 0.0
            for r in vov_rows:
                if r.get("has_digit"):
                    continue
                art_id = r["article"]
                text_vn = re.sub(r"\s+", " ", r["text"]).strip()
                if len(text_vn.split()) < 3:
                    continue
                is_male = (art_median.get(art_id, 999.0) <= max_art_med and art_p75.get(art_id, 999.0) <= max_art_med + 5)
                f0 = r.get("f0_hz", 0)
                if (is_male and 70.0 <= f0 <= (max_art_med + 5)
                    and r.get("music_ratio", 1.0) <= max_music
                    and r.get("score", 0) >= min_score):
                    count += 1
                    dur += r["duration"]
            print(f"art_med<={max_art_med}, music<={max_music}, score>={min_score}: {count} clips ({dur/3600:.2f} h)")

