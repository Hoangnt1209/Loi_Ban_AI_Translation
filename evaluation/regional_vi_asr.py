"""Run packaged Vietnamese Zipformer on all ViMD validation clips for one province.

Reads metadata first and only streams audio row groups containing selected IDs.
Only aggregate metrics, individual edit counts and source hashes are persisted.
"""

import argparse
import hashlib
import io
import json
from math import gcd
from pathlib import Path

import pyarrow.parquet as pq
import soundfile as sf
from huggingface_hub import HfFileSystem
from rapidfuzz.distance import Levenshtein
from scipy.signal import resample_poly

from paired_diagnostic import file_sha256, spoken_text, vietnamese_files, zipformer


DATASET = "nguyendv02/ViMD_Dataset"
REVISION = "3a5b30157034e7eadd5c75fae1a820c6f9383398"


def run(province, output, comparison, review_rows=False, joiner=None):
    fs = HfFileSystem()
    root = f"datasets/{DATASET}@{REVISION}/data"
    shards = sorted(fs.glob(root + "/valid-*.parquet"))
    files = vietnamese_files(comparison)
    if joiner is not None:
        files[2] = joiner
    recognize = zipformer(*files)
    rows = []
    seen = set()
    for shard in shards:
        with fs.open(shard, "rb", block_size=65536) as stream:
            parquet = pq.ParquetFile(stream)
            for group in range(parquet.num_row_groups):
                metadata = parquet.read_row_group(group, columns=["province_name", "filename", "speakerID", "text"])
                chosen = [i for i, name in enumerate(metadata["province_name"].to_pylist()) if name == province]
                if not chosen:
                    continue
                print(Path(shard).name, "row group", group, "clips", len(chosen), flush=True)
                column = parquet.read_row_group(group, columns=["audio"])["audio"]
                for i in chosen:
                    name = metadata["filename"][i].as_py()
                    if name in seen:
                        raise ValueError(f"Duplicate utterance ID: {name}")
                    seen.add(name)
                    data = column[i].as_py()["bytes"]
                    samples, rate = sf.read(io.BytesIO(data), dtype="float32", always_2d=True)
                    samples = samples.mean(axis=1)
                    duration = len(samples) / rate
                    if rate != 16000:
                        factor = gcd(rate, 16000)
                        samples = resample_poly(samples, 16000//factor, rate//factor)
                    ref = spoken_text(metadata["text"][i].as_py())
                    decoded = recognize(samples)
                    hyp = spoken_text(decoded)
                    if not ref:
                        raise ValueError(f"Empty reference: {name}")
                    rows.append(dict(id=name, speaker=metadata["speakerID"][i].as_py(),
                                     audio_sha256=hashlib.sha256(data).hexdigest(),
                                     transcript_sha256=hashlib.sha256(ref.encode()).hexdigest(),
                                     seconds=round(duration, 3), words=len(ref.split()),
                                     word_edits=Levenshtein.distance(ref.split(), hyp.split()),
                                     characters=len(ref.replace(" ", "")),
                                     character_edits=Levenshtein.distance(ref.replace(" ", ""), hyp.replace(" ", ""))))
                    if review_rows:
                        rows[-1].update(transcript=metadata["text"][i].as_py(), asr=decoded)
                del column
    if not rows:
        raise ValueError(f"No validation clips for {province}")
    sums = {k: sum(r[k] for r in rows) for k in ("seconds", "words", "word_edits", "characters", "character_edits")}
    summary = dict(n=len(rows), speakers=len({r["speaker"] for r in rows}), **sums,
                   wer=100*sums["word_edits"]/sums["words"], cer=100*sums["character_edits"]/sums["characters"])
    report = dict(dataset=DATASET, revision=REVISION, split="valid", province=province,
                  selection="All clips with the province label across all validation shards, no model-based selection.",
                  shards_scanned=len(shards), scope="Real Vietnamese broadcast audio, no MVN translation references.",
                  asr_files={p.name:file_sha256(p) for p in files}, summary=summary, rows=rows)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--province", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zipformer-150m", type=Path, help="Local directory of the comparison checkpoint")
    parser.add_argument("--review-rows", action="store_true", help="Include source transcript and model reading for local review")
    parser.add_argument("--joiner", type=Path, help="Use an experimental joiner with the same encoder and decoder")
    args = parser.parse_args()
    run(args.province, args.output, args.zipformer_150m, args.review_rows, args.joiner)
