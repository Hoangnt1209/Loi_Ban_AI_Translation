"""Isolate date handling by removing sentence context from calendar development probes."""
import argparse
import json
import random
import re
import tempfile
from pathlib import Path

from peft import PeftModel
from stage1_published_base import AutoTokenizer, load_base, system_prompt, torch


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir",type=Path,default=Path(__file__).parent/"sailor2_source_dialogue")
    parser.add_argument("--train-file",type=Path)
    args=parser.parse_args()
    folder=args.run_dir
    cases = json.loads((folder / "epoch1.json").read_bytes())["cases"]
    rows = [dict(id=r["id"], direction=r["direction"], date=r["date"],
                 project_in_sentence=r["project"], epoch1_in_sentence=r["epoch1"])
            for r in cases if r.get("date")]
    seen = set()
    for line in (args.train_file or folder / "train.jsonl").read_bytes().splitlines():
        pair = json.loads(line)
        for lang in ("vi","mvn"):
            seen.update((int(d), int(m)) for d,m in re.findall(r"\b(\d{1,2})/(\d{1,2})\b", pair[lang]))
    seen.update(tuple(map(int,r["date"].split("/"))) for r in rows)
    rng = random.Random(42)
    for label, days in [("both_at_most_12", range(1,13)), ("day_over_12",range(13,29))]:
        pool = [(d,m) for d in days for m in range(1,13) if d != m and (d,m) not in seen]
        for d,m in rng.sample(pool,8):
            for direction in ("vi_to_mvn","mvn_to_vi"):
                rows.append(dict(id=f"numeric-{d}-{m}",direction=direction,date=f"{d}/{m}",group=label))
                cue = "Hnuz" if direction == "mvn_to_vi" else "Ngày"
                rows.append(dict(id=f"date-cue-{d}-{m}", direction=direction, date=f"{d}/{m}",
                                 group=label, probe_input=f"{cue} {d}/{m}"))
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    model = load_base(base)
    for arm in ["project", "epoch1"]:
        if arm == "epoch1":
            model = PeftModel.from_pretrained(model, folder / "adapter_epoch1")
        model.eval()
        prompts = []
        for r in rows:
            direction = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"
                         if r["direction"] == "vi_to_mvn" else
                         "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
            source = r.get("probe_input",r["date"])
            prompts.append(f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{direction}\n{source}<|im_end|>\n<|im_start|>assistant\n")
        texts = []
        for offset in range(0,len(prompts),8):
            x = tok(prompts[offset:offset+8], padding=True, return_tensors="pt").to("cuda")
            with torch.inference_mode():
                y = model.generate(**x, do_sample=False, max_new_tokens=160,
                                   eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),
                                   pad_token_id=tok.pad_token_id)
            texts.extend(tok.batch_decode(y[:, x.input_ids.shape[1]:], skip_special_tokens=True))
        for r, t in zip(rows, texts, strict=True):
            r[arm+"_isolated"] = t.strip()
    output = dict(scope="Development ablation. A bare numeric input can be ambiguous. "
                        "Literal preservation is reported separately from semantic date accuracy.", rows=rows)
    (folder / "date_context_probe.json").write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
