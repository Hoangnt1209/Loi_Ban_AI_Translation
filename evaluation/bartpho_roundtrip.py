"""Test round-trip preservation using the published BARTpho syllable vocabulary."""
import json
import unicodedata
from collections import Counter
from pathlib import Path

import requests
import sentencepiece as spm


def normalized(text):
    return " ".join(unicodedata.normalize("NFC", text).split())


def measure(processor, vocab, observations):
    stats = Counter()
    examples = []
    for key, original in observations:
        pieces = processor.encode(original, out_type=str)
        mapped = [piece if piece in vocab else "<unk>" for piece in pieces]
        restored = "".join(mapped).replace("▁", " ").strip()
        stats["rows"] += 1
        stats["pieces"] += len(pieces)
        stats["unknown_pieces"] += mapped.count("<unk>")
        stats["rows_with_unknown"] += "<unk>" in mapped
        stats["raw_exact"] += restored == original
        stats["normalized_exact"] += normalized(restored) == normalized(original)
        if normalized(restored) != normalized(original) and len(examples) < 3:
            examples.append(dict(id=key, original=original, restored=restored))
    return dict(stats=stats, examples=examples)


def main():
    folder = Path(__file__).resolve().parent / "daily_qa_round"
    read = lambda name: json.loads((folder / name).read_bytes())
    config = read("bartpho_tokenizer_research.json")
    base = f"https://huggingface.co/{config['repo']}/resolve/{config['revision']}/"
    def get(name):
        response = requests.get(base + name, timeout=30)
        response.raise_for_status()
        return response.content
    vocab = {line.split()[0] for line in get("dict.txt").decode().splitlines() if line.strip()}
    model = get("sentencepiece.bpe.model")
    original = spm.SentencePieceProcessor(model_proto=model)
    restricted = spm.SentencePieceProcessor(model_proto=model)
    restricted.set_vocabulary(sorted(vocab))
    ids = set(read("v37_scale1000_ids.json"))
    corpus = folder.parents[1] / "qwen25_hmong_mvn_package/data_corpus_30k_service/pairs.jsonl"
    train = [r for r in map(json.loads, corpus.read_bytes().splitlines()) if r["pair_id"] in ids]
    assert len(train) == len(ids) == 1000
    groups = {r["id"]: r["group"] for r in read("v37_regression_overlap.json")["rows"] if r["clean"]}
    panels = {"train": train}
    for r in read("results.json")["cases"]:
        if r["direction"] == "vi_to_mvn" and r["id"] in groups:
            panels.setdefault(groups[r["id"]], []).append(dict(pair_id=r["id"], vi=r["input"], mvn=r["reference"]))
    results = {}
    for group, rows in panels.items():
        for language in ("vi", "mvn"):
            values = [(r["pair_id"], r[language]) for r in rows]
            scores = {name: measure(proc, vocab, values) for name, proc in
                      (("original", original), ("restricted", restricted))}
            results[group+"/"+language] = scores
            print(group, language, {k:v["stats"] for k,v in scores.items()})
    (folder / "bartpho_roundtrip.json").write_text(json.dumps(dict(revision=config["revision"], panels=results),
                                                            ensure_ascii=False, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
