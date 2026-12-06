"""Trace individually inspected reversed/monolingual examples to historical training files."""
import json
from audit_train_conflicts import HERE, PACKAGE, oriented
from paired_diagnostic import spoken_text


def main():
    folder=HERE/"sailor2_archived_dialogue"
    reviewed={1310,1341,1361,1372,1442,1443,1446,1449,1458,1469,1476,1478,1510,1578,1603,3695,3875,4111,5245,5623}
    mono={1365,1366}
    pool=[json.loads(line) for line in (folder/"candidate_pool.jsonl").read_bytes().splitlines()]
    flagged={(spoken_text(r["vi"]),spoken_text(r["mvn"])):r["source_record"] for r in pool if r["source_record"] in reviewed|mono}
    assert len(flagged)==len(reviewed|mono)
    accepted={json.loads(line)["source_record"] for line in (folder/"train_additions.jsonl").read_bytes().splitlines()}
    assert not accepted.intersection(reviewed|mono)
    audit={}
    for version in ("v3_1","v3_3","v3_7","v3_8"):
        file=PACKAGE/f"data_{version}"/f"train_{version}.jsonl"
        matches=[]
        for n,line in enumerate(file.read_bytes().splitlines(),1):
            for d,s,t in oriented(json.loads(line)):
                a,b=(s,t) if d=="vi_to_mvn" else (t,s)
                k=(spoken_text(a),spoken_text(b))
                if k in flagged:
                    i=flagged[k]
                    matches.append(dict(train_line=n,source_record=i,direction=d,issue="same_language" if i in mono else "reversed_language"))
        audit[version]=dict(n_matched_examples=len(matches),distinct_source_records=len({m["source_record"] for m in matches}),rows=matches)
    (folder/"historical_direction_audit.json").write_text(json.dumps(dict(
        scope="Exact normalized matches to manually inspected historical records. Minimum observed counts, not a corpus-wide error rate. Some reversed Hmong entries are RPA.",
        records=sorted(reviewed|mono),historical_train=audit),indent=2),encoding="utf8")
    print({k:(v["n_matched_examples"],v["distinct_source_records"]) for k,v in audit.items()})

if __name__=="__main__":
    main()
