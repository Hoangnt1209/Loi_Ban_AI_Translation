"""Vietnamese source paraphrases from training articles, with paired Qwen3 LoRA controls."""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path

import torch
from huggingface_hub import snapshot_download
from transformers import AutoTokenizer

from stage1_published_base import CORPUS, HERE, MANIFEST, ROOT, ReferenceIndex, fit, load_base, read
from evaluate_spelling_pilot_speech import evaluate, scores

REV = "70d244cc86ccca08cf5af4e1e306ecf908b1ad5e"
FOLDER = HERE / "text_only_qwen3"
SYSTEM = "Phiên dịch giữa tiếng Việt và tiếng Mông viết bằng Chữ Mông Việt Nam. Dịch sát nghĩa và tự nhiên. Chỉ trả về bản dịch."


def render(tok, system, user):
    return tok.apply_chat_template([dict(role="system", content=system), dict(role="user", content=user)],
                                   tokenize=False, add_generation_prompt=True, enable_thinking=False)


def write(name, data):
    (FOLDER / name).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")


def generate(model, tok, pairs, blocked):
    candidates = []
    rng = random.Random(42)
    sample = [r for r in pairs if 8 <= len(r["vi"].split()) <= 32]
    rng.shuffle(sample)
    instruction = ("Viết lại một câu tiếng Việt bằng cách diễn đạt khác, giữ nguyên người, hành động, "
                   "địa điểm, thời gian, số lượng, phủ định và mức độ chắc chắn. Chỉ trả về câu viết lại.")
    for start in range(0, min(40, len(sample)), 8):
        group = sample[start:start + 8]
        inp = tok([render(tok, instruction, r["vi"]) for r in group], return_tensors="pt", padding=True,
                  add_special_tokens=False).to(model.device)
        with torch.inference_mode():
            out = model.generate(**inp, do_sample=False, max_new_tokens=100, pad_token_id=tok.pad_token_id)
        for row, ids in zip(group, out[:, inp.input_ids.shape[1]:]):
            vi = tok.decode(ids, skip_special_tokens=True).strip()
            filters = []
            if vi.casefold().strip(". ") == row["vi"].casefold().strip(". "):
                filters.append("copy")
            if re.findall(r"\d+", vi) != re.findall(r"\d+", row["vi"]):
                filters.append("digits")
            if not vi or "\n" in vi or len(ids) == 0:
                filters.append("format")
            if blocked.match(dict(vi=vi, mvn=row["mvn"])):
                filters.append("overlap")
            candidates.append(dict(id=row["pair_id"], article=row["ref_vov4_id"], original=row["vi"],
                                   synthetic=vi, target=row["mvn"], filters=filters))
    write("candidates.json", candidates)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["generate", "base", "control", "synthetic"])
    args = ap.parse_args()
    FOLDER.mkdir(exist_ok=True)
    checkpoint = snapshot_download("Qwen/Qwen3-1.7B", revision=REV, allow_patterns=["*.json","*.safetensors","*.txt","*.jinja"], local_files_only=True)
    model = load_base(checkpoint)
    assert model.num_parameters() < 2_000_000_000
    tok = AutoTokenizer.from_pretrained(checkpoint, local_files_only=True, padding_side="left")
    corpus = {r["pair_id"]: r for r in map(json.loads, CORPUS.read_text(encoding="utf8").splitlines())}
    pairs = [corpus[i] for i in read(HERE / "stage1_published_base.json")["training_pair_ids"]]
    m = read(MANIFEST)
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == m["source_sha256"]
    reserved = [corpus[i] for split in ("dev", "test") for i in m[split]["pair_ids"]]
    for r in read(ROOT / "hmong_recording_kit/remote/deck.json")["prompts"] + read(HERE / "dialogue_probes.json"):
        if r.get("vi") and r.get("mvn"):
            reserved.append(dict(pair_id=r["id"], vi=r["vi"], mvn=r["mvn"]))
    blocked = ReferenceIndex(reserved)
    if args.mode == "generate":
        generate(model, tok, pairs, blocked)
        return
    templates, train, cases = {}, [], []
    approved = set(read(FOLDER / "selected.json"))
    selected = [r for r in read(FOLDER / "candidates.json") if r["id"] in approved]
    assert selected and len(selected) == len(approved)
    for a,b,instruction in (("vi","mvn","Dịch sang tiếng Mông (Chữ Mông Việt Nam)."),
                            ("mvn","vi","Dịch sang tiếng Việt.")):
        direction = f"{a}_to_{b}"
        prefix, end = render(tok, SYSTEM, instruction + "\n{source}").split("{source}")
        templates[direction] = prefix
        suffix = end.removeprefix("<|im_end|>\n<|im_start|>assistant\n")
        assert suffix != end
        train.extend(dict(direction=direction, text=r[a], target=r[b]) for r in pairs)
        if a == "vi":
            for r in selected:
                assert not r["filters"] and r["id"] in {p["pair_id"] for p in pairs}
                assert (r["original"], r["target"]) == (corpus[r["id"]]["vi"], corpus[r["id"]]["mvn"])
                source = r["synthetic"] if args.mode == "synthetic" else r["original"]
                assert not blocked.match(dict(vi=source,mvn=r["target"]))
                train.append(dict(direction=direction,text=source,target=r["target"]))
        for i in m["dev"]["pair_ids"]:
            cases.append(dict(id=i,group="article/"+direction,direction=direction,input=corpus[i][a],reference=corpus[i][b]))
        excluded = set(read(HERE / "stage1_text_control.json")["excluded_ids"])
        for r in read(HERE / "piper_scenes.json")["rows"][a]:
            if r["id"] not in excluded:
                cases.append(dict(id=r["id"],group="conversation/"+direction,direction=direction,
                                  input=r["transcript"],reference=r["translation_reference"]))
    order = list(range(len(train)))*3
    random.Random(42).shuffle(order)
    torch.manual_seed(42)
    if args.mode != "base":
        model = fit(model,tok,templates,train,order,learning_rate=0.0002,assistant_prefix=suffix)
    for direction,prefix in templates.items():
        evaluate(model,tok,prefix,[c for c in cases if c["direction"]==direction],"out",assistant_prefix=suffix)
    trained = args.mode != "base"
    write(args.mode+".json",dict(revision=REV,training_rows=len(train) if trained else 0,epochs=3 if trained else 0,selected_ids=sorted(approved) if trained else [],
                                 scores=scores(cases,"out"),cases=cases))
    if trained:
        model.save_pretrained(FOLDER / ("adapter_"+args.mode))
    print(args.mode,scores(cases,"out"),flush=True)


if __name__=="__main__":
    main()
