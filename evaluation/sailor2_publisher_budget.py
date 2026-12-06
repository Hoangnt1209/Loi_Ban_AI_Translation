"""Single two-epoch publisher Sailor2 LoRA trial on screened local bitext."""
import argparse
import hashlib
import json
import random
import re
import tempfile
from pathlib import Path

from peft import LoraConfig, get_peft_model
from stage1_published_base import (
    CORPUS, HERE, MANIFEST, AutoTokenizer, ReferenceIndex, load_base,
    read, scores, system_prompt, torch,
)

ROUND = HERE / "daily_qa_round"
OUT = HERE / "sailor2_publisher_budget"
BASE = Path.home() / ".cache/huggingface/hub/models--sail--Sailor2-1B-Chat/snapshots/51b48ecd7c0629e4c79dc927a0445e6b671d8692"


def save(name, item):
    target = OUT / name
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(item, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(target)


def lines(path):
    return list(map(json.loads, path.read_bytes().splitlines()))


def ambiguous_rows():
    if OUT.name == "sailor2_target_idf":
        return lines(HERE / "sailor2_calendar_trial/ambiguous_archive_snapshot.jsonl")
    if OUT.name.startswith("sailor2_service_preferences") or OUT.name in ("sailor2_archive_mix","sailor2_direction_repair","sailor2_date_provenance","sailor2_turn_pairs","sailor2_contiguous","sailor2_parallel_archive","sailor2_target_dropout","sailor2_acoustic_input","sailor2_token_contrasts","sailor2_vov4_context","sailor2_pair_alignment","sailor2_short_instruction","sailor2_archived_synthetic","sailor2_spoken_input","sailor2_archived_dialogue","sailor2_numeric_preferences", "sailor2_bilingual_contrasts", "sailor2_calendar_weighted", "sailor2_calendar_reviewed", "sailor2_source_dialogue", "sailor2_numeric_choice", "sailor2_dated_sources"):
        return lines(HERE / "sailor2_calendar_trial/ambiguous_archive_snapshot.jsonl")
    return lines(ROUND / "ambiguous_archive_rows.jsonl")


def prepare():
    split = read(MANIFEST)
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == split["source_sha256"]
    corpus = {r["pair_id"]: r for r in lines(CORPUS)}
    seen = read(ROUND / "results.json")["cases"]
    blocked = [corpus[i] for s in ("dev", "test") for i in split[s]["pair_ids"]]
    blocked.extend(dict(pair_id=r["id"], vi=r["input"], mvn=r["reference"])
                   for r in seen if r["direction"] == "vi_to_mvn")
    blocked.extend(dict(pair_id=str(i), vi=r["vi"], mvn=r["mvn"])
                   for i, r in enumerate(ambiguous_rows()))
    index = ReferenceIndex(blocked)
    ids = read(HERE / "stage1_published_base_0.0002.json")["training_pair_ids"]
    pairs = [corpus[i] for i in ids]
    files = ["service_train.jsonl", "appointment_train.jsonl", "train_dialogues.jsonl", "thaikami_mix_train.jsonl"]
    held_articles = set(split["test"]["article_ids"] + split["dev"]["article_ids"])
    for name in files:
        for n, r in enumerate(lines(ROUND / name), 1):
            if r.get("article") in held_articles or r.get("split", "train") != "train":
                continue
            parents = r.get("support", [])
            if r.get("source_vi") and r.get("source_mvn"):
                parents = [*parents, dict(vi=r["source_vi"], mvn=r["source_mvn"])]
            if any(index.match(parent) for parent in parents):
                continue
            pairs.append(dict(r, pair_id=f"{name}:{n}"))
    accepted = []
    for r in pairs:
        if not index.match(r) and not ReferenceIndex(accepted).match(r):
            accepted.append(r)
    groups = {r["id"]:r["group"] for r in read(ROUND / "v37_regression_overlap.json")["rows"] if r["clean"]}
    cases = [dict(id=r["id"], input=r["input"], reference=r["reference"], direction=r["direction"],
                  group=groups[r["id"]]+"/"+r["direction"]) for r in seen if r["id"] in groups]
    return accepted, cases


def calendar_panel(pairs, cases):
    corpus = {r["pair_id"]: r for r in lines(CORPUS)}
    split = read(MANIFEST)
    exclusions = [corpus[i] for s in ("test", "dev") for i in split[s]["pair_ids"]]
    exclusions.extend(dict(pair_id=r["id"], vi=r["input"], mvn=r["reference"])
                      for r in read(ROUND / "results.json")["cases"] if r["direction"]=="vi_to_mvn")
    exclusions.extend(dict(pair_id=str(i),vi=r["vi"],mvn=r["mvn"])
                      for i,r in enumerate(ambiguous_rows()))
    excluded = ReferenceIndex(exclusions)
    for r in lines(HERE/"sailor2_publisher_budget/source_review_development.jsonl"):
        if not excluded.match(r) and not ReferenceIndex(pairs).match(r):
            pairs.append(dict(r,pair_id="published-"+str(r["source_record"])))
    used = {r.get("ref_vov4_id",r.get("article")) for r in pairs}
    date = re.compile(r"\b\d{1,2}/\d{1,2}\b")
    dated = [corpus[i] for i in read(ROUND/"v37_scale_full_ids.json")
             if corpus[i]["source"]=="vov4_grounded_dialogue" and date.findall(corpus[i]["vi"])
             and date.findall(corpus[i]["vi"])==date.findall(corpus[i]["mvn"])
             and not excluded.match(corpus[i]) and not ReferenceIndex(pairs).match(corpus[i])]
    articles = sorted({r["ref_vov4_id"] for r in dated}-used)
    hold = set(random.Random(42).sample(articles, min(4,len(articles))))
    held = [r for r in dated if r["ref_vov4_id"] in hold]
    assert held
    index = ReferenceIndex(held)
    for r in dated:
        if r["ref_vov4_id"] not in hold and not index.match(r) and not ReferenceIndex(pairs).match(r):
            pairs.append(r)
    for r in held:
        for a,b in [("vi","mvn"),("mvn","vi")]:
            direction = a+"_to_"+b
            cases.append(dict(id=r["pair_id"],group="calendar/"+direction,direction=direction,
                              input=r[a],reference=r[b],date=date.findall(r[a])[0]))
    return sorted(hold)


def main():
    global OUT
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--deployment-baseline", action="store_true")
    mode.add_argument("--calendar",action="store_true")
    mode.add_argument("--weighted-numbers", action="store_true",
                      help="Repeat the calendar trial with double loss on target tokens containing digits.")
    mode.add_argument("--reviewed-data", action="store_true", help="Use the source-reviewed calendar training JSONL.")
    mode.add_argument("--source-dialogue", action="store_true", help="Add screened published conversations to the reviewed trial.")
    mode.add_argument("--numeric-choice", action="store_true",
                      help="Add a conditional loss over numeral tokens at numeric target positions.")
    mode.add_argument("--dated-sources", action="store_true",
                      help="Append reviewed date-bearing public articles and programme titles to the dialogue mix.")
    mode.add_argument("--numeric-preferences",action="store_true",help="Rank references over audited train generations with incorrect numerical facts.")
    mode.add_argument("--archived-dialogue",action="store_true",help="Add screened historical parallel dialogue to the dated-source control.")
    mode.add_argument("--archived-synthetic",action="store_true",help="Add screened two-turn synthetic dialogues to the archived-dialogue control.")
    mode.add_argument("--short-instruction",action="store_true",help="Repeat the 279-pair control with the short translation instruction.")
    mode.add_argument("--vov4-context",action="store_true",help="Add screened excerpts from known training articles.")
    mode.add_argument("--archive-mix",action="store_true",help="Add reviewed historical synthetic training dialogue from two archive batches.")
    mode.add_argument("--target-idf",action="store_true",help="Weight uncommon target pieces by document frequency within the same language's train references.")
    mode.add_argument("--direction-repair",action="store_true",help="Add inspected archival training pairs with corrected translation direction.")
    mode.add_argument("--date-provenance",action="store_true",help="Use archived dated population records and three source-grounded date wordings.")
    mode.add_argument("--turn-pairs",action="store_true",help="Train with two consecutive archived dialogue turns in four training examples.")
    mode.add_argument("--contiguous",action="store_true",help="Replace second excerpts with contiguous bilingual publisher spans.")
    mode.add_argument("--parallel-archive",action="store_true",help="Add screened two-sided publisher spans to the target-dropout control.")
    mode.add_argument("--target-dropout",action="store_true",help="Zero a random 15% of preceding translation-token embeddings, preserving source and gold labels.")
    mode.add_argument("--acoustic-input",action="store_true",help="Supplement the dialogue control with source-only ASR transcripts and published Vietnamese targets.")
    mode.add_argument("--token-contrasts",action="store_true",help="Compare the two translations at the first differing target token.")
    mode.add_argument("--pair-alignment",action="store_true",help="Add bilingual in-batch sentence retrieval to the 279-pair control.")
    mode.add_argument("--spoken-input",action="store_true",help="Train on a fixed mix of original and lowercase unpunctuated sources at equal update budget.")
    mode.add_argument("--reviewed-preferences", action="store_true",
                      help="Contrast reviewed incorrect training translations with their archived references.")
    mode.add_argument("--bilingual-contrasts", action="store_true",
                      help="Rank hand-authored minimal contrasts in both translation directions.")
    parser.add_argument("--preference-schedule", action="store_true",
                        help="Train for four epochs at 8e-5 and measure preference transfer at each checkpoint.")
    args = parser.parse_args()
    if args.target_idf:
        args.archive_mix=True
    if args.direction_repair or args.archive_mix:
        args.date_provenance=True
    if args.turn_pairs or args.contiguous or args.date_provenance:
        args.parallel_archive=True
    if args.parallel_archive:
        args.target_dropout=True
    if args.token_contrasts:
        args.bilingual_contrasts=True
    if args.archived_synthetic or args.short_instruction or args.pair_alignment or args.vov4_context or args.acoustic_input or args.target_dropout:
        args.archived_dialogue=True
    if args.numeric_preferences or args.archived_dialogue or args.spoken_input:
        args.dated_sources=True
    if args.preference_schedule and not args.reviewed_preferences:
        parser.error("--preference-schedule requires --reviewed-preferences")
    if args.numeric_choice or args.dated_sources or args.reviewed_preferences or args.bilingual_contrasts:
        args.source_dialogue=True
    if args.source_dialogue:
        args.reviewed_data = True
    if args.reviewed_data:
        args.weighted_numbers = True
    if args.weighted_numbers:
        args.calendar = True
    if args.calendar:
        OUT=HERE/("sailor2_calendar_weighted" if args.weighted_numbers else "sailor2_calendar_trial")
    if args.reviewed_data:
        OUT=HERE/"sailor2_calendar_reviewed"
    if args.source_dialogue:
        OUT=HERE/"sailor2_source_dialogue"
    if args.numeric_choice:
        OUT=HERE/"sailor2_numeric_choice"
    if args.dated_sources:
        OUT=HERE/"sailor2_dated_sources"
    if args.reviewed_preferences:
        OUT=HERE/"sailor2_service_preferences"
    preference_file=OUT/"reviewed.jsonl"
    if args.preference_schedule:
        OUT=HERE/"sailor2_service_preferences_schedule"
    if args.bilingual_contrasts:
        OUT=HERE/"sailor2_bilingual_contrasts"
    if args.token_contrasts:
        OUT=HERE/"sailor2_token_contrasts"
    if args.numeric_preferences:
        OUT=HERE/"sailor2_numeric_preferences"
    if args.archived_dialogue:
        OUT=HERE/"sailor2_archived_dialogue"
    if args.archived_synthetic:
        OUT=HERE/"sailor2_archived_synthetic"
    if args.short_instruction:
        OUT=HERE/"sailor2_short_instruction"
    if args.pair_alignment:
        OUT=HERE/"sailor2_pair_alignment"
    if args.target_dropout:
        OUT=HERE/"sailor2_target_dropout"
    if args.parallel_archive:
        OUT=HERE/"sailor2_parallel_archive"
    if args.contiguous:
        OUT=HERE/"sailor2_contiguous"
    if args.date_provenance:
        OUT=HERE/"sailor2_date_provenance"
    if args.archive_mix:
        OUT=HERE/"sailor2_archive_mix"
    if args.target_idf:
        OUT=HERE/"sailor2_target_idf"
    if args.direction_repair:
        OUT=HERE/"sailor2_direction_repair"
    if args.turn_pairs:
        OUT=HERE/"sailor2_turn_pairs"
    if args.acoustic_input:
        OUT=HERE/"sailor2_acoustic_input"
    if args.vov4_context:
        OUT=HERE/"sailor2_vov4_context"
    if args.spoken_input:
        OUT=HERE/"sailor2_spoken_input"
    OUT.mkdir(exist_ok=True)
    with (BASE / "model.safetensors").open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    assert digest == "3dd03235ed8fa190979856875c523d4e50b20577fa1b188f7075d6b8d22a09d7"
    pairs, cases = prepare()
    assert pairs and len(cases) == 192
    if not args.deployment_baseline and not args.calendar:
        save("manifest.json", dict(weights=digest, pairs=[r["pair_id"] for r in pairs], seed=42,
             lr=2e-5, max_tokens=160, rank=8, alpha=16, epochs=2, gate=read(ROUND/"service_gate.json")["requirement"]))
    base = Path(tempfile.gettempdir()) / "monglink-sailor2-attention-blend-hf" if args.deployment_baseline or args.calendar else BASE
    lr = 1e-5 if args.calendar else 2e-5
    if args.preference_schedule:
        lr=8e-5
    if args.bilingual_contrasts:
        lr=3e-5
    if args.calendar:
        held_articles = calendar_panel(pairs,cases)
        if args.weighted_numbers:
            old=read(HERE/"sailor2_calendar_trial/manifest.json")
            assert [r["pair_id"] for r in pairs] == old["pairs"] and held_articles == old["held_articles"]
        if args.reviewed_data:
            training_folder = HERE/"sailor2_source_dialogue" if args.source_dialogue else OUT
            pairs = lines(training_folder / "train.jsonl")
            if args.dated_sources:
                pairs.extend(lines(training_folder / "date_source_train.jsonl"))
            if args.archived_dialogue:
                assert [r["pair_id"] for r in pairs]==read(HERE/"sailor2_dated_sources/manifest.json")["pairs"]
                additions=lines(HERE/"sailor2_archived_dialogue/train_additions.jsonl")
                assert all(r["split"]=="historical_train" and not r["synthetic"] for r in additions)
                pairs.extend(additions)
                if args.parallel_archive:
                    assert [r["pair_id"] for r in pairs]==read(HERE/"sailor2_target_dropout/manifest.json")["pairs"]
                    extra=lines(HERE/"sailor2_parallel_archive/train.jsonl")
                    assert all(r["split"]=="historical_train" and r["mvn_article"] not in held_articles for r in extra)
                    pairs.extend(extra)
                if args.date_provenance:
                    before=[r["pair_id"] for r in pairs]
                    assert before==read(HERE/"sailor2_parallel_archive/manifest.json")["pairs"]
                    date_path=HERE/"sailor2_date_provenance/train.jsonl"
                    date_rows=lines(date_path)
                    date_replacements={r["parent"]:r for r in date_rows if r["synthetic"]}
                    assert set(date_replacements)<=set(before)
                    assert all(r["split"]=="train" for r in date_rows)
                    pairs=[date_replacements.get(r["pair_id"],r) for r in pairs]
                    pairs.extend(r for r in date_rows if not r["synthetic"])
                    from paired_diagnostic import spoken_text as normalize_spoken
                    date_keys={(normalize_spoken(r["vi"]),normalize_spoken(r["mvn"])) for r in date_rows}
                    assert sum((normalize_spoken(r["vi"]),normalize_spoken(r["mvn"])) in date_keys for r in pairs)==len(date_rows)
                if args.direction_repair or args.archive_mix:
                    assert [r["pair_id"] for r in pairs]==read(HERE/"sailor2_date_provenance/manifest.json")["pairs"]
                    repair_path=(HERE/"sailor2_archive_mix" if args.archive_mix else OUT)/"train.jsonl"
                    repairs=lines(repair_path)
                    assert repairs and all(r["split"]=="historical_train" and r["synthetic"]==args.archive_mix for r in repairs)
                    pairs.extend(repairs)
                if args.contiguous or args.turn_pairs:
                    window_path=HERE/"sailor2_contiguous"/("synthetic_dialogues.jsonl" if args.turn_pairs else "train_windows.jsonl")
                    windows=lines(window_path)
                    before=[r["pair_id"] for r in pairs]
                    assert before==read(HERE/"sailor2_parallel_archive/manifest.json")["pairs"]
                    parents=[i for w in windows for i in w["parents"]]
                    assert len(set(parents))==len(parents) and set(parents)<=set(before)
                    assert all(w.get("mvn_article") not in held_articles and w["split"]=="train" for w in windows)
                    replacements={w["parents"][1]:w for w in windows}
                    pairs=[replacements.get(r["pair_id"],r) for r in pairs]
                if args.vov4_context:
                    assert [r["pair_id"] for r in pairs]==read(HERE/"sailor2_archived_dialogue/manifest.json")["pairs"]
                    extra=lines(OUT/"train.jsonl")
                    assert extra and all(r["split"]=="train" and r["mvn_article"] not in held_articles for r in extra)
                    pairs.extend(extra)
                if args.archived_synthetic:
                    assert [r["pair_id"] for r in pairs]==read(HERE/"sailor2_archived_dialogue/manifest.json")["pairs"]
                    extra=lines(HERE/"sailor2_archived_dialogue/synthetic_train.jsonl")
                    assert all(r["split"]=="train" and r["synthetic"] and not r["human_reviewed"] for r in extra)
                    pairs.extend(extra)
            assert len({r["pair_id"] for r in pairs}) == len(pairs)
            if args.source_dialogue and any(re.search(r"\w\?\w|\?\?|\ufffd",r[k]) for r in pairs for k in ("vi","mvn")):
                raise ValueError("Check the training text for corrupted characters.")
        contrast_items=[]
        bilingual_negatives={}
        if args.bilingual_contrasts:
            from collections import defaultdict
            groups=defaultdict(list)
            split=read(MANIFEST)
            blocked_ids=set(split["test"]["pair_ids"]+split["dev"]["pair_ids"])
            blocked=[r for r in lines(CORPUS) if r["pair_id"] in blocked_ids]
            blocked.extend(dict(pair_id=r["id"],vi=r["input"],mvn=r["reference"]) for r in
                           [*cases,*read(ROUND/"results.json")["cases"]] if r["direction"]=="vi_to_mvn")
            blocked.extend(dict(r,pair_id=str(i)) for i,r in enumerate(ambiguous_rows()))
            index=ReferenceIndex(blocked)
            origins={r["pair_id"]:r for r in pairs}
            authored_path=HERE/"sailor2_bilingual_contrasts/authored.jsonl"
            for n,r in enumerate(lines(authored_path),1):
                assert all(k in origins and not index.match(origins[k]) for k in r["source"])
                assert not index.match(r), (n,index.match(r))
                groups[r["group"]].append(dict(r,pair_id=f"bilingual-contrast-{n}",synthetic=True,
                                               split="train",review="source_checked_model_only",human_reviewed=False))
            new=[]
            for kind,group in groups.items():
                first,second=group
                contrast_items.append((kind,first["pair_id"],second["pair_id"],
                                       (first["vi"],first["mvn"]),(second["vi"],second["mvn"])))
                for right,wrong in ((first,second),(second,first)):
                    # Reuse a near-identical train parent for ranking without multiplying its SFT weight.
                    actual=origins[right["reuse_parent"]] if "reuse_parent" in right else right
                    if actual is right:
                        new.append(right)
                    for side,target in (("vi","mvn"),("mvn","vi")):
                        alternative=wrong[target]
                        if args.token_contrasts and actual is not right:
                            # Match the reused parent's introductory phrase on both alternatives.
                            offset=len(actual[target])-len(right[target])
                            assert offset>=0 and actual[target][offset:].casefold()==right[target].casefold()
                            if offset and actual[target][offset].islower():
                                alternative=alternative[:1].lower()+alternative[1:]
                            alternative=actual[target][:offset]+alternative
                        bilingual_negatives[(actual["pair_id"],side)]=alternative
            pairs.extend(new)
            (OUT/"train_additions.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in new),encoding="utf8")
        with (base/"model.safetensors").open("rb") as f:
            base_digest=hashlib.file_digest(f,"sha256").hexdigest()
        save("manifest.json",dict(base_sha256=base_digest,pairs=[r["pair_id"] for r in pairs],
             held_articles=held_articles,calendar_probe_ids=[r["id"] for r in cases if "date" in r],
             scope="Development only; historical training exposure unknown. Original source spelling preserved.",
             gate=read(ROUND/"service_gate.json")["requirement"], extra_gate="All calendar probes preserve date, actor, action and timing; review written dates manually.",
             checkpoints=["half","epoch1"],lr=lr,seed=42,
             numeric_token_weight=2 if args.weighted_numbers else 1,
             conditional_numeric_loss_weight=0.2 if args.numeric_choice else 0))
        if args.reviewed_preferences:
            m=read(OUT/"manifest.json")
            m.update(preference_margin=.2,preference_weight=.15,preference_sha256=hashlib.sha256(preference_file.read_bytes()).hexdigest())
            if args.preference_schedule:
                m["checkpoints"]=[f"epoch{i}" for i in range(1,5)]
            save("manifest.json",m)
        if args.bilingual_contrasts:
            m=read(OUT/"manifest.json")
            m.update(contrast_objective="first differing token" if args.token_contrasts else "mean target NLL",contrast_directional_sources=len(bilingual_negatives),preference_margin=.2,preference_weight=.15,
                     authored_sha256=hashlib.sha256(authored_path.read_bytes()).hexdigest(),
                     train_additions_sha256=hashlib.sha256((OUT/"train_additions.jsonl").read_bytes()).hexdigest())
            save("manifest.json",m)
        if args.numeric_preferences:
            preference_file=OUT/"reviewed.jsonl"
            m=read(OUT/"manifest.json")
            assert m["pairs"]==read(HERE/"sailor2_dated_sources/manifest.json")["pairs"]
            numeric_rows=lines(preference_file)
            origins={r["pair_id"]:r for r in pairs}
            for r in numeric_rows:
                a,b=r["direction"].split("_to_")
                parent=origins[r["pair_id"]]
                assert (r["input"],r["reference"])==(parent[a],parent[b])
                assert r["reference"]!=r["generated"]
                bilingual_negatives[(r["pair_id"],a)]=r["generated"]
            assert len(bilingual_negatives)==len(numeric_rows)>0
            m.update(preference_sha256=hashlib.sha256(preference_file.read_bytes()).hexdigest(),
                     preferences=len(numeric_rows),preference_margin=.2,preference_weight=.15)
            save("manifest.json",m)
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    eos = tok.convert_tokens_to_ids("<|im_end|>")
    # Use the identical deployment system prompt for every arm.
    system=read(HERE/"sailor2_instruction_ablation/manifest.json")["systems"]["short"] if args.short_instruction else system_prompt()
    def prompt(text, direction):
        inst = ("Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if direction == "vi_to_mvn"
                else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")
        return f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{inst}\n{text}<|im_end|>\n<|im_start|>assistant\n"
    torch.manual_seed(42)
    model = load_base(base)
    def evaluate(key):
        model.eval()
        with torch.inference_mode():
            for pos in range(0,len(cases),8):
                batch = cases[pos:pos+8]
                x = tok([prompt(r["input"],r["direction"]) for r in batch],padding=True,return_tensors="pt").to("cuda")
                generated = model.generate(**x, max_new_tokens=160, do_sample=False, eos_token_id=eos,
                                           pad_token_id=tok.pad_token_id)[:,x.input_ids.shape[1]:]
                for r, tokens in zip(batch, generated.tolist()):
                    count = tokens.index(eos) if eos in tokens else len(tokens)
                    r[key] = tok.decode(tokens[:count],skip_special_tokens=True).strip()
                    r[key+"_tokens"] = count
                    r[key+"_stop"] = "eos" if eos in tokens else "limit"
        metric = scores(cases,key)
        save(key+".json",dict(scores=metric,cases=cases))
        if args.pair_alignment:
            from sailor2_pair_alignment import retrieval
            save("retrieval_"+key+".json",retrieval(model,tok,cases))
        if args.bilingual_contrasts:
            from v37_reference_choice import measure
            save("contrast_"+key+".json",measure(model,tok,contrast_items,[],key))
        print(key,metric,flush=True)
    if args.deployment_baseline:
        evaluate("deployment_bf16")
        return
    print("training pairs",len(pairs),flush=True)
    evaluate("project" if args.calendar else "publisher")
    if args.pair_alignment:
        from peft import PeftModel
        from sailor2_pair_alignment import paired_loss,retrieval
        control=PeftModel.from_pretrained(model,HERE/"sailor2_archived_dialogue/adapter_epoch1")
        save("retrieval_control.json",retrieval(control.eval(),tok,cases))
        model=control.unload()
        torch.manual_seed(42)
        alignment_rng=random.Random(921)
        m=read(OUT/"manifest.json")
        assert m["pairs"]==read(HERE/"sailor2_archived_dialogue/manifest.json")["pairs"]
        m.update(alignment_weight=.2,temperature=.05,retrieval_batch_pairs=8,auxiliary_seed=921)
        save("manifest.json",m)
    if args.short_instruction:
        from peft import PeftModel
        model=PeftModel.from_pretrained(model,HERE/"sailor2_archived_dialogue/adapter_epoch1")
        evaluate("control_short")
        model=model.unload()
        torch.manual_seed(42)
    model = get_peft_model(model,LoraConfig(r=8,lora_alpha=16,lora_dropout=.05,target_modules=["q_proj","v_proj","o_proj"],task_type="CAUSAL_LM"))
    if args.weighted_numbers:
        digit_ids = torch.tensor([any(c.isdecimal() for c in tok.convert_ids_to_tokens(i))
                                  for i in range(len(tok))], device="cuda")
        if args.numeric_choice:
            digit_columns = digit_ids.nonzero().flatten()
            digit_ranks = digit_ids.long().cumsum(0) - 1
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=lr)
    seq = []
    idf_batches = {}
    if args.target_idf:
        import math
        from collections import Counter
        idf = {}
        for lang in ("vi","mvn"):
            freq=Counter(token for pair in pairs for token in set(tok.encode(pair[lang],add_special_tokens=False)))
            idf[lang]={token:1+math.log((1+len(pairs))/(1+count)) for token,count in freq.items()}
    rejected={}
    decisions={r["pair_id"]:r for r in lines(preference_file)} if args.reviewed_preferences else {}
    assert set(decisions).issubset({r["pair_id"] for r in pairs})
    for r in pairs:
        for a,b in [("vi","mvn"),("mvn","vi")]:
            source_text=r[a]
            if args.spoken_input and hashlib.sha256((r["pair_id"]+a).encode()).digest()[0]<128:
                from paired_diagnostic import spoken_text
                source_text=spoken_text(source_text)
            src = tok.encode(prompt(source_text,a+"_to_"+b),add_special_tokens=False)
            dst = tok.encode(r[b],add_special_tokens=False)+[eos]
            seq.append((src+dst,[-100]*len(src)+dst))
            if args.target_idf:
                importance=[idf[b][t] for t in dst[:-1]]+[1.]
                avg=sum(importance)/len(importance)
                idf_batches[tuple(src+dst)]=[0.]*len(src)+[0.5+0.5*v/avg for v in importance]
            if (args.bilingual_contrasts or args.numeric_preferences) and (r["pair_id"],a) in bilingual_negatives:
                alternative=bilingual_negatives[(r["pair_id"],a)]
                assert alternative!=r[b]
                rejected[tuple(src+dst)]=(src,tok.encode(alternative,add_special_tokens=False)+[eos])
            if a=="mvn" and r["pair_id"] in decisions:
                judged=decisions[r["pair_id"]]
                assert judged["mvn"]==r[a] and judged["reference"]==r[b] and judged["generated"]!=r[b]
                negative=tok.encode(judged["generated"],add_special_tokens=False)+[eos]
                rejected[tuple(src+dst)]=(src,negative)
    if args.acoustic_input:
        path=OUT/"train_mvn_to_vi.jsonl"
        extras=lines(path)
        manifest=read(OUT/"manifest.json")
        assert manifest["pairs"]==read(HERE/"sailor2_archived_dialogue/manifest.json")["pairs"]
        assert len({r["pair_id"] for r in extras})==len(extras)
        for r in extras:
            assert r["direction"]=="mvn_to_vi" and r["all_agree"] and r["split"]=="historical_train"
            src=tok.encode(prompt(r["source"],r["direction"]),add_special_tokens=False)
            dst=tok.encode(r["target"],add_special_tokens=False)+[eos]
            seq.append((src+dst,[-100]*len(src)+dst))
        manifest.update(asr_source_ids=[r["pair_id"] for r in extras], directional_train_examples=len(seq),
                        asr_input_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        save("manifest.json",manifest)
    if args.target_dropout:
        manifest=read(OUT/"manifest.json")
        expected=read(HERE/"sailor2_archived_dialogue/manifest.json")["pairs"]
        if args.parallel_archive:
            archive_path=HERE/"sailor2_parallel_archive/train.jsonl"
            expected=expected+[r["pair_id"] for r in lines(archive_path)]
            manifest["extra_data_sha256"]=hashlib.sha256(archive_path.read_bytes()).hexdigest()
        if args.contiguous or args.turn_pairs:
            expected=[replacements[i]["pair_id"] if i in replacements else i for i in expected]
            manifest["windows_sha256"]=hashlib.sha256(window_path.read_bytes()).hexdigest()
        if args.date_provenance:
            expected=[date_replacements[i]["pair_id"] if i in date_replacements else i for i in expected]
            expected.extend(r["pair_id"] for r in date_rows if not r["synthetic"])
            manifest["date_data_sha256"]=hashlib.sha256(date_path.read_bytes()).hexdigest()
        if args.direction_repair or args.archive_mix:
            expected.extend(r["pair_id"] for r in repairs)
            manifest["archive_mix_sha256" if args.archive_mix else "direction_repair_sha256"]=hashlib.sha256(repair_path.read_bytes()).hexdigest()
        if args.target_idf:
            assert expected==read(HERE/"sailor2_archive_mix/manifest.json")["pairs"]
            manifest.update(idf_weight="0.5 uniform + 0.5 smoothed target-language train IDF normalized per sequence")
        assert manifest["pairs"]==expected
        drop_rng=torch.Generator(device="cuda").manual_seed(417)
        manifest.update(target_embedding_dropout=.15,dropout_seed=417)
        save("manifest.json",manifest)
    rng = random.Random(42)
    epochs=range(1,5) if args.preference_schedule else ((1,) if args.calendar else (1,2))
    for epoch in epochs:
        model.train()
        rng.shuffle(seq)
        for pos in range(0,len(seq),4):
            batch=seq[pos:pos+4]
            w=max(len(x) for x,_ in batch)
            x=torch.tensor([a+[tok.pad_token_id]*(w-len(a)) for a,_ in batch],device="cuda")
            y=torch.tensor([b+[-100]*(w-len(b)) for _,b in batch],device="cuda")
            mask=torch.tensor([[1]*len(a)+[0]*(w-len(a)) for a,_ in batch],device="cuda")
            opt.zero_grad(set_to_none=True)
            if args.weighted_numbers:
                if args.target_dropout:
                    drop=(torch.rand(x.shape,device=x.device,generator=drop_rng)<.15) & (y!=-100) & (x!=eos)
                    emb=model.get_input_embeddings()(x).masked_fill(drop.unsqueeze(-1),0)
                    logits=model(inputs_embeds=emb,attention_mask=mask,use_cache=False).logits[:, :-1]
                else:
                    logits=model(input_ids=x,attention_mask=mask,use_cache=False).logits[:, :-1]
                targets=y[:, 1:]
                token_loss=torch.nn.functional.cross_entropy(
                    logits.float().reshape(-1, logits.size(-1)), targets.reshape(-1),
                    reduction="none").view_as(targets)
                weights=(1 + digit_ids[targets.clamp_min(0)].float()) * (targets != -100)
                if args.target_idf:
                    importance=[idf_batches[tuple(tokens)]+[0.]*(w-len(tokens)) for tokens,_ in batch]
                    weights=weights*torch.tensor(importance,device=x.device)[:,1:]
                loss=(weights * token_loss).sum() / weights.sum()
                if args.pair_alignment:
                    loss=loss+.2*paired_loss(model,tok,alignment_rng.sample(pairs,8))
                if args.reviewed_preferences or args.bilingual_contrasts or args.numeric_preferences:
                    penalties=[]
                    for i,(tokens,_) in enumerate(batch):
                        if tuple(tokens) not in rejected:
                            continue
                        source,wrong=rejected[tuple(tokens)]
                        if args.token_contrasts:
                            right=tokens[len(source):]
                            offset=next(j for j,(a,b) in enumerate(zip(right,wrong)) if a!=b)
                            choices=logits[i,len(source)+offset-1].float()
                            penalties.append(torch.relu(.2 + choices[wrong[offset]] - choices[right[offset]]))
                            continue
                        joined=torch.tensor([source+wrong],device="cuda")
                        prediction=model(input_ids=joined,use_cache=False).logits[0,len(source)-1:-1]
                        wrong_loss=torch.nn.functional.cross_entropy(prediction.float(),joined[0,len(source):])
                        right_loss=token_loss[i][targets[i]!=-100].mean()
                        penalties.append(torch.relu(.2 + right_loss - wrong_loss))
                    if penalties:
                        loss=loss+.15*torch.stack(penalties).mean()
                if args.numeric_choice:
                    numeric = (targets != -100) & digit_ids[targets.clamp_min(0)]
                    if numeric.any():
                        choices = logits[numeric].index_select(1,digit_columns).float()
                        target_index = digit_ranks[targets[numeric]]
                        loss = loss + 0.2 * torch.nn.functional.cross_entropy(choices,target_index)
            else:
                loss=model(input_ids=x,attention_mask=mask,labels=y,use_cache=False).loss
            if not torch.isfinite(loss): raise ValueError("Non-finite loss")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
            opt.step()
            if args.calendar and not args.preference_schedule and pos//4+1==(len(seq)+7)//8:
                model.save_pretrained(OUT/"adapter_half")
                evaluate("half")
                model.train()
        model.save_pretrained(OUT/f"adapter_epoch{epoch}")
        evaluate(f"epoch{epoch}")
        if args.preference_schedule:
            from v37_reference_choice import measure
            probes=[dict(id=r["pair_id"],input=r["mvn"],reference=r["reference"],direction="mvn_to_vi",group="train",alternative=r["generated"])
                    for r in decisions.values()]
            probes.extend(dict(r,group="dev",alternative=r["project"]) for r in cases
                          if r["group"]=="service/mvn_to_vi" and r["project"]!=r["reference"])
            ranks=measure(model,tok,[],probes,"alternative")["reference_vs_generated"]
            save(f"rank_epoch{epoch}.json",ranks)
            print("preference wins",epoch,{g:sum(r["scores"][0]>r["scores"][1] for r in ranks if r["group"]==g) for g in ("train","dev")},flush=True)


if __name__=="__main__":
    main()
