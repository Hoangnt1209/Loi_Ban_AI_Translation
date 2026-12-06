"""Recover parallel headlines and excerpts from previously aligned training articles."""
import json
from pathlib import Path

from rapidfuzz import fuzz, process
from screen_archived_dialogue_train import HERE, PACKAGE, exclusion_strings, spoken_text


def rows(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def main():
    provenance = json.loads((PACKAGE / "data_codex_vov4/source_provenance_review.json").read_bytes())
    alignments = {r["row"]: r for r in provenance["aligned_excerpts"]}
    seeds = rows(HERE / "sailor2_source_dialogue/train.jsonl")
    train = {}
    for row in seeds:
        if row.get("source") == "vov4_human_aligned":
            anchor = row["source_archive"].split("/")[-1]
            r = alignments[anchor]
            if len(r["vov4_vi_candidate_ids"]) == 1:
                train[str(r["vov4_mvn_id"])] = (str(r["vov4_vi_candidate_ids"][0]), anchor)
    split = json.loads((PACKAGE / "sailor2_balanced_2k/vov4_article_holdout.json").read_bytes())
    held = {str(a) for part in ("dev","test") for a in split[part]["article_ids"]}
    held_vi = {str(i) for r in alignments.values() if str(r["vov4_mvn_id"]) in held
               for i in r["vov4_vi_candidate_ids"]}
    excluded, _ = exclusion_strings()
    for r in [*seeds, *rows(HERE / "sailor2_archived_dialogue/train_additions.jsonl"),
              *rows(HERE / "sailor2_source_dialogue/date_source_train.jsonl"),
              *rows(PACKAGE / "data_corpus_30k_service/pairs.jsonl")]:
        excluded.update(spoken_text(r[k]) for k in ("vi","mvn"))
    excluded.discard("")
    existing = sorted(excluded)
    paths = [HERE.parent / "vov4_crawler/data/articles.jsonl",
             PACKAGE / "data_v3_3/raw_crawled/vov4_vi_articles.jsonl"]
    mong, viet = [{str(r["id"]):r for r in rows(path)} for path in paths]
    # Human-readable article/paragraph selectors for source data only.
    selections = [
        ("367230",0,"school"),("367271",0,"community"),("385710",0,"travel"),
        ("386339",7,"work"),("390698",0,"daily_life"),("414421",0,"calendar"),
        ("419496",0,"school"),("424480",0,"market"),("482193",0,"work"),
        ("528040",6,"travel"),("532490",0,"culture"),("407941",7,"recreation")]
    accepted, review = [], []
    for aid, idx, topic in selections:
        bid, anchor = train[aid]
        m, v = mong[aid], viet[bid]
        mt, vt = m["paragraphs"][idx], v["title"]
        vi_field = "title"
        ms = vs = 0
        if aid == "407941":
            ms = mt.index("zos muôx chôngz")
            mt = mt[ms:mt.index("…", ms)]
            para = v["paragraphs"][4]
            vs = para.index("Nếu đông")
            vt = para[vs:para.index(".",vs)+1]
            vi_field = "paragraphs[4]"
        item = dict(pair_id=f"vov4-context-{aid}-{idx}",vi=vt,mvn=mt,topic=topic,
                    source="archived VOV4 parallel article excerpts",anchor=anchor,
                    vi_article=bid,mvn_article=aid,vi_url=v["url"],mvn_url=m["url"],
                    vi_field=vi_field,mvn_field=f"paragraphs[{idx}]",vi_start=vs,mvn_start=ms,
                    synthetic=False,human_reviewed=False)
        keys = [spoken_text(s) for s in (vt,mt)]
        scores = [process.extractOne(k,existing,scorer=fuzz.ratio)[1] for k in keys]
        item["nearest_ratio"] = [round(s,2) for s in scores]
        overlaps = any(" "+k+" " in " "+e+" " for k in keys for e in existing)
        if aid in held or bid in held_vi or max(scores)>=87 or overlaps:
            item.update(split="excluded",review="article or text overlaps an existing partition")
            review.append(item)
        else:
            item.update(split="train",review="assistant compared archived text; local variety unverified")
            accepted.append(item)
            existing.extend(keys)
    dest = HERE / "sailor2_vov4_context"
    dest.mkdir(exist_ok=True)
    for name, data in [("train",accepted),("excluded",review)]:
        (dest / (name+".jsonl")).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in data),encoding="utf8")
    print("Accepted",len(accepted),"excluded",len(review))


if __name__=="__main__":
    main()

