"""Development trial of source-conditioned decoding without lexical rules or extra weights."""
import argparse
import json
import tempfile
import time
from pathlib import Path

from transformers import LogitsProcessor
from peft import PeftModel
from stage1_published_base import HERE, AutoTokenizer, load_base, scores, system_prompt, torch


class SourceContrast(LogitsProcessor):
    def __init__(self,weight):
        self.weight=weight

    def __call__(self,input_ids,logits):
        actual,empty=logits.float().chunk(2)
        # The normalization constants of both distributions are constant over tokens.
        adjusted=actual+self.weight*(actual-empty)
        adjusted.masked_fill_(actual<actual.max(dim=-1,keepdim=True).values-2.302585093,-torch.inf)
        # Both caches must receive the same generated history.
        return torch.cat((adjusted,adjusted))


@torch.inference_mode()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adapter-trial",type=Path,help="Evaluate the epoch-1 adapter under an existing trial with archived greedy generations.")
    args=parser.parse_args()
    trial=args.adapter_trial
    out=HERE/"sailor2_context_decoding" if trial is None else trial/"context_decoding"
    out.mkdir(exist_ok=True)
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    archive=HERE/"sailor2_acoustic_input/project.json" if trial is None else trial/"epoch1.json"
    data=json.loads(archive.read_bytes())
    cases=data["cases"]
    design=dict(weight=.35,plausibility_ratio=.1,scope="Development only, frozen BF16 checkpoint, same prompt/greedy EOS/token cap; compare to a fresh conventional decode.",gate="Service chrF +1 or more both directions; daily nondecreasing both directions; all calendar facts intact and no new critical meaning errors before Q8.")
    (out/"design.json").write_text(json.dumps(design,indent=2),encoding="utf8")
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    model=load_base(base).eval()
    if trial is not None:
        model=PeftModel.from_pretrained(model,trial/"adapter_epoch1").eval()
    eos=tok.convert_tokens_to_ids("<|im_end|>")
    system=system_prompt()
    def prompt(r,text):
        direction="Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if r["direction"]=="vi_to_mvn" else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
        return f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{direction}\n{text}<|im_end|>\n<|im_start|>assistant\n"
    elapsed={}
    for label in ("greedy","source_contrast"):
        start=time.perf_counter()
        for pos in range(0,len(cases),8):
            batch=cases[pos:pos+8]
            prompts=[prompt(r,r["input"]) for r in batch]
            options={}
            if label=="source_contrast":
                prompts += [prompt(r,"") for r in batch]
                options["logits_processor"]=[SourceContrast(design["weight"])]
            x=tok(prompts,padding=True,return_tensors="pt").to(model.device)
            tokens=model.generate(**x,max_new_tokens=160,do_sample=False,eos_token_id=eos,pad_token_id=tok.pad_token_id,**options)[:,x.input_ids.shape[1]:]
            if label=="source_contrast":
                a,b=tokens.chunk(2)
                assert torch.equal(a,b)
                tokens=a
            for row,ids in zip(batch,tokens.tolist(),strict=True):
                n=ids.index(eos) if eos in ids else len(ids)
                row[label]=tok.decode(ids[:n],skip_special_tokens=True).strip()
                row[label+"_tokens"]=n
                row[label+"_stop"]="eos" if eos in ids else "limit"
        elapsed[label]=time.perf_counter()-start
        report=dict(scores={k:scores(cases,k) for k in elapsed},elapsed_seconds=elapsed,
                    greedy_archive=str(archive),baseline_reproduced=sum(r["project" if trial is None else "epoch1"]==r["greedy"] for r in cases),cases=cases)
        (out/"results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        print(label,report["scores"][label],elapsed[label],flush=True)


if __name__=="__main__":
    main()
