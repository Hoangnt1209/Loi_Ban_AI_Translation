"""Lọc bổ sung các câu VOV4 (data/segments/segments.jsonl) để train Piper TTS một giọng sạch.

Bước 1 - ĐO (resume được, chỉ đo câu còn thiếu chỉ số):
  - Audio wav22: SNR ước lượng, tỉ lệ đỉnh phẳng (clipping), khoảng lặng giữa câu / đầu / cuối
  - Tốc độ đọc (ký tự / giây)
  - [--spk-model] speaker embedding CAM++ / ERes2Net / WeSpeaker dạng ONNX (sherpa-onnx) trên wav16
    [--speaker]   hoặc ECAPA (SpeechBrain) nếu không có --spk-model     -> tts_spk_emb.npz
  - [--asr-dir]  nhận dạng lại bằng Zipformer tiếng Mông (sherpa-onnx), tính CER so với văn bản
  Kết quả lưu ở <seg-dir>/tts_metrics.jsonl

Bước 2 - CHỌN (luôn chạy lại, nhanh, dùng để chỉnh ngưỡng):
  - Luật gốc của build_training_datasets.py (giọng nam theo bài, nhạc nền, điểm căn, không chữ số)
  - Ngưỡng cho các chỉ số trên
  - Gom cụm người nói 2 tầng: trong từng bài (ít người nói) rồi nối các cụm giữa các bài.
    Cụm được đánh số theo tổng giờ giảm dần (cụm 0 = nhiều giờ nhất); giữ --spk-cluster (mặc định 0)
  Đầu ra:
    <seg-dir>/tts_filter_report.jsonl   mỗi câu ứng viên + chỉ số + lý do bị loại
    <seg-dir>/tts_keep_ids.txt          id được giữ -> build_training_datasets.py --tts-keep

Ví dụ:
  python filter_tts_segments.py                                  # chỉ đo audio + tốc độ
  python filter_tts_segments.py --spk-model models/3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx
         --asr-dir ../hmong_zipformer_vn/onnx_release            # (cùng 1 dòng lệnh)
  python filter_tts_segments.py --spk-model <...>.onnx --spk-cluster 2   # nghe thử xong, chọn cụm khác
  python filter_tts_segments.py --spk-model <...>.onnx --spk-threshold 0.4  # cụm lẫn 2 người -> giảm ngưỡng
  python filter_tts_segments.py --seg-dir data/segments_daily --any-gender --spk-model <campplus>.onnx
         --spk-ref data/voices/target_voice_vov4_535701_c0.npz --min-ref-sim 0.8   # lọc theo mẫu giọng đã chọn
  python build_training_datasets.py --tts-keep data/segments/tts_keep_ids.txt

Lưu ý: model ASR được train trên chính dữ liệu VOV4 nên CER sẽ thấp hơn thực tế;
ngưỡng CER chủ yếu bắt câu căn lệch / đọc khác văn bản, không đo chất lượng phát âm.
"""
import argparse
import json
import os
import re
import statistics
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SEG_DIR = os.path.join(HERE, "data", "segments")

FRAME_S, HOP_S = 0.02, 0.01
SILENCE_BELOW_PEAK_DB = 35.0  # khung thấp hơn mức nói 35 dB coi là lặng


def norm_text(text: str) -> str:
    """Giống clean_asr_text_vn trong build_training_datasets.py."""
    t = re.sub(r"[^\w\s]", " ", text.lower())
    return re.sub(r"\s+", " ", t).strip()


# --------------------------------------------------------------------------- luật gốc
def article_f0_stats(rows):
    f0s = {}
    for r in rows:
        if r.get("f0_hz", 0) > 0:
            f0s.setdefault(r["article"], []).append(r["f0_hz"])
    return (
        {a: statistics.median(v) for a, v in f0s.items()},
        {a: sorted(v)[int(len(v) * 0.75)] for a, v in f0s.items()},
    )


def digit_reject(r, args):
    """--verbalize-numbers: câu có chữ số được giữ nếu đổi hết số ra chữ, số không nằm ở từ đầu/cuối câu
    (aligner không có ký tự cho chữ số nên ranh giới câu dễ cắt mất số ở rìa) và chữ sau khi đổi khớp audio.
    Đạt thì thay r["text"] bằng bản đã đổi (chỉ trong bộ nhớ)."""
    from hmong_text import romanize, verbalize_numbers

    spoken = verbalize_numbers(r["text"])
    if re.search(r"\d", spoken):
        return "has_digit"
    words = r["text"].split()
    if re.search(r"\d", words[0]) or re.search(r"\d", words[-1]):
        return "digit_at_edge"
    ref = re.sub(r"[^a-z]", "", romanize(spoken))
    if cer(ref, r.get("audio_phonetic", "")) > args.max_digit_cer:
        return "digit_cer"
    r["text"] = spoken
    return None


def base_reject(r, med, p75, args):
    """Trả về lý do loại theo luật gốc, hoặc None nếu đạt."""
    if args.category and r.get("category") not in args.category:
        return "category"
    if r.get("has_digit"):
        why = digit_reject(r, args) if args.verbalize_numbers else "has_digit"
        if why:
            return why
    if len(norm_text(r["text"]).split()) < 3:
        return "too_few_words"
    if not (args.min_dur <= r.get("duration", 0) <= args.max_dur):
        return "duration"
    if r.get("music_ratio", 1.0) >= args.max_music:
        return "music"
    if r.get("score", 0) < args.min_score:
        return "align_score"
    if not args.any_gender:
        if not (med.get(r["article"], 999.0) <= 130.0 and p75.get(r["article"], 999.0) <= 135.0):
            return "not_male_article"
        if not (75.0 <= r.get("f0_hz", 0) <= 135.0):
            return "f0_range"
    return None


# --------------------------------------------------------------------------- đo audio
def longest_run(mask):
    best = cur = 0
    for v in mask:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def audio_metrics(path):
    x, sr = sf.read(path, dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    peak = float(np.abs(x).max()) if len(x) else 0.0
    if peak <= 0:
        return {"snr_db": 0.0, "clip_ratio": 1.0, "max_pause": 0.0, "lead_sil": 0.0, "trail_sil": 0.0}
    # process.py đã chuẩn hóa đỉnh -> đo tỉ lệ mẫu nằm sát đỉnh (đỉnh phẳng = bị cắt)
    clip_ratio = float(np.mean(np.abs(x) >= 0.995 * peak))

    flen, hop = int(FRAME_S * sr), int(HOP_S * sr)
    if len(x) < flen:
        x = np.pad(x, (0, flen - len(x)))
    n = 1 + (len(x) - flen) // hop
    frames = np.lib.stride_tricks.as_strided(x, (n, flen), (x.strides[0] * hop, x.strides[0]))
    db = 10 * np.log10(np.mean(frames ** 2, axis=1) + 1e-10)
    speech_db, noise_db = np.percentile(db, 95), np.percentile(db, 10)
    silent = db < speech_db - SILENCE_BELOW_PEAK_DB
    voiced = np.flatnonzero(~silent)
    if len(voiced) == 0:
        lead = trail = n
        inner = silent
    else:
        lead, trail = int(voiced[0]), int(n - 1 - voiced[-1])
        inner = silent[voiced[0]: voiced[-1] + 1]
    return {
        "snr_db": round(float(min(speech_db - noise_db, 80.0)), 2),
        "clip_ratio": round(clip_ratio, 5),
        "max_pause": round(longest_run(inner) * HOP_S, 3),
        "lead_sil": round(lead * HOP_S, 3),
        "trail_sil": round(trail * HOP_S, 3),
    }


def chars_per_sec(r):
    return round(len(re.sub(r"[\W_]", "", r["text"])) / max(r["duration"], 1e-3), 3)


# --------------------------------------------------------------------------- người nói
def read_mono16(path):
    x, sr = sf.read(path, dtype="float32", always_2d=False)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != 16000:
        raise ValueError(f"{path}: cần 16 kHz, nhận {sr}")
    return x


class SherpaSpeakerEmbedder:
    """Model speaker embedding ONNX mà sherpa-onnx hỗ trợ (CAM++, ERes2Net của 3D-Speaker; WeSpeaker; NeMo)."""

    def __init__(self, model, threads):
        try:
            import sherpa_onnx
        except ImportError:
            sys.exit("[!] --spk-model cần: pip install sherpa-onnx")
        if not os.path.exists(model):
            sys.exit(f"[!] Không thấy model speaker embedding: {model}")
        cfg = sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=model, num_threads=threads, debug=False, provider="cpu")
        self.ex = sherpa_onnx.SpeakerEmbeddingExtractor(cfg)

    def embed(self, x):
        s = self.ex.create_stream()
        s.accept_waveform(sample_rate=16000, waveform=x)
        s.input_finished()
        e = np.asarray(self.ex.compute(s), dtype=np.float32)
        return e / (np.linalg.norm(e) + 1e-9)

    def __call__(self, wav16_path):
        return self.embed(read_mono16(wav16_path))


class SpeakerEmbedder:
    def __init__(self, savedir):
        try:
            import torch  # noqa: F401
            from speechbrain.inference.speaker import EncoderClassifier
        except ImportError:
            try:
                from speechbrain.pretrained import EncoderClassifier  # speechbrain < 1.0
            except ImportError:
                sys.exit("[!] --speaker cần: pip install speechbrain torch torchaudio")
        self.model = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb", savedir=savedir
        )

    def embed(self, x):
        import torch
        with torch.no_grad():
            e = self.model.encode_batch(torch.from_numpy(x).unsqueeze(0)).squeeze().cpu().numpy()
        return e / (np.linalg.norm(e) + 1e-9)

    def __call__(self, wav16_path):
        return self.embed(read_mono16(wav16_path))


def half_similarity(embedder, wav16_path, min_half_s):
    """Độ giống giữa nửa đầu và nửa sau của câu; thấp = câu có đổi người nói. None nếu câu quá ngắn."""
    x = read_mono16(wav16_path)
    h = len(x) // 2
    if h < int(min_half_s * 16000):
        return None
    return round(float(embedder.embed(x[:h]) @ embedder.embed(x[h:])), 4)


def unit(v):
    return v / (np.linalg.norm(v) + 1e-9)


def cluster_speakers(articles, emb, threshold):
    """Gom cụm người nói 2 tầng bằng AHC (average linkage, khoảng cách cosine <= threshold):
    1. trong từng bài -> mỗi bài thường chỉ 1-3 người nói, gom rất chắc;
    2. tâm các cụm của mọi bài -> nối cùng một người qua nhiều bài / nhiều năm.
    Trả về nhãn toàn cục cho từng câu (số nguyên, chưa sắp xếp)."""
    from scipy.cluster.hierarchy import fcluster, linkage

    def ahc(x):
        if len(x) == 1:
            return np.zeros(1, dtype=int)
        return fcluster(linkage(x, method="average", metric="cosine"), t=threshold, criterion="distance") - 1

    by_art = {}
    for i, a in enumerate(articles):
        by_art.setdefault(a, []).append(i)
    local_of = np.empty(len(emb), dtype=int)
    cents = []
    for idx in by_art.values():
        idx = np.asarray(idx)
        lab = ahc(emb[idx])
        for c in np.unique(lab):
            members = idx[lab == c]
            cents.append(unit(emb[members].sum(axis=0)))
            local_of[members] = len(cents) - 1
    return ahc(np.stack(cents))[local_of]


# --------------------------------------------------------------------------- ASR
class HmongAsr:
    def __init__(self, model_dir, threads):
        try:
            import sherpa_onnx
        except ImportError:
            sys.exit("[!] --asr-dir cần: pip install sherpa-onnx")

        def pick(name):
            for f in (f"{name}.int8.onnx", f"{name}.onnx"):
                p = os.path.join(model_dir, f)
                if os.path.exists(p):
                    return p
            sys.exit(f"[!] Không thấy {name}(.int8).onnx trong {model_dir}")

        self.rec = sherpa_onnx.OnlineRecognizer.from_transducer(
            tokens=os.path.join(model_dir, "tokens.txt"),
            encoder=pick("encoder"), decoder=pick("decoder"), joiner=pick("joiner"),
            num_threads=threads, sample_rate=16000, feature_dim=80,
            decoding_method="greedy_search",
        )

    def __call__(self, wav16_path):
        x, sr = sf.read(wav16_path, dtype="float32", always_2d=False)
        if x.ndim > 1:
            x = x.mean(axis=1)
        s = self.rec.create_stream()
        s.accept_waveform(sr, x)
        s.accept_waveform(sr, np.zeros(int(0.66 * sr), dtype=np.float32))  # đẩy hết frame cuối
        s.input_finished()
        while self.rec.is_ready(s):
            self.rec.decode_stream(s)
        r = self.rec.get_result(s)
        return (r.text if hasattr(r, "text") else str(r)).strip()


def cer(ref, hyp):
    ref, hyp = ref.replace(" ", ""), hyp.replace(" ", "")
    if not ref:
        return 0.0 if not hyp else 1.0
    prev = list(range(len(hyp) + 1))
    for i, rc in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, hc in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (rc != hc))
        prev = cur
    return prev[-1] / len(ref)


# --------------------------------------------------------------------------- main
def load_jsonl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def write_jsonl(path, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def measure(cands, seg_dir, args):
    metrics_path = os.path.join(seg_dir, "tts_metrics.jsonl")
    emb_path = os.path.join(seg_dir, "tts_spk_emb.npz")
    metrics = {m["id"]: m for m in load_jsonl(metrics_path)}

    embedder, spk_name = None, None
    if args.spk_model:
        embedder, spk_name = SherpaSpeakerEmbedder(args.spk_model, args.threads), os.path.basename(args.spk_model)
    elif args.speaker:
        embedder, spk_name = SpeakerEmbedder(os.path.join(seg_dir, ".ecapa")), "speechbrain-ecapa-voxceleb"
    embs = {}
    if spk_name and os.path.exists(emb_path):
        z = np.load(emb_path)
        old = str(z["model"]) if "model" in z.files else "speechbrain-ecapa-voxceleb"
        if old == spk_name:
            embs = dict(zip(z["ids"].tolist(), z["emb"]))
        else:
            print(f"[*] Embedding cũ của model '{old}' -> tính lại bằng '{spk_name}'")
    asr = HmongAsr(args.asr_dir, args.threads) if args.asr_dir else None

    def save():
        write_jsonl(metrics_path, list(metrics.values()))
        if embs:
            ids = list(embs)
            np.savez(emb_path, ids=np.array(ids), emb=np.stack([embs[i] for i in ids]), model=np.array(spk_name))

    todo = [
        r for r in cands
        if r["id"] not in metrics
        or (asr and "cer" not in metrics[r["id"]])
        or (embedder and (r["id"] not in embs or metrics[r["id"]].get("half_model") != spk_name))
    ]
    print(f"[*] Cần đo {len(todo)}/{len(cands)} câu "
          f"(speaker={'bật' if embedder else 'tắt'}, asr={'bật' if asr else 'tắt'})")
    for i, r in enumerate(todo, 1):
        sid = r["id"]
        wav22 = os.path.join(seg_dir, "wav22", f"{sid}.wav")
        wav16 = os.path.join(seg_dir, "wav16", f"{sid}.wav")
        m = metrics.get(sid, {"id": sid})
        try:
            if "snr_db" not in m:
                m.update(audio_metrics(wav22))
                m["chars_per_sec"] = chars_per_sec(r)
            if asr and "cer" not in m:
                m["asr_text"] = norm_text(asr(wav16))
                m["cer"] = round(cer(norm_text(r["text"]), m["asr_text"]), 4)
            if embedder and sid not in embs:
                embs[sid] = embedder(wav16)
            if embedder and m.get("half_model") != spk_name:
                m["half_sim"] = half_similarity(embedder, wav16, args.min_half_s)
                m["half_model"] = spk_name
        except Exception as e:  # file hỏng / thiếu: ghi lỗi, không dừng cả lượt
            m["error"] = str(e)[:200]
        metrics[sid] = m
        if i % 500 == 0:
            save()
            print(f"   {i}/{len(todo)}")
    save()
    return metrics, embs


def robust_z(values):
    v = np.asarray(values, dtype=float)
    med = np.median(v)
    mad = np.median(np.abs(v - med)) * 1.4826 + 1e-9
    return (v - med) / mad


def select(cands, metrics, embs, args):
    report = []
    for r in cands:
        m = metrics.get(r["id"], {})
        row = {"id": r["id"], "article": r.get("article"), "duration": r["duration"], "text": r["text"],
               **{k: v for k, v in m.items() if k != "id"}}
        reasons = []
        if "error" in m or "snr_db" not in m:
            reasons.append("audio_error")
        else:
            if m["snr_db"] < args.min_snr:
                reasons.append("low_snr")
            if m["clip_ratio"] > args.max_clip:
                reasons.append("clipping")
            if m["max_pause"] > args.max_pause:
                reasons.append("long_pause")
            if max(m["lead_sil"], m["trail_sil"]) > args.max_edge_sil:
                reasons.append("edge_silence")
            if args.asr_dir and m.get("cer", 1.0) > args.max_cer:
                reasons.append("asr_cer")
            if (args.speaker or args.spk_model) and m.get("half_sim") is not None \
                    and m["half_sim"] < args.min_half_sim:
                reasons.append("speaker_change")
        row["reasons"] = reasons
        report.append(row)

    # Tốc độ đọc bất thường (so với các câu còn lại)
    ok = [x for x in report if not x["reasons"]]
    if len(ok) >= 10:
        for x, z in zip(ok, robust_z([x["chars_per_sec"] for x in ok])):
            x["rate_z"] = round(float(z), 2)
            if abs(z) > args.max_rate_z:
                x["reasons"].append("speech_rate")

    # Gom cụm người nói
    if args.speaker or args.spk_model:
        ok = [x for x in report if not x["reasons"] and x["id"] in embs]
        for x in report:
            if not x["reasons"] and x["id"] not in embs:
                x["reasons"].append("no_embedding")
        if ok and args.spk_ref:
            z = np.load(args.spk_ref)
            ref_model = str(z["model"]) if "model" in z.files else "?"
            if args.spk_model and ref_model != os.path.basename(args.spk_model):
                print(f"[!] Mẫu giọng tạo bằng '{ref_model}', đang dùng '{os.path.basename(args.spk_model)}' -> sim không so được")
            sims = np.stack([embs[x["id"]] for x in ok]) @ z["centroid"]
            for x, s in zip(ok, sims):
                x["ref_sim"] = round(float(s), 4)
                if s < args.min_ref_sim:
                    x["reasons"].append("other_speaker")
            print(f"\n[*] So với mẫu giọng {os.path.basename(args.spk_ref)}: "
                  f"{int((sims >= args.min_ref_sim).sum())}/{len(ok)} câu >= {args.min_ref_sim}")
        elif ok:
            E = np.stack([embs[x["id"]] for x in ok])
            raw = cluster_speakers([x["article"] for x in ok], E, args.spk_threshold)
            hours = {}
            for x, l in zip(ok, raw):
                hours[l] = hours.get(l, 0.0) + x["duration"] / 3600
            remap = {old: new for new, old in enumerate(sorted(hours, key=hours.get, reverse=True))}
            labels = np.array([remap[l] for l in raw])
            hours = {remap[k]: v for k, v in hours.items()}
            if not 0 <= args.spk_cluster < len(remap):
                sys.exit(f"[!] --spk-cluster {args.spk_cluster} không tồn tại (có {len(remap)} cụm)")

            print(f"\n[*] {len(remap)} cụm người nói (ngưỡng {args.spk_threshold}); nghe thử id ví dụ để chọn --spk-cluster:")
            print("   cụm |   câu |   giờ | số bài | sim TB | ví dụ")
            for c in range(min(args.show_clusters, len(remap))):
                mask = labels == c
                members = [x for x, m in zip(ok, mask) if m]
                sim = float(np.mean(E[mask] @ unit(E[mask].sum(axis=0))))
                step = max(1, len(members) // 3)
                ex = ", ".join(x["id"] for x in members[::step][:3])
                n_art = len({x["article"] for x in members})
                print(f"   {c:3d} | {len(members):5d} | {hours[c]:5.2f} | {n_art:6d} | {sim:6.3f} | {ex}")
            print(f"   => giữ cụm {args.spk_cluster}")

            sims = E @ unit(E[labels == args.spk_cluster].sum(axis=0))
            for x, l, s in zip(ok, labels, sims):
                x["spk_cluster"], x["spk_sim"] = int(l), round(float(s), 4)
                if l != args.spk_cluster:
                    x["reasons"].append("other_speaker")
                elif s < args.min_spk_sim:
                    x["reasons"].append("low_spk_sim")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seg-dir", default=DEFAULT_SEG_DIR, help="thư mục chứa segments.jsonl, wav16/, wav22/")
    ap.add_argument("--category", action="append", help="chỉ lấy chuyên mục này (lặp lại được)")
    ap.add_argument("--any-gender", action="store_true", help="bỏ luật giọng nam theo F0")
    # luật gốc
    ap.add_argument("--min-dur", type=float, default=1.5)
    ap.add_argument("--max-dur", type=float, default=15.0)
    ap.add_argument("--max-music", type=float, default=0.05)
    ap.add_argument("--min-score", type=float, default=0.85)
    ap.add_argument("--verbalize-numbers", action="store_true",
                    help="giữ câu có chữ số sau khi đổi số ra chữ Mông (hmong_text.verbalize_numbers)")
    ap.add_argument("--max-digit-cer", type=float, default=0.45,
                    help="CER tối đa giữa chữ đã đổi số (romanize) và audio_phonetic; câu không số giọng 1: p90 = 0.43")
    # ngưỡng mới
    ap.add_argument("--min-snr", type=float, default=25.0, help="dB")
    ap.add_argument("--max-clip", type=float, default=0.001, help="tỉ lệ mẫu sát đỉnh")
    ap.add_argument("--max-pause", type=float, default=1.0, help="giây lặng dài nhất giữa câu")
    ap.add_argument("--max-edge-sil", type=float, default=0.8, help="giây lặng ở đầu/cuối")
    ap.add_argument("--max-rate-z", type=float, default=3.0, help="độ lệch tốc độ đọc (robust z)")
    # tùy chọn nặng
    ap.add_argument("--spk-model", help="model speaker embedding ONNX cho sherpa-onnx (khuyên dùng CAM++)")
    ap.add_argument("--speaker", action="store_true", help="dùng ECAPA (SpeechBrain) nếu không có --spk-model")
    ap.add_argument("--spk-threshold", type=float, default=0.5,
                    help="khoảng cách cosine tối đa để gộp cùng người; cụm lẫn người -> giảm, 1 người bị tách nhiều cụm -> tăng")
    ap.add_argument("--spk-cluster", type=int, default=0, help="cụm muốn giữ (0 = cụm nhiều giờ nhất)")
    ap.add_argument("--min-spk-sim", type=float, default=0.5, help="độ giống tối thiểu với tâm cụm được giữ")
    ap.add_argument("--show-clusters", type=int, default=10, help="số cụm in ra bảng")
    ap.add_argument("--spk-ref", help="mẫu giọng đích .npz (centroid); có thì lọc theo mẫu thay vì gom cụm")
    ap.add_argument("--min-ref-sim", type=float, default=0.8, help="độ giống tối thiểu với mẫu giọng đích")
    ap.add_argument("--min-half-sim", type=float, default=0.45,
                    help="độ giống tối thiểu giữa 2 nửa câu; thấp hơn = có đổi người nói trong câu")
    ap.add_argument("--min-half-s", type=float, default=1.5, help="mỗi nửa phải dài ít nhất (giây) mới kiểm tra")
    ap.add_argument("--asr-dir", help="thư mục Zipformer ONNX (encoder/decoder/joiner + tokens.txt)")
    ap.add_argument("--max-cer", type=float, default=0.15)
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args()

    seg_dir = os.path.abspath(args.seg_dir)
    rows = load_jsonl(os.path.join(seg_dir, "segments.jsonl"))
    if not rows:
        sys.exit(f"[!] Không có {os.path.join(seg_dir, 'segments.jsonl')}")
    med, p75 = article_f0_stats(rows)

    cands, base_counts = [], {}
    for r in rows:
        why = base_reject(r, med, p75, args)
        if why is None and not os.path.exists(os.path.join(seg_dir, "wav22", f"{r['id']}.wav")):
            why = "no_wav22"
        if why:
            base_counts[why] = base_counts.get(why, 0) + 1
        else:
            cands.append(r)
    print(f"[*] {len(rows)} câu, {len(cands)} qua luật gốc ({sum(r['duration'] for r in cands) / 3600:.2f} giờ)")
    for k, v in sorted(base_counts.items(), key=lambda kv: -kv[1]):
        print(f"   - loại {k:18s}: {v}")

    metrics, embs = measure(cands, seg_dir, args)
    report = select(cands, metrics, embs, args)

    write_jsonl(os.path.join(seg_dir, "tts_filter_report.jsonl"), report)
    kept = [x for x in report if not x["reasons"]]
    with open(os.path.join(seg_dir, "tts_keep_ids.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(x["id"] for x in kept) + ("\n" if kept else ""))

    counts = {}
    for x in report:
        for why in x["reasons"]:
            counts[why] = counts.get(why, 0) + 1
    print("\n[*] Lọc bổ sung (một câu có thể bị nhiều lý do):")
    for k, v in sorted(counts.items(), key=lambda kv: -kv[1]):
        print(f"   - {k:18s}: {v}")
    print(f"\n[✓] Giữ {len(kept)}/{len(cands)} câu, {sum(x['duration'] for x in kept) / 3600:.2f} giờ")
    print(f"    -> {os.path.join(seg_dir, 'tts_keep_ids.txt')}")
    print(f"    -> {os.path.join(seg_dir, 'tts_filter_report.jsonl')}")


if __name__ == "__main__":
    main()
