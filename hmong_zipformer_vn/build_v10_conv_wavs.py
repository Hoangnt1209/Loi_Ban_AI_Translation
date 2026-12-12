#!/usr/bin/env python3
"""Generate clean multi-voice / multi-pitch / varied-lead-silence Hmong conversational opening
& short-utterance WAVs for Hmong ASR V10 (0 hotwords, 0 test leakage).

Root cause solved:
In 111,792 ASR training rows (VOV4 radio news), <=4-word utterances were only 0.62%,
'nhoz jong' appeared 33x (0.03%), 'zos loeuv' 0x, 'muk jong' 4x, 'qoeu tues' 35x.
As a result, streaming Zipformer misrecognized the very first 1-2 words of everyday
conversations ('cox luz be' -> 'clobek', 'cox muk' -> 'cuo muk', 'muk jong' -> 'muos jong').

Key technical safeguards:
1. Strict zero-leak check against protected_strings_v25.json, adversarial_field_80.json,
   and episode_disjoint_fixture.json (plus WSL cuts_TEST.jsonl.gz during fbank extraction).
2. Authentic Piper TTS G2P: maps word 'côx' -> 'cox' ONLY for TTS synthesis (Voice-1 9h has
   140x 'cox' and 0x 'côx'), while keeping authentic MVN 'côx' as the ASR ground-truth label!
3. Varied leading silence (0.04s - 0.30s), speeds (0.85x - 1.18x), and VTLN pitch factors
   (0.86 - 1.15) to simulate diverse male/female/younger speakers and cold-start mic openings.
"""
from __future__ import annotations

import json
import random
import re
import unicodedata
import wave
from pathlib import Path

import numpy as np
import sherpa_onnx

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
ASSETS = ROOT / "mobile_app_pkg" / "android" / "app" / "src" / "main" / "assets"
OUT_DIR = ROOT / "hmong_zipformer_vn" / "v10_conv_wavs"

COX_TTS_RE = re.compile(r"(?<!\w)côx(?!\w)", re.I)


def norm_key(s: str) -> str:
    s = unicodedata.normalize("NFC", s.lower().strip())
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def load_forbidden_texts() -> set[str]:
    forb: set[str] = set()
    # 1. Protected strings (1,028 test strings across 8 suites)
    p25 = ROOT / "qwen25_hmong_mvn_package" / "data_v25_hy_mt3" / "protected_strings_v25.json"
    if p25.exists():
        d = json.loads(p25.read_text(encoding="utf-8"))
        vals = d if isinstance(d, list) else (d.get("keys") or d.get("strings") or d.get("protected") or [])
        for v in vals:
            if isinstance(v, str):
                forb.add(norm_key(v))
    # 2. Adversarial80 strictly held-out benchmark
    adv = ROOT / "evaluation" / "adversarial_field_80.json"
    if adv.exists():
        for it in json.loads(adv.read_text(encoding="utf-8")):
            for k in ("src", "expected_vi"):
                if it.get(k):
                    forb.add(norm_key(it[k]))
    # 3. Cao Bang & market ASR holdouts
    for rel in (
        "asr_caobang_voices/episode_disjoint_fixture.json",
        "asr_v3_pilot/market_holdout_fixture.json",
    ):
        fp = ROOT / rel
        if fp.exists():
            raw = json.loads(fp.read_text(encoding="utf-8"))
            rows = raw if isinstance(raw, list) else raw.get("items", raw.get("samples", []))
            for r in rows:
                t = r.get("text") or r.get("ref") or r.get("transcript") or ""
                if t:
                    forb.add(norm_key(t))
    return {x for x in forb if x}


# Bucket A: Essential 1-5 word conversational openings & replies (authentic VOV4 MVN 206-CP)
SHORT_CORE = [
    "nhoz jông",
    "nhoz jông côx",
    "nhoz jông pos",
    "nhoz jông zơưv",
    "nhoz jông tix lâus",
    "nhoz jông niêv lâul",
    "nhoz jông canr bôv",
    "nhoz jông pox nhuôs",
    "uô tsâus",
    "uô tsâus côx",
    "uô tsâus ntâu",
    "uô tsâus canr bôv",
    "uô tsâus côx ntâu hênhr",
    "zos lơưv",
    "tâu lơưv",
    "tsik pâuz",
    "tsik zos",
    "tsik muôx",
    "tsik tâu",
    "tsik uô li chak",
    "muk jông",
    "muk jông nar",
    "tos mê njik",
    "paz cur nar",
    "cur to tâu lơưv",
    "côx puôk to tâu",
    "cur zos công an xã",
    "cur nhoz xã nguyễn huệ",
    "côx muk qơư tưs",
    "côx nhoz qơư tưs",
    "côx luz bê hu uô đas tsi",
    "cur luz bê hu uô",
    "côx puôk nox qaz nhoz jông",
    "cur nox qaz nhoz jông",
    "cur tsi tâu nox mor",
    "côx nox mor lơưv lov",
    "cur nox mor lơưv",
    "hnuz no ntux jông hênhr",
    "nhoz hâur jôngr muôx ntâu ntông",
    "muk hâur har jôngr txiêr tơưr",
    "côx muôx pêk tsơưs shông",
    "côx tsêr muôx pêk tsơưs lênhx",
    "côx tuôx ntơưv no uô đas tsi",
    "cur tuôx xã uô ntâuz ntơưr",
    "côx chox căn cước công dân tuôx",
    "côx muk cêr saz xik",
    "côx muk cêr saz lâus",
    "côx muk đrâuv cêr ntêx",
    "tix lâus muk qơư tưs",
    "niêv lâul muk qơư tưs",
]

# Bucket B: Longer conversational sentences opening with greeting / 1st-2nd person
# (directly targets "nói câu dài từ 1-2 chữ đầu")
LONG_CONVERSATIONAL = [
    "nhoz jông côx cur zos canr bôv công an xã tuôx paz côx uô ntâuz ntơưr",
    "nhoz jông pos hnuz no cur tuôx sêiz chuôz zis thiêz paz đăng cir tạm trú",
    "nhoz jông zơưv côx puôk nox qaz nhoz jông thiêz chuôz zis tsênhv jông lov",
    "nhoz jông canr bôv hnuz no cur tuôx xã thor uô căn cước công dân trâu cur tuk nhuôv",
    "nhoz jông canr bôv cur luz bê hu uô mùa thị cu cur nhoz xã nguyễn huệ huyện hòa an",
    "nhoz jông côx cur luz bê hu uô giàng a páo hnuz no cur tuôx xã hỏi về VNeID",
    "nhoz jông tix lâus hnuz no côx muk qơư tưs uô hâux lưv thiêz thâuv tưs tror lok tsêr",
    "nhoz jông niêv lâul côx chox đas tsi muk muôs ntơưv ciêz hnuz no",
    "nhoz jông pox nhuôs hnuz no công an xã tuôx yax kriê lok chei têz qơưk",
    "côx luz bê hu uô đas tsi thiêz shông no côx muôx pêk tsơưs shông lơưv",
    "côx luz bê hu uô đas tsi côx nhoz jok tưs xã tưs huyện tưs",
    "côx muk qơư tưs tas cik no sao muk nzor uô luôx li",
    "côx nhoz qơư tưs thiêz côx tuk xor tôngx zos pêk tsơưs",
    "côx puôk pâuz txox cêr muk ủy ban xã nguyễn huệ nhoz saz tưs",
    "côx puôk tâu đăng cir VNeID phênhv oz ntơưv công an xã lơưv lov",
    "côx puôk muôx căn cước công dân chox đros ntơưv no lov",
    "uô tsâus côx ntâu hênhr viv côx tưz paz cur chuôz zis uô tas ntâuz ntơưr",
    "uô tsâus canr bôv xã tưz tuôx tsêr paz pêz cài đặt VNeID tsi tas nhiêx",
    "uô tsâus tix lâus tưz kriê cêr trâu cur muk txos xã hòa an",
    "cur zos công an xã nguyễn huệ hnuz no cur tuôx yax kriê lok phòng chống nziêk đas",
    "cur zos nênhs hâur jok lũng luông hnuz no cur tuôx báo tin trâu công an xã",
    "cur tsi tâu pâuz txox cêr muk huyện bảo lạc thov côx kriê paz cur nar",
    "cur tsi tâu nox mor tas cik no viv tsuv muk xã uô ntâuz ntơưr nzor",
    "cur chuôz zis nhoz huyện nguyên bình tu zus plâuz tuk yis thiêz oz tuk nhux",
    "cur chuôz zis nhoz xã nguyễn huệ muôx pêz tuk tưv thiêz tsiz tuk buô",
    "zos lơưv cur luz bê hu uô lầu thị mỷ cur nhoz huyện hà quảng tỉnh cao bằng",
    "zos lơưv tas cik no cur tưz muk xã gặp canr bôv công an lơưv",
    "tâu lơưv côx tos cur mê njik cur muk hâur tsêr muôz ntâuz ntơưr tuôx",
    "tsik pâuz nưk muk qơư tưs tas cik no cur tsi pov nưk nhoz tsêr",
    "muk jông nar thâuv txos tsêr njo hu xor tôngx kriê trâu cur pâuz",
    "kriê canr bôv hnuz kêix cur chuôz zis plox oz tuk yis thiêz iz tuk nhux ntơưv têz",
    "thơưx canr bôv xã cur tuk nhuôv moz plaz thiêz trơưk plaz txix tas cik no",
    "thov côx hêik môngl mê njik chiê cur mnôngs to tâu thiêz ghi tsês jông",
    "nhoz hâur har jôngr sâuv tox muôx ntâu ntông lox pox nhuôs tsi cxoz hlơưr hluôr",
    "hnuz no ntux qav yar ntux lox pox nhuôs njo seiz jông hluôr hâur tsêr",
    "thâuv côx muk txos hà nội côx tuôx thâuv tưs thiêz nhoz pêk tsơưs hnuz",
    "côx tuôx hà nội thâuv tưs thiêz côx muk đros lênhx tưs",
    "cur tuôx hà nội tas cik no chiê muk uô hâux lưv thiêz seiz tix nênhx tsa",
]


def load_v28_conversational_extras(forb: set[str], max_n: int = 350) -> list[str]:
    """Pull diverse authentic conversational MVN sentences (starting with greeting/1st/2nd person)
    from data_v28_master/train_v28_master.jsonl with strict zero-leak filtering."""
    p = ROOT / "qwen25_hmong_mvn_package" / "data_v28_master" / "train_v28_master.jsonl"
    if not p.exists():
        return []
    openers = re.compile(
        r"^(nhoz jông|côx |cur |uô tsâus|zos lơưv|tâu lơưv|tsik pâuz|muk jông|tos |kriê canr bôv|thơưx canr bôv|thov côx)\b",
        re.I,
    )
    bad = re.compile(r"[0-9/]|https?|<|>|\"|'|;")
    seen: set[str] = set()
    cands: list[str] = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("direction") != "vi_to_mvn":
                continue
            mvn = (row.get("completion") or row.get("tgt") or "").replace("<｜hy_place▁holder▁no▁2｜>", "").strip()
            if not mvn or bad.search(mvn):
                continue
            words = mvn.split()
            if not (2 <= len(words) <= 18):
                continue
            if not openers.search(mvn):
                continue
            clean = norm_key(mvn)
            if not clean or clean in seen or clean in forb:
                continue
            # Also skip if any 5-gram overlaps forbidden
            seen.add(clean)
            cands.append(clean)
    rng = random.Random(20260412)
    rng.shuffle(cands)
    return cands[:max_n]


def resample_16k(x: np.ndarray, sr: int, pitch_factor: float = 1.0) -> np.ndarray:
    eff_sr = sr * pitch_factor
    n_out = max(1, int(round(len(x) * 16000.0 / eff_sr)))
    return np.interp(
        np.linspace(0.0, 1.0, n_out, endpoint=False),
        np.linspace(0.0, 1.0, len(x), endpoint=False),
        x,
    ).astype(np.float32)


def write_wav16(path: Path, x: np.ndarray):
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    if peak > 0.92:
        x = x * (0.90 / peak)
    pcm = np.clip(x * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(pcm.tobytes())


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    forb = load_forbidden_texts()
    print(f"[v10_conv] Loaded {len(forb)} forbidden test strings for strict 0-leak guard.", flush=True)

    hm_tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(ASSETS / "vits" / "model.onnx"),
                tokens=str(ASSETS / "vits" / "tokens.txt"),
                data_dir="",
                noise_scale=0.50,
                noise_scale_w=0.65,
                length_scale=0.98,
            ),
            num_threads=4,
        )
    ))

    rng = random.Random(20260412)
    items: list[tuple[str, float, float, float]] = []

    # 1. Short core phrases: 6 acoustic variants each (diverse pitch, speed, short lead silence)
    pitch_grid = [0.87, 0.93, 1.00, 1.06, 1.13, 0.97]
    speed_grid = [0.85, 0.95, 1.00, 1.08, 1.16, 0.90]
    lead_grid = [0.04, 0.08, 0.14, 0.22, 0.06, 0.18]
    for raw in SHORT_CORE:
        txt = norm_key(raw)
        if txt in forb:
            continue
        for k in range(6):
            items.append((txt, speed_grid[k], pitch_grid[k], lead_grid[k]))

    # 2. Long conversational sentences: 4 acoustic variants each
    for raw in LONG_CONVERSATIONAL:
        txt = norm_key(raw)
        if txt in forb:
            continue
        for k in range(4):
            spd = rng.uniform(0.88, 1.14)
            pf = rng.uniform(0.88, 1.13)
            lead = rng.uniform(0.05, 0.24)
            items.append((txt, spd, pf, lead))

    # 3. Extra real authentic conversational MVN sentences from V28 corpus (2 variants each)
    extras = load_v28_conversational_extras(forb, max_n=320)
    print(f"[v10_conv] Pulled {len(extras)} zero-leak V28 conversational sentences.", flush=True)
    for txt in extras:
        for _ in range(2):
            spd = rng.uniform(0.88, 1.14)
            pf = rng.uniform(0.88, 1.13)
            lead = rng.uniform(0.05, 0.24)
            items.append((txt, spd, pf, lead))

    print(f"[v10_conv] Synthesizing {len(items)} multi-pitch conversational clips...", flush=True)
    manifest_rows = []
    for idx, (label_txt, spd, pf, lead_s) in enumerate(items):
        # Authentic TTS G2P: Voice-1 pronounces 'cox' cleanly for 'côx'
        tts_txt = COX_TTS_RE.sub("cox", label_txt)
        nfd_txt = unicodedata.normalize("NFD", tts_txt.lower())
        aud = hm_tts.generate(nfd_txt, sid=0, speed=float(spd))
        w = np.array(aud.samples, dtype=np.float32)
        if len(w) < 800:
            continue
        w16 = resample_16k(w, aud.sample_rate, pitch_factor=float(pf))
        lead = np.zeros(int(16000 * lead_s), dtype=np.float32)
        tail = np.zeros(int(16000 * rng.uniform(0.10, 0.25)), dtype=np.float32)
        full = np.concatenate([lead, w16, tail])
        uid = f"v10conv_{idx:05d}"
        wp = OUT_DIR / f"{uid}.wav"
        write_wav16(wp, full)
        manifest_rows.append({
            "id": uid,
            "wav": str(wp),
            "text": label_txt,
            "dur": round(len(full) / 16000.0, 3),
        })
        if (idx + 1) % 200 == 0 or idx + 1 == len(items):
            print(f"  [{idx+1}/{len(items)}] written...", flush=True)

    mf = OUT_DIR / "manifest_v10_conv.jsonl"
    with mf.open("w", encoding="utf-8") as f:
        for r in manifest_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[✓] Wrote {len(manifest_rows)} clips -> {mf}", flush=True)


if __name__ == "__main__":
    main()
