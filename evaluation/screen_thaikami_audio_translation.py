"""Verify the archive's machine transcripts against historical train and published VI labels."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import pyarrow.parquet as pq
from rapidfuzz import fuzz, process
from audit_train_conflicts import oriented
from screen_archived_dialogue_train import HERE, PACKAGE, exclusion_strings, spoken_text


def main():
    revision = "99e55a3799feb6ae546cbf48d2db5757a3cae3df"
    source = Path.home()/".cache/huggingface/hub/datasets--ThaiKami--hmong-vn-audio/snapshots"/revision/"data/train-00000-of-00001.parquet"
    audio_ids = defaultdict(list)
    for r in pq.read_table(source,columns=["text","audio_name"]).to_pylist():
        audio_ids[r["text"]].append(r["audio_name"])
    archive = PACKAGE/"data_v3_3/raw_crawled/thaikami_asr_vi.jsonl"
    historical = PACKAGE/"data_v3_3/train_v3_3.jsonl"
    origins = {}
    for i,line in enumerate(historical.read_bytes().splitlines(),1):
        for direction,x,y in oriented(json.loads(line)):
            if direction=="mvn_to_vi":
                origins.setdefault((spoken_text(x),spoken_text(y)),i)
    held,_ = exclusion_strings()
    # Restrict the training candidates to previously seen training examples, excluding
    # overlaps with development/regression and already allocated training dialogues.
    for path in (HERE/"sailor2_source_dialogue/train.jsonl",HERE/"sailor2_source_dialogue/date_source_train.jsonl",
                 HERE/"sailor2_archived_dialogue/train_additions.jsonl",HERE/"sailor2_archived_dialogue/synthetic_train.jsonl"):
        for line in path.read_bytes().splitlines():
            r=json.loads(line)
            held.update(spoken_text(r[k]) for k in ("vi","mvn"))
    prior=sorted(held-{""})
    out=[]
    reasons=Counter()
    for n,line in enumerate(archive.read_bytes().splitlines(),1):
        r=json.loads(line)
        keys=(spoken_text(r["mvn"]),spoken_text(r["vi"]))
        if len(audio_ids[r["vi"]])!=1:
            reasons["published_label_ambiguous_or_absent"]+=1
        elif keys not in origins:
            reasons["no_historical_mvn_to_vi_train_match"]+=1
        elif min(len(k.split()) for k in keys)<3:
            reasons["short_fragment"]+=1
        elif any(process.extractOne(k,prior,scorer=fuzz.ratio,score_cutoff=87) for k in keys):
            reasons["similar_to_exclusion_or_accepted_text"]+=1
        else:
            out.append(dict(pair_id=f"thaikami-asr-{n}",direction="mvn_to_vi",source=r["mvn"],
                            target=r["vi"],archive_line=n,historical_train_line=origins[keys],
                            audio_name=audio_ids[r["vi"]][0],dataset_revision=revision,
                            input_origin="archived Zipformer automatic transcript",target_origin="published Vietnamese label",
                            human_reviewed=False,split="historical_train",synthetic=False))
            prior.extend(keys)
    dest=HERE/"sailor2_acoustic_input"
    dest.mkdir(exist_ok=True)
    (dest/"candidates.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in out),encoding="utf8")
    audit=dict(dataset="ThaiKami/hmong-vn-audio",revision=revision,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
               archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),eligible=len(out),excluded=reasons,
               scope="Candidate inputs only. Machine transcripts must not be used as translation targets. Speaker/recording-session identities not documented.")
    (dest/"audit.json").write_text(json.dumps(audit,indent=2),encoding="utf8")
    print(len(out),reasons)


if __name__=="__main__":
    main()
