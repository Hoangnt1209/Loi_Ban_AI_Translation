"""Score the fixed development contrast panel after training, and apply the chrF gates."""
import json
import tempfile
from pathlib import Path

from peft import PeftModel
from v37_reference_choice import AutoTokenizer, HERE, contrasts, load_base, measure, system_prompt, torch


def main():
    folder = HERE / "sailor2_bilingual_contrasts"
    read = lambda name: json.loads((folder / name).read_bytes())
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf"
    model = load_base(base)
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True)
    tok.pad_token = tok.pad_token or tok.eos_token
    tok.padding_side = "left"
    probes = contrasts()
    baseline = read("project.json")["scores"]
    summary = {}
    authored = [json.loads(line) for line in (folder / "authored.jsonl").read_bytes().splitlines()]
    for name in ("project", "half", "epoch1"):
        if name != "project":
            model = PeftModel.from_pretrained(model, folder / ("adapter_" + name))
        model.eval()
        diagnostic = measure(model, tok, probes, [], name)
        for source, title in (("vi", "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"),
                              ("mvn", "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")):
            for start in range(0, len(authored), 5):
                batch = authored[start:start+5]
                prompts = [f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{title}\n{r[source]}<|im_end|>\n<|im_start|>assistant\n" for r in batch]
                x = tok(prompts, padding=True, return_tensors="pt").to(model.device)
                with torch.inference_mode():
                    y = model.generate(**x, do_sample=False, max_new_tokens=160,
                                       eos_token_id=tok.convert_tokens_to_ids("<|im_end|>"),
                                       pad_token_id=tok.pad_token_id)
                for r, t in zip(batch, tok.batch_decode(y[:, x.input_ids.shape[1]:],skip_special_tokens=True), strict=True):
                    r[name+"_from_"+source] = t.strip()
        (folder / ("development_contrasts_" + name + ".json")).write_text(
            json.dumps(diagnostic, indent=2), encoding="utf8")
        scores = read(name + ".json")["scores"]
        missed = [k for k,v in scores.items() if k.split("/")[0] in {"service","daily"}
                  and v["chrf"] < baseline[k]["chrf"] + int(k.startswith("service/"))]
        summary[name] = dict(scores=scores, failed_groups=missed if name != "project" else [],
                             development_contrast_counts=diagnostic["counts"])
        if name != "project":
            model = model.unload()
    summary["decision"] = ("Retain current deployment; neither candidate passes numerical gates." if
                           all(summary[k]["failed_groups"] for k in ("half","epoch1"))
                           else "Check critical errors and calendar translations before considering Q8.")
    (folder / "decision.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    (folder / "train_generations.json").write_text(json.dumps(authored, ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
