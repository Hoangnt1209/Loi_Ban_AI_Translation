import urllib.request, json

url = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/raw/main/en/en_US/lessac/medium/config.json"
req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
with urllib.request.urlopen(req) as resp:
    cfg = json.loads(resp.read().decode())
    print("Lessac phoneme type:", cfg.get("phoneme_type"))
    print("Lessac num_symbols:", cfg.get("num_symbols"))
    print("Lessac num_speakers:", cfg.get("num_speakers"))
    chars = "".join([k for k in cfg.get("phoneme_id_map", {}).keys() if len(k) == 1])
    print("Lessac chars sample:", repr(chars[:60]))

