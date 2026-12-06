"""Compare deterministic decoding widths on identical screened development panels."""
import json
import time
from pathlib import Path

from stage1_published_base import HERE, AutoTokenizer, load_base, read, scores, system_prompt, torch

D = HERE / "daily_qa_round"


def main():
    prior = read(D / "v37_bf16.json")
    mask = {r["id"]: r for r in read(D / "v37_regression_overlap.json")["rows"]}
    rows = [dict(id=r["id"], direction=r["direction"], group=mask[r["id"]]["group"]+"/"+r["direction"],
                 input=r["input"], reference=r["reference"]) for r in prior["cases"] if mask[r["id"]]["clean"]]
    base = Path(prior["base"])
    model = load_base(base).eval()
    tok = AutoTokenizer.from_pretrained(base, padding_side="left", local_files_only=True)
    tok.pad_token = tok.pad_token or tok.eos_token
    end = "<|im_end|>"
    options = dict(do_sample=False, max_new_tokens=80, use_cache=True, pad_token_id=tok.pad_token_id,
                   eos_token_id=tok.convert_tokens_to_ids(end))
    prompts = []
    for r in rows:
        instruction = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if r["direction"] == "vi_to_mvn"
                       else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
        prompts.append(f"<|im_start|>system\n{system_prompt()}{end}\n<|im_start|>user\n{instruction}\n{r['input']}{end}\n<|im_start|>assistant\n")
    report = dict(scope="BF16 GPU development only. Batch size four. Time includes tokenization and decoding. No phone timing.",
                  base=str(base), options=options, results={}, cases=rows)
    with torch.inference_mode():
        for width in (1, 3):
            key = f"beam{width}"
            # Warm each generation path before measuring it.
            warm = tok(prompts[:1], return_tensors="pt").to(model.device)
            model.generate(**warm, **(options | {"max_new_tokens": 2}), num_beams=width)
            torch.cuda.synchronize()
            start = time.perf_counter()
            for i in range(0,len(rows),4):
                batch = tok(prompts[i:i+4], padding=True, return_tensors="pt").to(model.device)
                output = model.generate(**batch, **options, num_beams=width)
                text = tok.batch_decode(output[:,batch.input_ids.shape[1]:], skip_special_tokens=True)
                for r, value in zip(rows[i:i+4], text, strict=True):
                    r[key] = value.strip()
            torch.cuda.synchronize()
            report["results"][key] = dict(seconds=time.perf_counter()-start, scores=scores(rows,key))
            (D/"v37_beam_trial.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
            print(key,report["results"][key],flush=True)


if __name__ == "__main__":
    main()
