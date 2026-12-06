"""Evaluate one fixed-budget formatting augmentation on saved real and synthetic ASR inputs."""
import json
import tempfile
from pathlib import Path

from peft import PeftModel
from sacrebleu.metrics import CHRF
from sailor2_candidate_coverage import prompt
from stage1_published_base import HERE, AutoTokenizer, ReferenceIndex, load_base, read, torch


def main():
    folder=HERE/"sailor2_spoken_input"
    source=HERE/"sailor2_source_dialogue"
    train=[json.loads(line) for f in ("train.jsonl","date_source_train.jsonl") for line in (source/f).read_bytes().splitlines()]
    origins=[]
    articles=set()
    for r in train:
        origins.append(r)
        for k in ("article","ref_vov4_id"):
            if r.get(k):
                articles.add(str(r[k]))
        if r.get("source_vi") and r.get("source_mvn"):
            origins.append(dict(pair_id=r["pair_id"],vi=r["source_vi"],mvn=r["source_mvn"]))
        for item in r.get("support",[]):
            if "vi" in item and "mvn" in item:
                origins.append(dict(pair_id=r["pair_id"],vi=item["vi"],mvn=item["mvn"]))
    index=ReferenceIndex(origins)
    panel=read(HERE/"asr_text_gap_q8.json")
    assert set(panel["groups"])=={"VOV4","mvn","vi"}
    rows=[]
    excluded=[]
    for group,data in panel["groups"].items():
        for r in data["rows"]:
            a=r["lang"]
            b="vi" if a=="mvn" else "mvn"
            overlap=index.match({a:r["inputs"]["gold"],b:r["reference"]})
            if overlap or (group=="VOV4" and r["id"].split("_")[1] in articles):
                excluded.append([group,r["id"]])
                continue
            rows.append(dict(group=group,id=r["id"],direction=a+"_to_"+b,reference=r["reference"],inputs=r["inputs"]))
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base)
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    metric=CHRF()
    results={}
    for arm,path in (("project",None),("control",HERE/"sailor2_dated_sources/adapter_epoch1"),("spoken",folder/"adapter_epoch1")):
        if path:
            model=PeftModel.from_pretrained(model,path)
        model.eval()
        cache={}
        for r in rows:
            for k in ("gold","normalized","audio"):
                cache[(r["direction"],r["inputs"][k])]=None
        keys=list(cache)
        for i in range(0,len(keys),8):
            batch=keys[i:i+8]
            x=tok([prompt(s,d) for d,s in batch],padding=True,return_tensors="pt").to(model.device)
            with torch.inference_mode():
                y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),pad_token_id=tok.pad_token_id)
            for key,text in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                cache[key]=text.strip()
        for r in rows:
            r[arm]={k:cache[r["direction"],r["inputs"][k]] for k in ("gold","normalized","audio")}
        results[arm]={}
        for group in sorted({r["group"] for r in rows}):
            g=[r for r in rows if r["group"]==group]
            results[arm][group]=dict(n=len(g),**{k:metric.corpus_score([r[arm][k] for r in g],[[r["reference"] for r in g]]).score for k in ("gold","normalized","audio")})
        print(arm,results[arm],flush=True)
        if path:
            model=model.unload()
    (folder/"paired_audio.json").write_text(json.dumps(dict(scope="Development, historical training exposure unknown. Only VOV4 has real audio. Captured no-hotword Zipformer outputs.",excluded=excluded,results=results,rows=rows),ensure_ascii=False,indent=2),encoding="utf8")

if __name__=="__main__":
    main()
