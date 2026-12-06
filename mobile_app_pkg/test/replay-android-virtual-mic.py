"""Exercise offline capture, automatic stop, ASR, and translation in an installed APK."""

import argparse
import base64
import io
import json
import os
import re
import subprocess
import unicodedata
from contextlib import closing
from pathlib import Path

import numpy as np
import requests
import soundfile as sf
import websocket


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "vov4_crawler/data"
PACKAGE = "vn.caobang.police.monglink"

CAPTURE = """
(async (fixture) => {
  const chat = (window.__loibanApp || window.__monglinkApp).chatTab;
  const devices = navigator.mediaDevices;
  const getUserMedia = devices.getUserMedia;
  const originalStop = chat.stopRecordingProcess;
  const originalVoice = chat.handleRecognizedVoice;
  const readDataUrl = FileReader.prototype.readAsDataURL;
  const Worklet = window.AudioWorkletNode;
  const context = new AudioContext();
  let stop;
  let stopCount = 0;
  let recognized = null;
  let capturedWav;
  let workletUsed = false;
  let stage = 'opening_virtual_microphone';
  const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
  try {
    await Promise.race([context.resume(), delay(3000)]);
    if (context.state !== 'running') return { stopCount, recognized, expectedAdded: 0, stage };
    const bytes = Uint8Array.from(atob(fixture.wav), char => char.charCodeAt(0));
    const source = context.createBufferSource();
    source.buffer = await context.decodeAudioData(bytes.buffer);
    const destination = context.createMediaStreamDestination();
    source.connect(destination);
    document.querySelector('#btn-dir-' + fixture.direction).click();
    if (fixture.backend === 'legacy') {
      window.AudioWorkletNode = undefined;
    } else if (Worklet) {
      window.AudioWorkletNode = new Proxy(Worklet, {
        construct(target, args) {
          const worklet = Reflect.construct(target, args);
          if (args[1] === 'monglink-capture') workletUsed = true;
          return worklet;
        },
      });
    }
    const rows = () => [...document.querySelectorAll('.chat-row[data-id]')];
    const existingIds = new Set(rows().map(row => row.dataset.id));
    const started = performance.now();
    devices.getUserMedia = async () => destination.stream;
    chat.stopRecordingProcess = function (...args) {
      stopCount++;
      stop = originalStop.apply(this, args);
      return stop;
    };
    chat.handleRecognizedVoice = function (...args) {
      recognized = args.slice(0, 2);
      return originalVoice.apply(this, args);
    };
    if (fixture.measureWaveform) {
      FileReader.prototype.readAsDataURL = function (blob) {
        if (blob.type.startsWith('audio/')) {
          this.addEventListener('load', () => { capturedWav = this.result; }, { once: true });
        }
        return readDataUrl.call(this, blob);
      };
    }
    stage = 'starting_capture';
    const captureStarted = await Promise.race([
      chat.startRecordingProcess().then(() => true), delay(5000).then(() => false),
    ]);
    if (!captureStarted) return { stopCount, recognized, expectedAdded: 0, stage };
    stage = 'waiting_for_capture_samples';
    const readyDeadline = performance.now() + 5000;
    while (!chat.recordingReady && performance.now() < readyDeadline) await delay(50);
    if (!chat.recordingReady) return { stopCount, recognized, expectedAdded: 0, stage };
    source.start(context.currentTime + 0.15);
    stage = 'waiting_for_automatic_stop';
    while (!stop && performance.now() - started < 15000) {
      await delay(100);
    }
    if (stop) {
      stage = 'processing_capture';
      if (await Promise.race([stop.then(() => true), delay(40000).then(() => false)])) {
        stage = 'finished';
      }
    }
    await delay(160);
    const added = rows().filter(row => !existingIds.has(row.dataset.id));
    const translations = added.map(row => row.querySelector('.bubble-translation')?.textContent.trim()).filter(Boolean);
    const reviewMessages = added.map(row => row.querySelector('.bubble-error-note')?.textContent.trim()).filter(Boolean);
    const expectedAdded = translations.filter(text => text === fixture.expected).length;
    return { stopCount, recognized, translations, reviewMessages, expectedAdded, stage, capturedWav, workletUsed,
      elapsedMs: Math.round(performance.now() - started) };
  } finally {
    devices.getUserMedia = getUserMedia;
    window.AudioWorkletNode = Worklet;
    FileReader.prototype.readAsDataURL = readDataUrl;
    chat.stopRecordingProcess = originalStop;
    chat.handleRecognizedVoice = originalVoice;
    if (!stop) await Promise.race([chat.cancelRecordingProcess(), delay(1500)]);
    await Promise.race([context.close(), delay(1500)]);
  }
})
"""


def fixtures():
    folder = DATA / "asr_vietnamese_reference/service_pair_replay"
    for row in json.loads((folder / "market_spoken_quantity_cases.json").read_text(encoding="utf8")):
        yield row["id"], "vi", folder / (row["id"] + ".wav"), row["reference"]
    voices = DATA / "asr_vietnamese_reference/locality/piper_1_2/generated_wav"
    for path in sorted(voices.glob("*_pig.wav")):
        voice = path.stem.removesuffix("_pig").removeprefix("vi_VN-")
        yield f"buy_two_pigs_{voice}", "vi", path, "Cur xar zuôr oz tuk buô."
    history = DATA / "android_virtual_microphone_bilingual_replay.json"
    for row in json.loads(history.read_text(encoding="utf8"))["rows"]:
        if row["direction"] == "hmong":
            path = DATA / "segments/wav16" / (row["id"] + ".wav")
            if not path.exists():
                path = next(DATA.rglob(row["id"] + ".wav"))
            yield row["id"], "hmong", path, row["expected"]


def field_fixtures(manifest):
    fixtures_by_id = {}
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        fixture_id = row["id"]
        path = manifest.parent / row["audio_filepath"]
        reference = row["text"].strip()
        if fixture_id in fixtures_by_id or not reference or not path.is_file():
            raise ValueError(f"Invalid or duplicate holdout recording: {fixture_id}")
        fixtures_by_id[fixture_id] = (fixture_id, "hmong", path, row.get("vi", "").strip(), reference)
    return list(fixtures_by_id.values())


def word_errors(reference, hypothesis):
    def words(text):
        return re.findall(r"\w+", unicodedata.normalize("NFC", text).casefold())

    expected, actual = words(reference), words(hypothesis)
    previous = list(range(len(actual) + 1))
    for i, word in enumerate(expected, 1):
        current = [i]
        for j, received in enumerate(actual, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (word != received)))
        previous = current
    return dict(wordEdits=previous[-1], referenceWords=len(expected))


def encode(path, quiet):
    if not quiet:
        return base64.b64encode(path.read_bytes()).decode()
    audio, rate = sf.read(path, dtype="float32")
    peak = float(np.max(np.abs(audio)))
    assert peak > 0, path
    wav = io.BytesIO()
    sf.write(wav, audio * (0.08 / peak), rate, format="WAV", subtype="PCM_16")
    return base64.b64encode(wav.getvalue()).decode()


def waveform_match(path, data_url):
    from scipy.signal import correlate

    audio, rate = sf.read(path, dtype="float32")
    captured, rate_out = sf.read(io.BytesIO(base64.b64decode(data_url.split(",", 1)[1])), dtype="float32")
    if audio.ndim != 1 or captured.ndim != 1 or rate != rate_out or len(captured) < len(audio):
        return {"sourceRate": rate, "capturedRate": rate_out, "sourceSamples": len(audio),
                "capturedSamples": len(captured)}
    dots = correlate(captured, audio, mode="valid", method="fft")
    index = int(np.argmax(np.abs(dots)))
    window = captured[index:index + len(audio)]
    scale = float(np.linalg.norm(audio) * np.linalg.norm(window))
    return {"capturedSeconds": len(captured) / rate, "matchOffsetSeconds": index / rate,
            "waveformCorrelation": round(float(dots[index]) / scale, 4) if scale else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default=str(Path.home() / ".bubblewrap/android_sdk/platform-tools/adb.exe"))
    parser.add_argument("--serial", default=os.environ.get("ANDROID_SERIAL", "emulator-5578"))
    parser.add_argument("--case", action="append", help="Run only the specified fixture ID")
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--field-manifest", type=Path, help="Reviewed heldout_asr_manifest.jsonl from the recording kit")
    inputs.add_argument("--broadcast-fixture", type=Path, help="Archived Mông broadcast ID/text/WAV directory list")
    parser.add_argument("--measure-waveform", action="store_true")
    parser.add_argument("--backend", choices=("default", "legacy"), default="default")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    def adb(*command):
        return subprocess.check_output([args.adb, "-s", args.serial, *command], text=True).strip()

    if args.broadcast_fixture:
        candidates = [(r["id"], "hmong", ROOT / r["wav_directory"] / (r["id"] + ".wav"), "", r["text"])
                      for r in json.loads(args.broadcast_fixture.read_text(encoding="utf8"))]
        input_scope = "Publisher transcripts aligned to broadcast recordings"
    elif args.field_manifest:
        candidates = field_fixtures(args.field_manifest)
        input_scope = "Reviewed holdout manifest"
    else:
        candidates = [(*row, None) for row in fixtures()]
        input_scope = "Vietnamese synthetic and Hmong studio broadcast"
    selected = [row for row in candidates if not args.case or row[0] in args.case]
    if not selected:
        parser.error("No matching microphone fixtures")
    assert adb("shell", "settings", "get", "global", "airplane_mode_on") == "1"
    pid = adb("shell", "pidof", PACKAGE)
    port = adb("forward", "tcp:0", "localabstract:webview_devtools_remote_" + pid)
    rows = []
    try:
        targets = requests.get(f"http://127.0.0.1:{port}/json", timeout=8).json()
        url = next(target["webSocketDebuggerUrl"] for target in targets if target["type"] == "page")
        with closing(websocket.create_connection(url, suppress_origin=True, timeout=65)) as connection:
            connection.send(json.dumps(dict(id=0, method="Runtime.evaluate", params=dict(
                expression="""(async () => {
                  const deadline = performance.now() + 15000;
                  const hasChat = () => Boolean((window.__loibanApp || window.__monglinkApp)?.chatTab);
                  while (!hasChat() && performance.now() < deadline) {
                    await new Promise(resolve => setTimeout(resolve, 100));
                  }
                  return hasChat();
                })()""",
                awaitPromise=True, returnByValue=True,
            ))))
            while (ready := json.loads(connection.recv())).get("id") != 0:
                pass
            if not ready.get("result", {}).get("result", {}).get("value"):
                raise RuntimeError("App conversation interface did not initialize")
            for fixture_id, direction, path, expected, reference in selected:
                for quiet in (False, True):
                    payload = dict(direction=direction, expected=expected, wav=encode(path, quiet), backend=args.backend,
                                   measureWaveform=args.measure_waveform)
                    message_id = len(rows) + 1
                    connection.send(json.dumps(dict(id=message_id, method="Runtime.evaluate", params=dict(
                        expression=CAPTURE + "(" + json.dumps(payload) + ")",
                        awaitPromise=True, returnByValue=True, userGesture=True,
                    ))))
                    while (reply := json.loads(connection.recv())).get("id") != message_id:
                        pass
                    if "exceptionDetails" in reply["result"]:
                        raise RuntimeError(reply["result"]["exceptionDetails"])
                    result = reply["result"]["result"]["value"]
                    captured = result.pop("capturedWav", None)
                    if captured:
                        result["waveform"] = waveform_match(path, captured)
                    row = dict(id=fixture_id, direction=direction, quiet=quiet, expected=expected, **result)
                    if reference is not None:
                        hypothesis = (result.get("recognized") or [""])[0] or ""
                        row.update(reference=reference, **word_errors(reference, hypothesis))
                    rows.append(row)
                    print(fixture_id, quiet, result["stopCount"], result["expectedAdded"], flush=True)
                    if result["stage"] == "processing_capture":
                        break
                if rows[-1]["stage"] == "processing_capture":
                    break
    finally:
        adb("forward", "--remove", "tcp:" + port)

    args.output.write_text(json.dumps({
        "scope": "Installed APK in airplane mode. Virtual WebAudio microphone, native offline ASR. "
                 "Quiet WAVs use 0.08 peak.",
        "input": input_scope,
        "translationScoring": "Exact text match. Meaning and equivalent translations require human review.",
        "requestedBackend": args.backend,
        "rows": rows,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    if len(rows) != 2 * len(selected) or not all(
        row["stage"] == "finished" and row["stopCount"] == 1 and
        (args.field_manifest or (args.broadcast_fixture and row.get("recognized") and row["recognized"][0])
         or row["expectedAdded"] == 1) for row in rows
    ):
        raise SystemExit("A capture did not auto-stop with the expected translation")


if __name__ == "__main__":
    main()
