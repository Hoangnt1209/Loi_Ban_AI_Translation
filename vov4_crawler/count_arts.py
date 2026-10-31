import json
with open("/mnt/c/Users/Admin/Documents/learn/voice_recognition/vov4_crawler/data/segments/segments.jsonl") as f:
    arts = set(json.loads(line)["article"] for line in f if line.strip())
print("Articles processed in segments:", len(arts))

