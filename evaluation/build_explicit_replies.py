"""Restore details from archived train parents so each reply can be translated alone."""
import json

from rapidfuzz import fuzz, process
from audit_train_conflicts import PACKAGE, ROOT, ROUND, normalized, oriented


def read(path):
    return json.loads(path.read_bytes())


def lines(path):
    return map(json.loads, path.read_bytes().splitlines())


# Each edit was written by reading its paired training parent.
edits = {
    "at_home": ("Bà để giấy tờ ở nhà. Cháu về lấy giúp bà nhé.",
                "Pos tso têx ntâuz ntơưr nhoz tsêr. Mê nhuôk, lok gra paz pos."),
    "notice": ("Tôi đã báo với cán bộ rồi. Chị đợi tôi gọi lại nhé.",
               "Cur tưz heik trâu canr bôv pâuz lơưv. Niêv tix tos cur tror hu yuô."),
    "water": ("Xóm tôi đã nhận gạo. Nước uống vẫn chưa đến nhà văn hóa.",
              "Cur jok tưz txêik tâu cxur. Đêx hâuk tsênhv tsik tâu tuôx txos tsêr vênhx huôv."),
    "rice": ("Tôi mang năm bao gạo đến trường. Chị gửi giúp hai bao sang nhà văn hóa nhé.",
             "Cur chox tsiz hnaz cxur muk tsêr cơưv. Niêv tix paz xa oz hnaz muk tsêr vênhx huôv yuô."),
}


def build():
    held = set()
    for path in {*PACKAGE.glob("data_v*/dev*.jsonl"), *PACKAGE.glob("data_v*/test*.jsonl"),
                 *PACKAGE.glob("data_v*/judge_eval*.jsonl")}:
        for row in lines(path):
            held.update(normalized(row[k]) for k in ("src","ref","vi","mvn") if row.get(k))
            if {"prompt", "completion", "direction"} <= row.keys():
                for _, src, tgt in oriented(row):
                    held.update((normalized(src), normalized(tgt)))
    corpus = {r["pair_id"]: r for r in lines(PACKAGE / "data_corpus_30k_service/pairs.jsonl")}
    splits = read(PACKAGE / "sailor2_balanced_2k/vov4_article_holdout.json")
    panel = [corpus[i] for s in ("dev", "test") for i in splits[s]["pair_ids"]]
    panel += read(ROOT / "hmong_recording_kit/remote/deck.json")["prompts"]
    panel += read(ROOT / "evaluation/dialogue_probes.json")
    panel += read(ROUND / "results.json")["cases"]
    for row in panel:
        held.update(normalized(row[k]) for k in ("vi","mvn","input","reference") if row.get(k))
    held = sorted(held)
    accepted, rejected = [], []
    for row in lines(ROUND / "service_train.jsonl"):
        group = row["dialogue_id"]
        if row["turn"] != 2 or group not in edits:
            continue
        original = corpus[row["source"]]
        assert all(original[k] == row["source_"+k] for k in ("vi", "mvn"))
        assert original["ref_vov4_id"] not in splits["dev"]["article_ids"] + splits["test"]["article_ids"]
        vi, mvn = edits[group]
        row.update(vi=vi, mvn=mvn, review="model-only alignment to synthetic archived training parent")
        overlap = any(process.extractOne(normalized(x), held, scorer=fuzz.ratio, score_cutoff=87)
                      for x in (vi, mvn, original["vi"], original["mvn"]))
        row["split"] = "quarantine" if overlap else "train"
        (rejected if overlap else accepted).append(row)
    for name, rows in (("explicit_replies", accepted), ("explicit_quarantine", rejected)):
        (ROUND / (name + ".jsonl")).write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf8")
    print("accepted", len(accepted), "quarantined", len(rejected))


if __name__ == "__main__":
    build()
