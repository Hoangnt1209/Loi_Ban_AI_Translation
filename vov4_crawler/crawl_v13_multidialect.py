#!/usr/bin/env python3
"""V13 Multi-Dialect Hmong Audio Crawler (Zero-Leak, Disk-Safe).

Crawls fresh multi-dialect Hmong speech across Vietnam & Hmong Daw:
  1. HuggingFace `Pakorn2112/hmong-dataset-audio-v1` (train-00000 + train-00001)
     - Strictly excludes ALL 50 held-out clips in evaluation/pakorn_hmong_daw_50/manifest.json
       plus all protected NMT/ASR eval strings.
     - Filters out English/digit-heavy clips, converts clean RPA -> MVN, saves 16kHz WAVs.
  2. Official Provincial Hmong TV Broadcasts via `yt-dlp`:
     - Cao Bang, Ha Giang, Nghe An, Dien Bien, Lai Chau, Yen Bai, Lao Cai, Dak Lak, VTV5
     - Strict title filter (MUST contain Hmong broadcast keywords; excludes music/karaoke/non-Hmong).
     - Deduplicates against prior V11 downloaded video IDs.
     - Slices into clean 2.0-12.0s speech segments via RMS VAD and immediately deletes raw long WAVs
       to keep C: disk usage minimal.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import pyarrow.parquet as pq
import soundfile as sf
from huggingface_hub import hf_hub_download

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "qwen25_hmong_mvn_package/g4_v25"))
from rpa_mvn_phonetic import rpa_to_mvn_text  # noqa: E402

OUT_ROOT = ROOT / "vov4_crawler/data/v13_multidialect"
PAKORN_DIR = OUT_ROOT / "pakorn_daw_train"
PROV_RAW_DIR = OUT_ROOT / "provincial_raw_tmp"
PROV_SEG_DIR = OUT_ROOT / "provincial_vad_segments"

BAD_PAKORN_RE = re.compile(
    r"[0-9]|Committee|National|Facebook|YouTube|TikTok|COVID|USD|BBC|VOA|Radio|http|www\.|@",
    re.IGNORECASE,
)
GOOD_TITLE_RE = re.compile(
    r"(tiếng\s*mông|tieng\s*mong|truyền\s*hình\s*tiếng\s*mông|chương\s*trình\s*tiếng\s*mông|bản\s*tin\s*tiếng\s*mông|thời\s*sự\s*tiếng\s*mông)",
    re.IGNORECASE,
)
BAD_TITLE_RE = re.compile(
    r"(karaoke|nhạc|ca\s*nhạc|bài\s*hát|múa|nhảy|đám\s*cưới|tiếng\s*trung|tiếng\s*thái|tiếng\s*tày|tiếng\s*dao|tiếng\s*khmer|tiếng\s*ê\s*đê|remix|cover|hình\s*hiệu|intro)",
    re.IGNORECASE,
)

PROVINCE_QUERIES = [
    ("caobang_tv",   'ytsearch15:"Chương trình Truyền hình tiếng Mông" "Cao Bằng"'),
    ("hagiang_tv",   'ytsearch15:"tiếng Mông" "Hà Giang"'),
    ("nghean_tv",    'ytsearch15:"tiếng Mông" "Nghệ An"'),
    ("dienbien_tv",  'ytsearch15:"tiếng Mông" "Điện Biên"'),
    ("laichau_tv",   'ytsearch15:"tiếng Mông" "Lai Châu"'),
    ("yenbai_tv",    'ytsearch15:"tiếng Mông" "Yên Bái"'),
    ("laocai_tv",    'ytsearch15:"tiếng Mông" "Lào Cai"'),
    ("daklak_tv",    'ytsearch15:"tiếng Mông" "Đắk Lắk"'),
    ("sonla_tv",     'ytsearch15:"tiếng Mông" "Sơn La"'),
    ("vtv5_hmong",   'ytsearch15:"[TIẾNG MÔNG]" VTV5'),
]


def norm_key(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (s or "").lower())).strip()


def load_forbidden_texts() -> set[str]:
    forb: set[str] = set()
    pk50 = ROOT / "evaluation/pakorn_hmong_daw_50/manifest.json"
    if pk50.exists():
        for it in json.loads(pk50.read_text(encoding="utf-8")):
            forb.add(norm_key(it.get("rpa_ref", "")))
            forb.add(norm_key(it.get("mvn_ref", "")))
    for p in (
        ROOT / "evaluation/adversarial_field_80.json",
        ROOT / "evaluation/adversarial_auditor2_60.json",
    ):
        if p.exists():
            for it in json.loads(p.read_text(encoding="utf-8")):
                if it.get("src"):
                    forb.add(norm_key(it["src"]))
    return forb


def crawl_pakorn_daw_train(forb: set[str]) -> dict:
    PAKORN_DIR.mkdir(parents=True, exist_ok=True)
    mf_path = OUT_ROOT / "pakorn_daw_train_manifest.jsonl"
    kept = skipped_leak = skipped_bad = 0
    tot_sec = 0.0
    seen_rpa: set[str] = set()

    with mf_path.open("w", encoding="utf-8") as fout:
        for shard in ("train-00000.parquet", "train-00001.parquet"):
            try:
                pq_path = hf_hub_download("Pakorn2112/hmong-dataset-audio-v1", shard, repo_type="dataset")
            except Exception as e:
                print(f"[WARN] Could not fetch {shard}: {e}", flush=True)
                continue
            t = pq.read_table(pq_path)
            print(f"[Pakorn] Loaded {shard}: {t.num_rows} rows", flush=True)
            for i in range(t.num_rows):
                txt = (t["text"][i].as_py() or "").strip()
                if not txt or len(txt.split()) < 4 or BAD_PAKORN_RE.search(txt):
                    skipped_bad += 1
                    continue
                nk_rpa = norm_key(txt)
                mvn = norm_key(rpa_to_mvn_text(txt))
                if not mvn or nk_rpa in forb or mvn in forb or nk_rpa in seen_rpa:
                    skipped_leak += 1
                    continue
                aud = t["audio"][i].as_py()
                if not isinstance(aud, dict) or not aud.get("bytes"):
                    skipped_bad += 1
                    continue
                try:
                    w, sr = sf.read(io.BytesIO(aud["bytes"]), dtype="float32")
                except Exception:
                    skipped_bad += 1
                    continue
                if w.ndim > 1:
                    w = w.mean(axis=1)
                if sr != 16000:
                    idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
                    w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
                dur = len(w) / 16000.0
                if dur < 1.8 or dur > 15.0:
                    skipped_bad += 1
                    continue
                seen_rpa.add(nk_rpa)
                cid = f"pkdaw_{kept:04d}"
                wp = PAKORN_DIR / f"{cid}.wav"
                sf.write(str(wp), w, 16000, subtype="PCM_16")
                rec = {
                    "id": cid,
                    "source": "pakorn_hmong_daw",
                    "dialect": "hmong_daw",
                    "wav": str(wp),
                    "rpa_text": txt,
                    "text": mvn,
                    "gender": t["gender"][i].as_py() or "",
                    "dur_sec": round(dur, 2),
                }
                fout.write(json.dumps(rec, ensure_ascii=False) + "\n")
                kept += 1
                tot_sec += dur
    print(f"[✓] Pakorn Hmong Daw train: kept={kept} clips ({tot_sec/3600:.2f}h) | skipped_leak={skipped_leak} | skipped_bad={skipped_bad}", flush=True)
    return {"kept": kept, "hours": round(tot_sec / 3600.0, 2), "skipped_leak": skipped_leak}


def rms_vad_slice(w: np.ndarray, sr: int = 16000, min_dur: float = 2.2, max_dur: float = 11.5) -> list[tuple[float, float, np.ndarray]]:
    frame = int(sr * 0.03)  # 30ms
    hop = int(sr * 0.015)   # 15ms
    if len(w) < sr * min_dur:
        return []
    n_frames = (len(w) - frame) // hop + 1
    rms = np.empty(n_frames, dtype=np.float32)
    for i in range(n_frames):
        seg = w[i * hop : i * hop + frame]
        rms[i] = np.sqrt(np.mean(seg * seg) + 1e-10)
    # Adaptive threshold
    noise_floor = float(np.percentile(rms, 20))
    thr = max(0.012, noise_floor * 2.5)
    speech = rms > thr

    # Smooth gaps <= 0.35s (~23 hops)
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
                    out_segs.append((s_idx * hop, min(len(w), e_idx * hop + frame)))
                    in_seg = False
    if in_seg:
        out_segs.append((s_idx * hop, len(w)))

    # Filter & split long segments cleanly
    clips = []
    pad = int(sr * 0.15)
    for a, b in out_segs:
        a = max(0, a - pad)
        b = min(len(w), b + pad)
        dur = (b - a) / sr
        if dur < min_dur:
            continue
        if dur <= max_dur:
            clips.append((a / sr, b / sr, w[a:b]))
        else:
            # Chunk long monologue into ~8.5s windows at local lowest-energy point
            cur = a
            while (b - cur) / sr >= min_dur:
                target_end = min(b, cur + int(sr * 9.0))
                if target_end < b:
                    # find quietest 0.1s spot in [cur+6s, cur+10.5s]
                    lo = cur + int(sr * 6.0)
                    hi = min(b - int(sr * 0.2), cur + int(sr * 10.5))
                    if hi > lo:
                        best_p = target_end
                        best_e = 1e9
                        for p in range(lo, hi, int(sr * 0.1)):
                            e = float(np.mean(w[p : p + int(sr * 0.1)] ** 2))
                            if e < best_e:
                                best_e = e
                                best_p = p
                        target_end = best_p
                if (target_end - cur) / sr >= min_dur:
                    clips.append((cur / sr, target_end / sr, w[cur:target_end]))
                cur = target_end
    return clips


def load_seen_video_ids() -> set[str]:
    seen = set()
    v11_yt = ROOT / "vov4_crawler/data/v11_overnight_crawl/yt_regional/yt_segments_manifest.jsonl"
    if v11_yt.exists():
        for line in v11_yt.open(encoding="utf-8", errors="ignore"):
            m = re.search(r'"source_video"\s*:\s*"[^"]*_([A-Za-z0-9_-]{11})"', line)
            if m:
                seen.add(m.group(1))
    return seen


def crawl_provincial_tv(max_per_prov: int = 5) -> dict:
    PROV_RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROV_SEG_DIR.mkdir(parents=True, exist_ok=True)
    mf_path = OUT_ROOT / "provincial_vad_manifest.jsonl"
    seen_ids = load_seen_video_ids()
    print(f"[Provincial TV] Loaded {len(seen_ids)} previously seen video IDs for dedup", flush=True)

    stats = {}
    tot_clips = 0
    tot_sec = 0.0

    with mf_path.open("w", encoding="utf-8") as fout:
        for prov, query in PROVINCE_QUERIES:
            print(f"\n[Provincial TV] Searching {prov}: {query}", flush=True)
            r = subprocess.run(
                ["yt-dlp", "--flat-playlist", "--dump-single-json", "--no-warnings", query],
                capture_output=True, text=True, timeout=45,
            )
            if r.returncode != 0 or not r.stdout.strip():
                print(f"  [WARN] Search failed for {prov}", flush=True)
                continue
            entries = json.loads(r.stdout).get("entries", [])
            picked = []
            for e in entries:
                vid = e.get("id") or ""
                title = e.get("title") or ""
                dur = e.get("duration") or 0
                if not vid or vid in seen_ids:
                    continue
                if dur and (dur < 120 or dur > 2100):  # 2 min to 35 min
                    continue
                if not GOOD_TITLE_RE.search(title) or BAD_TITLE_RE.search(title):
                    continue
                picked.append((vid, title, dur))
                seen_ids.add(vid)
                if len(picked) >= max_per_prov:
                    break

            print(f"  [Matched {len(picked)} official Hmong TV videos for {prov}]", flush=True)
            p_clips = 0
            p_sec = 0.0
            for vid, title, dur in picked:
                url = f"https://www.youtube.com/watch?v={vid}"
                out_tpl = str(PROV_RAW_DIR / f"{prov}_{vid}.%(ext)s")
                print(f"    Downloading {vid} ({dur//60}m): {title[:65]}", flush=True)
                dl = subprocess.run(
                    [
                        "yt-dlp", "-f", "bestaudio/best",
                        "--no-playlist", "--no-warnings", "--quiet",
                        "-o", out_tpl, url,
                    ],
                    capture_output=True, text=True, timeout=240,
                )
                raw_matches = [p for p in PROV_RAW_DIR.glob(f"{prov}_{vid}.*") if p.suffix.lower() != ".wav"]
                wav_p = PROV_RAW_DIR / f"{prov}_{vid}.wav"
                if dl.returncode != 0 or not raw_matches:
                    print(f"      [SKIP] yt-dlp failed for {vid}: {dl.stderr[:80]}", flush=True)
                    continue
                raw_dl = raw_matches[0]
                conv = subprocess.run(
                    [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(raw_dl), "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", str(wav_p)],
                    capture_output=True, text=True, timeout=120,
                )
                raw_dl.unlink(missing_ok=True)
                if conv.returncode != 0 or not wav_p.exists():
                    print(f"      [SKIP] ffmpeg failed for {vid}", flush=True)
                    continue
                try:
                    w, sr = sf.read(str(wav_p), dtype="float32")
                    if w.ndim > 1:
                        w = w.mean(axis=1)
                    # Skip first 15s & last 15s (TV intro/outro music!)
                    if len(w) > sr * 40:
                        w = w[sr * 15 : -sr * 15]
                    segs = rms_vad_slice(w, sr)
                    for idx, (st, en, seg_w) in enumerate(segs):
                        # Skip overly silent/clipped segments
                        rms_v = float(np.sqrt(np.mean(seg_w * seg_w)))
                        if rms_v < 0.015:
                            continue
                        cid = f"{prov}_{vid}_{idx:04d}"
                        sp = PROV_SEG_DIR / f"{cid}.wav"
                        sf.write(str(sp), seg_w, 16000, subtype="PCM_16")
                        dsec = len(seg_w) / 16000.0
                        fout.write(json.dumps({
                            "id": cid,
                            "province": prov,
                            "video_id": vid,
                            "title": title,
                            "wav": str(sp),
                            "dur_sec": round(dsec, 2),
                        }, ensure_ascii=False) + "\n")
                        p_clips += 1
                        p_sec += dsec
                        tot_clips += 1
                        tot_sec += dsec
                    print(f"      [✓] Sliced {len(segs)} speech segments ({p_sec/60:.1f} min cum for {prov})", flush=True)
                finally:
                    try:
                        wav_p.unlink(missing_ok=True)
                    except Exception:
                        pass
            stats[prov] = {"videos": len(picked), "clips": p_clips, "minutes": round(p_sec / 60.0, 1)}

    print(f"\n[✓] Provincial TV TOTAL: {tot_clips} speech clips ({tot_sec/3600:.2f} hours) across {len(stats)} provinces!", flush=True)
    return {"total_clips": tot_clips, "total_hours": round(tot_sec / 3600.0, 2), "by_province": stats}


def main():
    t0 = time.time()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    forb = load_forbidden_texts()
    print(f"[V13 Multi-Dialect Crawl] Loaded {len(forb)} forbidden eval strings (0% leak)", flush=True)
    if (OUT_ROOT / "pakorn_daw_train_manifest.jsonl").exists() and sum(1 for _ in (OUT_ROOT / "pakorn_daw_train_manifest.jsonl").open(encoding="utf-8")) >= 1000:
        print("[Pakorn] Already extracted >=1000 clips, reusing existing manifest.", flush=True)
        s_pk = {"kept": sum(1 for _ in (OUT_ROOT / "pakorn_daw_train_manifest.jsonl").open(encoding="utf-8")), "reused": True}
    else:
        s_pk = crawl_pakorn_daw_train(forb)
    s_tv = crawl_provincial_tv(max_per_prov=4)
    summary = {
        "elapsed_sec": round(time.time() - t0, 1),
        "pakorn_hmong_daw": s_pk,
        "provincial_tv": s_tv,
    }
    (OUT_ROOT / "crawl_v13_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n=== CRAWL V13 SUMMARY ===")
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
