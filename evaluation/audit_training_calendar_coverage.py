"""Count date surfaces on unique train pairs without assuming translations for spelled numbers."""
import json
import re
from collections import Counter
from pathlib import Path
from audit_train_conflicts import HERE,PACKAGE,oriented,normalized


DATE=re.compile(r"(?<![\d/])([0-3]?\d)/([01]?\d)(?:/(\d{4}))?(?![\d/])")


def dates(text):
    return [(int(d),int(m),int(y) if y else None) for d,m,y in DATE.findall(text) if 1<=int(d)<=31 and 1<=int(m)<=12]


def main():
    sources=[PACKAGE/f"data_v{rev}/train_v{rev}.jsonl" for rev in ("3_3","3_7","3_8")]
    sources.append(PACKAGE/"data_corpus_30k_service/train.jsonl")
    report={}
    for path in sources:
        stats=Counter()
        pairs=set()
        for line in path.read_bytes().splitlines():
            for direction,a,b in oriented(json.loads(line)):
                # Archive builder appends hints after the user utterance in both directions.
                a=a.split("\nThuật ngữ tham khảo: ",1)[0]
                vi,mvn=(a,b) if direction=="vi_to_mvn" else (b,a)
                key=normalized(vi),normalized(mvn)
                if key in pairs:continue
                pairs.add(key)
                va,ma=dates(vi),dates(mvn)
                if va or ma:
                    kind="both_equal" if va==ma else "both_differ" if va and ma else "one_side_only"
                    stats[kind]+=1
                written=re.findall(r"\bngày\s+\d+\s+tháng\s+\d+\b",vi,re.I)
                if written:
                    stats["vi_ngay_digit_thang_digit"]+=1
                    if any(normalized(span) in normalized(mvn) for span in written):
                        stats["vietnamese_date_phrase_repeated_in_mvn"]+=1
                if re.search(r"\bngày\b",vi,re.I) and re.search(r"\btháng\b",vi,re.I):
                    stats["vi_contains_day_and_month_words"]+=1
                if any(c.isdecimal() for c in vi+mvn):
                    stats["one_or_more_digits"]+=1
        report[str(path.relative_to(HERE.parent))]=dict(unique_pairs=len(pairs),counts=stats)
    result=dict(scope="Train files only, deduplicated independently by bilingual text within each version, not pooled across versions. Slash patterns can include fractions; word presence is not proof of a date. Written-out dates are not normalized.",files=report)
    (HERE/"sailor2_train_calendar_coverage.json").write_text(json.dumps(result,indent=2),encoding="utf8")
    print(report)


if __name__=="__main__":
    main()
