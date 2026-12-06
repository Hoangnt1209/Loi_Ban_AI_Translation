"""Measure changes in reference preference with the competing translation held fixed."""
import json
import statistics
import tempfile
from pathlib import Path

from peft import PeftModel
from service_preference_probe import DATA, OUT
from stage1_published_base import AutoTokenizer,load_base
from v37_reference_choice import measure


def main():
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True)
    tok.pad_token=tok.pad_token or tok.eos_token
    model=load_base(base)
    rows=[dict(id=r["pair_id"],input=r["mvn"],reference=r["reference"],direction="mvn_to_vi",group="reviewed_train",alternative=r["generated"])
          for r in map(json.loads,(OUT/"reviewed.jsonl").read_bytes().splitlines())]
    for r in json.loads((DATA/"epoch1.json").read_bytes())["cases"]:
        if r["group"]=="service/mvn_to_vi" and r["reference"]!=r["project"]:
            rows.append(dict(r,group="service_dev",alternative=r["project"]))
    report={}
    for name,adapter in [("installed_bf16",None),("sft",DATA/"adapter_epoch1"),("ranked",OUT/"adapter_epoch1")]:
        if adapter:
            model=PeftModel.from_pretrained(model,adapter)
        model.eval()
        choices=measure(model,tok,[],rows,"alternative")["reference_vs_generated"]
        metrics={}
        for group in ("reviewed_train","service_dev"):
            gaps=[a-b for r in choices if r["group"]==group for a,b in [r["scores"]]]
            metrics[group]=dict(total=len(gaps),reference_preferred=sum(g>0 for g in gaps),median_logprob_gap=statistics.median(gaps))
        report[name]=dict(metrics=metrics,rows=choices)
        print(name,metrics,flush=True)
        if adapter:
            model=model.unload()
    (OUT/"score_transfer.json").write_text(json.dumps(report,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
