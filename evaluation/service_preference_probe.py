"""Collect train-only translations and measure source-conditional preference on development pairs."""
import argparse
import json
import random
import tempfile
from pathlib import Path
from peft import PeftModel
from sacrebleu.metrics import CHRF

from stage1_published_base import AutoTokenizer, load_base, system_prompt, torch
from v37_reference_choice import measure

HERE=Path(__file__).parent
OUT=HERE/"sailor2_service_preferences"
DATA=HERE/"sailor2_source_dialogue"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter",type=Path,help="Decode the same 80 training sources with an existing adapter.")
    args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    pairs=[json.loads(s) for s in (DATA/"train.jsonl").read_bytes().splitlines()]
    indices=[(105,106),(109,110),(111,112),(115,116),(119,125),(121,122),(131,133),
             (139,140),(142,144),(143,145),(146,147),(190,191),(200,202)]
    items=[("train_diagnostic",pairs[i]["pair_id"],pairs[j]["pair_id"],
            (pairs[i]["vi"],pairs[i]["mvn"]),(pairs[j]["vi"],pairs[j]["mvn"])) for i,j in indices]
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base).eval()
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    eos=tok.convert_tokens_to_ids("<|im_end|>")
    cases=json.loads((DATA/"epoch1.json").read_bytes())["cases"]
    inspected=[r for r in cases if r["group"]=="service/mvn_to_vi"]
    if args.adapter:
        model=PeftModel.from_pretrained(model,args.adapter).eval()
    else:
        diagnostic=measure(model,tok,items,inspected,"project")
        (OUT/"reference_choice.json").write_text(json.dumps(diagnostic,ensure_ascii=False,indent=2),encoding="utf8")
    # Use only the training file for candidate generation; evaluation rows never enter the preference pool.
    ids=[i for i,r in enumerate(pairs) if r.get("source")!="vov4_human_aligned"]
    rng=random.Random(42)
    selected=rng.sample(ids,min(80,len(ids)))
    rows=[]
    for start in range(0,len(selected),8):
        batch=[pairs[i] for i in selected[start:start+8]]
        prompts=[f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\nDịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n{r['mvn']}<|im_end|>\n<|im_start|>assistant\n" for r in batch]
        x=tok(prompts,padding=True,return_tensors="pt").to("cuda")
        with torch.inference_mode():
            y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=eos,pad_token_id=tok.pad_token_id)
        for r,text in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
            rows.append(dict(pair_id=r["pair_id"],mvn=r["mvn"],reference=r["vi"],generated=text.strip()))
    output=OUT/"train_outputs.jsonl"
    if args.adapter:
        prior=[json.loads(l) for l in output.read_bytes().splitlines()]
        assert [(r["pair_id"],r["reference"],r["mvn"]) for r in rows]==[(r["pair_id"],r["reference"],r["mvn"]) for r in prior]
        refs=[[r["reference"] for r in rows]]
        print("train chrF",*[CHRF().corpus_score([r["generated"] for r in group],refs).score for group in (prior,rows)],flush=True)
        output=args.adapter.parent/(args.adapter.name+"_train_outputs.jsonl")
    output.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf8")


if __name__=="__main__":
    main()
