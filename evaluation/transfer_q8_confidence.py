"""Apply a threshold from archived project cases to a separate dialogue source."""
import json
import math
from pathlib import Path

from llama_cpp import Llama

from paired_diagnostic import ROOT, file_sha256, system_prompt
from screen_tuyenquang_dialogues import cases


def main():
    folder = Path(__file__).resolve().parent
    out = folder / "daily_qa_round"
    name = "hmong-sailor2-1b-attention-merge-q8_0.gguf"
    data = json.loads((folder / "stage1_confidence.json").read_bytes())[name]
    path = ROOT / "qwen25_hmong_mvn_package/models/gguf" / name
    assert file_sha256(path) == data["sha256"]
    calibration = sorted((r["mean_negative_logprob"] for r in data["rows"]), reverse=True)
    policies = {str(f): calibration[math.ceil(f * len(calibration)) - 1] for f in (0.2, 0.5)}
    model = Llama(model_path=str(path), n_ctx=1024, n_batch=256, n_threads=8, logits_all=True, verbose=False)
    rows = []
    for row in cases():
        if row["direction"] != "mvn_to_vi":
            continue
        prompt = (f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n"
                  f"Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:\n{row['input']}"
                  "<|im_end|>\n<|im_start|>assistant\n")
        answer = model(prompt, max_tokens=160, temperature=0, logprobs=1,
                       stop=["<|im_end|>", "<|endoftext|>"])["choices"][0]
        logs = answer["logprobs"]["token_logprobs"]
        assert logs and all(math.isfinite(v) for v in logs)
        score = -math.fsum(logs) / len(logs)
        rows.append(dict(id=row["id"], output=answer["text"].strip(), mean_negative_logprob=score))
    assert len(rows) == len({r["id"] for r in rows}) == 28
    (out / "tuyenquang_confidence.json").write_text(json.dumps(
        dict(model_sha256=data["sha256"], calibration_n=len(calibration), thresholds=policies, rows=rows),
        ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
