"""Development-only test of punctuation sensitivity in full translation context."""
import json
import re
import tempfile
from pathlib import Path

from peft import PeftModel
from sailor2_candidate_coverage import prompt
from stage1_published_base import AutoTokenizer, load_base, torch
import hashlib


def main():
    folder = Path(__file__).resolve().parent / "sailor2_date_provenance"
    report = json.loads((folder / "epoch1.json").read_bytes())
    cases = [r for r in report["cases"] if r["group"].startswith("calendar/")]
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    tokenizer = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
    tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
    model = load_base(base)
    rows = []
    for case in cases:
        for separator in ("/", "-"):
            source, count = re.subn(r"(?<=\d)/(?=\d)", separator, case["input"])
            assert count == 1
            rows.append(dict(id=case["id"], source=source, direction=case["direction"],
                             reference=case["reference"], separator=separator))
    prompts = [prompt(r["source"], r["direction"]) for r in rows]
    for r, value in zip(rows,prompts,strict=True):
        r["prompt_sha256"]=hashlib.sha256(value.encode("utf8")).hexdigest()
    for arm in ("project", "epoch1"):
        if arm == "epoch1":
            model = PeftModel.from_pretrained(model, folder / "adapter_epoch1")
        model.eval()
        for label,size in (("single",1),("batch",8),("single_repeat",1)):
            for offset in range(0,len(rows),size):
                batch = rows[offset:offset+size]
                encoded = tokenizer(prompts[offset:offset+size],padding=True,return_tensors="pt").to("cuda")
                with torch.inference_mode():
                    output = model.generate(**encoded,max_new_tokens=160,do_sample=False,
                                            eos_token_id=tokenizer.convert_tokens_to_ids("<|im_end|>"),
                                            pad_token_id=tokenizer.pad_token_id)
                for row,target in zip(batch,tokenizer.batch_decode(output[:,encoded.input_ids.shape[1]:],skip_special_tokens=True),strict=True):
                    row[arm+"_"+label]=target.strip()
    (folder/"separator_probe_controlled.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf8")


if __name__ == "__main__":
    main()
