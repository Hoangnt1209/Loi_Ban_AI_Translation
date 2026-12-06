"""Paired development diagnostic using isolated dates synthesized in each language."""
import hashlib
import json
import random
import tempfile
from math import gcd
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import onnxruntime as ort
from piper import PiperVoice
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, Llama, build_recognizers, file_sha256, read, system_prompt, translate
from probe_spelled_dates import surfaces


def main():
    here=Path(__file__).resolve().parent
    metadata=read(here/"piper_scenes.json")
    archive_path=ROOT/"hmong_piper_vn/model-20261129T085626Z-1-001.zip"
    previous={r["expected_date"] for r in read(here/"spelled_dates_q8.json")["rows"]}
    dates=random.Random(342).sample(sorted(set(surfaces("vi").values())-previous),12)
    decoders,hashes=build_recognizers(use_hotwords=False)
    panel=read(here/"no_hotwords_broadcast.json")
    gguf=ROOT/"qwen25_hmong_mvn_package/models/gguf"/panel["gguf"]
    assert file_sha256(gguf)==panel["gguf_sha256"]
    model=Llama(model_path=str(gguf),n_threads=8,n_batch=256,n_ctx=1024,verbose=False)
    rows=[]
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive_path) as archive:
        for lang in ("vi","mvn"):
            info=metadata["voices"][lang]
            voice_dir=Path(tempfile.gettempdir())/"monglink-vi-piper-smoke" if lang=="vi" else Path(tmp)
            for suffix,key in (("","sha256"),(".json","config_sha256")):
                filename=info["model"]+suffix
                target=voice_dir/filename
                if lang=="mvn":
                    member,=[n for n in archive.namelist() if Path(n).name==filename]
                    target.write_bytes(archive.read(member))
                assert file_sha256(target)==info[key]
            ort.set_seed(342)
            voice=PiperVoice.load(voice_dir/info["model"])
            forms={v:k for k,v in surfaces(lang).items()}
            for value in dates:
                words=forms[value]
                pcm=np.concatenate([c.audio_float_array for c in voice.synthesize(words)])
                div=gcd(16000,voice.config.sample_rate)
                wave=resample_poly(pcm,16000//div,voice.config.sample_rate//div).astype("float32")
                hyp=decoders[lang](wave)
                rows.append(dict(lang=lang,date=value,words=words,asr=hyp,
                                 pcm_sha256=hashlib.sha256(wave.tobytes()).hexdigest(),
                                 from_words=translate(model,system_prompt(),lang,words),
                                 from_audio=translate(model,system_prompt(),lang,hyp)))
            del voice
    result=dict(scope="Single synthetic voice per language, isolated dates, no field audio. Development only. Not used for training.",
                seed=342,voices=metadata["voices"],model_sha256=panel["gguf_sha256"],asr_files=hashes,rows=rows)
    (here/"spelled_dates_audio_q8.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
