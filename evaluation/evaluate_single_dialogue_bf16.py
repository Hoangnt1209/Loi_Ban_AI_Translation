"""Compare BF16 checkpoints on development dialogue with exactly one request per batch."""
import argparse
import json
import tempfile
from pathlib import Path

from peft import PeftModel
from sailor2_candidate_coverage import prompt
from stage1_published_base import AutoTokenizer, load_base, scores, torch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("control", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    def cases(folder):
        data = json.loads((folder / "epoch1.json").read_bytes())
        return [r for r in data["cases"] if r["group"].split("/")[0] in {"calendar","daily","service"}]
    control = cases(args.control)
    candidate = cases(args.candidate)
    fields = ("id","input","reference","group","direction")
    rows = [{k:r[k] for k in fields} for r in control]
    assert rows == [{k:r[k] for k in fields} for r in candidate]
    tokenizer = AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    eos = tokenizer.convert_tokens_to_ids("<|im_end|>")
    model = load_base(base)
    metrics = {}
    for label,folder in (("base",None),("control",args.control),("candidate",args.candidate)):
        if folder:
            model = PeftModel.from_pretrained(model,folder/"adapter_epoch1")
        model.eval()
        with torch.inference_mode():
            for row in rows:
                x = tokenizer(prompt(row["input"],row["direction"]),return_tensors="pt").to("cuda")
                tokens = model.generate(**x,max_new_tokens=160,do_sample=False,eos_token_id=eos,
                                        pad_token_id=tokenizer.pad_token_id)[0,x.input_ids.shape[1]:]
                row[label] = tokenizer.decode(tokens,skip_special_tokens=True).strip()
        metrics[label] = scores(rows,label)
        print(label,metrics[label],flush=True)
        if folder:
            model = model.unload()
    report = dict(scope="Previously observed development only. Same BF16 base, tokenizer and prompt; no padded co-batching.",
                  control=str(args.control),candidate=str(args.candidate),metrics=metrics,cases=rows)
    (args.candidate/"single_dialogue.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    main()
