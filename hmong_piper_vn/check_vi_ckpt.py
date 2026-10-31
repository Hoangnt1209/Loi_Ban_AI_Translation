import urllib.request, json

url = "https://huggingface.co/api/datasets/rhasspy/piper-checkpoints/tree/main"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req) as resp:
        tree = json.loads(resp.read().decode())
        langs = [x["path"] for x in tree]
        print("Root langs in piper-checkpoints:", langs)
        if "vi" in langs:
            url_vi = "https://huggingface.co/api/datasets/rhasspy/piper-checkpoints/tree/main/vi"
            req_vi = urllib.request.Request(url_vi, headers={"User-Agent": "curl/7.68.0"})
            with urllib.request.urlopen(req_vi) as resp_vi:
                tree_vi = json.loads(resp_vi.read().decode())
                print("Vi checkpoints:", [x["path"] for x in tree_vi])
except Exception as e:
    print("Error:", e)

