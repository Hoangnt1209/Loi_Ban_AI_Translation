#!/usr/bin/env python3
"""
Stream 1 (CPU-ONLY, 0% GPU): Prepare zero-leak local ASR V4 additions:
  1. Build master protected_eval_articles.json (354 eval/holdout articles).
  2. Extract & resample (22.05 kHz -> 16 kHz PCM16) 4,819 zero-leak segments (8.65h)
     from hmong_piper_vn/hmong_voice1_tts_data_2026-11-29_v2.zip.
  3. Rescue 1,699 clean NO-digit segments (2.70h) from vov4_crawler/data/segments/segments.jsonl.
  4. Verbalize & acoustically verify digit-containing segments (759 voice1 + 5,570 segments.jsonl)
     using Zipformer V2 CPU greedy decode (keep ONLY segments with CER <= 22% so zero noisy labels enter!).
  5. Output hmong_zipformer_vn/dataset_v4/local_v4_additions.jsonl + summary.json.
"""
import collections
import json
import os
import pathlib
import random
import re
import unicodedata
import wave
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.signal import resample_poly

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
OUT_DIR = ROOT / "hmong_zipformer_vn/dataset_v4"
WAV16_V1_DIR = OUT_DIR / "wav16_voice1"
OUT_DIR.mkdir(parents=True, exist_ok=True)
WAV16_V1_DIR.mkdir(parents=True, exist_ok=True)

M2_PATH = ROOT / "hmong_zipformer_vn/dataset/manifests_v2.jsonl"
VOICE1_ZIP = ROOT / "hmong_piper_vn/hmong_voice1_tts_data_2026-11-29_v2.zip"
SEG_JSONL = ROOT / "vov4_crawler/data/segments/segments.jsonl"
SEG_WAV16_DIR = ROOT / "vov4_crawler/data/segments/wav16"

BAD_ABBR_RE = re.compile(r"\b(bhxh|bhyt|htx|tw|thcs|thpt|xhcn)\b", re.I)
WEIRD_CHAR_RE = re.compile(r"(http|www|@|\[|\]|\{|\}|<|>)", re.I)
ABBR_MAP = [
    (re.compile(r"\bpx\b", re.I), "pêx xênhv"),
    (re.compile(r"\btp\b", re.I), "thành phố"),
    (re.compile(r"\bubnd\b", re.I), "ủy ban nhân dân"),
    (re.compile(r"\bhđnd\b", re.I), "hội đồng nhân dân"),
]

# Pure MVN digits (VOV4 standard)
MVN_D = {
    0: "xông",
    1: "iz",
    2: "oz",
    3: "pêz",
    4: "plâuz",
    5: "tsiz",
    6: "trơưv",
    7: "xangv",
    8: "zik",
    9: "cuôx",
}


def num_to_mvn(n: int) -> str:
    if n == 0:
        return "xông"
    parts = []
    if n >= 1_000_000_000:
        b = n // 1_000_000_000
        parts.append(f"{num_to_mvn(b)} tỷ")
        n %= 1_000_000_000
    if n >= 1_000_000:
        m = n // 1_000_000
        parts.append(f"{num_to_mvn(m)} triệu")
        n %= 1_000_000
    if n >= 1_000:
        t = n // 1_000
        parts.append(f"{num_to_mvn(t)} cxênhz")
        n %= 1_000
    if n >= 100:
        h = n // 100
        parts.append(f"{MVN_D[h]} pua")
        n %= 100
    if n >= 10:
        d = n // 10
        u = n % 10
        if d == 1:
            parts.append("câuv" if u == 0 else f"câuv {MVN_D[u]}")
        else:
            parts.append(f"{MVN_D[d]} câuv" if u == 0 else f"{MVN_D[d]} câuv {MVN_D[u]}")
    elif n > 0:
        parts.append(MVN_D[n])
    return " ".join(parts)


def verbalize_mvn(text: str) -> str:
    t = text
    # Dates dd/mm/yyyy or dd/mm
    t = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", lambda m: f"{num_to_mvn(int(m.group(1)))} hli {num_to_mvn(int(m.group(2)))} shông {num_to_mvn(int(m.group(3)))}", t)
    t = re.sub(r"\b(\d{1,2})/(\d{1,2})\b", lambda m: f"{num_to_mvn(int(m.group(1)))} hli {num_to_mvn(int(m.group(2)))}", t)
    # Remove thousands separator dots/commas: 1.500.000 or 1,500
    t = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", t)
    # Decimals: 38,5 or 38.5 -> 38 phẩy 5
    t = re.sub(r"(\d+)[,.](\d+)", lambda m: f"{num_to_mvn(int(m.group(1)))} phẩy {num_to_mvn(int(m.group(2)))}", t)
    # Percent
    t = re.sub(r"(\d+)\s*%", lambda m: f"{num_to_mvn(int(m.group(1)))} fênhv pua", t)
    # Remaining integers
    def _rep(m):
        v = int(m.group(0))
        return num_to_mvn(v) if v <= 999_999_999_999 else m.group(0)
    return re.sub(r"\b\d+\b", _rep, t)


def clean_asr_text(raw: str, allow_digits=False) -> str | None:
    if WEIRD_CHAR_RE.search(raw) or BAD_ABBR_RE.search(raw):
        return None
    t = raw
    for pat, rep in ABBR_MAP:
        t = pat.sub(rep, t)
    if re.search(r"\d", t):
        if not allow_digits:
            return None
        t = verbalize_mvn(t)
        if re.search(r"\d", t):
            return None
    t = unicodedata.normalize("NFC", t).lower()
    t = re.sub(r"[^\w\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t.split()) >= 2 else None


def to_wsl_path(p: pathlib.Path) -> str:
    s = str(p).replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def build_protected_eval_articles():
    v2_recs = [json.loads(l) for l in M2_PATH.open("r", encoding="utf-8") if l.strip()]
    by_art = collections.defaultdict(list)
    art_in_v1 = {}
    for r in v2_recs:
        a = str(r["article"])
        by_art[a].append(r)
        art_in_v1[a] = art_in_v1.get(a, False) or bool(r.get("in_v1_article", False))

    unseen_arts = [a for a, inv1 in art_in_v1.items() if not inv1]
    rng = random.Random(42)
    rng.shuffle(unseen_arts)
    target_test = max(600, int(len(v2_recs) * 0.04))
    target_dev = max(600, int(len(v2_recs) * 0.04))
    test_recs, dev_recs = [], []
    eval_arts = set()
    for a in unseen_arts:
        if len(test_recs) < target_test:
            test_recs.extend(by_art[a]); eval_arts.add(a)
        elif len(dev_recs) < target_dev:
            dev_recs.extend(by_art[a]); eval_arts.add(a)

    for p in (ROOT / "vov4_crawler/data").rglob("source_articles.json"):
        try:
            for m in re.findall(r"\b\d{5,7}\b", p.read_text(encoding="utf-8")):
                eval_arts.add(m)
        except Exception:
            pass
    for p in (ROOT / "vov4_crawler/data").glob("asr_*/asr_v3_pilot_manifest.json"):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            for a in obj.get("known_evaluation_articles_excluded_from_replay") or []:
                eval_arts.add(str(a))
            for item in obj.get("new_audio_holdout") or []:
                if isinstance(item, dict) and item.get("article"):
                    eval_arts.add(str(item["article"]))
                elif isinstance(item, str):
                    for m in re.findall(r"\b\d{5,7}\b", item):
                        eval_arts.add(m)
        except Exception:
            pass

    (OUT_DIR / "protected_eval_articles.json").write_text(
        json.dumps(sorted(eval_arts), indent=2), encoding="utf-8"
    )
    v2_ids = {r["id"] for r in v2_recs}
    return eval_arts, v2_ids


def resample_wav_bytes_to_16k(raw_wav_bytes: bytes, dst_path: pathlib.Path) -> float:
    import io
    with wave.open(io.BytesIO(raw_wav_bytes), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if nch > 1:
        arr = arr.reshape(-1, nch)[:, 0]
    if sr == 22050:
        arr16 = resample_poly(arr, 320, 441)
    elif sr != 16000:
        from math import gcd
        g = gcd(16000, sr)
        arr16 = resample_poly(arr, 16000 // g, sr // g)
    else:
        arr16 = arr
    pcm16 = np.clip(np.round(arr16 * 32767.0), -32768, 32767).astype(np.int16)
    with wave.open(str(dst_path), "wb") as out_wf:
        out_wf.setnchannels(1)
        out_wf.setsampwidth(2)
        out_wf.setframerate(16000)
        out_wf.writeframes(pcm16.tobytes())
    return round(len(pcm16) / 16000.0, 3)


def read_wav16(path: pathlib.Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def cer_pct(ref: str, hyp: str) -> float:
    if not ref:
        return 100.0
    n, m = len(ref), len(hyp)
    dp = list(range(m + 1))
    for i in range(1, n + 1):
        prev = dp[0]
        dp[0] = i
        rc = ref[i - 1]
        for j in range(1, m + 1):
            cur = dp[j]
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + (0 if rc == hyp[j - 1] else 1))
            prev = cur
    return 100.0 * dp[m] / max(1, n)


def main():
    eval_arts, v2_ids = build_protected_eval_articles()
    print(f"[1/4] Protected eval articles: {len(eval_arts)} | V2 existing IDs: {len(v2_ids):,}")

    # Step 1: Extract & resample 4,819 zero-leak voice1 segments
    voice1_nodigit = []
    voice1_digit_cands = []
    with zipfile.ZipFile(VOICE1_ZIP, "r") as zf:
        keep_ids = set(x for x in zf.read("vov4_crawler/data/segments_daily/tts_keep_ids.txt").decode("utf-8").splitlines() if x)
        meta_rows = []
        for line in zf.read("vov4_crawler/data/segments_daily/segments.jsonl").decode("utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            uid = r.get("id", "")
            art = str(r.get("article", ""))
            if uid not in keep_ids or art in eval_arts or uid in v2_ids:
                continue
            meta_rows.append(r)

        print(f"[2/4] Extracting & resampling {len(meta_rows):,} zero-leak voice1 WAVs (22.05kHz -> 16kHz)...")
        done_cnt = 0
        for r in meta_rows:
            uid = r["id"]
            art = str(r["article"])
            dst = WAV16_V1_DIR / f"{uid}.wav"
            if not (dst.exists() and dst.stat().st_size > 1000):
                zmember = f"vov4_crawler/data/segments_daily/wav22/{uid}.wav"
                dur = resample_wav_bytes_to_16k(zf.read(zmember), dst)
            else:
                with wave.open(str(dst), "rb") as wf:
                    dur = round(wf.getnframes() / float(wf.getframerate()), 3)
            done_cnt += 1
            if done_cnt % 1000 == 0 or done_cnt == len(meta_rows):
                print(f"   voice1 resampled: {done_cnt:,}/{len(meta_rows):,}")

            raw_txt = r.get("text", "")
            has_d = bool(re.search(r"\d", raw_txt))
            cleaned = clean_asr_text(raw_txt, allow_digits=True)
            if not cleaned:
                continue
            rec = {
                "id": f"v4v1_{uid}",
                "article": art,
                "wav": to_wsl_path(dst),
                "wav_win": str(dst),
                "text": cleaned,
                "speaker": "vov4_voice1_male",
                "gender": "male",
                "duration": dur,
                "in_v1_article": False,
                "source": "voice1_tts_9h",
            }
            if has_d:
                voice1_digit_cands.append(rec)
            else:
                voice1_nodigit.append(rec)

    print(f"   voice1 ready: {len(voice1_nodigit):,} no-digit ({sum(x['duration'] for x in voice1_nodigit)/3600:.2f}h) | {len(voice1_digit_cands):,} digit cands ({sum(x['duration'] for x in voice1_digit_cands)/3600:.2f}h)")

    # Step 2: Rescue unused clean segments from vov4_crawler/data/segments/segments.jsonl
    seg_nodigit = []
    seg_digit_cands = []
    with SEG_JSONL.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            uid = r.get("id", "")
            art = str(r.get("article", ""))
            if uid in v2_ids or art in eval_arts:
                continue
            if float(r.get("score", 0) or 0) < 0.85 or float(r.get("music_ratio", 0) or 0) > 0.35:
                continue
            dur = float(r.get("duration", 0) or 0)
            if dur < 1.2 or dur > 20.0:
                continue
            wav_p = SEG_WAV16_DIR / f"{uid}.wav"
            if not wav_p.exists():
                continue
            raw_txt = r.get("text", "")
            has_d = bool(re.search(r"\d", raw_txt))
            cleaned = clean_asr_text(raw_txt, allow_digits=True)
            if not cleaned:
                continue
            cps = len(cleaned) / dur
            wps = len(cleaned.split()) / dur
            if cps < 7.5 or cps > 29.0 or wps < 1.4 or wps > 6.8:
                continue
            g = r.get("gender", "female")
            rec = {
                "id": uid,
                "article": art,
                "wav": to_wsl_path(wav_p),
                "wav_win": str(wav_p),
                "text": cleaned,
                "speaker": f"vov4_{g}",
                "gender": g,
                "duration": dur,
                "in_v1_article": False,
                "source": "vov4_segments_rescued",
            }
            if has_d:
                seg_digit_cands.append(rec)
            else:
                seg_nodigit.append(rec)

    print(f"[3/4] segments.jsonl rescued: {len(seg_nodigit):,} no-digit ({sum(x['duration'] for x in seg_nodigit)/3600:.2f}h) | {len(seg_digit_cands):,} digit cands ({sum(x['duration'] for x in seg_digit_cands)/3600:.2f}h)")

    # Step 3: Acoustically verify ALL digit candidates with Zipformer V2 CPU (CER <= 22%)
    all_digit_cands = voice1_digit_cands + seg_digit_cands
    print(f"[4/4] Acoustically verifying {len(all_digit_cands):,} digit segments with Zipformer V2 (CPU, CER<=22%)...")
    import sherpa_onnx
    v2_dir = ROOT / "hmong_zipformer_vn/onnx_release_v2"
    recog = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(v2_dir / "tokens.txt"),
        encoder=str(v2_dir / "encoder.int8.onnx"),
        decoder=str(v2_dir / "decoder.int8.onnx"),
        joiner=str(v2_dir / "joiner.int8.onnx"),
        num_threads=6,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="greedy_search",
    )
    pad = np.zeros(int(16000 * 0.5), dtype=np.float32)
    digit_kept = []
    digit_dropped = 0
    for idx, rec in enumerate(all_digit_cands, 1):
        arr = read_wav16(pathlib.Path(rec["wav_win"]))
        st = recog.create_stream()
        st.accept_waveform(16000, np.concatenate([arr, pad]))
        st.input_finished()
        while recog.is_ready(st):
            recog.decode_stream(st)
        hyp = unicodedata.normalize("NFC", recog.get_result(st).strip()).lower()
        c = cer_pct(rec["text"], hyp)
        if c <= 22.0:
            rec["digit_verify_cer"] = round(c, 2)
            digit_kept.append(rec)
        else:
            digit_dropped += 1
        if idx % 500 == 0 or idx == len(all_digit_cands):
            print(f"   verified {idx:,}/{len(all_digit_cands):,} -> kept={len(digit_kept):,} ({sum(x['duration'] for x in digit_kept)/3600:.2f}h), dropped={digit_dropped:,}")

    final_additions = voice1_nodigit + seg_nodigit + digit_kept
    out_jsonl = OUT_DIR / "local_v4_additions.jsonl"
    with out_jsonl.open("w", encoding="utf-8") as f:
        for r in final_additions:
            r_clean = {k: v for k, v in r.items() if k != "wav_win"}
            f.write(json.dumps(r_clean, ensure_ascii=False) + "\n")

    tot_h = sum(r["duration"] for r in final_additions) / 3600.0
    male_h = sum(r["duration"] for r in final_additions if r["gender"] == "male") / 3600.0
    summary = {
        "voice1_nodigit_count": len(voice1_nodigit),
        "voice1_nodigit_hours": round(sum(x["duration"] for x in voice1_nodigit) / 3600.0, 2),
        "seg_nodigit_count": len(seg_nodigit),
        "seg_nodigit_hours": round(sum(x["duration"] for x in seg_nodigit) / 3600.0, 2),
        "digit_verified_kept_count": len(digit_kept),
        "digit_verified_kept_hours": round(sum(x["duration"] for x in digit_kept) / 3600.0, 2),
        "digit_dropped_count": digit_dropped,
        "total_local_additions_count": len(final_additions),
        "total_local_additions_hours": round(tot_h, 2),
        "total_local_additions_male_hours": round(male_h, 2),
        "protected_eval_articles": len(eval_arts),
    }
    (OUT_DIR / "local_v4_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("\n=== DONE Stream 1 ===")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
