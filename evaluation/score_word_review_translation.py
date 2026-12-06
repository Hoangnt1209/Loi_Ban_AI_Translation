"""Measure the consequence of asking for a repeat on flagged broadcast utterances."""
import json
from pathlib import Path
from sacrebleu.metrics import CHRF


def main():
    folder=Path(__file__).resolve().parent
    acoustic=json.loads((folder/"zipformer_word_confidence.json").read_bytes())
    paired=json.loads((folder/"asr_text_gap_q8.json").read_bytes())["groups"]["VOV4"]["rows"]
    by_id={r["id"]:r for r in acoustic["groups"]["paired_broadcast"]}
    rows=[]
    metric=CHRF()
    for r in paired:
        a=by_id[r["id"]]
        assert a["hypothesis"]==r["inputs"]["audio"] and a["audio_sha256"]==r["audio_sha256"]
        flags=[i for i,p in enumerate(a["probabilities"]) if p>=acoustic["threshold"]]
        rows.append(dict(id=r["id"],reference=r["reference"],from_audio=r["outputs"]["audio"],
                         from_normalized=r["outputs"]["normalized"],flag_indices=flags,
                         flagged_words=[a["words"][i] for i in flags],recognized=a["hypothesis"],
                         recognized_word_errors=sum(a["errors"]),deletions=a["deletions"]))
    summary={}
    for name,group in (("all",rows),("would_request_repeat",[r for r in rows if r["flag_indices"]]),
                        ("would_accept",[r for r in rows if not r["flag_indices"]])):
        summary[name]=dict(n=len(group),perfect_asr=sum(r["recognized_word_errors"]+r["deletions"]==0 for r in group),
                           **{k:metric.corpus_score([r[k] for r in group],[[r["reference"] for r in group]]).score if group else None
                              for k in ("from_normalized","from_audio")})
    (folder/"zipformer_word_review_translation.json").write_text(json.dumps(dict(
            scope="Simulated review on paired development broadcasts; no audio repeated and no corrected text assumed.",
            summary=summary,rows=rows),ensure_ascii=False,indent=2),encoding="utf8")
    print(summary)

if __name__=="__main__":
    main()
