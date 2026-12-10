"""Lời Bản web backend: serves the PWA and the three AI engines the APK runs on-device.

Endpoints match what www/js/web_bridge.js and translatorService.js call:
  GET  /api/health                -> {"ok": bool, "engines": {...}}
  POST /api/transcribe_b64        {"base64": <16 kHz mono WAV>, "lang": "hmong"|"vi"} -> {"text": str}
  GET  /api/tts_stream?text=&rate= -> audio/wav (VITS Piper, same config as Android)
  POST /v1/chat/completions       OpenAI-style, forwarded to the Hy-MT3-1.8B GGUF (llama.cpp, GGUF chat template)
Everything else is the static PWA from WEB_DIR.

Model layout under MODELS_DIR mirrors android/app/src/main/assets:
  llm/hmong-hy-mt3-*.gguf          (LOIBAN_LLM, else the name in llm/CURRENT, else newest by name)
  zipformer/{encoder,decoder,joiner}.int8.onnx, tokens.txt, mvn_rnn_lm_v2.int8.onnx (ASR V7 + RNN-LM v2)
  zipformer_vi/{encoder.int8.onnx,decoder.onnx,joiner.int8.onnx,tokens.txt}
  vits/{model.onnx,tokens.txt}     (Piper VITS, NFD character frontend, no espeak)
Engine settings and text/audio front-ends mirror the APK (see mvn_text.py).

Run locally:  MODELS_DIR=... WEB_DIR=mobile_app_pkg/www uvicorn server:app --port 8088
"""

import base64
import io
import json
import re
import logging
import os
import threading
import wave
from pathlib import Path

import numpy as np
from mvn_text import prepare_text_for_piper, quiet_gain_for_retry, trim_for_mong
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

log = logging.getLogger("loiban")
logging.basicConfig(level=logging.INFO)

MODELS_DIR = Path(os.environ.get("MODELS_DIR", "/models"))
WEB_DIR = Path(os.environ.get("WEB_DIR", "/web"))
NUM_THREADS = int(os.environ.get("NUM_THREADS", "4"))

MAX_AUDIO_SECONDS = 30
MAX_TTS_CHARS = 500
MAX_PROMPT_CHARS = 4000  # the app now sends up to 4 turns of conversation context
MAX_NEW_TOKENS = 256  # llama-server --n-predict 256 in the APK


class Engines:
    """Loads each engine independently so one missing model doesn't take down the rest."""

    def __init__(self):
        self.asr_hmong = self.asr_vi = self.tts = self.llm = None
        self.errors: dict[str, str] = {}
        self.locks = {k: threading.Lock() for k in ("asr_hmong", "asr_vi", "tts", "llm")}
        self.loaded = threading.Event()

    def load(self):
        for name, fn in (
            ("asr_hmong", self._load_asr_hmong),
            ("asr_vi", self._load_asr_vi),
            ("tts", self._load_tts),
            ("llm", self._load_llm),
        ):
            try:
                setattr(self, name, fn())
                log.info("[✓] %s loaded", name)
            except Exception as e:  # noqa: BLE001 - report any load failure in /api/health
                self.errors[name] = str(e)
                log.error("[!] %s failed to load: %s", name, e)
        self.loaded.set()

    @staticmethod
    def _need(path: Path) -> str:
        if not path.exists():
            raise FileNotFoundError(f"missing {path.relative_to(MODELS_DIR)}")
        return str(path)

    def _load_asr_hmong(self):
        import sherpa_onnx

        d = MODELS_DIR / "zipformer"
        lm = d / "mvn_rnn_lm_v2.int8.onnx"
        # Same as ZipformerEngineManager.java: beam search, 4 paths, blank penalty 0.40, RNN-LM scale 0.15, 0 hotwords.
        return sherpa_onnx.OnlineRecognizer.from_transducer(
            tokens=self._need(d / "tokens.txt"),
            encoder=self._need(d / "encoder.int8.onnx"),
            decoder=self._need(d / "decoder.int8.onnx"),
            joiner=self._need(d / "joiner.int8.onnx"),
            num_threads=NUM_THREADS,
            decoding_method="modified_beam_search",
            max_active_paths=4,
            blank_penalty=0.40,
            **({"lm": str(lm), "lm_scale": 0.15} if lm.exists() else {}),
        )

    def _load_asr_vi(self):
        import sherpa_onnx

        d = MODELS_DIR / "zipformer_vi"
        if (d / "encoder.onnx").exists() and (d / "joiner.onnx").exists():
            return sherpa_onnx.OnlineRecognizer.from_transducer(
                encoder=self._need(d / "encoder.onnx"),
                decoder=self._need(d / "decoder.onnx"),
                joiner=self._need(d / "joiner.onnx"),
                tokens=self._need(d / "tokens.txt"),
                num_threads=NUM_THREADS,
                decoding_method="greedy_search",
            )
        return sherpa_onnx.OfflineRecognizer.from_transducer(
            encoder=self._need(d / "encoder.int8.onnx"),
            decoder=self._need(d / "decoder.onnx"),
            joiner=self._need(d / "joiner.int8.onnx"),
            tokens=self._need(d / "tokens.txt"),
            num_threads=NUM_THREADS,
            decoding_method="greedy_search",
        )

    def _load_tts(self):
        import sherpa_onnx

        d = MODELS_DIR / "vits"
        vits = sherpa_onnx.OfflineTtsVitsModelConfig(
            model=self._need(d / "model.onnx"),
            tokens=self._need(d / "tokens.txt"),
            data_dir="",  # character (NFD) frontend, no espeak
            noise_scale=0.45,  # same values as VitsPiperEngineManager.java
            noise_scale_w=0.55,
            length_scale=0.98,
        )
        cfg = sherpa_onnx.OfflineTtsConfig(
            model=sherpa_onnx.OfflineTtsModelConfig(vits=vits, num_threads=NUM_THREADS, provider="cpu")
        )
        return sherpa_onnx.OfflineTts(cfg)

    def _load_llm(self):
        from llama_cpp import Llama

        name = os.environ.get("LOIBAN_LLM")
        current = MODELS_DIR / "llm" / "CURRENT"  # written by deploy/ci/sync_apk.py: the GGUF shipped in the APK
        if not name and current.exists():
            name = current.read_text().strip() or None
        found = sorted((MODELS_DIR / "llm").glob("hmong-hy-mt3-*.gguf"))
        path = self._need(MODELS_DIR / "llm" / name) if name else (str(found[-1]) if found else self._need(MODELS_DIR / "llm" / "hmong-hy-mt3.gguf"))
        log.info("LLM: %s", Path(path).name)
        # -c 2048 as llama-server in the APK; the GGUF's own chat template (Hy-MT) builds the prompt.
        return Llama(model_path=path, n_ctx=2048, n_threads=NUM_THREADS, verbose=False)

    def status(self) -> dict:
        return {
            name: (
                "ready" if getattr(self, name) is not None
                else self.errors.get(name, "loading" if not self.loaded.is_set() else "unavailable")
            )
            for name in ("asr_hmong", "asr_vi", "tts", "llm")
        }


engines = Engines()
app = FastAPI(title="Lời Bản API", docs_url=None, redoc_url=None)


@app.on_event("startup")
def start_loading():
    # Load in the background so /api/health and the PWA answer immediately during a cold start.
    threading.Thread(target=engines.load, daemon=True).start()


def read_wav_b64(b64: str) -> tuple[np.ndarray, int]:
    try:
        raw = base64.b64decode(b64, validate=False)
        with wave.open(io.BytesIO(raw)) as w:
            if w.getsampwidth() != 2:
                raise ValueError("expected 16-bit PCM")
            sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
            if n / sr > MAX_AUDIO_SECONDS:
                raise ValueError(f"audio longer than {MAX_AUDIO_SECONDS}s")
            pcm = np.frombuffer(w.readframes(n), dtype=np.int16)
    except (wave.Error, ValueError, EOFError) as e:
        raise HTTPException(400, f"invalid WAV: {e}") from e
    if ch > 1:
        pcm = pcm.reshape(-1, ch).mean(axis=1)
    return (pcm.astype(np.float32) / 32768.0), sr


def require(engine_name: str):
    engines.loaded.wait(timeout=90)  # a request that arrives during cold start waits for the models
    eng = getattr(engines, engine_name)
    if eng is None:
        raise HTTPException(503, f"{engine_name} unavailable: {engines.errors.get(engine_name, 'loading')}")
    return eng


class TranscribeIn(BaseModel):
    base64: str = Field(max_length=int(16000 * 2 * MAX_AUDIO_SECONDS * 1.4) + 1000)
    lang: str = "vi"


@app.get("/api/health")
def health():
    status = engines.status()
    return {
        "ok": all(v == "ready" for v in status.values()),
        "loading": not engines.loaded.is_set(),
        "engines": status,
    }


@app.post("/api/transcribe_b64")
def transcribe(body: TranscribeIn):
    samples, sr = read_wav_b64(body.base64)
    if body.lang == "hmong":
        rec = require("asr_hmong")

        def decode(x):
            s = rec.create_stream()
            s.accept_waveform(sr, x)
            s.accept_waveform(sr, np.zeros(max(1600, sr // 2), dtype=np.float32))  # trailing frames, as the APK
            s.input_finished()
            while rec.is_ready(s):
                rec.decode_stream(s)
            res = rec.get_result(s)
            return (res if isinstance(res, str) else getattr(res, "text", "")).strip()

        with engines.locks["asr_hmong"]:
            samples = trim_for_mong(samples, sr)
            text = decode(samples)
            if not text:  # quiet speaker: retry louder, as QuietSpeechGain.forRetry
                boosted = quiet_gain_for_retry(samples, sr)
                if boosted is not samples:
                    text = decode(boosted.astype(np.float32))
    else:
        rec = require("asr_vi")
        with engines.locks["asr_vi"]:
            s = rec.create_stream()
            if hasattr(rec, "is_ready"):
                s.accept_waveform(sr, np.zeros(max(1600, sr // 5), dtype=np.float32))
                s.accept_waveform(sr, samples)
                s.accept_waveform(sr, np.zeros(max(1600, sr // 2), dtype=np.float32))
                s.input_finished()
                while rec.is_ready(s):
                    rec.decode_stream(s)
                res = rec.get_result(s)
                text = (res if isinstance(res, str) else getattr(res, "text", "")).strip()
            else:
                s.accept_waveform(sr, samples)
                rec.decode_stream(s)
                text = (s.result.text or "").strip()
            # As ZipformerViEngineManager: a result that is only punctuation or symbols counts as silence.
            if not re.sub(r"[\W_]+", "", text):
                text = ""
    return {"text": (text or "").strip()}


@app.get("/api/tts_stream")
def tts_stream(text: str, lang: str = "vi", rate: float = 1.0):
    text = text.strip()[:MAX_TTS_CHARS]
    if not text:
        raise HTTPException(400, "empty text")
    tts = require("tts")
    nfd = prepare_text_for_piper(text)
    speed = min(max(rate, 0.5), 1.5)
    if 0 < len(nfd.split()) <= 3:  # short phrases a little slower, as speakPhonetic in the APK
        speed = max(0.75, speed * 0.84)
    with engines.locks["tts"]:
        audio = tts.generate(nfd, sid=0, speed=speed)
    pcm = (np.clip(np.asarray(audio.samples), -1, 1) * 32767).astype(np.int16)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(audio.sample_rate)
        w.writeframes(pcm.tobytes())
    return Response(buf.getvalue(), media_type="audio/wav", headers={"Cache-Control": "public, max-age=86400"})


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    messages = body.get("messages") or []
    if not messages or sum(len(str(m.get("content", ""))) for m in messages) > MAX_PROMPT_CHARS:
        raise HTTPException(400, "messages missing or too long")
    params = dict(
        messages=messages,
        max_tokens=min(int(body.get("max_tokens") or 64), MAX_NEW_TOKENS),
        temperature=float(body.get("temperature") or 0.0),
        repeat_penalty=float(body.get("repeat_penalty") or 1.1),
    )

    if body.get("stream"):
        # Same SSE format as llama-server, which the app's translateStream() parses.
        # Headers go out immediately; the generator waits for the model during a cold start.
        def events():
            llm = require("llm")
            with engines.locks["llm"]:
                for chunk in llm.create_chat_completion(stream=True, **params):
                    chunk["model"] = "loiban"  # don't leak server file paths
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(events(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})

    def run():
        llm = require("llm")  # may block during cold start, so keep it off the event loop
        with engines.locks["llm"]:
            return {**llm.create_chat_completion(**params), "model": "loiban"}

    from starlette.concurrency import run_in_threadpool

    return JSONResponse(await run_in_threadpool(run))


@app.middleware("http")
async def cache_headers(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    # The service worker and entry pages must always be revalidated or updates never reach users.
    if path in ("/", "/index.html", "/sw.js", "/manifest.json"):
        response.headers["Cache-Control"] = "no-cache"
    if path == "/manifest.json":
        response.headers["Content-Type"] = "application/manifest+json"
    return response


if WEB_DIR.exists():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
