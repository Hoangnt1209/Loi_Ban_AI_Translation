"""Identify verified historical train rows in the cached parallel dialogue source."""
import csv
import hashlib
import io
import json
from pathlib import Path

from rapidfuzz import fuzz, process
from audit_scenes import source_strings
from audit_train_conflicts import HERE, PACKAGE, oriented
from paired_diagnostic import spoken_text
from screen_tuyenquang_dialogues import cases
import tempfile


def exclusion_strings():
    held=set()
    files=set()
    for pattern in ("*dev*.jsonl","*test*.jsonl","*val*.jsonl","*holdout*.jsonl"):
        files.update(PACKAGE.glob("data*/"+pattern))
    for p in files:
        for line in p.read_bytes().splitlines():
            held.update(spoken_text(v) for v in source_strings(json.loads(line)))
    split=json.loads((PACKAGE/"sailor2_balanced_2k/vov4_article_holdout.json").read_bytes())
    held_ids=set(split["dev"]["pair_ids"]+split["test"]["pair_ids"])
    for line in (PACKAGE/"data_corpus_30k_service/pairs.jsonl").read_bytes().splitlines():
        r=json.loads(line)
        if r["pair_id"] in held_ids:
            held.update(spoken_text(r[k]) for k in ("vi","mvn"))
    for line in (HERE/"sailor2_calendar_trial/ambiguous_archive_snapshot.jsonl").read_bytes().splitlines():
        r=json.loads(line)
        held.update(spoken_text(r[k]) for k in ("vi","mvn"))
    for path in (HERE/"daily_qa_round/results.json",HERE/"sailor2_bilingual_contrasts/project.json"):
        for r in json.loads(path.read_bytes())["cases"]:
            held.update(spoken_text(r[k]) for k in ("input","reference"))
    for r in cases(Path(tempfile.gettempdir())/"monglink-tuyenquang444.html"):
        held.update(spoken_text(r[k]) for k in ("input","reference"))
    for r in [*json.loads((HERE.parent/"hmong_recording_kit/remote/deck.json").read_bytes())["prompts"],
              *json.loads((HERE/"dialogue_probes.json").read_bytes())]:
        held.update(spoken_text(r[k]) for k in ("vi","mvn") if r.get(k))
    return held,files


def main():
    inv=json.loads((HERE/"stage1_thaikami_inventory.json").read_bytes())
    raw=(HERE/".thaikami_cache.csv").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==inv["source_sha256"]
    published=list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    train_path=PACKAGE/"data_v3_3/train_v3_3.jsonl"
    historical={}
    for n,line in enumerate(train_path.read_bytes().splitlines(),1):
        for direction,source,target in oriented(json.loads(line)):
            a,b=(source,target) if direction=="vi_to_mvn" else (target,source)
            historical.setdefault((spoken_text(a),spoken_text(b)),n)
    held,files=exclusion_strings()
    used=set()
    for line in (HERE/"sailor2_source_dialogue/train.jsonl").read_bytes().splitlines():
        r=json.loads(line)
        used.update(spoken_text(v) for v in source_strings(r))
    held.discard("")
    prior=list(used|held)
    pool=[]
    for i in sorted(set(inv["source_record_ids"])):
        item=published[i-1]
        for a,b in (("src","tgt"),("tgt","src")):
            vi,mvn=item[a].strip(),item[b].strip()
            key=spoken_text(vi),spoken_text(mvn)
            if key not in historical or any(process.extractOne(s,prior,scorer=fuzz.ratio,score_cutoff=87) for s in key):
                continue
            pool.append(dict(source_record=i,train_line=historical[key],vi=vi,mvn=mvn))
            prior.extend(key)
            break
    dest=HERE/"sailor2_archived_dialogue"
    dest.mkdir(exist_ok=True)
    (dest/"candidate_pool.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in pool),encoding="utf8")
    (dest/"inventory.json").write_text(json.dumps(dict(source=inv["source"],source_sha256=inv["source_sha256"],
        train_file=str(train_path.relative_to(HERE.parent)),held_files=sorted(str(x.relative_to(HERE.parent)) for x in files),
        held_strings=len(held),prior_strings=len(used),pool=len(pool)),indent=2),encoding="utf8")
    if (dest/"new_turns.jsonl").exists():
        parents={r["source_record"]:r for r in map(json.loads,(dest/"train_additions.jsonl").read_bytes().splitlines())}
        checked=sorted(used|held|{spoken_text(r[k]) for r in parents.values() for k in ("vi","mvn")})
        accepted=[]
        queue=[]
        for line in (dest/"new_turns.jsonl").read_bytes().splitlines():
            r=json.loads(line)
            support=[parents[i] for i in r["source_records"]]
            keys=[spoken_text(r[k]) for k in ("vi","mvn")]
            nearest=[process.extractOne(s,checked,scorer=fuzz.ratio) for s in keys]
            item=dict(r,pair_id=f"archived-syn-{r['dialogue']}-{r['turn']}",source=inv["source"],support=support,
                      synthetic=True,human_reviewed=False,split="train",review="assistant source comparison",
                      max_similarity=[round(match[1],2) for match in nearest])
            if max(item["max_similarity"])>=87 or r["dialogue"]=="river":
                item["review"]="withheld: near duplicate or uncertain aspect/subject"
                queue.append(item)
            else:
                accepted.append(item)
                checked.extend(keys)
        for filename,items in (("synthetic_train.jsonl",accepted),("synthetic_review.jsonl",queue)):
            (dest/filename).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in items),encoding="utf8")
        print("synthetic accepted",len(accepted),"queue",len(queue))
    print(len(pool),len(held))


if __name__=="__main__":
    main()
