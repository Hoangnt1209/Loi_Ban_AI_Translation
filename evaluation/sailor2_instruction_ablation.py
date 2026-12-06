"""Evaluate fixed instruction ablations on paired development text and broadcast ASR."""
import json
import tempfile
from pathlib import Path
from sailor2_candidate_coverage import prompt
from stage1_published_base import HERE, AutoTokenizer, load_base, read, scores, system_prompt, torch


@torch.inference_mode()
def main():
    folder=HERE/"sailor2_instruction_ablation"
    folder.mkdir(exist_ok=True)
    full=system_prompt()
    head,separator,end=full.partition(" (công an,")
    assert separator and ")." in end
    systems=dict(current=full,without_examples=head+"."+end.split(").",1)[1],
                 short="Dịch trung thực giữa tiếng Việt và tiếng Mông viết bằng Chữ Mông Việt Nam. Chỉ trả về bản dịch.")
    original=read(HERE/"sailor2_archived_dialogue/project.json")
    rows=[{k:r[k] for k in ("id","group","direction","input","reference")} for r in original["cases"]]
    for r in read(HERE/"no_hotwords_broadcast.json")["rows"]["VOV4"]:
        rows.append(dict(id=r["id"],group="broadcast_audio/mvn_to_vi",direction="mvn_to_vi",input=r["asr"],reference=r["translation_reference"]))
    gate=read(HERE/"sailor2_archived_dialogue/manifest.json")
    (folder/"manifest.json").write_text(json.dumps(dict(systems=systems,gate=gate["gate"],calendar_gate=gate["extra_gate"],
            scope="One variable per comparison: system message. BF16, greedy, no application postprocessing. Development only."),ensure_ascii=False,indent=2),encoding="utf8")
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base).eval()
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    results={}
    for label,system in systems.items():
        for pos in range(0,len(rows),8):
            batch=rows[pos:pos+8]
            prompts=[prompt(r["input"],r["direction"]).replace(full,system,1) for r in batch]
            x=tok(prompts,padding=True,return_tensors="pt").to(model.device)
            out=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),pad_token_id=tok.pad_token_id)
            for r,t in zip(batch,tok.batch_decode(out[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                r[label]=t.strip()
        results[label]=scores(rows,label)
        print(label,{g:round(v["chrf"],2) for g,v in results[label].items()},flush=True)
        temp=folder/"results.tmp"
        temp.write_text(json.dumps(dict(scores=results,cases=rows),ensure_ascii=False,indent=2),encoding="utf8")
        temp.replace(folder/"results.json")

if __name__=="__main__":
    main()
