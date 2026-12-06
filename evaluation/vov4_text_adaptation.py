"""Prepare and evaluate VOV4 text adaptation within the frozen published-article split."""
import argparse
import hashlib
import json
import random
import re
from pathlib import Path

from peft import PeftModel
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from stage1_published_base import CORPUS, HERE, MANIFEST, PACKAGE, ROOT, ReferenceIndex, read, torch, AutoTokenizer, load_base, system_prompt, summarize, scores
from build_article_holdout import normalize

OUT = HERE / "vov4_text_expansion"
ADAPTER = HERE / "stage1_published_lora_0.0002"
LANGS = ("vi", "mvn")


def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")


def indexed(path, key):
    return {r[key]: r for r in map(json.loads, path.read_bytes().splitlines())}


def sentences(article):
    return [s.strip() for p in article["paragraphs"] for s in re.split(r"(?<=[.!?])\s+", p)
            if 8 <= len(s.split()) <= 72]


def prepare():
    manifest = read(MANIFEST)
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == manifest["source_sha256"]
    corpus = indexed(CORPUS, "pair_id")
    train = [corpus[i] for i in read(HERE / "stage1_published_base_0.0002.json")["training_pair_ids"]]
    source = read(PACKAGE / "data_codex_vov4/source_provenance_review.json")
    cited = {r["row"]: r["vov4_vi_candidate_ids"] for r in source["aligned_excerpts"]}
    ids = {r["ref_vov4_id"] for r in train}
    held = [corpus[i] for split in ("dev","test") for i in manifest[split]["pair_ids"]]
    assert ids.isdisjoint(manifest["dev"]["article_ids"] + manifest["test"]["article_ids"])
    forbidden_vi = {i for r in held if r["source"] == "vov4_human_aligned"
                    for i in cited[r["source_archive"].split("/",1)[-1]]}
    deck = read(ROOT/"hmong_recording_kit/remote/deck.json")["prompts"] + read(HERE/"dialogue_probes.json")
    avoid = train + held + [dict(pair_id=r["id"],vi=r["vi"],mvn=r["mvn"]) for r in deck if r.get("vi") and r.get("mvn")]
    blocked = ReferenceIndex(avoid)
    phrases = {lang: [normalize(r[lang]) for r in avoid if len(normalize(r[lang]).split()) >= 4] for lang in LANGS}

    def eligible(sentence,lang):
        key = " " + normalize(sentence) + " "
        return not any(" "+ref+" " in key for ref in phrases[lang]) and not blocked.match(dict(vi=sentence,mvn=sentence))

    vec = TfidfVectorizer(analyzer="char", ngram_range=(2,4))
    features = vec.fit_transform([r[l] for l in LANGS for r in train])
    clf = LogisticRegression(C=10).fit(features, [l for l in LANGS for _ in train])
    mong = indexed(ROOT/"vov4_crawler/data/articles.jsonl","id")
    viet = indexed(PACKAGE/"data_v3_3/raw_crawled/vov4_vi_articles.jsonl","id")
    mono, candidates, seen = [], [], set()
    rng = random.Random(42)
    for article in sorted(ids):
        lines = sentences(mong[article])
        rng.shuffle(lines)
        vi_ids = {i for r in train if r["ref_vov4_id"] == article for i in cited[r["source_archive"].split("/",1)[-1]]}
        assert not vi_ids.intersection(forbidden_vi)
        vi_rows = [(i,s) for i in sorted(vi_ids) for s in sentences(viet[i])]
        count = 0
        for s in lines:
            if count == 16:
                break
            norm = normalize(s)
            if norm in seen or clf.predict_proba(vec.transform([s]))[0,list(clf.classes_).index("mvn")] < .8 or not eligible(s,"mvn"):
                continue
            seen.add(norm)
            count += 1
            mono.append(dict(article=article,mvn=s))
            digits = re.findall(r"\d+",s)
            if not digits:
                continue
            for vi_id,v in vi_rows:
                if digits != re.findall(r"\d+",v):
                    continue
                shared = set(re.findall(r"\b[A-ZĐÀ-Ỹ][^\W\d_]+",s)) & set(re.findall(r"\b[A-ZĐÀ-Ỹ][^\W\d_]+",v))
                if len(shared)>=2 and eligible(v,"vi"):
                    candidates.append(dict(article=article,vi_article=vi_id,mvn=s,vi=v))
    write("monolingual_sentences.json",mono)
    write("alignment_candidates.json",candidates)
    print(len(mono),len(candidates),flush=True)


def run(arm):
    torch.manual_seed(42)
    rng = random.Random(42)
    report = read(HERE/"stage1_published_base_0.0002.json")
    corpus = indexed(CORPUS,"pair_id")
    base = read(ADAPTER/"adapter_config.json")["base_model_name_or_path"]
    tok = AutoTokenizer.from_pretrained(base,local_files_only=True,padding_side="left")
    model = PeftModel.from_pretrained(load_base(base),ADAPTER,is_trainable=True).train()
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=5e-5)
    template, bilingual, cases = {}, [], []
    replacements = {}
    clauses = []
    if arm in ("sol","clauses"):
        m = read(MANIFEST)
        reserved = [corpus[i] for split in ("dev","test") for i in m[split]["pair_ids"]]
        deck = read(ROOT/"hmong_recording_kit/remote/deck.json")["prompts"] + read(HERE/"dialogue_probes.json")
        reserved.extend(dict(pair_id=r["id"],vi=r["vi"],mvn=r["mvn"]) for r in deck if r.get("vi") and r.get("mvn"))
        index = ReferenceIndex(reserved)
    if arm == "clauses":
        for row in read(OUT/"sol_grounded_clauses.json"):
            i = row["pair_id"]
            assert i in report["training_pair_ids"] and row["article"] == corpus[i]["ref_vov4_id"]
            for lang, excerpt in (("vi","vi_excerpt"),("mvn","mvn")):
                original = corpus[i][lang]
                assert row["original_"+lang] == original and row[excerpt] in original and len(row[excerpt]) < len(original)
            if not index.match(row) and not index.match(dict(vi=row["vi_excerpt"],mvn=row["mvn"])):
                clauses.append(row)
        assert clauses
        write("clause_used_ids.json",[r["pair_id"] for r in clauses])
    if arm == "sol":
        supplied = read(OUT/"sol_paraphrases.json")
        admitted = set()
        for row in supplied:
            i = row["pair_id"]
            assert i in report["training_pair_ids"] and row["generator"] == "gpt-6.2-sol"
            assert (row["original"],row["mvn"],row["article"]) == tuple(corpus[i][k] for k in ("vi","mvn","ref_vov4_id"))
            key = normalize(row["vi"])
            if key == normalize(row["original"]) or key in admitted or index.match(row):
                continue
            if re.findall(r"\d+",row["original"]) != re.findall(r"\d+",row["vi"]):
                continue
            assert i not in replacements
            admitted.add(key)
            replacements[i] = row["vi"]
        assert replacements
        write("sol_used_ids.json",list(replacements))
    for src,dst,instr in [("vi","mvn","Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"),("mvn","vi","Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")]:
        direction = src+"_to_"+dst
        prefix = f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instr}\n"
        template[direction] = prefix
        training = [corpus[i] for i in report["training_pair_ids"]]
        if arm == "sol" and src == "vi":
            training = [dict(r,vi=replacements.get(r["pair_id"],r["vi"])) for r in training]
        if arm in ("aligned","clauses"):
            additions = clauses if arm == "clauses" else read(OUT/"aligned_pilot.json")
            if arm == "aligned":
                assert all(r in read(OUT/"alignment_candidates.json") for r in additions)
            for idx,r in zip(random.Random(42).sample(range(len(training)),len(additions)),additions):
                training[idx] = r
        for r in training:
            prompt = tok.encode(prefix+r[src]+"<|im_end|>\n<|im_start|>assistant\n",add_special_tokens=False)
            target = tok.encode(r[dst],add_special_tokens=False)+[tok.eos_token_id]
            bilingual.append((prompt+target,[-100]*len(prompt)+target))
        for r in read(HERE/"piper_scenes.json")["rows"][src]:
            if r["id"] not in read(HERE/"stage1_text_control.json")["excluded_ids"]:
                cases.append(dict(id=r["id"],direction=direction,group="conversation/"+direction,input=r["transcript"],reference=r["translation_reference"]))
    cases.extend(dict(id=r["id"],direction=r["direction"],group="article/"+r["direction"],input=r["input"],reference=r["reference"]) for r in report["cases"])
    rng.shuffle(bilingual)
    mono = read(OUT/"monolingual_sentences.json")
    rng.shuffle(mono)
    def loss(batch):
        width=max(len(a) for a,_ in batch)
        ids=torch.tensor([a+[tok.pad_token_id]*(width-len(a)) for a,_ in batch],device="cuda")
        labels=torch.tensor([b+[-100]*(width-len(b)) for _,b in batch],device="cuda")
        mask=torch.tensor([[1]*len(a)+[0]*(width-len(a)) for a,_ in batch],device="cuda")
        return model(input_ids=ids,attention_mask=mask,labels=labels,use_cache=False).loss
    if arm != "start":
        for pos in range(0,len(bilingual),4):
            opt.zero_grad(set_to_none=True)
            loss(bilingual[pos:pos+4]).backward()
            if arm == "mono":
                rows=mono[2*pos:2*pos+8]
                if rows:
                    ids=[tok.encode(r["mvn"],add_special_tokens=False)+[tok.eos_token_id] for r in rows]
                    (.25*loss([(a,a) for a in ids])).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1)
            opt.step()
    summarize(model,tok,template,cases,arm)
    write(arm+".json",dict(scores=scores(cases,arm),cases=cases,monolingual_sentences=min(2*len(bilingual),len(mono)) if arm=="mono" else 0))
    if arm in ("mono","aligned","sol"):
        model.save_pretrained(OUT/("adapter_"+arm))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("arm",choices=["prepare","start","replay","mono","aligned","sol","clauses"])
    args=p.parse_args()
    OUT.mkdir(exist_ok=True)
    prepare() if args.arm=="prepare" else run(args.arm)
