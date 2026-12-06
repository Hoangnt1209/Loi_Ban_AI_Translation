"""Collect greedy train translations for a manual audit of explicit numerical facts."""
import json
import re
import tempfile
from pathlib import Path
from peft import PeftModel
import argparse
from sailor2_candidate_coverage import prompt
from stage1_published_base import AutoTokenizer, HERE, load_base, torch

OUT = HERE / "sailor2_numeric_preferences"

@torch.inference_mode()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--adapter",type=Path)
    args=parser.parse_args()
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base)
    if args.adapter:
        model=PeftModel.from_pretrained(model,args.adapter)
    model.eval()
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    rows=[]
    for name in ("train.jsonl","date_source_train.jsonl"):
        for line in (HERE/"sailor2_source_dialogue"/name).read_bytes().splitlines():
            r=json.loads(line)
            assert r.get("split","train") in ("train","historical_train")
            nums=re.findall(r"\d+",r["vi"])
            if nums and nums==re.findall(r"\d+",r["mvn"]):
                for a,b in (("vi","mvn"),("mvn","vi")):
                    rows.append(dict(pair_id=r["pair_id"],direction=a+"_to_"+b,input=r[a],reference=r[b],numbers=nums))
    for i in range(0,len(rows),8):
        batch=rows[i:i+8]
        x=tok([prompt(r["input"],r["direction"]) for r in batch],padding=True,return_tensors="pt").to(model.device)
        y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),pad_token_id=tok.pad_token_id)
        for r,s in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
            r["generated"]=s.strip()
            r["generated_numbers"]=re.findall(r"\d+",s)
    OUT.mkdir(exist_ok=True)
    dest=OUT/((args.adapter.name if args.adapter else "project")+"_train.jsonl")
    dest.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf8")
    print(dest,len(rows),flush=True)

if __name__=="__main__":
    main()
