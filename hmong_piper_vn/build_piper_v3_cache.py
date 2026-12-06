#!/usr/bin/env python3
"""
Build Piper VITS V3 dataset.jsonl on fast WSL2 ext4 (/home/adaptive/piper_voice1_v3_work)
using the 7,121 ASR-V4 studio-gated 1x clean Voice-1 rows and REUSING already-cached
22050Hz normalized WAV & spectrogram .pt files from /home/adaptive/piper_voice1_v2_work/cache/22050.
"""
import json
import os
import pathlib
import shutil
import time
import unicodedata
from concurrent.futures import ProcessPoolExecutor

from piper_train.norm_audio import cache_norm_audio

DATA_V2_WAV = pathlib.Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/dataset_voice1_v2/wav")
DATA_V3_META = pathlib.Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/dataset_voice1_v3_clean/metadata.csv")
CKPT_DIR = pathlib.Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/work_v2_ckpt")
WORK_DIR = pathlib.Path("/home/adaptive/piper_voice1_v3_work")
CACHE_DIR = pathlib.Path("/home/adaptive/piper_voice1_v2_work/cache/22050")

_DETECTOR = None


def _init_worker():
    global _DETECTOR
    from piper_train.norm_audio import make_silence_detector
    _DETECTOR = make_silence_detector()


def _proc_one(wav_path_str: str):
    try:
        norm_p, spec_p = cache_norm_audio(
            audio_path=wav_path_str,
            cache_dir=CACHE_DIR,
            detector=_DETECTOR,
            sample_rate=22050,
        )
        return (wav_path_str, str(norm_p), str(spec_p), None)
    except Exception as e:
        return (wav_path_str, None, None, str(e))


def text_to_phoneme_ids(text: str, id_map: dict) -> tuple[list[str], list[int]]:
    nfd = unicodedata.normalize("NFD", text)
    phonemes = [ch for ch in nfd if ch in id_map]
    ids = [1, 0]
    for ch in phonemes:
        ids.extend(id_map[ch])
        ids.append(0)
    ids.append(2)
    return phonemes, ids


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    cfg_src = CKPT_DIR / "config.json"
    cfg_dst = WORK_DIR / "config.json"
    shutil.copy2(cfg_src, cfg_dst)
    cfg = json.loads(cfg_dst.read_text(encoding="utf-8"))
    id_map = cfg["phoneme_id_map"]

    rows = []
    unique_wavs = set()
    for line in DATA_V3_META.read_text(encoding="utf-8").splitlines():
        if "|" not in line:
            continue
        cid, txt = line.split("|", 1)
        wp = str(DATA_V2_WAV / f"{cid}.wav")
        if os.path.isfile(wp):
            rows.append((cid, wp, txt))
            unique_wavs.add(wp)

    wav_list = sorted(unique_wavs)
    print(f"[Piper V3 Cache] Unique WAVs={len(wav_list):,}, Total 1x clean rows={len(rows):,}", flush=True)

    t0 = time.perf_counter()
    cache_map = {}
    errors = 0
    with ProcessPoolExecutor(max_workers=8, initializer=_init_worker) as ex:
        for i, (wp, np_str, sp_str, err) in enumerate(ex.map(_proc_one, wav_list), 1):
            if err is None:
                cache_map[wp] = (np_str, sp_str)
            else:
                errors += 1
            if i % 2000 == 0 or i == len(wav_list):
                print(f"  [Cache] {i:,}/{len(wav_list):,} ok={len(cache_map):,} err={errors} ({time.perf_counter()-t0:.1f}s)", flush=True)

    out_jsonl = WORK_DIR / "dataset.jsonl"
    written = 0
    with out_jsonl.open("w", encoding="utf-8") as f:
        for cid, wp, txt in rows:
            if wp not in cache_map:
                continue
            phonemes, pids = text_to_phoneme_ids(txt, id_map)
            if len(pids) < 8:
                continue
            np_str, sp_str = cache_map[wp]
            rec = {
                "text": txt,
                "audio_path": wp,
                "speaker": None,
                "speaker_id": None,
                "phonemes": phonemes,
                "phoneme_ids": pids,
                "audio_norm_path": np_str,
                "audio_spec_path": sp_str,
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            written += 1

    print(f"[✓] Wrote {written:,} ultra-clean Piper V3 records -> {out_jsonl}", flush=True)


if __name__ == "__main__":
    main()
