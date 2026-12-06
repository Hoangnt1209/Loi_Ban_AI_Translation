"""Compare two offline recognizers to archived hypotheses on real training-source audio."""
import io
import json
import av
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from paired_diagnostic import ASSETS, DATA, ROOT, beam_recognizer, file_sha256, spoken_text


def decode(rec,pcm):
    stream=rec.create_stream()
    stream.accept_waveform(16000,pcm)
    stream.accept_waveform(16000,np.zeros(8000,dtype=np.float32))
    stream.input_finished()
    while rec.is_ready(stream):
        rec.decode_stream(stream)
    return rec.get_result(stream).strip()


def main():
    dest=Path(__file__).resolve().parent/"sailor2_acoustic_input"
    audit=json.loads((dest/"audit.json").read_bytes())
    source=Path.home()/".cache/huggingface/hub/datasets--ThaiKami--hmong-vn-audio/snapshots"/audit["revision"]/"data/train-00000-of-00001.parquet"
    assert file_sha256(source)==audit["source_sha256"]
    audio={r["audio_name"]:r for r in pq.read_table(source).to_pylist()}
    paths=[ROOT/"hmong_zipformer_vn/onnx_release_v2",DATA/"asr_v3_recorded_noise/onnx_int8"]
    recs=[beam_recognizer(p,"",ASSETS/"zipformer/bpe.vocab") for p in paths]
    counts=Counter()
    results=[]
    for line in (dest/"candidates.jsonl").read_bytes().splitlines():
        r=json.loads(line)
        src=audio[r["audio_name"]]
        assert src["text"]==r["target"]
        with av.open(io.BytesIO(src["audio"]["bytes"])) as container:
            resampler=av.AudioResampler(format="flt",layout="mono",rate=16000)
            frames=[f for frame in container.decode(audio=0) for f in resampler.resample(frame)]
            frames.extend(resampler.resample(None))
            pcm=np.concatenate([f.to_ndarray().reshape(-1) for f in frames])
        first,second=[decode(rec,pcm) for rec in recs]
        texts=[spoken_text(v) for v in (first,second,r["source"])]
        counts["total"]+=1
        counts["both_current_agree"]+=int(texts[0]==texts[1])
        counts["all_three_agree"]+=int(len(set(texts))==1)
        results.append(dict(r,baseline=first,noise_candidate=second,all_agree=len(set(texts))==1))
    (dest/"replay.json").write_text(json.dumps(dict(counts=counts,models=[{f.name:file_sha256(f) for f in sorted(p.glob("*.int8.onnx"))} for p in paths], scope="Training-source diagnostic. Agreement of related checkpoints is not WER or reference verification.",rows=results),ensure_ascii=False,indent=2),encoding="utf8")
    print(counts)


if __name__=="__main__":
    main()
