"""Measure acoustic similarity to the current training arms without identifying speakers."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf
from paired_diagnostic import DATA,file_sha256


def make_encoder(model):
    cfg=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=str(model),num_threads=2)
    extractor=sherpa_onnx.SpeakerEmbeddingExtractor(cfg)
    def vector(uid):
        pcm,sr=sf.read(DATA/"segments/wav16"/(uid+".wav"),dtype="float32")
        assert sr==16000 and pcm.ndim==1
        half=min(len(pcm)//2,20000)
        middle=len(pcm)//2
        stream=extractor.create_stream()
        stream.accept_waveform(sr,pcm[middle-half:middle+half])
        stream.input_finished()
        assert extractor.is_ready(stream)
        v=np.asarray(extractor.compute(stream),dtype=np.float32)
        return v/np.linalg.norm(v)
    return vector


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model",type=Path)
    args=parser.parse_args()
    out=Path(__file__).resolve().parent/"zipformer_article_curriculum"
    train=set()
    for arm in ("easy","hard"):
        with gzip.open(out/arm/"cuts_S.jsonl.gz") as f:
            train.update(json.loads(l)["id"] for l in f)
    dev=[r["id"] for r in json.loads((out.parent/"zipformer_clean_dev.json").read_bytes())["checkpoints"][0]["rows"]]
    assert not train.intersection(dev)
    vector=make_encoder(args.model)
    ordered=sorted(train)
    matrix=np.stack([vector(uid) for uid in ordered])
    rows=[]
    for uid in dev:
        sims=matrix@vector(uid)
        idx=int(np.argmax(sims))
        rows.append(dict(id=uid,nearest_train=ordered[idx],max_cosine=float(sims[idx])))
    rows.sort(key=lambda r:(r["max_cosine"],r["id"]))
    for i,r in enumerate(rows):
        r["quartile"]=1+i*4//len(rows)
    report=dict(scope="Relative acoustic distance from the union of the two fine-tuning arms only. The encoder also responds to recording channel and content. No speaker verification or unseen-speaker accuracy claim.",sampling="Middle 2.5 seconds or complete shorter clip; 4 equal-size development groups determined solely by similarity.",train_size=len(train),model_sha256=file_sha256(args.model),rows=rows)
    (out/"acoustic_distance.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print(len(train),len(dev),np.quantile([r["max_cosine"] for r in rows],[0,.25,.5,.75,1]))


if __name__=="__main__":
    main()
