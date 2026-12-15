#!/usr/bin/env python3
"""Modular Language Bundle Packager & SHA-256 Verifier for 54 Ethnic Groups Architecture.

Packages a self-contained, SHA-256-verified ethnic language bundle (ASR + NMT LoRA/metadata +
TTS + Phrasebook) into a compact archive ready for CDN / Play Asset Delivery download on Android.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pack_bundle(
    bundle_id: str,
    display_name: str,
    language_family: str,
    version: str,
    asr_dir: Path,
    tts_dir: Path,
    phrasebook_path: Path | None,
    nmt_lora_path: Path | None,
    out_dir: Path,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    stage = out_dir / f"_stage_{bundle_id}"
    if stage.exists():
        shutil.rmtree(stage)
    stage.mkdir(parents=True)

    artifacts = {}

    def add_file(key: str, src: Path, rel_dst: str):
        dst = stage / rel_dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        artifacts[key] = {
            "path": rel_dst.replace("\\", "/"),
            "bytes": dst.stat().st_size,
            "sha256": sha256_file(dst),
        }

    # 1. ASR (Streaming Zipformer INT8, 0 hotwords)
    for part, fname in (
        ("asr_encoder", "encoder.int8.onnx"),
        ("asr_decoder", "decoder.int8.onnx"),
        ("asr_joiner", "joiner.int8.onnx"),
        ("asr_tokens", "tokens.txt"),
    ):
        p = asr_dir / fname
        assert p.exists(), f"Missing ASR file: {p}"
        add_file(part, p, f"asr/{fname}")

    # Verify ZERO hotwords / RNN-LM contamination
    for bad in asr_dir.glob("*"):
        low = bad.name.lower()
        assert "hotword" not in low and "rnn_lm" not in low and "bpe.vocab" not in low, (
            f"Forbidden ASR artifact in {asr_dir}: {bad.name}"
        )

    # 2. TTS (Piper VITS)
    tts_onnx = sorted(tts_dir.glob("*.onnx"))
    assert tts_onnx, f"Missing TTS .onnx in {tts_dir}"
    add_file("tts_model", tts_onnx[0], "tts/voice.onnx")
    tts_tok = tts_dir / "tokens.txt"
    assert tts_tok.exists(), f"Missing TTS tokens.txt in {tts_dir}"
    add_file("tts_tokens", tts_tok, "tts/tokens.txt")

    # 3. Optional NMT GGUF LoRA Adapter
    if nmt_lora_path and nmt_lora_path.exists():
        add_file("nmt_lora", nmt_lora_path, f"nmt/{nmt_lora_path.name}")

    # 4. Optional Phrasebook / Lexicon
    if phrasebook_path and phrasebook_path.exists():
        add_file("phrasebook", phrasebook_path, f"content/{phrasebook_path.name}")

    total_bytes = sum(a["bytes"] for a in artifacts.values())
    manifest = {
        "bundle_id": bundle_id,
        "display_name": display_name,
        "language_family": language_family,
        "version": version,
        "min_core_version": "1.0.0",
        "total_bytes": total_bytes,
        "total_mb": round(total_bytes / (1024 * 1024), 2),
        "artifacts": artifacts,
    }
    manifest_p = stage / "manifest.json"
    manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Pack into STORED/DEFLATED zip bundle (DEFLATED for smaller CDN download; Android extracts & verifies SHA-256)
    zip_path = out_dir / f"{bundle_id}_v{version}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in sorted(stage.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(stage).as_posix())

    # Verify extracted archive SHA-256 integrity
    with zipfile.ZipFile(zip_path, "r") as zf:
        m_read = json.loads(zf.read("manifest.json").decode("utf-8"))
        for key, info in m_read["artifacts"].items():
            raw = zf.read(info["path"])
            assert len(raw) == info["bytes"], f"Size mismatch on {key}"
            assert hashlib.sha256(raw).hexdigest() == info["sha256"], f"SHA-256 mismatch on {key}"

    shutil.rmtree(stage)
    manifest["zip_path"] = str(zip_path)
    manifest["zip_mb"] = round(zip_path.stat().st_size / (1024 * 1024), 2)
    (out_dir / f"{bundle_id}_v{version}_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"[✓] Verified Bundle {bundle_id} v{version}: raw={manifest['total_mb']} MB | "
        f"download_zip={manifest['zip_mb']} MB | files={len(artifacts)} | SHA-256=PASS"
    )
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle-id", default="hmn_vn_standard")
    ap.add_argument("--display-name", default="Tiếng Mông · Chuẩn Việt Nam")
    ap.add_argument("--family", default="hmong_mien")
    ap.add_argument("--version", default="1.0.0")
    ap.add_argument("--asr-dir", required=True)
    ap.add_argument("--tts-dir", default="mobile_app_pkg/android/app/src/main/assets/vits")
    ap.add_argument("--phrasebook", default="mobile_app_pkg/js/data/lexicon.js")
    ap.add_argument("--nmt-lora", default="")
    ap.add_argument("--out-dir", default="bundles_release")
    args = ap.parse_args()
    pack_bundle(
        bundle_id=args.bundle_id,
        display_name=args.display_name,
        language_family=args.family,
        version=args.version,
        asr_dir=Path(args.asr_dir),
        tts_dir=Path(args.tts_dir),
        phrasebook_path=Path(args.phrasebook) if args.phrasebook else None,
        nmt_lora_path=Path(args.nmt_lora) if args.nmt_lora else None,
        out_dir=Path(args.out_dir),
    )


if __name__ == "__main__":
    main()
