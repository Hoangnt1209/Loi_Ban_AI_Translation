#!/usr/bin/env python3
"""Overnight Phase 2 Gold Official-Text Hmong Audio Crawler (CPU/Network-ONLY, 0% GPU):
Crawls ONLY 100% human-edited official MVN 206-CP text + real human audio (ZERO pseudo-label risk!):
  1. VOV4 Hmong pages 5..22 across 8 spoken categories (prioritizing 'tieng-noi-tu-ban-lang'
     real villager voices + daily/health/agriculture/law/traffic), strictly skipping existing & protected IDs.
  2. Bao Son La Hmong (tm.baosonla.org.vn) newest articles across all 6 categories, strictly skipping
     already-crawled baosonla_articles.jsonl & protected evaluation URLs.
Outputs to vov4_crawler/data/v11_overnight_crawl/vov4_phase2/ and bsl_phase2/.
"""
from __future__ import annotations

import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
import soundfile as sf
from bs4 import BeautifulSoup

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "vov4_crawler"))
import crawl_v11_overnight_sources as c1  # noqa: E402

OUT_ROOT = ROOT / "vov4_crawler/data/v11_overnight_crawl"


def crawl_vov4_phase2(max_articles: int = 160):
    out_dir = OUT_ROOT / "vov4_new"
    aud_dir = out_dir / "audio16"
    aud_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "vov4_phase2_articles.jsonl"

    done_ids = c1.existing_vov4_ids()
    for mf in (out_dir / "vov4_new_articles.jsonl", meta_path):
        if mf.exists():
            for l in mf.open(encoding="utf-8"):
                if l.strip():
                    done_ids.add(str(json.loads(l).get("id")))

    print(f"\n=== [Phase 2A] Discovering MORE VOV4 Hmong episodes (pages 5..20, skipping {len(done_ids)} IDs) ===", flush=True)
    found: list[tuple[str, str, str]] = []
    seen_ids: set[str] = set()
    for cat in c1.VOV4_CATEGORIES:
        max_p = 24 if "ban-lang" in cat or "hang-ngay" in cat else 14
        for page in range(4, max_p + 1):
            url = f"https://vov4.vov.vn/mong/{cat}?page={page}"
            try:
                r = requests.get(url, headers=c1.HEADERS, timeout=25)
                if r.status_code != 200:
                    break
                links = set(re.findall(r'href="(/mong/[^"]+-(\d{5,7})\.vov4)"', r.text))
                new_here = 0
                for rel, aid in links:
                    if aid in done_ids or aid in seen_ids:
                        continue
                    seen_ids.add(aid)
                    found.append((cat, aid, "https://vov4.vov.vn" + rel))
                    new_here += 1
                if new_here == 0 and page > 8:
                    break
                time.sleep(0.15)
            except Exception:
                break
    # Prioritize village voices first, then newest numeric IDs
    found.sort(key=lambda x: (1 if "ban-lang" in x[0] else 0, int(x[1])), reverse=True)
    found = found[:max_articles]
    print(f"  [Phase 2A] Queued {len(found)} fresh VOV4 articles (village first).", flush=True)

    def fetch_one(item):
        cat, aid, url = item
        try:
            r = requests.get(url, headers=c1.HEADERS, timeout=30)
            if r.status_code != 200:
                return None
            html = r.text
            aud_urls = re.findall(r'https?://[^\s"\'<>]+\.(?:mp3|m4a|wav)', html, re.I)
            aud_urls = [u for u in aud_urls if "vov" in u.lower() or "media" in u.lower() or "cdn" in u.lower() or u.endswith(".mp3")]
            if not aud_urls:
                return None
            aud_url = aud_urls[0]
            soup = BeautifulSoup(html, "html.parser")
            h1 = soup.find("h1")
            title = h1.get_text(" ", strip=True) if h1 else ""
            body = soup.select_one(".article-content, .content-detail, .detail-content, article") or soup
            paras = []
            for p in body.find_all("p"):
                t = p.get_text(" ", strip=True)
                if len(t.split()) >= 4 and not t.lower().startswith(("nguồn", "vov4", "ảnh:")):
                    paras.append(t)
            text = "\n".join(paras).strip()
            if len(text.split()) < 40:
                return None
            tmp_mp3 = aud_dir / f"{aid}.tmp.mp3"
            dst_wav = aud_dir / f"{aid}.wav"
            if not dst_wav.exists():
                with requests.get(aud_url, headers=c1.HEADERS, stream=True, timeout=60) as ar:
                    if ar.status_code != 200:
                        return None
                    with tmp_mp3.open("wb") as wf:
                        for ch in ar.iter_content(131072):
                            if ch:
                                wf.write(ch)
                ok = c1.to_wav16(tmp_mp3, dst_wav)
                try:
                    tmp_mp3.unlink()
                except Exception:
                    pass
                if not ok:
                    return None
            info = sf.info(str(dst_wav))
            return {
                "id": aid, "category": cat, "url": url, "title": title,
                "audio_url": aud_url, "wav": str(dst_wav),
                "dur": round(info.duration, 2), "n_words": len(text.split()), "text": text,
            }
        except Exception:
            return None

    saved = 0
    tot_s = 0.0
    with ThreadPoolExecutor(max_workers=4) as ex, meta_path.open("a", encoding="utf-8") as mf:
        futs = [ex.submit(fetch_one, it) for it in found]
        for i, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            if rec:
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
                saved += 1
                tot_s += rec["dur"]
            if i % 20 == 0 or i == len(found):
                print(f"  [Phase 2A] {i}/{len(found)} checked | saved={saved} ({tot_s/3600:.2f} hrs)", flush=True)
    print(f"[✓ Phase 2A] Saved {saved} MORE brand-new VOV4 episodes ({tot_s/3600:.2f} hrs) -> {meta_path}", flush=True)


def crawl_baosonla_new(max_articles: int = 120):
    out_dir = OUT_ROOT / "bsl_phase2"
    aud_dir = out_dir / "audio16"
    aud_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "bsl_new_articles.jsonl"

    seen_urls: set[str] = set()
    # Skip all already-crawled BSL articles & protected BSL probe URLs
    old_bsl = ROOT / "vov4_crawler/data/baosonla_asr/baosonla_articles.jsonl"
    if old_bsl.exists():
        for l in old_bsl.open(encoding="utf-8"):
            if l.strip():
                seen_urls.add(json.loads(l).get("url", ""))
    for rel in (
        "vov4_crawler/data/asr_baosonla_source_probe.json",
        "vov4_crawler/data/asr_baosonla_alignment_probe.json",
        "vov4_crawler/data/asr_baosonla_model_comparison.json",
    ):
        fp = ROOT / rel
        if fp.exists():
            for u in re.findall(r"https?://[^\s\"'<>]+", fp.read_text(encoding="utf-8", errors="replace")):
                seen_urls.add(u.strip())
    if meta_path.exists():
        for l in meta_path.open(encoding="utf-8"):
            if l.strip():
                seen_urls.add(json.loads(l).get("url", ""))

    base = "https://tm.baosonla.org.vn"
    cats = ["/thoi-su-chinh-tri", "/kinh-te", "/xa-hoi", "/van-hoa", "/du-lich", "/the-thao"]
    print(f"\n=== [Phase 2B] Discovering NEW Bao Son La Hmong articles (skipping {len(seen_urls)} existing/protected URLs) ===", flush=True)
    todo = []
    local_seen = set(seen_urls)
    for cat in cats:
        for p in range(1, 8):
            url = f"{base}{cat}.html" if p == 1 else f"{base}{cat}/trang-{p}.html"
            try:
                r = requests.get(url, headers=c1.HEADERS, timeout=20)
                if r.status_code != 200:
                    break
                for rel in set(re.findall(r'href="(/[a-z0-9-]+/[^"/]+\.html)"', r.text)):
                    if "/trang-" in rel:
                        continue
                    full = base + rel
                    if full not in local_seen:
                        local_seen.add(full)
                        todo.append((cat.lstrip("/"), full))
                time.sleep(0.15)
            except Exception:
                break
    todo = todo[:max_articles]
    print(f"  [Phase 2B] Found {len(todo)} brand-new Bao Son La candidate articles.", flush=True)

    def fetch_bsl(item):
        cat, url = item
        try:
            r = requests.get(url, headers=c1.HEADERS, timeout=25)
            if r.status_code != 200:
                return None
            html = r.text
            media = sorted(set(re.findall(r'https?://[^\s"\'<>]+\.(?:wav|mp3|m4a)', html, re.I)))
            if not media:
                return None
            soup = BeautifulSoup(html, "html.parser")
            h1 = soup.find("h1")
            title = h1.get_text(" ", strip=True) if h1 else ""
            body = soup.select_one(".fulltext, .detail-content, .article-content, .content-detail") or soup
            paras = [p.get_text(" ", strip=True) for p in body.find_all("p") if len(p.get_text(" ", strip=True).split()) >= 4]
            text = "\n".join(paras).strip()
            if len(text.split()) < 30:
                return None
            slug = re.sub(r"[^a-z0-9]+", "_", url.rsplit("/", 1)[-1].replace(".html", "").lower())[:48]
            tmp_aud = aud_dir / f"{slug}.tmp"
            dst_wav = aud_dir / f"{slug}.wav"
            if not dst_wav.exists():
                with requests.get(media[0], headers=c1.HEADERS, stream=True, timeout=60) as ar:
                    if ar.status_code != 200:
                        return None
                    with tmp_aud.open("wb") as wf:
                        for ch in ar.iter_content(131072):
                            if ch:
                                wf.write(ch)
                ok = c1.to_wav16(tmp_aud, dst_wav)
                try:
                    tmp_aud.unlink()
                except Exception:
                    pass
                if not ok:
                    return None
            info = sf.info(str(dst_wav))
            return {
                "id": slug, "category": cat, "url": url, "title": title,
                "audio_url": media[0], "wav": str(dst_wav),
                "dur": round(info.duration, 2), "n_words": len(text.split()), "text": text,
            }
        except Exception:
            return None

    saved = 0
    tot_s = 0.0
    with ThreadPoolExecutor(max_workers=4) as ex, meta_path.open("a", encoding="utf-8") as mf:
        futs = [ex.submit(fetch_bsl, it) for it in todo]
        for i, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            if rec:
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
                saved += 1
                tot_s += rec["dur"]
            if i % 20 == 0 or i == len(todo):
                print(f"  [Phase 2B] {i}/{len(todo)} checked | saved={saved} ({tot_s/3600:.2f} hrs)", flush=True)
    print(f"[✓ Phase 2B] Saved {saved} brand-new Bao Son La articles ({tot_s/3600:.2f} hrs) -> {meta_path}", flush=True)


if __name__ == "__main__":
    t0 = time.time()
    crawl_vov4_phase2(max_articles=160)
    crawl_baosonla_new(max_articles=120)
    print(f"\n[✓ PHASE 2 GOLD CRAWL DONE in {(time.time()-t0)/60:.1f} min]", flush=True)
