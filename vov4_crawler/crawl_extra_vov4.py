import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import unquote
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
ARTICLES_FILE = os.path.join(DATA, "articles.jsonl")
AUDIO_DIR = os.path.join(DATA, "audio")

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def download_extra(limit=60, workers=3):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    all_recs = [json.loads(line) for line in open(ARTICLES_FILE, encoding="utf-8") if line.strip()]

    # Lấy các bài thuộc chương trình phát thanh hằng ngày (30 phút / bài)
    tsaz_recs = [r for r in all_recs if r.get("category") == "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay" and r.get("audio")]

    existing = set(f.split("_")[0] for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3"))
    to_dl = [r for r in tsaz_recs if r["id"] not in existing][:limit]

    print(f"[*] Cần tải thêm {len(to_dl)} bài chương trình phát thanh 30 phút VOV4...")

    tasks = []
    for r in to_dl:
        for j, u in enumerate(r["audio"]):
            ext = os.path.splitext(unquote(u))[1].lower() or ".mp3"
            out = os.path.join(AUDIO_DIR, f"{r['id']}_{j}{ext}")
            if not (os.path.exists(out) and os.path.getsize(out) > 100000):
                tasks.append((u, out))

    def dl_one(item):
        u, out = item
        part = out + ".part"
        for attempt in range(5):
            try:
                pos = os.path.getsize(part) if os.path.exists(part) else 0
                hdr = dict(HEADERS)
                if pos > 0:
                    hdr["Range"] = f"bytes={pos}-"
                with requests.get(u, headers=hdr, stream=True, timeout=90) as resp:
                    if resp.status_code not in (200, 206):
                        break
                    mode = "ab" if resp.status_code == 206 and pos > 0 else "wb"
                    with open(part, mode) as f:
                        for chunk in resp.iter_content(chunk_size=262144):
                            if chunk:
                                f.write(chunk)
                if os.path.exists(part) and os.path.getsize(part) > 1000000:
                    os.replace(part, out)
                    print(f"[✓ Tải xong] {os.path.basename(out)} ({os.path.getsize(out)/1024/1024:.1f} MB)")
                    return True
            except Exception as e:
                time.sleep(2 * (attempt + 1))
        return False

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(dl_one, t) for t in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            fut.result()


if __name__ == "__main__":
    download_extra()

