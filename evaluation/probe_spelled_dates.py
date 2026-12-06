"""Offline Q8 experiment only. Never restore a value from the source into an answer."""
import json
import re
from datetime import date, timedelta
from pathlib import Path

from paired_diagnostic import ROOT, Llama, file_sha256, system_prompt, translate


def number_forms(units, tens, lang):
    result = {i:w for i,w in enumerate(units,1)}
    for base,prefix in tens.items():
        result[base]=prefix
        for unit,w in enumerate(units,1):
            if base+unit<=31:
                if lang=="vi" and unit==5:
                    w="lăm"
                if lang=="vi" and unit==1 and base>=20:
                    w="mốt"
                result[base+unit]=prefix+" "+w
    return result


NUMBERS = {
    "mvn":number_forms("iz oz pêz plâuz tsiz trâu shang ziv chuôx".split(),
                       {10:"câuv",20:"nênhl gâuv",30:"pêz châuv"},"mvn"),
    "vi":number_forms("một hai ba bốn năm sáu bảy tám chín".split(),
                      {10:"mười",20:"hai mươi",30:"ba mươi"},"vi")
}
MARK = {"vi":("ngày","tháng"),"mvn":("hnuz","hli")}


def surfaces(lang):
    day,month=MARK[lang]
    current=date(2000,1,1)
    out={}
    while current.year==2000:
        d,m=current.day,current.month
        out[f"{day} {NUMBERS[lang][d]} {month} {NUMBERS[lang][m]}"]=f"{d}/{m}"
        current+=timedelta(days=1)
    return out


def main():
    here=Path(__file__).resolve().parent
    tables={lang:surfaces(lang) for lang in MARK}
    patterns={lang:re.compile(r"(?<!\w)(?:"+"|".join(map(re.escape,sorted(tab,key=len,reverse=True)))+r")(?!\w)",re.I)
              for lang,tab in tables.items()}
    def to_numeric(text,lang):
        return patterns[lang].sub(lambda m:MARK[lang][0]+" "+tables[lang][m.group().lower()],text)
    for lang,tab in tables.items():
        assert len(tab)==len(set(tab.values()))==366
        assert all(to_numeric(form,lang)==MARK[lang][0]+" "+n for form,n in tab.items())
    rows=[dict(id=r["id"],direction=r["direction"],source=r["input"],reference=r["reference"],split="regression")
          for r in json.loads((here/"sailor2_date_provenance/epoch1.json").read_bytes())["cases"] if r["group"].startswith("calendar/")]
    parents=[json.loads(s) for s in (here/"sailor2_source_dialogue/date_source_train.jsonl").read_bytes().splitlines()]
    for src,dst in (("vi","mvn"),("mvn","vi")):
        rows.append(dict(id=parents[0]["pair_id"],direction=src+"_to_"+dst,source=parents[0][src],reference=parents[0][dst],split="train_diagnostic"))
    panel=json.loads((here/"no_hotwords_broadcast.json").read_bytes())
    path=ROOT/"qwen25_hmong_mvn_package/models/gguf"/panel["gguf"]
    assert file_sha256(path)==panel["gguf_sha256"]
    model=Llama(model_path=str(path),n_ctx=1024,n_threads=8,n_batch=256,verbose=False)
    for r in rows:
        src,dst=r["direction"].split("_to_")
        numeric=re.search(r"(?<![\d/])\d{1,2}/\d{1,2}(?![\d/])",r["source"])
        value=numeric.group()
        reverse={v:k for k,v in tables[src].items()}
        cue=MARK[src][0]
        words=re.sub(r"\b"+cue+r"\s+"+re.escape(value)+r"(?![\d/])",lambda m:reverse[value],r["source"],flags=re.I)
        assert words!=r["source"]
        r["expected_date"]=value
        r["word_input"]=words
        r["from_digits"]=translate(model,system_prompt(),src,r["source"])
        r["from_words"]=translate(model,system_prompt(),src,words)
        r["from_words_canonical"]=to_numeric(r["from_words"],dst)
    result=dict(scope="Single-request Q8 development diagnostic. Canonical number spelling from the project, unverified for local speech. Decoder handles only exact canonical word forms; manual semantic review is separate.",model_sha256=panel["gguf_sha256"],roundtrip_dates_per_language=366,rows=rows)
    (here/"spelled_dates_q8.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf8")


if __name__=="__main__":
    main()
