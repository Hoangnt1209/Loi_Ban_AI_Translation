"""Compare a word-preserving Vietnamese formatter on the same offline Android transcripts."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import unicodedata
from contextlib import closing
from pathlib import Path

import numpy as np
import onnxruntime as ort
import requests
import websocket
from sacrebleu.metrics import CHRF
from tokenizers import BertWordPieceTokenizer


HERE = Path(__file__).parent
REPO = "welcomyou/vibert-capu-onnx"
REV = "a7754d037f4a9e29f7f3224f27acb60149eab874"
MODEL = "vibert-capu.int8.onnx"
DIGEST = "67278b23502bbd744538e2bd9a6748b61cce171cfba6c671c2e2a46f892166fa"


def fetch(root):
    for name in (MODEL, "vocab.txt", "vocabulary/labels.txt"):
        path = root / Path(name).name
        with requests.get(f"https://huggingface.co/{REPO}/resolve/{REV}/{name}",
                          stream=True, timeout=(10, 90)) as response, path.open("wb") as output:
            response.raise_for_status()
            for chunk in response.iter_content(1024 * 1024):
                output.write(chunk)
    with (root / MODEL).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected formatter weights")


def words(text):
    text = unicodedata.normalize("NFC", text).casefold()
    return "".join(ch if ch.isalnum() or unicodedata.category(ch).startswith("M") else " "
                   for ch in text).split()


def formatter(root):
    tok = BertWordPieceTokenizer(str(root / "vocab.txt"), lowercase=False, strip_accents=False)
    session = ort.InferenceSession(str(root / MODEL), providers=["CPUExecutionProvider"])
    labels = (root / "labels.txt").read_text(encoding="utf8").splitlines()

    def restore(text):
        tokens = text.lower().split()
        enc = tok.encode(tokens, is_pretokenized=True)
        offsets = [i for i, word in enumerate(enc.word_ids)
                   if word is not None and (i == 0 or enc.word_ids[i-1] != word)]
        if len(offsets) != len(tokens) or len(enc.ids) > 512:
            return text
        feed = {"input_ids": enc.ids, "attention_mask": enc.attention_mask,
                "token_type_ids": enc.type_ids, "input_offsets": offsets}
        logits = session.run(None, {k: np.asarray([v], dtype=np.int64) for k, v in feed.items()})[0]
        start = True
        result = []
        for token, idx in zip(tokens, logits[0].argmax(axis=-1), strict=True):
            action = labels[idx]
            if action == "$TRANSFORM_CASE_UPPER":
                token = token.upper()
            elif action == "$TRANSFORM_CASE_CAPITAL" or start:
                token = token[:1].upper() + token[1:]
            if action.startswith("$APPEND_"):
                token += action.removeprefix("$APPEND_")
            start = token.endswith((".", "?", "!"))
            result.append(token)
        restored = " ".join(result)
        return restored if words(restored) == words(text) else text

    return restore


TRANSLATE = """async (input) => {
  const {translatorService} = await import('/js/services/translatorService.js');
  const out = await translatorService.translateStream(input, 'vi_to_hmong', {fromVoice: true});
  return {input, translation:out.translation || '', route:out.source, message:out.errorMessage};
}"""


def run(adb_path, serial, output):
    def adb(*args):
        return subprocess.check_output([adb_path, "-s", serial, *args], text=True).strip()

    for setting, expected in (("airplane_mode_on", "1"), ("wifi_on", "0")):
        if adb("shell", "settings", "get", "global", setting) != expected:
            raise ValueError("Offline emulator required")
    package = "vn.caobang.police.monglink"
    apk = adb("shell", "pm", "path", package).splitlines()[0].removeprefix("package:")
    digest = adb("shell", "sha256sum", apk).split()[0]
    report = dict(apk_sha256=digest, formatter=REPO, revision=REV, formatter_sha256=DIGEST,
                  scope="Development diagnostics. Captured Android ASR frozen. "
                        "One-pass restricted formatter on host, unchanged offline APK translation.",
                  groups={})
    with tempfile.TemporaryDirectory(prefix="rrlm-capu-") as tmp:
        root = Path(tmp)
        fetch(root)
        restore = formatter(root)
        port = adb("forward", "tcp:0", "localabstract:webview_devtools_remote_" + adb("shell", "pidof", package))
        try:
            pages = requests.get(f"http://127.0.0.1:{port}/json", timeout=8).json()
            url = next(p["webSocketDebuggerUrl"] for p in pages if p["type"] == "page")
            with closing(websocket.create_connection(url, suppress_origin=True, timeout=150)) as ws:
                seq = 0
                for group, filename in (("stories", "android_stories.json"), ("turns", "android_scenes.json")):
                    original = json.loads((HERE / filename).read_text(encoding="utf8"))
                    if original["apk_sha256"] != digest:
                        raise ValueError("APK differs from source baseline")
                    rows = []
                    for item in original["rows"]["vi"]:
                        row = {k: item[k] for k in ("id", "asr", "transcript", "translation_reference", "review")}
                        row["previous_audio"] = item["from_audio"]
                        variants = {"raw": item["asr"], "formatted": restore(item["asr"])}
                        if group == "stories":
                            # Gold formatting is a diagnostic upper-bound control on the same words.
                            if words(item["transcript"]) == words(item["asr"]):
                                variants["reference_format"] = item["transcript"]
                        for method, source in variants.items():
                            if item["review"]:
                                row[method] = dict(input=source, translation="", route="asr_review")
                                continue
                            seq += 1
                            expr = f"({TRANSLATE})({json.dumps(source)})"
                            ws.send(json.dumps(dict(id=seq, method="Runtime.evaluate", params=dict(
                                expression=expr, awaitPromise=True, returnByValue=True))))
                            while (reply := json.loads(ws.recv())).get("id") != seq:
                                pass
                            res = reply["result"]
                            if "exceptionDetails" in res:
                                raise ValueError(res["exceptionDetails"])
                            row[method] = res["result"]["value"]
                        rows.append(row)
                        print(group, item["id"], row["raw"]["route"], row["formatted"]["route"], flush=True)
                    scores = {}
                    for method in ("raw", "formatted", "reference_format"):
                        subset = [r for r in rows if method in r]
                        if not subset:
                            continue
                        predictions = [r[method]["translation"] for r in subset]
                        refs = [[r["translation_reference"] for r in subset]]
                        scores[method] = dict(n=len(subset), returned=sum(map(bool, predictions)),
                                              chrF=CHRF().corpus_score(predictions, refs).score)
                    report["groups"][group] = dict(summary=scores, rows=rows)
        finally:
            adb("forward", "--remove", "tcp:" + port)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", type=Path, required=True)
    parser.add_argument("--serial", required=True)
    parser.add_argument("--output", type=Path, required=True)
    opts = parser.parse_args()
    run(opts.adb, opts.serial, opts.output)
