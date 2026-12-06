"""Replay the spelling contrasts with the same Piper voice and deployment ASR/MT."""
import hashlib
import json
import tempfile
from math import gcd
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import onnxruntime as ort
from piper import PiperVoice
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, Llama, build_recognizers, file_sha256, read, system_prompt, translate


def main():
    here = Path(__file__).resolve().parent
    panel = read(here/"numeral_spelling_probe.json")
    archive = ROOT/"hmong_piper_vn/model-20261129T085626Z-1-001.zip"
    voice_meta = read(here/"spelled_dates_audio_q8.json")["voices"]["mvn"]
    asr, hashes = build_recognizers(use_hotwords=False)
    gguf = ROOT/"qwen25_hmong_mvn_package/models/gguf"/read(here/"no_hotwords_broadcast.json")["gguf"]
    assert file_sha256(gguf)==panel["gguf_sha256"]
    model = Llama(model_path=str(gguf),n_ctx=1024,n_threads=8,n_batch=256,verbose=False)
    translated = {}
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive) as z:
        for suffix,key in (("","sha256"),(".json","config_sha256")):
            name = voice_meta["model"]+suffix
            member, = [s for s in z.namelist() if Path(s).name==name]
            target = Path(tmp)/name
            target.write_bytes(z.read(member))
            assert file_sha256(target)==voice_meta[key]
        for row in panel["rows"]:
            ort.set_seed(2900+row["day"])
            voice = PiperVoice.load(Path(tmp)/voice_meta["model"])
            samples = np.concatenate([c.audio_float_array for c in voice.synthesize(row["source"])])
            rate = voice.config.sample_rate
            divisor = gcd(rate,16000)
            pcm = resample_poly(samples,16000//divisor,rate//divisor).astype("float32")
            hyp = asr["mvn"](pcm)
            row.update(pcm_sha256=hashlib.sha256(pcm.tobytes()).hexdigest(),asr=hyp)
            if hyp not in translated:
                translated[hyp] = translate(model,system_prompt(),"mvn",hyp)
            row["from_audio"] = translated[hyp]
            del voice
    panel.update(voice=voice_meta,asr_files=hashes,synthetic_audio=True)
    (here/"numeral_spelling_audio.json").write_text(json.dumps(panel,ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
