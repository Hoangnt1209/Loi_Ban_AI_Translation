"""Train a bilingual text-only LoRA from the publisher's pinned Sailor2 checkpoint."""
import argparse
import csv
import hashlib
import io
import json
import random
import sys
from pathlib import Path

import requests

from paired_diagnostic import ROOT, system_prompt

HERE = Path(__file__).resolve().parent
PACKAGE = ROOT / "qwen25_hmong_mvn_package"
sys.path.insert(0, str(PACKAGE / "sailor2_balanced_2k"))
from build_article_holdout import CORPUS, MANIFEST, ReferenceIndex
from train_asr_noise_control import AutoTokenizer, fit, load_base, scores, summarize, torch


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--learning-rate", type=float, default=1e-5)
    mixture = parser.add_mutually_exclusive_group()
    mixture.add_argument("--mix-dialogue", action="store_true")
    mixture.add_argument("--append", choices=("dialogue", "news"))
    args = parser.parse_args()
    suffix = "" if args.learning_rate == 1e-5 else f"_{args.learning_rate:g}"
    revision = "51b48ecd7c0629e4c79dc927a0445e6b671d8692"
    base = Path.home() / ".cache/huggingface/hub/models--sail--Sailor2-1B-Chat/snapshots" / revision
    with (base / "model.safetensors").open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    assert digest == "3dd03235ed8fa190979856875c523d4e50b20577fa1b188f7075d6b8d22a09d7"
    manifest = read(MANIFEST)
    raw = CORPUS.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["source_sha256"]
    corpus = {d["pair_id"]: d for d in map(json.loads, raw.splitlines())}
    approved_sources = read(PACKAGE / "data_codex_vov4/source_provenance_review.json")
    assert not approved_sources["issues"]
    cited = {d["row"]: set(d["vov4_vi_candidate_ids"]) for d in approved_sources["aligned_excerpts"]}
    used_articles = set(manifest["test"]["article_ids"] + manifest["dev"]["article_ids"])
    for r in read(HERE / "backtranslation_probe.json")["rows"]:
        used_articles.add(corpus[r["id"]]["ref_vov4_id"])
    previous = read(HERE / "paraphrase_lora.json")
    used_articles.update(corpus[i]["ref_vov4_id"] for i in previous["variants"])
    for rows in read(HERE / "uncertain_words.json")["groups"].values():
        used_articles.update(r["id"].split("_")[1] for r in rows["rows"] if r["id"].startswith("vov4_"))
    avoid = [corpus[i] for split in ("test", "dev") for i in manifest[split]["pair_ids"]]
    excluded_vi_articles = set().union(*(cited[r["source_archive"].split("/", 1)[-1]]
                                         for r in corpus.values() if r["source"] == "vov4_human_aligned"
                                         and r["ref_vov4_id"] in used_articles))
    deck = read(ROOT / "hmong_recording_kit/remote/deck.json")["prompts"] + read(HERE / "dialogue_probes.json")
    avoid.extend(dict(pair_id=r["id"], vi=r["vi"], mvn=r["mvn"]) for r in deck if r.get("vi") and r.get("mvn"))
    index = ReferenceIndex(avoid)
    pairs = [r for r in corpus.values() if r["source"] == "vov4_human_aligned"
             and Path(r["source_archive"].split("/", 1)[-1]).as_posix() in cited
             and not excluded_vi_articles.intersection(cited[r["source_archive"].split("/", 1)[-1]])
             and r["ref_vov4_id"] not in used_articles and not index.match(r)]
    assert pairs
    if args.append:
        suffix += "_append_" + args.append
    if args.append == "news":
        pairs.extend(random.Random(42).sample(pairs, len(pairs) // 2))
    if args.mix_dialogue or args.append == "dialogue":
        if args.mix_dialogue:
            suffix += "_dialogue"
        inventory = read(HERE / "stage1_thaikami_inventory.json")
        response = requests.get(inventory["source"], timeout=30)
        response.raise_for_status()
        assert hashlib.sha256(response.content).hexdigest() == inventory["source_sha256"]
        published = list(csv.DictReader(io.StringIO(response.content.decode("utf-8-sig"), newline=None)))
        pool = []
        for i in inventory["language_check"]["expected_direction_ids"]:
            item = published[i - 1]
            row = dict(pair_id=f"thaikami-{i}", vi=item["tgt"].strip(), mvn=item["src"].strip())
            if not index.match(row):
                pool.append(row)
        rng = random.Random(42)
        rng.shuffle(pool)
        slots = rng.sample(range(len(pairs)), len(pairs) // 2)
        accepted = []
        for row in pool:
            if not ReferenceIndex(accepted + pairs).match(row):
                accepted.append(row)
            if len(accepted) == len(slots):
                break
        assert len(accepted) == len(slots)
        if args.append:
            pairs.extend(accepted)
        else:
            for slot, row in zip(slots, accepted):
                pairs[slot] = row
    template = {}
    training, cases = [], []
    for a, b, instruction in [
            ("vi", "mvn", "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):"),
            ("mvn", "vi", "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:")]:
        direction = a + "_to_" + b
        template[direction] = f"<|im_start|>system\n{system_prompt()}<|im_end|>\n<|im_start|>user\n{instruction}\n"
        training.extend(dict(text=r[a], target=r[b], direction=direction) for r in pairs)
        for i in manifest["dev"]["pair_ids"]:
            r = corpus[i]
            cases.append(dict(id=i, direction=direction, group=direction, input=r[a], reference=r[b]))
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, padding_side="left")
    tok.pad_token = tok.pad_token or tok.eos_token
    torch.manual_seed(42)
    model = load_base(base)
    summarize(model, tok, template, cases, "published")
    order = list(range(len(training))) * 3
    random.Random(42).shuffle(order)
    model = fit(model, tok, template, training, order, learning_rate=args.learning_rate)
    summarize(model, tok, template, cases, "adapted")
    out = dict(source="sail/Sailor2-1B-Chat", revision=revision, weights_sha256=digest,
               scope="Article-separated written development validation. Publisher pretraining exposure unknown. No ASR or final evaluation.",
               training_pair_ids=[r["pair_id"] for r in pairs], epochs=3, seed=42, learning_rate=args.learning_rate,
               scores={k: scores(cases, k) for k in ("published", "adapted")}, cases=cases)
    (HERE / f"stage1_published_base{suffix}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf8")
    model.save_pretrained(HERE / f"stage1_published_lora{suffix}")


if __name__ == "__main__":
    main()
