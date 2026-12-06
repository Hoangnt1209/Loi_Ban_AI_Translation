"""Chuẩn bị tập Features V2 (80-dim Fbank) từ Gold Dataset manifests_v2.jsonl:
1. Kiểm tra độ phủ BPE 300 tokens (<unk> rate).
2. Chia Train (~92%) / Dev (~4%) / Test (~4%) theo bài viết (Article-Disjoint, seed=42),
   ưu tiên chọn Dev & Test từ các bài chưa từng có trong V1 để đánh giá khách quan 100%.
3. Tạo tập nhiễu nền thực tế (musan_cuts.jsonl.gz) đã tính sẵn 80-dim Fbank gồm:
   nhiễu môi trường hồng/nâu, ù điện phòng, và tiếng nói nền không rõ chữ (babble)
   làm nguồn CutMix(p=0.5, snr=(10, 20)) cho Icefall chống ồn thực địa.
4. Trích xuất 80-dim Fbank cho Dev, Test và Train (Speed Perturbation 0.9x, 1.0x, 1.1x).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import json
import random
import wave
from collections import defaultdict

import numpy as np
import sentencepiece as spm
import soundfile as sf
from lhotse import (
    CutSet,
    Fbank,
    FbankConfig,
    Recording,
    RecordingSet,
    SupervisionSegment,
    SupervisionSet,
)

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_IN = os.path.join(HERE, "dataset", "manifests_v2.jsonl")
BPE_MODEL = os.path.join(HERE, "data", "lang_bpe_300", "bpe.model")
FBANK_DIR = os.path.expanduser("~/zipformer_hmong_vn_work/fbank_v2")


def check_bpe_coverage(recs):
    sp = spm.SentencePieceProcessor()
    sp.load(BPE_MODEL)
    unk_id = sp.piece_to_id("<unk>")
    total_toks = 0
    unk_toks = 0
    unk_chars = set()
    for r in recs:
        ids = sp.encode(r["text"], out_type=int)
        total_toks += len(ids)
        for tid in ids:
            if tid == unk_id:
                unk_toks += 1
        for ch in r["text"]:
            if sp.piece_to_id(ch) == unk_id and ch != " ":
                unk_chars.add(ch)
    rate = (unk_toks / max(1, total_toks)) * 100.0
    print(f"[*] Kiểm tra BPE 300: total_tokens={total_toks:,}, <unk>={unk_toks} ({rate:.4f}%), unk_chars={sorted(unk_chars)}")
    if rate > 1.0:
        raise RuntimeError(f"Tỷ lệ <unk> vượt quá 1% ({rate:.2f}%), cần build lại BPE tokenizer!")


def split_article_disjoint(recs, seed=42):
    by_art = defaultdict(list)
    art_in_v1 = {}
    for r in recs:
        art = r["article"]
        by_art[art].append(r)
        art_in_v1[art] = art_in_v1.get(art, False) or bool(r.get("in_v1_article", False))

    unseen_arts = [a for a, inv1 in art_in_v1.items() if not inv1]
    seen_arts = [a for a, inv1 in art_in_v1.items() if inv1]

    rng = random.Random(seed)
    rng.shuffle(unseen_arts)
    rng.shuffle(seen_arts)

    total_n = len(recs)
    target_test = max(600, int(total_n * 0.04))
    target_dev = max(600, int(total_n * 0.04))

    test_recs, dev_recs, train_recs = [], [], []
    test_arts, dev_arts, train_arts = set(), set(), set()

    for a in unseen_arts:
        if len(test_recs) < target_test:
            test_recs.extend(by_art[a])
            test_arts.add(a)
        elif len(dev_recs) < target_dev:
            dev_recs.extend(by_art[a])
            dev_arts.add(a)
        else:
            train_recs.extend(by_art[a])
            train_arts.add(a)

    for a in seen_arts:
        train_recs.extend(by_art[a])
        train_arts.add(a)

    assert not (test_arts & dev_arts) and not (test_arts & train_arts) and not (dev_arts & train_arts)
    print(
        f"[✓] Chia Article-Disjoint (0% rò rỉ): "
        f"Train={len(train_recs)} ({sum(r['duration'] for r in train_recs)/3600:.2f}h, {len(train_arts)} bài) | "
        f"Dev={len(dev_recs)} ({sum(r['duration'] for r in dev_recs)/3600:.2f}h, {len(dev_arts)} bài, 100% unseen-by-V1) | "
        f"Test={len(test_recs)} ({sum(r['duration'] for r in test_recs)/3600:.2f}h, {len(test_arts)} bài, 100% unseen-by-V1)"
    )
    return train_recs, dev_recs, test_recs


def make_cuts(recs, local_wav_dir=None):
    recordings, supervisions = [], []
    for r in recs:
        uid = r["id"]
        wav_path = r["wav"]
        if local_wav_dir is not None:
            cand = os.path.join(local_wav_dir, f"{uid}.wav")
            if os.path.exists(cand):
                wav_path = cand
        if not os.path.exists(wav_path):
            continue
        rec = Recording.from_file(wav_path, recording_id=uid)
        if rec.sampling_rate != 16000:
            rec = rec.resample(16000)
        recordings.append(rec)
        supervisions.append(
            SupervisionSegment(
                id=uid,
                recording_id=uid,
                start=0.0,
                duration=rec.duration,
                text=r["text"],
                language="hmn-VN",
                speaker=r["speaker"],
            )
        )
    rec_set = RecordingSet.from_recordings(recordings)
    sup_set = SupervisionSet.from_segments(supervisions)
    return CutSet.from_manifests(recordings=rec_set, supervisions=sup_set).trim_to_supervisions()


def stage_wavs_to_ext4(recs, dst_dir):
    """Sao chép audio từ /mnt/c sang ổ WSL ext4 để Lhotse/Fbank chạy nhanh gấp 10 lần."""
    import shutil
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(dst_dir, exist_ok=True)
    tasks = []
    for r in recs:
        src = r["wav"]
        dst = os.path.join(dst_dir, f"{r['id']}.wav")
        if os.path.exists(src) and not os.path.exists(dst):
            tasks.append((src, dst))
    if tasks:
        print(f"[*] Đồng bộ {len(tasks)} file WAV train sang ext4 ({dst_dir})...")
        with ThreadPoolExecutor(max_workers=8) as ex:
            list(ex.map(lambda p: shutil.copyfile(p[0], p[1]), tasks))
    print(f"[✓] Đã sẵn sàng WAV train trên ext4.")


def build_realistic_musan_cuts(train_recs, extractor, num_clips=240, num_jobs=8):
    """Tạo kho nhiễu nền chuẩn 16kHz (pink/brown ambient noise, 50/100Hz room hum,
    và multi-speaker babble ghép chéo) rồi tính sẵn Fbank cho Lhotse CutMix."""
    noise_dir = os.path.join(FBANK_DIR, "musan_wavs")
    os.makedirs(noise_dir, exist_ok=True)
    rng = random.Random(2026)
    np_rng = np.random.default_rng(2026)

    # Nạp 80 đoạn giọng nói ngắn làm nguyên liệu ghép babble (chồng 4 giọng bị cắt nhỏ để tạo ồn đám đông)
    pool = []
    for r in rng.sample(train_recs, min(80, len(train_recs))):
        try:
            x, sr = sf.read(r["wav"], dtype="float32")
            if sr == 16000 and len(x) > 16000:
                if x.ndim > 1:
                    x = x.mean(axis=1)
                pool.append(x)
        except Exception:
            pass

    sr = 16000
    recs = []
    for i in range(num_clips):
        dur_s = float(rng.uniform(5.0, 9.5))
        n_samp = int(dur_s * sr)
        kind = i % 3

        # Nền pink/brown noise
        white = np_rng.standard_normal(n_samp).astype(np.float32)
        if kind == 0:
            # Brown outdoor wind / traffic rumble + subtle room hum
            y = np.cumsum(white).astype(np.float32)
            y -= np.mean(y)
            t = np.arange(n_samp, dtype=np.float32) / sr
            y = y / max(1e-5, np.std(y)) * 0.15 + 0.02 * np.sin(2 * np.pi * 50 * t)
        elif kind == 1 and len(pool) >= 4:
            # Multi-speaker babble (4 overlapping voice fragments + broadband ambient)
            y = white * 0.03
            for _ in range(4):
                seg = pool[rng.randrange(len(pool))]
                if len(seg) > n_samp:
                    st = rng.randint(0, len(seg) - n_samp)
                    part = seg[st : st + n_samp]
                else:
                    part = np.tile(seg, (n_samp // len(seg)) + 1)[:n_samp]
                y += np.roll(part, rng.randint(0, n_samp - 1)) * 0.18
        else:
            # Broadband indoor / microphone ambient noise (pink-like via 1-pole filter)
            y = np.zeros(n_samp, dtype=np.float32)
            acc = 0.0
            for idx_s in range(n_samp):
                acc = 0.92 * acc + white[idx_s] * 0.25
                y[idx_s] = acc
            y = y / max(1e-5, np.std(y)) * 0.12

        y = y / max(1e-4, float(np.max(np.abs(y)))) * 0.45
        wp = os.path.join(noise_dir, f"noise_{i:04d}.wav")
        sf.write(wp, y.astype(np.float32), sr, subtype="PCM_16")
        recs.append(Recording.from_file(wp, recording_id=f"musan_noise_{i:04d}"))

    musan_cuts = CutSet.from_manifests(recordings=RecordingSet.from_recordings(recs))
    print(f"[*] Trích xuất Fbank cho {len(musan_cuts)} noise clips (MUSAN-style CutMix)...")
    musan_cuts = musan_cuts.compute_and_store_features(
        extractor=extractor,
        storage_path=os.path.join(FBANK_DIR, "feats_musan"),
        num_jobs=num_jobs,
    )
    musan_cuts.to_file(os.path.join(FBANK_DIR, "musan_cuts.jsonl.gz"))
    print("[✓] Đã tạo xong musan_cuts.jsonl.gz")


def main():
    import torch
    torch.set_num_threads(1)
    os.makedirs(FBANK_DIR, exist_ok=True)
    recs = [json.loads(l) for l in open(MANIFEST_IN, encoding="utf-8") if l.strip()]
    print(f"[*] Tổng số câu Gold V2: {len(recs)} ({sum(r['duration'] for r in recs)/3600:.2f}h)")

    check_bpe_coverage(recs)
    train_recs, dev_recs, test_recs = split_article_disjoint(recs, seed=42)

    num_jobs = 10
    extractor = Fbank(FbankConfig(num_mel_bins=80))

    # 1. Test & Dev trước (nhanh, sẵn sàng chạy benchmark ngay)
    dev_gz = os.path.join(FBANK_DIR, "cuts_DEV.jsonl.gz")
    test_gz = os.path.join(FBANK_DIR, "cuts_TEST.jsonl.gz")
    if not os.path.exists(dev_gz):
        print(f"[*] Trích xuất 80-dim Fbank cho Dev ({len(dev_recs)}) với num_jobs={num_jobs}...")
        dev_cuts = make_cuts(dev_recs).compute_and_store_features(
            extractor=extractor, storage_path=os.path.join(FBANK_DIR, "feats_dev"), num_jobs=num_jobs
        )
        dev_cuts.to_file(dev_gz)
    if not os.path.exists(test_gz):
        print(f"[*] Trích xuất 80-dim Fbank cho Test ({len(test_recs)}) với num_jobs={num_jobs}...")
        test_cuts = make_cuts(test_recs).compute_and_store_features(
            extractor=extractor, storage_path=os.path.join(FBANK_DIR, "feats_test"), num_jobs=num_jobs
        )
        test_cuts.to_file(test_gz)

    # 2. MUSAN Noise Cuts
    musan_gz = os.path.join(FBANK_DIR, "musan_cuts.jsonl.gz")
    if not os.path.exists(musan_gz):
        build_realistic_musan_cuts(train_recs, extractor, num_clips=240, num_jobs=num_jobs)

    # 3. Train Cuts + Speed Perturbation (0.9x, 1.0x, 1.1x) trên ext4
    train_wav_dir = os.path.join(FBANK_DIR, "train_wavs")
    stage_wavs_to_ext4(train_recs, train_wav_dir)
    print(f"[*] Chuẩn bị Speed Perturbation 3x cho Train ({len(train_recs)} câu gốc)...")
    base_train = make_cuts(train_recs, local_wav_dir=train_wav_dir)
    train_cuts = (base_train + base_train.perturb_speed(0.9) + base_train.perturb_speed(1.1)).to_eager()
    print(f"[*] Trích xuất 80-dim Fbank cho {len(train_cuts)} Train cuts (num_jobs={num_jobs})...")
    train_cuts = train_cuts.compute_and_store_features(
        extractor=extractor,
        storage_path=os.path.join(FBANK_DIR, "feats_train"),
        num_jobs=num_jobs,
    )
    train_cuts.to_file(os.path.join(FBANK_DIR, "cuts_S.jsonl.gz"))
    print(f"[✓] HOÀN TẤT TOÀN BỘ Lhotse Fbank V2 tại {FBANK_DIR}")


if __name__ == "__main__":
    main()
