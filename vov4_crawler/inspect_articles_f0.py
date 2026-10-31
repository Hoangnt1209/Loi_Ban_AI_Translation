import json, statistics

VOV4_SEG = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler/data/segments/segments.jsonl"
vov_rows = [json.loads(line) for line in open(VOV4_SEG, encoding="utf-8") if line.strip()]

art_f0s = {}
for r in vov_rows:
    if r.get("f0_hz", 0) > 0:
        art_f0s.setdefault(r["article"], []).append(r["f0_hz"])

art_meds = sorted([(statistics.median(v), a, len(v)) for a, v in art_f0s.items()])
print("Articles F0 median distribution:")
for med, a, cnt in art_meds[:25]:
    print(f"Med: {med:.1f} Hz, Article: {a}, Segments: {cnt}")
print("--- Middle ---")
for med, a, cnt in art_meds[len(art_meds)//2-5 : len(art_meds)//2+5]:
    print(f"Med: {med:.1f} Hz, Article: {a}, Segments: {cnt}")

