"""Replay the selected INT8 joiner on existing read speech and synthetic service regression audio."""
import io
import json
from math import gcd
from pathlib import Path

import soundfile as sf
from rapidfuzz.distance import Levenshtein
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, fixtures, spoken_text, vietnamese_files, zipformer
from benchmark_vietnamese_models import read_vivos
from vi_joiner_data import CACHE, HERE


def main():
    e,d,j,t = vietnamese_files()
    models = {"installed":zipformer(e,d,j,t),"epoch1":zipformer(e,d,CACHE/"joiner-bias-epoch1.onnx",t)}
    items = [(group,i,ref,wav) for lang,group,i,wav,ref,_ in fixtures() if lang=="vi"]
    for r in json.loads((ROOT/"vov4_crawler/data/asr_vietnamese_reference/fixture_confirmation_48.json").read_bytes()):
        items.append(("FLEURS",r["id"],r["reference"],ROOT/r["wav"]))
    vivos,audit = read_vivos(limit=None)
    items.extend(("VIVOS",r["id"],r["reference"],io.BytesIO(r["audio"])) for r in vivos)
    scenes = json.loads((HERE/"piper_scenes.json").read_bytes())["rows"]["vi"]
    from piper import PiperVoice
    import numpy as np
    voice_path = next(iter(CACHE.glob("vi_VN-*.onnx")),None)
    if voice_path:
        voice=PiperVoice.load(voice_path)
        for r in scenes:
            stream=io.BytesIO()
            samples=np.concatenate([chunk.audio_float_array for chunk in voice.synthesize(r["transcript"])])
            sf.write(stream,samples,voice.config.sample_rate,format="WAV",subtype="FLOAT")
            stream.seek(0)
            items.append(("Piper regenerated",r["id"],r["transcript"],stream))
    rows = []
    for group,i,ref,wav in items:
        samples,sr=sf.read(wav,dtype="float32",always_2d=True)
        samples=samples.mean(axis=1)
        if sr!=16000:
            g=gcd(sr,16000)
            samples=resample_poly(samples,16000//g,sr//g)
        rows.append(dict(group=group,id=i,reference=spoken_text(ref),
                         **{k:spoken_text(f(samples)) for k,f in models.items()}))
    scores={}
    for group in sorted({r["group"] for r in rows}):
        batch=[r for r in rows if r["group"]==group]
        s=scores[group]={"n":len(batch),"changed":sum(r["installed"]!=r["epoch1"] for r in batch)}
        for k in models:
            for metric,tok in [("wer",str.split),("cer",lambda x:x.replace(" ",""))]:
                s.setdefault(k,{})[metric]=100*sum(Levenshtein.distance(tok(r[k]),tok(r["reference"])) for r in batch)/sum(len(tok(r["reference"])) for r in batch)
    (HERE/"vi_joiner_cross_domain.json").write_text(json.dumps(dict(scores=scores,rows=rows,vivos=audit),ensure_ascii=False,indent=2),encoding="utf8")
    print(scores,flush=True)


if __name__=="__main__":
    main()
