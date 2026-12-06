"""Prepare paired synthetic training arms and reproduce the isolated-date diagnostic."""
import gzip
import hashlib
import json
import re
import tempfile
from math import gcd
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import onnxruntime as ort
import soundfile as sf
from piper import PiperVoice
from scipy.signal import resample_poly

from paired_diagnostic import ROOT, file_sha256, read
from probe_spelled_dates import surfaces


def main():
    here = Path(__file__).resolve().parent
    base = here / "zipformer_article_curriculum"
    out = base / "synthetic_calendar"
    out.mkdir(exist_ok=True)
    archive = read(here / "calendar_window_training_screen.json")["rows"]
    dev = read(here / "spelled_dates_audio_q8.json")
    diagnostic = [r for r in dev["rows"] if r["lang"] == "mvn"]
    held_dates = {r["date"] for r in diagnostic}
    held_dates.update(r["expected_date"] for r in read(here / "spelled_dates_q8.json")["rows"])
    forms = {value: words for words, value in surfaces("mvn").items()}
    eligible = read(here / "calendar_audio_contrasts.json")["broadcast"]
    rows = []
    used_dates = set()
    for item in eligible:
        day = item["date"]
        if day in held_dates or day in used_dates:
            continue
        source, = [r for r in archive if (r["article"], r["start"]) == (item["article"], item["start"])]
        text = source["written_gap"]
        # Discard bylines and fragments of adjoining articles.
        if any(mark in text for mark in ("-","./","…")):
            continue
        clauses = [p.strip() for p in re.split(r"[.!?]",text) if day in p]
        if len(clauses) != 1:
            continue
        spoken, count = re.subn(r"\bhnuz\s+" + re.escape(day) + r"(?!\d)", forms[day], clauses[0])
        if count != 1 or re.search(r"\d", spoken):
            continue
        used_dates.add(day)
        rows.append(dict(arm="dates", id=f"piper_calendar_{item['article']}_{len(rows)}",
                         text=spoken, source=source["source"], article=item["article"],
                         written=clauses[0], date=day, source_start=item["start"]))
    shared = set(read(base / "matched.json")["shared_cut_ids"])
    with gzip.open(base / "train_probe.jsonl.gz","rt",encoding="utf8") as stream:
        controls = [c for c in map(json.loads,stream) if c["id"] not in shared]
    used_articles = set()
    for r in rows.copy():
        def key(c):
            return abs(len(c["supervisions"][0]["text"].split())-len(r["text"].split())), c["id"]
        c = min((c for c in controls if c["id"].rsplit("_",1)[0] not in used_articles),key=key)
        used_articles.add(c["id"].rsplit("_",1)[0])
        rows.append(dict(arm="control",id="piper_control_"+c["id"],source=c["id"],text=c["supervisions"][0]["text"]))
    info = dev["voices"]["mvn"]
    with tempfile.TemporaryDirectory() as tmp, ZipFile(ROOT/"hmong_piper_vn/model-20261129T085626Z-1-001.zip") as z:
        for suffix,key in (("","sha256"),(".json","config_sha256")):
            name = info["model"]+suffix
            member, = [s for s in z.namelist() if Path(s).name==name]
            target = Path(tmp)/name
            target.write_bytes(z.read(member))
            assert file_sha256(target)==info[key]
        ort.set_seed(dev["seed"])
        voice = PiperVoice.load(Path(tmp)/info["model"])
        rate = voice.config.sample_rate
        div = gcd(rate,16000)
        held = [dict(arm="diagnostic",id=f"piper_held_{i}",text=r["words"],date=r["date"],
                     expected_pcm=r["pcm_sha256"]) for i,r in enumerate(diagnostic)]
        for r in held+rows:
            samples = np.concatenate([c.audio_float_array for c in voice.synthesize(r["text"])])
            pcm = resample_poly(samples,16000//div,rate//div).astype("float32")
            r["pcm_sha256"] = hashlib.sha256(pcm.tobytes()).hexdigest()
            if "expected_pcm" in r:
                assert r["pcm_sha256"] == r["expected_pcm"]
            sf.write(out/(r["id"]+".wav"),pcm,16000,subtype="FLOAT")
            r["wav_sha256"] = file_sha256(out/(r["id"]+".wav"))
    (out/"plan.json").write_text(json.dumps(dict(synthetic=True,native_reviewed=False,
        gate="Improve clean and noisy real WER and CER over parent and improve isolated unseen day/month exact match over parent and control.",
        voice=info,rows=rows+held),ensure_ascii=False,indent=2),encoding="utf8")


if __name__=="__main__":
    main()
