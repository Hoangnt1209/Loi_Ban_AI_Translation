import io
import csv
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from import_recordings_to_train import safe_extract_recording_zip, shared_prompt_split


def archive(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as zf:
        for name, data in entries:
            zf.writestr(name, data)
    buffer.seek(0)
    return zipfile.ZipFile(buffer)


class SafeRecordingZipTest(unittest.TestCase):
    def test_extracts_expected_recording_layout(self):
        with tempfile.TemporaryDirectory() as folder, archive([
            ("manifest.jsonl", "{}\n"),
            ("audio/CORE_001.wav", b"RIFF"),
        ]) as zf:
            names = safe_extract_recording_zip(zf, folder)
            self.assertEqual(names, {"manifest.jsonl", "audio/CORE_001.wav"})
            self.assertEqual((Path(folder) / "audio/CORE_001.wav").read_bytes(), b"RIFF")

    def test_rejects_parent_escape(self):
        with tempfile.TemporaryDirectory() as folder, archive([
            ("../outside.wav", b"bad"),
        ]) as zf:
            with self.assertRaisesRegex(ValueError, "leaves extraction directory"):
                safe_extract_recording_zip(zf, folder)
            self.assertFalse((Path(folder).parent / "outside.wav").exists())

    def test_rejects_windows_absolute_path(self):
        with tempfile.TemporaryDirectory() as folder, archive([
            ("C:/outside.wav", b"bad"),
        ]) as zf:
            with self.assertRaisesRegex(ValueError, "Unsafe recording ZIP path"):
                safe_extract_recording_zip(zf, folder)

    def test_rejects_duplicate_member_names(self):
        with tempfile.TemporaryDirectory() as folder, archive([
            ("manifest.jsonl", "first"),
            ("manifest.jsonl", "second"),
        ]) as zf:
            with self.assertRaisesRegex(ValueError, "duplicate member names"):
                safe_extract_recording_zip(zf, folder)


class RecordingSplitTest(unittest.TestCase):
    def test_field_speaker_is_excluded_from_both_training_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shared, reserved = shared_prompt_split()
            self.assertEqual((len(shared), len(reserved)), (200, 40))
            held_prompt = "READ_NEW_001"
            self.assertIn(held_prompt, reserved)
            training_prompt = min(shared - reserved)
            added_training = "READ_NEW_1000"
            added_holdout = "READ_NEW_1006"
            added = {added_training, added_holdout}
            cases = [('A', 'CORE_001'), ('B', 'CORE_002'), ('B', 'FIELD_001'), ('A', 'CORE_003'),
                     ('CB01', 'PILOT_001'), ('CB03', 'PILOT_002'),
                     ('CB01', held_prompt), ('CB03', held_prompt),
                     ('CB01', training_prompt), ('CB03', training_prompt),
                     ('CB01', added_training), ('CB03', added_training),
                     ('CB01', added_holdout), ('CB03', added_holdout)]
            reviews = []
            with zipfile.ZipFile(folder / 'recordings.zip', 'w') as zf:
                manifest = []
                for index, (speaker, utterance) in enumerate(cases, 1):
                    wav = io.BytesIO()
                    with wave.open(wav, 'wb') as audio:
                        audio.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
                        audio.writeframes(struct.pack('<h', 1000 * index) * 16000)
                    data = wav.getvalue()
                    path = f'audio/{speaker}_{utterance}.wav'
                    zf.writestr(path, data)
                    manifest.append({'speaker_id': speaker, 'utt_id': utterance, 'audio_filepath': path,
                                     'script_batch': 2 if utterance in added else 1})
                    pair = 3 if utterance == 'CORE_003' else utterance if utterance in shared | added else index
                    reviews.append([speaker, utterance, hashlib.sha256(data).hexdigest(),
                                    f'Mông {index}', f'VIỆT {pair}!' if utterance == 'CORE_003' else f'Việt {pair}'])
                zf.writestr('manifest.jsonl', '\n'.join(map(json.dumps, manifest)))
            sheet = folder / 'reviewed.csv'
            with sheet.open('w', encoding='utf8', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(['speaker_id', 'utt_id', 'wav_sha256', 'reviewed_mvn', 'reviewed_vi'])
                writer.writerows(reviews)
            script = Path(__file__).with_name('import_recordings_to_train.py')
            run = subprocess.run([sys.executable, '-X', 'utf8', str(script), '--collected-dir', str(folder),
                                  '--reviewed', str(sheet)], capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr.decode('utf8', errors='replace'))

            def rows(name):
                return list(map(json.loads, (folder / name).read_text(encoding='utf8').splitlines()))

            self.assertEqual([r['speaker'] for r in rows('combined_asr_manifest.jsonl')], ['A', 'A'] + ['CB01'] * 5)
            self.assertEqual([r['utt_id'] for r in rows('combined_llm_pairs.jsonl')],
                             ['CORE_001', 'PILOT_001', training_prompt, added_training])
            for name in ('combined_asr_manifest.jsonl', 'heldout_asr_manifest.jsonl'):
                for row in rows(name):
                    wav = Path(row['audio_filepath'])
                    self.assertFalse(wav.is_absolute())
                    self.assertEqual(hashlib.sha256((folder / wav).read_bytes()).hexdigest(), row['wav_sha256'])
            held_ids = ['B_CORE_002', 'B_FIELD_001', 'CB03_PILOT_002', f'CB03_{held_prompt}']
            self.assertEqual([r['id'] for r in rows('heldout_llm_pairs.jsonl')], held_ids + [f'CB03_{added_holdout}'])
            self.assertEqual([r['id'] for r in rows('heldout_asr_manifest.jsonl')],
                             held_ids + [f'CB03_{training_prompt}', f'CB03_{added_training}', f'CB03_{added_holdout}'])


if __name__ == "__main__":
    unittest.main()
