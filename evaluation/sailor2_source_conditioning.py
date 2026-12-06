"""Measure source sensitivity of reference vs baseline generations on the fixed dev panel."""
import hashlib
import json
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

from peft import PeftModel
from v37_reference_choice import AutoTokenizer, HERE, load_base, measure


def main():
    folder = HERE / "sailor2_token_contrasts"
    project = json.loads((folder / "project.json").read_bytes())
    groups = defaultdict(list)
    for row in project["cases"]:
        groups[row["group"]].append(row)
    probes = []
    for group, rows in sorted(groups.items()):
        ordered = sorted(rows,key=lambda r: hashlib.sha256(r["id"].encode()).digest())
        for i,orig in enumerate(ordered):
            if orig["reference"] == orig["project"]:
                continue
            other = ordered[(i+1)%len(ordered)]
            assert orig["input"] != other["input"]
            for kind, source in [("true",orig),("shuffled",other)]:
                probes.append(dict(orig,id=orig["id"]+"/"+kind,input=source["input"],source_id=source["id"]))
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    model = load_base(base).eval()
    tok = AutoTokenizer.from_pretrained(base,local_files_only=True)
    tok.pad_token = tok.pad_token or tok.eos_token
    report = dict(scope="Development only. Identical two target strings with true vs shuffled same-group source. Generated alternative is always the baseline translation. Exact-match targets excluded. This measures likelihood, not semantic correctness.")
    for name,adapter in [("project",None),("sequence_control",HERE/"sailor2_bilingual_contrasts/adapter_epoch1"),
                         ("token_contrasts",folder/"adapter_epoch1")]:
        if adapter:
            model = PeftModel.from_pretrained(model,adapter).eval()
        choices = measure(model,tok,[],probes,"project")["reference_vs_generated"]
        paired = []
        for i in range(0,len(choices),2):
            a,b = choices[i:i+2]
            margin = lambda x: x["scores"][0]-x["scores"][1]
            paired.append(dict(id=probes[i]["source_id"],other=probes[i+1]["source_id"],group=a["group"],
                               true_margin=margin(a),shuffled_margin=margin(b)))
        summary = {}
        for group in groups:
            rows = [p for p in paired if p["group"]==group]
            if rows:
                summary[group] = dict(n=len(rows),reference_wins=sum(p["true_margin"]>0 for p in rows),
                    source_increases_reference_margin=sum(p["true_margin"]>p["shuffled_margin"] for p in rows),
                    mean_margin_change=mean(p["true_margin"]-p["shuffled_margin"] for p in rows))
        report[name]=dict(summary=summary,rows=paired)
        if adapter:
            model=model.unload()
    (folder/"source_conditioning.json").write_text(json.dumps(report,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
