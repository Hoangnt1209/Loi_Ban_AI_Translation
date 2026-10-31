import urllib.request, json

url = "https://huggingface.co/api/datasets/rhasspy/piper-checkpoints/tree/main/vi/vi_VN"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
    with urllib.request.urlopen(req) as resp:
        tree = json.loads(resp.read().decode())
        print("vi/vi_VN tree:", [x["path"] for x in tree])
        for item in tree:
            if item["type"] == "directory":
                sub_url = f"https://huggingface.co/api/datasets/rhasspy/piper-checkpoints/tree/main/{item['path']}"
                req_sub = urllib.request.Request(sub_url, headers={"User-Agent": "curl/7.68.0"})
                with urllib.request.urlopen(req_sub) as resp_sub:
                    sub_tree = json.loads(resp_sub.read().decode())
                    print(f"Subtree {item['path']}:", [x["path"] for x in sub_tree])
except Exception as e:
    print("Error:", e)

