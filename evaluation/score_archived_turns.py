"""Check whether authored training turns are learned, separately from development metrics."""
import json
import tempfile
from pathlib import Path
from peft import PeftModel
from sacrebleu.metrics import CHRF
from sailor2_candidate_coverage import prompt
from stage1_published_base import HERE, AutoTokenizer, load_base, torch, read


def main():
    original=HERE/"sailor2_archived_dialogue"
    added=HERE/"sailor2_archived_synthetic"
    pairs=[json.loads(line) for line in (original/"synthetic_train.jsonl").read_bytes().splitlines()]
    rows=[dict(id=r["pair_id"],direction=a+"_to_"+b,source=r[a],reference=r[b]) for r in pairs
          for a,b in (("vi","mvn"),("mvn","vi"))]
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base)
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    report={}
    for label,folder in (("control",original),("added",added)):
        model=PeftModel.from_pretrained(model,folder/"adapter_epoch1").eval()
        for i in range(0,len(rows),8):
            batch=rows[i:i+8]
            x=tok([prompt(r["source"],r["direction"]) for r in batch],padding=True,return_tensors="pt").to(model.device)
            with torch.inference_mode():
                y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),pad_token_id=tok.pad_token_id)
            for r,t in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                r[label]=t.strip()
        report[label]={}
        for d in ("vi_to_mvn","mvn_to_vi"):
            group=[r for r in rows if r["direction"]==d]
            report[label][d]=CHRF().corpus_score([r[label] for r in group],[[r["reference"] for r in group]]).score
        model=model.unload()
    dev={k:read(added/(k+".json"))["scores"] for k in ("project","half","epoch1")}
    missed={k:[g for g,v in dev[k].items() if g.split("/")[0] in ("daily","service") and
               v["chrf"]<dev["project"][g]["chrf"]+int(g.startswith("service/"))] for k in ("half","epoch1")}
    decision="retain deployment" if all(missed.values()) else "audit meaning before Q8"
    (added/"decision.json").write_text(json.dumps(dict(train_scores=report,train_rows=rows,dev=dev,failed=missed,decision=decision),
                                                 ensure_ascii=False,indent=2),encoding="utf8")
    print(report,missed,flush=True)

if __name__=="__main__":
    main()
