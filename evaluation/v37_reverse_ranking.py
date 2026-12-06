"""Choose between two decoded surfaces by scoring the original source in reverse."""
import hashlib
import json
import time
from collections import Counter

from stage1_published_base import scores, system_prompt
from v37_reference_choice import BASE, D, AutoTokenizer, load_base, score_tasks, torch


def main():
    source = (D/"v37_beam_trial.json").read_bytes()
    trial = json.loads(source)
    rows = trial["cases"]
    model = load_base(BASE).eval()
    tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    tok.pad_token = tok.pad_token or tok.eos_token
    eos = tok.convert_tokens_to_ids("<|im_end|>")
    start = time.perf_counter()
    tasks = []
    decisions = []
    for r in rows:
        d = dict(id=r["id"], group=r["group"], scores=[])
        decisions.append(d)
        if r["beam1"] == r["beam3"]:
            continue
        # The candidate is input to the reverse direction; the real user input is its target.
        instruction = ("Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:" if r["direction"] == "vi_to_mvn"
                       else "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):")
        target = tok.encode(r["input"], add_special_tokens=False) + [eos]
        for key in ("beam1", "beam3"):
            prompt = f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instruction}\n{r[key]}<|im_end|>\n<|im_start|>assistant\n"
            prefix = tok.encode(prompt, add_special_tokens=False)
            tasks.append((prefix+target,len(prefix),d))
    score_tasks(model,tok,tasks)
    torch.cuda.synchronize()
    elapsed = time.perf_counter()-start
    for r,d in zip(rows,decisions,strict=True):
        chosen = "beam1" if d["scores"] and d["scores"][0] > d["scores"][1] else "beam3"
        d["choice"] = chosen if d["scores"] else "identical"
        r["reverse_ranked"] = r[chosen]
    result = dict(input_sha256=hashlib.sha256(source).hexdigest(),
                  method="Source reconstruction, mean token log probability including EOS. Higher wins; ties use beam 3.",
                  seconds_scoring_cached_outputs=elapsed,choices=Counter(d["choice"] for d in decisions),
                  scores={k:scores(rows,k) for k in ("beam1","beam3","reverse_ranked")}, decisions=decisions)
    (D/"v37_reverse_ranking.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    print(result["choices"],elapsed,result["scores"]["reverse_ranked"])


if __name__ == "__main__":
    main()
