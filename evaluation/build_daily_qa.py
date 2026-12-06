from pathlib import Path
import json, csv, re, hashlib, unicodedata, io
import requests
from rapidfuzz import fuzz, process

R = Path(".")
P = R / "qwen25_hmong_mvn_package"
D = R / "evaluation/daily_qa_round"
D.mkdir(exist_ok=True)
read = lambda p: json.loads(p.read_text(encoding="utf8"))
inv = read(R / "evaluation/stage1_thaikami_inventory.json")
raw = R / "evaluation/.thaikami_cache.csv"
if raw.exists():
    content = raw.read_bytes()
else:
    response = requests.get(inv["source"], timeout=30)
    response.raise_for_status()
    content = response.content
assert hashlib.sha256(content).hexdigest() == inv["source_sha256"]
t = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
vc = {
    r["pair_id"]: r
    for r in map(
        json.loads,
        (P / "data_corpus_30k_service/pairs.jsonl").read_bytes().splitlines(),
    )
}
seed = read(R / "evaluation/stage1_published_base_0.0002.json")["training_pair_ids"]
norm = lambda x: " ".join(
    re.findall(r"[^\W_]+", unicodedata.normalize("NFC", x).casefold())
)


def fields(path):
    for r in map(json.loads, path.read_bytes().splitlines()):
        yield norm(
            r["prompt"]
            .split("<|im_start|>user")[-1]
            .split("<|im_end|>")[0]
            .split("\n")[-1]
        )
        yield norm(r.get("response", r.get("completion", "")).split("<|im_end|>")[0])


train = set(fields(P / "data_v3_3/train_v3_3.jsonl"))
hold = set(fields(P / "data_v3_3/dev_v3_3.jsonl"))
for r in read(R / "hmong_recording_kit/remote/deck.json")["prompts"] + read(
    R / "evaluation/dialogue_probes.json"
):
    hold.update(norm(r[k]) for k in ("vi", "mvn") if r.get(k))
hold.discard("")
data = []
# Authored in context as two turns; one row per turn. t = published ThaiKami row, v = indexed approved VOV4 training pair.
drafts = [
    (
        "going",
        [
            (
                "t1409",
                "Nước sông lên to, lại không có cầu, làm sao qua được?",
                "Đêx lax tsi muôx qav, uô chek dhau taul mul?",
            ),
            (
                "t1410",
                "Trên kia có cầu treo, mình đi thêm một đoạn nữa là tới.",
                "Pêv uz muôx qav đai, pêz mul ni njik thiêz txas.",
            ),
        ],
    ),
    (
        "invitation",
        [
            (
                "t1601",
                "Anh ơi, hôm nay huyện đến nói chuyện. Ta cùng đi nghe nhé?",
                "Tix laus, hnuz ni tsourz tuôx thev lul, pêz mul mnôngs a.",
            ),
            (
                "t1602",
                "Mấy hôm nay tôi ốm, chẳng muốn nghe nữa.",
                "Az hnuz tsik jông nhaz, tsik xer mnôngs lourv a.",
            ),
        ],
    ),
    (
        "school",
        [
            (
                "t1529",
                "Sao cháu ngoại lại không đến vậy?",
                "Viv li chek xênhz tser thiêx tsik tuôx?",
            ),
            (
                "t1530",
                "Vì hai cháu vẫn đang bận học.",
                "Viv az tus nhuôv zau tsênhv coruv ntour.",
            ),
        ],
    ),
    (
        "relatives",
        [
            (
                "t1527",
                "Ai không đưa cháu tới thăm bà ngoại?",
                "Tul tus tsik chax xênhz tser tuôx niêv taik?",
            ),
            (
                "t1528",
                "Con gái và con rể không đưa cháu ngoại đến.",
                "Nxaik, vaur tsik chax xênhz tser tuôx.",
            ),
        ],
    ),
    (
        "noon",
        [
            (
                "t1550",
                "Sao Thắng lại ở nhà vậy?",
                "Viv li chek Zênhx ha nhaz haur tsêr?",
            ),
            (
                "t1551",
                "Thắng đến trưa mới đi học.",
                "Ter su Zênhx thiêx mul coruv ntour.",
            ),
        ],
    ),
    (
        "home",
        [
            (
                "t1567",
                "Sao anh lại làm nhà to như vậy?",
                "Cax uô luz tsêr tser lax uô luôx ak?",
            ),
            (
                "t1568",
                "Đông người quá, làm nhà nhỏ thì ở không đủ.",
                "Nênhs chôngz hungr uô mê tsil txaul nhaz ne.",
            ),
        ],
    ),
    (
        "size",
        [
            (
                "t1491",
                "Txux Chi làm căn nhà lớn cỡ nào?",
                "Txux Chi uô luz tsêr har lax li?",
            ),
            (
                "t1492",
                "Nhà có bốn gian và bảy cột.",
                "Uô luz tsêr plauz qer, she tsurv.",
            ),
        ],
    ),
    (
        "labor",
        [
            (
                "t1453",
                "Anh nhờ người ta làm hay là thuê?",
                "Cax thar jas lal ntiêr luôx uô ạ?",
            ),
            (
                "t1454",
                "Tôi thuê thợ người Nông đến làm.",
                "Ntiêr cur Zir Nôngx tuôx uô mel.",
            ),
        ],
    ),
    (
        "craft",
        [
            (
                "t1625",
                "Anh biết chiếc chuông bò này làm ở đâu không?",
                "Tưr cax pauz luz tsurz nhux ni krar tus uô tourv lal?",
            ),
            (
                "t1626",
                "Tôi biết, chuông này làm tại xã Phúc Sen, huyện Quảng Uyên.",
                "Cur pauz, luz tsurz ni uô đrev suôv Phucr xenz tsourz Coangv uyênz.",
            ),
        ],
    ),
    (
        "price",
        [
            (
                "t1634",
                "Anh mua bộ bàn ghế hết bao nhiêu tiền?",
                "Cax zuôr phurv trôngz har ntau nhiêx li ak?",
            ),
            (
                "t1635",
                "Bộ bàn ghế này giá một triệu.",
                "Phurv trôngx ni iz triêuv nhiêx điêv ôr.",
            ),
        ],
    ),
    (
        "corn",
        [
            ("t1640", "Bà tẽ ngô để đem bán à?", "Pas, cax đhek curk mul muôs lal?"),
            (
                "t1641",
                "Không, tẽ ngô để về nấu rượu.",
                "Tsik zas, đhek curk lal hau chourr.",
            ),
        ],
    ),
    (
        "parents",
        [
            (
                "t1548",
                "Bố mẹ Thắng đi đâu thế?",
                "Zênhx niêv thiêz Zênhx txir mul tus li?",
            ),
            (
                "t1549",
                "Bố mẹ Thắng đi trồng ngô trên rẫy nhà họ.",
                "Zênhx niêv thiêz Zênhx txir mul chas cuk pêv lourr her têz.",
            ),
        ],
    ),
    (
        "sports",
        [
            ("v56", "Chơi đánh yến cần những gì?", "Ntâuk keiz zuôr muôx tsi?"),
            (
                "v56",
                "Chỉ cần hai người với một bãi đất trống là chơi được.",
                "Tsuôk zuôr muôx oz lênhx thiêz iz qơư đar txơưv ntâuk tâu.",
            ),
        ],
    ),
    (
        "market",
        [
            ("v98", "Giá bán bao nhiêu?", "Muôs gri pêk tsơưs?"),
            (
                "v98",
                "Tùy loại, giá bán từ 250 đến 500 nghìn đồng.",
                "Tâu muôs gri 250-500 cxênhz đêiv khov trâu lox zâu.",
            ),
        ],
    ),
    (
        "sale",
        [
            ("t1634", "Anh bán bộ bàn ghế à?", "Cax muôs phurv trôngz lal?"),
            ("t1634", "Tôi bán bộ bàn ghế.", "Cur muôs phurv trôngz."),
        ],
    ),
    (
        "purchase",
        [
            ("t1634", "Anh mua bộ bàn ghế à?", "Cax zuôr phurv trôngz lal?"),
            ("t1634", "Tôi mua bộ bàn ghế.", "Cur zuôr phurv trôngz."),
        ],
    ),
    (
        "return",
        [
            (
                "t1232",
                "Mai nước xuống thì mình về à?",
                "Tais cik dêx gris mev mul tsêr lal?",
            ),
            (
                "t1232",
                "Nước sông to thế này, mình ở đây. Mai nước xuống rồi về.",
                "Dêx lax lax nhaz li uz nhaz ntorv ni tais cik dêx gris mev mul tsêr ai.",
            ),
        ],
    ),
    (
        "price_contrast",
        [
            (
                "t1634",
                "Anh mua bộ bàn ghế hay bán bộ bàn ghế?",
                "Cax zuôr phurv trôngz lal muôs phurv trôngz?",
            ),
            ("t1634", "Tôi mua bộ bàn ghế.", "Cur zuôr phurv trôngz."),
        ],
    ),
    (
        "listen_contrast",
        [
            ("t1601", "Ta đi nghe đi.", "Pêz mul mnôngs a."),
            ("t1602", "Tôi không muốn nghe nữa.", "Tsik xer mnôngs lourv a."),
        ],
    ),
    (
        "purpose_contrast",
        [
            ("t1640", "Bà tẽ ngô để làm gì?", "Pas, cax đhek curk uô tsi?"),
            ("t1641", "Tẽ ngô để nấu rượu.", "Đhek curk lal hau chourr."),
        ],
    ),
]
held_refs = list(hold)
hold_rows = []
for g, turns in drafts:
    pair = []
    reasons = []
    for j, (key, vi, mvn) in enumerate(turns, 1):
        n = int(key[1:])
        if key[0] == "t":
            orig = t[n - 1]
            sv, sm = orig["tgt"], orig["src"]
            ref = "ThaiKami:" + str(n)
            if not {norm(sv), norm(sm)}.issubset(train):
                reasons.append("missing_train_provenance")
            if n not in inv["language_check"]["expected_direction_ids"]:
                reasons.append("outside_screened_source_inventory")
        else:
            orig = vc[seed[n]]
            sv, sm = orig["vi"], orig["mvn"]
            ref = orig["pair_id"]
        for s in [sv, sm, vi, mvn]:
            if process.extractOne(
                norm(s), held_refs, scorer=fuzz.ratio, score_cutoff=87
            ):
                reasons.append("near_development_or_regression")
        if g in ("craft", "labor", "market", "return", "price_contrast"):
            reasons.append("uncertain_register_meaning_or_spelling")
        pair.append(
            dict(
                dialogue_id=g,
                turn=j,
                vi=vi,
                mvn=mvn,
                source=ref,
                source_vi=sv,
                source_mvn=sm,
                synthetic=True,
                review="source_checked_model_only",
                human_reviewed=False,
            )
        )
    for r in pair:
        if g in ("sale", "purchase"):
            r["support_rows"] = [
                "ThaiKami:1634",
                "ThaiKami:1630",
                "ThaiKami:1385",
                "ThaiKami:1232",
            ]
            assert {
                norm(t[i - 1][k])
                for i in (1634, 1630, 1385, 1232)
                for k in ("src", "tgt")
            }.issubset(train)
        r["split"] = "quarantine" if reasons else "train"
        if reasons:
            r["reason"] = sorted(set(reasons))
        (hold_rows if reasons else data).append(r)
for name, items in [("train_dialogues", data), ("quarantine", hold_rows)]:
    (D / (name + ".jsonl")).write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in items),
        encoding="utf8",
    )
print(
    len(data),
    [(r["dialogue_id"], r.get("reason")) for r in data + hold_rows if r["turn"] == 1],
)
