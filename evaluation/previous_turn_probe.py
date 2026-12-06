"""Compare prior source utterance versus an empty context under a fixed prompt."""
import json
import tempfile
from pathlib import Path

from sacrebleu.metrics import CHRF

from run_daily_qa_q8 import D, PACKAGE, evaluate, sha
from screen_tuyenquang_dialogues import cases


def main():
    model = PACKAGE / "models/gguf/hmong-sailor2-1b-attention-merge-q8_0.gguf"
    archive = json.loads((D / "tuyenquang_blend_scale1000_q8_160_slots1.json").read_bytes())
    digest = sha(model)
    assert archive["models"]["current"]["sha256"] == digest and archive["slots"] == 1
    plain = {(r["direction"], r["id"]): r["current"] for r in archive["cases"]}
    turns = {(r["direction"], r["id"]): r for r in cases()}
    manifest = json.loads((D / "tuyenquang_dialogue_inventory.json").read_bytes())
    positions = {f"{r['dialogue']}-{r['vi_paragraph']}": r["mvn_paragraph"] for r in manifest["rows"]}
    panel = []
    for (direction, key), row in turns.items():
        lesson, number = map(int, key.split("-"))
        prior = f"{lesson}-{number - 1}"
        if (direction, prior) in turns and positions[key] == positions[prior] + 1:
            panel.append(dict(**row, prior=prior, plain=plain[direction, key]))
    with tempfile.TemporaryDirectory() as work:
        for arm in ("empty", "context"):
            batch = []
            for r in panel:
                previous = turns[r["direction"], r["prior"]]["input"] if arm == "context" else ""
                text = f"Lượt trước (ngữ cảnh): {previous}\nChỉ dịch lượt hiện tại: {r['input']}"
                batch.append(dict(input=text, direction=r["direction"]))
            evaluate(model, batch, arm, Path(work), max_tokens=160, slots=1)
            for r, result in zip(panel, batch, strict=True):
                r[arm] = result[arm]
    scores = {}
    for direction in ("mvn_to_vi", "vi_to_mvn"):
        rows = [r for r in panel if r["direction"] == direction]
        scores[direction] = {k: CHRF().corpus_score([r[k] for r in rows], [[r["reference"] for r in rows]]).score
                             for k in ("plain", "empty", "context")}
    report = dict(sha256=digest, scores=scores, rows=[{k:v for k,v in r.items() if k not in ("input","reference")}
                                                      for r in panel])
    (D / "previous_turn_q8.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    print(len(panel), scores)


if __name__ == "__main__":
    main()
