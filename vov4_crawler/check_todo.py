import json, os

HERE = "/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler"
DATA = os.path.join(HERE, "data")
ARTICLES_FILE = os.path.join(DATA, "articles.jsonl")
AUDIO_DIR = os.path.join(DATA, "audio")
OUT = os.path.join(DATA, "segments")

SKIP_CATEGORIES = {
    "cer-lov-jev-hnuz-ciez-ca-nhac-chu-nhat",
    "suoz-gaux-cxuo-menhx-cxux-tsous-nenhs-ca-nhac-cac-dan-toc-thieu-so",
    "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay",
}

done_file = os.path.join(OUT, "done.txt")
done = set(open(done_file).read().split()) if os.path.exists(done_file) else set()

audio_files = set(f.split("_")[0] for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3"))

recs = {}
for line in open(ARTICLES_FILE, encoding="utf-8"):
    r = json.loads(line)
    recs[r["id"]] = r

todo = [r for r in recs.values()
        if r["audio"] and r.get("n_words", 0) >= 50 and r.get("category") not in SKIP_CATEGORIES
        and r["id"] not in done and r["id"] in audio_files]

all_crawlable = [r for r in recs.values()
                 if r["audio"] and r.get("n_words", 0) >= 50 and r.get("category") not in SKIP_CATEGORIES]

print(f"Already done articles: {len(done)}")
print(f"Downloaded & ready to process right now (todo): {len(todo)} articles")
print(f"Total valid articles in VOV4 database: {len(all_crawlable)} articles")

