#!/usr/bin/env python3
"""V14 Conversational & Multi-Dialect Real-Human Hmong Speech Crawler (Zero-Leak, CPU-only, Disk-Safe).

Targets REAL EVERYDAY spoken Hmong (interviews, village vlogs, local propaganda, market conversations,
Hmong Daw / Cao Bang / Ha Giang / Lao Cai / Dien Bien / Son La / Lai Chau dialogues) to break the
VOV4 broadcast-studio ceiling via Noisy Student Dual-Teacher Self-Training.

- Deduplicates against ALL prior V11 & V13 crawled YouTube video IDs.
- Excludes songs, karaoke, music, dance, weddings, and unrelated ethnic languages.
- Captures 1.5s - 11.5s speech segments via adaptive RMS VAD (including natural short 2-4w utterances).
- Immediately deletes raw long audio after slicing to keep disk usage minimal.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
OUT_ROOT = ROOT / "vov4_crawler/data/v14_conversational"
RAW_TMP = OUT_ROOT / "raw_tmp"
SEG_DIR = OUT_ROOT / "vad_segments"

BAD_TITLE_RE = re.compile(
    r"(karaoke|nhạc|ca\s*nhạc|bài\s*hát|múa|nhảy|đám\s*cưới|remix|cover|mv\s|official\s*mv|"
    r"sáo\s*mông|khèn\s*mông|nhạc\s*không\s*lời|lofi|dj\s|beat\s|instrumental|"
    r"tiếng\s*trung|tiếng\s*thái|tiếng\s*tày|tiếng\s*dao|tiếng\s*khmer|tiếng\s*ê\s*đê|"
    r"nhạc\s*mông|hát\s*tiếng\s*mông|ca\s*sĩ|hài\s*kịch\s*nhạc|song|music|singing)",
    re.IGNORECASE,
)

GOOD_TITLE_RE = re.compile(
    r"(tiếng\s*mông|tieng\s*mong|người\s*mông|nguoi\s*mong|hmong|h['’]mông|mông\s*trắng|mông\s*hoa|hmoob)",
    re.IGNORECASE,
)

QUERIES = [
    ("cb_field",     'ytsearch15:"tiếng Mông" "Cao Bằng"'),
    ("cb_conv",      'ytsearch15:"người Mông" "Cao Bằng" nói chuyện OR phỏng vấn OR tuyên truyền'),
    ("hg_field",     'ytsearch15:"tiếng Mông" "Hà Giang" nói chuyện OR phỏng vấn OR đời sống'),
    ("hg_market",    'ytsearch12:"chợ phiên" "tiếng Mông" OR "người Mông"'),
    ("lc_field",     'ytsearch15:"tiếng Mông" "Lào Cai" OR "Sa Pa" phỏng vấn OR đời sống'),
    ("db_field",     'ytsearch15:"tiếng Mông" "Điện Biên" đời sống OR tuyên truyền OR phỏng vấn'),
    ("sl_field",     'ytsearch15:"tiếng Mông" "Sơn La" OR "Mộc Châu" nói chuyện OR tuyên truyền'),
    ("lch_field",    'ytsearch12:"tiếng Mông" "Lai Châu" tuyên truyền OR đời sống'),
    ("hmong_conv",   'ytsearch18:"học tiếng Mông giao tiếp" OR "giao tiếp tiếng Mông"'),
    ("hmong_talk",   'ytsearch18:"nói tiếng Mông" đời sống OR hướng dẫn OR trò chuyện'),
    ("hmong_daw_en", 'ytsearch15:"Hmong Daw" conversation OR lesson OR interview'),
    ("hmoob_talk",   'ytsearch15:"lus hmoob" OR "hais lus hmoob" conversation OR news OR talk'),
]


def load_seen_video_ids() -> set[str]:
    seen: set[str] = set()
    for p in (
        ROOT / "vov4_crawler/data/v13_multidialect/provincial_vad_manifest.jsonl",
        ROOT / "vov4_crawler/data/v11_overnight_crawl/manifest_all.jsonl",
        OUT_ROOT / "v14_vad_manifest.jsonl",
    ):
        if not p.exists():
            continue
        for line in p.open(encoding="utf-8"):
            if not line.strip():
                continue
            try:
                it = json.loads(line)
                vid = it.get("video_id") or ""
                if vid:
                    seen.add(vid)
                cid = it.get("id") or ""
                # extract 11-char YT id if embedded
                m = re.search(r"_([A-Za-z0-9_-]{11})_\d+$", cid)
                if m:
                    seen.add(m.group(1))
            except Exception:
                pass
    return seen


def rms_vad_slice(w: np.ndarray, sr: int = 16000, min_dur: float = 1.6, max_dur: float = 11.5) -> list[tuple[float, float, np.ndarray]]:
    frame = int(sr * 0.03)
    hop = int(sr * 0.015)
    if len(w) < sr * min_dur:
        return []
    n_frames = (len(w) - frame) // hop + 1
    # Vectorized RMS
    strides = (w.strides[0] * hop, w.strides[0])
    frames = np.lib.stride_tricks.as_strided(w, shape=(n_frames, frame), strides=strides)
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-10)
    noise_floor = float(np.percentile(rms, 20))
    thr = max(0.012, noise_floor * 2.4)
    speech = rms > thr

    gap_max = int(0.35 / 0.015)
    out_segs = []
    in_seg = False
    s_idx = 0
    gap = 0
    for i, val in enumerate(speech):
        if val:
            if not in_seg:
                in_seg = True
                s_idx = i
            gap = 0
        else:
            if in_seg:
                gap += 1
                if gap > gap_max:
                    e_idx = i - gap
                    st = max(0, s_idx * hop - int(0.12 * sr))
                    en = min(len(w), e_idx * hop + frame + int(0.15 * sr))
                    dur = (en - st) / sr
                    if min_dur <= dur <= max_dur:
                        seg = w[st:en]
                        if float(np.sqrt(np.mean(seg * seg))) >= 0.015:
                            out_segs.append((st / sr, en / sr, seg))
                    elif dur > max_dur:
                        # Split long speech at lowest-energy point in 6..10s window
                        cur = st
                        while (en - cur) / sr > max_dur:
                            win_a = cur + int(6.0 * sr)
                            win_b = min(en, cur + int(10.5 * sr))
                            chunk = w[win_a:win_b]
                            if len(chunk) > sr:
                                # Find quietest 100ms window
                                step_s = int(0.05 * sr)
                                n_w = (len(chunk) - int(0.1 * sr)) // step_s
                                if n_w > 0:
                                    best_k = min(
                                        range(n_w),
                                        key=lambda k: float(np.mean(chunk[k * step_s : k * step_s + int(0.1 * sr)] ** 2)),
                                    )
                                    cut = win_a + best_k * step_s
                                else:
                                    cut = cur + int(9.0 * sr)
                            else:
                                cut = cur + int(9.0 * sr)
                            seg = w[cur:cut]
                            if len(seg) / sr >= min_dur and float(np.sqrt(np.mean(seg * seg))) >= 0.015:
                                out_segs.append((cur / sr, cut / sr, seg))
                            cur = cut
                        if (en - cur) / sr >= min_dur:
                            seg = w[cur:en]
                            if float(np.sqrt(np.mean(seg * seg))) >= 0.015:
                                out_segs.append((cur / sr, en / sr, seg))
                    in_seg = False
                    gap = 0
    return out_segs


def search_videos(tag: str, query: str) -> list[dict]:
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--flat-playlist", "--dump-json", "--no-warnings", "--ignore-errors",
        query,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=60)
    out = []
    for line in r.stdout.splitlines():
        if not line.strip().startswith("{"):
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        vid = d.get("id") or ""
        title = d.get("title") or ""
        dur = float(d.get("duration") or 0)
        if not vid or dur < 45 or dur > 2100:
            continue
        if BAD_TITLE_RE.search(title) or not GOOD_TITLE_RE.search(title):
            continue
        out.append({"tag": tag, "video_id": vid, "title": title, "duration": dur})
    return out


def download_and_slice(item: dict, max_segs_per_vid: int = 85) -> list[dict]:
    vid = item["video_id"]
    tag = item["tag"]
    tmp_base = RAW_TMP / f"{tag}_{vid}"
    wav_path = RAW_TMP / f"{tag}_{vid}.wav"
    try:
        dl = subprocess.run(
            [
                sys.executable, "-m", "yt_dlp",
                "-f", "bestaudio/best",
                "--no-playlist", "--no-warnings", "--quiet",
                "-o", str(tmp_base) + ".%(ext)s",
                f"https://www.youtube.com/watch?v={vid}",
            ],
            capture_output=True, text=True, timeout=120,
        )
        cands = list(RAW_TMP.glob(f"{tag}_{vid}.*"))
        if dl.returncode != 0 or not cands:
            return []
        src_media = cands[0]
        # Convert via imageio_ffmpeg to 16kHz mono wav (cap at first 20 min to stay fast)
        ff = subprocess.run(
            [
                FFMPEG, "-y", "-loglevel", "error",
                "-i", str(src_media), "-t", "1200",
                "-ac", "1", "-ar", "16000", "-f", "wav", str(wav_path),
            ],
            capture_output=True, timeout=90,
        )
        src_media.unlink(missing_ok=True)
        if ff.returncode != 0 or not wav_path.exists():
            wav_path.unlink(missing_ok=True)
            return []

        w, sr = sf.read(str(wav_path), dtype="float32")
        wav_path.unlink(missing_ok=True)
        if w.ndim > 1:
            w = w.mean(axis=1)
        segs = rms_vad_slice(w, sr)
        if len(segs) > max_segs_per_vid:
            # Uniformly sample across video to maximize speaker & topic diversity
            idxs = np.linspace(0, len(segs) - 1, max_segs_per_vid, dtype=int)
            segs = [segs[i] for i in idxs]

        records = []
        for idx, (st, en, seg) in enumerate(segs):
            cid = f"v14_{tag}_{vid}_{idx:03d}"
            out_wav = SEG_DIR / f"{cid}.wav"
            sf.write(str(out_wav), seg, 16000, subtype="PCM_16")
            records.append({
                "id": cid,
                "province": tag,
                "video_id": vid,
                "title": item["title"],
                "wav": str(out_wav),
                "dur_sec": round(len(seg) / 16000.0, 2),
            })
        return records
    except Exception:
        for f in RAW_TMP.glob(f"{tag}_{vid}.*"):
            f.unlink(missing_ok=True)
        return []


def main():
    t0 = time.time()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    RAW_TMP.mkdir(parents=True, exist_ok=True)
    SEG_DIR.mkdir(parents=True, exist_ok=True)

    seen_ids = load_seen_video_ids()
    print(f"[V14 Crawler] Loaded {len(seen_ids)} prior seen video IDs to skip.", flush=True)

    candidates: list[dict] = []
    local_seen = set(seen_ids)
    for tag, q in QUERIES:
        try:
            vids = search_videos(tag, q)
        except Exception as e:
            print(f"  [WARN] search {tag} failed: {e}", flush=True)
            continue
        added = 0
        for v in vids:
            if v["video_id"] not in local_seen:
                local_seen.add(v["video_id"])
                candidates.append(v)
                added += 1
                if added >= 8:  # max 8 fresh videos per query -> ~70-90 diverse videos (~12-20h)
                    break
        print(f"  [Search] {tag:14s}: +{added} fresh videos (total queue={len(candidates)})", flush=True)

    print(f"\n[V14 Crawler] Downloading & VAD-slicing {len(candidates)} fresh videos with 4 threads...", flush=True)
    mf_path = OUT_ROOT / "v14_vad_manifest.jsonl"
    tot_segs = 0
    tot_sec = 0.0
    done_vids = 0
    by_tag: dict[str, int] = {}

    with ThreadPoolExecutor(max_workers=4) as ex, mf_path.open("a", encoding="utf-8") as fout:
        futs = {ex.submit(download_and_slice, c): c for c in candidates}
        for fut in as_completed(futs):
            done_vids += 1
            recs = fut.result()
            if recs:
                for r in recs:
                    fout.write(json.dumps(r, ensure_ascii=False) + "\n")
                    tot_segs += 1
                    tot_sec += float(r["dur_sec"])
                    by_tag[r["province"]] = by_tag.get(r["province"], 0) + 1
                fout.flush()
            if done_vids % 8 == 0 or done_vids == len(candidates):
                print(
                    f"  [Progress] {done_vids}/{len(candidates)} videos | segs={tot_segs:,} ({tot_sec/3600:.2f}h) in {time.time()-t0:.1f}s",
                    flush=True,
                )

    print(f"\n[✓] V14 Conversational Crawl DONE: {tot_segs:,} segments ({tot_sec/3600:.2f}h) -> {mf_path}")
    print("  By tag:", json.dumps(by_tag, ensure_ascii=False))


if __name__ == "__main__":
    main()
