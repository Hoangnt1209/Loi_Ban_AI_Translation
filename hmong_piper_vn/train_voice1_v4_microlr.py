#!/usr/bin/env python3
"""
Micro-LR (2e-5) Piper VITS Voice-1 Short-Phrase Upgrade from e924 (AGENTS.md compliant):
- Preserves 100% of original 4,971 9h Voice-1 WAVs WITHOUT altered silence trimming (peak-norm 0.85 + STFT only!)
- Mixes ASR-V4-verified (0% CER) same-speaker 2-5 word short slices (~18% of epoch) to cure ultrashort TTS degradation
- Warmstarts strictly from epoch=924-val_mel=0.4008.ckpt with FRESH AdamW optimizer at micro-LR 2e-5 (10x gentler than default 2e-4!)
- Saves checkpoints every 3 epochs (ep 3, 6, 9, 12, 15, 18) and exports all to Sherpa-ONNX for objective 80-case deep test!
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
import torch
from pytorch_lightning import Trainer
from pytorch_lightning.callbacks import ModelCheckpoint
from piper_train.vits.lightning import VitsModel
from piper_train.vits.mel_processing import spectrogram_torch

if hasattr(torch.serialization, "add_safe_globals"):
    torch.serialization.add_safe_globals([pathlib.PosixPath, pathlib.WindowsPath])
torch.set_float32_matmul_precision("high")

WIN_PIPER = pathlib.Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn")
SRC_DIR = WIN_PIPER / "dataset_voice1_v4_short"
META_JSONL = SRC_DIR / "metadata_v4_short.jsonl"
CKPT_IN = WIN_PIPER / "work_v2_ckpt/epoch=924-val_mel=0.4008.ckpt"
CFG_IN = WIN_PIPER / "work_v2_ckpt/config.json"
WORK_DIR = pathlib.Path("/home/adaptive/piper_voice1_v4_microlr")
CACHE_DIR = WORK_DIR / "cache/22050"
OUT_REL = WIN_PIPER / "voice1_v4_microlr"


def _cache_wav_no_trim(wav_path_str: str):
    """Peak-normalize to 0.85 and compute spectrogram_torch WITHOUT altering original silence trimming."""
    try:
        p = pathlib.Path(wav_path_str).resolve()
        h = hashlib.sha256(str(p).encode("utf-8")).hexdigest()
        norm_p = CACHE_DIR / f"{h}.pt"
        spec_p = CACHE_DIR / f"{h}.spec.pt"
        if not norm_p.exists() or not spec_p.exists():
            x, sr = sf.read(str(p), dtype="float32", always_2d=True)
            mono = x[:, 0]
            assert sr == 22050, f"Expected 22050Hz, got {sr} on {p}"
            peak = float(np.max(np.abs(mono))) if len(mono) > 0 else 0.0
            if peak > 1e-4:
                mono = mono * (0.85 / peak)
            # Ensure minimum length >= 8192 samples (segment_size) for VITS random slicing
            if len(mono) < 8448:
                pad_total = 8448 - len(mono)
                left = pad_total // 3
                right = pad_total - left
                mono = np.concatenate([np.zeros(left, dtype=np.float32), mono, np.zeros(right, dtype=np.float32)])
            audio_t = torch.from_numpy(mono.copy()).unsqueeze(0)
            torch.save(audio_t, norm_p)
            spec_t = spectrogram_torch(
                y=audio_t,
                n_fft=1024,
                sampling_rate=22050,
                hop_size=256,
                win_size=1024,
                center=False,
            ).squeeze(0)
            torch.save(spec_t, spec_p)
        return (wav_path_str, str(norm_p), str(spec_p), None)
    except Exception as e:
        return (wav_path_str, None, None, str(e))


def text_to_phoneme_ids(text: str, id_map: dict) -> tuple[list[str], list[int]]:
    nfd = unicodedata.normalize("NFD", text.lower())
    phonemes = [ch for ch in nfd if ch in id_map]
    ids = [1, 0]
    for ch in phonemes:
        ids.extend(id_map[ch])
        ids.append(0)
    ids.append(2)
    return phonemes, ids


def build_dataset():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CFG_IN, WORK_DIR / "config.json")
    cfg = json.loads((WORK_DIR / "config.json").read_text(encoding="utf-8"))
    id_map = cfg["phoneme_id_map"]

    raw_rows = [json.loads(l) for l in META_JSONL.open("r", encoding="utf-8") if l.strip()]
    orig = [r for r in raw_rows if r["kind"] == "orig_9h"]
    short_all = [r for r in raw_rows if r["kind"] == "short_slice"]
    # Prioritize 2-3 word clips (all 2w + all 3w + 400 4w = ~1,800 diverse short clips, ~26% of epoch, 0 duplicates!)
    short_23 = [r for r in short_all if r.get("words", 5) <= 3]
    short_4 = [r for r in short_all if r.get("words", 5) == 4][:400]
    short = short_23 + short_4
    rows = orig + short
    wav_list = sorted({str(SRC_DIR / r["wav"]) for r in rows if (SRC_DIR / r["wav"]).is_file()})
    print(f"[TTS V4 Cache] orig={len(orig):,} | short_2_3w={len(short_23):,} + short_4w={len(short_4):,} | unique_wavs={len(wav_list):,}", flush=True)

    t0 = time.perf_counter()
    cache_map = {}
    errs = 0
    with ProcessPoolExecutor(max_workers=8) as ex:
        for i, (wp, np_s, sp_s, err) in enumerate(ex.map(_cache_wav_no_trim, wav_list), 1):
            if err is None:
                cache_map[wp] = (np_s, sp_s)
            else:
                errs += 1
            if i % 2000 == 0 or i == len(wav_list):
                print(f"  [Cache] {i:,}/{len(wav_list):,} ok={len(cache_map):,} err={errs} ({time.perf_counter()-t0:.1f}s)", flush=True)

    ds_p = WORK_DIR / "dataset.jsonl"
    written = 0
    with ds_p.open("w", encoding="utf-8") as f:
        for r in rows:
            wp = str(SRC_DIR / r["wav"])
            if wp not in cache_map:
                continue
            phonemes, pids = text_to_phoneme_ids(r["text"], id_map)
            if len(pids) < 6:
                continue
            np_s, sp_s = cache_map[wp]
            f.write(json.dumps({
                "text": r["text"],
                "audio_path": wp,
                "speaker": None,
                "speaker_id": None,
                "phonemes": phonemes,
                "phoneme_ids": pids,
                "audio_norm_path": np_s,
                "audio_spec_path": sp_s,
            }, ensure_ascii=False) + "\n")
            written += 1
    print(f"[✓] Wrote {written:,} Piper V4 micro-LR records -> {ds_p}", flush=True)
    return cfg, ds_p


def main():
    cfg, ds_p = build_dataset()
    torch.backends.cudnn.benchmark = True
    torch.manual_seed(202604)

    model = VitsModel(
        num_symbols=int(cfg["num_symbols"]),
        num_speakers=int(cfg["num_speakers"]),
        sample_rate=int(cfg["audio"]["sample_rate"]),
        dataset=[ds_p],
        learning_rate=2e-5,
        lr_decay=0.995,
        batch_size=16,
        validation_split=0.02,
        num_test_examples=0,
        num_workers=4,
    )

    ckpt = torch.load(str(CKPT_IN), map_location="cpu", weights_only=False)
    missing, unexpected = model.load_state_dict(ckpt["state_dict"], strict=True)
    print(f"[✓] Warmstarted ALL weights strictly from {CKPT_IN.name} (missing={len(missing)}, unexpected={len(unexpected)}, fresh AdamW lr=2e-5)", flush=True)

    ckpt_dir = WORK_DIR / "checkpoints"
    if ckpt_dir.exists():
        shutil.rmtree(ckpt_dir)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    cb = ModelCheckpoint(
        dirpath=str(ckpt_dir),
        filename="v4_microlr_ep{epoch:02d}",
        every_n_epochs=3,
        save_top_k=-1,
    )
    trainer = Trainer(
        default_root_dir=str(WORK_DIR),
        accelerator="gpu",
        devices=1,
        max_epochs=18,
        precision=16,
        callbacks=[cb],
        log_every_n_steps=50,
    )
    trainer.fit(model)

    OUT_REL.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WORK_DIR / "config.json", OUT_REL / "config.json")
    shutil.copy2(WIN_PIPER / "voice1_9h/tokens.txt", OUT_REL / "tokens.txt")

    for ck in sorted(ckpt_dir.glob("*.ckpt")):
        base = ck.stem
        raw_onnx = OUT_REL / f"{base}.onnx"
        sherpa_onnx_p = OUT_REL / f"{base}_sherpa.onnx"
        print(f"[*] Exporting {ck.name} -> {sherpa_onnx_p.name}...", flush=True)
        subprocess.run([sys.executable, "-m", "piper_train.export_onnx", str(ck), str(raw_onnx)], check=True)
        subprocess.run([sys.executable, "-u", str(WIN_PIPER / "export_sherpa_v2.py"), str(raw_onnx), str(sherpa_onnx_p)], check=True)
        raw_onnx.unlink(missing_ok=True)

    print(f"[✓] ALL TTS V4 micro-LR checkpoints exported -> {OUT_REL}", flush=True)


if __name__ == "__main__":
    main()
