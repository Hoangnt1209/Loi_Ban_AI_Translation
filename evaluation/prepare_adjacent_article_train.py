"""Find contiguous, same-order train excerpts with literal spans on both publisher pages."""
import json
from collections import defaultdict
from itertools import permutations
from rapidfuzz import fuzz,process
from mine_vov4_train_context import HERE,PACKAGE,rows,spoken_text,exclusion_strings


def find_span(doc,left,right):
    for i,paragraph in enumerate(doc["paragraphs"]):
        # Whitespace differences across crawls are immaterial. Punctuation is kept verbatim.
        text=" ".join(paragraph.split())
        first=" ".join(left.split()).strip(" .,;:…")
        second=" ".join(right.split()).strip(" .,;:…")
        start=text.casefold().find(first.casefold())
        if start<0:continue
        end=start+len(first)
        pos=text.casefold().find(second.casefold(),end)
        if pos<0 or pos-end>6 or any(c.isalnum() for c in text[end:pos]):continue
        stop=pos+len(second)
        while stop<len(text) and text[stop] in ".!?…":stop+=1
        span=text[start:stop]
        if spoken_text(span)!=spoken_text(left+" "+right):continue
        return dict(paragraph=i,normalized_whitespace_offset=start,text=span,url=doc["url"])


def main():
    source=PACKAGE/"data_codex_vov4/source_provenance_review.json"
    mapping={r["row"]:r for r in json.loads(source.read_bytes())["aligned_excerpts"]}
    pairs=[r for r in rows(HERE/"sailor2_source_dialogue/train.jsonl") if r.get("source")=="vov4_human_aligned"]
    pairs+=rows(HERE/"sailor2_parallel_archive/train.jsonl")
    allowed=set(json.loads((HERE/"sailor2_parallel_archive/manifest.json").read_bytes())["pairs"])
    assert {r["pair_id"] for r in pairs}<=allowed
    docs=[{str(r["id"]):r for r in rows(p)} for p in (HERE.parent/"vov4_crawler/data/articles.jsonl",PACKAGE/"data_v3_3/raw_crawled/vov4_vi_articles.jsonl")]
    by_article=defaultdict(list)
    for r in pairs:
        m=mapping[r["source_archive"].split("/")[-1]]
        if len(m["vov4_vi_candidate_ids"])==1:
            by_article[(m["vov4_mvn_id"],m["vov4_vi_candidate_ids"][0])].append(r)
    held,_=exclusion_strings()
    known=sorted(held-{""})
    candidates=[]
    for (a,b),group in by_article.items():
        for l,r in permutations(group,2):
            if a not in docs[0] or b not in docs[1]:continue
            spans={k:find_span(doc,l[k],r[k]) for doc,k in [(docs[0][a],"mvn"),(docs[1][b],"vi")]}
            if not all(spans.values()):continue
            if any(process.extractOne(spoken_text(t),known,scorer=fuzz.ratio,score_cutoff=87) for t in [l["vi"],l["mvn"],r["vi"],r["mvn"],*(v["text"] for v in spans.values())]):continue
            candidates.append(dict(pair_id="contiguous-"+l["pair_id"]+"-"+r["pair_id"],vi=spans["vi"]["text"],mvn=spans["mvn"]["text"],parents=[l["pair_id"],r["pair_id"]],mvn_article=a,vi_article=b,spans=spans,split="train",synthetic=False,human_reviewed=False))
    out=HERE/"sailor2_contiguous"
    out.mkdir(exist_ok=True)
    (out/"candidate_spans.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in candidates),encoding="utf8")
    print(len(candidates),len({r["mvn_article"] for r in candidates}))


if __name__=="__main__":main()
