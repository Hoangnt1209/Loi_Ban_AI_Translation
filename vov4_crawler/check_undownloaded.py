import json, os

HERE = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler"
ARTICLES_FILE = os.path.join(HERE, "data", "articles.jsonl")
AUDIO_DIR = os.path.join(HERE, "data", "audio")

downloaded = set(f.split("_")[0] for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3"))
all_arts = [json.loads(line) for line in open(ARTICLES_FILE, encoding="utf-8") if line.strip()]

not_downloaded = [a for a in all_arts if a.get("audio") and a.get("n_words", 0) >= 50 and a["id"] not in downloaded]

print(f"Total articles in db: {len(all_arts)}")
print(f"Downloaded articles: {len(downloaded)}")
print(f"Not downloaded articles with audio + text: {len(not_downloaded)}")

by_cat = {}
for a in not_downloaded:
    c = a.get("category", "unknown")
    by_cat[c] = by_cat.get(c, 0) + 1

for c, cnt in sorted(by_cat.items(), key=lambda x: -x[1]):
    print(f"  {cnt:4d}: {c}")

