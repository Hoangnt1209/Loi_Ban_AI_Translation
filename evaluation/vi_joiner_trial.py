"""Adapt the Vietnamese Zipformer output bias with transducer loss and replay the actual INT8 recognizer."""
import hashlib
import json
import random
from math import gcd
from pathlib import Path

import numpy as np
import onnx
import onnxruntime as ort
import sentencepiece as spm
import soundfile as sf
import torch
import torchaudio
from onnx import numpy_helper
from rapidfuzz.distance import Levenshtein
from scipy.signal import resample_poly

from paired_diagnostic import spoken_text, vietnamese_files, zipformer
from vi_joiner_data import CACHE, HERE


def run():
    encoder,decoder,joiner,tokens = vietnamese_files()
    net = onnx.load(joiner)
    tensors = {t.name:numpy_helper.to_array(t).copy() for t in net.graph.initializer}
    weight = torch.from_numpy((tensors["output_linear.weight_quantized"].astype(np.float32) -
                               tensors["output_linear.weight_zero_point"]) * tensors["output_linear.weight_scale"]).T.cuda()
    bias = torch.nn.Parameter(torch.from_numpy(tensors["output_linear.bias"]).cuda())
    options = ort.SessionOptions()
    options.intra_op_num_threads=2
    enc,dec = [ort.InferenceSession(str(p),options,providers=["CPUExecutionProvider"]) for p in [encoder,decoder]]
    sp = spm.SentencePieceProcessor(model_file=str(CACHE/"bpe.model"))
    assert tokens.read_text(encoding="utf8").splitlines()==[f"{sp.id_to_piece(i)} {i}" for i in range(len(sp))]
    data = json.loads((HERE/"vi_joiner_splits.json").read_bytes())["rows"]
    prepared,dev,skipped=[],[],[]
    torch.set_num_threads(2)
    for r in data:
        path=CACHE/Path(r["filename"]).name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r["audio_sha256"]
        wav,sr=sf.read(path,dtype="float32",always_2d=True)
        wav=wav.mean(axis=1)
        if sr!=16000:
            g=gcd(sr,16000)
            wav=resample_poly(wav,16000//g,sr//g)
        ref=spoken_text(r["text"])
        if r["split"]=="dev":
            dev.append((r,wav,ref))
            continue
        ids=sp.encode(ref.upper())
        if sp.unk_id() in ids or not ids:
            skipped.append(r["filename"])
            continue
        fb=torchaudio.compliance.kaldi.fbank(torch.from_numpy(wav)[None],num_mel_bins=80,high_freq=-400,
                                             dither=0,snip_edges=False,sample_frequency=16000)
        acoustic,length=enc.run(None,dict(x=fb.numpy()[None],x_lens=np.array([len(fb)],np.int64)))
        history=[-1,0]+ids
        pred=dec.run(None,{"y":np.array([history[i:i+2] for i in range(len(ids)+1)],np.int64)})[0]
        prepared.append((torch.tensor(acoustic[0,:int(length[0])]),torch.tensor(pred),torch.IntTensor(ids)))
    assert len(prepared)>=10
    report=dict(scope="ViMD training partition split by speaker. Broadcast development, no field or final test.",
                train_used=len(prepared),train_skipped_unk=skipped,dev=len(dev),
                speakers=len({r["speakerID"] for r,_,_ in dev}),lr=.005,seed=42,epochs=3,
                gate="Both WER and CER below baseline before further independent evaluation.",
                models={str(p.name):hashlib.sha256(p.read_bytes()).hexdigest() for p in (encoder,decoder,joiner,tokens)},
                arms={})
    def evaluate(key,model_path):
        recognize=zipformer(encoder,decoder,model_path,tokens)
        rows=[]
        for r,wav,ref in dev:
            hyp=spoken_text(recognize(wav))
            a,b=ref.replace(" ",""),hyp.replace(" ","")
            rows.append(dict(id=r["filename"],reference=ref,hypothesis=hyp,word_edits=Levenshtein.distance(ref.split(),hyp.split()),
                             words=len(ref.split()),char_edits=Levenshtein.distance(a,b),chars=len(a)))
        def rate(edits,total):
            return 100*sum(x[edits] for x in rows)/sum(x[total] for x in rows)
        wer,cer=rate("word_edits","words"),rate("char_edits","chars")
        report["arms"][key]=dict(wer=wer,cer=cer,rows=rows)
        (HERE/"vi_joiner_trial.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        print(key,wer,cer,flush=True)
    evaluate("installed",joiner)
    optimizer=torch.optim.Adam([bias],lr=report["lr"])
    rng=random.Random(report["seed"])
    for epoch in range(1,report["epochs"]+1):
        rng.shuffle(prepared)
        for a,b,y in prepared:
            logits=torch.nn.functional.linear((a.cuda()[:,None]+b.cuda()[None]).tanh(),weight,bias)
            lens=lambda n:torch.tensor([n],dtype=torch.int32,device="cuda")
            loss=torchaudio.functional.rnnt_loss(logits[None],y.cuda()[None],lens(len(a)),lens(len(y)),blank=0)/len(y)
            assert torch.isfinite(loss)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        t=next(t for t in net.graph.initializer if t.name=="output_linear.bias")
        t.CopyFrom(numpy_helper.from_array(bias.detach().cpu().numpy(),t.name))
        target=CACHE/f"joiner-bias-epoch{epoch}.onnx"
        onnx.save(net,target)
        evaluate(str(epoch),target)


if __name__=="__main__":
    run()
