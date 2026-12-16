#!/usr/bin/env python3
"""Build Full-Corpus Zero-Leak Private Kaggle Dataset `hoangnt1209/loiban-asr-v14-full-pack` (WSL Python).

Combines ALL clean zero-leak Hmong speech (~155-165 unique hours, ~105k clips) into compact
~1 GB FLAC `.tar.pack` shards (named `.pack` so Kaggle NEVER explodes 100k tiny files onto slow GCS FUSE!):
  1. 100% of V12 clean corpus (~146h: VOV4 official, V11 multi-speaker, Bao Son La, Pakorn, V10 Conv, V9 Names, V12 Triple-Verified ThaiKami)
  2. 100% of V13 Multi-Dialect Gold (Pakorn Daw train + 10-Province Consensus Gold, ~6.85h)
  3. 100% of V14 Conversational Dual-Teacher Noisy Student Gold (real everyday Cao Bang / Ha Giang / multi-dialect)
  4. Warm-start weights `init_small23m_v13.pt` (46.8 MB FP16 from Kaggle v6 6-epoch converged Small 23M!)

STRICT ZERO-LEAK GUARD against EVERY evaluation suite:
  - Clean113 (CaoBang76 + Market37), BaoSonLa 28, cuts_TEST (898), PakornHmongDaw50,
    ThaiKami-Eval80 [198:278], Real Field CaoBang (ban-thu), Adversarial80, Auditor2_60,
    and protected_strings_v25.json.
"""
from __future__ import annotations

import csv
import gzip
import json
import os
import random
import re
import shutil
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

WIN_ROOT = Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
WSL_WORK = Path("/home/adaptive/zipformer_hmong_vn_work")
STAGE = WIN_ROOT / "kaggle_workers/dataset_asr_v14_full_pack"
SHARD_TMP = Path("/tmp/loiban_v14_shard_tmp")

SHARD_MAX_CLIPS = 12000  # ~9 shards of ~1.0-1.2 GB each


def win_to_wsl(s: str) -> str:
    s = str(s).replace("\\", "/")
    if len(s) >= 2 and s[1] == ":":
        return f"/mnt/{s[0].lower()}{s[2:]}"
    return s


def norm_key(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", (s or "").lower().strip())).strip()


def load_strict_leak_guard() -> tuple[set[str], set[str]]:
    """Return (forbidden_texts, forbidden_stems) across ALL 10+ unseen eval suites."""
    forb_txt: set[str] = set()
    forb_stems: set[str] = set()

    # 1. cuts_TEST (898 frozen unseen VOV4)
    ct = WSL_WORK / "fbank_v12_reverb_daw/cuts_TEST.jsonl.gz"
    if ct.exists():
        with gzip.open(ct, "rt", encoding="utf-8") as f:
            for line in f:
                c = json.loads(line)
                forb_stems.add(c.get("id", ""))
                sups = c.get("supervisions", [])
                if sups:
                    forb_txt.add(norm_key(sups[0].get("text", "")))

    # 2. Clean113 (CaoBang76 + Market37)
    for rel in ("asr_caobang_voices/episode_disjoint_fixture.json", "asr_v3_pilot/market_holdout_fixture.json"):
        p = WIN_ROOT / "vov4_crawler/data" / rel
        if p.exists():
            obj = json.loads(p.read_text(encoding="utf-8"))
            rows = obj.get("rows", []) if isinstance(obj, dict) else obj
            for r in rows:
                if r.get("id"):
                    forb_stems.add(str(r["id"]).strip())
                txt = norm_key(r.get("text") or r.get("reference") or "")
                if txt:
                    forb_txt.add(txt)

    # 3. BaoSonLa 28 unseen
    bsl_csv = WIN_ROOT / "vov4_crawler/data/asr_baosonla_review/review_queue.csv"
    if bsl_csv.exists():
        with bsl_csv.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                cid = (r.get("id") or r.get("clip_id") or "").strip()
                if cid:
                    forb_stems.add(cid)
                txt = norm_key(r.get("reviewed_mvn") or r.get("publisher_text") or r.get("reference") or r.get("text") or "")
                if txt:
                    forb_txt.add(txt)

    # 4. PakornHmongDaw50
    pk50 = WIN_ROOT / "evaluation/pakorn_hmong_daw_50/manifest.json"
    if pk50.exists():
        for it in json.loads(pk50.read_text(encoding="utf-8")):
            for k in ("rpa_ref", "mvn_ref"):
                if it.get(k):
                    forb_txt.add(norm_key(it[k]))

    # 5. ThaiKami-Eval80 [198:278]
    tk = WIN_ROOT / "vov4_crawler/data/thaikami_hmong_eval/manifest.json"
    if tk.exists():
        for it in json.loads(tk.read_text(encoding="utf-8"))[198:278]:
            if it.get("wav"):
                forb_stems.add(Path(it["wav"]).stem)

    # 6. Real Field CaoBang (ban-thu)
    bt = Path("/mnt/c/Users/Admin/AppData/Local/MongLinkRecorder/data/ban-thu")
    if bt.exists():
        for jp in bt.rglob("*.json"):
            try:
                m = json.loads(jp.read_text(encoding="utf-8"))
                t = norm_key(m.get("text") or m.get("text_hmong") or "")
                if t:
                    forb_txt.add(t)
            except Exception:
                pass

    # 7. Adversarial80 + Auditor2_60 + protected_strings_v25.json
    for rel in ("evaluation/adversarial_field_80.json", "evaluation/adversarial_auditor2_60.json"):
        p = WIN_ROOT / rel
        if p.exists():
            for it in json.loads(p.read_text(encoding="utf-8")):
                if it.get("src"):
                    forb_txt.add(norm_key(it["src"]))

    prot = WIN_ROOT / "qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json"
    if prot.exists():
        for s in json.loads(prot.read_text(encoding="utf-8")):
            if isinstance(s, str) and len(s.split()) >= 4:
                forb_txt.add(norm_key(s))

    forb_txt.discard("")
    forb_stems.discard("")
    return forb_txt, forb_stems


def encode_one_flac(args_tuple):
    src_p, dst_p = args_tuple
    try:
        w, sr = sf.read(src_p, dtype="float32")
        if w.ndim > 1:
            w = w.mean(axis=1)
        if sr != 16000:
            idx = np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr))
            w = np.interp(idx, np.arange(len(w)), w).astype(np.float32)
        dur = len(w) / 16000.0
        if dur < 0.45 or dur > 20.0:
            return None
        sf.write(dst_p, w, 16000, format="FLAC", subtype="PCM_16")
        return round(dur, 3)
    except Exception:
        return None


def main():
    t0 = time.time()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True, exist_ok=True)

    forb_txt, forb_stems = load_strict_leak_guard()
    print(f"[LeakGuard] Loaded {len(forb_txt):,} forbidden texts + {len(forb_stems):,} forbidden audio stems.", flush=True)

    # 1. Copy warm-start weights (Small 23M V13 6-epoch converged avg3 FP16!) + trainer + BPE
    init_src = WIN_ROOT / "hmong_zipformer_vn/kaggle_out_small23m_v13/small23m_v13_avg3_fp16.pt"
    assert init_src.exists(), f"Missing {init_src}"
    shutil.copy2(init_src, STAGE / "init_small23m_v13.pt")
    shutil.copy2(WIN_ROOT / "hmong_zipformer_vn/train_zipformer_v2.py", STAGE / "train_zipformer_v2.py")
    shutil.copy2(WIN_ROOT / "hmong_zipformer_vn/data/lang_bpe_300/bpe.model", STAGE / "bpe.model")
    shutil.copy2(WIN_ROOT / "hmong_zipformer_vn/data/lang_bpe_300/tokens.txt", STAGE / "tokens.txt")

    # 2. Collect ALL unique clean audio entries (deduplicated by audio path)
    entries: list[dict] = []
    seen_paths: set[str] = set()
    leak_skipped = 0

    def try_add(cid: str, src_path: str, text: str, source_tag: str, weight: int, do_sp: bool):
        nonlocal leak_skipped
        if src_path in seen_paths or not os.path.isfile(src_path):
            return False
        nk = norm_key(text)
        stem = Path(src_path).stem
        if not nk or nk in forb_txt or stem in forb_stems or cid in forb_stems:
            leak_skipped += 1
            return False
        seen_paths.add(src_path)
        # Boost short conversational utterances (<= 5 words) so opening phrases are rock-solid
        n_words = len(nk.split())
        eff_w = max(weight, 2) if n_words <= 4 else weight
        eff_sp = do_sp or (n_words <= 4)
        entries.append({
            "id": cid,
            "src_path": src_path,
            "source": source_tag,
            "text": text.strip().lower(),
            "weight": eff_w,
            "speed_perturb": eff_sp,
        })
        return True

    # 2A. 100% of V12 clean corpus (~146h: VOV4 + V11 + BSL + Pakorn + V10 Conv + V9 Names + V12 ThaiKami)
    cuts_v12 = WSL_WORK / "fbank_v12_reverb_daw/cuts_S.jsonl.gz"
    n_v12 = 0
    with gzip.open(cuts_v12, "rt", encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            cid = c.get("id", "")
            if "_sp0.9" in cid or "_sp1.1" in cid or re.search(r"_r\d+$", cid):
                continue
            srcs = c.get("recording", {}).get("sources", [])
            sups = c.get("supervisions", [])
            if not srcs or not sups:
                continue
            sp = srcs[0].get("source", "")
            txt = sups[0].get("text", "")
            pref = cid.split("_")[0]
            # Broadcast VOV4 = 1x (already ~111h!); Non-VOV4 / multi-dialect / conv = oversampled + SP!
            if pref in ("vov4d", "vov4", "v4v1"):
                w, dsp = 1, False
            elif pref in ("v12tv", "v10conv", "v9n"):
                w, dsp = 3, True
            elif pref in ("pakorn", "bsl"):
                w, dsp = 2, True
            else:  # v11 multi-speaker
                w, dsp = 1, True
            if try_add(f"c12_{n_v12:06d}", sp, txt, f"v12_{pref}", w, dsp):
                n_v12 += 1
    print(f"  [Source] V12 Full Clean Corpus : {n_v12:,} unique clips", flush=True)

    # 2B. V13 + V14 Multi-Dialect & Conversational Noisy Student Gold
    extra_manifests = [
        ("v13_pakorn",   WIN_ROOT / "vov4_crawler/data/v13_multidialect/pakorn_daw_train_manifest.jsonl", 2, True),
        ("v13_prov",     WIN_ROOT / "vov4_crawler/data/v13_multidialect/provincial_consensus_gold.jsonl", 2, True),
        ("v14_conv_ns",  WIN_ROOT / "vov4_crawler/data/v14_conversational/v14_noisy_student_gold.jsonl",  3, True),
    ]
    for tag, mf, w, dsp in extra_manifests:
        if not mf.exists():
            print(f"  [SKIP missing] {tag}: {mf}", flush=True)
            continue
        cnt = 0
        for idx, line in enumerate(mf.open(encoding="utf-8")):
            if not line.strip():
                continue
            it = json.loads(line)
            sp = win_to_wsl(it.get("wav") or it.get("audio_path") or "")
            txt = it.get("text") or ""
            if try_add(f"{tag}_{idx:05d}", sp, txt, tag, w, dsp):
                cnt += 1
        print(f"  [Source] {tag:<22}: {cnt:,} unique clips (w={w}x, sp={dsp})", flush=True)

    print(f"\n[Summary] Total unique clean clips={len(entries):,} | leak_skipped={leak_skipped}", flush=True)

    # 3. Deterministic stratified split: 600 disjoint DEV clips, rest TRAIN
    rng = random.Random(20261216)
    rng.shuffle(entries)
    dev_entries = entries[:600]
    train_entries = entries[600:]
    for e in dev_entries:
        e["split"] = "dev"
    for e in train_entries:
        e["split"] = "train"
    all_entries = dev_entries + train_entries

    # 4. Pack into ~1 GB FLAC `.tar.pack` shards using 12 parallel workers (low temp disk!)
    n_shards = (len(all_entries) + SHARD_MAX_CLIPS - 1) // SHARD_MAX_CLIPS
    train_meta: list[dict] = []
    dev_meta: list[dict] = []
    tot_dur = 0.0

    for s_idx in range(n_shards):
        chunk = all_entries[s_idx * SHARD_MAX_CLIPS : (s_idx + 1) * SHARD_MAX_CLIPS]
        if SHARD_TMP.exists():
            shutil.rmtree(SHARD_TMP)
        SHARD_TMP.mkdir(parents=True, exist_ok=True)

        jobs = []
        for e in chunk:
            fn = f"{e['id']}.flac"
            jobs.append((e["src_path"], str(SHARD_TMP / fn)))

        with ThreadPoolExecutor(max_workers=12) as ex:
            durs = list(ex.map(encode_one_flac, jobs, chunksize=32))

        shard_name = f"shard_{s_idx:02d}.tar.pack"
        shard_path = STAGE / shard_name
        kept_s = 0
        with tarfile.open(shard_path, "w") as tf:
            for e, dur in zip(chunk, durs):
                if dur is None:
                    continue
                fn = f"{e['id']}.flac"
                tf.add(SHARD_TMP / fn, arcname=fn)
                rec = {
                    "id": e["id"],
                    "shard": shard_name,
                    "filename": fn,
                    "source": e["source"],
                    "text": e["text"],
                    "weight": e["weight"],
                    "speed_perturb": e["speed_perturb"],
                    "dur_sec": dur,
                }
                if e["split"] == "dev":
                    dev_meta.append(rec)
                else:
                    train_meta.append(rec)
                tot_dur += dur
                kept_s += 1

        shutil.rmtree(SHARD_TMP)
        print(
            f"  [Shard {s_idx+1:02d}/{n_shards:02d}] {shard_name}: {kept_s:,} clips | "
            f"{shard_path.stat().st_size/1e6:.1f} MB | cum={tot_dur/3600:.2f}h ({time.time()-t0:.1f}s)",
            flush=True,
        )

    # 5. Write manifests + assert ZERO leak on final train_meta
    final_leak = sum(1 for r in train_meta if norm_key(r["text"]) in forb_txt)
    assert final_leak == 0, f"FATAL LEAK DETECTED: {final_leak}"

    (STAGE / "train_v14_full.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in train_meta) + "\n", encoding="utf-8"
    )
    (STAGE / "dev_v14_full.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in dev_meta) + "\n", encoding="utf-8"
    )
    meta = {
        "title": "LoiBan ASR V14 Full-Corpus Small23M Pack",
        "id": "hoangnt1209/loiban-asr-v14-full-pack",
        "licenses": [{"name": "CC0-1.0"}],
    }
    (STAGE / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    tot_gb = sum(f.stat().st_size for f in STAGE.rglob("*") if f.is_file()) / 1e9
    print(
        f"\n[✓] V14 FULL-CORPUS KAGGLE PACK READY at {STAGE}\n"
        f"    train={len(train_meta):,} clips | dev={len(dev_meta):,} clips | unique_hours={tot_dur/3600:.2f}h\n"
        f"    shards={n_shards} (.tar.pack) | total_size={tot_gb:.2f} GB | LEAK_HITS=0 | elapsed={(time.time()-t0)/60:.1f} min",
        flush=True,
    )


if __name__ == "__main__":
    main()
