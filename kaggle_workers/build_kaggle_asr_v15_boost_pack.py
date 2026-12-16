#!/usr/bin/env python3
"""Build tiny (~75 MB) secondary Kaggle Private Dataset `hoangnt1209/loiban-asr-v15-boost-pack` (WSL Python).

Attaches alongside the existing 11.37 GB `hoangnt1209/loiban-asr-v14-full-pack` (ZERO re-upload!) to deliver:
  1. `init_small23m_v14.pt` (46.8 MB FP16 warm-start from 10-epoch converged V14 v2)
  2. `musan_real_noise.tar.pack` (240 real MUSAN environmental noise FLACs, ~25 MB, 0% overlap with ESC-50)
  3. Upgraded `train_zipformer_v2.py` (--field-aug-prob, --polish-last-epochs, --max-wall-minutes)
"""
from __future__ import annotations

import json
import shutil
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

WIN_ROOT = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
MUSAN_DIR = Path("/home/adaptive/zipformer_hmong_vn_work/fbank_v2/musan_wavs")
STAGE = WIN_ROOT / "kaggle_workers/dataset_asr_v15_boost_pack"
TMP_FLAC = Path("/tmp/loiban_v15_musan_flac")


def enc_flac(args_tuple):
    src, dst = args_tuple
    try:
        w, sr = sf.read(str(src), dtype="float32")
        if w.ndim > 1:
            w = w.mean(axis=1)
        if sr != 16000:
            idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
            w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
        dur = len(w) / 16000.0
        if dur < 1.0:
            return None
        sf.write(str(dst), w, 16000, format="FLAC", subtype="PCM_16")
        return {"id": src.stem, "filename": dst.name, "dur_sec": round(dur, 3)}
    except Exception:
        return None


def main():
    t0 = time.time()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True, exist_ok=True)
    if TMP_FLAC.exists():
        shutil.rmtree(TMP_FLAC)
    TMP_FLAC.mkdir(parents=True, exist_ok=True)

    # 1. Warm-start weights from V14 v2 (10 epochs converged) + upgraded trainer
    v14_ckpt = WIN_ROOT / "hmong_zipformer_vn/kaggle_out_small23m_v14_v2/small23m_v14_avg3_fp16.pt"
    assert v14_ckpt.exists(), f"Missing {v14_ckpt}"
    shutil.copy2(v14_ckpt, STAGE / "init_small23m_v14.pt")
    shutil.copy2(WIN_ROOT / "hmong_zipformer_vn/train_zipformer_v2.py", STAGE / "train_zipformer_v2.py")

    # 2. Pack all 240 real MUSAN environmental noise clips as compact 16kHz FLAC .tar.pack
    wavs = sorted(MUSAN_DIR.glob("*.wav"))
    assert len(wavs) > 0, f"No wavs in {MUSAN_DIR}"
    jobs = [(w, TMP_FLAC / f"{w.stem}.flac") for w in wavs]
    with ThreadPoolExecutor(max_workers=8) as ex:
        metas = [m for m in ex.map(enc_flac, jobs) if m is not None]

    tar_p = STAGE / "musan_real_noise.tar.pack"
    with tarfile.open(tar_p, "w") as tf:
        for m in metas:
            tf.add(TMP_FLAC / m["filename"], arcname=m["filename"])
    shutil.rmtree(TMP_FLAC)

    (STAGE / "musan_real_noise.jsonl").write_text(
        "\n".join(json.dumps(m, ensure_ascii=False) for m in metas) + "\n", encoding="utf-8"
    )
    meta = {
        "title": "LoiBan ASR V15 Boost Pack (MUSAN + V14 Ckpt)",
        "id": "hoangnt1209/loiban-asr-v15-boost-pack",
        "licenses": [{"name": "CC0-1.0"}],
    }
    (STAGE / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    tot_mb = sum(f.stat().st_size for f in STAGE.rglob("*") if f.is_file()) / 1e6
    print(
        f"[✓] V15 Boost Pack READY at {STAGE}: {len(metas)} real MUSAN noise clips "
        f"({sum(m['dur_sec'] for m in metas)/60:.1f} min) | total={tot_mb:.1f} MB in {time.time()-t0:.1f}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
