import torch
from piper_phonemize import get_espeak_map

ckpt = torch.load("/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_piper_vn/base_multispeaker_medium.ckpt", map_location="cpu", weights_only=False)
print("hyper_parameters:", ckpt.get("hyper_parameters"))
for k, v in ckpt["state_dict"].items():
    if "emb" in k:
        print(" ", k, v.shape)
es = get_espeak_map()
print("espeak_map len:", len(es), "sample:", list(es.items())[:15])

