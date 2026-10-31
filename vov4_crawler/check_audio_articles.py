import json
with open("/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler/data/articles.jsonl", encoding="utf-8") as f:
    articles = [json.loads(line) for line in f if line.strip()]

with_audio = [a for a in articles if a.get("audio")]
cats = {}
for a in with_audio:
    c = a.get("category", "unknown")
    cats[c] = cats.get(c, 0) + 1

print(f"Total articles in articles.jsonl: {len(articles)}")
print(f"Articles with audio: {len(with_audio)}")
print("Categories breakdown:")
for c, cnt in sorted(cats.items(), key=lambda x: -x[1]):
    print(f"  {cnt:4d}: {c}")

