#!/usr/bin/env python3
"""
Mine authentic Voice-1 (VOV4 Hmong presenter) clips rich in Vietnamese admin/police/tech
loanwords, acronyms, and numbers from our 60h VOV4 audio pool using WeSpeaker ResNet34
speaker-embedding verification, and build an upgraded Piper VITS dataset (22050 Hz mono)
for warmstart fine-tuning from epoch=924-val_mel=0.4008.ckpt.
"""
import json
import math
import pathlib
import random
import re
import unicodedata
import zipfile
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import sherpa_onnx

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
PIPER_DIR = ROOT / "hmong_piper_vn"
VOICE1_ZIP = PIPER_DIR / "hmong_voice1_tts_data_2026-11-29_v2.zip"
CKPT_ZIP = PIPER_DIR / "mode-9-hours-20261202T103934Z-1-001.zip"
SPK_MODEL = PIPER_DIR / "wespeaker_resnet34.onnx"

OUT_DIR = PIPER_DIR / "dataset_voice1_v2"
OUT_WAV_DIR = OUT_DIR / "wav"
CKPT_OUT_DIR = PIPER_DIR / "work_v2_ckpt"

HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]

LOANWORD_RE = re.compile(
    r"(căn cước|định danh|vneid|cccd|cmnd|otp|zalo|qr|wifi|facebook|ngân hàng|tài khoản|chuyển khoản|"
    r"giấy phép|lái xe|công an|biên bản|tạm trú|tạm vắng|ma túy|pháo nổ|súng|bệnh viện|y tế|ủy ban|"
    r"điện thoại|internet|mạng|xe máy|phút|giây|độ|kg|km|%|a1|b1|b2|4g|5g|hợp tác xã|pháp luật|"
    r"tuyên truyền|an ninh|trật tự|biên giới|hộ khẩu|khai sinh|bảo hiểm|vắc xin|tiêm|xã hội|"
    r"kỹ thuật|công nghệ|chuyển đổi số|thương mại|du lịch|chính sách|quyết định|thủ tục|\d+)",
    re.I,
)


def hmong_int(n: int) -> str:
    if n < 0:
        return "âm " + hmong_int(-n)
    if n < 10:
        return HMONG_DIGITS[n]
    if n < 20:
        return "câuv" if n == 10 else f"câuv {HMONG_DIGITS[n - 10]}"
    if n < 100:
        t, u = divmod(n, 10)
        return f"{HMONG_DIGITS[t]} câuv" if u == 0 else f"{HMONG_DIGITS[t]} câuv {HMONG_DIGITS[u]}"
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0:
            return f"{HMONG_DIGITS[h]} pua"
        if r < 10:
            return f"{HMONG_DIGITS[h]} pua xông {HMONG_DIGITS[r]}"
        return f"{HMONG_DIGITS[h]} pua {hmong_int(r)}"
    if n < 1000000:
        k, r = divmod(n, 1000)
        if r == 0:
            return f"{hmong_int(k)} cxênhz"
        return f"{hmong_int(k)} cxênhz {hmong_int(r)}"
    return " ".join(HMONG_DIGITS[int(d)] for d in str(n))


def clean_piper_text(text: str, allowed_chars: set[str]) -> str:
    s = unicodedata.normalize("NFC", text or "").strip()
    expansions = [
        (r"\bCCCD\b", "căn cước công dân"),
        (r"\bCMND\b", "chứng minh nhân dân"),
        (r"\bUBND\b", "ủy ban nhân dân"),
        (r"\bBHYT\b", "bảo hiểm y tế"),
        (r"\bBHXH\b", "bảo hiểm xã hội"),
        (r"\bCSGT\b", "cảnh sát giao thông"),
        (r"\bCAX\b", "công an xã"),
        (r"\bSĐT\b", "số điện thoại"),
        (r"\bVNeID\b", "vê nê, i đê"),
        (r"\bOTP\b", "ô, tê, pê"),
        (r"\bQR\b", "quy, rờ"),
        (r"\bZalo\b", "da lô"),
        (r"\bWifi\b", "oai phai"),
        (r"\bFacebook\b", "phây búc"),
        (r"\b4G\b", "plâuz, gờ"),
        (r"\b5G\b", "tsiz, gờ"),
        (r"\bA1\b", "a, iz"),
        (r"\bB1\b", "bê, iz"),
        (r"\bkm\b", "cây số"),
        (r"\bkg\b", "cir"),
    ]
    for pat, rep in expansions:
        s = re.sub(pat, rep, s, flags=re.I)
    s = re.sub(r"(\d+)\s*%", lambda m: f"{hmong_int(int(m.group(1)))} fênhv pua", s)
    s = re.sub(r"(\d+)[,.](\d+)", lambda m: f"{hmong_int(int(m.group(1)))} phẩy {hmong_int(int(m.group(2)))}", s)
    s = re.sub(r"\b(\d{1,6})\b", lambda m: hmong_int(int(m.group(1))), s)
    s = s.replace("“", "").replace("”", "").replace("‘", "'").replace("’", "'").replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s).strip().lower()
    # Keep only characters present in Piper's NFD phoneme table!
    nfd = unicodedata.normalize("NFD", s)
    filtered = "".join(ch for ch in nfd if ch in allowed_chars)
    filtered = re.sub(r"\s+", " ", filtered).strip()
    return filtered


def load_wav_16k(path: pathlib.Path) -> tuple[np.ndarray, float]:
    x, sr = sf.read(str(path), dtype="float32", always_2d=True)
    mono = x[:, 0]
    dur = len(mono) / max(1, sr)
    if sr != 16000:
        g = math.gcd(sr, 16000)
        mono = resample_poly(mono, 16000 // g, sr // g).astype(np.float32)
    return mono, dur


def write_wav_22k(src_path: pathlib.Path, dst_path: pathlib.Path) -> float:
    x, sr = sf.read(str(src_path), dtype="float32", always_2d=True)
    mono = x[:, 0]
    if sr != 22050:
        g = math.gcd(sr, 22050)
        mono = resample_poly(mono, 22050 // g, sr // g).astype(np.float32)
    peak = float(np.max(np.abs(mono))) if len(mono) else 0.0
    if peak > 0.98:
        mono = mono * (0.95 / peak)
    sf.write(str(dst_path), mono, 22050, subtype="PCM_16")
    return len(mono) / 22050.0


def embed_wav(extractor, wav16: np.ndarray) -> np.ndarray | None:
    if len(wav16) < 16000:
        return None
    st = extractor.create_stream()
    st.accept_waveform(16000, wav16)
    st.input_finished()
    if not extractor.is_ready(st):
        return None
    emb = np.asarray(extractor.compute(st), dtype=np.float32)
    nrm = float(np.linalg.norm(emb))
    return emb / nrm if nrm > 1e-8 else None


def main():
    OUT_WAV_DIR.mkdir(parents=True, exist_ok=True)
    CKPT_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Unzip e924 checkpoint + config
    print("[1/5] Extracting e924 checkpoint & config...", flush=True)
    with zipfile.ZipFile(CKPT_ZIP, "r") as z:
        for name in z.namelist():
            bn = pathlib.Path(name).name
            if bn in ("epoch=924-val_mel=0.4008.ckpt", "config.json", "phonemes.json"):
                dst = CKPT_OUT_DIR / bn
                if not dst.exists():
                    with z.open(name) as src, dst.open("wb") as fout:
                        fout.write(src.read())

    cfg = json.loads((CKPT_OUT_DIR / "config.json").read_text(encoding="utf-8"))
    allowed_chars = set(cfg["phoneme_id_map"].keys())
    print(f"  Loaded phoneme_id_map ({len(allowed_chars)} NFD symbols)", flush=True)

    # 2. Extract base 4,971 Voice-1 clips (8.92h)
    print("[2/5] Extracting 4,971 verified Voice-1 base WAVs (8.92h)...", flush=True)
    base_rows = []
    keep_ids = set()
    with zipfile.ZipFile(VOICE1_ZIP, "r") as z:
        keep_ids = set(
            l.strip()
            for l in z.read("vov4_crawler/data/segments_daily/tts_keep_ids.txt").decode("utf-8").splitlines()
            if l.strip()
        )
        segs_raw = [
            json.loads(l)
            for l in z.read("vov4_crawler/data/segments_daily/segments.jsonl").decode("utf-8").splitlines()
            if l.strip()
        ]
        seg_map = {s["id"]: s for s in segs_raw if "id" in s}

        for cid in sorted(keep_ids):
            zmember = f"vov4_crawler/data/segments_daily/wav22/{cid}.wav"
            dst = OUT_WAV_DIR / f"{cid}.wav"
            if not dst.exists():
                try:
                    with z.open(zmember) as src, dst.open("wb") as fout:
                        fout.write(src.read())
                except KeyError:
                    continue
            seg = seg_map.get(cid, {})
            raw_txt = seg.get("text", "")
            txt = clean_piper_text(raw_txt, allowed_chars)
            if len(txt) < 6:
                continue
            is_loan = bool(LOANWORD_RE.search(raw_txt))
            base_rows.append((cid, txt, is_loan))

    print(f"  Base Voice-1 ready: {len(base_rows):,} clips ({sum(1 for _,_,b in base_rows if b)} with loanwords/numbers)", flush=True)

    # 3. Build Voice-1 speaker embedding centroid via WeSpeaker ResNet34
    print("[3/5] Computing Voice-1 speaker centroid (WeSpeaker ResNet34)...", flush=True)
    extractor = sherpa_onnx.SpeakerEmbeddingExtractor(
        sherpa_onnx.SpeakerEmbeddingExtractorConfig(
            model=str(SPK_MODEL), num_threads=4, provider="cpu"
        )
    )
    rng = random.Random(2026)
    sample_ids = rng.sample([r[0] for r in base_rows], min(250, len(base_rows)))
    embs = []
    for cid in sample_ids:
        wav16, dur = load_wav_16k(OUT_WAV_DIR / f"{cid}.wav")
        if dur >= 2.5:
            e = embed_wav(extractor, wav16)
            if e is not None:
                embs.append(e)
    centroid = np.mean(embs, axis=0)
    centroid = centroid / np.linalg.norm(centroid)
    sims = np.array([float(np.dot(e, centroid)) for e in embs])
    thresh = max(0.74, float(np.percentile(sims, 20)))
    print(
        f"  Voice-1 intra-speaker cosine sim: mean={sims.mean():.3f}, p10={np.percentile(sims,10):.3f}, "
        f"p20={np.percentile(sims,20):.3f}, median={np.median(sims):.3f} -> Mining threshold={thresh:.3f}",
        flush=True,
    )

    # 4. Mine brand-new authentic Voice-1 loanword/admin/tech/number clips from 60h VOV4 pool!
    print("[4/5] Mining authentic Voice-1 loanword/admin/tech/number clips from 60h VOV4 pool...", flush=True)
    sources = [
        (ROOT / "vov4_crawler/data/segments/segments.jsonl", ROOT / "vov4_crawler/data/segments/wav22", ROOT / "vov4_crawler/data/segments/wav16"),
        (ROOT / "vov4_crawler/data/segments_v4_daily/segments.jsonl", ROOT / "vov4_crawler/data/segments_v4_daily/wav22", ROOT / "vov4_crawler/data/segments_v4_daily/wav16"),
    ]
    mined_rows = []
    seen_ids = set(keep_ids)
    scanned, matched = 0, 0
    for jpath, w22, w16 in sources:
        if not jpath.exists():
            continue
        with jpath.open("r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    s = json.loads(line)
                except Exception:
                    continue
                cid = str(s.get("id") or "").strip()
                if not cid or cid in seen_ids:
                    continue
                raw_txt = s.get("text") or ""
                if not LOANWORD_RE.search(raw_txt):
                    continue
                wp = (w22 / f"{cid}.wav") if (w22 / f"{cid}.wav").is_file() else (w16 / f"{cid}.wav")
                if not wp.is_file():
                    continue
                scanned += 1
                try:
                    wav16, dur = load_wav_16k(wp)
                except Exception:
                    continue
                if dur < 2.2 or dur > 11.5:
                    continue
                rms = float(np.sqrt(np.mean(wav16 ** 2)))
                if rms < 0.015:
                    continue
                emb = embed_wav(extractor, wav16)
                if emb is None:
                    continue
                sim = float(np.dot(emb, centroid))
                if sim >= thresh:
                    txt = clean_piper_text(raw_txt, allowed_chars)
                    if len(txt) < 10:
                        continue
                    seen_ids.add(cid)
                    dst = OUT_WAV_DIR / f"{cid}.wav"
                    if not dst.exists():
                        write_wav_22k(wp, dst)
                    mined_rows.append((cid, txt, sim, dur))
                    matched += 1
                    if matched % 200 == 0:
                        print(f"  [Mine] scanned={scanned:,}, Voice-1 matched={matched:,} (last sim={sim:.3f})", flush=True)

    mined_hours = sum(r[3] for r in mined_rows) / 3600.0
    print(f"  [✓] Mined {len(mined_rows):,} NEW authentic Voice-1 loanword/tech/admin clips ({mined_hours:.2f}h) from {scanned:,} candidates!", flush=True)

    # 5. Write LJSpeech metadata.csv (UTF-8 NFC/NFD-safe, oversample mined loanword clips 3x + base loanword clips 2x)
    print("[5/5] Writing Piper LJSpeech metadata.csv...", flush=True)
    meta_lines = []
    for cid, txt, is_loan in base_rows:
        # Store NFC-like or exact NFD? Piper preprocess with phoneme_type=text applies NFD per character; storing exact NFD works identically!
        meta_lines.append(f"{cid}|{txt}")
        if is_loan:
            meta_lines.append(f"{cid}|{txt}")
    for cid, txt, sim, dur in mined_rows:
        for _ in range(3):
            meta_lines.append(f"{cid}|{txt}")

    rng.shuffle(meta_lines)
    (OUT_DIR / "metadata.csv").write_text("\n".join(meta_lines) + "\n", encoding="utf-8")
    summary = {
        "base_voice1_clips": len(base_rows),
        "mined_voice1_loanword_clips": len(mined_rows),
        "mined_hours": round(mined_hours, 2),
        "similarity_threshold": round(thresh, 3),
        "total_metadata_rows_with_oversample": len(meta_lines),
        "sample_mined": [{"id": r[0], "sim": round(r[2], 3), "text": r[1][:120]} for r in mined_rows[:10]],
    }
    (OUT_DIR / "mine_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[✓] Saved {len(meta_lines):,} training rows -> {OUT_DIR / 'metadata.csv'}", flush=True)


if __name__ == "__main__":
    main()
