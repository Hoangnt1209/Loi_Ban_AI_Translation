"""Source-held development probe. Published paragraph/figure locators and fingerprints."""
import re,json,hashlib,concurrent.futures
from urllib.parse import urljoin
from pathlib import Path
import requests
from bs4 import BeautifulSoup
D=Path(__file__).resolve().parent/"daily_qa_round"
SOURCES=[
("community","publication","https://baosonla.vn/van-hoa-xa-hoi/ngay-hoi-van-hoa-the-thao-xa-muong-bam-nam-2026-2et9tzgOR.html","https://tm.baosonla.org.vn/xa-hoi/hnuz-nthuor-txux-chi-the-thao-xa-muong-bam-shong-2026-QwMhgDROg.html"),
("training","public_service","https://baosonla.vn/alo-114/huan-luyen-nghiep-vu-cho-luc-luong-pccc-va-cnch-co-so-cong-an-tinh-TnDYeaevg.html","https://tm.baosonla.org.vn/xa-hoi/choz-kria-tsur-ziv-uo-haux-luv-trau-tsongv-nenhs-tir-tar-tuo-hluor-touk-cuz-thiaz-paz-chouv-tiz-nenhs-co-so-cong-an-tinh-zmk5Ww6Dg.html"),
]
def fetch(url):
    resp=requests.get(url,timeout=25)
    resp.raise_for_status()
    h=BeautifulSoup(resp.content,"html.parser");body=h.select_one(".fulltext")
    assert body is not None
    out={}
    for i,p in enumerate(body.find_all('p')):
        if p.find_parent(['figure','table']):continue
        for j,s in enumerate(re.split(r'(?<=[.!?])\s+',p.get_text(' ',strip=True))):
            if s:out[f"p{i}s{j}"]=s
    for fig in body.select('figure'):
        img=fig.find('img');cap=fig.find('figcaption')
        if img and cap:
            path=img.get('data-src') or img.get('src','')
            key=path.split('?')[0].split('/')[-1]
            if key:out['img:'+key]=cap.get_text(' ',strip=True)
    return out
def pages():
    urls=[u for *_,v,m in SOURCES for u in (v,m)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:return dict(zip(urls,ex.map(fetch,urls)))
def raw_pairs(found):
    locators={"training":[("p1s0","p0s0"),("p1s1","p0s1"),("p2s1","p1s1")],
              "community":[("p1s0","p0s0"),("p2s0","p1s0"),("p3s1","p2s1")]}
    rows=[]
    for name,group,v,m in SOURCES:
        common=sorted(k for k in found[v].keys() & found[m].keys() if k.startswith("img:"))
        for n,(kv,km) in enumerate(locators[name]+[(k,k) for k in common]):
            vi,mvn=found[v][kv],found[m][km]
            if min(len(vi.split()),len(mvn.split()))<5:continue
            rows.append(dict(id=f"{name}-{n}",group=group,vi=vi,mvn=mvn,vi_url=v,mvn_url=m,vi_locator=kv,mvn_locator=km))
    return rows
def fingerprint(s):return hashlib.sha256(s.encode()).hexdigest()
def freeze():
    from audit_scenes import source_strings
    from paired_diagnostic import spoken_text
    from rapidfuzz import fuzz,process
    P=D.parents[1]/"qwen25_hmong_mvn_package"
    files=set(P.glob("data*/*train*.jsonl"))|set(P.glob("data_corpus*/pairs.jsonl"))|set(P.glob("data_codex_vov4/*batch*.jsonl"))|set(D.glob("*train*.jsonl"))
    fields=set()
    for path in files:
        for r in map(json.loads,path.read_bytes().splitlines()):
            fields.update(spoken_text(s) for s in source_strings(r))
    fields.discard("");fields=sorted(fields)
    keep=[];excluded=[]
    for r in raw_pairs(pages()):
        matches=[process.extractOne(spoken_text(r[k]),fields,scorer=fuzz.ratio,score_cutoff=87) for k in ("vi","mvn")]
        if any(matches):excluded.append(r["id"]);continue
        e={k:v for k,v in r.items() if k not in ("vi","mvn")}
        e.update(vi_sha=fingerprint(r["vi"]),mvn_sha=fingerprint(r["mvn"]));keep.append(e)
    manifest=dict(scope="Exploratory written publications, not everyday dialogue, regional validation, or final test. Alignment based on paired original images or manually selected sentence positions. Pretraining exposure unknown.",rows=keep,excluded=excluded,train_sources=[str(f.relative_to(D.parents[1])) for f in sorted(files)],screened_strings=len(fields))
    (D/"sonla_written_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf8")
    print(len(keep),len(excluded))
def cases():
    manifest=json.loads((D/"sonla_written_manifest.json").read_bytes())
    found=pages();rs=[]
    for r in manifest["rows"]:
        text={k:found[r[k+"_url"]][r[k+"_locator"]] for k in ("vi","mvn")}
        assert all(fingerprint(t)==r[k+"_sha"] for k,t in text.items())
        for a,b in (("vi","mvn"),("mvn","vi")):
            direction=a+"_to_"+b
            rs.append(dict(id=r["id"],group=r["group"]+"/"+direction,direction=direction,input=text[a],reference=text[b]))
    return rs
if __name__=="__main__":freeze()
