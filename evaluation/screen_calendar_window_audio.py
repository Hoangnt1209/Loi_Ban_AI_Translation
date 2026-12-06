"""Decode only the prospective training partition, retaining the source recording times."""
import hashlib
import json
from math import gcd
from pathlib import Path

import numpy as np
import soundfile as sf
from rapidfuzz import fuzz
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, build_recognizers, spoken_text


def main():
    folder=Path(__file__).resolve().parent
    windows=json.loads((folder/"unaligned_calendar_windows.json").read_bytes())["windows"]
    def split(article):
        bucket=int.from_bytes(hashlib.sha256(("spoken-date-317/"+article).encode()).digest()[:4],"big")%10
        return "train" if bucket<8 else ("reserve_a" if bucket==8 else "reserve_b")
    partition={r["article"]:split(r["article"]) for r in windows}
    decoders,hashes=build_recognizers(use_hotwords=False)
    rows=[]
    for r in windows:
        if partition[r["article"]]!="train":
            continue
        with sf.SoundFile(ROOT/r["mp3"]) as file:
            rate=file.samplerate
            start,end=(round(rate*r[k]) for k in ("start","end"))
            if end>len(file):
                continue
            file.seek(start)
            wave=file.read(end-start,always_2d=True,dtype="float32").mean(axis=1)
        divisor=gcd(rate,16000)
        pcm=resample_poly(wave,16000//divisor,rate//divisor).astype(np.float32)
        hyp=decoders["mvn"](pcm)
        rows.append(dict(r,asr=hyp,pcm_sha256=hashlib.sha256(pcm.tobytes()).hexdigest(),
                         transcript_similarity=fuzz.ratio(spoken_text(r["written_gap"]),spoken_text(hyp))))
    result=dict(scope="Training-side alignment screen only. Similar surrounding words cannot establish the actual spoken date. No automatically approved transcripts. Reserve partitions are source groups for this discovery cohort only.",
                partitions=partition,asr_files=hashes,rows=rows)
    (folder/"calendar_window_training_screen.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print(len(rows),flush=True)


if __name__=="__main__":
    main()
