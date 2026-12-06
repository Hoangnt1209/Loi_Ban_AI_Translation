"""Find likely reversed archive pairs for review using screened train text only."""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from audit_train_conflicts import PACKAGE, oriented
from paired_diagnostic import spoken_text


def main():
    root = Path(__file__).resolve().parent
    folder = root/"sailor2_direction_repair"
    train = []
    ids = set(json.loads((root/"sailor2_date_provenance/manifest.json").read_bytes())["pairs"])
    for path in ("sailor2_source_dialogue/train.jsonl","sailor2_source_dialogue/date_source_train.jsonl",
                 "sailor2_archived_dialogue/train_additions.jsonl","sailor2_parallel_archive/train.jsonl",
                 "sailor2_date_provenance/train.jsonl"):
        for line in (root/path).read_bytes().splitlines():
            row = json.loads(line)
            if row["pair_id"] in ids:
                train.append(row)
    assert len(train)==len(ids)==296
    model = make_pipeline(TfidfVectorizer(analyzer="char",ngram_range=(2,4),sublinear_tf=True),
                          LogisticRegression(C=10,max_iter=500))
    model.fit([spoken_text(r[k]) for r in train for k in ("vi","mvn")],[v for _ in train for v in (1,0)])
    archive = PACKAGE/"data_v3_3/train_v3_3.jsonl"
    pairs = {}
    for n,line in enumerate(archive.read_bytes().splitlines(),1):
        for direction,source,target in oriented(json.loads(line)):
            source = source.split("\nThuật ngữ tham khảo: ",1)[0]
            vi,mvn = (source,target) if direction=="vi_to_mvn" else (target,source)
            key = spoken_text(vi),spoken_text(mvn)
            if key not in pairs:
                pairs[key]=dict(archive_vi=vi,archive_mvn=mvn,first_train_line=n)
    keys=list(pairs)
    vi_scores=model.predict_proba([k[0] for k in keys])[:,1]
    mvn_scores=model.predict_proba([k[1] for k in keys])[:,1]
    flagged=[]
    for key,a,b in zip(keys,vi_scores,mvn_scores,strict=True):
        if a<=.20 and b>=.80:
            flagged.append(dict(pairs[key],prob_vi_in_declared_vi=round(float(a),4),
                                prob_vi_in_declared_mvn=round(float(b),4)))
    flagged.sort(key=lambda r:r["prob_vi_in_declared_vi"]-r["prob_vi_in_declared_mvn"])
    flagged_keys={(spoken_text(r["archive_vi"]),spoken_text(r["archive_mvn"])) for r in flagged}
    repaired=[json.loads(line) for line in (folder/"train.jsonl").read_bytes().splitlines()]
    hits=[r["pair_id"] for r in repaired if (spoken_text(r["mvn"]),spoken_text(r["vi"])) in flagged_keys]
    result=dict(archive=str(archive.relative_to(PACKAGE)),unique_pairs=len(keys),flagged=len(flagged),
                confirmed_nine_detected=hits,scope="Offline train-data triage. Values are classifier scores, not calibrated probabilities. Flags do not establish alignment, script or dialect; none automatically added to training.",rows=flagged)
    (folder/"archive_language_order_flags.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf8")
    print(len(keys),len(flagged),len(hits))


if __name__=="__main__":
    main()
