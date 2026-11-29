"""Xử lý chữ Mông Việt Nam dùng chung (không phụ thuộc torch).

- verbalize_numbers(): đổi chữ số -> chữ Mông VN theo cách người dẫn VOV4 đọc (kiểm bằng audio: đọc số Mông,
  "26/11" = "26 hli 11", "7-8" = "7 txos 8", "70%" = "70 phênhv puôk", "3,5" = "3 phẩy 5").
- romanize(): chữ Mông VN -> dạng ngữ âm cho MMS forced aligner (process.py) và để so với audio_phonetic.

Thanh điệu RPA -> Mông VN suy từ các từ rất hay gặp trong văn bản VOV4:
  b->z (hnub/hnuz), j->x (muaj/muôx), g->s (yog/zos, txog/txos), s->k (mus/muk, los/lok),
  v->r (yuav/zuôr, lawv/lơưr), m->v (thaum/thâuv, tseem/tsênhv), không dấu -> không dấu.
Âm đầu: RPA r -> tr (rau/trâu), c -> ch (cuaj/chuôx, caum/châuv), nk -> g, xy -> sh (xya/sha).
Phương án được chọn bằng cách so với chuỗi giải mã audio (scratchpad numbers/eval_local.py):
9 "chuôx" và hàng chục "châuv" khớp rõ, "juôx"/"jâuv" không hơn mức ngẫu nhiên.
Văn bản VOV4 hầu như không viết số bằng chữ nên cách viết số >= 4 là suy ra, không có mẫu đối chiếu;
app phải dùng ĐÚNG hàm này trước khi đưa chữ vào model.
"""
import re
import unicodedata

UNITS = ["", "iz", "oz", "pêz", "plâuz", "tsiz", "trâu", "sha", "ziv", "chuôx"]  # ib ob peb plaub tsib rau xya yim cuaj
WORDS = {
    "ten": "câuv",          # kaum
    "twenty": "nênhk gâuv",  # nees nkaum (RPA nk -> g)
    "tens": "châuv",        # caum: 30..90 = <đơn vị> châuv (RPA c -> ch)
    "hundred": "puôk",      # puas
    "thousand": "txênhz",   # txheeb (audio: "txanh/txen/cheng")
    "zero": "xôngv",        # xoom
    "percent": "phênhv puôk",  # feem pua
    "decimal": "phẩy",      # audio: "fai/phei" -> mượn tiếng Việt
    "range": "txos",        # txog
    "month": "hli",
}


def int_to_words(n: int, w=WORDS) -> str:
    """0 .. 999.999.999 -> chữ Mông VN. Hàng trăm/chục bằng 0 thì bỏ (2014 = 2 nghìn + 14)."""
    if n == 0:
        return w["zero"]
    if n >= 1_000_000_000:
        raise ValueError(n)
    parts = []
    if n >= 1_000_000:
        parts += [int_to_words(n // 1_000_000, w), "triệu"]  # văn bản VOV4 viết "triệu"
        n %= 1_000_000
    if n >= 1000:
        parts += [int_to_words(n // 1000, w), w["thousand"]]
        n %= 1000
    if n >= 100:
        parts += [UNITS[n // 100], w["hundred"]]
        n %= 100
    if n >= 20:
        tens, n = divmod(n, 10)
        parts += [w["twenty"]] if tens == 2 else [UNITS[tens], w["tens"]]
    elif n >= 10:
        parts.append(w["ten"])
        n -= 10
    if n:
        parts.append(UNITS[n])
    return " ".join(parts)


_NUM = r"\d+(?:\.\d{3})*"  # 3.600 / 60.000 (dấu chấm ngăn nghìn)


def _int(s: str) -> int:
    return int(s.replace(".", ""))


def verbalize_numbers(text: str, w=WORDS) -> str:
    """Đổi các dạng số hay gặp; dạng lạ (Covid-19, 9A, số dính chữ) giữ nguyên -> câu bị loại vì còn chữ số."""
    def say(m):
        return " " + int_to_words(_int(m), w) + " "

    t = text
    # ngày/tháng(/năm): 26/11 -> 26 hli 11 ; 26/11/2025 -> 26 hli 11 shông 2025
    t = re.sub(r"(?<![\w/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\w/])",
               lambda m: f"{say(m[1])}{w['month']}{say(m[2])}shông{say(m[3])}", t)
    t = re.sub(r"(?<![\w/])(\d{1,2})/(\d{1,2})(?![\w/])", lambda m: f"{say(m[1])}{w['month']}{say(m[2])}", t)
    # số thập phân: 3,5 -> 3 phẩy 5 (phần sau đọc như số nguyên)
    t = re.sub(rf"(?<![\w,])({_NUM}),(\d+)(?![\w,])", lambda m: f"{say(m[1])}{w['decimal']}{say(m[2])}", t)
    # khoảng: 7-8, 4-5% -> 7 txos 8
    t = re.sub(rf"(?<![\w-])({_NUM})\s*[-–]\s*({_NUM})(?=%|\b)(?!-)",
               lambda m: f"{say(m[1])}{w['range']}{say(m[2])}", t)
    # phần trăm (sau khi đổi khoảng, % đứng sau chữ)
    t = re.sub(rf"(?<![\w])({_NUM})\s*%", lambda m: f"{say(m[1])}{w['percent']}", t)
    t = re.sub(r"(?<=[^\d\s])\s*%", " " + w["percent"], t)
    # số nguyên đứng riêng
    t = re.sub(rf"(?<![\w.,/-])({_NUM})(?![\w/]|[.,]\d)", lambda m: say(m[1]), t)
    t = re.sub(r"\s+([,.;:!?])", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


def romanize(s: str) -> str:
    """Chữ Mông VN (có dấu Việt) -> dạng ngữ âm để align chuẩn với MMS.
    Loại bỏ phụ âm cuối ghi thanh điệu (-x, -z, -v, -s, -r, -k, -l) và ánh xạ âm đầu."""
    s = s.lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    out = []
    for w in s.split():
        # Bỏ chữ cái ghi thanh điệu ở cuối âm tiết chữ Mông VN (nếu không phải từ ngắn 1-2 ký tự)
        if len(w) >= 3 and w[-1] in "xzvsrkl" and w[-2] not in "xzvsrkl":
            w = w[:-1]
        # Ánh xạ một số phụ âm đầu chữ Mông VN sang âm phát âm tương đương
        for a, b in [("tx", "ch"), ("ts", "ch"), ("cx", "kh"), ("ntx", "nch"), ("nts", "nch"), ("z", "y")]:
            if w.startswith(a):
                w = b + w[len(a):]
                break
        out.append(w)
    return " ".join(out)


if __name__ == "__main__":
    for s in ["muôx nhos 600 cxênhz", "shông 2026 txos", "3.600 lênhx", "60.000 tiv", "36.500 cxênhz",
              "hnuz 26/11 ntơưv", "7-8 shông", "4-5% iz shông", "70% ntâu", "3,5 cêik", "Đảng 14,",
              "24 six", "Covid-19", "10 tỷ", "2.500 tiv", "1,2 tiv", "50% txos 100% nhiêx", "1.000.000 đeiv"]:
        print(f"{s:28} -> {verbalize_numbers(s)}")
