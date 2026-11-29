#!/usr/bin/env python3
"""
Import & Validate 10-Speaker Recording ZIPs into Training Manifests for ASR + LLM (+ TTS).

Usage:
  1. Put all `<SPK>_hmong_dataset.zip` files inside `hmong_recording_kit/collected/`
  2. Run:
       python import_recordings_to_train.py --auto-asr
  3. Listen to each clip and enter reviewed_mvn and, for translation, reviewed_vi in review_sheet.csv.
  4. Run again with --reviewed collected/review_sheet.csv and optionally --holdout-speaker SPK10.
     Outputs inside `hmong_recording_kit/collected/`:
       - `extracted/<SPK_ID>/...`      (16kHz mono PCM WAVs)
       - `combined_asr_manifest.jsonl` (Ready for Lhotse / Zipformer V2 fine-tuning)
       - `heldout_asr_manifest.jsonl` (Reviewed clips from FIELD and other holdout speakers)
       - `heldout_llm_pairs.jsonl` (Reviewed bilingual references for reserved prompts)
       - `combined_llm_pairs.jsonl`    (Ready for Sailor2-1B bilingual fine-tuning)
       - `review_sheet.csv`            (UTF-8 BOM for human reviewer to verify actual spoken MVN)
"""
import argparse
import csv
import glob
from hashlib import sha256
from itertools import zip_longest
import json
import os
from pathlib import Path
import re
import unicodedata
import wave
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COLLECTED_DIR = os.path.join(HERE, "collected")
ASR_V2_DIR = os.path.join(ROOT, "hmong_zipformer_vn", "onnx_release_v2")
ASR_DECODE_DIR = os.path.join(ROOT, "mobile_app_pkg", "android", "app", "src", "main", "assets", "zipformer")


def safe_extract_recording_zip(zf: zipfile.ZipFile, destination: str) -> set[str]:
    """Extract a recording archive without allowing absolute paths or zip-slip."""
    root = Path(destination).resolve()
    members = zf.infolist()
    names = [member.filename for member in members]
    if len(names) != len(set(names)):
        raise ValueError("Recording ZIP contains duplicate member names")
    for member in members:
        name = member.filename.replace("\\", "/")
        if not name or name.startswith("/") or re_drive_path(name):
            raise ValueError(f"Unsafe recording ZIP path: {member.filename}")
        target = (root / name).resolve()
        if not target.is_relative_to(root):
            raise ValueError(f"Recording ZIP path leaves extraction directory: {member.filename}")
        if member.is_dir():
            continue
        # The recorder exports short PCM clips. This rejects implausibly large
        # expanded members before they can exhaust the workstation disk.
        if member.file_size > 256 * 1024 * 1024:
            raise ValueError(f"Recording ZIP member is unexpectedly large: {member.filename}")
    zf.extractall(root, members)
    return set(names)


def re_drive_path(path: str) -> bool:
    return len(path) >= 2 and path[1] == ":" and path[0].isalpha()


def read_wav_16k(path: str) -> tuple[np.ndarray, int]:
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        arr = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sw}")
    if nch > 1:
        arr = arr.reshape(-1, nch)[:, 0]
    if sr != 16000:
        new_len = max(1, int(round(len(arr) * 16000.0 / sr)))
        arr = np.interp(np.linspace(0, len(arr) - 1, new_len), np.arange(len(arr)), arr).astype(np.float32)
        sr = 16000
    return arr, sr


def init_asr_if_needed(auto_asr: bool):
    if not auto_asr:
        return None
    import sherpa_onnx
    return sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=os.path.join(ASR_V2_DIR, "tokens.txt"),
        encoder=os.path.join(ASR_V2_DIR, "encoder.int8.onnx"),
        decoder=os.path.join(ASR_V2_DIR, "decoder.int8.onnx"),
        joiner=os.path.join(ASR_V2_DIR, "joiner.int8.onnx"),
        num_threads=2,
        sample_rate=16000,
        feature_dim=80,
        decoding_method="modified_beam_search",
        max_active_paths=4,
        modeling_unit="bpe",
        bpe_vocab=os.path.join(ASR_DECODE_DIR, "bpe.vocab"),
        hotwords_file=os.path.join(ASR_DECODE_DIR, "hotwords.txt"),
        hotwords_score=1.5,
    )


def read_reviews(path: Path | None):
    reviews = {}
    if path is None:
        return reviews
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        fields = {"speaker_id", "utt_id", "wav_sha256", "reviewed_mvn", "reviewed_vi"}
        if not fields.issubset(rows.fieldnames or ()):
            raise ValueError("The reviewed CSV is missing columns. Generate a new review sheet first.")
        for row in rows:
            key = (row["speaker_id"], row["utt_id"])
            if key in reviews:
                raise ValueError(f"Duplicate review for {key}")
            reviews[key] = row
    return reviews


def write_jsonl(path: Path, rows):
    pending = path.with_suffix(".jsonl.tmp")
    with pending.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    pending.replace(path)


def translation_key(text: str) -> str:
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold()))


def shared_prompt_split():
    """Reserve text by prompt, independently of the held-out audio speaker."""
    deck = Path(HERE) / "remote" / "deck.json"
    if not deck.is_file():
        return set(), set()
    prompts = [row for row in json.loads(deck.read_text(encoding="utf-8"))["prompts"] if row.get("batch", 1) == 1]
    by_topic = {}
    for row in prompts:
        by_topic.setdefault(row["topic"], []).append(row["id"])
    # Keep the complete contrasting set for two vs twelve and buy vs sell together.
    all_ids = {row["id"] for row in prompts}
    reserved = all_ids & {"READ_NEW_001", "READ_NEW_002", "READ_NEW_003"}
    groups = sorted(by_topic.values(), key=lambda group: (-len(group), group[0]))
    groups = [sorted((key for key in group if key not in reserved),
                     key=lambda key: sha256(key.encode("ascii")).digest())[:-1]
              for group in groups]
    for candidates in zip_longest(*groups):
        for key in candidates:
            if len(reserved) >= len(all_ids) // 5:
                return all_ids, reserved
            if key is not None:
                reserved.add(key)
    return all_ids, reserved


def main():
    ap = argparse.ArgumentParser(description="Validate & merge Hmong recording ZIPs for ASR/LLM.")
    ap.add_argument("--collected-dir", default=COLLECTED_DIR, help="Directory containing exported speaker ZIPs")
    ap.add_argument("--auto-asr", action="store_true", help="Run Zipformer V2 INT8 to generate draft MVN transcripts")
    ap.add_argument("--reviewed", type=Path, help="CSV with transcriptions checked against the actual recordings")
    ap.add_argument("--holdout-speaker", action="append", default=[], help="Keep this speaker out of all training outputs")
    args = ap.parse_args()
    reviews = read_reviews(args.reviewed)
    excluded_speakers = set(args.holdout_speaker)
    shared_ids, llm_reserved = shared_prompt_split()

    os.makedirs(args.collected_dir, exist_ok=True)
    extract_root = os.path.join(args.collected_dir, "extracted")
    os.makedirs(extract_root, exist_ok=True)

    zips = sorted(glob.glob(os.path.join(args.collected_dir, "*.zip")))
    if not zips:
        print(f"[!] Chưa tìm thấy file .zip nào trong {args.collected_dir}")
        return

    rec = init_asr_if_needed(args.auto_asr)
    reviewed_rows = []
    asr_rows = []
    holdout_rows = []
    llm_rows = {}
    holdout_llm_rows = []
    review_rows = []
    recorded_speakers = set()
    seen = set()
    reviewed_audio_speakers = {}
    stats = {"zips": len(zips), "total_clips": 0, "reviewed_clips": 0, "stale_reviews": 0,
             "too_short": 0, "too_quiet": 0, "clipped": 0}

    for zp in zips:
        zname = os.path.splitext(os.path.basename(zp))[0]
        spk_dir = os.path.join(extract_root, zname)
        os.makedirs(spk_dir, exist_ok=True)
        with zipfile.ZipFile(zp, "r") as zf:
            members = safe_extract_recording_zip(zf, spk_dir)

        man_path = os.path.join(spk_dir, "manifest.jsonl")
        if "manifest.jsonl" not in members:
            print(f"[!] Bỏ qua {zp}: thiếu manifest.jsonl")
            continue

        with open(man_path, "r", encoding="utf-8") as mf:
            for line in mf:
                if not line.strip():
                    continue
                item = json.loads(line)
                stats["total_clips"] += 1
                wav_rel = item["audio_filepath"]
                wav_abs = os.path.join(spk_dir, wav_rel.replace("/", os.sep))
                if not Path(wav_abs).resolve().is_relative_to(Path(spk_dir).resolve()):
                    raise ValueError(f"Recording path leaves the extracted archive: {wav_rel}")
                if wav_rel not in members or not os.path.exists(wav_abs):
                    continue
                speaker = item.get("speaker_id", zname)
                utterance = item.get("utt_id", "")
                if not speaker or not utterance:
                    raise ValueError(f"Missing speaker or utterance ID in {man_path}")
                script_batch = item.get("script_batch", 1)
                if (isinstance(script_batch, int) and script_batch > 1
                        and re.fullmatch(r"READ_NEW_\d{4,}", utterance)):
                    shared_ids.add(utterance)
                    if sha256(utterance.encode("ascii")).digest()[0] < 51:
                        llm_reserved.add(utterance)
                key = (speaker, utterance)
                if key in seen:
                    raise ValueError(f"Duplicate recording for {key}")
                seen.add(key)
                recorded_speakers.add(speaker)
                if speaker == "CB03" or item.get("pack") == "FIELD" or utterance.startswith("FIELD_"):
                    excluded_speakers.add(speaker)
                wav_hash = sha256(Path(wav_abs).read_bytes()).hexdigest()
                review = reviews.get(key, {})
                if review and review["wav_sha256"] != wav_hash:
                    stats["stale_reviews"] += 1
                    review = {}
                reviewed_mvn = (review.get("reviewed_mvn") or "").strip()
                reviewed_vi = (review.get("reviewed_vi") or "").strip()

                arr, sr = read_wav_16k(wav_abs)
                dur = len(arr) / float(sr)
                rms = float(np.sqrt(np.mean(arr ** 2))) if len(arr) else 0.0
                peak = float(np.max(np.abs(arr))) if len(arr) else 0.0

                flag = "OK"
                if dur < 0.55:
                    stats["too_short"] += 1
                    flag = "TOO_SHORT"
                elif rms < 0.003:
                    stats["too_quiet"] += 1
                    flag = "TOO_QUIET"
                elif peak > 0.995:
                    stats["clipped"] += 1
                    flag = "CLIPPED"

                asr_draft = ""
                if rec is not None and dur >= 0.55:
                    st = rec.create_stream()
                    st.accept_waveform(sr, arr)
                    st.accept_waveform(sr, np.zeros(int(sr * 0.5), dtype=np.float32))
                    st.input_finished()
                    while rec.is_ready(st):
                        rec.decode_stream(st)
                    asr_draft = rec.get_result(st).strip()

                text_mvn = (item.get("text") or item.get("suggested_mvn") or "").strip()
                vi_text = (item.get("vi") or "").strip()

                review_rows.append([
                    speaker,
                    utterance,
                    wav_abs,
                    f"{dur:.2f}",
                    f"{rms:.4f}",
                    f"{peak:.3f}",
                    flag,
                    vi_text,
                    text_mvn,
                    asr_draft,
                    wav_hash,
                    reviewed_mvn,
                    reviewed_vi,
                ])

                if reviewed_mvn and flag in {"OK", "TOO_QUIET"}:
                    previous_speaker = reviewed_audio_speakers.setdefault(wav_hash, speaker)
                    if previous_speaker != speaker:
                        raise ValueError(f"The same reviewed recording has two speaker IDs: {previous_speaker}, {speaker}")
                    reviewed_rows.append((flag, utterance, reviewed_vi, reviewed_mvn, {
                        "id": f"{speaker}_{utterance}",
                        "speaker": speaker,
                        "audio_filepath": Path(wav_abs).resolve().relative_to(Path(args.collected_dir).resolve()).as_posix(),
                        "wav_sha256": wav_hash,
                        "duration": round(dur, 3),
                        "text": reviewed_mvn.lower(),
                        "vi": reviewed_vi,
                        "asr_draft": asr_draft,
                        "quality_flag": flag,
                    }))

    for flag, utterance, reviewed_vi, reviewed_mvn, row in reviewed_rows:
        held = row["speaker"] in excluded_speakers
        if flag != "OK" and not held:
            continue
        stats["reviewed_clips"] += 1
        if held:
            holdout_rows.append(row)
            if reviewed_vi and (utterance not in shared_ids or utterance in llm_reserved):
                holdout_llm_rows.append({
                    "id": row["id"],
                    "speaker": row["speaker"],
                    "utt_id": utterance,
                    "vi": reviewed_vi,
                    "mvn": reviewed_mvn,
                })
            continue
        asr_rows.append(row)
        pair = (translation_key(reviewed_vi), translation_key(reviewed_mvn))
        if reviewed_vi and utterance not in llm_reserved and pair not in llm_rows:
            llm_rows[pair] = {
                "vi": reviewed_vi,
                "mvn": reviewed_mvn,
                "utt_id": utterance,
                "source": ("native_caobang_shared_recording" if utterance in shared_ids
                           else "native_caobang_pilot_recording" if utterance.startswith("PILOT_")
                           else "native_10spk_recording"),
            }

    if missing := excluded_speakers - recorded_speakers:
        ap.error(f"Holdout speakers not present in the ZIPs: {', '.join(sorted(missing))}")
    folder = Path(args.collected_dir)
    asr_out = folder / "combined_asr_manifest.jsonl"
    held_out = folder / "heldout_asr_manifest.jsonl"
    llm_out = folder / "combined_llm_pairs.jsonl"
    held_llm_out = folder / "heldout_llm_pairs.jsonl"
    write_jsonl(asr_out, asr_rows)
    write_jsonl(held_out, holdout_rows)
    held_vi = {translation_key(row["vi"]) for row in holdout_llm_rows}
    held_mvn = {translation_key(row["mvn"]) for row in holdout_llm_rows}
    llm_train = [row for (vi, mvn), row in llm_rows.items()
                 if vi not in held_vi and mvn not in held_mvn]
    write_jsonl(llm_out, llm_train)
    write_jsonl(held_llm_out, holdout_llm_rows)

    # Keep any existing sheet because it can contain edits made by the reviewer.
    rev_out = folder / "review_sheet.csv"
    revision = 2
    while rev_out.exists():
        rev_out = folder / f"review_sheet_{revision}.csv"
        revision += 1
    with rev_out.open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["speaker_id", "utt_id", "wav_path", "duration_sec", "rms", "peak",
                    "quality_flag", "text_vi", "text_mvn_edited", "text_mvn_asr_draft",
                    "wav_sha256", "reviewed_mvn", "reviewed_vi"])
        w.writerows(review_rows)

    print(f"[✓] Import Summary: {stats}")
    print(f"[✓] ASR manifest : {asr_out} ({len(asr_rows)} clips)")
    print(f"[✓] ASR holdout  : {held_out} ({len(holdout_rows)} clips)")
    print(f"[✓] LLM pairs    : {llm_out} ({len(llm_train)} unique pairs, "
          f"{len(llm_rows) - len(llm_train)} excluded for holdout overlap)")
    print(f"[✓] LLM holdout  : {held_llm_out} ({len(holdout_llm_rows)} reviewed pairs)")
    print(f"[✓] Review sheet : {rev_out}")


if __name__ == "__main__":
    main()
