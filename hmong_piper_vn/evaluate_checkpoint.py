"""Kiểm tra chất lượng checkpoint Piper TTS trong quá trình fine-tune:
1. Đọc metrics.csv từ lightning_logs để kiểm tra loss_gen_all, loss_disc_all, val_loss.
2. Xuất checkpoint mới nhất ra ONNX (cập nhật luôn hmong_male_vn.onnx).
3. Sinh câu tiếng Mông Việt Nam cho cả 2 giọng Nam (Speaker 0 = Pakorn, Speaker 1 = VOV4),
   đo thời lượng, RMS, Peak, tần số cơ bản F0 (Hz) và tạo trang preview_tts.html để nghe thử.
"""
import glob
import json
import os
import shutil
import subprocess
import numpy as np
import soundfile as sf

WORK_DIR = os.path.expanduser("~/piper_hmong_vn_work")
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(WORK_DIR, "config.json")
SAMPLE_DIR = os.path.join(HERE, "eval_samples")
RELEASE_ONNX = os.path.join(HERE, "hmong_male_vn.onnx")
RELEASE_JSON = os.path.join(HERE, "hmong_male_vn.onnx.json")
PREVIEW_HTML = os.path.join(HERE, "preview_tts.html")

TEST_SENTENCES = [
    ("cau_1", "Nôngx mênhx zuôr tsuv pâuz hnuz nhôngl haz trâu saz uô nênhx."),
    ("cau_2", "Đảng haz Nhà nước tưz muôx ntâu chính sách paz pêz mênhx cxưx H'Môngz."),
    ("cau_3", "Pêz tênhv Lai Châu muôx ntâu têz chơưsênhz mênhx cxưx nhoz uô kê."),
]


def estimate_f0(wav: np.ndarray, sr: int) -> float:
    frame_len = int(0.04 * sr)
    hop = int(0.02 * sr)
    min_lag = int(sr / 320)
    max_lag = int(sr / 75)
    f0s = []
    for start in range(0, len(wav) - frame_len, hop):
        frame = wav[start : start + frame_len]
        if np.sqrt(np.mean(frame**2)) < 0.025:
            continue
        frame = frame - np.mean(frame)
        corr = np.correlate(frame, frame, mode="full")[frame_len - 1 :]
        if corr[0] <= 1e-6:
            continue
        corr = corr / corr[0]
        search = corr[min_lag : min(max_lag, len(corr))]
        if len(search) == 0:
            continue
        best_idx = int(np.argmax(search))
        if search[best_idx] > 0.35:
            f0s.append(sr / float(min_lag + best_idx))
    return round(float(np.median(f0s)), 1) if f0s else 0.0


def check_metrics():
    csv_files = sorted(
        glob.glob(os.path.join(WORK_DIR, "lightning_logs", "version_*", "metrics.csv")),
        key=os.path.getmtime,
    )
    if not csv_files:
        print("[!] Chưa tìm thấy file metrics.csv nào.")
        return ""
    latest_csv = csv_files[-1]
    print(f"[*] File log mới nhất: {latest_csv}")
    with open(latest_csv, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    for line in lines[:1] + lines[-10:]:
        print("   ", line)
    return lines[-1] if len(lines) > 1 else ""


def evaluate_latest_ckpt(last_metric_line: str):
    ckpts = sorted(
        glob.glob(os.path.join(WORK_DIR, "lightning_logs", "version_*", "checkpoints", "*.ckpt")),
        key=os.path.getmtime,
    )
    if not ckpts:
        print("[!] Chưa có checkpoint mới nào được lưu.")
        return
    latest_ckpt = ckpts[-1]
    ckpt_name = os.path.basename(latest_ckpt)
    print(f"[*] Đánh giá checkpoint mới nhất: {latest_ckpt}")

    os.makedirs(SAMPLE_DIR, exist_ok=True)
    tmp_onnx = os.path.join(SAMPLE_DIR, "eval_model.onnx")

    subprocess.run(
        [
            "python3",
            "-m",
            "piper_train.export_onnx",
            latest_ckpt,
            tmp_onnx,
        ],
        check=True,
    )
    shutil.copyfile(tmp_onnx, RELEASE_ONNX)
    shutil.copyfile(CONFIG_PATH, RELEASE_JSON)

    import unicodedata
    import onnxruntime as ort

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    id_map = cfg["phoneme_id_map"]
    sr = cfg["audio"]["sample_rate"]

    sess = ort.InferenceSession(tmp_onnx, providers=["CPUExecutionProvider"])
    cards = []

    for spk_id, spk_name, spk_label in [
        (0, "spk0_pakorn_male", "Speaker 0 — Giọng Nam Pakorn (Chữ Mông Việt Nam)"),
        (1, "spk1_vov4_male", "Speaker 1 — Giọng Nam Phát Thanh Viên VOV4 (Chữ Mông Việt Nam)"),
    ]:
        for sent_id, text in TEST_SENTENCES:
            phonemes = list(unicodedata.normalize("NFC", text.lower()))
            ids = [id_map["^"][0], id_map["_"][0]]
            missing = []
            for p in phonemes:
                if p in id_map:
                    ids.extend(id_map[p])
                    ids.extend(id_map["_"])
                else:
                    missing.append(repr(p))
            ids.extend(id_map["$"])

            text_arr = np.expand_dims(np.array(ids, dtype=np.int64), 0)
            text_lengths = np.array([text_arr.shape[1]], dtype=np.int64)
            scales = np.array([0.667, 1.0, 0.8], dtype=np.float32)
            sid = np.array([spk_id], dtype=np.int64)

            audio = sess.run(
                None,
                {
                    "input": text_arr,
                    "input_lengths": text_lengths,
                    "scales": scales,
                    "sid": sid,
                },
            )[0].squeeze()

            dur = len(audio) / sr
            rms = float(np.sqrt(np.mean(audio**2)))
            peak = float(np.max(np.abs(audio)))
            f0 = estimate_f0(audio, sr)
            wav_name = f"{spk_name}_{sent_id}.wav"
            out_wav = os.path.join(SAMPLE_DIR, wav_name)
            sf.write(out_wav, audio, sr)
            print(
                f"   [✓] {spk_name} | {sent_id}: dur={dur:.2f}s, rms={rms:.4f}, "
                f"peak={peak:.4f}, F0={f0:.1f}Hz -> {out_wav}"
            )
            cards.append(
                f"""
                <div class="card">
                    <div class="spk">{spk_label}</div>
                    <div class="txt">{text}</div>
                    <audio controls src="eval_samples/{wav_name}"></audio>
                    <div class="meta">Thời lượng: <b>{dur:.2f}s</b> | Biên độ đỉnh (Peak): <b>{peak:.2f}</b> | RMS: <b>{rms:.3f}</b> | Tần số giọng F0: <b>{f0:.1f} Hz (Nam)</b></div>
                </div>
                """
            )

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Nghe thử Piper TTS Tiếng Mông Việt Nam (2 Giọng Nam)</title>
<style>
body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; max-width: 900px; margin: 24px auto; padding: 0 16px; }}
h1 {{ color: #38bdf8; font-size: 1.5rem; }}
.sub {{ color: #94a3b8; margin-bottom: 20px; font-size: 0.95rem; }}
.card {{ background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 16px; margin-bottom: 14px; }}
.spk {{ color: #fbbf24; font-weight: 600; margin-bottom: 6px; }}
.txt {{ font-size: 1.1rem; margin-bottom: 10px; color: #e2e8f0; }}
audio {{ width: 100%; margin-bottom: 8px; }}
.meta {{ font-size: 0.85rem; color: #94a3b8; }}
</style>
</head>
<body>
<h1>🔊 Kiểm thử Piper TTS Tiếng Mông Việt Nam (2 Giọng Nam)</h1>
<div class="sub">Checkpoint: <b>{ckpt_name}</b> | Log cuối: <code>{last_metric_line}</code></div>
{''.join(cards)}
</body>
</html>"""
    with open(PREVIEW_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"[✓] Đã cập nhật trang nghe thử: {PREVIEW_HTML}")


if __name__ == "__main__":
    last_line = check_metrics()
    evaluate_latest_ckpt(last_line)
