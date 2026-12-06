"""Validate the audio catalog and derive its compatibility CSV from JSON."""

import argparse
import csv
import json
from pathlib import Path
import wave


ROOT = Path(__file__).resolve().parents[1]
CATALOGS = (ROOT / "www/audio", ROOT / "android/app/src/main/assets/public/audio")
FIELDS = ("id", "text_vi", "text_hmong", "file", "duration")


def expected_csv(directory):
    with (directory / "manifest.json").open(encoding="utf8") as stream:
        rows = json.load(stream)
    seen = set()
    for row in rows:
        file = row["filename"]
        if row["id"] in seen or Path(file).name != file or not file.endswith(".wav"):
            raise ValueError(f"Invalid audio entry: {row['id']} / {file}")
        seen.add(row["id"])
        with wave.open(str(directory / file), "rb") as audio:
            duration = audio.getnframes() / audio.getframerate()
        if abs(duration - float(row["duration"])) > 0.06:
            raise ValueError(f"{file}: catalog duration {row['duration']} differs from WAV {duration:.3f}")
        yield dict(zip(FIELDS, (row["id"], row["vi"], row["hmong"], file, str(row["duration"]))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync-csv", action="store_true")
    options = parser.parse_args()
    expected = list(expected_csv(CATALOGS[0]))
    if expected != list(expected_csv(CATALOGS[1])):
        raise ValueError("WebView and Android audio catalogs differ")
    for directory in CATALOGS:
        path = directory / "manifest.csv"
        if options.sync_csv:
            with path.open("w", encoding="utf8", newline="") as stream:
                output = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
                output.writeheader()
                output.writerows(expected)
        with path.open(encoding="utf-8-sig", newline="") as stream:
            if list(csv.DictReader(stream)) != expected:
                raise ValueError(f"{path}: CSV does not match the packaged JSON/WAV catalog")
    print(f"Verified {len(expected)} entries in both packaged audio catalogs")


if __name__ == "__main__":
    main()
