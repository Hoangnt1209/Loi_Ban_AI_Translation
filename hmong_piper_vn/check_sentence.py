# -*- coding: utf-8 -*-
import json
import sys
import unicodedata

sys.stdout.reconfigure(encoding='utf-8')

cfg = json.load(open(r"c:\Users\Admin\Documents\learn\voice_recognition\hmong_piper_vn\hmong_male_vn.onnx.json", encoding="utf-8"))
id_map = cfg["phoneme_id_map"]

text = "Pêz tênhv Lai Châu muôx ntâu têz chơưsênhz mênhx cxưx nhoz uô kê."
chars = list(unicodedata.normalize("NFC", text.lower()))
missing = [c for c in chars if c not in id_map]
present = [c for c in chars if c in id_map]

print(f"Text: {text}")
print(f"Total chars: {len(chars)}")
print(f"Missing chars: {missing}")
print(f"Present chars count: {len(present)}")

# Check each token / word:
for word in text.split():
    word_chars = list(unicodedata.normalize("NFC", word.lower()))
    w_missing = [c for c in word_chars if c not in id_map]
    print(f"Word '{word}': chars={word_chars}, missing={w_missing}")
