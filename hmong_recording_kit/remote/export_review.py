"""Package remote recorder WAVs for the existing review and training importer."""

import argparse
import json
import os
import re
import wave
import zipfile
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile


def main():
    state = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "MongLinkRecorder"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=state)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    html = Path(__file__).resolve().parent.parent / "thu_am_nguoi_mong.html"
    source = html.read_text(encoding="utf-8-sig")
    records = re.search(r"// __SENTENCES_START__\s*const SENTENCES = (\[.*?\]);\s*// __SENTENCES_END__", source, re.DOTALL)
    prompts = {"READ_" + row["id"]: row for row in json.loads(records[1]) if row["mvn"]}
    deck = json.loads((html.parent / "remote" / "deck.json").read_text(encoding="utf-8"))
    prompts.update({row["id"]: row for row in deck["prompts"]})
    added = args.state / "data" / "kich-ban-bo-sung.json"
    if added.is_file():
        batches = json.loads(added.read_text(encoding="utf-8"))
        prompts.update({row["id"]: row for batch in batches for row in batch["prompts"]})
    args.output.mkdir(parents=True, exist_ok=True)
    voice_root = args.state / "data" / "ban-thu"
    for folder in sorted(voice_root.glob("CB*")):
        speaker = folder.name
        if not folder.is_dir() or not re.fullmatch(r"CB(?:0[1-3]|-[a-f0-9]{20})", speaker):
            continue
        clips = sorted(folder.glob("*.wav"))
        if not clips:
            continue
        rows = []
        for clip in clips:
            prompt = prompts[clip.stem]
            with wave.open(str(clip), "rb") as audio:
                duration = audio.getnframes() / audio.getframerate()
            text = ""
            transcript = clip.with_suffix(".json")
            if transcript.is_file():
                submitted = json.loads(transcript.read_text(encoding="utf-8"))
                if submitted["promptId"] != clip.stem or submitted["wavSha256"] != sha256(clip.read_bytes()).hexdigest():
                    raise ValueError(f"Transcript does not match recording {speaker}/{clip.name}")
                text = submitted["text"]
            rows.append({"speaker_id": speaker, "utt_id": clip.stem, "audio_filepath": f"wavs/{speaker}_{clip.name}",
                         "duration": round(duration, 3), "pack": "FIELD" if speaker == "CB03" else "PILOT",
                         "topic": prompt["topic"], "vi": prompt["vi"], "suggested_mvn": prompt["mvn"], "text": text,
                         "script_batch": prompt.get("batch", 1)})
        target = args.output / f"{speaker}_hmong_dataset.zip"
        with NamedTemporaryFile(dir=args.output, delete=False, suffix=".pending") as staging:
            temporary = Path(staging.name)
            try:
                with zipfile.ZipFile(staging, "w") as archive:
                    archive.writestr("manifest.jsonl", "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
                    for clip, row in zip(clips, rows, strict=True):
                        archive.write(clip, row["audio_filepath"])
            except Exception:
                staging.close()
                temporary.unlink(missing_ok=True)
                raise
        temporary.replace(target)
        print(f"{speaker}: {len(rows)} WAV -> {target}")


if __name__ == "__main__":
    main()
