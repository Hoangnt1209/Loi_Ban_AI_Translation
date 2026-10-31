import urllib.request, json

url = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/raw/main/vi/vi_VN/vais1000/medium/config.json"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req) as resp:
        cfg = json.loads(resp.read().decode())
        print("Phoneme type:", cfg.get("phoneme_type"))
        print("Num symbols:", cfg.get("num_symbols"))
        print("Num speakers:", cfg.get("num_speakers"))
        print("Phoneme map len:", len(cfg.get("phoneme_id_map", {})))
        print("Sample phoneme map:", list(cfg.get("phoneme_id_map", {}).items())[:20])
except Exception as e:
    print("Error:", e)

