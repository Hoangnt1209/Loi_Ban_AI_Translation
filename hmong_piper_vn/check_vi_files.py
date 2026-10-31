import urllib.request, json

url = "https://huggingface.co/api/datasets/rhasspy/piper-checkpoints/tree/main/vi/vi_VN/vais1000/medium"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req) as resp:
        tree = json.loads(resp.read().decode())
        for x in tree:
            print(x["path"], x.get("size"))
except Exception as e:
    print("Error:", e)

