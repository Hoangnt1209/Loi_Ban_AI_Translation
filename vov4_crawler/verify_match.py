import json, sys
sys.argv = ["x"]
import process as P

rec = [json.loads(l) for l in open(P.ARTICLES_FILE, encoding="utf-8") if '"533159"' in l][0]
x, sr = P.load_audio(P.AUDIO_DIR + "/533159_0.mp3")
voc, _, srm = P.separate(x, sr)
v16 = P.resample(voc, srm, 16000)
lp, fd = P.emissions(v16)
_, vocab = P.get_aligner()
inv = {i: t for t, i in vocab.items()}

def decode(t0, t1):
    g = lp[int(t0 / fd): int(t1 / fd)].argmax(1)
    s, p = [], -1
    for t in g:
        if t != p and t != 0:
            c = inv[int(t)]
            s.append(" " if c in ("|", "<pad>", "</s>", "<unk>") else c)
        p = t
    return "".join(s)

print("=== FULL AUDIO PHONETIC DECODE BY 15s ===")
for t in range(0, 162, 15):
    print(f"{t:3d}-{t+15:3d}s: {decode(t, t+15)}")

print("\n=== RAW ALIGN OUTPUT ===")
sents = P.split_sentences(rec["paragraphs"])
for t, st, en, sc in P.align(lp, fd, sents):
    print(f"[{st:6.2f}-{en:6.2f}s] d={en-st:4.1f}s sc={sc:6.2f} | T: {P.romanize(t)[:50]:50s} | A: {decode(st, en)[:45]}")

