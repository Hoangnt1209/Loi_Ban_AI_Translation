"""Prepare synthetic exchanges using legacy paired training records with archived provenance."""

import csv, hashlib, json, re, unicodedata
from pathlib import Path
from rapidfuzz import fuzz, process

P = Path("qwen25_hmong_mvn_package")
D = Path("evaluation/daily_qa_round")


def read(p):
    return json.loads(p.read_bytes())


def norm(s):
    return " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFC", s).casefold()))


records = {
    r["pair_id"]: r
    for r in map(
        json.loads,
        (P / "data_corpus_30k_service/pairs.jsonl").read_bytes().splitlines(),
    )
}
# No imposed deadline, procedure, or requirement. Dates, statements, and roles belong to the source utterance.
dialogues = [
    (
        "bring_slip",
        [
            (
                "60961a5ee44311661175506f",
                "Nếu bác có mang theo thì cho tôi xem giấy hẹn nhé.",
                "Thor cox muôz đêiv ntơưr tênhv chêix sêiz, zos tiêk tav siv no muôx gra tuôx.",
            ),
            (
                "5067242894d84ccdc3f9c2dc",
                "Hôm nay tôi không mang giấy hẹn theo. Tôi để ở nhà rồi.",
                "Hnuz no cur tsik tâu gra đêiv ntơưr tênhv chêix tuôx. Cur tso hâur tsêr.",
            ),
        ],
    ),
    (
        "schedule_unknown",
        [
            (
                "4964b07e0121ff3a2e3cb9df",
                "Ngày mai giờ tiếp dân có như hôm nay không?",
                "Tas cik luz sixhơưv txêik pêx xênhv puôk jông iz zav li hnuz no?",
            ),
            (
                "41e50289af3bd892ec525745",
                "Tôi chưa rõ lịch của cán bộ. Để tôi kiểm tra giúp bác.",
                "Cur tsik tâu pâuz mênhx luz six hơưv ntơưv tuk tuz uô hâux lưv, chiê cur paz shuôk trâu côx.",
            ),
        ],
    ),
    (
        "copy",
        [
            (
                "569f9ac71bd68e7c1f76306b",
                "Bác có đem giấy nhận hoặc bản chụp giấy đã nộp theo không?",
                "Cox puôk gra trơưk đêiv ntơưr txêik loksik đêiv đuôz thêix ntơưv đêiv ntơưr tưz xa tuôx?",
            ),
            (
                "3b2a6738a8e0b812ee2dd580",
                "Tôi mang bản photo giấy khai sinh. Bản gốc tôi còn để ở nhà.",
                "Cur gra đêiv luôv ntơưv đêiv ntơưr zus lok, đêiv tsênhv tsênhv nhoz hâur tsêr.",
            ),
        ],
    ),
    (
        "appointment_date",
        [
            (
                "fce85036fd6e8b9a88f451aa",
                "Tôi vẫn chưa rõ ngày ghi trên giấy hẹn là ngày nào.",
                "Cur tsênhv tsik tâu to tâuz luz hnuz sâu trâu sâuv đêiv ntơưr tênhv chêix zos hnuz tưs.",
            ),
            (
                "60961a5ee44311661175506f",
                "Bác cho tôi xem giấy hẹn nhé.",
                "Thor cox muôz đêiv ntơưr tênhv chêix sêiz.",
            ),
        ],
    ),
    (
        "lost_property",
        [
            (
                "5768e4312461f6b1f680145a",
                "Tôi nhặt được một bọc tiền. Chị đánh rơi à?",
                "Cur khourk tau iz paz nhiêk, puôk zas cax uô póngx al lênhx muoư?",
            ),
            (
                "49445efed72a7fd5cba2e9c8",
                "Tôi không đánh rơi đâu. Có thể ai khác đánh rơi.",
                "Tsik zas cus uô póngx al, hair nyai lênhx tus uô póngx vel.",
            ),
        ],
    ),
    (
        "record",
        [
            (
                "9ce846c1401e0301a4e38419",
                "Hôm nay tới làm việc, bác có đem giấy tờ tùy thân theo không?",
                "Cox puôk gra chor ntâuz ntơưr kriê tuk khênhx tuôx trâu luz trôngx uô hâuxlưv hnuz no?",
            ),
            (
                "4597e7b341b4170de9af74f9",
                "Tôi không mang giấy này theo. Đừng đánh dấu là tôi đã nộp nhé.",
                "Cur tsik gra đêiv ntơưr no tuôx, thor tsik cxoz khix tiêk tưz xa lơưv.",
            ),
        ],
    ),
]


def fragments(x):
    if isinstance(x, str):
        if "<|im_start|>user" in x:
            x = x.split("<|im_start|>user")[-1]
        yield from x.replace("<|im_end|>", "").splitlines()
    elif isinstance(x, dict):
        for v in x.values():
            yield from fragments(v)
    elif isinstance(x, list):
        for v in x:
            yield from fragments(v)


avoid = set()
for p in [
    *P.glob("data_v*/dev*.jsonl"),
    *P.glob("data_v*/test*.jsonl"),
    *P.glob("data_v*/judge_eval*.jsonl"),
    Path("evaluation/dialogue_probes.json"),
    Path("hmong_recording_kit/remote/deck.json"),
]:
    vals = (
        map(json.loads, p.read_bytes().splitlines())
        if p.suffix == ".jsonl"
        else [read(p)]
    )
    for v in vals:
        avoid.update(norm(s) for s in fragments(v) if s.strip())
avoid.update(
    norm(r[k])
    for r in read(D / "results.json")["cases"]
    for k in ("input", "reference")
)
manifest = read(P / "sailor2_balanced_2k/vov4_article_holdout.json")
avoid.update(
    norm(records[i][k]) for i in manifest["test"]["pair_ids"] for k in ("vi", "mvn")
)
avoid = list(avoid - {""})
archive_cache = {}
train = []
quarantine = []
for group, turns in dialogues:
    rows = []
    reason = []
    for turn, (i, vi, mvn) in enumerate(turns, 1):
        r = records[i]
        archives = [
            p for p in r["source_archives"] if "/train" in p and p.endswith(".jsonl")
        ]
        assert archives
        found = False
        for p in archives:
            if p not in archive_cache:
                archive_cache[p] = [
                    set(norm(x) for x in fragments(rec))
                    for rec in map(json.loads, (P / p).read_bytes().splitlines())
                ]
            if any({norm(r["vi"]), norm(r["mvn"])} <= row for row in archive_cache[p]):
                found = True
                break
        assert found, i
        if any(
            process.extractOne(norm(x), avoid, scorer=fuzz.ratio, score_cutoff=87)
            for x in [vi, mvn, r["vi"], r["mvn"]]
        ):
            reason.append("historical_overlap")
        rows.append(
            dict(
                dialogue_id=group,
                turn=turn,
                source=i,
                source_archive=p,
                source_vi=r["vi"],
                source_mvn=r["mvn"],
                vi=vi,
                mvn=mvn,
                synthetic=True,
                human_reviewed=False,
            )
        )
    for row in rows:
        row["split"] = "quarantine" if reason else "train"
        row["review"] = (
            ";".join(sorted(set(reason)))
            or "model-reviewed against archived paired train text; regional dialect unverified"
        )
        (quarantine if reason else train).append(row)
for name, rows in [
    ("appointment_train", train),
    ("appointment_quarantine", quarantine),
]:
    (D / (name + ".jsonl")).write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf8"
    )
print(len(train), [r["dialogue_id"] for r in train if r["turn"] == 1], len(quarantine))
