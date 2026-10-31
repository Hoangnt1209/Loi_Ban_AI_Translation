import urllib.request

url = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/en/en_US/lessac/medium/epoch=2164-step=1355540.ckpt"
req = urllib.request.Request(url, method="HEAD")
try:
    with urllib.request.urlopen(req) as resp:
        print(f"Status: {resp.status}, Size: {resp.headers.get('Content-Length')} bytes")
except Exception as e:
    print(f"Error: {e}")

