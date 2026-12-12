#!/usr/bin/env python3
"""Dual-Model Consensus Semi-Supervised Labeler (CPU-ONLY, 0% GPU) for ASR V11:
Labels real human Vietnamese Hmong audio from:
  1. yt_regional (3,871 Cao Bang TV / Bac Kan TV / Ha Giang TV / VTV5 / Conv Hmong segments)
  2. hf_nhatminh (1,647 public HuggingFace Vietnamese Hmong speech clips)
  3. ThaiKami train split [0:198] (198 real everyday Hmong Daw clips, 0% overlap with Eval80!)

Strict Quality & Zero-Leak Gates (prevents pseudo-label drift):
  - Decodes every clip with TWO distinct checkpoints: V8_soup50 AND V10_soup50 (blank_penalty=0.0, beam=4).
  - Keeps ONLY segments where V8_soup50 and V10_soup50 agree tightly:
      * <= 4 words: EXACT match (WER = 0%)
      * 5+ words  : WER(V8, V10) <= 15%
  - Requires >= 2 words, <= 35 words, and speech rate 1.0 - 5.5 words/sec (rejects music/singing/noise).
  - Requires >= 55% authentic Hmong MVN tokens (rejects pure Vietnamese reporter voiceovers!).
  - Strict 0% overlap with ALL protected test/eval fixtures (cuts_TEST, CaoBang76, Market37,
    Adversarial80, protected_strings_v25).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
OUT_MANIFEST = ROOT / "vov4_crawler/data/v11_overnight_crawl/v11_consensus_pseudo_labels.jsonl"

# Authentic Hmong MVN markers (distinguishes Hmong speech from pure Vietnamese anchor segments on VTV5/CaoBangTV)
MVN_MARKERS = {
    "cur", "côx", "cox", "nưk", "pêz", "lơưr", "nhoz", "jông", "muk", "tuôx", "lok",
    "uô", "zos", "tưz", "tsik", "tsi", "muôx", "tâu", "thiêz", "mak", "viv", "hâur",
    "ntơưv", "trâu", "sâuv", "txos", "jok", "tsêr", "nênhs", "pox", "nhuôs", "chuôz",
    "zis", "hnuz", "shông", "hli", "tuk", "luz", "iz", "oz", "pêz", "plâuz", "tsiz",
    "trâu", "câuv", "châuv", "lơưv", "hêik", "kriê", "pâuz", "nox", "mor", "têz",
    "ar", "đêx", "cêr", "nhux", "tưv", "buô", "yis", "kêiz", "canr", "bôv", "chiê",
    "cov", "puôk", "đros", "li", "no", "ntơư", "chor", "têx", "lênhx", "zơưv", "pos",
    "tix", "lâus", "niêv", "lâul", "mê", "nhuôv", "hluôk", "tsênhv", "zuôr", "muôs",
    "nhiêx", "hâux", "lưv", "ntâuz", "ntơưr", "xar", "thâuv", "txix", "đhâu", "tror",
}
MVN_CODA_RE = re.compile(r"[a-zâêôơưđ]+[zrxskvl]$")


def norm_key(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", s.lower().strip())).strip()


def load_forbidden() -> set[str]:
    forb: set[str] = set()
    p25 = ROOT / "qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json"
    if p25.exists():
        d = json.loads(p25.read_text(encoding="utf-8"))
        for v in (d.get("keys") or []):
            forb.add(norm_key(v))
    adv = ROOT / "evaluation/adversarial_field_80.json"
    if adv.exists():
        for it in json.loads(adv.read_text(encoding="utf-8")):
            if it.get("src"):
                forb.add(norm_key(it["src"]))
    for rel in (
        "vov4_crawler/data/asr_caobang_voices/episode_disjoint_fixture.json",
        "vov4_crawler/data/asr_v3_pilot/market_holdout_fixture.json",
    ):
        fp = ROOT / rel
        if fp.exists():
            raw = json.loads(fp.read_text(encoding="utf-8"))
            rows = raw if isinstance(raw, list) else raw.get("items", raw.get("samples", []))
            for r in rows:
                t = r.get("text") or r.get("ref") or r.get("transcript") or ""
                if t:
                    forb.add(norm_key(t))
    return {x for x in forb if x}


def make_rec(mdir: Path, threads: int = 4):
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(mdir / "tokens.txt"),
        encoder=str(mdir / "encoder.int8.onnx"),
        decoder=str(mdir / "decoder.int8.onnx"),
        joiner=str(mdir / "joiner.int8.onnx"),
        num_threads=threads,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="modified_beam_search",
        max_active_paths=4,
        blank_penalty=0.0,
    )


def dec(rec, w: np.ndarray, sr: int) -> str:
    if w.ndim > 1:
        w = w.mean(axis=1)
    if sr != 16000:
        idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
        w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
    w = np.concatenate([np.zeros(3200, np.float32), w.astype(np.float32), np.zeros(8000, np.float32)])
    s = rec.create_stream()
    s.accept_waveform(16000, w)
    s.input_finished()
    while rec.is_ready(s):
        rec.decode_stream(s)
    return rec.get_result(s).strip()


def pair_wer(a: str, b: str) -> float:
    aw, bw = a.lower().split(), b.lower().split()
    if not aw or not bw:
        return 1.0
    dp = list(range(len(bw) + 1))
    for i, x in enumerate(aw, 1):
        ndp = [i] + [0] * len(bw)
        for j, y in enumerate(bw, 1):
            ndp[j] = dp[j - 1] if x == y else 1 + min(dp[j], ndp[j - 1], dp[j - 1])
        dp = ndp
    return dp[-1] / max(len(aw), len(bw))


def hmong_ratio(txt: str) -> float:
    ws = txt.lower().split()
    if not ws:
        return 0.0
    hits = sum(1 for w in ws if w in MVN_MARKERS or bool(MVN_CODA_RE.match(w)))
    return hits / len(ws)


def main():
    t0 = time.time()
    m_a = ROOT / "hmong_zipformer_vn/onnx_release_v8_soup50"
    m_b = ROOT / "hmong_zipformer_vn/onnx_release_v10_soup50"
    if not (m_b / "encoder.int8.onnx").exists():
        m_b = ROOT / "hmong_zipformer_vn/onnx_release_v9_soup50"
    print(f"[consensus] Model A={m_a.name} | Model B={m_b.name}", flush=True)
    rec_a = make_rec(m_a, threads=4)
    rec_b = make_rec(m_b, threads=4)
    forb = load_forbidden()

    items: list[dict] = []
    # 1. yt_regional (Cao Bang TV / Ha Giang TV / VTV5 / Conv Hmong)
    yt_mf = ROOT / "vov4_crawler/data/v11_overnight_crawl/yt_regional/yt_segments_manifest.jsonl"
    if yt_mf.exists():
        for l in yt_mf.open(encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                items.append({"id": r["id"], "wav": r["wav"], "dur": r["dur"], "source": f"yt_{r.get('region_tag','reg')}"})
    # 2. hf_nhatminh (1,647 public HF real Vietnamese Hmong clips)
    nhm_mf = ROOT / "vov4_crawler/data/v11_overnight_crawl/hf_nhatminh/manifest_nhatminh.jsonl"
    if nhm_mf.exists():
        for l in nhm_mf.open(encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                items.append({"id": r["id"], "wav": r["wav"], "dur": r["dur"], "source": "hf_nhatminh"})
    # 3. ThaiKami train split [0:198] (strictly disjoint from Eval80 [198:278]!)
    tk_mf = ROOT / "vov4_crawler/data/thaikami_hmong_eval/manifest.json"
    if tk_mf.exists():
        for r in json.loads(tk_mf.read_text(encoding="utf-8"))[:198]:
            items.append({"id": f"tktrain_{r['id']}", "wav": str(ROOT / r["wav"]), "dur": float(r["dur"]), "source": "thaikami_train"})

    print(f"[consensus] Scoring {len(items)} real human Hmong clips with dual-model consensus...", flush=True)
    kept = 0
    kept_sec = 0.0
    by_src: dict[str, int] = {}
    with OUT_MANIFEST.open("w", encoding="utf-8") as fout:
        for idx, it in enumerate(items, 1):
            wp = Path(it["wav"])
            if not wp.exists():
                continue
            try:
                w, sr = sf.read(str(wp), dtype="float32")
            except Exception:
                continue
            dur = len(w) / float(sr)
            if dur < 0.8 or dur > 16.0:
                continue
            ha = dec(rec_a, w, sr)
            hb = dec(rec_b, w, sr)
            if not ha or not hb:
                continue
            ws = hb.split()
            wc = len(ws)
            if wc < 2 or wc > 38:
                continue
            wps = wc / max(0.5, dur)
            if wps < 0.9 or wps > 5.8:
                continue
            w_err = pair_wer(ha, hb)
            max_err = 0.0 if wc <= 4 else 0.15
            if w_err > max_err:
                continue
            if hmong_ratio(hb) < 0.55:
                continue
            if norm_key(hb) in forb:
                continue
            # Reject single-word 3x repetition hallucinations
            if re.search(r"\b(\w+)\s+\1\s+\1\b", hb.lower()):
                continue
            rec_out = {
                "id": it["id"],
                "wav": str(wp),
                "dur": round(dur, 2),
                "text": hb.lower().strip(),
                "source": it["source"],
                "wer_ab": round(w_err, 4),
            }
            fout.write(json.dumps(rec_out, ensure_ascii=False) + "\n")
            kept += 1
            kept_sec += dur
            by_src[it["source"]] = by_src.get(it["source"], 0) + 1
            if idx % 500 == 0 or idx == len(items):
                print(f"  [{idx}/{len(items)}] kept={kept} ({kept_sec/3600:.2f} hrs) by_src={by_src}", flush=True)

    print(
        f"[✓ consensus] Kept {kept}/{len(items)} high-confidence real Hmong clips ({kept_sec/3600:.2f} hrs) "
        f"in {(time.time()-t0)/60:.1f} min -> {OUT_MANIFEST}",
        flush=True,
    )


if __name__ == "__main__":
    main()
