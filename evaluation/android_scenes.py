"""Replay one turn per scene through the installed Android services in airplane mode."""

import argparse
import base64
import csv
import hashlib
import io
import json
import subprocess
from contextlib import ExitStack, closing
from pathlib import Path
from zipfile import ZipFile

import requests
import soundfile as sf
import websocket

from paired_diagnostic import read, summarize


REPLAY = r"""async ({audio, direction, transcript, pauseTrial, serviceUrl, asrOnly, fieldVoice}) => {
  const {translatorService: service} = await import(serviceUrl);
  const bytes = Uint8Array.from(atob(audio), c => c.charCodeAt(0));
  const asr = await service.transcribe(new Blob([bytes], {type:'audio/wav'}), direction);
  if (asrOnly) {
    let voice;
    if (fieldVoice && asr.text && !asr.needsReview && !asr.vietnameseAlternative) {
      voice = await service.translateStream(asr.text, direction, {fromVoice:true});
    }
    return {asr:asr.text || '', review:!!asr.needsReview, message:asr.errorMessage, from_audio:voice?.translation};
  }
  let input = asr.text || '';
  let pauseText;
  if (pauseTrial && direction === 'vi_to_hmong' && !asr.needsReview && input.split(/\s+/u).length > 32) {
    pauseText = window.AndroidLlama.transcribeViWavAtPause(audio);
    const tokens = s => (s || '').normalize('NFC').toLowerCase().match(/[\p{L}\p{M}\p{N}]+/gu)?.join(' ');
    if (pauseText && tokens(input) === tokens(pauseText)) input = pauseText;
  }
  const typed = await service.translateStream(transcript, direction);
  let voice;
  if (asr.text && !asr.needsReview && !asr.vietnameseAlternative) {
    voice = await service.translateStream(input, direction, {fromVoice:true});
  }
  return {asr:asr.text || '', review:!!asr.needsReview, message:asr.errorMessage,
          from_transcript:typed?.translation || '', text_route:typed?.source,
          from_audio:voice?.translation || '', voice_route:voice?.source || 'withheld',
          voice_message:voice?.errorMessage, pauseText, voice_input:input, model:window.AndroidLlama.getModelPath()};
}"""


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", type=Path, required=True)
    parser.add_argument("--serial", required=True)
    audio = parser.add_mutually_exclusive_group(required=True)
    audio.add_argument("--wav-dir", type=Path)
    audio.add_argument("--wav-archive", type=Path, help="Conversation pack, read WAVs directly without unpacking")
    audio.add_argument("--field-sheet", type=Path, help="Unreviewed Mông recorder WAVs, return coverage without scoring")
    parser.add_argument("--panel", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pause-trial", action="store_true")
    parser.add_argument("--all-turns", action="store_true", help="Run every turn in each scene")
    parser.add_argument("--broadcast-asr", action="store_true", help="Replay an archived Mông list of ID/text pairs")
    parser.add_argument("--field-details", action="store_true", help="Include current unverified ASR drafts for local review")
    parser.add_argument("--service-source", type=Path, help="Load a workspace JS module in the WebView for this run")
    args = parser.parse_args()
    if args.broadcast_asr and (args.wav_archive or args.pause_trial):
        parser.error("Broadcast ASR uses the archived WAV directory")
    if args.field_sheet and (args.panel or args.broadcast_asr or args.pause_trial):
        parser.error("Use the field sheet on its own for unscored ASR observations")
    if args.field_sheet:
        with args.field_sheet.open(encoding="utf-8-sig", newline="") as stream:
            candidates = [r for r in csv.DictReader(stream) if not r["review_exclusion"] and not r["reviewed_mvn"].strip()]
        rows = {"mvn": [dict(id=r["wav_sha256"][:16], sha256=r["wav_sha256"], turn=1, transcript="",
                             path=args.field_sheet.parent / r["wav_path"]) for r in candidates]}
    elif not args.panel:
        parser.error("A reference panel is required")
    elif args.broadcast_asr:
        rows = {"mvn": [dict(id=r["id"], scene="VOV4", turn=1, transcript=r["text"],
                             translation_reference=None) for r in read(args.panel)]}
    else:
        rows = read(args.panel)["rows"]

    def adb(*cmd):
        return subprocess.check_output([args.adb, "-s", args.serial, *cmd], text=True).strip()

    if (adb("shell", "settings", "get", "global", "airplane_mode_on") != "1"
            or adb("shell", "settings", "get", "global", "wifi_on") != "0"):
        raise ValueError("Offline replay needs airplane mode with Wi-Fi off")
    package = "vn.caobang.police.monglink"
    apk = adb("shell", "pm", "path", package).splitlines()[0].removeprefix("package:")
    report = dict(apk_sha256=adb("shell", "sha256sum", apk).split()[0], pause_trial=args.pause_trial,
                  all_turns=args.all_turns,
                  scope="Synthetic WAV to packaged ASR and both translation paths. "
                        "Direct services; microphone, UI timeout and speaker playback excluded.", rows={})
    pid = adb("shell", "pidof", package)
    if args.broadcast_asr:
        report["scope"] = "Real Mông broadcast audio, native ASR and JS review message before translation."
    if args.field_sheet:
        report["scope"] = "Unreviewed recorder WAVs. No prompt, transcript, translation or accuracy label used. Counts only."
        report["speakers"] = len({r["speaker_id"] for r in candidates})
    port = adb("forward", "tcp:0", "localabstract:webview_devtools_remote_" + pid)
    try:
        pages = requests.get(f"http://127.0.0.1:{port}/json", timeout=8).json()
        url = next(p["webSocketDebuggerUrl"] for p in pages if p["type"] == "page")
        with ExitStack() as cleanup:
            ws = cleanup.enter_context(closing(websocket.create_connection(url, suppress_origin=True, timeout=150)))
            archive = cleanup.enter_context(ZipFile(args.wav_archive)) if args.wav_archive else None
            sequence = 0
            def evaluate(expression):
                nonlocal sequence
                sequence += 1
                ws.send(json.dumps(dict(id=sequence, method="Runtime.evaluate", params=dict(
                    expression=expression, awaitPromise=True, returnByValue=True))))
                while (reply := json.loads(ws.recv())).get("id") != sequence:
                    pass
                response = reply["result"]
                if "exceptionDetails" in response:
                    raise RuntimeError(response["exceptionDetails"])
                return response["result"].get("value")

            service_url = "/js/services/translatorService.js"
            if args.service_source:
                source = args.service_source.read_text(encoding="utf8")
                dependency = "'./settingsService.js'"
                if source.count(dependency) != 1:
                    raise ValueError("Unexpected workspace service imports")
                settings_url = evaluate("new URL('/js/services/settingsService.js', location.href).href")
                adapted = source.replace(dependency, json.dumps(settings_url))
                service_url = evaluate(f"URL.createObjectURL(new Blob([{json.dumps(adapted)}], "
                                       "{type:'text/javascript'}))")
                cleanup.callback(evaluate, f"URL.revokeObjectURL({json.dumps(service_url)})")
                report["workspace_service_sha256"] = hashlib.sha256(args.service_source.read_bytes()).hexdigest()
                report["scope"] += " Translation and ASR JS from the workspace, native engines from installed APK."
            for lang, cases in rows.items():
                results = report["rows"][lang] = []
                for case in cases:
                    if not args.all_turns and case["turn"] != 1:
                        continue
                    filename = f"{case['id']}.wav" if args.broadcast_asr else f"{lang}-{case['id']}.wav"
                    if args.field_sheet:
                        raw = case["path"].read_bytes()
                        if hashlib.sha256(raw).hexdigest() != case["sha256"]:
                            raise ValueError("Field recording hash mismatch")
                        source = io.BytesIO(raw)
                    else:
                        source = io.BytesIO(archive.read("audio/" + filename)) if archive else args.wav_dir / filename
                    signal, rate = sf.read(source)
                    pcm = io.BytesIO()
                    sf.write(pcm, signal, rate, format="WAV", subtype="PCM_16")
                    payload = dict(audio=base64.b64encode(pcm.getvalue()).decode("ascii"), pauseTrial=args.pause_trial,
                                   serviceUrl=service_url, asrOnly=bool(args.broadcast_asr or args.field_sheet),
                                   fieldVoice=bool(args.field_sheet),
                                   transcript=case["transcript"],
                                   direction="vi_to_hmong" if lang == "vi" else "hmong_to_vi")
                    result = evaluate(f"({REPLAY})({json.dumps(payload)})")
                    if args.field_sheet:
                        message = result.get("message") or ""
                        quoted = message.removeprefix("Chưa nghe rõ đoạn “").partition("”")[0]
                        localized = message.startswith("Chưa nghe rõ đoạn “") and bool(quoted) and quoted in result["asr"]
                        obs = dict(id=case["id"], review=result["review"], localized=localized,
                                   has_transcript=bool(result["asr"]), returned=bool(result.get("from_audio")))
                        if args.field_details:
                            obs.update(asr=result["asr"], message=message, from_audio=result.get("from_audio"))
                        results.append(obs)
                    else:
                        results.append({k: case[k] for k in ("scene", "id", "transcript", "translation_reference")} | result)
                    print(lang, case["id"], result.get("voice_route", result["review"]), flush=True)
    finally:
        adb("forward", "--remove", "tcp:" + port)
    if args.field_sheet:
        observations = report["rows"]["mvn"]
        report["summary"] = dict(n=len(observations), **{k:sum(r[k] for r in observations)
                                 for k in ("review", "localized", "has_transcript", "returned")})
        if args.field_details:
            report["scope"] = "Unverified model drafts on recorder WAVs, for local listening review. No accuracy labels."
    else:
        report["summary"] = summarize(report["rows"])
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    run()
