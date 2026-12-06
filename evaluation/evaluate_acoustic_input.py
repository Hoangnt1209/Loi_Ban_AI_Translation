"""Measure the one-way noisy-input curriculum with fixed transcriptions and decoding."""
import json
import tempfile
from pathlib import Path

from peft import PeftModel
from paired_diagnostic import CHRF
from stage1_published_base import HERE, AutoTokenizer, load_base, read, system_prompt, torch


@torch.inference_mode()
def main():
    groups = {}
    for file in ("no_hotwords_scenes","no_hotwords_broadcast"):
        panel=read(HERE/(file+".json"))
        assert not panel["mvn_hotwords"]
        for group in (("vi","mvn") if file=="no_hotwords_scenes" else ("VOV4",)):
            data=panel["rows"][group]
            assert data and all(r["translation_reference"].strip() for r in data)
            groups[group]=data
    base=Path(tempfile.gettempdir())/"monglink-sailor2-attention-blend-hf"
    model=load_base(base).eval()
    tok=AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    tok.pad_token=tok.pad_token or tok.eos_token
    system=system_prompt()
    eos=tok.convert_tokens_to_ids("<|im_end|>")
    rows=[]
    for group,data in groups.items():
        for r in data:
            rows.append(dict(group=group,id=r["id"],lang=r["lang"],audio_sha256=r["sha256"],reference=r["translation_reference"],gold=r["transcript"],asr=r["asr"]))
    report=dict(scope="Historical development. VOV4 real audio with historical exposure possible. vi/mvn panels are Piper synthetic. Fixed no-hotword Zipformer outputs.",scores={},rows=rows)
    for label,adapter in [("project",None),("control",HERE/"sailor2_archived_dialogue/adapter_epoch1"),
                         ("augmented",HERE/"sailor2_acoustic_input/adapter_epoch1")]:
        if adapter:
            model=PeftModel.from_pretrained(model,adapter).eval()
        inputs=sorted({(r["lang"],r[k]) for r in rows for k in ("gold","asr")})
        cache={}
        for i in range(0,len(inputs),8):
            batch=inputs[i:i+8]
            prompts=[]
            for lang,text in batch:
                assert lang in {"mvn","vi"}
                title="Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if lang=="vi" else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
                prompts.append(f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{title}\n{text}<|im_end|>\n<|im_start|>assistant\n")
            x=tok(prompts,padding=True,return_tensors="pt").to(model.device)
            y=model.generate(**x,max_new_tokens=160,do_sample=False,eos_token_id=eos,pad_token_id=tok.pad_token_id)
            cache.update(zip(batch,[s.strip() for s in tok.batch_decode(y[:,x.input_ids.shape[1]:],skip_special_tokens=True)],strict=True))
        for r in rows:
            r[label]={k:cache[r["lang"],r[k]] for k in ("gold","asr")}
        metrics={}
        for group in groups:
            selected=[r for r in rows if r["group"]==group]
            metrics[group]=dict(n=len(selected),**{k:CHRF().corpus_score([r[label][k] for r in selected],[[r["reference"] for r in selected]]).score for k in ("gold","asr")})
        report["scores"][label]=metrics
        print(label,metrics,flush=True)
        (HERE/"sailor2_acoustic_input/audio_transfer.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        if adapter:
            model=model.unload()


if __name__=="__main__":
    main()
