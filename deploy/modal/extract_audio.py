"""Write the 61 recorded phrase WAVs (stored base64 in audio/vits_embedded_preview.json,
since *.wav is git-ignored) next to it so the PWA and service worker can serve them.

Usage: python extract_audio.py <www/audio dir>
"""
import base64
import json
import sys
from pathlib import Path

audio_dir = Path(sys.argv[1])
source = audio_dir / "vits_embedded_preview.json"
if not source.exists():  # newer app builds speak every phrase with live TTS (audio/manifest.json is empty)
    print("no embedded audio, nothing to extract")
    sys.exit(0)
embedded = json.loads(source.read_text())
for name, data_uri in embedded.items():
    out = audio_dir / f"{name}.wav"
    if not out.exists():
        out.write_bytes(base64.b64decode(data_uri.split(",", 1)[1]))
print(f"extracted {len(embedded)} WAV files into {audio_dir}")
