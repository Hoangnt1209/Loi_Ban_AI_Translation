"""Development-only contrastive reference scoring, with both source assignments."""
import json
import re
from collections import defaultdict

from peft import PeftModel
from stage1_published_base import HERE, PACKAGE, AutoTokenizer, load_base, read, system_prompt, torch

D = HERE / "daily_qa_round"
BASE = PACKAGE / "merged_sailor2_hmong_v3_7"


def contrasts():
    rows = {r["id"]: (r["input"], r["reference"]) for r in read(D/"v37_bf16.json")["cases"]
            if r["direction"] == "vi_to_mvn"}
    eligible = [r["id"] for r in read(D/"v37_regression_overlap.json")["rows"]
                if r["group"] == "validation" and r["clean"]]
    by_length = sorted(eligible, key=lambda k: (len(rows[k][0].split()), k))
    result = [("validation_other_sentence", a, b, rows[a], rows[b])
              for a, b in zip(by_length[::2], by_length[1::2])]
    for a,b in (("market-1","market-2"), ("route-1","route-2"), ("route-3","route-4")):
        result.append(("seen_minimal_pair", a, b, rows[a], rows[b]))
    numeral = re.compile(r"(?<!\w)\d+(?!\w)")
    for k in eligible:
        vi, mvn = rows[k]
        digits = numeral.findall(vi)
        if len(digits) == 1 and digits == numeral.findall(mvn):
            value = str(int(digits[0]) + 1)
            result.append(("synthetic_number", k, k+"+1", (vi,mvn),
                           (numeral.sub(value,vi), numeral.sub(value,mvn))))
    return result


@torch.inference_mode()
def measure(model, tokenizer, items, translations, arm):
    instructions = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):",
                    "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
    tasks = []
    output = []
    def encode_prompt(source, side):
        head = f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instructions[side]}\n{source}<|im_end|>\n<|im_start|>assistant\n"
        return tokenizer.encode(head, add_special_tokens=False)

    for kind, a, b, first, second in items:
        for side, direction in enumerate(("vi_to_mvn","mvn_to_vi")):
            result = dict(kind=kind, ids=[a,b], direction=direction, scores=[])
            output.append(result)
            for source in (first, second):
                prefix = encode_prompt(source[side], side)
                for target in (first, second):
                    tail = tokenizer.encode(target[1-side], add_special_tokens=False) + [tokenizer.convert_tokens_to_ids("<|im_end|>")]
                    tasks.append((prefix + tail,len(prefix),result))
    own_choices = []
    for r in translations:
        side = int(r["direction"] == "mvn_to_vi")
        prefix = encode_prompt(r["input"], side)
        result = dict(id=r["id"], direction=r["direction"], group=r["group"], scores=[])
        own_choices.append(result)
        for value in (r["reference"], r[arm]):
            tail = tokenizer.encode(value, add_special_tokens=False) + [tokenizer.convert_tokens_to_ids("<|im_end|>")]
            tasks.append((prefix + tail, len(prefix), result))
    score_tasks(model, tokenizer, tasks)
    counts = defaultdict(lambda: dict(pairs=0, both_correct=0, correct_choices=0))
    for r in output:
        aa, ab, ba, bb = r["scores"]
        c = counts[r["kind"]+"/"+r["direction"]]
        c["pairs"] += 1
        c["both_correct"] += int(aa>ab and bb>ba)
        c["correct_choices"] += int(aa>ab)+int(bb>ba)
    return dict(counts=dict(counts),rows=output,reference_vs_generated=own_choices)


@torch.inference_mode()
def score_tasks(model, tokenizer, tasks):
    for start in range(0,len(tasks),4):
        batch = tasks[start:start+4]
        width = max(len(ids) for ids,_,_ in batch)
        ids = torch.tensor([seq+[tokenizer.pad_token_id]*(width-len(seq)) for seq,_,_ in batch],device=model.device)
        mask = torch.tensor([[1]*len(seq)+[0]*(width-len(seq)) for seq,_,_ in batch],device=model.device)
        logits = model(input_ids=ids,attention_mask=mask,use_cache=False).logits
        for i,(seq,n,result) in enumerate(batch):
            nll = torch.nn.functional.cross_entropy(logits[i,n-1:len(seq)-1].float(),ids[i,n:len(seq)])
            result["scores"].append(-nll.item())


if __name__ == "__main__":
    model = load_base(BASE).eval()
    tok = AutoTokenizer.from_pretrained(BASE,local_files_only=True)
    tok.pad_token = tok.pad_token or tok.eos_token
    items = contrasts()
    clean = {r["id"] for r in read(D/"v37_regression_overlap.json")["rows"] if r["clean"]}
    translations = [r for r in read(D/"v37_bf16.json")["cases"] if r["id"] in clean]
    report = dict(scope="BF16 development diagnostic only. Mean target log probability including EOS. Two alternatives per source. Numerical variants are synthetic and not translations for training.")
    for arm in ("v37_base","v37_service"):
        if arm == "v37_service":
            model = PeftModel.from_pretrained(model,D/"adapter_v37_service").eval()
        report[arm] = measure(model,tok,items,translations,arm)
        print(arm,report[arm]["counts"],flush=True)
    (D/"v37_reference_choice.json").write_text(json.dumps(report,indent=2),encoding="utf8")
