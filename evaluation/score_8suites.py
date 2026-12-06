"""Unified 8-suite (748-case) scoreboard reporter for Lời Bản Hy-MT3 models."""
import json, sys
from pathlib import Path
from sacrebleu.metrics import CHRF

ch = CHRF(word_order=2)
DIR = Path("evaluation/daily_qa_round")

def score_tag(tag: str) -> dict:
    out = {"tag": tag}
    # 1. Raw324
    raw_p = DIR / f"{tag}_raw.json"
    if raw_p.exists():
        d = json.loads(raw_p.read_text(encoding="utf-8"))
        m = d["models"][tag]["subgroup_scores"]
        out["VOV4_m2v"] = round(m["VOV4Live15/mvn_to_vi"]["chrf"], 2)
        out["VOV4_v2m"] = round(m["VOV4Live15/vi_to_mvn"]["chrf"], 2)
        out["Val_m2v"] = round(m["validation/mvn_to_vi"]["chrf"], 2)
        out["Val_v2m"] = round(m["validation/vi_to_mvn"]["chrf"], 2)
        out["Daily_m2v"] = round(m["daily/mvn_to_vi"]["chrf"], 2)
        out["Daily_v2m"] = round(m["daily/vi_to_mvn"]["chrf"], 2)
        out["Svc_m2v"] = round(m["service/mvn_to_vi"]["chrf"], 2)
        out["Svc_v2m"] = round(m["service/vi_to_mvn"]["chrf"], 2)
    # 2. PoliceField24
    p24_p = DIR / f"{tag}_police24.json"
    if p24_p.exists():
        d = json.loads(p24_p.read_text(encoding="utf-8"))
        v2m = d.get("vi_to_mvn", [])
        out["P24"] = round(ch.corpus_score([x["back_vi"] for x in v2m], [[x["vi"] for x in v2m]]).score, 2)
    # 3. Field40
    f40_p = DIR / f"field40_{tag}.json"
    if f40_p.exists():
        d = json.loads(f40_p.read_text(encoding="utf-8"))
        cs = d.get("cases", [])
        out["F40"] = round(ch.corpus_score([x["back_vi"] for x in cs], [[x.get("vi") or x.get("src", "") for x in cs]]).score, 2)
        out["F40_dig"] = f"{sum(bool(x.get('digits_ok', True)) for x in cs)}/{len(cs)}"
    # 4. RedTeam80
    rt_p = DIR / f"redteam_stress_80_{tag}.json"
    if rt_p.exists():
        d = json.loads(rt_p.read_text(encoding="utf-8"))
        v2m = d.get("vi_to_mvn", [])
        out["RT80"] = round(ch.corpus_score([x["back_vi"] for x in v2m], [[x["vi"] for x in v2m]]).score, 2)
        out["RT80_dig"] = f"{sum(bool(x.get('digits_ok', True)) for x in v2m)}/{len(v2m)}"
    # 5. Hackathon50
    hk_p = DIR / f"hackathon_judge_50_{tag}.json"
    if hk_p.exists():
        d = json.loads(hk_p.read_text(encoding="utf-8"))
        v2m = d.get("vi_to_mvn", [])
        out["HK50"] = round(ch.corpus_score([x["back_vi"] for x in v2m], [[x["vi"] for x in v2m]]).score, 2)
        out["HK50_dig"] = d.get("digits_ok", f"{sum(bool(x.get('digits_ok', True)) for x in v2m)}/{len(v2m)}")
    # 6. Blind100
    bl_p = DIR / f"blind100_{tag}.json"
    if bl_p.exists():
        d = json.loads(bl_p.read_text(encoding="utf-8"))
        v2m = d.get("vi_to_mvn", [])
        out["BL100"] = round(ch.corpus_score([x["back_vi"] for x in v2m], [[x["vi"] for x in v2m]]).score, 2)
        s = d.get("summary", {})
        out["BL100_dig"] = s.get("digits_ok", "")
        out["BL100_rpa"] = s.get("rpa_cases", 0)
        out["BL100_cjk"] = s.get("cjk_cases", 0)
        out["BL100_en"] = s.get("en_leak_cases", 0)
        out["BL100_ant"] = s.get("antonym_collapse_cases", 0)
    # 7. MultiTurn100
    mt_p = DIR / f"multiturn100_{tag}.json"
    if mt_p.exists():
        d = json.loads(mt_p.read_text(encoding="utf-8"))
        cs = d.get("results") or d.get("cases") or []
        hyps = [x.get("pred") or x.get("hyp") or x.get("out") or "" for x in cs]
        refs = [x.get("ref") or x.get("gold") or "" for x in cs]
        out["MT100"] = round(ch.corpus_score(hyps, [refs]).score, 2)
    # Composite core average (VOV4_avg, Val_avg, P24, F40, RT80, HK50, BL100, MT100)
    parts = []
    if "VOV4_m2v" in out and "VOV4_v2m" in out:
        parts.append((out["VOV4_m2v"] + out["VOV4_v2m"]) / 2)
    if "Val_m2v" in out and "Val_v2m" in out:
        parts.append((out["Val_m2v"] + out["Val_v2m"]) / 2)
    for k in ("P24", "F40", "RT80", "HK50", "BL100", "MT100"):
        if k in out:
            parts.append(out[k])
    if parts:
        out["AVG8"] = round(sum(parts) / len(parts), 2)
    return out

if __name__ == "__main__":
    tags = sys.argv[1:] or ["v28_q5km"]
    hdr = f"{'TAG':24s} | {'VOV4 m/v':11s} | {'Val m/v':11s} | {'P24':5s} | {'F40':5s} | {'RT80':5s} | {'HK50':5s} | {'BL100':5s} | {'MT100':5s} | {'AVG8':5s} | DIGITS / SAFE"
    print(hdr)
    print("-" * len(hdr))
    for t in tags:
        r = score_tag(t)
        vov = f"{r.get('VOV4_m2v',0):5.2f}/{r.get('VOV4_v2m',0):5.2f}" if "VOV4_m2v" in r else "    - /   - "
        val = f"{r.get('Val_m2v',0):5.2f}/{r.get('Val_v2m',0):5.2f}" if "Val_m2v" in r else "    - /   - "
        safe = f"F40={r.get('F40_dig','-')} RT={r.get('RT80_dig','-')} HK={r.get('HK50_dig','-')} BL={r.get('BL100_dig','-')} rpa={r.get('BL100_rpa','-')} cjk={r.get('BL100_cjk','-')}"
        print(f"{t:24s} | {vov:11s} | {val:11s} | {r.get('P24',0):5.2f} | {r.get('F40',0):5.2f} | {r.get('RT80',0):5.2f} | {r.get('HK50',0):5.2f} | {r.get('BL100',0):5.2f} | {r.get('MT100',0):5.2f} | {r.get('AVG8',0):5.2f} | {safe}")
