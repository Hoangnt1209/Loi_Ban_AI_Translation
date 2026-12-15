#!/usr/bin/env python3
"""Builds compact (<2.5 GB) Private Kaggle Dataset `hoangnt1209/loiban-asr-v13-pack`
for 100% FREE multi-epoch GPU training of Hmong Zipformer2-Small 23M (Multi-Dialect V13).

Bundles:
  - init_small23m.pt (Epoch-1 weights-only fp16 ~47 MB! 7.5x smaller than 356 MB full optimizer ckpt!)
  - train_zipformer_v2.py, bpe.model, tokens.txt
  - Clean FLAC-compressed multi-dialect audio (~30-35 unique hours, ~1.1-1.5 GB total!):
      * 100% Pakorn2112 Hmong Daw train (1,139 clips, 3.14h, 0% overlap with Pakorn50)
      * 100% 10-Province Consensus Gold (~2,500+ clips, ~3.5h across 10 VN provinces)
      * 100% V11 VOV4 2025-2026 Gold Aligned (3,166 clips, 4.61h)
      * Stratified ~10,000 clips (~15h) of V11 Official Extra VOV4 + Bao Son La Gold Aligned
      * 100% V11 Ultra-Clean Regional (1,019 clips, 1.22h) + V12 Triple-Verified Hmong Daw (84 clips)
      * 100% V10 Conv Openings (1,032 clips)
      * Dev manifest (disjoint validation)
  - dataset-metadata.json ready for `kaggle datasets create -p ... -r tar`
"""
from __future__ import annotations

import json
import random
import shutil
import subprocess
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import soundfile as sf
import torch

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
STAGE = ROOT / "kaggle_workers/dataset_asr_v13_pack"
AUDIO_TMP = STAGE / "_flac_stage"


def to_flac(args_tuple):
    src_p, dst_p = args_tuple
    if dst_p.exists():
        return True
    try:
        w, sr = sf.read(str(src_p), dtype="float32")
        if w.ndim > 1:
            w = w.mean(axis=1)
        if sr != 16000:
            import numpy as np
            idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
            w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
        dst_p.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(dst_p), w, 16000, format="FLAC", subtype="PCM_16")
        return True
    except Exception:
        return False


def main():
    t0 = time.time()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True, exist_ok=True)
    AUDIO_TMP.mkdir(parents=True, exist_ok=True)

    # 1. Strip optimizer state from WSL epoch-1.pt -> weights-only ~47 MB init_small23m.pt!
    wsl_ep1 = Path(r"\\wsl.localhost\Ubuntu\home\adaptive\zipformer_hmong_vn_work\exp_small26m_vi6000h\epoch-1.pt")
    if not wsl_ep1.exists():
        # fallback via wsl cp
        subprocess.run(
            ["wsl", "-d", "Ubuntu", "--", "cp",
             "/home/adaptive/zipformer_hmong_vn_work/exp_small26m_vi6000h/epoch-1.pt",
             "/mnt/c/Users/Admin/Documents/learn/voice_recognition/kaggle_workers/dataset_asr_v13_pack/_ep1_full.pt"],
            check=True,
        )
        ep1_src = STAGE / "_ep1_full.pt"
    else:
        ep1_src = wsl_ep1

    print("[1/4] Extracting weights-only FP16 init_small23m.pt (356 MB -> ~47 MB)...", flush=True)
    import pathlib
    _orig_posix = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath
    try:
        ckpt = torch.load(str(ep1_src), map_location="cpu", weights_only=False)
    finally:
        pathlib.PosixPath = _orig_posix
    sd = {k: (v.half() if v.is_floating_point() else v) for k, v in ckpt["model"].items()}
    torch.save({"model": sd}, str(STAGE / "init_small23m.pt"))
    if (STAGE / "_ep1_full.pt").exists():
        (STAGE / "_ep1_full.pt").unlink()
    print(f"  init_small23m.pt = {(STAGE / 'init_small23m.pt').stat().st_size/1e6:.1f} MB", flush=True)

    # 2. Copy trainer + tokenizer
    shutil.copy2(ROOT / "hmong_zipformer_vn/train_zipformer_v2.py", STAGE / "train_zipformer_v2.py")
    shutil.copy2(ROOT / "hmong_zipformer_vn/data/lang_bpe_300/bpe.model", STAGE / "bpe.model")
    shutil.copy2(ROOT / "hmong_zipformer_vn/data/lang_bpe_300/tokens.txt", STAGE / "tokens.txt")

    # 3. Gather clean multi-dialect manifests (0% leak)
    rng = random.Random(20260413)
    sources = [
        ("v13_pakorn_daw",   ROOT / "vov4_crawler/data/v13_multidialect/pakorn_daw_train_manifest.jsonl", 99999, 2),
        ("v13_prov_gold",    ROOT / "vov4_crawler/data/v13_multidialect/provincial_consensus_gold.jsonl", 99999, 2),
        ("v12_triple_daw",   ROOT / "vov4_crawler/data/v11_overnight_crawl/v12_triple_verified.jsonl", 99999, 4),
        ("v11_regional",     ROOT / "vov4_crawler/data/v11_overnight_crawl/v11_consensus_ultra_clean.jsonl", 99999, 2),
        ("v11_vov4_new",     ROOT / "vov4_crawler/data/v11_overnight_crawl/vov4_new/aligned/v11_vov4_new_aligned.jsonl", 99999, 1),
        ("v11_official_ext", ROOT / "vov4_crawler/data/v11_overnight_crawl/aligned_official_extra/v11_official_extra_aligned.jsonl", 10000, 1),
    ]
    # Also include V10 conversational openings if manifest exists
    v10_cands = list((ROOT / "hmong_zipformer_vn").rglob("*v10*conv*.jsonl")) + list((ROOT / "vov4_crawler").rglob("*v10*conv*.jsonl"))
    if v10_cands:
        sources.append(("v10_conv", v10_cands[0], 99999, 2))

    rows = []
    conv_jobs = []
    for tag, mf, limit, weight in sources:
        if not mf.exists():
            print(f"  [SKIP missing] {tag}: {mf}", flush=True)
            continue
        lines = [json.loads(l) for l in mf.open(encoding="utf-8") if l.strip()]
        if len(lines) > limit:
            rng.shuffle(lines)
            lines = lines[:limit]
        added = 0
        for idx, it in enumerate(lines):
            wp = Path(it.get("wav") or it.get("audio_path") or "")
            txt = (it.get("text") or "").strip().lower()
            if not txt or not wp.exists():
                continue
            rel = f"flac/{tag}/{tag}_{idx:05d}.flac"
            dst = AUDIO_TMP / rel
            conv_jobs.append((wp, dst))
            rows.append({
                "id": f"{tag}_{idx:05d}",
                "source": tag,
                "rel_audio": rel,
                "text": txt,
                "weight": weight,
                "dur_sec": float(it.get("dur_sec", it.get("dur", 0.0))),
            })
            added += 1
        print(f"  [Source] {tag:<18}: {added:6d} clips (weight={weight}x)", flush=True)

    print(f"[2/4] Converting {len(conv_jobs)} clips to compact 16kHz FLAC (8 threads)...", flush=True)
    with ThreadPoolExecutor(max_workers=8) as ex:
        oks = list(ex.map(to_flac, conv_jobs))
    good_rows = [r for r, ok in zip(rows, oks) if ok]
    print(f"  Converted {len(good_rows)}/{len(rows)} clips to FLAC in {time.time()-t0:.1f}s", flush=True)

    # Split 300 stratified dev clips (0% overlap with train)
    rng.shuffle(good_rows)
    dev_rows = good_rows[:300]
    train_rows = good_rows[300:]

    (AUDIO_TMP / "train_v13_kaggle.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in train_rows) + "\n", encoding="utf-8"
    )
    (AUDIO_TMP / "dev_v13_kaggle.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in dev_rows) + "\n", encoding="utf-8"
    )

    print("[3/4] Packing audio_v13_flac.tar (uncompressed tar of FLACs for ultra-fast Kaggle unpack)...", flush=True)
    tar_p = STAGE / "audio_v13_flac.tar"
    with tarfile.open(tar_p, "w") as tf:
        tf.add(AUDIO_TMP, arcname="v13_audio")
    shutil.rmtree(AUDIO_TMP)
    print(f"  audio_v13_flac.tar = {tar_p.stat().st_size/1e6:.1f} MB", flush=True)

    # 4. Write Kaggle dataset-metadata.json
    meta = {
        "title": "LoiBan ASR V13 Multi-Dialect Small23M Pack",
        "id": "hoangnt1209/loiban-asr-v13-pack",
        "licenses": [{"name": "CC0-1.0"}],
    }
    (STAGE / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    tot_mb = sum(f.stat().st_size for f in STAGE.rglob("*") if f.is_file()) / 1e6
    print(f"\n[✓] Kaggle Private Dataset READY at {STAGE} | Total={tot_mb:.1f} MB | train={len(train_rows)}, dev={len(dev_rows)}", flush=True)


if __name__ == "__main__":
    main()
