"""Compare the app's attention-merge HF base to an adapter fitted on the released 48 text pairs."""
import csv
import json
import os
import random
import hashlib
from pathlib import Path
from stage1_published_base import HERE, PACKAGE, fit, load_base, AutoTokenizer, torch, system_prompt, read, scores, summarize

out = HERE / "daily_translation_48"
out.mkdir(exist_ok=True)
data = PACKAGE/"data_vov4_synthetic_text/train_pairs.jsonl"
pairs=list(map(json.loads,data.read_bytes().splitlines()))
assert len(pairs)==48 and all(r["split"]=="train" for r in pairs)
base=Path(os.environ["TEMP"])/"monglink-sailor2-attention-blend-hf"
tok=AutoTokenizer.from_pretrained(base,padding_side="left",local_files_only=True)
tok.pad_token=tok.pad_token or tok.eos_token
model=load_base(base)
panel=read(HERE/"piper_scenes.json")["rows"]
excluded=set(read(HERE/"stage1_text_control.json")["excluded_ids"])
training, cases, templates = [], [], {}
for src,dst,instruction in [("vi","mvn","Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"),("mvn","vi","Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")]:
    direction=src+"_to_"+dst
    templates[direction]=f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instruction}\n"
    training.extend(dict(text=r[src],target=r[dst],direction=direction) for r in pairs)
    for r in panel[src]:
        if r["id"] not in excluded:
            cases.append(dict(id=r["id"],scene=r["scene"],group=direction,direction=direction,input=r["transcript"],reference=r["translation_reference"],q8=r["from_transcript"]))
summarize(model,tok,templates,cases,"base")
order=list(range(len(training)))
random.Random(42).shuffle(order)
torch.manual_seed(42)
model=fit(model,tok,templates,training,order,learning_rate=2e-5)
summarize(model,tok,templates,cases,"candidate")
report=dict(base=str(base),data_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),epochs=1,lr=2e-5,seed=42,scope="Written development dialogue, provisional references, historical base exposure unknown.",scores={k:scores(cases,k) for k in ("q8","base","candidate")},rows=cases)
(out/"results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
with (out/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(cases[0]))
    writer.writeheader()
    writer.writerows(cases)
model.save_pretrained(out/"adapter")
