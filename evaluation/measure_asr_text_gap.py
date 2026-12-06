"""Trace the Q8 translation gap through matched formatting and recognized-word controls."""
import hashlib
import json
from pathlib import Path
from collections import Counter

from paired_diagnostic import ROOT, Llama, CHRF, Levenshtein, file_sha256, read, spoken_text, system_prompt, translate


def main():
    here=Path(__file__).resolve().parent
    panels={}
    for name,groups in (("no_hotwords_broadcast",["VOV4"]),("no_hotwords_scenes",["mvn","vi"])):
        panel=read(here/(name+".json"))
        assert not panel["mvn_hotwords"]
        for group in groups:
            panels[group]=(panel,panel["rows"][group])
    system=system_prompt()
    path=ROOT/"qwen25_hmong_mvn_package/models/gguf"/panel["gguf"]
    digest=file_sha256(path)
    model=Llama(model_path=str(path),n_ctx=1024,n_threads=8,n_batch=256,verbose=False)
    cache={}
    metric=CHRF()
    report=dict(scope="Historical development audio. VOV4 real broadcasts; vi/mvn synthetic Piper dialogues. "
                      "Surface controls remove case and then punctuation incl. numeric separators, leaving spoken word order. "
                      "The residual normalized ASR gap includes reference transcription and number representation differences.",
                gguf_sha256=digest,groups={})
    for label,(panel,rows) in panels.items():
        assert panel["gguf_sha256"]==digest and panel["system_prompt_sha256"]==hashlib.sha256(system.encode()).hexdigest()
        out=[]
        for r in rows:
            # All inputs replay through one runtime, including the two historical endpoints.
            inputs=dict(gold=r["transcript"],lower=r["transcript"].lower(),normalized=spoken_text(r["transcript"]),
                        recognized_normalized=spoken_text(r["asr"]),audio=r["asr"])
            turns={}
            for key,value in inputs.items():
                pair=(r["lang"],value)
                if pair not in cache:
                    cache[pair]=translate(model,system,*pair)
                turns[key]=cache[pair]
            out.append(dict(id=r["id"],lang=r["lang"],audio_sha256=r["sha256"],reference=r["translation_reference"],
                            inputs=inputs,outputs=turns,word_edits=Levenshtein.distance(inputs["normalized"].split(),inputs["recognized_normalized"].split()),
                            historical_gold_reproduced=turns["gold"]==r["from_transcript"],
                            historical_audio_reproduced=turns["audio"]==r["from_audio"]))
        refs=[[r["reference"] for r in out]]
        scores={k:metric.corpus_score([r["outputs"][k] for r in out],refs).score for k in turns}
        report["groups"][label]=dict(n=len(out),chrf=scores,n_exact_words=sum(r["word_edits"]==0 for r in out),
                                     endpoint_matches=dict(Counter(k for r in out for k in
                                     ("historical_gold_reproduced","historical_audio_reproduced") if r[k])),rows=out)
        target=here/"asr_text_gap_q8.json"
        pending=target.with_suffix(".tmp")
        pending.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        pending.replace(target)
        print(label,scores,flush=True)


if __name__=="__main__":
    main()
