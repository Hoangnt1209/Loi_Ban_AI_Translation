"""Bidirectional mT5-base adaptation on the audited dialogue and VOV4 train mixture.

Run with transformers 4.46.3 and a directory containing the pinned Google weights,
config.json and spiece.model. Keep the shared input matrix and separate LM head
from the publisher checkpoint when reloading mt5_base_blocks.safetensors.
"""
import argparse
import json
import random
from pathlib import Path

import sentencepiece as spm
import torch
from sacrebleu.metrics import CHRF
from safetensors.torch import save_file
from transformers import Adafactor, MT5ForConditionalGeneration

from audit_train_conflicts import PACKAGE, ROUND, eligible_pairs


def read(path):
    return json.loads(path.read_bytes())


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def pack(texts, tokenizer, padding):
    encoded = [tokenizer.encode(t) + [tokenizer.eos_id()] for t in texts]
    width = max(map(len, encoded))
    return torch.tensor([r + [padding] * (width-len(r)) for r in encoded], device="cuda")


def source_text(row):
    prefix = "vi-mvn: " if row["direction"] == "vi_to_mvn" else "mvn-vi: "
    return prefix + row["input"]


@torch.inference_mode()
def evaluate(model, tokenizer, cases, key):
    model.eval()
    for start in range(0, len(cases), 8):
        batch = cases[start:start+8]
        ids = pack([source_text(r) for r in batch],tokenizer,0)
        with torch.autocast("cuda",dtype=torch.bfloat16):
            output = model.generate(input_ids=ids,attention_mask=ids.ne(0),max_new_tokens=80,do_sample=False,num_beams=1)
        for row, tokens in zip(batch,output.tolist(),strict=True):
            row[key] = tokenizer.decode([t for t in tokens if 0 < t < tokenizer.get_piece_size() and t != tokenizer.eos_id()]).strip()
    metric = CHRF()
    summary = {}
    for group in sorted({r["group"] for r in cases}):
        rows = [r for r in cases if r["group"] == group]
        summary[group] = dict(n=len(rows),chrf=metric.corpus_score([r[key] for r in rows],[[r["reference"] for r in rows]]).score,
                              blank=sum(not r[key] for r in rows),exact_copy=sum(r[key]==r["input"] for r in rows))
    print(key,summary,flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("base",type=Path)
    args = parser.parse_args()
    tok = spm.SentencePieceProcessor(model_file=str(args.base/"spiece.model"))
    model = MT5ForConditionalGeneration.from_pretrained(args.base,local_files_only=True).to("cuda")
    # The publisher saved independent output and shared input matrices.
    assert not model.config.tie_word_embeddings and model.lm_head.weight.data_ptr() != model.shared.weight.data_ptr()
    model.shared.requires_grad_(False)
    model.lm_head.requires_grad_(False)
    baseline = read(ROUND/"v37_bf16.json")
    mask = {r["id"]:r for r in read(ROUND/"v37_regression_overlap.json")["rows"]}
    cases = [dict(id=r["id"],direction=r["direction"],group=mask[r["id"]]["group"]+"/"+r["direction"],
                  input=r["input"],reference=r["reference"],sailor_bf16=r["v37_base"]) for r in baseline["cases"] if mask[r["id"]]["clean"]]
    corpus = {r["pair_id"]:r for r in lines(PACKAGE/"data_corpus_30k_service/pairs.jsonl")}
    ids = read(ROUND/"v37_vov_replay_ids.json")
    pairs = eligible_pairs(lines(ROUND/"train_dialogues.jsonl")+2*lines(ROUND/"service_train.jsonl")+[corpus[k] for k in ids],
                           lines(ROUND/"ambiguous_archive_rows.jsonl"))
    train = [dict(input=r[a],reference=r[b],direction=a+"_to_"+b) for a,b in (("vi","mvn"),("mvn","vi")) for r in pairs]
    report = dict(revision=read(ROUND/"mt5_tokenizer_probe.json")["revision"],seed=42,lr=0.0005,epochs=4,
                  batch_size=4,pairs_with_repetition=len(pairs),unique_pairs=len({(r["vi"],r["mvn"]) for r in pairs}),
                  params=sum(p.numel() for p in model.parameters()),trainable=sum(p.numel() for p in model.parameters() if p.requires_grad),
                  scores={},cases=cases)
    path = ROUND/"mt5_base_trial.json"
    report["scores"]["before"] = evaluate(model,tok,cases,"before")
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    opt = Adafactor((p for p in model.parameters() if p.requires_grad),lr=report["lr"],scale_parameter=False,relative_step=False)
    rng = random.Random(42)
    torch.manual_seed(42)
    for epoch in range(report["epochs"]):
        model.train()
        rng.shuffle(train)
        for start in range(0,len(train),4):
            batch=train[start:start+4]
            src=pack([source_text(r) for r in batch],tok,0)
            tgt=pack([r["reference"] for r in batch],tok,-100)
            opt.zero_grad(set_to_none=True)
            with torch.autocast("cuda",dtype=torch.bfloat16):
                loss=model(input_ids=src,attention_mask=src.ne(0),labels=tgt,use_cache=False).loss
            if not loss.isfinite():
                raise RuntimeError(f"Nonfinite loss in epoch {epoch+1}")
            loss.backward()
            opt.step()
        print("epoch",epoch+1,"last_batch_loss",loss.item(),flush=True)
    report["scores"]["after"]=evaluate(model,tok,cases,"after")
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    save_file({k:v.detach().cpu().bfloat16().contiguous() for k,v in model.named_parameters() if v.requires_grad},
              str(ROUND/"mt5_base_blocks.safetensors"))


if __name__ == "__main__":
    main()
