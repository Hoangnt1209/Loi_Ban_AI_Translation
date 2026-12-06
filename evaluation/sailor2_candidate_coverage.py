"""Measure n-best coverage and reference-free inverse translation scoring on BF16."""
import json
import argparse
import tempfile
from pathlib import Path

from sacrebleu.metrics import CHRF
from stage1_published_base import HERE, AutoTokenizer, load_base, read, scores, system_prompt, torch
from v37_reference_choice import score_tasks


def prompt(text, direction):
    instruction = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if direction == "vi_to_mvn"
                   else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
    return f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instruction}\n{text}<|im_end|>\n<|im_start|>assistant\n"


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--regional",action="store_true",help="Repeat on the archived Tuyen Quang textbook development panel.")
    args = parser.parse_args()
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    source = HERE / "sailor2_bilingual_contrasts"
    rows = [dict(r) for r in read(source / "project.json")["cases"] if not r["group"].startswith("validation/")]
    for n, r in enumerate(read(source / "train_generations.json")):
        for a,b in (("vi","mvn"),("mvn","vi")):
            direction = a+"_to_"+b
            rows.append(dict(id=str(n), group="train/"+direction, input=r[a], reference=r[b],
                             direction=direction, project=r["project_from_"+a]))
    if args.regional:
        from screen_tuyenquang_dialogues import cases
        from stage1_published_base import ReferenceIndex
        earlier = read(HERE/"sailor2_service_preferences/regional_transfer.json")
        original = {(r["id"],r["direction"]):r["installed_bf16"] for r in earlier["rows"]}
        archived = Path(tempfile.gettempdir())/"monglink-tuyenquang444.html"
        train = [json.loads(line) for line in (HERE/"sailor2_source_dialogue/train.jsonl").read_bytes().splitlines()]
        index = ReferenceIndex(train)
        rows = []
        for r in cases(archived if archived.exists() else None):
            key = (r["id"],r["direction"])
            if key in original:
                if r["direction"]=="vi_to_mvn":
                    assert not index.match(dict(vi=r["input"],mvn=r["reference"]))
                rows.append(dict(r,group="regional/"+r["direction"],project=original[key]))
        assert len(rows)==len(original)
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    eos = tok.convert_tokens_to_ids("<|im_end|>")
    model = load_base(base).eval()
    metric = CHRF()
    for start in range(0,len(rows),4):
        batch = rows[start:start+4]
        x = tok([prompt(r["input"],r["direction"]) for r in batch],padding=True,return_tensors="pt").to(model.device)
        outputs = model.generate(**x,do_sample=False,num_beams=4,num_return_sequences=4,
                                 max_new_tokens=160,eos_token_id=eos,pad_token_id=tok.pad_token_id)
        text = tok.batch_decode(outputs[:,x.input_ids.shape[1]:], skip_special_tokens=True)
        tasks = []
        for i,r in enumerate(batch):
            r["beam"] = text[4*i].strip()
            candidates = list(dict.fromkeys([r["project"], *(s.strip() for s in text[4*i:4*i+4])]))
            r["candidates"] = candidates
            r["scores"] = []
            reverse = "mvn_to_vi" if r["direction"]=="vi_to_mvn" else "vi_to_mvn"
            target = tok.encode(r["input"],add_special_tokens=False)+[eos]
            for candidate in candidates:
                prefix = tok.encode(prompt(candidate,reverse),add_special_tokens=False)
                tasks.append((prefix+target,len(prefix),r))
        score_tasks(model,tok,tasks)
        for r in batch:
            r["inverse"] = r["candidates"][max(range(len(r["scores"])), key=r["scores"].__getitem__)]
            r["reference_selected"] = max(r["candidates"],key=lambda c: metric.sentence_score(c,[r["reference"]]).score)
    summary = {k:scores(rows,k) for k in ("project","beam","inverse","reference_selected")}
    if args.regional:
        for r in rows:
            del r["input"], r["reference"]
    path = HERE / ("sailor2_candidate_coverage_regional.json" if args.regional else "sailor2_candidate_coverage.json")
    path.write_text(json.dumps(dict(scope="Development and separately labeled train diagnostics. Reference-selected output uses the answer and only diagnoses candidate coverage.",
                                    scores=summary,rows=rows),indent=2,ensure_ascii=False),encoding="utf8")
    print(path, flush=True)


if __name__ == "__main__":
    main()
