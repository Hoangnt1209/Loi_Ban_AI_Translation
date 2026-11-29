"""Xóa bài không có giọng đích (giọng 1) sau khi đã lọc, để tiết kiệm ổ đĩa.

Một bài bị xóa khi đã có trong tts_filter_report.jsonl (đã lọc) và có < --min-keep câu trong tts_keep_ids.txt.
Xóa: data/audio/<bài>_*.mp3 + wav16/wav22 của mọi câu trong bài + dòng của bài trong segments.jsonl.
Giữ id bài trong done.txt và ghi thêm vào data/pruned_articles.txt để không tải / cắt lại.

python prune_non_target.py              # chỉ liệt kê (dry run)
python prune_non_target.py --apply      # xóa thật
"""
import argparse
import collections
import glob
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PRUNED = os.path.join(HERE, "data", "pruned_articles.txt")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seg-dir", default=os.path.join(HERE, "data", "segments_daily"))
    ap.add_argument("--audio-dir", default=os.path.join(HERE, "data", "audio"))
    ap.add_argument("--min-keep", type=int, default=1, help="bài có ít hơn số câu giọng đích này thì xóa")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    sd = args.seg_dir

    keep = set(open(os.path.join(sd, "tts_keep_ids.txt"), encoding="utf-8").read().split())
    filtered = {json.loads(l)["article"] for l in open(os.path.join(sd, "tts_filter_report.jsonl"), encoding="utf-8") if l.strip()}
    rows = [json.loads(l) for l in open(os.path.join(sd, "segments.jsonl"), encoding="utf-8") if l.strip()]
    n_keep = collections.Counter(r["article"] for r in rows if r["id"] in keep)
    arts = {r["article"] for r in rows}
    prune = sorted(a for a in arts if a in filtered and n_keep[a] < args.min_keep)

    files = []
    for a in prune:
        files += glob.glob(os.path.join(args.audio_dir, f"{a}_*"))
    prune_set = set(prune)
    for r in rows:
        if r["article"] in prune_set:
            files += [p for p in (os.path.join(sd, "wav16", r["id"] + ".wav"), os.path.join(sd, "wav22", r["id"] + ".wav"))
                      if os.path.exists(p)]
    size = sum(os.path.getsize(f) for f in files)
    print(f"{len(arts)} bài, {len(filtered & arts)} đã lọc; xóa {len(prune)} bài không có giọng đích "
          f"({len(files)} file, {size / 2**30:.2f} GB)")
    if not args.apply:
        print("(dry run — thêm --apply để xóa)")
        return

    shutil.copyfile(os.path.join(sd, "segments.jsonl"), os.path.join(sd, "segments.jsonl.bak"))
    for f in files:
        os.remove(f)
    with open(os.path.join(sd, "segments.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            if r["article"] not in prune_set:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(PRUNED, "a", encoding="utf-8", newline="\n") as f:
        f.writelines(a + "\n" for a in prune)
    print(f"[✓] đã xóa; danh sách bài ở {PRUNED}")


if __name__ == "__main__":
    main()
