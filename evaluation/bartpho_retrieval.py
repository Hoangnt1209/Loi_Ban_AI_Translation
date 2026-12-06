"""Frozen encoder retrieval on screened development pairs, with a character baseline."""
import json
from pathlib import Path

import numpy as np
import sentencepiece
import torch
from huggingface_hub import hf_hub_download
from sklearn.feature_extraction.text import TfidfVectorizer
from transformers import MBartConfig, MBartModel


def ranks(similarities):
    # Average rank for ties. Top-k credit requires the entire tie to fit.
    gold = np.diag(similarities)[:, None]
    low = (similarities > gold).sum(axis=1) + 1
    high = (similarities >= gold).sum(axis=1)
    return dict(top1=int((high <= 1).sum()), top5=int((high <= 5).sum()),
                median_rank=float(np.median((low + high) / 2)))


def main():
    folder = Path(__file__).resolve().parent / "daily_qa_round"
    def read(name):
        return json.loads((folder / name).read_bytes())
    spec = read("bartpho_tokenizer_research.json")
    def fetch(name):
        return hf_hub_download(spec["repo"], name, revision=spec["revision"])
    ids = {r["id"] for r in read("v37_regression_overlap.json")["rows"]
           if r["clean"] and r["group"] == "validation"}
    rows = [r for r in read("results.json")["cases"]
            if r["id"] in ids and r["direction"] == "vi_to_mvn"]
    assert len(rows) == len(ids) == 61
    texts = [r[key] for key in ("input", "reference") for r in rows]
    torch.set_num_threads(2)
    model = MBartModel(MBartConfig.from_json_file(fetch("config.json"))).eval()
    model.load_state_dict(torch.load(fetch("pytorch_model.bin"), weights_only=True))
    vocab = {s: i for i, s in enumerate(["<s>", "<pad>", "</s>", "<unk>"])}
    for line in Path(fetch("dict.txt")).read_text(encoding="utf8").splitlines():
        vocab.setdefault(line.split()[0], len(vocab))
    sp = sentencepiece.SentencePieceProcessor(model_file=fetch("sentencepiece.bpe.model"))
    sp.set_vocabulary(list(vocab))
    vectors = []
    with torch.inference_mode():
        for text in texts:
            pieces = sp.encode(text, out_type=str)
            tokens = torch.tensor([[0, *[vocab[p] for p in pieces], 2]])
            vectors.append(model.encoder(tokens).last_hidden_state[0, 1:-1].mean(0))
    features = torch.nn.functional.normalize(torch.stack(vectors))
    n = len(rows)
    chars = TfidfVectorizer(analyzer="char", ngram_range=(2, 4)).fit_transform(texts)
    matrices = {"encoder_mean_cosine": (features[:n] @ features[n:].T).numpy(),
                "char_tfidf": (chars[:n] @ chars[n:].T).toarray()}
    report = dict(n=n, revision=spec["revision"], split="screened validation", scores={})
    for name, matrix in matrices.items():
        report["scores"][name] = {"vi_to_mvn": ranks(matrix), "mvn_to_vi": ranks(matrix.T)}
    print(report)
    (folder / "bartpho_retrieval.json").write_text(json.dumps(report, indent=2), encoding="utf8")


if __name__ == "__main__":
    main()
