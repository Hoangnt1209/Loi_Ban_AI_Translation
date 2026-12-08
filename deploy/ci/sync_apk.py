"""Check a released Lời Bản APK and copy its models to the web backend (Modal Volume).

    python deploy/ci/sync_apk.py LoiBan.apk [--dry-run]

1. The APK must carry exactly one Hy-MT3 GGUF, with eos 120020 (hunyuan-dense).
2. The web UI the APK was built from (assets/public) is compared with mobile_app_pkg/www;
   differences are reported, because the web serves www, not the APK's copy.
3. Every model file whose size differs from the Volume copy is uploaded, and llm/CURRENT is
   pointed at the APK's GGUF so the server loads exactly what the phone runs.
   Hotword / BPE-vocab files are never uploaded (zero hotwords).

Writes a Markdown report to $GITHUB_STEP_SUMMARY when set. Exit 1 when the APK is unusable.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

VOLUME = "loiban-models"
ROOT = Path(__file__).resolve().parents[2]
WWW = ROOT / "mobile_app_pkg" / "www"
EOS = 120020

# APK asset -> Volume folder. Only these files are model files the server uses.
MODEL_FILES = {
    "assets/zipformer/": ("/models/zipformer", {"encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt", "mvn_rnn_lm_v2.int8.onnx"}),
    "assets/zipformer_vi/": ("/models/zipformer_vi", {"encoder.int8.onnx", "decoder.onnx", "joiner.int8.onnx", "tokens.txt"}),
    "assets/vits/": ("/models/vits", {"model.onnx", "tokens.txt"}),
}
# Files Capacitor adds to assets/public that are not in www.
GENERATED = {"cordova.js", "cordova_plugins.js", "native-bridge.js", "capacitor.config.json", "capacitor.plugins.json"}

report: list[str] = []


def say(line: str = "") -> None:
    print(line)
    report.append(line)


def modal(*args: str) -> str:
    return subprocess.run(["modal", *args], check=True, capture_output=True, text=True).stdout


def volume_sizes(folder: str) -> dict[str, int]:
    try:
        rows = json.loads(modal("volume", "ls", "--json", VOLUME, folder))
    except subprocess.CalledProcessError:
        return {}
    return {Path(r["filename"]).name: int(r.get("size") or 0) for r in rows if r.get("type") == "file"}


def check_gguf(path: Path) -> None:
    from gguf import GGUFReader

    fields = GGUFReader(str(path)).fields

    def value(key):
        f = fields.get(key)
        if f is None:
            return None
        part = f.parts[f.data[0]]
        return part.tobytes().decode() if f.types[0].name == "STRING" else int(part[0])

    arch, eos = value("general.architecture"), value("tokenizer.ggml.eos_token_id")
    say(f"- GGUF `{path.name}`: architecture `{arch}`, eos `{eos}`")
    if eos != EOS:
        sys.exit(f"GGUF eos_token_id is {eos}, expected {EOS}")


def compare_ui(apk: zipfile.ZipFile) -> None:
    prefix = "assets/public/"
    differ, missing = [], []
    for name in apk.namelist():
        if not name.startswith(prefix) or name.endswith("/"):
            continue
        rel = name[len(prefix):]
        if rel in GENERATED:
            continue
        mine = WWW / rel
        if not mine.exists():
            missing.append(rel)
            continue
        a, b = apk.read(name), mine.read_bytes()
        if rel.endswith((".js", ".css", ".html", ".json", ".csv", ".txt", ".svg")):
            a, b = a.replace(b"\r\n", b"\n"), b.replace(b"\r\n", b"\n")
        if a != b:
            differ.append(rel)
    if not differ and not missing:
        say("- Web UI: identical to the APK")
        return
    say(f"- ⚠️ Web UI differs from the APK in {len(differ)} file(s); only in the APK: {len(missing)}")
    for rel in differ[:40]:
        say(f"  - differs: `{rel}`")
    for rel in missing[:20]:
        say(f"  - only in APK: `{rel}`")


def upload(local: Path, remote: str, dry: bool) -> None:
    say(f"  - upload `{remote}`")
    if not dry:
        modal("volume", "put", "--force", VOLUME, str(local), remote)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("apk", type=Path)
    ap.add_argument("--dry-run", action="store_true", help="report only, upload nothing")
    args = ap.parse_args()

    say(f"### APK `{args.apk.name}`")
    with zipfile.ZipFile(args.apk) as apk, tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ggufs = [n for n in apk.namelist() if n.startswith("assets/models/") and n.endswith(".gguf")]
        if len(ggufs) != 1:
            sys.exit(f"expected exactly one GGUF in assets/models, found {ggufs}")
        gguf = Path(apk.extract(ggufs[0], tmp))
        check_gguf(gguf)
        compare_ui(apk)

        say("- Models:")
        changed = False
        llm = volume_sizes("/models/llm")
        if llm.get(gguf.name) != gguf.stat().st_size:
            upload(gguf, f"/models/llm/{gguf.name}", args.dry_run)
            changed = True
        gguf.unlink()  # free 1.3 GB before the rest

        for prefix, (folder, wanted) in MODEL_FILES.items():
            have = volume_sizes(folder)
            for name in sorted(wanted):
                member = prefix + name
                if member not in apk.namelist():
                    sys.exit(f"{member} missing from the APK")
                local = Path(apk.extract(member, tmp))
                if name == "tokens.txt":  # Windows builds ship CRLF; sherpa-onnx then sees duplicate tokens
                    local.write_bytes(local.read_bytes().replace(b"\r\n", b"\n"))
                if have.get(name) != local.stat().st_size:
                    upload(local, f"{folder}/{name}", args.dry_run)
                    changed = True
                local.unlink()

        pointer = tmp / "CURRENT"
        pointer.write_text(gguf.name + "\n")
        upload(pointer, "/models/llm/CURRENT", args.dry_run)
        say(f"- Server will load `{gguf.name}`")
        if not changed:
            say("- No model file changed")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write("\n".join(report) + "\n")


if __name__ == "__main__":
    main()
