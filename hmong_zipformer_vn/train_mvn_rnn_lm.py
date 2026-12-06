#!/usr/bin/env python3
"""
Train a compact, 0-leak Hmong MVN Neural RNN-LM (icefall RnnLmModel, BPE-300, ~4.4 MB INT8 ONNX)
for streaming sherpa-onnx OnlineLMConfig shallow fusion on top of Zipformer V4/V6 (ZERO hotwords!).

Runs in WSL2 (/home/adaptive/venvs/zipformer_vn/bin/python) on RTX 5070 Ti (~5-8 min total).
"""
import csv
import gzip
import json
import math
import pathlib
import random
import re
import subprocess
import sys
import time
import unicodedata

import sentencepiece as spm
import torch
from torch.nn.utils.rnn import pad_sequence

sys.path.insert(0, "/home/adaptive/zipformer_hmong_vn_work/icefall")
from icefall.rnn_lm.model import RnnLmModel

ROOT = pathlib.Path("/mnt/c/Users/Admin/Documents/learn/voice_recognition")
BPE_MODEL = ROOT / "hmong_zipformer_vn/data/lang_bpe_300/bpe.model"
ASR_DATA = ROOT / "vov4_crawler/data"
LLM_DATA = ROOT / "qwen25_hmong_mvn_package/data_v21_platinum"
CUTS_TRAIN = pathlib.Path("/home/adaptive/zipformer_hmong_vn_work/fbank_v4/cuts_S.jsonl.gz")
CUTS_DEV = pathlib.Path("/home/adaptive/zipformer_hmong_vn_work/fbank_v4/cuts_DEV.jsonl.gz")
CUTS_TEST = pathlib.Path("/home/adaptive/zipformer_hmong_vn_work/fbank_v4/cuts_TEST.jsonl.gz")
EXP_DIR = pathlib.Path("/home/adaptive/zipformer_hmong_vn_work/exp_mvn_rnn_lm")
OUT_REL = ROOT / "hmong_zipformer_vn/rnn_lm_mvn_bpe300"

HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]
RPA_FORBIDDEN_RE = re.compile(
    r"\b(?:yooj|yim|ntxuav|hlawv|raws|plab|niam|txiv|ntxawm|phauj|nplaum|pheej|yig|hnyav|qub|khoom|qhov|rooj|tseg|lub|koj|kuv|peb|lawv|mus|tsis|xyoo|cem|txias)\b",
    re.I,
)
CJK_THAI_RE = re.compile(r"[\u4e00-\u9fff\u0e00-\u0eff]")


def hmong_int(n: int) -> str:
    if n < 0:
        return hmong_int(-n)
    if n < 10:
        return HMONG_DIGITS[n]
    if n < 20:
        return "câuv" if n == 10 else f"câuv {HMONG_DIGITS[n - 10]}"
    if n < 100:
        t, u = divmod(n, 10)
        return f"{HMONG_DIGITS[t]} câuv" if u == 0 else f"{HMONG_DIGITS[t]} câuv {HMONG_DIGITS[u]}"
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0:
            return f"{HMONG_DIGITS[h]} pua"
        if r < 10:
            return f"{HMONG_DIGITS[h]} pua xông {HMONG_DIGITS[r]}"
        return f"{HMONG_DIGITS[h]} pua {hmong_int(r)}"
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return f"{hmong_int(k)} cxênhz" if r == 0 else f"{hmong_int(k)} cxênhz {hmong_int(r)}"
    return " ".join(HMONG_DIGITS[int(ch)] for ch in str(n))


def norm_asr_text(s: str) -> str:
    s = unicodedata.normalize("NFC", (s or "").lower())
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b", r"\1\2\3", s)
    s = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    s = re.sub(r"\b(\d{1,6})\b", lambda m: hmong_int(int(m.group(1))), s)
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    s = re.sub(r"\d+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def collect_asr_test_blocklist() -> tuple[set[str], list[set[str]]]:
    exact = set()
    probes = []

    def add(txt: str):
        n = norm_asr_text(txt)
        if not n:
            return
        exact.add(n)
        ws = n.split()
        if len(ws) >= 6:
            probes.append(set(ws))

    # All JSON fixtures in all 9 unseen ASR suites
    for rel in (
        "asr_v3_pilot/v2_frozen_test_full.json",
        "asr_caobang_voices/episode_disjoint_fixture.json",
        "asr_caobang_reference/evaluation_fixture.json",
        "asr_v3_pilot/market_holdout_fixture.json",
        "asr_v3_daily/additional_holdout/additional_fixture.json",
    ):
        fp = ASR_DATA / rel
        if fp.exists():
            obj = json.loads(fp.read_text(encoding="utf-8"))
            rows = obj.get("rows", []) if isinstance(obj, dict) else obj
            for r in rows:
                add(r.get("text") or r.get("reference") or "")

    # Bao Son La holdout CSV
    bsl_csv = ASR_DATA / "asr_baosonla_review/review_queue.csv"
    if bsl_csv.exists():
        with bsl_csv.open("r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                add(row.get("reviewed_mvn") or row.get("publisher_text") or row.get("reference") or row.get("text") or "")

    # Field Cao Bang JSONs (real MongLinkRecorder field recordings)
    field_dir = pathlib.Path("/mnt/c/Users/Admin/AppData/Local/MongLinkRecorder/data/ban-thu")
    if field_dir.exists():
        for mp in field_dir.rglob("*.json"):
            try:
                m = json.loads(mp.read_text(encoding="utf-8"))
                add(m.get("text_hmong") or m.get("hmong") or m.get("prompt_hmong") or m.get("text") or "")
            except Exception:
                pass

    # DEV & TEST Lhotse cuts
    for cp in (CUTS_DEV, CUTS_TEST):
        if cp.exists():
            with gzip.open(cp, "rt", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    c = json.loads(line)
                    for sup in c.get("supervisions", []):
                        add(sup.get("text", ""))

    return exact, probes


def is_leaked(norm_s: str, exact: set[str], probes: list[set[str]]) -> bool:
    if norm_s in exact:
        return True
    ws = norm_s.split()
    if len(ws) >= 6:
        s_set = set(ws)
        for p in probes:
            if abs(len(s_set) - len(p)) > max(len(s_set), len(p)) * 0.25:
                continue
            inter = len(s_set & p)
            if inter / max(1, len(s_set | p)) >= 0.80:
                return True
    return False


def collect_corpus(exact_block: set[str], probes: list[set[str]]) -> tuple[list[str], list[str]]:
    seen = set()
    train_texts = []
    stats = {"asr_train": 0, "stage1": 0, "untapped": 0, "v21_v22": 0, "drop_leak": 0, "drop_rpa": 0}

    def add_line(raw: str, tag: str, weight: int = 1):
        if CJK_THAI_RE.search(raw or ""):
            return
        n = norm_asr_text(raw)
        ws = n.split()
        if len(ws) < 2 or len(ws) > 60:
            return
        if RPA_FORBIDDEN_RE.search(n):
            stats["drop_rpa"] += 1
            return
        if is_leaked(n, exact_block, probes):
            stats["drop_leak"] += 1
            return
        if n in seen:
            return
        seen.add(n)
        for _ in range(weight):
            train_texts.append(n)
        stats[tag] += 1

    # 1. Authentic spoken ASR V4 train transcripts (weight=2 to anchor spoken register!)
    if CUTS_TRAIN.exists():
        with gzip.open(CUTS_TRAIN, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                c = json.loads(line)
                for sup in c.get("supervisions", []):
                    add_line(sup.get("text", ""), "asr_train", weight=2)

    # 2. Purified Stage-1 MVN
    s1 = LLM_DATA / "legacy_purified/stage1_clean_base.jsonl"
    if s1.exists():
        for line in s1.open("r", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                add_line(r.get("mvn", ""), "stage1", weight=1)

    # 3. 101k Untapped Authentic VOV4/BSL MVN (excluding _vi_!)
    unt = LLM_DATA / "untapped_authentic_mvn.jsonl"
    if unt.exists():
        for line in unt.open("r", encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            if "_vi_" in str(r.get("source", "")).lower():
                continue
            add_line(r.get("mvn") or r.get("text") or "", "untapped", weight=1)

    # 4. V21 + V22 conversational/police/short/contrastive MVN (weight=2 for conversational turns!)
    for sub in ("new_v21_shards", "new_v22_shards"):
        d = LLM_DATA / sub
        if d.exists():
            for sp in sorted(d.glob("*.jsonl")):
                for line in sp.open("r", encoding="utf-8"):
                    if line.strip():
                        r = json.loads(line)
                        add_line(r.get("mvn", ""), "v21_v22", weight=2)

    # Dev set: authentic spoken cuts_DEV (separate from test suites, never in train!)
    dev_texts = []
    if CUTS_DEV.exists():
        with gzip.open(CUTS_DEV, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                c = json.loads(line)
                for sup in c.get("supervisions", []):
                    n = norm_asr_text(sup.get("text", ""))
                    if len(n.split()) >= 2:
                        dev_texts.append(n)

    print(f"[LM Corpus] train_rows={len(train_texts):,} (unique={len(seen):,}) | dev={len(dev_texts):,} | stats={stats}", flush=True)
    return train_texts, dev_texts


def make_batches(encoded: list[list[int]], batch_size: int, seed: int):
    rng = random.Random(seed)
    idx = list(range(len(encoded)))
    rng.shuffle(idx)
    mega = batch_size * 32
    batches = []
    for i in range(0, len(idx), mega):
        chunk = sorted(idx[i:i + mega], key=lambda k: len(encoded[k]))
        for j in range(0, len(chunk), batch_size):
            batches.append([encoded[k] for k in chunk[j:j + batch_size]])
    rng.shuffle(batches)
    return batches


def collate(batch_seqs: list[list[int]], device):
    xs, ys, lens = [], [], []
    for seq in batch_seqs:
        # SOS=1, EOS=1, PAD=0 matching lang_bpe_300/tokens.txt
        xs.append(torch.tensor([1] + seq, dtype=torch.long))
        ys.append(torch.tensor(seq + [1], dtype=torch.long))
        lens.append(len(seq) + 1)
    x = pad_sequence(xs, batch_first=True, padding_value=0).to(device, non_blocking=True)
    y = pad_sequence(ys, batch_first=True, padding_value=0).to(device, non_blocking=True)
    lengths = torch.tensor(lens, dtype=torch.long, device=device)
    return x, y, lengths


def main():
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    OUT_REL.mkdir(parents=True, exist_ok=True)

    sp = spm.SentencePieceProcessor()
    sp.load(str(BPE_MODEL))
    vocab_size = sp.get_piece_size()
    assert vocab_size == 300, f"Unexpected vocab size {vocab_size}"

    exact_block, probes = collect_asr_test_blocklist()
    print(f"[Leak Guard] Loaded {len(exact_block):,} exact ASR test strings ({len(probes):,} Jaccard probes)", flush=True)
    train_texts, dev_texts = collect_corpus(exact_block, probes)

    # Hard post-check: 0 overlap between train and blocklist
    assert len(exact_block) >= 2000, f"Blocklist suspiciously small ({len(exact_block)}) — check ASR_DATA path!"
    assert all(t not in exact_block for t in train_texts), "FATAL: exact test leak in RNN-LM train!"

    train_enc = [ids for ids in (sp.encode(t) for t in train_texts) if 1 <= len(ids) <= 128]
    dev_enc = [ids for ids in (sp.encode(t) for t in dev_texts) if 1 <= len(ids) <= 128]
    print(f"[Tokenized] train={len(train_enc):,} seqs ({sum(len(s) for s in train_enc):,} BPE tokens) | dev={len(dev_enc):,} seqs", flush=True)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    emb_dim, hid_dim, num_layers = 512, 512, 2
    model = RnnLmModel(
        vocab_size=vocab_size,
        embedding_dim=emb_dim,
        hidden_dim=hid_dim,
        num_layers=num_layers,
        tie_weights=True,
    ).to(device)
    print(f"[Model] RnnLmModel(vocab={vocab_size}, emb={emb_dim}, hid={hid_dim}, layers={num_layers}) params={sum(p.numel() for p in model.parameters()):,}", flush=True)

    epochs = 18
    batch_size = 256
    opt = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=1e-4)
    total_steps = epochs * math.ceil(len(train_enc) / batch_size)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=total_steps, eta_min=5e-5)

    best_dev = []
    t_start = time.time()
    for ep in range(1, epochs + 1):
        model.train()
        batches = make_batches(train_enc, batch_size, seed=202600 + ep)
        tr_loss_sum = 0.0
        tr_tok_sum = 0
        for b in batches:
            x, y, lengths = collate(b, device)
            opt.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", dtype=torch.bfloat16):
                nll = model(x, y, lengths)
                loss = nll.sum() / lengths.sum()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
            sched.step()
            tr_loss_sum += float(nll.sum().item())
            tr_tok_sum += int(lengths.sum().item())

        model.eval()
        dev_loss_sum = 0.0
        dev_tok_sum = 0
        with torch.no_grad():
            for i in range(0, len(dev_enc), 256):
                x, y, lengths = collate(dev_enc[i:i + 256], device)
                with torch.amp.autocast("cuda", dtype=torch.bfloat16):
                    nll = model(x, y, lengths)
                dev_loss_sum += float(nll.sum().item())
                dev_tok_sum += int(lengths.sum().item())

        tr_nll = tr_loss_sum / max(1, tr_tok_sum)
        dev_nll = dev_loss_sum / max(1, dev_tok_sum)
        print(
            f"Epoch {ep:2d}/{epochs} | train_nll={tr_nll:.4f} (ppl={math.exp(tr_nll):.2f}) | "
            f"dev_nll={dev_nll:.4f} (ppl={math.exp(dev_nll):.2f}) | lr={sched.get_last_lr()[0]:.2e} | elapsed={time.time()-t_start:.0f}s",
            flush=True,
        )
        torch.save({"model": model.state_dict(), "epoch": ep, "dev_nll": dev_nll}, EXP_DIR / f"epoch-{ep}.pt")
        best_dev.append((dev_nll, ep))

    best_dev.sort()
    top3 = [ep for _, ep in best_dev[:3]]
    print(f"[✓] Top-3 epochs by dev_nll: {[(round(n, 4), e) for n, e in best_dev[:5]]}", flush=True)

    # Save averaged top-3 checkpoint as epoch-99.pt for icefall export-onnx.py
    avg_sd = {}
    for ep in top3:
        sd = torch.load(EXP_DIR / f"epoch-{ep}.pt", map_location="cpu", weights_only=False)["model"]
        for k, v in sd.items():
            avg_sd[k] = avg_sd.get(k, 0) + v.float() / len(top3)
    torch.save({"model": avg_sd}, EXP_DIR / "epoch-99.pt")

    # Export official streaming sherpa-onnx ONNX (FP32 + INT8)
    print("[*] Exporting streaming RNN-LM ONNX via icefall/rnn_lm/export-onnx.py...", flush=True)
    subprocess.run(
        [
            sys.executable,
            "/home/adaptive/zipformer_hmong_vn_work/icefall/icefall/rnn_lm/export-onnx.py",
            "--exp-dir", str(EXP_DIR),
            "--epoch", "99",
            "--avg", "1",
            "--vocab-size", str(vocab_size),
            "--embedding-dim", str(emb_dim),
            "--hidden-dim", str(hid_dim),
            "--num-layers", str(num_layers),
            "--tie-weights", "1",
        ],
        check=True,
    )

    for fn, dst in [
        ("with-state-epoch-99-avg-1.onnx", "mvn_rnn_lm.onnx"),
        ("with-state-epoch-99-avg-1.int8.onnx", "mvn_rnn_lm.int8.onnx"),
    ]:
        src = EXP_DIR / fn
        if src.exists():
            (OUT_REL / dst).write_bytes(src.read_bytes())
            print(f"[✓] Copied {dst} ({src.stat().st_size / 1e6:.2f} MB) -> {OUT_REL / dst}", flush=True)


if __name__ == "__main__":
    main()
