"""Compare the verified-base LoRAs on the same filtered written dialogue references."""
import argparse
import hashlib
import json
from pathlib import Path

from peft import PeftModel
from stage1_published_base import HERE, AutoTokenizer, load_base, read, scores, summarize, system_prompt, torch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("adapters", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    blocked = set(read(HERE / "stage1_text_control.json")["excluded_ids"])
    records = []
    templates = {}
    for lang, rows in read(HERE / "piper_scenes.json")["rows"].items():
        dst = "mvn" if lang == "vi" else "vi"
        direction = f"{lang}_to_{dst}"
        instruction = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if lang == "vi"
                       else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
        templates[direction] = f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instruction}\n"
        for row in rows:
            if row["id"] not in blocked:
                records.append(dict(id=row["id"], group=direction, direction=direction,
                                    input=row["transcript"], reference=row["translation_reference"]))
    results = {}
    for adapter in args.adapters:
        base = Path(read(adapter / "adapter_config.json")["base_model_name_or_path"])
        tokenizer = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
        tokenizer.pad_token = tokenizer.pad_token or tokenizer.eos_token
        model = PeftModel.from_pretrained(load_base(base), adapter, local_files_only=True)
        summarize(model, tokenizer, templates, records, adapter.name)
        results[adapter.name] = dict(scores=scores(records, adapter.name),
                                     sha256=hashlib.sha256((adapter / "adapter_model.safetensors").read_bytes()).hexdigest())
        del model
        torch.cuda.empty_cache()
    report = dict(scope="BF16, written regression. Same prompt and decoding as article validation. "
                        "Locally unreviewed references, not a final test.", results=results, rows=records)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
