"""Stage existing diagnostic broadcasts. Printed scripts are weak references."""
import hashlib
import json
import sys
from pathlib import Path

from lhotse import Fbank, FbankConfig

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"hmong_zipformer_vn"))
from prepare_asr_data_v2 import make_cuts

source = json.loads((here/"additional_broadcast_dates_q8.json").read_text(encoding="utf8"))
folder = Path.home()/"zipformer_hmong_vn_work/exp_article_curriculum/calendar_features/broadcast"
folder.mkdir(exist_ok=True)
records = []
for row in source["rows"]:
    path = here.parent/row["wav"]
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row["wav_sha256"]
    records.append(dict(id=row["id"],wav=str(path),text=row["script"],speaker="unknown"))
cuts = make_cuts(records).to_eager().compute_and_store_features(
    Fbank(FbankConfig(num_mel_bins=80)),storage_path=str(folder/"features"),num_jobs=1)
cuts.to_file(folder/"cuts_DEV.jsonl.gz")
train = folder/"cuts_S.jsonl.gz"
if not train.exists():
    train.symlink_to(folder.parent/"diagnostic/cuts_S.jsonl.gz")
