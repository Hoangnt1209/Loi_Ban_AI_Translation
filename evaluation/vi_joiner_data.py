"""Build a speaker-disjoint Cao Bang development pilot from the public ViMD train partition."""
import hashlib
import json
import random
import tempfile
from pathlib import Path

import pyarrow.parquet as pq
from huggingface_hub import HfFileSystem
from rapidfuzz import fuzz, process

HERE = Path(__file__).parent
CACHE = Path(tempfile.gettempdir()) / "monglink-vi-joiner"
REV = "3a5b30157034e7eadd5c75fae1a820c6f9383398"


def main():
    fs = HfFileSystem()
    root = f"datasets/nguyendv02/ViMD_Dataset@{REV}/data"
    records = []
    excluded = set()
    compare_texts = []
    for split in ("valid","test"):
        # The release is sorted by province code. Scan every shard's metadata
        # to exclude the authors' Cao Bang speakers, transcripts and recordings.
        for path in sorted(fs.glob(root+f"/{split}-*.parquet")):
            with fs.open(path,"rb",block_size=65536) as stream:
                table = pq.ParquetFile(stream).read(columns=["province_name","speakerID","filename","text"])
                for r in table.to_pylist():
                    excluded.add(r["speakerID"])
                    compare_texts.append(" ".join(r["text"].casefold().split()))
    for path in sorted(fs.glob(root+"/train-*.parquet")):
        with fs.open(path,"rb",block_size=65536) as stream:
            q = pq.ParquetFile(stream)
            for g in range(q.num_row_groups):
                for i,r in enumerate(q.read_row_group(g,columns=["province_name","speakerID","filename","text"]).to_pylist()):
                    if r["province_name"]=="CaoBang" and r["speakerID"] not in excluded:
                        records.append(dict(r,path=path,g=g,i=i))
        if len({r["speakerID"] for r in records}) >= 24:
            break
    rng = random.Random(42)
    speakers = sorted({r["speakerID"] for r in records})
    assert len(speakers)>=8
    rng.shuffle(speakers)
    dev = set(speakers[:max(4,len(speakers)//4)])
    rng.shuffle(records)
    chosen = []
    for r in records:
        s = "dev" if r["speakerID"] in dev else "train"
        if sum(x["split"]==s for x in chosen) >= {"dev":24,"train":80}[s]:
            continue
        t = " ".join(r["text"].casefold().split())
        if not 4<=len(t.split())<=55 or process.extractOne(t,compare_texts,scorer=fuzz.ratio,score_cutoff=87):
            continue
        chosen.append(dict(r,split=s))
        compare_texts.append(t)
    assert all(sum(x["split"]==s for x in chosen)>=10 for s in ("train","dev"))
    CACHE.mkdir(exist_ok=True)
    hashes = set()
    for path in sorted({r["path"] for r in chosen}):
        with fs.open(path,"rb",block_size=65536) as stream:
            q = pq.ParquetFile(stream)
            for g in sorted({r["g"] for r in chosen if r["path"]==path}):
                audio = q.read_row_group(g,columns=["audio"])["audio"]
                for r in chosen:
                    if r["path"]==path and r["g"]==g:
                        b = audio[r["i"]].as_py()["bytes"]
                        digest = hashlib.sha256(b).hexdigest()
                        assert digest not in hashes
                        hashes.add(digest)
                        r["audio_sha256"]=digest
                        (CACHE/Path(r["filename"]).name).write_bytes(b)
    report = dict(dataset="nguyendv02/ViMD_Dataset",revision=REV,seed=42,rows=chosen,
                  gate="Pilot only. Require both WER and CER improvements on disjoint speakers using the same int8 inference pipeline, then test critical facts and independent domains before release.")
    (HERE/"vi_joiner_splits.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
    print({s:sum(x["split"]==s for x in chosen) for s in ("train","dev")},flush=True)


if __name__=="__main__":
    main()
