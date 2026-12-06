"""Independent Adversarial Auditor for V29 Final Dataset (must print VERDICT: PASS)."""
import json, re, sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hygiene_v25
import rpa_mvn_phonetic

V29_DIR = Path("qwen25_hmong_mvn_package/data_v29_final")
PROTECTED = Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json")
EOS = "<｜hy_place▁holder▁no▁2｜>"

def extract_pair(row):
    p = row["prompt"]
    src = p.split("\n", 1)[1].split("<｜hy_Assistant｜>")[0].strip()
    tgt = row["completion"].replace(EOS, "").strip()
    return src, tgt

def norm_key(s):
    return re.sub(r"\s+", " ", s.strip().lower())

def digits_multiset(s):
    s2 = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s)
    s2 = re.sub(r"\b(\d{1,3})\.(\d{3})\b", r"\1\2", s2)
    return Counter(re.findall(r"\d+", s2))

def main():
    lg = hygiene_v25.LeakGuard(str(PROTECTED))
    strong_rpa = set(hygiene_v25._STRONG_RPA)

    dev_keys = set()
    dev_n = 0
    with (V29_DIR / "dev_v29_final.jsonl").open(encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            dev_n += 1
            s, t = extract_pair(r)
            dev_keys.add(norm_key(s))
            dev_keys.add(norm_key(t))

    total = 0
    s9_n = 0
    leak_hits = 0
    dev_overlap = 0
    rpa_in_v2m = 0
    s9_digit_mismatch = 0
    s9_temp_deiv_trap = 0
    s9_salt_krier_trap = 0
    s9_no_bung_trap = 0
    s9_exact_mult = Counter()
    dir_cnt = Counter()

    with (V29_DIR / "train_v29_final.jsonl").open(encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            total += 1
            d = r["direction"]
            sh = r.get("src_shard", "")
            dir_cnt[d] += 1
            src, tgt = extract_pair(r)

            # Audit ALL s9 rows exhaustively (+ leak/dev on every row)
            if sh.startswith("s9_"):
                s9_n += 1
                s9_exact_mult[(d, src, tgt)] += 1
                if lg.check(src)[0] or lg.check(tgt)[0]:
                    leak_hits += 1
                if sh.startswith("s9_rpa_"):
                    assert d == "mvn_to_vi", f"RPA row in wrong direction: {d}"
                    if lg.check(rpa_mvn_phonetic.rpa_to_mvn_text(src))[0]:
                        leak_hits += 1
                if norm_key(src) in dev_keys or norm_key(tgt) in dev_keys:
                    dev_overlap += 1
                if d == "vi_to_mvn":
                    toks = set(w.strip(".,!?;:\"'()").lower() for w in tgt.split())
                    if hygiene_v25.banned_rpa_table_hit(tgt) or (toks & strong_rpa):
                        rpa_in_v2m += 1
                    if digits_multiset(src) != digits_multiset(tgt):
                        s9_digit_mismatch += 1
                    # Domain-specific trap guards!
                    if re.search(r"\b(\d+(?:,\d+)?|mấy|bao nhiêu)\s*độ\b", src, re.I) and "đeiv" in tgt.lower():
                        s9_temp_deiv_trap += 1
                    if "muối" in src.lower() and "kriêr" in tgt.lower():
                        s9_salt_krier_trap += 1
                    if re.search(r"\b(ăn no|no bụng|no quá)\b", src, re.I) and "tsâu" not in tgt.lower():
                        s9_no_bung_trap += 1

    max_s9_mult = max(s9_exact_mult.values()) if s9_exact_mult else 0
    v2m_pct = 100.0 * dir_cnt["vi_to_mvn"] / max(1, total)

    print("=== V29 FINAL INDEPENDENT ADVERSARIAL AUDIT ===")
    print(f"  total_train        : {total:,} (s9_added={s9_n:,}, dev={dev_n:,})")
    print(f"  vi_to_mvn_pct      : {v2m_pct:.2f}% (target 45-55%)")
    print(f"  s9_leak_hits       : {leak_hits}")
    print(f"  s9_dev_overlap     : {dev_overlap}")
    print(f"  s9_rpa_in_v2m      : {rpa_in_v2m}")
    print(f"  s9_digit_mismatch  : {s9_digit_mismatch}")
    print(f"  s9_temp_deiv_trap  : {s9_temp_deiv_trap} (độ -> đeiv)")
    print(f"  s9_salt_krier_trap : {s9_salt_krier_trap} (muối -> kriêr)")
    print(f"  s9_no_bung_trap    : {s9_no_bung_trap} (no bụng without tsâu)")
    print(f"  s9_max_exact_mult  : {max_s9_mult} (must be <= 3)")

    ok = (
        leak_hits == 0
        and dev_overlap == 0
        and rpa_in_v2m == 0
        and s9_digit_mismatch == 0
        and s9_temp_deiv_trap == 0
        and s9_salt_krier_trap == 0
        and s9_no_bung_trap == 0
        and max_s9_mult <= 3
        and 45.0 <= v2m_pct <= 55.0
    )
    print(f"VERDICT: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
