"""Modal deployment for the Lời Bản iOS PWA: one HTTPS origin serves the PWA and the AI API.

    modal deploy deploy/modal/app.py

URL: https://<your-modal-workspace>--loiban.modal.run
Model weights live in the Modal Volume "loiban-models" — see deploy/modal/README.md.
"""

import os
from pathlib import Path

import modal

HERE = Path(__file__).parent
WWW = HERE.parent.parent / "mobile_app_pkg" / "www"

# 0 = scale to zero (cheapest, ~20-40 s cold start). Set 1 during field work for instant replies.
MIN_CONTAINERS = int(os.environ.get("LOIBAN_MIN_CONTAINERS", "0"))

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("libgomp1", "build-essential", "cmake")
    .pip_install("fastapi[standard]==0.115.12", "numpy<2.3", "sherpa-onnx==1.13.8")
    # Built from source: the prebuilt "cpu" wheel links musl and fails on Debian.
    # GGML_NATIVE=OFF so the binary runs on whichever x86 CPU Modal schedules us on.
    .run_commands('CMAKE_ARGS="-DGGML_NATIVE=OFF" pip install llama-cpp-python==0.3.19')
    .add_local_dir(WWW, "/web", copy=True, ignore=["**/.DS_Store"])
    .add_local_file(HERE / "extract_audio.py", "/opt/extract_audio.py", copy=True)
    .run_commands("python /opt/extract_audio.py /web/audio")
    .env({"MODELS_DIR": "/vol/models", "WEB_DIR": "/web", "NUM_THREADS": "4"})
    .add_local_python_source("server", "mvn_text")
)

app = modal.App("loiban", image=image)
models = modal.Volume.from_name("loiban-models", create_if_missing=True)


@app.function(
    volumes={"/vol": models},  # `modal volume put ... models /` lands in /models inside the Volume,
    cpu=4.0,
    memory=6144,
    min_containers=MIN_CONTAINERS,
    scaledown_window=600,  # keep warm 10 min after the last request
    timeout=300,
)
@modal.concurrent(max_inputs=16)
@modal.asgi_app(label="loiban")
def web():
    import server

    return server.app
