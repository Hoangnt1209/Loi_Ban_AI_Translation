#!/usr/bin/env python3
"""Download 160 untouched official-text VOV4 Hmong daily broadcasts from articles.jsonl
(CPU/Network-ONLY, 0% GPU) into vov4_crawler/data/v11_overnight_crawl/vov4_backlog/
strictly skipping all existing/downloaded/protected IDs.
"""
from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests
import soundfile as sf

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "vov4_crawler"))
import crawl_v11_overnight_sources as c1  # noqa: E402

OUT_DIR = ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_backlog"
AUD_DIR = OUT_DIR / "audio16"
META_PATH = OUT_DIR / "vov4_backlog_articles.jsonl"


def main(limit: int = 160):
    t0 = time.time()
    AUD_DIR.mkdir(parents=True, exist_ok=True)
    skip = c1.existing_vov4_ids()
    for mf in (
        ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/vov4_new_articles.jsonl",
        ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/vov4_phase2_articles.jsonl",
        META_PATH,
    ):
        if mf.exists():
            for l in mf.open(encoding="utf-8"):
                if l.strip():
                    skip.add(str(json.loads(l).get("id")))

    cands = []
    seen = set()
    with (ROOT / "vov4_crawler/data/articles.jsonl").open(encoding="utf-8") as f:
        for l in f:
            if not l.strip():
                continue
            r = json.loads(l)
            aid = str(r.get("id", ""))
            if not aid or aid in skip or aid in seen:
                continue
            if r.get("audio") and r.get("n_words", 0) >= 200 and r.get("category") == "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay":
                seen.add(aid)
                cands.append(r)

    cands.sort(key=lambda r: int(r["id"]) if str(r["id"]).isdigit() else 0, reverse=True)
    cands = cands[:limit]
    print(f"[vov4_backlog] Downloading {len(cands)} untouched official-text VOV4 episodes (skipping {len(skip)})...", flush=True)

    def dl_one(r):
        aid = str(r["id"])
        aud_url = r["audio"]
        if isinstance(aud_url, list):
            aud_url = aud_url[0]
        dst_wav = AUD_DIR / f"{aid}.wav"
        tmp_mp3 = AUD_DIR / f"{aid}.tmp.mp3"
        try:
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
            paras = r.get("paragraphs") or []
            text = "\n".join(paras) if paras else (r.get("text") or "")
            if len(text.split()) < 40:
                return None
            return {
                "id": aid,
                "category": r.get("category", ""),
                "url": r.get("url", ""),
                "title": r.get("title", ""),
                "wav": str(dst_wav),
                "dur": round(info.duration, 2),
                "n_words": len(text.split()),
                "text": text,
            }
        except Exception:
            try:
                tmp_mp3.unlink()
            except Exception:
                pass
            return None

    saved = 0
    tot_s = 0.0
    with ThreadPoolExecutor(max_workers=4) as ex, META_PATH.open("a", encoding="utf-8") as mf:
        futs = [ex.submit(dl_one, r) for r in cands]
        for i, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            if rec:
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
                saved += 1
                tot_s += rec["dur"]
            if i % 20 == 0 or i == len(cands):
                print(f"  [vov4_backlog] {i}/{len(cands)} | saved={saved} ({tot_s/3600:.2f} hrs)", flush=True)
    print(f"[✓ vov4_backlog] Saved {saved} untouched VOV4 episodes ({tot_s/3600:.2f} hrs) in {(time.time()-t0)/60:.1f} min -> {META_PATH}", flush=True)


if __name__ == "__main__":
    main(160)
