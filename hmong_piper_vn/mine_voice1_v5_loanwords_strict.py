#!/usr/bin/env python3
"""
Mine STRICT studio-grade same-speaker Voice-1 clips rich in Vietnamese admin/medical/police/tech loanwords
for TTS Voice-1 V5 Micro-LR (2e-5) upgrade:
  1. WeSpeaker ResNet34 strict Voice-1 cosine gate (>= max(0.76, p25 of base Voice-1))
  2. Exact Android Java verbalizer (zero thousands-dot bugs, zero OOV chars)
  3. STRICT ASR Gate using V5_soup + MVN RNN-LM (5.42% WER): keep ONLY CER <= 3.5% AND |len(ref)-len(hyp)| <= 1
  4. NO altered silence trimming (preserves natural pauses, rejects clipped edges)
  5. Outputs hmong_piper_vn/dataset_voice1_v5_loan/metadata_v5_loan.jsonl ready for Micro-LR 2e-5 training.
"""
import json
import math
import pathlib
import random
import re
import sys
import time
import unicodedata
import zipfile

import numpy as np
import sherpa_onnx
import soundfile as sf
from scipy.signal import resample_poly

ROOT = pathlib.Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
sys.path.insert(0, str(ROOT / "evaluation"))
import run_tts_asr_deep_test as dt

PIPER_DIR = ROOT / "hmong_piper_vn"
VOICE1_ZIP = PIPER_DIR / "hmong_voice1_tts_data_2026-11-29_v2.zip"
SPK_MODEL = PIPER_DIR / "wespeaker_resnet34.onnx"
ASR_DIR = ROOT / "hmong_zipformer_vn/onnx_release_v5_soup"
LM_PATH = ROOT / "hmong_zipformer_vn/rnn_lm_mvn_bpe300/mvn_rnn_lm.int8.onnx"
BASE_SHORT_META = PIPER_DIR / "dataset_voice1_v4_short/metadata_v4_short.jsonl"

OUT_DIR = PIPER_DIR / "dataset_voice1_v5_loan"
OUT_WAV = OUT_DIR / "wav22"
OUT_META = OUT_DIR / "metadata_v5_loan.jsonl"

LOANWORD_RE = re.compile(
    r"(căn cước|định danh|vneid|cccd|cmnd|otp|zalo|qr|wifi|facebook|ngân hàng|tài khoản|chuyển khoản|"
    r"giấy phép|lái xe|công an|biên bản|tạm trú|tạm vắng|ma túy|pháo nổ|súng|bệnh viện|y tế|ủy ban|"
    r"điện thoại|internet|mạng|xe máy|phút|giây|nhiệt độ|bác sĩ|phụ nữ|trẻ em|điều khiển|mũ bảo hiểm|"
    r"rượu bia|giao thông|pháp luật|tuyên truyền|an ninh|trật tự|biên giới|hộ khẩu|khai sinh|bảo hiểm|"
    r"vắc xin|tiêm|xã hội|kỹ thuật|công nghệ|chuyển đổi số|chính sách|quyết định|thủ tục|chữa cháy|"
    r"phòng cháy|cảnh giác|lừa đảo|cứu hộ|hỗ trợ|vệ sinh|môi trường|sản xuất|kinh tế|gia đình|"
    r"chính quyền|địa phương|kiểm tra|xử lý|vi phạm|tự giác|biểu dương|hợp tác|phát triển|\d+)",
    re.I,
)


def load_wav16(p: pathlib.Path) -> tuple[np.ndarray, float]:
    x, sr = sf.read(str(p), dtype="float32", always_2d=True)
    mono = x[:, 0]
    dur = len(mono) / max(1, sr)
    if sr != 16000:
        g = math.gcd(sr, 16000)
        mono = resample_poly(mono, 16000 // g, sr // g).astype(np.float32)
    return mono, dur


def write_wav22(src: pathlib.Path, dst: pathlib.Path) -> float:
    x, sr = sf.read(str(src), dtype="float32", always_2d=True)
    mono = x[:, 0]
    if sr != 22050:
        g = math.gcd(sr, 22050)
        mono = resample_poly(mono, 22050 // g, sr // g).astype(np.float32)
    peak = float(np.max(np.abs(mono))) if len(mono) else 0.0
    if peak > 0.98:
        mono = mono * (0.95 / peak)
    sf.write(str(dst), mono, 22050, subtype="PCM_16")
    return len(mono) / 22050.0


def embed_wav(extractor, wav16: np.ndarray):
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


def norm_cmp(s: str) -> str:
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
    t0 = time.time()
    OUT_WAV.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((PIPER_DIR / "work_v2_ckpt/config.json").read_text(encoding="utf-8"))
    allowed = set(cfg["phoneme_id_map"].keys())

    # 1. Load base Voice-1 IDs & compute Voice-1 centroid from already extracted base WAVs
    base_wav_dir = PIPER_DIR / "dataset_voice1_v4_short/wav_orig"
    base_ids = set()
    base_wavs = sorted(base_wav_dir.glob("*.wav"))
    for p in base_wavs:
        base_ids.add(p.stem)
    print(f"[1/4] Base Voice-1 clips={len(base_ids):,}. Computing WeSpeaker ResNet34 centroid...", flush=True)

    extractor = sherpa_onnx.SpeakerEmbeddingExtractor(
        sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(SPK_MODEL), num_threads=4, provider="cpu")
    )
    rng = random.Random(2026)
    sample_wavs = rng.sample(base_wavs, min(250, len(base_wavs)))
    embs = []
    for wp in sample_wavs:
        w16, dur = load_wav16(wp)
        if dur >= 2.5:
            e = embed_wav(extractor, w16)
            if e is not None:
                embs.append(e)
    centroid = np.mean(embs, axis=0)
    centroid /= np.linalg.norm(centroid)
    sims = np.array([float(np.dot(e, centroid)) for e in embs])
    thresh = max(0.76, float(np.percentile(sims, 25)))
    print(f"  Voice-1 sim: mean={sims.mean():.3f} p25={np.percentile(sims,25):.3f} med={np.median(sims):.3f} -> thresh={thresh:.3f}", flush=True)

    # 2. Load elite ASR (V5_soup + RNN-LM + bp=1.0, 5.42% WER) for strict acoustic text verification
    recog = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(ASR_DIR / "tokens.txt"),
        encoder=str(ASR_DIR / "encoder.int8.onnx"),
        decoder=str(ASR_DIR / "decoder.int8.onnx"),
        joiner=str(ASR_DIR / "joiner.int8.onnx"),
        num_threads=4,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="modified_beam_search",
        max_active_paths=6,
        blank_penalty=1.0,
        lm=str(LM_PATH),
        lm_scale=0.18,
    )
    pad = np.zeros(int(16000 * 0.4), dtype=np.float32)

    # 3. Scan VOV4 pools for Voice-1 loanword/code-switching clips
    sources = [
        (ROOT / "vov4_crawler/data/segments/segments.jsonl", ROOT / "vov4_crawler/data/segments/wav22", ROOT / "vov4_crawler/data/segments/wav16"),
        (ROOT / "vov4_crawler/data/segments_v4_daily/segments.jsonl", ROOT / "vov4_crawler/data/segments_v4_daily/wav22", ROOT / "vov4_crawler/data/segments_v4_daily/wav16"),
    ]
    seen_ids = set(base_ids)
    kept = []
    scanned = spk_pass = asr_pass = 0

    print("[2/4] Scanning VOV4 pools (WeSpeaker >= thresh -> Strict ASR V5+LM CER <= 3.5%)...", flush=True)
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
                    wav16, dur = load_wav16(wp)
                except Exception:
                    continue
                if dur < 1.8 or dur > 11.5:
                    continue
                rms = float(np.sqrt(np.mean(wav16 ** 2)))
                if rms < 0.015:
                    continue
                # Reject clipped leading/trailing edges (prevents mid-word cuts)
                edge_n = min(len(wav16), int(0.025 * 16000))
                if float(np.sqrt(np.mean(wav16[:edge_n] ** 2))) > 0.14 or float(np.sqrt(np.mean(wav16[-edge_n:] ** 2))) > 0.14:
                    continue
                emb = embed_wav(extractor, wav16)
                if emb is None:
                    continue
                sim = float(np.dot(emb, centroid))
                if sim < thresh:
                    continue
                spk_pass += 1

                # Exact Android verbalizer (NFD lowercase, zero OOV)
                prep_nfd = dt.prepare_text_java_exact(raw_txt)
                oov = [ch for ch in prep_nfd if ch not in allowed]
                if oov or len(prep_nfd) < 8:
                    continue

                # Strict ASR Gate
                st = recog.create_stream()
                st.accept_waveform(16000, np.concatenate([wav16, pad]))
                st.input_finished()
                while recog.is_ready(st):
                    recog.decode_stream(st)
                hyp = norm_cmp(recog.get_result(st))
                ref = norm_cmp(prep_nfd)
                if not ref or not hyp:
                    continue
                cer = 100.0 * ed(ref, hyp) / max(1, len(ref))
                wdiff = abs(len(ref.split()) - len(hyp.split()))
                if cer > 3.5 or wdiff > 1:
                    continue

                seen_ids.add(cid)
                dst = OUT_WAV / f"{cid}.wav"
                if not dst.exists():
                    write_wav22(wp, dst)
                kept.append({
                    "id": cid,
                    "wav": str(dst),
                    "text": unicodedata.normalize("NFC", prep_nfd),
                    "dur_s": round(dur, 2),
                    "sim": round(sim, 3),
                    "asr_cer": round(cer, 2),
                    "kind": "loanword_v5",
                })
                asr_pass += 1
                if asr_pass % 100 == 0:
                    print(f"  [Mine V5] scanned={scanned:,} spk_pass={spk_pass:,} STRICT_KEPT={asr_pass:,} ({time.time()-t0:.0f}s)", flush=True)

    hrs = sum(x["dur_s"] for x in kept) / 3600.0
    print(f"[3/4] Mined {len(kept):,} STRICT studio Voice-1 loanword clips ({hrs:.2f}h) out of {scanned:,} scanned ({spk_pass:,} spk_pass) in {time.time()-t0:.0f}s", flush=True)
    with OUT_META.open("w", encoding="utf-8") as fout:
        for r in kept:
            fout.write(json.dumps(r, ensure_ascii=False) + "\n")
    (OUT_DIR / "summary.json").write_text(json.dumps({
        "scanned": scanned, "spk_pass": spk_pass, "strict_kept": len(kept),
        "hours": round(hrs, 2), "thresh": round(thresh, 3), "samples": kept[:15],
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[✓] Saved {len(kept):,} strict V5 loanword clips -> {OUT_META}", flush=True)


if __name__ == "__main__":
    main()
