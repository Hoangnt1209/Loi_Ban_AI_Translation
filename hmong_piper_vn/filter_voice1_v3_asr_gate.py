#!/usr/bin/env python3
"""
ASR-V4 Quality Gate for Voice-1 TTS V3:
1. Fixes Vietnamese thousands-separator regex (e.g. '1.000' -> '1000', NOT 'iz phẩy xông'!).
2. Runs our 5.81%-WER ASR V4 over all 2,724 mined Voice-1 WAVs and keeps ONLY
   studio-aligned clips with ASR_V4_CER <= 5.0% and length ratio within 8% (zero clipped tails!).
3. Combines with the 4,971 base 8.92h Voice-1 clips at clean 1x ratio (no 3x distortion!).
"""
import json, math, pathlib, random, re, unicodedata, zipfile
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import sherpa_onnx

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
PIPER_DIR = ROOT / "hmong_piper_vn"
DATA_V2 = PIPER_DIR / "dataset_voice1_v2"
DATA_V3 = PIPER_DIR / "dataset_voice1_v3_clean"
ASR_V4 = ROOT / "hmong_zipformer_vn/onnx_release_v4"
VOICE1_ZIP = PIPER_DIR / "hmong_voice1_tts_data_2026-11-29_v2.zip"
CFG = json.loads((PIPER_DIR / "work_v2_ckpt/config.json").read_text(encoding="utf-8"))
ALLOWED = set(CFG["phoneme_id_map"].keys())

HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]
def hmong_int(n: int) -> str:
    if n < 0: return "âm " + hmong_int(-n)
    if n < 10: return HMONG_DIGITS[n]
    if n < 20: return "câuv" if n == 10 else f"câuv {HMONG_DIGITS[n - 10]}"
    if n < 100:
        t, u = divmod(n, 10)
        return f"{HMONG_DIGITS[t]} câuv" if u == 0 else f"{HMONG_DIGITS[t]} câuv {HMONG_DIGITS[u]}"
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0: return f"{HMONG_DIGITS[h]} pua"
        if r < 10: return f"{HMONG_DIGITS[h]} pua xông {HMONG_DIGITS[r]}"
        return f"{HMONG_DIGITS[h]} pua {hmong_int(r)}"
    if n < 1000000:
        k, r = divmod(n, 1000)
        return f"{hmong_int(k)} cxênhz" if r == 0 else f"{hmong_int(k)} cxênhz {hmong_int(r)}"
    return " ".join(HMONG_DIGITS[int(d)] for d in str(n))

def clean_text_fixed(text: str) -> str:
    s = unicodedata.normalize("NFC", text or "").strip()
    # FIX #1: Strip Vietnamese thousands separator dots FIRST (e.g. 1.000 -> 1000, 25.000 -> 25000)!
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b", r"\1\2\3", s)
    for pat, rep in [(r"\bAI\b", "ây, ai"), (r"\bID\b", "ai, đi"), (r"\bIT\b", "ai, ti")]:
        s = re.sub(pat, rep, s)
    for pat, rep in [
        (r"\bCCCD\b", "căn cước công dân"), (r"\bCMND\b", "chứng minh nhân dân"),
        (r"\bUBND\b", "ủy ban nhân dân"), (r"\bBHYT\b", "bảo hiểm y tế"),
        (r"\bVNeID\b", "vê nê, i đê"), (r"\bOTP\b", "ô, tê, pê"),
        (r"\bQR\b", "quy, rờ"), (r"\bZalo\b", "da lô"), (r"\bkg\b", "cir"),
    ]:
        s = re.sub(pat, rep, s, flags=re.I)
    s = re.sub(r"(\d+)\s*%", lambda m: f"{hmong_int(int(m.group(1)))} fênhv pua", s)
    s = re.sub(r"(\d+),(\d+)", lambda m: f"{hmong_int(int(m.group(1)))} phẩy {hmong_int(int(m.group(2)))}", s)
    s = re.sub(r"\b(\d{1,6})\b", lambda m: hmong_int(int(m.group(1))), s)
    s = s.replace("“", "").replace("”", "").replace("‘", "'").replace("’", "'").replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s).strip().lower()
    nfd = unicodedata.normalize("NFD", s)
    return re.sub(r"\s+", " ", "".join(ch for ch in nfd if ch in ALLOWED)).strip()

def norm(s):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", s or "").casefold()))

def ed(a, b):
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            c = dp[j]
            dp[j] = p if ca == cb else 1 + min(p, dp[j], dp[j - 1])
            p = c
    return dp[-1]

def main():
    DATA_V3.mkdir(parents=True, exist_ok=True)
    # 1. Load base 4,971 Voice-1 IDs & clean fixed texts
    with zipfile.ZipFile(VOICE1_ZIP, "r") as z:
        keep_ids = set(l.strip() for l in z.read("vov4_crawler/data/segments_daily/tts_keep_ids.txt").decode("utf-8").splitlines() if l.strip())
        base_segs = {json.loads(l)["id"]: json.loads(l)["text"] for l in z.read("vov4_crawler/data/segments_daily/segments.jsonl").decode("utf-8").splitlines() if l.strip()}

    # 2. Load raw texts of all mined IDs from segments jsonls
    raw_map = {}
    for jp in [ROOT / "vov4_crawler/data/segments/segments.jsonl", ROOT / "vov4_crawler/data/segments_v4_daily/segments.jsonl"]:
        if not jp.exists(): continue
        with jp.open(encoding="utf-8", errors="ignore") as f:
            for l in f:
                if not l.strip(): continue
                try:
                    o = json.loads(l)
                    if o.get("id") and o.get("text"):
                        raw_map[str(o["id"])] = o["text"]
                except Exception:
                    pass

    all_v2_wavs = sorted((DATA_V2 / "wav").glob("*.wav"))
    mined_wavs = [p for p in all_v2_wavs if p.stem not in keep_ids]
    print(f"[Gate] Base Voice-1={len(keep_ids):,}, Mined candidates to ASR-V4 gate={len(mined_wavs):,}", flush=True)

    recog = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(ASR_V4 / "tokens.txt"), encoder=str(ASR_V4 / "encoder.int8.onnx"),
        decoder=str(ASR_V4 / "decoder.int8.onnx"), joiner=str(ASR_V4 / "joiner.int8.onnx"),
        num_threads=4, sample_rate=16000, feature_dim=80, decoding_method="greedy_search", provider="cpu",
    )

    passed_mined = []
    passed_dur = 0.0
    for idx, wp in enumerate(mined_wavs, 1):
        cid = wp.stem
        raw = raw_map.get(cid, "")
        if not raw:
            continue
        txt = clean_text_fixed(raw)
        ref = norm(txt)
        if len(ref) < 12:
            continue
        try:
            x, sr = sf.read(str(wp), dtype="float32")
            dur = len(x) / sr
            g = math.gcd(sr, 16000)
            w16 = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
            st = recog.create_stream()
            st.accept_waveform(16000, np.concatenate([w16, np.zeros(8000, dtype=np.float32)]))
            st.input_finished()
            while recog.is_ready(st): recog.decode_stream(st)
            hyp = norm(recog.get_result(st))
            cer = 100.0 * ed(ref, hyp) / max(1, len(ref))
            len_diff = abs(len(hyp) - len(ref)) / max(1, len(ref))
            if cer <= 5.0 and len_diff <= 0.08:
                passed_mined.append((cid, txt, cer, dur))
                passed_dur += dur
        except Exception:
            continue
        if idx % 500 == 0 or idx == len(mined_wavs):
            print(f"  [ASR-V4 Gate] {idx:,}/{len(mined_wavs):,} passed={len(passed_mined):,} ({passed_dur/3600:.2f}h)", flush=True)

    # 3. Build ultra-clean V3 metadata.csv (all 4,971 base 1x + passed studio-aligned mined 1x, ZERO 3x distortion!)
    lines = []
    for cid in sorted(keep_ids):
        wp = DATA_V2 / "wav" / f"{cid}.wav"
        if not wp.is_file(): continue
        txt = clean_text_fixed(base_segs.get(cid, ""))
        if len(txt) >= 6:
            lines.append(f"{cid}|{txt}")
    for cid, txt, cer, dur in passed_mined:
        lines.append(f"{cid}|{txt}")

    random.Random(2026).shuffle(lines)
    (DATA_V3 / "metadata.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    summary = {
        "base_voice1": len(keep_ids),
        "mined_candidates": len(mined_wavs),
        "passed_cer_le_5pct": len(passed_mined),
        "passed_hours": round(passed_dur / 3600.0, 2),
        "total_clean_v3_rows": len(lines),
        "avg_cer_of_passed": round(float(np.mean([r[2] for r in passed_mined])), 2) if passed_mined else None,
    }
    (DATA_V3 / "v3_gate_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[✓] Saved {len(lines):,} ULTRA-CLEAN TTS V3 rows -> {DATA_V3 / 'metadata.csv'} | summary={summary}", flush=True)

if __name__ == "__main__":
    main()
