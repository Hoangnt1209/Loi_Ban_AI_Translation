# -*- coding: utf-8 -*-
import json
import os
import sys
import unicodedata
import numpy as np
import onnxruntime as ort
import soundfile as sf

sys.stdout.reconfigure(encoding='utf-8')

onnx_path = r"c:\Users\Admin\Documents\learn\voice_recognition\hmong_piper_vn\hmong_male_vn.onnx"
json_path = r"c:\Users\Admin\Documents\learn\voice_recognition\hmong_piper_vn\hmong_male_vn.onnx.json"

cfg = json.load(open(json_path, encoding="utf-8"))
id_map = cfg["phoneme_id_map"]
sr = cfg["audio"]["sample_rate"]

sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])

text = "Pêz tênhv Lai Châu muôx ntâu têz chơưsênhz mênhx cxưx nhoz uô kê."
phonemes = list(unicodedata.normalize("NFC", text.lower()))

ids = [id_map["^"][0], id_map["_"][0]]
for p in phonemes:
    if p in id_map:
        ids.extend(id_map[p])
        ids.extend(id_map["_"])
ids.extend(id_map["$"])

print(f"Phoneme IDs count: {len(ids)}")
print(f"IDs: {ids[:20]} ... {ids[-10:]}")

text_arr = np.expand_dims(np.array(ids, dtype=np.int64), 0)
text_lengths = np.array([text_arr.shape[1]], dtype=np.int64)

for spk in [0, 1]:
    sid = np.array([spk], dtype=np.int64)
    for length_scale in [1.0, 1.3, 1.6]:
        scales = np.array([0.667, length_scale, 0.8], dtype=np.float32)
        audio = sess.run(
            None,
            {
                "input": text_arr,
                "input_lengths": text_lengths,
                "scales": scales,
                "sid": sid,
            },
        )[0].squeeze()
        
        dur = len(audio) / sr
        out_wav = f"debug_spk{spk}_len{length_scale}.wav"
        sf.write(out_wav, audio, sr)
        print(f"Spk {spk}, length_scale {length_scale}: duration = {dur:.2f}s -> {out_wav}")

