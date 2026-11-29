"""Kaggle job: tải bản tin VOV4 -> cắt câu (process.py) -> lọc giọng 1 (filter_tts_segments.py) -> chỉ giữ câu giọng 1.

Chạy trên Kaggle (GPU + Internet). Đầu vào là dataset riêng tư (code + articles_job.jsonl + mẫu giọng + CAM++).
Đầu ra /kaggle/working/out/:
  segments.jsonl   các câu giọng 1 (đã qua lọc)       wav16/, wav22/  audio các câu đó
  processed.txt    id bài đã cắt xong                  pruned.txt      id bài không có câu giọng 1 (đã xóa)
  summary.json     số bài, số câu, số giờ, thời gian
mp3 bị xóa ngay sau khi cắt; câu không phải giọng 1 bị xóa khi kết thúc.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote

T0 = time.time()
MAX_HOURS = float(os.environ.get("MAX_HOURS", "10.0"))  # Kaggle dừng phiên ở 12 giờ
LIMIT = int(os.environ.get("LIMIT", "0"))  # >0: chỉ chạy N bài (thử)
BATCH = 10
CAT = "tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay"

IN = next(d for d in glob.glob("/kaggle/input/**/", recursive=True) if os.path.exists(os.path.join(d, "process.py")))
W = "/tmp/vc"
OUT = "/kaggle/working/out"
SEG = os.path.join(W, "data", "segments_daily")


def log(*a):
    print(f"[{(time.time() - T0) / 3600:5.2f}h]", *a, flush=True)


def sh(cmd):
    log("$", cmd)
    return subprocess.run(cmd, shell=True, check=True)


def setup(w):
    os.makedirs(os.path.join(w, "data", "audio"), exist_ok=True)
    os.makedirs(os.path.join(w, "data", "voices"), exist_ok=True)
    for f in ("process.py", "filter_tts_segments.py", "hmong_text.py"):
        shutil.copy(os.path.join(IN, f), w)
    shutil.copy(os.path.join(IN, "articles_job.jsonl"), os.path.join(w, "data", "articles.jsonl"))
    shutil.copy(os.path.join(IN, "target_voice.npz"), os.path.join(w, "data", "voices", "target_voice.npz"))


def download(rec, w):
    import requests
    ok = True
    for j, u in enumerate(rec["audio"]):
        ext = os.path.splitext(unquote(u))[1].lower() or ".mp3"
        out = os.path.join(w, "data", "audio", f"{rec['id']}_{j}{ext}")
        for attempt in range(5):
            try:
                with requests.get(u, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    with open(out + ".part", "wb") as f:
                        for ch in r.iter_content(262144):
                            f.write(ch)
                os.replace(out + ".part", out)
                break
            except Exception as e:
                log("download retry", rec["id"], e)
                time.sleep(5 * (attempt + 1))
        else:
            ok = False
    return ok


def worker(k, recs):
    w = f"/tmp/vc{k}"
    setup(w)
    env = f"CUDA_VISIBLE_DEVICES={k}"
    for i in range(0, len(recs), BATCH):
        if (time.time() - T0) / 3600 > MAX_HOURS:
            log(f"gpu{k}: hết giờ, dừng tải thêm")
            break
        chunk = recs[i:i + BATCH]
        t = time.time()
        with ThreadPoolExecutor(3) as ex:
            oks = list(ex.map(lambda r: download(r, w), chunk))
        log(f"gpu{k}: tải {sum(oks)}/{len(chunk)} bài trong {time.time() - t:.0f}s")
        sh(f"cd {w} && {env} {sys.executable} process.py --out-dir data/segments_daily --category {CAT} 2>&1 "
           "| grep -v -i warning | grep -E 'Traceback|Error' || true")
        for f in glob.glob(os.path.join(w, "data", "audio", "*")):
            os.remove(f)
        log(f"gpu{k}: xong {min(i + BATCH, len(recs))}/{len(recs)} bài")


def main():
    os.makedirs(OUT, exist_ok=True)
    sh(f"{sys.executable} -m pip install -q demucs sherpa-onnx soundfile")
    gpus = subprocess.run("nvidia-smi -L", shell=True, capture_output=True, text=True).stdout.split()
    ngpu = max(1, gpus.count("GPU"))
    recs = [json.loads(l) for l in open(os.path.join(IN, "articles_job.jsonl"), encoding="utf-8") if l.strip()]
    if LIMIT:
        recs = recs[:LIMIT]
    log(f"{len(recs)} bài, {ngpu} GPU")
    def safe_worker(k):
        try:
            worker(k, recs[k::ngpu])
        except Exception as e:  # một GPU lỗi vẫn giữ kết quả GPU kia
            log(f"gpu{k}: LỖI {e!r}")

    with ThreadPoolExecutor(ngpu) as ex:
        list(ex.map(safe_worker, range(ngpu)))

    # gộp kết quả các GPU vào /tmp/vc/data/segments_daily rồi lọc một lần
    setup(W)
    for d in ("wav16", "wav22"):
        os.makedirs(os.path.join(SEG, d), exist_ok=True)
    with open(os.path.join(SEG, "segments.jsonl"), "w", encoding="utf-8") as fs, open(os.path.join(SEG, "done.txt"), "w") as fd:
        for k in range(ngpu):
            s = f"/tmp/vc{k}/data/segments_daily"
            if not os.path.exists(os.path.join(s, "segments.jsonl")):
                continue
            fs.write(open(os.path.join(s, "segments.jsonl"), encoding="utf-8").read())
            fd.write(open(os.path.join(s, "done.txt")).read())
            for d in ("wav16", "wav22"):
                for f in glob.glob(os.path.join(s, d, "*.wav")):
                    shutil.move(f, os.path.join(SEG, d))

    sh(f"cd {W} && {sys.executable} filter_tts_segments.py --seg-dir data/segments_daily --any-gender "
       f"--spk-model {os.path.join(IN, '3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx')} --spk-ref data/voices/target_voice.npz "
       "--min-ref-sim 0.8 --max-dur 20 --verbalize-numbers 2>&1 | tail -40")

    keep = set(open(os.path.join(SEG, "tts_keep_ids.txt"), encoding="utf-8").read().split())
    rows = [json.loads(l) for l in open(os.path.join(SEG, "segments.jsonl"), encoding="utf-8") if l.strip()]
    done = open(os.path.join(SEG, "done.txt")).read().split()
    kept_arts = {r["article"] for r in rows if r["id"] in keep}
    for d in ("wav16", "wav22"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    dur = 0.0
    with open(os.path.join(OUT, "segments.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            if r["id"] in keep:
                for d in ("wav16", "wav22"):
                    shutil.copy(os.path.join(SEG, d, r["id"] + ".wav"), os.path.join(OUT, d))
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
                dur += r["duration"]
    open(os.path.join(OUT, "processed.txt"), "w").write("\n".join(done) + "\n")
    open(os.path.join(OUT, "pruned.txt"), "w").write("\n".join(a for a in done if a not in kept_arts) + "\n")
    summary = {"episodes_processed": len(done), "episodes_with_voice1": len(kept_arts),
               "segments_all": len(rows), "segments_voice1": len(keep), "hours_voice1": round(dur / 3600, 3),
               "elapsed_h": round((time.time() - T0) / 3600, 2)}
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    log(summary)


if __name__ == "__main__":
    main()
