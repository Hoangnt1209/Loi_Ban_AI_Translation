"""Trace unused historical train pairs to sentence spans on both publisher pages."""
import json
from collections import Counter
from rapidfuzz import fuzz,process
from mine_vov4_train_context import HERE,PACKAGE,rows,spoken_text,exclusion_strings


def main():
    sources=PACKAGE/"data_corpus_30k_service"
    train={r["pair_id"] for r in rows(sources/"train.jsonl")}
    corpus=rows(sources/"pairs.jsonl")
    aliases=json.loads((PACKAGE/"data_codex_vov4/source_provenance_review.json").read_bytes())["aligned_excerpts"]
    mapping={r["row"]:r for r in aliases}
    split=json.loads((PACKAGE/"sailor2_balanced_2k/vov4_article_holdout.json").read_bytes())
    held={str(a) for part in ("dev","test") for a in split[part]["article_ids"]}
    held.update(json.loads((HERE/"sailor2_target_dropout/manifest.json").read_bytes())["held_articles"])
    held.update(r["id"].split("_")[1] for r in json.loads((HERE/"no_hotwords_broadcast.json").read_bytes())["rows"]["VOV4"])
    held_vi={str(a) for r in aliases if str(r["vov4_mvn_id"]) in held for a in r["vov4_vi_candidate_ids"]}
    past,_=exclusion_strings()
    for p in ("sailor2_source_dialogue/train.jsonl","sailor2_source_dialogue/date_source_train.jsonl","sailor2_archived_dialogue/train_additions.jsonl","sailor2_vov4_context/train.jsonl"):
        for r in rows(HERE/p):
            past.update(spoken_text(r[k]) for k in ("vi","mvn"))
    past=sorted(past-{""})
    docs=[]
    for file in (HERE.parent/"vov4_crawler/data/articles.jsonl",PACKAGE/"data_v3_3/raw_crawled/vov4_vi_articles.jsonl"):
        docs.append({str(r["id"]):r for r in rows(file)})
    def locate(doc,s):
        for i,p in enumerate([doc["title"],*doc["paragraphs"]]):
            off=(" "+spoken_text(p)+" ").find(" "+s+" ")
            if off>=0:
                return dict(field="title" if i==0 else f"paragraphs[{i-1}]",normalized_offset=off,url=doc["url"])
    output=[];counts=Counter()
    for r in corpus:
        if r["source"]!="vov4_human_aligned":continue
        anchor=r["source_archive"].split("/")[-1]
        m=mapping[anchor]
        aid=str(m["vov4_mvn_id"])
        peers=set(map(str,m["vov4_vi_candidate_ids"]))
        keys=[spoken_text(r[k]) for k in ("mvn","vi")]
        if r["pair_id"] not in train or aid in held or peers & held_vi:
            counts["excluded_article_or_split"]+=1
            continue
        if any(process.extractOne(k,past,scorer=fuzz.ratio,score_cutoff=87) for k in keys):
            counts["existing_or_near_duplicate"]+=1
            continue
        mong=locate(docs[0][aid],keys[0]) if aid in docs[0] else None
        vi=[(i,locate(docs[1][i],keys[1])) for i in sorted(peers) if i in docs[1]]
        vi=[(i,v) for i,v in vi if v is not None]
        if not mong or len(vi)!=1:
            counts["no_unique_two_sided_match"]+=1
            continue
        bid,v=vi[0]
        output.append(dict(r,mvn_article=aid,vi_article=bid,mvn_locator=mong,vi_locator=v,split="historical_train",synthetic=False,human_reviewed=False,review="both normalized spans traced; semantic check pending"))
        past.extend(keys)
    folder=HERE/"sailor2_parallel_archive"
    folder.mkdir(exist_ok=True)
    (folder/"candidates.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in output),encoding="utf8")
    (folder/"audit.json").write_text(json.dumps(dict(total=len(corpus),historical_source_counts=Counter(r["source"] for r in corpus),article_pairs_screened=sum(counts.values())+len(output),eligible=len(output),excluded=counts),indent=2),encoding="utf8")
    print(len(output),counts)


if __name__=="__main__":
    main()
