"""Measure train fit, compositional transfer and service drift for one source family."""
import hashlib
import json
import random
import tempfile
from pathlib import Path
from peft import LoraConfig,get_peft_model
from sacrebleu.metrics import CHRF
from sailor2_candidate_coverage import prompt
from stage1_published_base import HERE,AutoTokenizer,load_base,read,torch


def main():
    source=HERE/"sailor2_archived_dialogue"
    out=HERE/"sailor2_dialogue_curve"
    out.mkdir(exist_ok=True)
    train=[json.loads(v) for v in (source/"train_additions.jsonl").read_bytes().splitlines()]
    derived=[json.loads(v) for v in (source/"synthetic_train.jsonl").read_bytes().splitlines()]
    assert len(train)==44 and len(derived)==10
    ids={r["source_record"] for r in train}
    assert all(set(r["source_records"])<=ids for r in derived)
    rows=[dict(id=r["pair_id"],group=g,direction=a+"_to_"+b,source=r[a],reference=r[b])
          for g,items in (("parents",train),("recombined",derived)) for r in items
          for a,b in (("vi","mvn"),("mvn","vi"))]
    for r in read(source/"project.json")["cases"]:
        g=r["group"].split("/")[0]
        if g in ("service","daily","calendar"):
            rows.append(dict(id=r["id"],group=g,direction=r["direction"],source=r["input"],reference=r["reference"]))
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    manifest=read(source/"manifest.json")
    with (base/"model.safetensors").open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==manifest["base_sha256"]
    settings=dict(lr=.0002,rank=8,alpha=16,seed=42,batch=4,measure_epochs=[0,2,6,12],
                  gate=manifest["gate"],calendar_gate=manifest["extra_gate"],train_ids=sorted(ids),
                  scope="Diagnostic. Recombined cases share train parents; neither panel is a final test.")
    (out/"manifest.json").write_text(json.dumps(settings,indent=2),encoding="utf8")
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    eos=tok.convert_tokens_to_ids("<|im_end|>")
    torch.manual_seed(42)
    rng=random.Random(42)
    model=load_base(base)
    metric=CHRF()
    summaries={}
    def evaluate(epoch):
        model.eval()
        key="epoch"+str(epoch)
        with torch.inference_mode():
            for pos in range(0,len(rows),8):
                batch=rows[pos:pos+8]
                x=tok([prompt(r["source"],r["direction"]) for r in batch],padding=True,return_tensors="pt").to(model.device)
                y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=eos,pad_token_id=tok.pad_token_id)
                for r,t in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                    r[key]=t.strip()
        stats={}
        for g,d in sorted({(r["group"],r["direction"]) for r in rows}):
            group=[r for r in rows if (r["group"],r["direction"])==(g,d)]
            stats[g+"/"+d]=dict(n=len(group),chrf=metric.corpus_score([r[key] for r in group],[[r["reference"] for r in group]]).score,
                                exact=sum(r[key]==r["reference"] for r in group))
        summaries[key]=stats
        dest=out/"results.json"
        temp=dest.with_suffix(".tmp")
        temp.write_text(json.dumps(dict(scores=summaries,cases=rows),ensure_ascii=False,indent=2),encoding="utf8")
        temp.replace(dest)
        print(key,{k:round(v["chrf"],2) for k,v in stats.items()},flush=True)
    evaluate(0)
    model=get_peft_model(model,LoraConfig(r=8,lora_alpha=16,lora_dropout=.05,target_modules=["q_proj","v_proj","o_proj"],task_type="CAUSAL_LM"))
    opt=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=settings["lr"])
    sequences=[]
    for r in rows:
        if r["group"]!="parents":
            continue
        prefix=tok.encode(prompt(r["source"],r["direction"]),add_special_tokens=False)
        target=tok.encode(r["reference"],add_special_tokens=False)+[eos]
        sequences.append((prefix+target,[-100]*len(prefix)+target))
    for epoch in range(1,13):
        model.train()
        rng.shuffle(sequences)
        for pos in range(0,len(sequences),4):
            batch=sequences[pos:pos+4]
            width=max(len(s) for s,_ in batch)
            x=torch.tensor([s+[tok.pad_token_id]*(width-len(s)) for s,_ in batch],device=model.device)
            mask=torch.tensor([[1]*len(s)+[0]*(width-len(s)) for s,_ in batch],device=model.device)
            labels=torch.tensor([t+[-100]*(width-len(t)) for _,t in batch],device=model.device)
            opt.zero_grad(set_to_none=True)
            loss=model(input_ids=x,attention_mask=mask,labels=labels,use_cache=False).loss
            if not torch.isfinite(loss):
                raise ValueError("Non-finite training loss")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
            opt.step()
        if epoch in settings["measure_epochs"]:
            model.save_pretrained(out/f"adapter_epoch{epoch}")
            evaluate(epoch)

if __name__=="__main__":
    main()
