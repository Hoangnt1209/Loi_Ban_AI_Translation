"""Paired development test of 4 vs 8 ASR paths, measured through the same Q8 translator."""
import hashlib
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile
from piper import PiperVoice
import onnxruntime as ort
import numpy as np
import sherpa_onnx
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
from paired_diagnostic import ASSETS, ROOT, CHRF, Llama, file_sha256, read, summarize, system_prompt, translate


def main():
    here=Path(__file__).resolve().parent
    model=ROOT/"hmong_zipformer_vn/onnx_release_v2"
    voices=read(here/"piper_scenes.json")
    voice_info=voices["voices"]["mvn"]
    synthetic={}
    with tempfile.TemporaryDirectory() as tmp, ZipFile(ROOT/"hmong_piper_vn/model-20261129T085626Z-1-001.zip") as archive:
        for ending,key in (("","sha256"),(".json","config_sha256")):
            filename=voice_info["model"]+ending
            member,=[n for n in archive.namelist() if Path(n).name==filename]
            p=Path(tmp)/filename
            p.write_bytes(archive.read(member))
            assert file_sha256(p)==voice_info[key]
        ort.set_seed(voices["seed"])
        voice=PiperVoice.load(Path(tmp)/voice_info["model"])
        for r in voices["rows"]["mvn"]:
            samples=np.concatenate([c.audio_float_array for c in voice.synthesize(r["transcript"].lower())])
            divisor=gcd(voice.config.sample_rate,16000)
            synthetic[r["id"]]=resample_poly(samples,16000//divisor,voice.config.sample_rate//divisor)
        del voice
    fixtures=[]
    cache={}
    data={}
    for group,name,key in [("broadcast","no_hotwords_broadcast","VOV4"),("synthetic","no_hotwords_scenes","mvn"),
                           ("synthetic_noise","no_hotwords_noise","mvn")]:
        panel=read(here/(name+".json"))
        assert not panel["mvn_hotwords"]
        for part in ("tokens.txt","encoder.int8.onnx","decoder.int8.onnx","joiner.int8.onnx"):
            assert file_sha256(model/part)==panel["asr_files"][(model/part).relative_to(ROOT).as_posix()]
        if panel.get("gguf"):
            gguf=ROOT/"qwen25_hmong_mvn_package/models/gguf"/panel["gguf"]
            assert file_sha256(gguf)==panel["gguf_sha256"]
            assert hashlib.sha256(system_prompt().encode()).hexdigest()==panel["system_prompt_sha256"]
        for r in panel["rows"][key]:
            if group=="broadcast":
                path=ROOT/r["audio"]
                assert file_sha256(path)==r["sha256"]
                wave,sr=sf.read(path,dtype="float32",always_2d=True)
                wave=wave.mean(1)
            else:
                wave,sr=synthetic[r["id"]],16000
            if sr!=16000:
                divisor=gcd(16000,sr)
                wave=resample_poly(wave,16000//divisor,sr//divisor)
            if group=="synthetic_noise":
                from benchmark_recorded_noise import load_noise
                if not data:
                    data,noise_sources=load_noise(("1",))
                    assert {n["sha256"] for n in noise_sources}=={n["sha256"] for n in panel["noise_sources"]}
                noise=np.take(data[r["noise"]],np.arange(len(wave))+r["noise_offset"],mode="wrap")
                mixed=wave+noise*(np.linalg.norm(wave)/np.linalg.norm(noise.astype("float64"))*10**(-panel["snr_db"]/20))
                wave=(mixed/max(1.,np.max(np.abs(mixed)))).astype("float32")
            fixtures.append((group,r,wave))
            if "from_audio" in r:
                cache[r["asr"]]=r["from_audio"]
    llm=Llama(model_path=str(gguf),n_ctx=1024,n_threads=8,n_batch=256,verbose=False)
    report=dict(scope="Development only. Historical exposure. Real broadcast and synthetic Piper with and without recorded noise at 10 dB.",
                gate="Advance only if WER and CER improve on broadcast and neither synthetic cohort regresses, and audio translation chrF does not decrease in any cohort.",
                gguf_sha256=file_sha256(gguf),arms={})
    for width in (4,8):
        asr=sherpa_onnx.OnlineRecognizer.from_transducer(tokens=str(model/"tokens.txt"),encoder=str(model/"encoder.int8.onnx"),
            decoder=str(model/"decoder.int8.onnx"),joiner=str(model/"joiner.int8.onnx"),num_threads=2,
            decoding_method="modified_beam_search",max_active_paths=width,modeling_unit="bpe",bpe_vocab=str(ASSETS/"zipformer/bpe.vocab"))
        groups={}
        for group,r,wave in fixtures:
            stream=asr.create_stream()
            stream.accept_waveform(16000,wave)
            stream.accept_waveform(16000,np.zeros(8000,dtype=np.float32))
            stream.input_finished()
            while asr.is_ready(stream):
                asr.decode_stream(stream)
            hyp=asr.get_result(stream).strip()
            if width==4 and group=="broadcast" and hyp!=r["asr"]:
                raise RuntimeError("Cannot reproduce archived ASR baseline: "+r["id"])
            if hyp not in cache:
                cache[hyp]=translate(llm,system_prompt(),"mvn",hyp)
            groups.setdefault(group,[]).append(dict(id=r["id"],pcm_sha256=hashlib.sha256(wave.tobytes()).hexdigest(),archived_asr_match=hyp==r["asr"],asr=hyp,transcript=r["transcript"],
                        translation_reference=r["translation_reference"],translation=cache[hyp]))
        summaries=summarize(groups)
        for g,rows in groups.items():
            summaries[g]["audio_chrf"]=CHRF().corpus_score([r["translation"] for r in rows],[[r["translation_reference"] for r in rows]]).score
        report["arms"][str(width)]=dict(metrics=summaries,groups=groups)
        print(width,summaries,flush=True)
        (here/"mong_beam_audio_transfer.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")

if __name__=="__main__":
    main()
