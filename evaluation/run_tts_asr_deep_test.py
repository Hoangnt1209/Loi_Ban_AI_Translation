#!/usr/bin/env python3
"""
MongLink Deep Stress Test: Deployed Android TTS (Piper VITS Voice-1 9h e924) <-> Deployed Android ASR (Zipformer2 V4 INT8)
- Uses the EXACT deployed files in mobile_app_pkg/android/app/src/main/assets/{vits,zipformer,zipformer_vi}
- Ports the EXACT Java VitsPiperEngineManager.prepareTextForPiper() verbalizer 1-for-1 to catch REAL phone bugs
- Tests 80 cases across 8 categories + OOV char audit + acoustic health + ESC-50 noise round-trip + 15 exported WAVs
"""
import argparse
import json
import math
import re
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import sherpa_onnx
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
ASSETS = ROOT / "mobile_app_pkg/android/app/src/main/assets"
VITS_DIR = ASSETS / "vits"
ASR_MVN_DIR = ASSETS / "zipformer"
ASR_VI_DIR = ASSETS / "zipformer_vi"
ESC50_DIR = ROOT / "hmong_zipformer_vn/data/esc50_noise"
OUT_DIR = ROOT / "evaluation/tts_asr_deep_test"
WAV_DIR = OUT_DIR / "wav_samples"

# --- Exact 1-to-1 Python port of upgraded VitsPiperEngineManager.java ---
HMONG_DIGITS = ["xông", "iz", "oz", "pêz", "plâuz", "tsiz", "trơưv", "xangv", "zik", "cuôx"]
PLATE_RE = re.compile(r"\b(\d{2})([A-Za-z])(\d?)-(\d{3})\.(\d{2})\b")
DATE_FULL_RE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{4})\b")
DATE_SHORT_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})\b")
TIME_RE = re.compile(r"\b(\d{1,2}):(\d{2})\b")
LONG_ID_RE = re.compile(r"\b\d{10,16}\b")
PHONE_RE = re.compile(r"\b0\d{2,3}[\s.-]?\d{3}[\s.-]?\d{3,4}\b")
MILLIONS_DOT_RE = re.compile(r"\b(\d{1,3})\.(\d{3})\.(\d{3})\b")
THOUSANDS_DOT_RE = re.compile(r"\b(\d{1,3})\.(\d{3})\b")
TEMP_C_RE = re.compile(r"(\d+(?:,\d+)?)\s*°\s*[Cc]\b")
DEC_PCT_RE = re.compile(r"(\d+),(\d+)\s*%")
PCT_RE = re.compile(r"(\d+)\s*%")
DEC_RE = re.compile(r"(\d+),(\d+)")
INT_RE = re.compile(r"\b(\d{1,9})\b")

VN_LETTERS = {
    "A": "a", "B": "bê", "C": "xê", "D": "dê", "E": "e", "F": "ép", "G": "gờ",
    "H": "hát", "K": "ca", "L": "lờ", "M": "mờ", "N": "nờ", "P": "pê", "S": "ét",
    "T": "tê", "U": "u", "V": "vê", "X": "ích", "Y": "i", "Z": "dét",
}

CASE_SENSITIVE_ACRONYMS = [
    (r"\bAI\b", "ây, ai"),
    (r"\bID\b", "ai, đi"),
    (r"\bIT\b", "ai, ti"),
    (r"\bSMS\b", "ét, em, ét"),
    (r"\bGPS\b", "gờ, pê, ét"),
    (r"\bATM\b", "a, tê, em"),
    (r"\bUSB\b", "u, ét, bê"),
]
ACRONYM_RULES = [
    (r"\bCCCD\b", "căn cước công dân"),
    (r"\bCMND\b", "chứng minh nhân dân"),
    (r"\bUBND\b", "ủy ban nhân dân"),
    (r"\bBHYT\b", "bảo hiểm y tế"),
    (r"\bBHXH\b", "bảo hiểm xã hội"),
    (r"\bCSGT\b", "cảnh sát giao thông"),
    (r"\bCAX\b", "công an xã"),
    (r"\bSĐT\b", "số điện thoại"),
    (r"\bVNeID\b", "vê nê, i đê"),
    (r"\bOTP\b", "ô, tê, pê"),
    (r"\bQR\b", "quy, rờ"),
    (r"\bZalo\b", "da lô"),
    (r"\bWifi\b", "oai phai"),
    (r"\bFacebook\b", "phây búc"),
    (r"\b4G\b", "plâuz, gờ"),
    (r"\b5G\b", "tsiz, gờ"),
    (r"\bA1\b", "a, iz"),
    (r"\bA2\b", "a, oz"),
    (r"\bB1\b", "bê, iz"),
    (r"\bB2\b", "bê, oz"),
    (r"\bkm\b", "cây số"),
    (r"\bkg\b", "cir"),
]


def hmong_int(n: int) -> str:
    if n < 0:
        return "âm " + hmong_int(-n)
    if n < 10:
        return HMONG_DIGITS[n]
    if n < 20:
        return "câuv" if n == 10 else "câuv " + HMONG_DIGITS[n - 10]
    if n < 100:
        t, u = divmod(n, 10)
        return f"{HMONG_DIGITS[t]} câuv" if u == 0 else f"{HMONG_DIGITS[t]} câuv {HMONG_DIGITS[u]}"
    if n < 1000:
        h, r = divmod(n, 100)
        if r == 0:
            return f"{HMONG_DIGITS[h]} pua"
        if r < 10:
            return f"{HMONG_DIGITS[h]} pua xông {HMONG_DIGITS[r]}"
        return f"{HMONG_DIGITS[h]} pua {hmong_int(r)}"
    if n < 1_000_000:
        k, r = divmod(n, 1000)
        return f"{hmong_int(k)} cxênhz" if r == 0 else f"{hmong_int(k)} cxênhz {hmong_int(r)}"
    if n < 1_000_000_000:
        m, r = divmod(n, 1_000_000)
        return f"{hmong_int(m)} triệu" if r == 0 else f"{hmong_int(m)} triệu {hmong_int(r)}"
    return " ".join(HMONG_DIGITS[int(ch)] for ch in str(n))


def spell_digits(digits: str) -> str:
    return ", ".join(HMONG_DIGITS[int(ch)] for ch in digits if ch.isdigit())


def prepare_text_java_exact(text: str) -> str:
    s = unicodedata.normalize("NFC", text or "").strip()
    for pat, rep in CASE_SENSITIVE_ACRONYMS:
        s = re.sub(pat, rep, s)
    for pat, rep in ACRONYM_RULES:
        s = re.sub(pat, rep, s, flags=re.IGNORECASE)

    def _plate(m):
        parts = [spell_digits(m.group(1)), VN_LETTERS.get(m.group(2).upper(), m.group(2).lower())]
        if m.group(3):
            parts.append(spell_digits(m.group(3)))
        parts.append(spell_digits(m.group(4) + m.group(5)))
        return ", ".join(parts)

    s = PLATE_RE.sub(_plate, s)
    s = DATE_FULL_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))}, hli {hmong_int(int(m.group(2)))}, shông {hmong_int(int(m.group(3)))}", s)
    s = DATE_SHORT_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))}, hli {hmong_int(int(m.group(2)))}", s)
    s = TIME_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))} xour" if int(m.group(2)) == 0 else f"{hmong_int(int(m.group(1)))} xour {hmong_int(int(m.group(2)))} phút", s)
    s = LONG_ID_RE.sub(lambda m: spell_digits(m.group(0)), s)
    s = PHONE_RE.sub(lambda m: spell_digits(re.sub(r"\D", "", m.group(0))), s)
    s = MILLIONS_DOT_RE.sub(r"\1\2\3", s)
    s = THOUSANDS_DOT_RE.sub(r"\1\2", s)
    s = TEMP_C_RE.sub(r"\1 độ xê", s)
    s = s.replace("°", " độ ")
    s = DEC_PCT_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))} phẩy {hmong_int(int(m.group(2)))} fênhv pua", s)
    s = PCT_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))} fênhv pua", s)
    s = DEC_RE.sub(lambda m: f"{hmong_int(int(m.group(1)))} phẩy {hmong_int(int(m.group(2)))}", s)
    s = INT_RE.sub(lambda m: hmong_int(int(m.group(1))), s)
    s = s.replace("/", ", ").replace("(", ", ").replace(")", ", ").replace(" - ", ", ")
    s = re.sub(r"\s*,\s*,+", ", ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return unicodedata.normalize("NFD", s.lower())


def pad_and_fade_wav(samples: np.ndarray, sr: int) -> np.ndarray:
    x = samples.copy()
    fade = min(len(x), int(0.02 * sr))
    if fade > 0:
        x[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return np.concatenate([
        np.zeros(int(0.06 * sr), dtype=np.float32),
        x,
        np.zeros(int(0.22 * sr), dtype=np.float32),
    ])


def norm_eval(s: str) -> str:
    s = unicodedata.normalize("NFC", (s or "").lower())
    s = re.sub(r"[^\w\s]", " ", s, flags=re.UNICODE)
    return re.sub(r"\s+", " ", s).strip()


def edit_dist(a: list, b: list) -> int:
    dp = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev = dp[0]
        dp[0] = i
        for j, y in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev if x == y else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1]


def cer_wer(ref: str, hyp: str):
    r_n, h_n = norm_eval(ref), norm_eval(hyp)
    rw, hw = r_n.split(), h_n.split()
    wer = edit_dist(rw, hw) / max(1, len(rw)) * 100.0
    rc, hc = list(r_n), list(h_n)
    cer = edit_dist(rc, hc) / max(1, len(rc)) * 100.0
    return cer, wer


def load_vits_tokens(p: Path) -> set[str]:
    toks = set()
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        parts = line.split(" ")
        tok = " " if line.startswith("  ") else parts[0]
        toks.add(tok)
    toks.add(" ")
    return toks


def resample_to_16k(samples: np.ndarray, sr: int) -> np.ndarray:
    if sr == 16000:
        return samples.astype(np.float32)
    g = math.gcd(sr, 16000)
    return resample_poly(samples, 16000 // g, sr // g).astype(np.float32)


def decode_asr_mvn(recog, wav16: np.ndarray) -> str:
    s = recog.create_stream()
    s.accept_waveform(16000, wav16)
    s.accept_waveform(16000, np.zeros(4800, dtype=np.float32))
    s.input_finished()
    while recog.is_ready(s):
        recog.decode_stream(s)
    return recog.get_result(s).strip()


# --- 80-Case Deep Stress Test Suite (8 categories x 10 cases) ---
CASES = [
    # 1. Pure MVN Core & Antonym Minimal Pairs (10)
    ("core_01", "pure_mvn_core", "Côx muk saz lâus, tsik txhoz muk saz xik.", True),
    ("core_02", "pure_mvn_core", "Saz hnuz tuôx muôx đêx, saz hnuz pôngz muôx jôngr.", False),
    ("core_03", "pure_mvn_core", "Khuôv trôngx vas cov jông, tsik txhoz kriz trôngx vas.", False),
    ("core_04", "pure_mvn_core", "Hnuz no cur txơưk mêt hênhr, tsik hur si.", True),
    ("core_05", "pure_mvn_core", "Luz khơưv no phênhx zis, luz kuz ntơư kiv đuô.", False),
    ("core_06", "pure_mvn_core", "Lơưr siz cêr xưz, tsik zos siz ntâuk.", False),
    ("core_07", "pure_mvn_core", "Tsuv ntxuôr têx têk cov hur, tsik txhoz hlơưr jôngr.", True),
    ("core_08", "pure_mvn_core", "Tsêr cur plox oz tuk tur txir thiêz iz tuk nhux.", True),
    ("core_09", "pure_mvn_core", "Tuk đêr đâux mê nhuôv, tsuv muk tiêm phòng.", False),
    ("core_10", "pure_mvn_core", "Mê nhuôv râur plaz oz hnuz lơưv, tsuv muk trạm y tế.", False),

    # 2. CAX Playbook & Police Reception (10)
    ("cax_01", "police_playbook", "Nhoz jông pêx xênhv, pêz zos công an xã Nguyễn Huệ.", True),
    ("cax_02", "police_playbook", "Thov côx muôz căn cước công dân trâu cán bộ kiểm tra.", False),
    ("cax_03", "police_playbook", "Pêx xênhv tsuv đăng ký tạm trú hâur oz câuv plâuz xour.", False),
    ("cax_04", "police_playbook", "Tsik txhoz shor mã xác thực trâu lênhx tưs, txơưv zos nênhs hêik zos công an.", True),
    ("cax_05", "police_playbook", "Lênhx tưs muôx súng kíp tsuv tuôx giao nộp trâu công an xã.", False),
    ("cax_06", "police_playbook", "Hâur cheix ntux kruôr, pêx xênhv tsik txhoz hlơưr têz hlơưr jôngr.", False),
    ("cax_07", "police_playbook", "Ntux no hênhr, pêx xênhv tsuv che chuồng tur nhux cov xơưx.", False),
    ("cax_08", "police_playbook", "Thov côx sâu bê trâu đaiv ntơưr biên bản làm việc no.", False),
    ("cax_09", "police_playbook", "Oz chuôz zis tsuv siz hêik cov jông txos ranh giới đất nương.", False),
    ("cax_10", "police_playbook", "Tsik txhoz muk xuất cảnh trái phép hla biên giới.", False),

    # 3. Medical & Emergency (10)
    ("med_01", "medical_emergency", "Mê nhuôv cuz hênhr, đo được 38,5 độ.", True),
    ("med_02", "medical_emergency", "Bị bỏng đêx cuz tsuv ntxuôr đêx mát, tsik txhoz bôi nước mắm.", True),
    ("med_03", "medical_emergency", "Thuốc no hâuk iz hnuz pêz lần, mỗi lần cách nhau plâuz xour.", False),
    ("med_04", "medical_emergency", "Mê nhuôv tsik tâu hâuk thuốc, tsuv hâuk trước thâuv nox mor.", False),
    ("med_05", "medical_emergency", "Nếu pêx xênhv đau ngực hay khó thở, tsuv muk bệnh viện huyện tav sim.", False),
    ("med_06", "medical_emergency", "Bị rắn cắn tsik txhoz rạch vết thương, tsuv muk trạm y tế.", False),
    ("med_07", "medical_emergency", "Phụ nữ có thai tsuv muk khám định kỳ iz hli iz lần.", False),
    ("med_08", "medical_emergency", "Người già huyết áp cao tsuv nox nhạt, tsik txhoz hâuk cươz.", False),
    ("med_09", "medical_emergency", "Tsik txhoz nox nấm rừng lạ, zôngx ziv bị ngộ độc.", False),
    ("med_10", "medical_emergency", "Tiêm vắc xin phòng bệnh sởi trâu mê nhuôv miễn phí.", False),

    # 4. Numbers, Money, Phone & 12-Digit CCCD (10)
    ("num_01", "numbers_money_id", "Số điện thoại công an xã zos 0912 345 678.", True),
    ("num_02", "numbers_money_id", "Gọi trực ban theo số 0987.654.321 thâuv cần gấp.", False),
    ("num_03", "numbers_money_id", "Số CCCD của côx zos 004098001234.", True),
    ("num_04", "numbers_money_id", "Luz xe máy no grê 2.500.000 đồng.", True),
    ("num_05", "numbers_money_id", "Iz bao cxur nplơưz grê 150.000 đồng.", False),
    ("num_06", "numbers_money_id", "Tiền công iz hnuz zos 250.000 đồng, còn thừa 1.000 đồng.", False),
    ("num_07", "numbers_money_id", "Giảm giá 50% trâu hộ nghèo hâur luz xã.", False),
    ("num_08", "numbers_money_id", "Lãi suất ngân hàng zos 10,5% iz shông.", True),
    ("num_09", "numbers_money_id", "Shông 2026 luz jok muôx 1.005 lênhx nênhs.", False),
    ("num_10", "numbers_money_id", "Tổng cộng pêz triệu plâuz pua cxênhz đồng.", False),

    # 5. Time, Dates, License Plates & Symbols (10)
    ("sym_01", "time_date_plates", "Họp jok bắt đầu lúc 08:30 sáng mai.", True),
    ("sym_02", "time_date_plates", "Ủy ban xã đóng cửa lúc 16:45 chiều.", False),
    ("sym_03", "time_date_plates", "Hạn nộp hồ sơ zos ngày 15/12/2026.", True),
    ("sym_04", "time_date_plates", "Ngày sinh ghi trên giấy zos 20-11-1985.", False),
    ("sym_05", "time_date_plates", "Xe máy biển số 11A-123.45 vượt đèn đỏ.", True),
    ("sym_06", "time_date_plates", "Ô tô biển kiểm soát 11B1-456.78 chở quá tải.", False),
    ("sym_07", "time_date_plates", "Nhiệt độ thân nhiệt đo được 38,5°C.", False),
    ("sym_08", "time_date_plates", "Mời bà con ra (nhà văn hóa xóm) họp.", False),
    ("sym_09", "time_date_plates", "Đi thẳng 5 km rồi rẽ phải, mang theo 25 kg ngô.", False),
    ("sym_10", "time_date_plates", "Trời rét 4°C - 6°C, cần giữ ấm cho trẻ nhỏ.", False),

    # 6. Tech & Admin Acronyms (10)
    ("acr_01", "acronyms_tech", "Cài đặt VNeID mức 2 bằng CCCD gắn chip.", False),
    ("acr_02", "acronyms_tech", "Quét mã QR trên Zalo để nhận thông báo từ CAX.", False),
    ("acr_03", "acronyms_tech", "Không gửi mã OTP hoặc mật khẩu ATM qua SMS.", False),
    ("acr_04", "acronyms_tech", "Máy này dùng AI ngoại tuyến, không cần Wifi hay 4G.", False),
    ("acr_05", "acronyms_tech", "Đội CSGT kiểm tra bằng lái A1 và B2 tại UBND xã.", False),
    ("acr_06", "acronyms_tech", "Mang thẻ BHYT và sổ BHXH đến trạm y tế xã.", False),
    ("acr_07", "acronyms_tech", "Không bấm vào đường link lạ gửi qua Facebook.", False),
    ("acr_08", "acronyms_tech", "Bật GPS trên điện thoại để gửi vị trí cho đội cứu hộ.", False),
    ("acr_09", "acronyms_tech", "Lưu dữ liệu dự phòng vào USB và kiểm tra SĐT liên hệ.", False),
    ("acr_10", "acronyms_tech", "Tín hiệu 5G tại xã vùng cao hiện chưa ổn định.", False),

    # 7. Ultra-Short Spoken Conversational Turns (10)
    ("sht_01", "ultrashort_turns", "Nhoz jông.", False),
    ("sht_02", "ultrashort_turns", "Muk jông nar.", False),
    ("sht_03", "ultrashort_turns", "Uô tsâuk côx.", False),
    ("sht_04", "ultrashort_turns", "Tsik tâu lơưv.", False),
    ("sht_05", "ultrashort_turns", "Zos lơưv.", False),
    ("sht_06", "ultrashort_turns", "Plox oz tuk.", False),
    ("sht_07", "ultrashort_turns", "Cuz hênhr.", False),
    ("sht_08", "ultrashort_turns", "No hênhr.", False),
    ("sht_09", "ultrashort_turns", "Uô tiêr lơưv.", False),
    ("sht_10", "ultrashort_turns", "Đâux pêz tsơưx?", False),

    # 8. Long Multi-Sentence Paragraphs (10)
    ("lng_01", "long_paragraphs",
     "Nhoz jông pêx xênhv hâur luz jok. Hnuz no công an xã Nguyễn Huệ tuôx tuyên truyền về phòng cháy chữa cháy rừng. Hâur cheix ntux kruôr, pêx xênhv tuyệt đối tsik txhoz hlơưr têz hlơưr jôngr, tsik txhoz muôz tơưk muk hâur jôngr.", True),
    ("lng_02", "long_paragraphs",
     "Thov thông báo trâu tas nro têx chuôz zis hâur xóm pâuz. Sáng mai đúng bảy giờ ba mươi mời đại diện các hộ ra nhà văn hóa xóm họp bàn về làm căn cước công dân thiêz cài đặt VNeID. Thâuv muk nhớ mang theo giấy tờ tùy thân đầy đủ.", False),
    ("lng_03", "long_paragraphs",
     "Hiện nay trên mạng xã hội có rất nhiều đối tượng giả danh cán bộ công an gọi điện lừa đảo. Pêx xênhv tsuv cảnh giác cao độ, tuyệt đối tsik txhoz đọc mã OTP thiêz tsik txhoz chuyển tiền trâu người lạ. Thâuv pov chuyện bất thường tsuv báo ngay trâu công an xã.", False),
    ("lng_04", "long_paragraphs",
     "Têx hnuz sâuv no ntux no hênhr, nhiệt độ xuống rất thấp. Đề nghị pêx xênhv tsuv che chắn chuồng trại cov xơưx trâu tur nhux, dự trữ rơm khô thiêz thức ăn tinh. Không thả rông gia súc vào rừng những hôm trời sương muối.", False),
    ("lng_05", "long_paragraphs",
     "Gia đình côx mất oz tuk tur txir từ tối hôm qua tại khu vực cuối bản. Cán bộ công an xã đã tiếp nhận trình báo thiêz đang phối hợp với lực lượng dân quân đi tìm kiếm. Nếu có thông tin mới pêz sẽ gọi điện báo ngay trâu côx.", False),
    ("lng_06", "long_paragraphs",
     "Mê nhuôv bị sốt cao từ đêm qua, sáng nay đo được 38,5 độ thiêz có dấu hiệu mệt mỏi. Gia đình tsuv lau mát bằng nước ấm, cho uống nhiều nước thiêz đưa ngay xuống trạm y tế xã để bác sĩ khám. Không tự ý dùng lá rừng đắp lên người trẻ nhỏ.", False),
    ("lng_07", "long_paragraphs",
     "Pêx xênhv đaz uô hâux lưv nhoz xã khác trở về quê ăn Tết cần đến công an xã khai báo tạm trú. Thủ tục làm hoàn toàn miễn phí thiêz rất nhanh gọn. Việc khai báo đầy đủ giúp chính quyền đảm bảo an ninh trật tự cho toàn xóm.", False),
    ("lng_08", "long_paragraphs",
     "Khi điều khiển xe máy trên đường đèo dốc, pêx xênhv bắt buộc tsuv đội mũ bảo hiểm đạt chuẩn. Tuyệt đối không điều khiển phương tiện sau khi đã uống rượu bia, không chở quá hai người. Đi chậm, quan sát kỹ tại các khúc cua khuất tầm nhìn.", False),
    ("lng_09", "long_paragraphs",
     "Công an xã vận động pêx xênhv tự giác giao nộp các loại súng tự chế, súng kíp thiêz vật liệu nổ. Người tự giác giao nộp sẽ không bị xử phạt mà còn được biểu dương. Nếu cố tình cất giấu hoặc sử dụng trái phép sẽ bị xử lý nghiêm theo pháp luật.", False),
    ("lng_10", "long_paragraphs",
     "Cảm ơn pêx xênhv đã tích cực hợp tác cùng lực lượng công an xã trong thời gian qua. Chúc các hộ gia đình trong xóm luôn mạnh khỏe, đoàn kết thiêz phát triển kinh tế ngày càng khá giả. Nếu cần hỗ trợ bất cứ việc gì hãy liên hệ trực tiếp với chúng tôi.", False),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vits-model", type=str, default=str(VITS_DIR / "model.onnx"))
    ap.add_argument("--asr-dir", type=str, default=str(ASR_MVN_DIR))
    ap.add_argument("--decoding-method", type=str, default="greedy_search")
    ap.add_argument("--lm-path", type=str, default="")
    ap.add_argument("--lm-scale", type=float, default=0.15)
    ap.add_argument("--blank-penalty", type=float, default=0.0)
    ap.add_argument("--max-paths", type=int, default=4)
    ap.add_argument("--out-json", type=str, default=str(OUT_DIR / "deep_test_report.json"))
    ap.add_argument("--no-wavs", action="store_true")
    ap.add_argument("--short-speed", type=float, default=0.84)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WAV_DIR.mkdir(parents=True, exist_ok=True)

    vits_tokens = load_vits_tokens(VITS_DIR / "tokens.txt")
    print(f"[*] Loaded deployed VITS tokens.txt: {len(vits_tokens)} symbols")
    print(f"    VITS model: {args.vits_model}")

    # 1. Load VITS Piper TTS (exact Java params: length_scale=1.15, noise_scale=0.667, noise_scale_w=0.8)
    tts_cfg = sherpa_onnx.OfflineTtsConfig(
        model=sherpa_onnx.OfflineTtsModelConfig(
            vits=sherpa_onnx.OfflineTtsVitsModelConfig(
                model=str(args.vits_model),
                tokens=str(VITS_DIR / "tokens.txt"),
                data_dir="",
                noise_scale=0.667,
                noise_scale_w=0.8,
                length_scale=1.15,
            ),
            num_threads=4,
            provider="cpu",
        )
    )
    tts = sherpa_onnx.OfflineTts(tts_cfg)
    print(f"[✓] Loaded VITS TTS (sr={tts.sample_rate}Hz)")

    # 2. Load Hmong ASR
    asr_dir = Path(args.asr_dir)
    asr_kw = dict(
        tokens=str(asr_dir / "tokens.txt"),
        encoder=str(asr_dir / "encoder.int8.onnx"),
        decoder=str(asr_dir / "decoder.int8.onnx"),
        joiner=str(asr_dir / "joiner.int8.onnx"),
        num_threads=4,
        sample_rate=16000,
        feature_dim=80,
        decoding_method=args.decoding_method,
        max_active_paths=args.max_paths,
        blank_penalty=args.blank_penalty,
    )
    if args.lm_path:
        asr_kw["lm"] = args.lm_path
        asr_kw["lm_scale"] = args.lm_scale
    asr_mvn = sherpa_onnx.OnlineRecognizer.from_transducer(**asr_kw)
    print(f"[✓] Loaded Hmong ASR ({asr_dir.name}, method={args.decoding_method}, lm={bool(args.lm_path)}, bp={args.blank_penalty})")

    # 3. Load ESC-50 noise clips for outdoor playback noise test
    noise_wavs = []
    if ESC50_DIR.exists():
        for np_p in sorted(ESC50_DIR.glob("*.wav"))[:20]:
            nx, nsr = sf.read(str(np_p), dtype="float32", always_2d=True)
            noise_wavs.append(resample_to_16k(nx[:, 0], nsr))

    # 4. Run ALL 80 Deep Round-Trip Cases
    rows = []
    by_cat = defaultdict(list)
    oov_counter = Counter()
    acoustic_flags = []
    saved_wavs = []

    print(f"\n[*] Running 80-case Deep Round-Trip Stress Test (Android VITS TTS -> WAV -> Android ASR V4)...", flush=True)
    for idx, (cid, cat, text, save_wav) in enumerate(CASES):
        prep_nfd = prepare_text_java_exact(text)
        # Check OOV chars against deployed tokens.txt
        oov_chars = sorted({ch for ch in prep_nfd if ch not in vits_tokens})
        for ch in oov_chars:
            oov_counter[ch] += 1

        t0 = time.perf_counter()
        wc = len(prep_nfd.split())
        speed = args.short_speed if 0 < wc <= 3 else 1.0
        audio = tts.generate(prep_nfd, sid=0, speed=speed)
        tts_sec = time.perf_counter() - t0
        raw_samples = np.asarray(audio.samples, dtype=np.float32)
        sr = audio.sample_rate
        samples = pad_and_fade_wav(raw_samples, sr)
        dur = len(samples) / max(1, sr)
        tts_rtf = tts_sec / max(1e-6, dur)

        peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
        rms = float(np.sqrt(np.mean(samples ** 2))) if len(samples) else 0.0
        clipped = peak >= 0.995
        dead_audio = dur < 0.25 or rms < 0.005
        # Check trailing abrupt cut (last 20ms still loud > 0.15 RMS)
        tail_n = min(len(samples), int(0.02 * sr))
        tail_rms = float(np.sqrt(np.mean(samples[-tail_n:] ** 2))) if tail_n else 0.0
        abrupt_tail = tail_rms > 0.15

        if save_wav and not args.no_wavs:
            wp = WAV_DIR / f"{cid}_{cat}.wav"
            sf.write(str(wp), samples, sr)
            saved_wavs.append((cid, str(wp), text, unicodedata.normalize("NFC", prep_nfd)))

        wav16 = resample_to_16k(samples, sr)
        t1 = time.perf_counter()
        hyp = decode_asr_mvn(asr_mvn, wav16)
        asr_sec = time.perf_counter() - t1
        asr_rtf = asr_sec / max(1e-6, dur)

        ref_nfc = unicodedata.normalize("NFC", prep_nfd)
        cer, wer = cer_wer(ref_nfc, hyp)

        # Noise robustness check on first 20 representative cases (10dB and 5dB ESC-50)
        cer_10db = cer_5db = None
        if noise_wavs and idx < 25 and cat in ("pure_mvn_core", "police_playbook", "medical_emergency"):
            nw = noise_wavs[idx % len(noise_wavs)]
            if len(nw) < len(wav16):
                nw = np.tile(nw, (len(wav16) // len(nw)) + 1)[:len(wav16)]
            else:
                nw = nw[:len(wav16)]
            p_sig = float(np.mean(wav16 ** 2)) + 1e-10
            p_noi = float(np.mean(nw ** 2)) + 1e-10
            for snr_db, attr in ((10.0, "10"), (5.0, "5")):
                scale = math.sqrt(p_sig / (p_noi * (10.0 ** (snr_db / 10.0))))
                noisy = np.clip(wav16 + nw * scale, -0.99, 0.99).astype(np.float32)
                nhyp = decode_asr_mvn(asr_mvn, noisy)
                ncer, _ = cer_wer(ref_nfc, nhyp)
                if attr == "10":
                    cer_10db = round(ncer, 2)
                else:
                    cer_5db = round(ncer, 2)

        flags = []
        if oov_chars:
            flags.append(f"OOV={''.join(oov_chars)}")
        if clipped:
            flags.append(f"CLIP({peak:.3f})")
        if dead_audio:
            flags.append("DEAD_AUDIO")
        if abrupt_tail:
            flags.append(f"ABRUPT_TAIL({tail_rms:.2f})")
        if flags:
            acoustic_flags.append((cid, flags))

        rec = {
            "id": cid,
            "category": cat,
            "input_text": text,
            "verbalized_nfc": ref_nfc,
            "asr_hyp": hyp,
            "cer": round(cer, 2),
            "wer": round(wer, 2),
            "cer_10db": cer_10db,
            "cer_5db": cer_5db,
            "dur_s": round(dur, 2),
            "tts_rtf": round(tts_rtf, 4),
            "asr_rtf": round(asr_rtf, 4),
            "peak": round(peak, 3),
            "rms": round(rms, 4),
            "oov_chars": oov_chars,
            "flags": flags,
        }
        rows.append(rec)
        by_cat[cat].append(rec)

    # 5. Summary stats per category
    print("\n================ TTS -> ASR V4 DEEP STRESS TEST SUMMARY (80 CASES) ================")
    summary = {}
    for cat, items in by_cat.items():
        m_cer = sum(x["cer"] for x in items) / len(items)
        m_wer = sum(x["wer"] for x in items) / len(items)
        m_trtf = sum(x["tts_rtf"] for x in items) / len(items)
        m_artf = sum(x["asr_rtf"] for x in items) / len(items)
        oov_n = sum(1 for x in items if x["oov_chars"])
        summary[cat] = {
            "n": len(items),
            "mean_cer": round(m_cer, 2),
            "mean_wer": round(m_wer, 2),
            "tts_rtf": round(m_trtf, 4),
            "asr_rtf": round(m_artf, 4),
            "oov_cases": oov_n,
        }
        print(f"  {cat:20s} (n={len(items):2d}): CER={m_cer:5.2f}% | WER={m_wer:5.2f}% | TTS_RTF={m_trtf:.4f} | ASR_RTF={m_artf:.4f} | OOV_cases={oov_n}")

    overall_cer = sum(x["cer"] for x in rows) / len(rows)
    overall_wer = sum(x["wer"] for x in rows) / len(rows)
    n10 = [x["cer_10db"] for x in rows if x["cer_10db"] is not None]
    n5 = [x["cer_5db"] for x in rows if x["cer_5db"] is not None]
    print(f"\n  OVERALL (n={len(rows)}): CER={overall_cer:.2f}% | WER={overall_wer:.2f}% | "
          f"OOV_chars={dict(oov_counter)} | Flags={len(acoustic_flags)}")
    if n10:
        print(f"  NOISE ROUND-TRIP (n={len(n10)}): Clean CER={sum(x['cer'] for x in rows if x['cer_10db'] is not None)/len(n10):.2f}% -> "
              f"SNR10dB CER={sum(n10)/len(n10):.2f}% -> SNR5dB CER={sum(n5)/len(n5):.2f}%")

    # Print worst 15 cases for inspection
    print("\n--- WORST 15 CASES (BY CER) ---")
    for r in sorted(rows, key=lambda x: x["cer"], reverse=True)[:15]:
        print(f"  [{r['id']}] CER={r['cer']:5.1f}% WER={r['wer']:5.1f}% flags={r['flags']}")
        print(f"    IN  : {r['input_text']}")
        print(f"    VERB: {r['verbalized_nfc']}")
        print(f"    HYP : {r['asr_hyp']}")

    # 6. Deployed Vietnamese ASR (zipformer_vi) sanity load & check
    vi_asr_status = {}
    try:
        asr_vi = sherpa_onnx.OfflineRecognizer.from_transducer(
            tokens=str(ASR_VI_DIR / "tokens.txt"),
            encoder=str(ASR_VI_DIR / "encoder.int8.onnx"),
            decoder=str(ASR_VI_DIR / "decoder.onnx"),
            joiner=str(ASR_VI_DIR / "joiner.int8.onnx"),
            num_threads=4,
            sample_rate=16000,
            feature_dim=80,
            decoding_method="greedy_search",
        )
        vi_asr_status["loaded"] = True
        # Test VI ASR on any Vietnamese audio samples if available via Windows SAPI or repo
        print("\n[✓] Loaded deployed Android Vietnamese ASR (zipformer_vi OfflineRecognizer)")
    except Exception as e:
        vi_asr_status["loaded"] = False
        vi_asr_status["error"] = str(e)
        print(f"\n[!] Failed to load deployed Vietnamese ASR: {e}")

    report = {
        "overall": {
            "n": len(rows),
            "mean_cer": round(overall_cer, 2),
            "mean_wer": round(overall_wer, 2),
            "noise_10db_cer": round(sum(n10) / len(n10), 2) if n10 else None,
            "noise_5db_cer": round(sum(n5) / len(n5), 2) if n5 else None,
            "oov_char_counts": dict(oov_counter),
            "acoustic_flag_count": len(acoustic_flags),
            "vi_asr_status": vi_asr_status,
        },
        "by_category": summary,
        "saved_wavs": [{"id": a, "path": b, "input": c, "verbalized": d} for a, b, c, d in saved_wavs],
        "cases": rows,
    }
    out_p = Path(args.out_json)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[✓] Saved full report -> {out_p}")
    print(f"[✓] Exported {len(saved_wavs)} WAV samples for ear review -> {WAV_DIR}")


if __name__ == "__main__":
    main()
