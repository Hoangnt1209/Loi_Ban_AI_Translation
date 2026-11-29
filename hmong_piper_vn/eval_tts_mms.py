"""MMS CER of synthesized test sentences vs real voice-1 clips (relative check, MMS does not know Hmong well).

For each tag, reads <wav-dir>/<tag>_<i>.wav (i = line number in eval_sentences.txt), greedy-decodes it with the
MMS forced-aligner CTC model (same model process.py uses) and compares with romanize(text). Also scores 20 random
real clips of the dataset as the reference: a checkpoint is good when its CER is close to the real clips' CER.

python eval_tts_mms.py --wav-dir out/eval e1999 e1999ls      # needs torch, transformers, soundfile, scipy
"""
import argparse
import os
import random
import re
import sys

import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "vov4_crawler"))
import process as P  # noqa: E402
from filter_tts_segments import cer  # noqa: E402
from hmong_text import romanize  # noqa: E402


def decode(path):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    lp, _ = P.emissions(P.resample(x, sr, 16000))
    _, vocab = P.get_aligner()
    inv = {i: t for t, i in vocab.items()}
    out, prev = [], -1
    for t in lp.argmax(1):
        t = int(t)
        if t != prev and t >= 4:
            out.append(inv[t])
        prev = t
    return "".join(out), len(x) / sr


def ref(t):
    return re.sub(r"[^a-z]", "", romanize(t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tags", nargs="+")
    ap.add_argument("--wav-dir", required=True)
    ap.add_argument("--sentences", default=os.path.join(HERE, "eval_sentences.txt"))
    ap.add_argument("--dataset", default=os.path.join(HERE, "dataset_voice1"))
    ap.add_argument("--real", type=int, default=20, help="number of real clips for the reference (0 = skip)")
    args = ap.parse_args()

    sents = open(args.sentences, encoding="utf-8").read().splitlines()
    for tag in args.tags:
        cs = []
        for i, s in enumerate(sents, 1):
            hyp, dur = decode(os.path.join(args.wav_dir, f"{tag}_{i}.wav"))
            cs.append(cer(ref(s), hyp))
            print(f"{tag} #{i} cer={cs[-1]:.2f} dur={dur:.1f}s syl/s={len(s.split()) / dur:.1f}")
        print(f"{tag} mean cer={np.mean(cs):.3f}")
    if args.real:
        meta = [l.rstrip("\n").split("|", 1) for l in open(os.path.join(args.dataset, "metadata.csv"), encoding="utf-8")]
        random.seed(1)
        cs, rates = [], []
        for f, t in random.sample(meta, min(args.real, len(meta))):
            hyp, dur = decode(os.path.join(args.dataset, "wav", f))
            cs.append(cer(ref(t), hyp))
            rates.append(len(t.split()) / dur)
        print(f"real voice1 ({len(cs)} clips) mean cer={np.mean(cs):.3f} median={np.median(cs):.3f} syl/s={np.mean(rates):.1f}")


if __name__ == "__main__":
    main()
