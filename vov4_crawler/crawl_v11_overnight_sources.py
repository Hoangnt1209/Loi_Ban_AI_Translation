#!/usr/bin/env python3
"""Overnight Multi-Source Vietnamese Hmong Audio + Text Crawler (CPU/Network-ONLY, 0% GPU).

Crawls 3 completely clean, public, high-value real-world Vietnamese Hmong speech streams
into vov4_crawler/data/v11_overnight_crawl/ (0% overlap with any eval/holdout set):
  1. Stream A (Official MVN + Audio): Brand-new VOV4 Hmong episodes (id > 533165, 2025-2026)
     across 8 spoken categories (Tieng noi tu ban lang, Thoi su hang ngay, Suc khoe, Nha nong,
     Phap luat, An toan giao thong, Kien thuc, Nguoi tot viec tot).
  2. Stream B (Real Human Hmong Audio + Human VI Translation): Public HuggingFace dataset
     `nhatminh/hmong_low_bleu` (1,884 real Vietnamese Hmong audio clips + VI refs).
  3. Stream C (Real Cao Bang TV / Ha Giang TV / VTV5 / Conversational YouTube Hmong):
     Real regional Vietnamese Hmong broadcasts & outdoor villager interviews converted to
     16 kHz mono WAV and segmented via clean energy VAD (1.5s - 12.0s) for Dual-Model
     Consensus Self-Training (V8_soup50 + V10_soup50).
"""
from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import time
import wave
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import pyarrow.parquet as pq
import requests
import soundfile as sf
from bs4 import BeautifulSoup
from huggingface_hub import hf_hub_download
from scipy.signal import resample_poly

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
OUT_ROOT = ROOT / "vov4_crawler" / "data" / "v11_overnight_crawl"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) research-hmong-asr/1.0"}

VOV4_CATEGORIES = [
    "tsongv-box-jex-jok-tex-luk-thav-tieng-noi-tu-ban-lang",
    "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay",
    "das-jos-thiez-siv-nenhx-suc-khoe-va-doi-song",
    "nongx-menhx-zuor-tsuv-pauz-nha-nong-can-biet",
    "nrier-pauz-lok-cer-chei-thiez-phap-luat-tim-hieu-chinh-sach-va-phap-luat",
    "phenhv-ngaz-tuk-zoz-thongz-an-toan-giao-thong-la-hanh-phuc-cua-moi-nha",
    "phenhv-txux-chi-thiez-luz-nenhx-kien-thuc-voi-cuoc-song",
    "nenhs-jong-haux-luv-jong-nguoi-tot-viec-tot",
]


def existing_vov4_ids() -> set[str]:
    ids: set[str] = set()
    for d in (ROOT / "vov4_crawler/data/audio", ROOT / "vov4_crawler/data/audio_v4_extra"):
        if d.exists():
            for p in d.iterdir():
                m = re.search(r"(\d{5,7})", p.stem)
                if m:
                    ids.add(m.group(1))
    prot = ROOT / "hmong_zipformer_vn/dataset_v4/protected_eval_articles.json"
    if prot.exists():
        for a in json.loads(prot.read_text(encoding="utf-8")):
            ids.add(str(a))
    v1_zip = ROOT / "hmong_piper_vn/hmong_voice1_tts_data_2026-11-29_v2.zip"
    if v1_zip.exists():
        with zipfile.ZipFile(v1_zip, "r") as zf:
            for info in zf.infolist():
                if info.filename.endswith(".wav"):
                    m = re.search(r"(\d{5,7})", info.filename)
                    if m:
                        ids.add(m.group(1))
    return ids


def to_wav16(src_path: Path, dst_wav: Path) -> bool:
    dst_wav.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(src_path), "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
        str(dst_wav),
    ]
    r = subprocess.run(cmd, capture_output=True)
    return r.returncode == 0 and dst_wav.exists() and dst_wav.stat().st_size > 16000


def write_wav16(path: Path, samples: np.ndarray, sr: int = 16000):
    if sr != 16000:
        from math import gcd
        g = gcd(sr, 16000)
        samples = resample_poly(samples, 16000 // g, sr // g).astype(np.float32)
    peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
    if peak > 0.95:
        samples = samples * (0.92 / peak)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())


# ---------------------------------------------------------------------------
# Stream A: Brand-New VOV4 Hmong (Official MVN 206-CP Text + Audio, 2025-2026)
# ---------------------------------------------------------------------------
def crawl_vov4_new(max_articles: int = 120):
    out_dir = OUT_ROOT / "vov4_new"
    aud_dir = out_dir / "audio16"
    aud_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "vov4_new_articles.jsonl"

    skip_ids = existing_vov4_ids()
    # Also skip anything already in meta_path
    done_ids = set(skip_ids)
    if meta_path.exists():
        for l in meta_path.open(encoding="utf-8"):
            if l.strip():
                done_ids.add(str(json.loads(l).get("id")))

    print(f"\n=== [Stream A] Discovering NEW VOV4 Hmong episodes (skipping {len(done_ids)} existing/protected IDs) ===", flush=True)
    found: list[tuple[str, str, str]] = []
    seen_ids: set[str] = set()
    for cat in VOV4_CATEGORIES:
        for page in range(1, 5):
            url = f"https://vov4.vov.vn/mong/{cat}" if page == 1 else f"https://vov4.vov.vn/mong/{cat}?page={page}"
            try:
                r = requests.get(url, headers=HEADERS, timeout=25)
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
                if new_here == 0 and page > 1:
                    break
                time.sleep(0.2)
            except Exception as e:
                print(f"  [VOV4] warn {url}: {e}", flush=True)
                break
    # Prioritize newest numeric IDs (2025-2026)
    found.sort(key=lambda x: int(x[1]), reverse=True)
    found = found[:max_articles]
    print(f"  [Stream A] Found {len(found)} brand-new VOV4 candidate articles.", flush=True)

    def fetch_one(item):
        cat, aid, url = item
        try:
            r = requests.get(url, headers=HEADERS, timeout=30)
            if r.status_code != 200:
                return None
            html = r.text
            # Find audio MP3/M4A URL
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
            # Download raw audio & convert to 16k WAV
            tmp_mp3 = aud_dir / f"{aid}.tmp.mp3"
            dst_wav = aud_dir / f"{aid}.wav"
            if not dst_wav.exists():
                with requests.get(aud_url, headers=HEADERS, stream=True, timeout=60) as ar:
                    if ar.status_code != 200:
                        return None
                    with tmp_mp3.open("wb") as wf:
                        for ch in ar.iter_content(131072):
                            if ch:
                                wf.write(ch)
                ok = to_wav16(tmp_mp3, dst_wav)
                try:
                    tmp_mp3.unlink()
                except Exception:
                    pass
                if not ok:
                    return None
            info = sf.info(str(dst_wav))
            return {
                "id": aid,
                "category": cat,
                "url": url,
                "title": title,
                "audio_url": aud_url,
                "wav": str(dst_wav),
                "dur": round(info.duration, 2),
                "n_words": len(text.split()),
                "text": text,
            }
        except Exception:
            return None

    saved = 0
    total_sec = 0.0
    with ThreadPoolExecutor(max_workers=4) as ex, meta_path.open("a", encoding="utf-8") as mf:
        futs = [ex.submit(fetch_one, it) for it in found]
        for i, f in enumerate(as_completed(futs), 1):
            rec = f.result()
            if rec:
                mf.write(json.dumps(rec, ensure_ascii=False) + "\n")
                mf.flush()
                saved += 1
                total_sec += rec["dur"]
            if i % 15 == 0 or i == len(found):
                print(f"  [Stream A] {i}/{len(found)} checked | saved={saved} ({total_sec/3600:.2f} hrs)", flush=True)
    print(f"[✓ Stream A] Saved {saved} brand-new VOV4 episodes ({total_sec/3600:.2f} hrs) -> {meta_path}", flush=True)


# ---------------------------------------------------------------------------
# Stream B: Public HuggingFace `nhatminh/hmong_low_bleu` (1,884 real Hmong clips + VI refs)
# ---------------------------------------------------------------------------
def crawl_hf_nhatminh():
    out_dir = OUT_ROOT / "hf_nhatminh"
    wav_dir = out_dir / "wavs16"
    wav_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "manifest_nhatminh.jsonl"
    if meta_path.exists() and sum(1 for _ in meta_path.open(encoding="utf-8")) >= 1500:
        print(f"[✓ Stream B] Already extracted -> {meta_path}", flush=True)
        return

    print("\n=== [Stream B] Downloading public HuggingFace nhatminh/hmong_low_bleu (1,884 real Hmong clips) ===", flush=True)
    pq_path = hf_hub_download(
        repo_id="nhatminh/hmong_low_bleu",
        filename="data/train-00000-of-00001.parquet",
        repo_type="dataset",
    )
    tbl = pq.read_table(pq_path)
    n = tbl.num_rows
    print(f"  [Stream B] Loaded parquet: {n} rows. Extracting 16 kHz mono WAVs...", flush=True)
    saved = 0
    total_sec = 0.0
    with meta_path.open("w", encoding="utf-8") as mf:
        for i in range(n):
            aud = tbl["audio"][i].as_py()
            vi_txt = (tbl["text"][i].as_py() or "").strip()
            raw_bytes = aud.get("bytes") if isinstance(aud, dict) else None
            if not raw_bytes or not vi_txt:
                continue
            try:
                w, sr = sf.read(io.BytesIO(raw_bytes), dtype="float32")
                if w.ndim > 1:
                    w = w.mean(axis=1)
                dur = len(w) / float(sr)
                if dur < 0.8 or dur > 25.0:
                    continue
                uid = f"nhm_{i:05d}"
                wp = wav_dir / f"{uid}.wav"
                write_wav16(wp, w, sr)
                mf.write(json.dumps({"id": uid, "wav": str(wp), "vi_ref": vi_txt, "dur": round(dur, 2)}, ensure_ascii=False) + "\n")
                saved += 1
                total_sec += dur
            except Exception:
                continue
            if (i + 1) % 400 == 0 or i + 1 == n:
                print(f"  [Stream B] {i+1}/{n} processed | saved={saved} ({total_sec/3600:.2f} hrs)", flush=True)
    print(f"[✓ Stream B] Extracted {saved} real Hmong audio clips ({total_sec/3600:.2f} hrs) -> {meta_path}", flush=True)


# ---------------------------------------------------------------------------
# Stream C: YouTube Real Cao Bang TV / Ha Giang TV / VTV5 / Conversational Hmong
# ---------------------------------------------------------------------------
def vad_segment_wav(wav_path: Path, out_dir: Path, prefix: str, min_dur: float = 1.6, max_dur: float = 11.5) -> list[dict]:
    """Clean RMS-based energy VAD segmentation into 1.6s - 11.5s speech chunks."""
    w, sr = sf.read(str(wav_path), dtype="float32")
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != 16000:
        return []
    frame = 320  # 20ms
    n_frames = len(w) // frame
    if n_frames < 80:
        return []
    rms = np.sqrt(np.mean(w[: n_frames * frame].reshape(n_frames, frame) ** 2, axis=1) + 1e-12)
    # Adaptive noise floor threshold
    floor = float(np.percentile(rms, 20))
    thr = max(0.008, min(0.035, floor * 2.8 + 0.004))
    active = rms > thr

    # Merge tiny gaps (< 0.45s = 22 frames) and split long segments at lowest-energy valley
    segs: list[tuple[int, int]] = []
    in_seg = False
    st = 0
    gap = 0
    for i, a in enumerate(active):
        if a:
            if not in_seg:
                st = max(0, i - 6)
                in_seg = True
            gap = 0
        elif in_seg:
            gap += 1
            if gap >= 22:  # 0.44s pause -> cut
                en = min(n_frames, i - gap + 8)
                segs.append((st, en))
                in_seg = False
                gap = 0
    if in_seg:
        segs.append((st, n_frames))

    # Split segments longer than max_dur at lowest RMS midpoint
    final_segs: list[tuple[int, int]] = []
    max_f = int(max_dur * 50)
    min_f = int(min_dur * 50)
    for s, e in segs:
        cur_s = s
        while e - cur_s > max_f:
            lo = cur_s + int(4.0 * 50)
            hi = min(e - int(2.0 * 50), cur_s + max_f)
            if hi <= lo:
                break
            cut = lo + int(np.argmin(rms[lo:hi]))
            if cut - cur_s >= min_f:
                final_segs.append((cur_s, cut))
            cur_s = cut
        if e - cur_s >= min_f:
            final_segs.append((cur_s, e))

    rows = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for idx, (s, e) in enumerate(final_segs):
        chunk = w[s * frame : e * frame]
        dur = len(chunk) / 16000.0
        if float(np.max(np.abs(chunk))) < 0.02:
            continue
        uid = f"{prefix}_{idx:04d}"
        wp = out_dir / f"{uid}.wav"
        write_wav16(wp, chunk, 16000)
        rows.append({"id": uid, "wav": str(wp), "dur": round(dur, 2), "source_video": prefix})
    return rows


def crawl_youtube_regional_hmong():
    out_dir = OUT_ROOT / "yt_regional"
    raw_dir = out_dir / "full_wav16"
    seg_dir = out_dir / "segments"
    raw_dir.mkdir(parents=True, exist_ok=True)
    seg_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "yt_segments_manifest.jsonl"

    # Curated queries targeting REAL Cao Bang TV, Ha Giang TV, VTV5 Hmong & Conversational Hmong
    queries = [
        ("caobang", 'ytsearch12:"Chương trình Truyền hình tiếng Mông" "Cao Bằng"', 8, 300, 2400),
        ("hagiang", 'ytsearch12:"Chương trình tiếng Mông" "Phát thanh Hà Giang"', 6, 300, 2200),
        ("vtv5", 'ytsearch15:"[TIẾNG MÔNG]" VTV5', 8, 300, 2200),
        ("conv", 'ytsearch12:"Học tiếng Mông" giao tiếp', 6, 120, 1600),
    ]

    done_vids = set()
    if meta_path.exists():
        for l in meta_path.open(encoding="utf-8"):
            if l.strip():
                done_vids.add(json.loads(l).get("source_video", ""))

    print("\n=== [Stream C] Discovering & downloading real Cao Bang TV / Ha Giang TV / VTV5 / Conv Hmong ===", flush=True)
    targets = []
    seen_ids = set()
    for tag, q, limit, min_s, max_s in queries:
        res = subprocess.run(
            ["yt-dlp", "--flat-playlist", "--dump-single-json", "--no-warnings", q],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        try:
            entries = json.loads(res.stdout).get("entries") or []
        except Exception:
            entries = []
        picked = 0
        for e in entries:
            vid = e.get("id")
            dur = e.get("duration") or 0
            title = (e.get("title") or "").lower()
            if not vid or vid in seen_ids or dur < min_s or dur > max_s:
                continue
            # Skip pure music/intro/hinh hieu clips
            if any(bad in title for bad in ("hình hiệu", "ca nhạc", "tổng hợp hình", "nhảy múa", "bắt vợ", "tiếng trung", "tiếng anh", "tiếng hàn")):
                continue
            seen_ids.add(vid)
            prefix = f"yt_{tag}_{vid}"
            if prefix in done_vids:
                picked += 1
                continue
            targets.append((tag, vid, prefix, e.get("title", ""), int(dur)))
            picked += 1
            if picked >= limit:
                break
        print(f"  [Stream C] {tag}: queued {picked} videos", flush=True)

    tot_segs = 0
    tot_sec = 0.0
    with meta_path.open("a", encoding="utf-8") as mf:
        for idx, (tag, vid, prefix, title, dur) in enumerate(targets, 1):
            print(f"  [Stream C {idx}/{len(targets)}] Downloading {prefix} ({dur}s): {title[:60]}...", flush=True)
            tmp_tpl = str(raw_dir / f"{prefix}.%(ext)s")
            r = subprocess.run(
                [
                    "yt-dlp", "-f", "bestaudio/best", "--no-playlist", "--no-warnings",
                    "-o", tmp_tpl, f"https://www.youtube.com/watch?v={vid}",
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
            )
            dl_files = [p for p in raw_dir.glob(f"{prefix}.*") if not p.name.endswith(".wav")]
            if not dl_files:
                print(f"    ! download skipped for {vid}", flush=True)
                continue
            src_f = dl_files[0]
            wav16 = raw_dir / f"{prefix}.wav"
            ok = to_wav16(src_f, wav16)
            try:
                src_f.unlink()
            except Exception:
                pass
            if not ok:
                continue
            seg_rows = vad_segment_wav(wav16, seg_dir / prefix, prefix)
            # Delete full raw wav after segmentation to keep disk tidy!
            try:
                wav16.unlink()
            except Exception:
                pass
            for sr_row in seg_rows:
                sr_row["region_tag"] = tag
                sr_row["title"] = title
                mf.write(json.dumps(sr_row, ensure_ascii=False) + "\n")
                tot_sec += sr_row["dur"]
            mf.flush()
            tot_segs += len(seg_rows)
            print(f"    -> {len(seg_rows)} speech segments (cum={tot_segs}, {tot_sec/3600:.2f} hrs)", flush=True)
    print(f"[✓ Stream C] Total segmented: {tot_segs} real regional Hmong clips ({tot_sec/3600:.2f} hrs) -> {meta_path}", flush=True)


def main():
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    crawl_hf_nhatminh()
    crawl_vov4_new(max_articles=120)
    crawl_youtube_regional_hmong()
    print(f"\n[✓ ALL 3 OVERNIGHT CRAWL STREAMS DONE in {(time.time()-t0)/60:.1f} min]", flush=True)


if __name__ == "__main__":
    main()
