"""Translate each distinct acoustic hypothesis once with the pinned offline Q8."""
import json
from pathlib import Path

from paired_diagnostic import ROOT, Llama, file_sha256, read, system_prompt, translate

here = Path(__file__).resolve().parent
folder = here/"zipformer_article_curriculum/synthetic_calendar"
source = read(here/"additional_broadcast_dates_q8.json")
original = {r["id"]:r for r in source["rows"]}
panel = read(here/"no_hotwords_broadcast.json")
path = ROOT/"qwen25_hmong_mvn_package/models/gguf"/panel["gguf"]
assert file_sha256(path)==source["gguf_sha256"]==panel["gguf_sha256"]
model = Llama(model_path=str(path),n_threads=8,n_batch=256,n_ctx=1024,verbose=False)
cache = {}
rows = []
for arm,checkpoint in zip(("parent","control","dates"),read(folder/"broadcast.json")["checkpoints"],strict=True):
    assert {r["id"] for r in checkpoint["rows"]}==set(original)
    for r in checkpoint["rows"]:
        hyp = r["hypothesis"]
        if hyp not in cache:
            cache[hyp] = translate(model,system_prompt(),"mvn",hyp)
        rows.append(dict(arm=arm,id=r["id"],script=original[r["id"]]["script"],
                         from_script=original[r["id"]]["from_written"],asr=hyp,from_audio=cache[hyp]))
(folder/"broadcast_q8.json").write_text(json.dumps(dict(
    scope=source["scope"],gguf_sha256=source["gguf_sha256"],rows=rows),
    ensure_ascii=False,indent=2),encoding="utf8")
