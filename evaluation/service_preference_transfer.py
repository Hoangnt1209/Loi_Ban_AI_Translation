"""Score three BF16 arms on the same archived Tuyen Quang dialogue development panel."""
import json
import tempfile
import argparse
from pathlib import Path

from peft import PeftModel
from sacrebleu.metrics import CHRF
from screen_tuyenquang_dialogues import cases
from service_preference_probe import DATA, OUT
from stage1_published_base import AutoTokenizer, ReferenceIndex, load_base, system_prompt, torch


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archived-dialogue",action="store_true",help="Compare the public-dialogue trial with its SFT control.")
    parser.add_argument("--dialogue-curve",action="store_true",help="Check transfer of the three fixed narrow-domain checkpoints.")
    parser.add_argument("--parallel-archive",action="store_true",help="Check the dialogue baseline and the extra publisher-span trial with matched target dropout.")
    args=parser.parse_args()
    dest=OUT
    arms=[("installed_bf16",None),("sft",DATA/"adapter_epoch1"),("ranked",OUT/"adapter_epoch1")]
    archive=Path(tempfile.gettempdir())/"monglink-tuyenquang444.html"
    rows=cases(archive if archive.exists() else None)
    pairs=[json.loads(line) for line in (DATA/"train.jsonl").read_bytes().splitlines()]
    if args.archived_dialogue or args.parallel_archive:
        dest=DATA.parent/"sailor2_archived_dialogue"
        for path in (DATA/"date_source_train.jsonl", dest/"train_additions.jsonl"):
            pairs.extend(json.loads(line) for line in path.read_bytes().splitlines())
        arms=[("installed_bf16",None),("control",DATA.parent/"sailor2_dated_sources/adapter_epoch1"),
              ("more_dialogue",dest/"adapter_epoch1")]
        if args.parallel_archive:
            dest=DATA.parent/"sailor2_parallel_archive"
            pairs.extend(json.loads(line) for line in (dest/"train.jsonl").read_bytes().splitlines())
            arms=[("installed_bf16",None),("control_dropout",DATA.parent/"sailor2_target_dropout/adapter_epoch1"),
                  ("extra_publication",dest/"adapter_epoch1")]
    if args.dialogue_curve:
        dest=DATA.parent/"sailor2_dialogue_curve"
        pairs=[json.loads(line) for line in (DATA.parent/"sailor2_archived_dialogue/train_additions.jsonl").read_bytes().splitlines()]
        arms=[("installed_bf16",None)]+[(f"epoch{n}",dest/f"adapter_epoch{n}") for n in (2,6,12)]
    index=ReferenceIndex(pairs)
    excluded={r["id"] for r in rows if r["direction"]=="vi_to_mvn" and index.match(dict(vi=r["input"],mvn=r["reference"]))}
    rows=[r for r in rows if r["id"] not in excluded]
    assert rows
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    system=system_prompt()
    model=load_base(base)
    scores={}
    for name,adapter in arms:
        if adapter:
            model=PeftModel.from_pretrained(model,adapter)
        model.eval()
        for start in range(0,len(rows),8):
            batch=rows[start:start+8]
            prompts=[]
            for r in batch:
                direction=("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if r["direction"]=="vi_to_mvn" else
                           "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
                prompts.append(f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{direction}\n{r['input']}<|im_end|>\n<|im_start|>assistant\n")
            x=tok(prompts,padding=True,return_tensors="pt").to("cuda")
            with torch.inference_mode():
                y=model.generate(**x,do_sample=False,max_new_tokens=160,eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),pad_token_id=tok.pad_token_id)
            for r,t in zip(batch,tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                r[name]=t.strip()
        scores[name]={}
        for direction in ("vi_to_mvn","mvn_to_vi"):
            group=[r for r in rows if r["direction"]==direction]
            scores[name][direction]=CHRF().corpus_score([r[name] for r in group],[[r["reference"] for r in group]]).score
        if adapter:
            model=model.unload()
        print(name,scores[name],flush=True)
    for r in rows:
        del r["input"],r["reference"]
    (dest/"regional_transfer.json").write_text(json.dumps(dict(scope="Previously inspected textbook development panel, not a Cao Bang final test.",
            excluded_ids=sorted(excluded),n_each=len(rows)//2,scores=scores,rows=rows),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
