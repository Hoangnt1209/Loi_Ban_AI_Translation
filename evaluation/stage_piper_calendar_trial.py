"""Build the paired Lhotse manifests inside the existing Zipformer environment."""
import hashlib
import json
import random
import sys
from pathlib import Path

from lhotse import CutSet, Fbank, FbankConfig

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"hmong_zipformer_vn"))
from prepare_asr_data_v2 import make_cuts

base = here/"zipformer_article_curriculum"
out = base/"synthetic_calendar"
work = Path.home()/"zipformer_hmong_vn_work/exp_article_curriculum/calendar_features"
work.mkdir(exist_ok=True)
rows = json.loads((out/"plan.json").read_text(encoding="utf8"))["rows"]
for row in rows:
    wave = out/(row["id"]+".wav")
    assert hashlib.sha256(wave.read_bytes()).hexdigest() == row["wav_sha256"]
    row.update(wav=str(wave),speaker="piper_e1999")
synthetic = make_cuts(rows).to_eager().compute_and_store_features(
    Fbank(FbankConfig(num_mel_bins=80)), storage_path=str(work/"fbank"), num_jobs=1)
cuts = {c.id:c for c in synthetic}
assert set(cuts) == {r["id"] for r in rows}
ids = json.loads((base/"matched.json").read_text())["shared_cut_ids"]
pool = {c.id:c for c in CutSet.from_file(base/"easy/cuts_S.jsonl.gz")}
shared = [pool[i] for i in ids]
for arm in ("dates","control","diagnostic"):
    group = [cuts[r["id"]] for r in rows if r["arm"]==arm]
    assert group
    if arm=="diagnostic":
        folder = work/"diagnostic"
        folder.mkdir(exist_ok=True)
        CutSet.from_cuts(group).to_file(folder/"cuts_DEV.jsonl.gz")
        CutSet.from_cuts(shared).to_file(folder/"cuts_S.jsonl.gz")
    else:
        folder = base/("calendar_piper_"+arm)
        folder.mkdir(exist_ok=True)
        training = shared+group
        random.Random(342).shuffle(training)
        CutSet.from_cuts(training).to_file(folder/"cuts_S.jsonl.gz")
