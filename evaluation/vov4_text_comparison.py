"""Export paired development outputs for the VOV4 data ablations."""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE / "vov4_text_expansion"

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def export():
    arms = ("start", "replay", "mono", "aligned", "sol", "clauses")
    reports = {arm: read(FOLDER / f"{arm}.json") for arm in arms}
    tables = {arm: {(r["group"], r["id"]): r for r in report["cases"]} for arm, report in reports.items()}
    current = {(lang, r["id"]): r for lang, rows in read(HERE / "piper_scenes.json")["rows"].items() for r in rows}
    rows = []
    for key, item in tables["start"].items():
        src = item["direction"].split("_")[0]
        r = {field: item[field] for field in ("group","id","input","reference")}
        scene = current.get((src,item["id"]),{}) if item["group"].startswith("conversation/") else {}
        r.update(scene=scene.get("scene",""), sailor2_q8=scene.get("from_transcript",""))
        for arm in arms:
            result = tables[arm][key]
            assert (result["input"],result["reference"]) == (item["input"],item["reference"])
            r[arm] = result[arm]
        rows.append(r)
    assert len(rows) == 204 and all(len(t) == len(rows) for t in tables.values())
    with (FOLDER/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print({arm: {k:round(v["chrf"],2) for k,v in r["scores"].items()} for arm,r in reports.items()})

if __name__ == "__main__":
    export()
