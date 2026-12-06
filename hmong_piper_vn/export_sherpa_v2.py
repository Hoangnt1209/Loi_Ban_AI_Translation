#!/usr/bin/env python3
"""Attach Sherpa-ONNX character-frontend metadata to exported Piper ONNX model."""
import pathlib
import shutil
import sys
import onnx

raw_onnx = pathlib.Path(sys.argv[1])
sherpa_onnx_out = pathlib.Path(sys.argv[2])

m = onnx.load(str(raw_onnx))
props = {
    "model_type": "vits",
    "comment": "piper",
    "frontend": "characters",
    "has_espeak": "0",
    "language": "Hmong-VN",
    "n_speakers": "1",
    "sample_rate": "22050",
    "add_blank": "1",
    "pad_id": "0",
    "bos_id": "1",
    "eos_id": "2",
}
existing = {p.key: p for p in m.metadata_props}
for k, v in props.items():
    if k in existing:
        existing[k].value = v
    else:
        entry = m.metadata_props.add()
        entry.key = k
        entry.value = v

onnx.save(m, str(sherpa_onnx_out))
print(f"[✓] Saved Sherpa-ONNX VITS model -> {sherpa_onnx_out} ({sherpa_onnx_out.stat().st_size:,} bytes)")
