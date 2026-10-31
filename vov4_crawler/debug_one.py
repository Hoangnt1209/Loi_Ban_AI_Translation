import json, sys, numpy as np
sys.argv = ["x"]
import process as P
rec = [json.loads(l) for l in open(P.ARTICLES_FILE, encoding="utf-8") if '"533159"' in l][0]
x, sr = P.load_audio(P.AUDIO_DIR + "/533159_0.mp3")
print("audio", x.shape, sr)
voc, acc, srm = P.separate(x, sr)
v, a = P.frame_db(voc, srm), P.frame_db(acc, srm)
print("vocals dB pct", np.percentile(v, [10, 50, 90]).round(1), "accomp dB pct", np.percentile(a, [10, 50, 90]).round(1))
music = (a > -50) & (a > v - 20)
print("music frames ratio", music.mean().round(3))
# in timeline: music per 5s
print("".join("M" if music[i:i + 50].mean() > 0.5 else ("." if v[i:i+50].mean() > -45 else "_") for i in range(0, len(music), 50)))
v16 = P.resample(voc, srm, 16000)
lp, fd = P.emissions(v16)
model, vocab = P.get_aligner()
print("vocab", vocab)
print("lp", lp.shape, "frame dur", fd)
inv = {i: t for t, i in vocab.items()}
g = lp.argmax(1)
s, prev = [], -1
for t in g:
    if t != prev:
        s.append(inv[int(t)])
    prev = t
print("greedy:", "".join(s)[:600])
sents = P.split_sentences(rec["paragraphs"])
print(len(sents), "sents")
al = P.align(lp, fd, sents)
for t, st, en, sc in al:
    print(f"{st:7.2f} {en:7.2f} {sc:7.3f} | {t[:70]}")

