import json, re, hashlib, csv
from pathlib import Path
from rapidfuzz import fuzz, process

P = Path("qwen25_hmong_mvn_package")
D = Path("evaluation/daily_qa_round")


def read(p):
    return json.loads(p.read_bytes())


def norm(s):
    return " ".join(re.findall(r"[^\W_]+", s.casefold()))


c = {
    r["pair_id"]: r
    for r in map(
        json.loads,
        (P / "data_corpus_30k_service/pairs.jsonl").read_bytes().splitlines(),
    )
}
m = read(P / "sailor2_balanced_2k/vov4_article_holdout.json")
hold = (
    read(Path("hmong_recording_kit/remote/deck.json"))["prompts"]
    + read(Path("evaluation/dialogue_probes.json"))
    + [c[i] for split in ("dev", "test") for i in m[split]["pair_ids"]]
)
ban = {l: [norm(r[l]) for r in hold if r.get(l)] for l in ("vi", "mvn")}
trainbytes = (P / "data_corpus_30k_service/train.jsonl").read_bytes()
pairs = [
    (
        "forms",
        "50c3068d3fe9a790a92bc9e8",
        [
            (
                "Chị tìm thấy hồ sơ cũ chưa?",
                "Niêv tix nriêr pov hồ sơ lâul lơưv los tsik tâu?",
            ),
            (
                "Tôi tìm không thấy hồ sơ cũ. Có cần làm hồ sơ mới không?",
                "Cur nriêr tsi pov hồ sơ lâul. Cur tsuv uô hồ sơ yiêz los tsi tsuv?",
            ),
        ],
    ),
    (
        "at_home",
        "807115c9884933bc9d51d78d",
        [
            ("Bà để giấy tờ ở đâu?", "Pos tso têx ntâuz ntơưr ntơưv qơư tưs?"),
            (
                "Bà để ở nhà. Cháu về lấy giúp bà nhé.",
                "Pos tso nhoz tsêr. Mê nhuôk, lok gra paz pos.",
            ),
        ],
    ),
    (
        "delivery",
        "d0069168266e0f70ffea0135",
        [
            (
                "Chị mang hồ sơ của ai tới xã?",
                "Niêv tix chox tu tưs li hồ sơ txos xar?",
            ),
            (
                "Tôi chỉ mang hồ sơ của mẹ tôi đến xã.",
                "Cur tsuôk chox cur niêv li hồ sơ txos xar xưz.",
            ),
        ],
    ),
    (
        "notice",
        "469fafdd5830a5cedc51f6cf",
        [
            (
                "Chị đã báo với cán bộ chưa?",
                "Niêv tix tưz heik trâu canr bôv pâuz lơưv los tsik tâu?",
            ),
            (
                "Tôi đã báo rồi. Chị đợi tôi gọi lại nhé.",
                "Cur tưz heik trâu canr bôv pâuz lơưv. Niêv tix tos cur tror hu yuô.",
            ),
        ],
    ),
    (
        "water",
        "f48db8ddba1b552649587572",
        [
            (
                "Nước uống đã tới nhà văn hóa chưa?",
                "Đêx hâuk tưz tuôx txos tsêr vênhx huôv lơưv los tsik tâu?",
            ),
            (
                "Xóm tôi đã nhận gạo rồi, còn nước uống vẫn chưa tới.",
                "Cur jok tưz txêik tâu cxur. Đêx hâuk tsênhv tsik tâu tuôx txos.",
            ),
        ],
    ),
    (
        "rice",
        "a06ab52d4d0eb4455c619f8c",
        [
            (
                "Chị mang mấy bao gạo tới trường?",
                "Niêv tix chox pêk tsơưs hnaz cxur muk tsêr cơưv?",
            ),
            (
                "Tôi mang năm bao. Chị gửi giúp hai bao sang nhà văn hóa nhé.",
                "Cur chox tsiz hnaz. Niêv tix paz xa oz hnaz muk tsêr vênhx huôv yuô.",
            ),
        ],
    ),
    (
        "phone",
        "be5bfaadf5723e0cb95ff327",
        [
            (
                "Mẹ chị đã cho người lạ mật khẩu chưa?",
                "Côx niêv tưz muôz mật khẩu trâu nênhs txơưr lơưv los tsik tâu?",
            ),
            ("Mẹ tôi chưa cho mật khẩu.", "Cur niêv tsik tâu muôz mật khẩu."),
        ],
    ),
    (
        "turn_in",
        "7da5b72b47b02357ce84f84a",
        [
            ("Chị đã nộp hồ sơ ngày nào?", "Niêv tix tưz muôz hồ sơ hnuz tưs?"),
            (
                "Tôi nộp hồ sơ ngày 3/12 rồi. Hôm nay còn cần làm gì nữa?",
                "Cur tưz muôz hồ sơ hnuz 3/12 lơưv. Hnuz no tsênhv tsuv uô zav tưs nzir?",
            ),
        ],
    ),
]
train = []
quarantine = []
for group, i, turns in pairs:
    src = c[i]
    assert (
        i.encode() in trainbytes
        and src["ref_vov4_id"] not in m["dev"]["article_ids"] + m["test"]["article_ids"]
    )
    blocked = any(
        process.extractOne(norm(s), ban[l], scorer=fuzz.ratio, score_cutoff=87)
        for l in ban
        for s in [src[l]] + [r[0 if l == "vi" else 1] for r in turns]
    )
    for n, (vi, mvn) in enumerate(turns, 1):
        row = dict(
            dialogue_id=group,
            turn=n,
            vi=vi,
            mvn=mvn,
            source=i,
            article=src["ref_vov4_id"],
            source_archive=src["source_archive"],
            source_vi=src["vi"],
            source_mvn=src["mvn"],
            synthetic=True,
            review="model_only_from_synthetic_source",
            human_reviewed=False,
        )
        if group in ("delivery", "turn_in") or blocked:
            row["reason"] = (
                "provenance_or_wording_uncertain" if not blocked else "overlap"
            )
            quarantine.append(row)
        else:
            train.append(row)
for name, records in [("service_train", train), ("service_quarantine", quarantine)]:
    (D / (name + ".jsonl")).write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records),
        encoding="utf8",
    )
panel = read(Path("evaluation/piper_scenes.json"))["rows"]["vi"]
skip = set(read(Path("evaluation/stage1_text_control.json"))["excluded_ids"])
service = {
    "Gặp dân ở xóm, giới thiệu họ tên và vai trò",
    "Hỏi thủ tục, báo mất giấy tờ",
    "Hẹn đến trụ sở, xác nhận thời gian",
    "Giải thích, xin nói lại, xác nhận ý kiến",
    "Kể lại sự việc khi đi tuần",
    "Phản ánh cuộc gọi nghi lừa đảo",
    "Thông báo buổi họp, trao đổi phòng cháy",
}
gate = dict(
    registered_before="service adapter training/inference",
    scope="development regression, not independent confirmation",
    groups={
        r["id"]: ("service" if r["scene"] in service else "daily")
        for r in panel
        if r["id"] not in skip
    },
    requirement="service chrF gain >=1 each direction; daily chrF nondecreasing in each direction; no new critical meaning error; compare Q8 if BF16 passes; a critical change blocks release",
    training_sha256=hashlib.sha256(
        (D / "service_train.jsonl").read_bytes()
    ).hexdigest(),
)
(D / "service_gate.json").write_text(
    json.dumps(gate, ensure_ascii=False, indent=2), encoding="utf8"
)
print(len(train), len(quarantine))
