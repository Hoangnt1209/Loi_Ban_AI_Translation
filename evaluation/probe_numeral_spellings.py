"""Train-text spelling evidence and an isolated date spelling ablation on the deployment Q8."""
import json
import random
import re
from pathlib import Path

from audit_train_conflicts import PACKAGE, normalized, oriented
from paired_diagnostic import ROOT, Llama, file_sha256, read, system_prompt, translate
from probe_spelled_dates import NUMBERS


def main():
    here = Path(__file__).resolve().parent
    train = PACKAGE/"data_v3_8/train_v3_8.jsonl"
    variants = {20:("nênhk nkâuv","nênhk gâuv"),30:("pêz châus",)}
    evidence = {}
    for line,record in enumerate(map(json.loads,train.read_bytes().splitlines()),1):
        for direction,source,target in oriented(record):
            if direction!="vi_to_mvn":
                continue
            vi = normalized(source.split("\n",1)[0])
            mvn = normalized(target)
            for base,alternatives in variants.items():
                if not re.search(r"\b"+NUMBERS["vi"][base]+r"\b",vi):
                    continue
                for spelling in (NUMBERS["mvn"][base],*alternatives):
                    if re.search(r"\b"+spelling+r"\b",mvn):
                        evidence.setdefault(spelling,{}).setdefault((vi,mvn),line)
    panel = read(here/"no_hotwords_broadcast.json")
    gguf = PACKAGE/"models/gguf"/panel["gguf"]
    assert file_sha256(gguf)==panel["gguf_sha256"]
    llm = Llama(model_path=str(gguf),n_ctx=1024,n_threads=8,n_batch=256,verbose=False)
    months = list(range(1,13))
    random.Random(282).shuffle(months)
    rows = []
    digit_rows = []
    for day,month in zip(range(20,32),months,strict=True):
        if day==31 and month not in {1,3,5,7,8,10,12}:
            month=7
        if day>28 and month==2:
            month=5
        digits = f"hnuz {day}/{month}"
        digit_rows.append(dict(day=day,month=month,source=digits,
                               translation=translate(llm,system_prompt(),"mvn",digits)))
        base = day//10*10
        canonical = NUMBERS["mvn"][day]
        for spelling in (NUMBERS["mvn"][base],*variants[base]):
            if spelling!=NUMBERS["mvn"][base]:
                assert evidence.get(spelling)
            words = canonical.replace(NUMBERS["mvn"][base],spelling,1)
            prompt = "hnuz "+words+" hli "+NUMBERS["mvn"][month]
            rows.append(dict(day=day,month=month,spelling=spelling,source=prompt,
                             translation=translate(llm,system_prompt(),"mvn",prompt)))
    result = dict(scope="Development diagnostic, isolated dates; spelling variants observed in archived train pairs, no native verification. Same value and decoding within each comparison. No training or product rule.",train=str(train.relative_to(ROOT)),train_sha256=file_sha256(train),
                  evidence={s:dict(distinct_pairs=len(pairs),lines=list(pairs.values())) for s,pairs in evidence.items()},
                  gguf_sha256=panel["gguf_sha256"],rows=rows)
    (here/"numeral_spelling_probe.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    (here/"numeral_spelling_digits.json").write_text(json.dumps(dict(
        gguf_sha256=panel["gguf_sha256"],rows=digit_rows),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
