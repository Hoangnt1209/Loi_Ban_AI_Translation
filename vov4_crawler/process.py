"""Xử lý audio VOV4 tiếng Mông -> các câu ngắn (audio + text) để train ASR / TTS.

Pipeline cho mỗi bài viết:
  1. Đọc mp3, tách nhạc nền bằng Demucs (htdemucs) -> lấy track "vocals" (giọng nói sạch)
     và đo mức nhạc nền (accompaniment) theo từng khung 100ms.
  2. Tính CTC emission bằng model forced-alignment đa ngôn ngữ MMS (300M, chữ Latin).
  3. Tách kịch bản thành câu, căn chỉnh bằng CTC-segmentation (chịu được việc text
     không khớp 100% với audio: nhạc hiệu, đoạn hát, phỏng vấn không có trong text...).
  4. Lọc theo điểm alignment, độ dài, tỉ lệ nhạc nền; cắt ra file wav.

Đầu ra (trong data/segments/):
  wav16/<seg_id>.wav     16 kHz, giọng đã tách nhạc  -> dùng cho ASR
  wav22/<seg_id>.wav     22.05 kHz, audio gốc        -> dùng cho TTS (chỉ những câu không có nhạc nền)
  segments.jsonl         metadata từng câu

Chạy (trong WSL, đã `source ~/venvs/vov4_proc/bin/activate`):
  python process.py --limit 5            # thử 5 bài
  python process.py                      # chạy hết (resume được)
"""
import argparse
import json
import os
import re
import sys
import traceback
import unicodedata
from math import gcd

import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
ARTICLES_FILE = os.path.join(DATA, "articles.jsonl")
AUDIO_DIR = os.path.join(DATA, "audio")
OUT = os.path.join(DATA, "segments")

# Chuyên mục ca nhạc -> bỏ
SKIP_CATEGORIES = {
    "cer-lov-jev-hnuz-ciez-ca-nhac-chu-nhat",
    "suoz-gaux-cxuo-menhx-cxux-tsous-nenhs-ca-nhac-cac-dan-toc-thieu-so",
    "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay",
}

ALIGN_MODEL = "MahmoudAshraf/mms-300m-1130-forced-aligner"
DEV = "cuda" if torch.cuda.is_available() else "cpu"


# --------------------------------------------------------------------------- audio utils
def resample(x, sr_in, sr_out):
    if sr_in == sr_out:
        return x
    g = gcd(sr_in, sr_out)
    return resample_poly(x, sr_out // g, sr_in // g).astype(np.float32)


def load_audio(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)  # (T, C)
    return x.T, sr  # (C, T)


# --------------------------------------------------------------------------- demucs
_demucs = None


def separate(x, sr):
    """Trả về (vocals_mono@sr_model, accomp_mono@sr_model, sr_model)."""
    global _demucs
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    if _demucs is None:
        _demucs = get_model("htdemucs").to(DEV).eval()
    m = _demucs
    y = np.stack([resample(c, sr, m.samplerate) for c in x])
    if y.shape[0] == 1:
        y = np.repeat(y, 2, axis=0)
    wav = torch.from_numpy(y[:2]).to(DEV)
    ref = wav.mean(0)
    mean, std = ref.mean(), ref.std() + 1e-8
    with torch.no_grad():
        src = apply_model(m, ((wav - mean) / std)[None], device=DEV, split=True,
                          overlap=0.25, progress=False)[0]
    src = src * std + mean
    vi = m.sources.index("vocals")
    vocals = src[vi].mean(0)
    accomp = (src.sum(0) - src[vi]).mean(0)
    return vocals.cpu().numpy(), accomp.cpu().numpy(), m.samplerate


def estimate_f0_and_gender(wav16):
    """Đo cao độ cơ bản (F0 trung vị) trên các khung có tiếng nói bằng tự tương quan (autocorrelation).
    F0 < 165Hz: Nam (male), F0 >= 165Hz: Nữ (female)."""
    sr = 16000
    win = int(0.04 * sr)  # 40ms
    hop = int(0.02 * sr)  # 20ms
    lag_min = int(sr / 320)  # 320 Hz
    lag_max = int(sr / 75)   # 75 Hz
    f0s = []
    for start in range(0, len(wav16) - win, hop):
        frame = wav16[start:start + win]
        energy = float(np.mean(frame ** 2))
        if energy < 1e-4:
            continue
        frame = frame - frame.mean()
        r = np.correlate(frame, frame, mode="full")[win - 1:]
        if r[0] <= 0:
            continue
        r = r / r[0]
        sub = r[lag_min:lag_max]
        peak_idx = int(np.argmax(sub)) + lag_min
        if r[peak_idx] >= 0.35:
            f0s.append(sr / peak_idx)
    if len(f0s) < 5:
        return 0.0, "unknown"
    med_f0 = float(np.median(f0s))
    gender = "male" if med_f0 < 165.0 else "female"
    return round(med_f0, 1), gender


def frame_db(x, sr, hop=0.1):
    n = int(sr * hop)
    T = len(x) // n
    f = x[: T * n].reshape(T, n)
    return 10 * np.log10((f ** 2).mean(1) + 1e-10)


# --------------------------------------------------------------------------- CTC model
_aligner = None


def get_aligner():
    global _aligner
    if _aligner is None:
        from transformers import AutoModelForCTC, AutoTokenizer

        tok = AutoTokenizer.from_pretrained(ALIGN_MODEL)
        model = AutoModelForCTC.from_pretrained(ALIGN_MODEL).to(DEV).eval()
        if DEV == "cuda":
            model = model.half()
        vocab = tok.get_vocab()
        _aligner = (model, vocab)
    return _aligner


@torch.no_grad()
def emissions(x16, chunk_s=30, ctx_s=2):
    """Log-prob CTC cho audio dài, xử lý theo cửa sổ 30s có ngữ cảnh 2s hai bên."""
    model, _ = get_aligner()
    sr = 16000
    hop = int(chunk_s * sr)
    ctx = int(ctx_s * sr)
    outs = []
    x = (x16 - x16.mean()) / (x16.std() + 1e-7)
    for s in range(0, len(x), hop):
        a, b = max(0, s - ctx), min(len(x), s + hop + ctx)
        seg = torch.from_numpy(x[a:b]).to(DEV)[None]
        if DEV == "cuda":
            seg = seg.half()
        lp = torch.log_softmax(model(seg).logits.float(), -1)[0]
        fps = lp.shape[0] / ((b - a) / sr)
        i0 = int(round((s - a) / sr * fps))
        i1 = i0 + int(round(min(hop, len(x) - s) / sr * fps))
        outs.append(lp[i0:i1].cpu())
    lp = torch.cat(outs).numpy()
    return lp, len(x16) / sr / lp.shape[0]


# --------------------------------------------------------------------------- text
CREDIT_RE = re.compile(r"(cxêik nhênhv|cxeik nhenhv|biên dịch|thực hiện|^\(?nguồn)", re.I)


def split_sentences(paragraphs, max_words=28):
    paras = list(paragraphs)
    # dòng cuối thường là tên tác giả/biên dịch
    while paras and (CREDIT_RE.search(paras[-1]) or len(paras[-1].split()) <= 4):
        paras.pop()
    sents = []
    for p in paras:
        for s in re.split(r"(?<=[.!?;:…])\s+", p):
            s = s.strip()
            if not s:
                continue
            words = s.split()
            if len(words) <= max_words:
                sents.append(s)
                continue
            # câu dài: tách theo dấu phẩy, gom lại thành cụm <= max_words
            cur = []
            for part in re.split(r"(?<=,)\s+", s):
                pw = part.split()
                if cur and len(cur) + len(pw) > max_words:
                    sents.append(" ".join(cur))
                    cur = []
                cur += pw
            if cur:
                sents.append(" ".join(cur))
    return sents


def romanize(s):
    """Chữ Mông VN (có dấu Việt) -> dạng ngữ âm để align chuẩn với MMS.
    Loại bỏ phụ âm cuối ghi thanh điệu (-x, -z, -v, -s, -r, -k, -l) và ánh xạ âm đầu."""
    s = s.lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    out = []
    for w in s.split():
        # Bỏ chữ cái ghi thanh điệu ở cuối âm tiết chữ Mông VN (nếu không phải từ ngắn 1-2 ký tự)
        if len(w) >= 3 and w[-1] in "xzvsrkl" and w[-2] not in "xzvsrkl":
            w = w[:-1]
        # Ánh xạ một số phụ âm đầu chữ Mông VN sang âm phát âm tương đương
        for a, b in [("tx", "ch"), ("ts", "ch"), ("cx", "kh"), ("ntx", "nch"), ("nts", "nch"), ("z", "y")]:
            if w.startswith(a):
                w = b + w[len(a):]
                break
        out.append(w)
    return " ".join(out)


# --------------------------------------------------------------------------- alignment
def align(lp, frame_dur, sents):
    """Căn chỉnh câu bằng Dynamic Programming trực tiếp trên chuỗi âm vị giải mã của MMS."""
    _, vocab = get_aligner()
    inv = {i: t for t, i in vocab.items()}

    # 1. Giải mã CTC greedy kèm chỉ số frame của từng ký tự phát âm
    g = lp.argmax(1)
    dec_chars, dec_frames, dec_probs = [], [], []
    prev = -1
    for t, tok in enumerate(g):
        tok = int(tok)
        if tok != prev and tok >= 4:  # các chữ cái a-z trong vocab
            dec_chars.append(inv[tok])
            dec_frames.append(t)
            dec_probs.append(float(lp[t, tok]))
        prev = tok
    if len(dec_chars) < 10:
        return []
    dec_str = "".join(dec_chars)
    M = len(dec_str)

    # 2. Ghép chuỗi ký tự của các câu và ghi nhận vị trí câu
    keep, spans = [], []
    full_t = []
    cur_len = 0
    for s in sents:
        r = re.sub(r"[^a-z]", "", romanize(s))
        if len(r) >= 4:
            c0 = cur_len
            full_t.append(r)
            cur_len += len(r)
            keep.append(s)
            spans.append((c0, cur_len))
    if not keep:
        return []
    target_str = "".join(full_t)
    N = len(target_str)

    # 3. Smith-Waterman / Semi-global DP: target_str[0..N] khớp vào đoạn con của dec_str[0..M]
    # Cho phép bỏ qua hoàn toàn phần nhạc hiệu / lời chào đầu & cuối trong dec_str (chi phí 0 ở hàng i=0)
    dp = np.zeros((N + 1, M + 1), dtype=np.float32)
    bt = np.zeros((N + 1, M + 1), dtype=np.int8)  # 1: diag, 2: up (del in audio), 3: left (ins in audio)
    for i in range(1, N + 1):
        dp[i, 0] = -i * 1.5
        bt[i, 0] = 2

    t_arr = np.frombuffer(target_str.encode("ascii"), dtype=np.uint8)
    d_arr = np.frombuffer(dec_str.encode("ascii"), dtype=np.uint8)
    vowels = set(b"aeiouy")

    for i in range(1, N + 1):
        tc = t_arr[i - 1]
        is_v = tc in vowels
        for j in range(1, M + 1):
            dc = d_arr[j - 1]
            if tc == dc:
                sub = 2.0
            elif is_v and (dc in vowels):
                sub = 0.2  # nguyên âm gần nhau
            else:
                sub = -1.2
            v_diag = dp[i - 1, j - 1] + sub
            v_up = dp[i - 1, j] - 1.2
            v_left = dp[i, j - 1] - 1.0
            if v_diag >= v_up and v_diag >= v_left:
                dp[i, j] = v_diag
                bt[i, j] = 1
            elif v_up >= v_left:
                dp[i, j] = v_up
                bt[i, j] = 2
            else:
                dp[i, j] = v_left
                bt[i, j] = 3

    # Truy vết từ ô có điểm cao nhất trên toàn ma trận (cho phép audio kết thúc sớm hơn bài viết dài trên web)
    flat_idx = int(np.argmax(dp))
    i, j = divmod(flat_idx, M + 1)
    max_matched_i = i
    t2d = np.full(N + 1, -1, dtype=np.int32)
    while i > 0 and j > 0:
        t2d[i] = j
        b = bt[i, j]
        if b == 1:
            i -= 1
            j -= 1
        elif b == 2:
            i -= 1
        else:
            j -= 1
    t2d[i] = j

    out = []
    for s, (c0, c1) in zip(keep, spans):
        if c1 > max_matched_i or t2d[c0] < 0 or t2d[c1] < 0:
            # Câu này nằm ở phần văn bản không được đọc trong audio -> loại bỏ!
            continue
        j0 = max(0, min(M - 1, int(t2d[c0])))
        j1 = max(j0 + 1, min(M, int(t2d[c1])))
        # Co hẹp 1 ký tự ở đầu câu và nới thêm 2 ký tự ở cuối câu để tránh dính âm cuối câu trước hoặc cắt sớm âm cuối câu này
        j0_pad = min(j1 - 1, j0 + 1)
        st = dec_frames[j0_pad] * frame_dur + 0.04
        en = (dec_frames[j1 - 1] + 4) * frame_dur + 0.28
        # Kiểm tra không có khoảng lặng/nhạc cắt ngang > 2.5s ở giữa câu
        frames_seg = dec_frames[j0:j1]
        max_gap = float(np.diff(frames_seg).max() * frame_dur) if len(frames_seg) > 1 else 0.0
        length_ratio = (j1 - j0) / max(1, c1 - c0)
        seg_dp_gain = (dp[c1, j1] - dp[c0, j0]) / max(1, c1 - c0)
        audio_decoded = dec_str[j0:j1]
        score = float(seg_dp_gain) if (0.70 <= length_ratio <= 1.40 and max_gap <= 2.2) else -5.0
        out.append((s, st, en, score, audio_decoded))
    return out


# --------------------------------------------------------------------------- main
def process_article(rec, args, fout):
    files = sorted(f for f in os.listdir(AUDIO_DIR) if f.startswith(rec["id"] + "_") and not f.endswith(".part"))
    if len(files) != 1:  # bài có nhiều audio: chưa biết text thuộc file nào -> bỏ qua
        return 0
    path = os.path.join(AUDIO_DIR, files[0])
    x, sr = load_audio(path)
    dur = x.shape[1] / sr
    if dur < 20 or dur > args.max_audio_min * 60:
        return 0

    vocals, accomp, sr_m = separate(x, sr)
    v_db, a_db = frame_db(vocals, sr_m), frame_db(accomp, sr_m)
    music = (a_db > -50) & (a_db > v_db - args.music_margin_db)  # khung có nhạc nền đáng kể

    v16 = resample(vocals, sr_m, 16000)
    lp, fdur = emissions(v16)
    sents = split_sentences(rec["paragraphs"])
    aligned = align(lp, fdur, sents)

    orig_mono = x.mean(0)
    o22 = resample(orig_mono, sr, 22050)
    n = 0
    for k, (text, st, en, raw_score, audio_decoded) in enumerate(aligned):
        score = float(raw_score)  # điểm khớp DP trung bình/ký tự
        st, en = max(0.0, st), min(dur, en)
        d = en - st
        if d < args.min_dur or d > args.max_dur or score < args.min_score:
            continue
        i0, i1 = int(st / 0.1), max(int(st / 0.1) + 1, int(en / 0.1))
        music_ratio = float(music[i0:i1].mean()) if i1 <= len(music) else 1.0
        sid = f"vov4_{rec['id']}_{k:03d}"
        w16 = v16[int(st * 16000): int(en * 16000)]
        f0_hz, gender = estimate_f0_and_gender(w16)
        sf.write(os.path.join(OUT, "wav16", sid + ".wav"), w16 / max(1e-4, np.abs(w16).max()) * 0.9, 16000, subtype="PCM_16")
        tts_male_ok = (music_ratio < 0.05) and (gender == "male")
        if music_ratio < 0.05:
            w22 = o22[int(st * 22050): int(en * 22050)]
            sf.write(os.path.join(OUT, "wav22", sid + ".wav"), w22 / max(1e-4, np.abs(w22).max()) * 0.85, 22050, subtype="PCM_16")
        fout.write(json.dumps({
            "id": sid, "article": rec["id"], "category": rec["category"], "date": rec["date"],
            "start": round(st, 3), "end": round(en, 3), "duration": round(d, 3),
            "text": text, "text_norm": romanize(text), "audio_phonetic": audio_decoded,
            "score": round(float(score), 4),
            "f0_hz": f0_hz, "gender": gender,
            "music_ratio": round(music_ratio, 3), "has_digit": bool(re.search(r"\d", text)),
            "tts_ok": music_ratio < 0.05, "tts_male_ok": tts_male_ok,
        }, ensure_ascii=False) + "\n")
        n += 1
    fout.flush()
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--only", help="chỉ xử lý id bài này")
    ap.add_argument("--min-score", type=float, default=0.80, help="ngưỡng điểm khớp DP trung bình/ký tự (0.8 -> 2.0)")
    ap.add_argument("--min-dur", type=float, default=1.5)
    ap.add_argument("--max-dur", type=float, default=20.0)
    ap.add_argument("--max-audio-min", type=float, default=40)
    ap.add_argument("--music-margin-db", type=float, default=20.0)
    args = ap.parse_args()

    os.makedirs(os.path.join(OUT, "wav16"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "wav22"), exist_ok=True)
    done_file = os.path.join(OUT, "done.txt")
    done = set(open(done_file).read().split()) if os.path.exists(done_file) else set()

    recs = {}
    for line in open(ARTICLES_FILE, encoding="utf-8"):
        r = json.loads(line)
        recs[r["id"]] = r
    todo = [r for r in recs.values()
            if r["audio"] and r["n_words"] >= 50 and r["category"] not in SKIP_CATEGORIES
            and r["id"] not in done and any(f.startswith(r["id"] + "_") for f in os.listdir(AUDIO_DIR))]
    if args.only:
        todo = [recs[args.only]]
    if args.limit:
        todo = todo[: args.limit]
    print(f"[*] {len(todo)} bài cần xử lý (device={DEV})")

    total = 0
    with open(os.path.join(OUT, "segments.jsonl"), "a", encoding="utf-8") as fout, open(done_file, "a") as fd:
        for i, r in enumerate(todo, 1):
            try:
                n = process_article(r, args, fout)
                total += n
                print(f"   [{i}/{len(todo)}] {r['id']}: {n} câu")
            except Exception:
                traceback.print_exc()
                continue
            fd.write(r["id"] + "\n")
            fd.flush()
    print(f"[✓] {total} câu mới")


if __name__ == "__main__":
    main()

