"""Training-side acoustic date retrieval; never treats printed numerals as audio labels."""
import hashlib
import json
import re
import sys
import tempfile
from math import gcd
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import onnxruntime as ort
import soundfile as sf
import torch
from piper import PiperVoice
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, file_sha256, read
from probe_spelled_dates import surfaces, NUMBERS

sys.path.insert(0,str(ROOT/"vov4_crawler"))
import process as aligner


def rank(pcm, candidates, expected, vocab):
    lp,_=aligner.emissions(pcm)
    logp=torch.from_numpy(lp)
    scored=[]
    for off in range(0,len(candidates),24):
        chunk=candidates[off:off+24]
        targets=[[vocab[c] for c in aligner.romanize(text) if c in vocab] for _,text in chunk]
        lengths=torch.tensor([len(t) for t in targets],dtype=torch.long)
        loss=torch.nn.functional.ctc_loss(logp[:,None,:].expand(-1,len(chunk),-1).contiguous(),
                torch.tensor([i for t in targets for i in t],dtype=torch.long),
                torch.full_like(lengths,len(lp)),lengths,blank=vocab["<blank>"],reduction="none")
        scored.extend((float(value),key) for (key,_),value in zip(chunk,loss,strict=True))
    scored.sort()
    expected_loss=next(loss for loss,key in scored if key==expected)
    return dict(best=scored[0][1],rank=1+sum(loss<expected_loss for loss,_ in scored),
                tied=sum(loss==expected_loss for loss,_ in scored),candidates=len(scored),
                advantage_vs_best_alternative=min(loss for loss,key in scored if key!=expected)-expected_loss)


def main():
    here=Path(__file__).resolve().parent
    aligner.ALIGN_MODEL=str(next((Path.home()/".cache/huggingface/hub/models--MahmoudAshraf--mms-300m-1130-forced-aligner/snapshots").glob("*/model.safetensors")).parent)
    torch.set_num_threads(2)
    _,vocab=aligner.get_aligner()
    forms={v:k for k,v in surfaces("mvn").items()}
    metadata=read(here/"spelled_dates_audio_q8.json")
    info=metadata["voices"]["mvn"]
    controls=[]
    with tempfile.TemporaryDirectory() as tmp,ZipFile(ROOT/"hmong_piper_vn/model-20261129T085626Z-1-001.zip") as archive:
        for suffix,key in (("","sha256"),(".json","config_sha256")):
            name=info["model"]+suffix
            member,=[s for s in archive.namelist() if Path(s).name==name]
            target=Path(tmp)/name
            target.write_bytes(archive.read(member))
            assert file_sha256(target)==info[key]
        ort.set_seed(metadata["seed"])
        voice=PiperVoice.load(Path(tmp)/info["model"])
        rate=voice.config.sample_rate; div=gcd(rate,16000)
        for r in metadata["rows"]:
            if r["lang"]!="mvn":continue
            wave=np.concatenate([c.audio_float_array for c in voice.synthesize(r["words"])])
            pcm=resample_poly(wave,16000//div,rate//div).astype("float32")
            controls.append(dict(date=r["date"],same_pcm=hashlib.sha256(pcm.tobytes()).hexdigest()==r["pcm_sha256"],
                                 **rank(pcm,list(forms.items()),r["date"],vocab)))
    raw=read(here/"calendar_window_training_screen.json")
    pat=re.compile(r"\b(hnuz\s+(?:xiêz\s+)?)(\d{1,2})/(\d{1,2})(?![/\d])",re.I)
    results=[]
    for r in raw["rows"]:
        text=r["written_gap"]
        matches=list(pat.finditer(text))
        if len(matches)!=1 or re.search(r"\d",pat.sub("",text)):continue
        m=matches[0];expected=f"{int(m[2])}/{int(m[3])}"
        if expected not in forms:continue
        with sf.SoundFile(ROOT/r["mp3"]) as stream:
            rate=stream.samplerate
            start,end=(round(rate*r[k]) for k in ("start","end"))
            stream.seek(start)
            wave=stream.read(end-start,always_2d=True,dtype="float32").mean(axis=1)
        div=gcd(rate,16000)
        pcm=resample_poly(wave,16000//div,rate//div).astype("float32")
        same=hashlib.sha256(pcm.tobytes()).hexdigest()==r["pcm_sha256"]
        left,right=text[:m.start()],text[m.end():]
        candidates=[(v,left+m[1]+w.removeprefix("hnuz ")+right) for v,w in forms.items()]
        candidates.append(("omit_date",left+" "+right))
        candidates.append(("cue_only",left+m[1]+right))
        candidates.extend((f"day_only_{day}",left+m[1]+word+right)
                          for day,word in NUMBERS["mvn"].items())
        candidates.extend((f"month_only_{month}",left+" hli "+word+right)
                          for month,word in NUMBERS["mvn"].items() if month<=12)
        results.append(dict(article=r["article"],start=r["start"],end=r["end"],same_pcm=same,
                            date=expected,**rank(pcm,candidates,expected,vocab)))
    result=dict(scope="Diagnostic only. MMS is independent of Zipformer weights but the archive used MMS to locate neighboring clips. One canonical pronunciation, dates without year or other digits. Absolute CTC likelihood, not a calibrated confidence.",
                checkpoint=Path(aligner.ALIGN_MODEL).name,controls=controls,broadcast=results)
    (here/"calendar_audio_contrasts.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    for rows in (controls,results):
        print(len(rows),sum(r["rank"]==r["tied"]==1 for r in rows),np.median([r["rank"] for r in rows]),flush=True)


if __name__=="__main__":main()
