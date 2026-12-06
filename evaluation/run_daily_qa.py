"""Evaluate train-only dialogue LoRAs on frozen written development sets."""

import csv, hashlib, json, os, random
from pathlib import Path
from audit_train_conflicts import eligible_pairs
from stage1_published_base import (
    HERE,
    PACKAGE,
    read,
    fit,
    load_base,
    AutoTokenizer,
    torch,
    scores,
    summarize,
    system_prompt,
)

D = HERE / "daily_qa_round"


def rows(p):
    return list(map(json.loads, p.read_bytes().splitlines()))


pairs = rows(D / "train_dialogues.jsonl")
replay = rows(PACKAGE / "data_vov4_synthetic_text/train_pairs.jsonl")
base = Path(os.environ["TEMP"]) / "monglink-sailor2-attention-blend-hf"
trial_name = os.environ.get("DAILY_QA_SERVICE")
scale_trial = trial_name in {"v37_scale1000", "v37_scale_full", "v37_scale1000_aligned"}
v37_trial = scale_trial or trial_name in {"v37_service", "v37_paired_order", "v37_vov_replay", "v37_vov_matched"}
if v37_trial:
    base = PACKAGE / "merged_sailor2_hmong_v3_7"
result_file = D / ("v37_bf16.json" if v37_trial else "results.json")
tok = AutoTokenizer.from_pretrained(base, padding_side="left", local_files_only=True)
tok.pad_token = tok.pad_token or tok.eos_token
prior = read(HERE / "daily_translation_48/results.json")
cases = [
    dict(
        id=r["id"],
        direction=r["direction"],
        group="regression/" + r["direction"],
        input=r["input"],
        reference=r["reference"],
        round48=r["candidate"],
    )
    for r in prior["rows"]
]
for r in read(HERE / "stage1_published_base_0.0002.json")["cases"]:
    cases.append(
        dict(
            id=r["id"],
            direction=r["direction"],
            group="validation/" + r["direction"],
            input=r["input"],
            reference=r["reference"],
        )
    )
templates = {}


def expand(pairs):
    training = []
    for a, b, instr in [
        ("vi", "mvn", "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"),
        ("mvn", "vi", "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"),
    ]:
        d = a + "_to_" + b
        templates[d] = (
            f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instr}\n"
        )
        training.extend(dict(text=r[a], target=r[b], direction=d) for r in pairs)
    return training


result = {}
settings = [("base", [], 0, 0), ("qa", [], 4e-5, 3), ("qa_replay", replay, 2e-5, 1)]
if trial_name in {"blend_scale1000", "blend_thaikami_mix", "blend_key1000"}:
    from stage1_published_base import CORPUS

    previous = read(result_file)
    assert Path(previous["base"]) == base
    result, cases = previous["results"], previous["cases"]
    assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == read(D / "scaleup_train_inventory.json")["source_sha256"]
    corpus = {r["pair_id"]: r for r in rows(CORPUS)}
    ids = read(D / "v37_scale1000_ids.json")
    assert len(set(ids)) == len(ids) == 1000
    pairs = [corpus[k] for k in ids]
    if trial_name == "blend_thaikami_mix":
        additions = rows(D / "thaikami_mix_train.jsonl")
        slots = [i for i, r in enumerate(pairs) if r["area"] == "daily" and r["source"] == "vov4_grounded_dialogue"]
        for new in additions:
            i = min(slots, key=lambda j: sum(abs(len(pairs[j][s].split()) - len(new[s].split())) for s in ("vi", "mvn")))
            slots.remove(i)
            pairs[i] = new
    settings = [(trial_name, [], 1e-5, 1)]
if v37_trial:
    settings = [("v37_base", [], 0, 0), ("v37_service", rows(D / "service_train.jsonl") * 2, 2e-5, 2)]
    if scale_trial:
        from stage1_published_base import CORPUS
        from build_article_holdout import normalize
        from rapidfuzz import fuzz, process
        import re

        previous = read(result_file)
        assert Path(previous["base"]) == base
        result, cases = previous["results"], previous["cases"]
        inventory = read(D / "scaleup_train_inventory.json")
        assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == inventory["source_sha256"]
        corpus = {r["pair_id"]: r for r in rows(CORPUS)}
        held_fragments = {side: [] for side in ("vi", "mvn")}

        def fragments(text):
            return [normalize(s) for s in re.split(r"[.!?;,\n]+", text) if len(normalize(s).split()) >= 5]

        for case in cases:
            if case["direction"] == "vi_to_mvn":
                for side, field in (("vi", "input"), ("mvn", "reference")):
                    held_fragments[side].extend(fragments(case[field]))
        pairs = []
        for key in inventory["pair_ids"]:
            row = corpus[key]
            if any(process.extractOne(s, held_fragments[side], scorer=fuzz.ratio, score_cutoff=88)
                   for side in held_fragments for s in fragments(row[side])):
                continue
            pairs.append(row)
        random.Random(42).shuffle(pairs)
        if trial_name == "v37_scale1000_aligned":
            control = pairs[:1000]
            assert [r["pair_id"] for r in control] == read(D / "v37_scale1000_ids.json")
            for new in pairs[1000:]:
                if new["source"] != "vov4_human_aligned":
                    continue
                available = [i for i, r in enumerate(control)
                             if r["source"] == "vov4_grounded_dialogue" and r["topic"] == new["topic"]]
                i = min(available, key=lambda i: sum(abs(len(control[i][s].split()) - len(new[s].split()))
                                                     for s in ("vi", "mvn")))
                control[i] = new
            pairs = control
        if trial_name == "v37_scale1000":
            pairs = pairs[:1000]
            assert len(pairs) == 1000
        (D / (trial_name + "_ids.json")).write_text(json.dumps([r["pair_id"] for r in pairs]), encoding="utf8")
        settings = [(trial_name, [], 1e-5, 1)]
    if trial_name == "v37_paired_order":
        previous = read(result_file)
        assert Path(previous["base"]) == base
        result, cases = previous["results"], previous["cases"]
        settings = [(trial_name, rows(D / "service_train.jsonl") * 2, 2e-5, 2)]
    if trial_name in {"v37_vov_replay", "v37_vov_matched"}:
        from stage1_published_base import CORPUS, MANIFEST, ReferenceIndex

        previous = read(result_file)
        assert Path(previous["base"]) == base
        result, cases = previous["results"], previous["cases"]
        corpus = {r["pair_id"]: r for r in rows(CORPUS)}
        manifest = read(MANIFEST)
        assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == manifest["source_sha256"]
        held = [corpus[k] for split in ("dev","test") for k in manifest[split]["pair_ids"]]
        excluded_articles = set(manifest["dev"]["article_ids"] + manifest["test"]["article_ids"])
        held.extend(dict(pair_id=r["id"],vi=r["input"],mvn=r["reference"])
                    for r in cases if r["direction"] == "vi_to_mvn")
        index = ReferenceIndex(held)
        originals = []
        for key in read(HERE / "stage1_published_base_0.0002.json")["training_pair_ids"]:
            row = corpus[key]
            assert row["ref_vov4_id"] not in excluded_articles and row["source"] == "vov4_human_aligned"
            if not index.match(row) and not ReferenceIndex(originals).match(row):
                originals.append(row)
        (D / "v37_vov_replay_ids.json").write_text(json.dumps([r["pair_id"] for r in originals],indent=2),encoding="utf8")
        settings = [(trial_name, rows(D / "service_train.jsonl") * 2 + originals, 2e-5, 2)]
if os.environ.get("DAILY_QA_SERVICE") in {"1", "appointment", "article_mix", "equal_turn", "explicit_replies"}:
    previous = read(D / "results.json")
    result, cases = previous["results"], previous["cases"]
    gate = read(D / "service_gate.json")
    assert (
        hashlib.sha256((D / "service_train.jsonl").read_bytes()).hexdigest()
        == gate["training_sha256"]
    )
    settings = [("service", rows(D / "service_train.jsonl") * 2, 2e-5, 2)]
    if os.environ["DAILY_QA_SERVICE"] == "explicit_replies":
        service = rows(D / "service_train.jsonl")
        edits = {(r["dialogue_id"], r["turn"]): r for r in rows(D / "explicit_replies.jsonl")}
        assert edits
        revised = [edits.get((r["dialogue_id"], r["turn"]), r) for r in service]
        settings = [("explicit_replies", revised * 2, 2e-5, 2)]
    if os.environ["DAILY_QA_SERVICE"] == "equal_turn":
        settings = [("equal_turn", rows(D / "service_train.jsonl") * 2, 2e-5, 2)]
    if os.environ["DAILY_QA_SERVICE"] == "article_mix":
        from stage1_published_base import CORPUS, MANIFEST, ReferenceIndex

        corpus = {r["pair_id"]: r for r in rows(CORPUS)}
        manifest = read(MANIFEST)
        assert hashlib.sha256(CORPUS.read_bytes()).hexdigest() == manifest["source_sha256"]
        held = set(manifest["dev"]["article_ids"] + manifest["test"]["article_ids"])
        train_ids = read(HERE / "stage1_published_base_0.0002.json")["training_pair_ids"]
        shuffled = random.Random(42).sample(train_ids, len(train_ids))
        service = rows(D / "service_train.jsonl")
        articles = {}
        for key in shuffled:
            r = corpus[key]
            assert r["ref_vov4_id"] not in held
            articles.setdefault(r["ref_vov4_id"], r)
            if len(articles) == len(service):
                break
        assert len(articles) == len(service)
        references = [corpus[key] for split in ("dev", "test") for key in manifest[split]["pair_ids"]]
        references.extend(
            dict(pair_id=r["id"], vi=r["input"], mvn=r["reference"])
            for r in cases if r["direction"] == "vi_to_mvn"
        )
        index = ReferenceIndex(references)
        assert not any(index.match(r) for r in articles.values())
        (D / "article_mix_ids.json").write_text(
            json.dumps([r["pair_id"] for r in articles.values()], indent=2), encoding="utf8"
        )
        settings = [("article_mix", service + list(articles.values()), 2e-5, 2)]
    if os.environ["DAILY_QA_SERVICE"] == "appointment":
        service = rows(D / "service_train.jsonl")
        appointment = rows(D / "appointment_train.jsonl")
        assert 0 < len(appointment) <= len(service)
        settings = [
            (
                "appointment",
                service + appointment + service[len(appointment) :],
                2e-5,
                2,
            )
        ]
for arm, extra, lr, epochs in settings:
    accepted = eligible_pairs(pairs + extra, rows(D / "ambiguous_archive_rows.jsonl"))
    tr = expand(accepted)
    torch.manual_seed(42)
    model = load_base(base)
    if epochs:
        order = list(range(len(tr))) * epochs
        random.Random(42).shuffle(order)
        if arm == "v37_paired_order":
            rng = random.Random(42)
            pair_order = list(range(len(accepted))) * epochs
            rng.shuffle(pair_order)
            order = []
            for first in pair_order:
                both = [first, first + len(accepted)]
                rng.shuffle(both)
                order.extend(both)
        if arm == "v37_vov_matched":
            original_mix = eligible_pairs(pairs + rows(D / "service_train.jsonl") * 2,
                                          rows(D / "ambiguous_archive_rows.jsonl"))
            budget = result["v37_service"].get("sample_presentations")
            if budget is None:
                budget = int(len(original_mix) * 2 * result["v37_service"]["epochs"])
            order = order[:budget]
        target_options = {"target_modules": ("q_proj", "k_proj", "o_proj")} if arm == "blend_key1000" else {}
        model = fit(model, tok, templates, tr, order, learning_rate=lr, equal_turn_weight=arm == "equal_turn", **target_options)
    summarize(model, tok, templates, cases, arm)
    result[arm] = dict(scores=scores(cases, arm), epochs=epochs, lr=lr)
    if epochs:
        result[arm]["sample_presentations"] = len(order)
        result[arm]["direction_counts"] = {d:sum(tr[i]["direction"] == d for i in order) for d in templates}
        result[arm]["epochs"] = len(order) / len(tr)
    result[arm]["quarantined_pair_occurrences"] = len(pairs + extra) - len(accepted)
    if epochs:
        model.save_pretrained(D / ("adapter_" + arm))
    result_file.write_text(
        json.dumps(
            dict(
                base=str(base),
                data_sha256=hashlib.sha256(
                    (D / "train_dialogues.jsonl").read_bytes()
                ).hexdigest(),
                results=result,
                cases=cases,
            ),
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf8",
    )
    del model
    torch.cuda.empty_cache()
with (D / ("v37_comparison.csv" if v37_trial else "comparison.csv")).open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cases[0]))
    w.writeheader()
    w.writerows(cases)
