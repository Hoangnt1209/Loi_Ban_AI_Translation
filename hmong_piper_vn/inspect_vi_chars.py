import urllib.request, json

url = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/raw/main/vi/vi_VN/vais1000/medium/config.json"
req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
with urllib.request.urlopen(req) as resp:
    cfg = json.loads(resp.read().decode())
    chars = "".join([k for k in cfg.get("phoneme_id_map", {}).keys() if len(k) == 1])
    print("Characters supported in vi_VN/vais1000:")
    print(repr(chars))

