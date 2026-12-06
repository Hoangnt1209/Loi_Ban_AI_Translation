"""Check model likelihood against previously annotated Vietnamese reference facts."""
import csv
import json
import math
from pathlib import Path

from llama_cpp import Llama
from sklearn.metrics import roc_auc_score

from paired_diagnostic import ROOT, file_sha256, system_prompt


def main():
    here = Path(__file__).resolve().parent
    with (here / "stage1_vi_fact_review.csv").open(encoding="utf-8-sig", newline="") as stream:
        facts = list(csv.reader(stream))[1:]
    report = {}
    for model_name, pred_col, verdict_col in [
        ("hmong-sailor2-1b-attention-merge-q8_0.gguf", 5, 6),
        ("hmong-sailor2-1b-v3.7-q8_0.gguf", 7, 8),
    ]:
        path = ROOT / "qwen25_hmong_mvn_package/models/gguf" / model_name
        cases = {}
        for row in facts:
            case = cases.setdefault(row[0], dict(id=row[0], source=row[3], expected_output=row[pred_col], error=False))
            case["error"] |= row[verdict_col] != "giữ"
        model = Llama(model_path=str(path), n_ctx=1024, n_batch=256, n_threads=8, logits_all=True, verbose=False)
        for c in cases.values():
            prompt = (f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n"
                      f"Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n{c['source']}"
                      "<|im_end|>\n<|im_start|>assistant\n")
            answer = model(prompt, max_tokens=160, temperature=0, logprobs=1, stop=["<|im_end|>", "<|endoftext|>"])["choices"][0]
            if answer["text"].strip() != c["expected_output"]:
                raise ValueError(f"Output differs from annotation: {model_name}/{c['id']}")
            logs = answer["logprobs"]["token_logprobs"]
            if not logs or not all(math.isfinite(v) for v in logs):
                raise ValueError(f"Missing token log probabilities: {c['id']}")
            c["mean_negative_logprob"] = -math.fsum(logs) / len(logs)
        rows = sorted(cases.values(), key=lambda c: (-c["mean_negative_logprob"], c["id"]))
        errors = sum(c["error"] for c in rows)
        policies = []
        for fraction in (0.2, 0.5):
            n = math.ceil(len(rows) * fraction)
            caught = sum(c["error"] for c in rows[:n])
            policies.append(dict(requested_fraction=fraction, held=n, caught=caught, missed=errors-caught,
                                 held_without_annotated_error=n-caught))
        report[model_name] = dict(sha256=file_sha256(path), n=len(rows), errors=errors, policies=policies,
                                  auroc=roc_auc_score([c["error"] for c in rows], [c["mean_negative_logprob"] for c in rows]), rows=rows)
        del model
    (here / "stage1_confidence.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print({k: (v["errors"], v["auroc"], v["policies"]) for k, v in report.items()})


if __name__ == "__main__":
    main()
