"""Rank frozen translation candidates with learned bilingual sentence similarity."""
import json
import tempfile
from pathlib import Path
from peft import PeftModel
from sailor2_pair_alignment import vectors
from screen_tuyenquang_dialogues import cases
from stage1_published_base import HERE,AutoTokenizer,load_base,read,scores,torch


@torch.inference_mode()
def main():
    folder=HERE/"sailor2_pair_alignment"
    rows=[r for r in read(HERE/"sailor2_candidate_coverage.json")["rows"] if not r["group"].startswith("train/")]
    regional=read(HERE/"sailor2_candidate_coverage_regional.json")["rows"]
    lookup={(r["id"],r["direction"]):r for r in cases(Path(tempfile.gettempdir())/"monglink-tuyenquang444.html")}
    for r in regional:
        item=lookup[r["id"],r["direction"]]
        rows.append(dict(r,input=item["input"],reference=item["reference"]))
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base)
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    summary={key:scores(rows,key) for key in ("project","beam","inverse","reference_selected")}
    for name,adapter in (("untuned",None),("sft",HERE/"sailor2_archived_dialogue/adapter_epoch1"),
                         ("aligned",folder/"adapter_epoch1")):
        if adapter:
            model=PeftModel.from_pretrained(model,adapter)
        model.eval()
        for r in rows:
            v=vectors(model,tok,[r["input"],*r["candidates"]])
            r[name]=r["candidates"][int((v[1:]@v[0]).argmax())]
        summary[name]=scores(rows,name)
        if adapter:
            model=model.unload()
    for r in rows:
        if r["group"].startswith("regional/"):
            del r["input"],r["reference"]
    (folder/"candidate_selection.json").write_text(json.dumps(dict(scope="Fixed candidates from the original BF16 model. Scores select from these candidates without using a translation reference, except reference_selected, a diagnostic upper comparison.",scores=summary,rows=rows),ensure_ascii=False,indent=2),encoding="utf8")
    print({k:round(x["chrf"],2) for k,x in summary["aligned"].items()},flush=True)

if __name__=="__main__":
    main()
