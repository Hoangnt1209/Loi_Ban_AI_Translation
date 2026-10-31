"""Crawler cho chuyên mục tiếng Mông của VOV4 (https://vov4.vov.vn/mong).

Mỗi bài viết thường có 1 file mp3 (~2-5 phút) kèm kịch bản chữ Mông (chữ Mông Việt Nam).

Các bước:
    python crawl.py discover          # tìm danh sách chuyên mục + toàn bộ link bài viết
    python crawl.py articles          # tải nội dung text + link audio của từng bài
    python crawl.py download [--limit N]   # tải file mp3
    python crawl.py stats             # thống kê

Có thể chạy lại bất cứ lúc nào (resume, bỏ qua những phần đã làm).
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, unquote

import requests
from bs4 import BeautifulSoup

BASE = "https://vov4.vov.vn"
ROOT = "/mong"
HEADERS = {"User-Agent": "Mozilla/5.0 (research crawler; hmong speech dataset)"}
DELAY = 1.0  # giây giữa 2 request, đừng crawl quá nhanh

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
CATS_FILE = os.path.join(DATA, "categories.json")
LINKS_FILE = os.path.join(DATA, "article_links.txt")
ARTICLES_FILE = os.path.join(DATA, "articles.jsonl")
AUDIO_DIR = os.path.join(DATA, "audio")

SKIP_SLUGS = {"home", "lich-phat-song", "node"}

session = requests.Session()
session.headers.update(HEADERS)


def get(url, retries=4):
    for i in range(retries):
        try:
            r = session.get(url, timeout=60)
            if r.status_code == 200:
                time.sleep(DELAY)
                return r
            if r.status_code == 404:
                return None
        except requests.RequestException as e:
            print(f"   ! {e}", file=sys.stderr)
        time.sleep(DELAY * (2 ** i))
    return None


def article_links_in(html):
    return set(re.findall(r'href="(/mong/[^"/]+/[^"]+\.vov4)"', html))


# --------------------------------------------------------------------------- discover
def discover(max_pages=1000):
    os.makedirs(DATA, exist_ok=True)
    r = get(BASE + ROOT)
    slugs = sorted(set(re.findall(r'href="/mong/([^"/?#]+)"', r.text)) - SKIP_SLUGS)
    slugs = [s for s in slugs if not s.endswith(".vov4")]
    print(f"[*] {len(slugs)} chuyên mục")
    json.dump(slugs, open(CATS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    links = set()
    if os.path.exists(LINKS_FILE):
        links = set(open(LINKS_FILE, encoding="utf-8").read().split())

    for slug in slugs:
        cat_links, empty = set(), 0
        for p in range(max_pages):
            r = get(f"{BASE}{ROOT}/{slug}?page={p}")
            if r is None:
                break
            found = {l for l in article_links_in(r.text) if l.startswith(f"/mong/{slug}/")}
            new = found - cat_links
            cat_links |= found
            empty = empty + 1 if not new else 0
            if empty >= 2:  # 2 trang liền không có link mới -> hết
                break
        added = cat_links - links
        links |= cat_links
        with open(LINKS_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(links)))
        print(f"   {slug}: {len(cat_links)} bài ({len(added)} mới), {p + 1} trang")
    print(f"[✓] Tổng {len(links)} link bài viết -> {LINKS_FILE}")


# --------------------------------------------------------------------------- articles
def parse_article(url, html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.select_one(".main-title")
    date = soup.select_one(".time-published span")
    section = soup.find("meta", property="article:section")
    body = soup.select_one(".text-long")
    audio, paragraphs = [], []
    if body is not None:
        for a in body.select("[data-url]"):
            u = a.get("data-url", "")
            if re.search(r"\.(mp3|m4a|wav|aac)(\?|$)", u, re.I):
                audio.append(urljoin(BASE, u))
        for p in body.find_all(["p", "h2", "h3", "h4", "li"]):
            if p.find_parent("figure") or p.find_parent("figcaption"):
                continue
            t = re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip()
            if t:
                paragraphs.append(t)
    m = re.search(r"-(\d+)\.vov4$", url)
    return {
        "id": m.group(1) if m else url,
        "url": BASE + url,
        "category": url.split("/")[2],
        "section": section["content"] if section else None,
        "title": title.get_text(strip=True) if title else None,
        "date": date.get_text(strip=True) if date else None,
        "audio": list(dict.fromkeys(audio)),
        "paragraphs": paragraphs,
        "n_words": sum(len(p.split()) for p in paragraphs),
    }


def articles(workers=6):
    links = open(LINKS_FILE, encoding="utf-8").read().split()
    done = set()
    if os.path.exists(ARTICLES_FILE):
        for line in open(ARTICLES_FILE, encoding="utf-8"):
            if line.strip():
                done.add(json.loads(line)["url"])
    todo = [l for l in links if BASE + l not in done]
    print(f"[*] {len(done)} đã có, còn {len(todo)} bài (workers={workers})")

    def fetch_one(l):
        try:
            r = requests.get(BASE + l, headers=HEADERS, timeout=45)
            if r.status_code == 200:
                return parse_article(l, r.text)
        except Exception as e:
            print(f"   ! {l}: {e}", file=sys.stderr)
        return None

    with open(ARTICLES_FILE, "a", encoding="utf-8") as f, ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(fetch_one, l) for l in todo]
        for i, fut in enumerate(as_completed(futs), 1):
            rec = fut.result()
            if rec is not None:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
            if i % 50 == 0 or i == len(todo):
                print(f"   {i}/{len(todo)}")
    print("[✓] xong")


# --------------------------------------------------------------------------- download
def load_articles():
    recs = {}
    for line in open(ARTICLES_FILE, encoding="utf-8"):
        r = json.loads(line)
        recs[r["url"]] = r
    return list(recs.values())


SKIP_CATEGORIES = {
    "cer-lov-jev-hnuz-ciez-ca-nhac-chu-nhat",
    "suoz-gaux-cxuo-menhx-cxux-tsous-nenhs-ca-nhac-cac-dan-toc-thieu-so",
    "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay",
}


def download(limit=None, min_words=50, workers=4):
    os.makedirs(AUDIO_DIR, exist_ok=True)
    recs = [
        r for r in load_articles()
        if r["audio"] and r["n_words"] >= min_words and r["category"] not in SKIP_CATEGORIES
    ]
    if limit:
        recs = recs[:limit]
    print(f"[*] {len(recs)} bài có audio + text (>= {min_words} từ), workers={workers}")
    tasks = []
    for r in recs:
        for j, u in enumerate(r["audio"]):
            ext = os.path.splitext(unquote(u))[1].lower() or ".mp3"
            out = os.path.join(AUDIO_DIR, f"{r['id']}_{j}{ext}")
            if not (os.path.exists(out) and os.path.getsize(out) > 0):
                tasks.append((u, out))
    print(f"[*] Cần tải mới {len(tasks)} file audio")

    def dl_one(item):
        u, out = item
        part = out + ".part"
        for attempt in range(6):
            try:
                pos = os.path.getsize(part) if os.path.exists(part) else 0
                hdr = dict(HEADERS)
                if pos > 0:
                    hdr["Range"] = f"bytes={pos}-"
                with requests.get(u, headers=hdr, stream=True, timeout=60) as resp:
                    if resp.status_code not in (200, 206):
                        break
                    mode = "ab" if resp.status_code == 206 and pos > 0 else "wb"
                    with open(part, mode) as f:
                        for chunk in resp.iter_content(chunk_size=131072):
                            if chunk:
                                f.write(chunk)
                if os.path.exists(part) and os.path.getsize(part) > 10000:
                    os.replace(part, out)
                    return True
            except Exception as e:
                if attempt == 5:
                    print(f"   ! lỗi tải {u}: {e}", file=sys.stderr)
                time.sleep(1.5 * (attempt + 1))
        return False

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(dl_one, t) for t in tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            fut.result()
            if i % 20 == 0 or i == len(tasks):
                print(f"   {i}/{len(tasks)}")
    print("[✓] xong")


# --------------------------------------------------------------------------- stats
def stats():
    recs = load_articles()
    with_audio = [r for r in recs if r["audio"]]
    both = [r for r in with_audio if r["n_words"] >= 50]
    print(f"Bài viết: {len(recs)} | có audio: {len(with_audio)} | audio + text>=50 từ: {len(both)}")
    print(f"Tổng số từ (bài có audio): {sum(r['n_words'] for r in both):,}")
    by_cat = {}
    for r in both:
        by_cat.setdefault(r["category"], []).append(r)
    for c, rs in sorted(by_cat.items(), key=lambda x: -len(x[1])):
        print(f"   {len(rs):5d}  {c}")
    if os.path.isdir(AUDIO_DIR):
        try:
            from mutagen import File as MFile
            tot, n = 0.0, 0
            for fn in os.listdir(AUDIO_DIR):
                if fn.endswith(".part"):
                    continue
                m = MFile(os.path.join(AUDIO_DIR, fn))
                if m is not None and m.info:
                    tot += m.info.length
                    n += 1
            print(f"Audio đã tải: {n} file, {tot / 3600:.2f} giờ")
        except ImportError:
            pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["discover", "articles", "download", "stats"])
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    {"discover": discover, "articles": articles, "stats": stats}.get(
        a.step, lambda: download(a.limit))()

