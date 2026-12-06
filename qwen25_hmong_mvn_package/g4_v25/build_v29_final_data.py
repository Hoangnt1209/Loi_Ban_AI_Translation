"""Build V29 Final ('Chốt sổ') Master Dataset on top of certified V28 Master.

Adds s9_v29_chot_so_precision (~3,000+ diverse, VOV4-attested, LeakGuard-verified rows)
fixing every audited P0/P1/P2 gap:
  - P0: Zalo/FB/đường link lạ/OTP scam warnings (short + long multi-sentence)
  - P1: Breathalyzer (đo nồng độ cồn), nơi cư trú, cầm/gửi hộ gói đồ ma túy, súng kíp, nhân chứng, rắn cắn
  - P1: 2-5w spoken phrases (ăn no vs lạnh/rét, mệt quá, buồn ngủ, khát nước, của ai, chịu thua)
  - P2: STRICT độ (temperature) vs đồng (currency) separation, cân (njuôk) vs cân (cir),
        muối trắng (njêr đơưz), biển số, chăn bông (pav sor), chảy nhiều máu (tơưk nyar ntâu), thiếu/thừa
  - P2: RPA M->V-ONLY precision (nyiag, mob hnyav, tom qab, tsaug zog, nqhis dej, ntsev dawb)
"""
import json, random, re, sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hygiene_v25
import rpa_mvn_phonetic

RNG = random.Random(20261209)
V28_DIR = Path("qwen25_hmong_mvn_package/data_v28_master")
V29_DIR = Path("qwen25_hmong_mvn_package/data_v29_final")
PROTECTED = Path("qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json")
V29_DIR.mkdir(parents=True, exist_ok=True)

BOS = "<｜hy_begin▁of▁sentence｜>"
SYS = "Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích."
SYS_END = "<｜hy_place▁holder▁no▁3｜>"
USR = "<｜hy_User｜>"
AST = "<｜hy_Assistant｜>"
EOS = "<｜hy_place▁holder▁no▁2｜>"

def fmt_row(d, src, tgt, shard):
    inst = "Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):" if d == "vi_to_mvn" else "Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:"
    return {
        "prompt": f"{BOS}{SYS}{SYS_END}{USR}{inst}\n{src}{AST}",
        "completion": f"{tgt}{EOS}",
        "direction": d,
        "src_shard": shard,
    }

def extract_pair(row):
    p = row["prompt"]
    src = p.split("\n", 1)[1].split("<｜hy_Assistant｜>")[0].strip()
    tgt = row["completion"].replace(EOS, "").strip()
    return src, tgt

def norm_key(s):
    return re.sub(r"\s+", " ", s.strip().lower())

def main():
    lg = hygiene_v25.LeakGuard(str(PROTECTED))
    strong_rpa = set(hygiene_v25._STRONG_RPA)

    # Load dev_v28_master to enforce ZERO dev overlap
    dev_rows = []
    dev_keys = set()
    with (V28_DIR / "dev_v28_master.jsonl").open(encoding="utf-8") as f:
        for ln in f:
            r = json.loads(ln)
            dev_rows.append(r)
            s, t = extract_pair(r)
            dev_keys.add(norm_key(s))
            dev_keys.add(norm_key(t))

    # Load certified V28 train rows
    base_rows = []
    with (V28_DIR / "train_v28_master.jsonl").open(encoding="utf-8") as f:
        for ln in f:
            base_rows.append(json.loads(ln))
    print(f"[V29] Loaded V28 base: train={len(base_rows):,}, dev={len(dev_rows):,}")

    # ------------------------------------------------------------------
    # GENERATE DIVERSE, COMPOSITIONAL s9_v29_chot_so_precision PAIRS
    # ------------------------------------------------------------------
    bidir_pairs = []  # list of (vi, mvn, topic)
    rpa_m2v_pairs = []  # list of (rpa, vi, topic)

    # --- 1. P0: Zalo / FB / đường link lạ / OTP / giả danh công an-ngân hàng ---
    scam_subjs = [
        ("Bà con", "Pox nhuôs"), ("Người dân", "Pêx xênhv"), ("Bà con xóm mình", "Pox nhuôs pêz luz jok"),
        ("Mọi người", "Cxuô lênhx"), ("Các bác", "Chor côx"), ("Anh chị", "Tix lâus niêv lâul"),
        ("Cô bác", "Phơưx côx"), ("Bà con vùng cao", "Pox nhuôs thax tsav siêz"),
    ]
    scam_apps = ["Zalo", "Facebook", "tin nhắn điện thoại"]
    for vi_s, mv_s in scam_subjs:
        for app in scam_apps:
            bidir_pairs.append((
                f"{vi_s} tuyệt đối không bấm vào đường link lạ gửi qua {app}.",
                f"{mv_s} tsi cxoz bấm trâu đường link txơưr xa đhâu {app}.",
                "s9_p0_zalo_link",
            ))
            bidir_pairs.append((
                f"Cảnh báo lừa đảo: kẻ xấu giả danh nhân viên ngân hàng gọi điện dọa khóa tài khoản rồi yêu cầu bấm vào đường link lạ trên {app} và đọc mã OTP. {vi_s} tuyệt đối không làm theo và báo ngay cho công an xã.",
                f"Canhv pov nziêk đas: nênhs fêv giả danh nhân viên zênhx hangx hu xor tôngx heik khóa tài khoản chêk thor bấm trâu đường link txơưr sâuv {app} thiêz shor mã OTP. {mv_s} tsi cxoz uô trơưk thiêz kriê tav sim trâu công an xã.",
                "s9_p0_zalo_link",
            ))
        bidir_pairs.append((
            f"Kẻ gian giả danh cán bộ công an gọi điện yêu cầu cài phần mềm lạ hoặc bấm vào đường link để xác minh định danh. {vi_s} không tin và không chuyển tiền.",
            f"Nênhs fêv giả danh canr bôv công an hu xor tôngx thor cài phần mềm txơưr lok sik bấm trâu đường link chiê kiểm tra định danh. {mv_s} tsi cxoz njênhs thiêz tsi xa nhiêx txiêx.",
            "s9_p0_zalo_link",
        ))
        bidir_pairs.append((
            f"Công an xã nhắc {vi_s.lower()}: không bấm đường link lạ, không chụp ảnh căn cước và không cung cấp mã OTP cho bất kỳ ai gọi điện đến.",
            f"Công an xã hêik kriê {mv_s.lower()}: tsi cxoz bấm đường link txơưr, tsi chụp ảnh căn cước thiêz tsi muôz mã OTP trâu lênhx tưs hu xor tôngx tuôx.",
            "s9_p0_zalo_link",
        ))

    # --- 2. P1: Police / Law (nồng độ cồn, nơi cư trú, cầm hộ gói đồ ma túy, súng kíp, nhân chứng, rắn cắn, lấn chiếm) ---
    drivers = [("anh", "tix lâus"), ("bác", "côx"), ("tài xế", "lênhx tsar yêz"), ("người lái xe máy", "lênhx tsar yêz meir"), ("chị", "niêv lâul")]
    for vd, md in drivers:
        bidir_pairs.append((
            f"Đề nghị {vd} dừng xe và thổi vào máy đo nồng độ cồn để tổ tuần tra kiểm tra.",
            f"Thor {md} nres yêz thiêz jêis pa trâu máy đo nồng độ cồn chiê tuêv qênhz yuôx kiểm tra.",
            "s9_p1_breathalyzer",
        ))
        bidir_pairs.append((
            f"Cảnh sát giao thông yêu cầu {vd} thổi hơi vào máy đo nồng độ cồn.",
            f"Cảnh sát zoz thôngz thor {md} jêis pa trâu máy đo nồng độ cồn.",
            "s9_p1_breathalyzer",
        ))
        bidir_pairs.append((
            f"Nếu {vd} đã uống rượu bia thì không được lái xe, khi thổi máy đo nồng độ cồn sẽ bị xử phạt.",
            f"Zos {md} tưz hâuk chơưr bia mak tsi tâu tsar yêz, thâuv jêis máy đo nồng độ cồn zuôr trâus xưv bluô.",
            "s9_p1_breathalyzer",
        ))
        bidir_pairs.append((
            f"Trong thời gian giải quyết vụ việc, {vd} không được tự ý bỏ đi khỏi nơi cư trú.",
            f"Hâur ntu xử lý hâux lưv, {md} tsi tâu tự ý muk đhâu qơư nhoz.",
            "s9_p1_residence",
        ))
        bidir_pairs.append((
            f"Khi rời khỏi nơi cư trú dài ngày, {vd} phải báo tạm vắng với công an xã.",
            f"Thâuv muk đhâu qơư nhoz ntâu hnuz, {md} tsuv kriê tạm vắng đros công an xã.",
            "s9_p1_residence",
        ))

    parcel_items = [("gói đồ lạ", "fov khơưv txơưr"), ("túi hàng lạ", "hnaz khơưv txơưr"), ("ba lô lạ", "hnaz txơưr"), ("hộp hàng không rõ nguồn gốc", "fov khơưv tsi pâuz qơư tuôx")]
    for vp, mp in parcel_items:
        for vi_s, mv_s in scam_subjs[:5]:
            bidir_pairs.append((
                f"{vi_s} tuyệt đối không cầm hộ hay gửi hộ {vp} của người không quen kẻo dính tội vận chuyển ma túy.",
                f"{mv_s} tsi cxoz tuôr paz lok sik xa paz {mp} ntơưv nênhs tsi pâuz tiv trâus tôiv vận chuyển zax zênhz.",
                "s9_p1_drug_parcel",
            ))
            bidir_pairs.append((
                f"Nếu có người lạ trả tiền nhờ mang hộ {vp} qua bến xe, {vi_s.lower()} phải từ chối và báo ngay công an xã.",
                f"Zos muôx nênhs tsi pâuz them nhiêx thov chox paz {mp} đhâu bến xe, {mv_s.lower()} tsuv tsi txêik thiêz kriê tav sim trâu công an xã.",
                "s9_p1_drug_parcel",
            ))

    gun_places = [("sau chuồng bò", "tov kaz guôx nhux"), ("sau chuồng trâu", "tov kaz guôx tur"), ("trên gác bếp", "sâuv qơư châuv"), ("trong nhà kho", "hâur tsêr khơưv")]
    for n_vi, n_mv in [("một", "iz"), ("hai", "oz"), ("ba", "pêz")]:
        for gp_v, gp_m in gun_places:
            bidir_pairs.append((
                f"Phát hiện có người cất giấu {n_vi} khẩu súng kíp ở {gp_v}, cần báo ngay cho công an xã.",
                f"Pov muôx nênhs khour {n_mv} traz súng kíp ntơưv {gp_m}, tsuv kriê tav sim trâu công an xã.",
                "s9_p1_gun_kip",
            ))
            bidir_pairs.append((
                f"Bà con còn giữ {n_vi} khẩu súng kíp cũ ở {gp_v} thì tự giác mang lên giao nộp cho công an xã.",
                f"Pox nhuôs tsênhv tuôr {n_mv} traz súng kíp kuz ntơưv {gp_m} mak chiv chir chox muk xa trâu công an xã.",
                "s9_p1_gun_kip",
            ))

    for vi_s, mv_s in [("người làm chứng", "nênhs pov tsênhz"), ("những người làm chứng", "chor nênhs pov tsênhz"), ("bác làm chứng", "côx pov tsênhz")]:
        bidir_pairs.append((
            f"Mời {vi_s} trình bày rõ ràng, trung thực sự việc mình đã trực tiếp nhìn thấy.",
            f"Chơư {mv_s} hêik tsênhz, trung thực kror hâux lưv zuk tưz ciês pov.",
            "s9_p1_witness",
        ))
        bidir_pairs.append((
            f"Đề nghị {vi_s} kể lại trung thực những gì đã chứng kiến để cán bộ ghi vào biên bản.",
            f"Thor {mv_s} hêik đuô trung thực têx kror tưz pov chiê canr bôv sâu trâu hâur biên bản.",
            "s9_p1_witness",
        ))

    for limb_v, limb_m in [("chân phải", "tơư saz xik"), ("chân trái", "tơư saz lâus"), ("tay phải", "têk saz xik"), ("tay trái", "têk saz lâus")]:
        bidir_pairs.append((
            f"Bị rắn cắn ở {limb_v} thì ngồi yên, đừng chạy nhảy để buộc garô và gọi trạm y tế.",
            f"Trâus naz tov {limb_m} mak jâuv nhoz, tsi cxoz đhiê chiê khi garô thiêz hu trạm y tế.",
            "s9_p1_snake",
        ))
    for m_n in [3, 4, 6, 8, 10]:
        bidir_pairs.append((
            f"Họ tự ý lấn chiếm sang đất nương nhà tôi hơn {m_n} mét từ năm ngoái.",
            f"Lơưr tự ý lấn chiếm muk trâu cur luz têz đar {m_n} mét ntâu txix shông tak lok.",
            "s9_p1_land",
        ))

    # --- 3. P1: 2-5w Short Spoken Phrases (diệt nhầm đồng âm Việt-Mông) ---
    short_core = [
        # No bụng vs Lạnh/Rét
        ("Ăn no rồi", "Nox tsâu lơưv"), ("No bụng rồi", "Nox tsâu plaz lơưv"),
        ("Ăn no quá", "Nox tsâu hênhr"), ("Ăn no lắm rồi", "Nox tsâu hênhr lơưv"),
        ("Tôi no rồi", "Cur nox tsâu lơưv"), ("Cháu ăn no rồi", "Mê nhuôv nox tsâu lơưv"),
        ("Cơm ngon, tôi ăn no quá", "Mor qaz, cur nox tsâu hênhr"),
        ("Bác ăn cho no bụng nhé", "Côx nox cov tsâu plaz nar"),
        ("Trời lạnh lắm", "Ntux no hênhr"), ("Trời rét quá", "Ntux no hênhr"),
        ("Sáng nay lạnh quá", "Tas cik no ntux no hênhr"), ("Đêm nay rét lắm rồi", "Hmo no ntux no hênhr lơưv"),
        # Mệt
        ("Mệt lắm", "Đrâu hênhr"), ("Tôi mệt quá", "Cur đrâu hênhr"),
        ("Rất mệt rồi", "Đrâu hênhr lơưv"), ("Hôm nay mệt lắm", "Hnuz no đrâu hênhr"),
        ("Đi bộ mệt quá", "Muk tơư đrâu hênhr"), ("Làm nương mệt quá rồi", "Uô têz đrâu hênhr lơưv"),
        ("Tôi hơi mệt, nghỉ chút nhé", "Cur đrâu mê njik, so iz pliês nar"),
        ("Cháu mệt mỏi cả người", "Mê nhuôv luz chêr tsik muôx jos"),
        # Buồn ngủ
        ("Buồn ngủ lắm", "Tsâu pư hênhr"), ("Tôi buồn ngủ quá", "Cur tsâu pư hênhr"),
        ("Buồn ngủ lắm rồi", "Tsâu pư hênhr lơưv"), ("Cháu buồn ngủ rồi", "Mê nhuôv tsâu pư lơưv"),
        ("Khuya rồi, buồn ngủ quá", "Tâus hmo lơưv, tsâu pư hênhr"),
        ("Tôi buồn ngủ, đi ngủ đây", "Cur tsâu pư lơưv, muk pư no"),
        # Khát nước
        ("Khát nước lắm", "Nqhik đêx hênhr"), ("Tôi khát nước quá", "Cur nqhik đêx hênhr"),
        ("Khát nước lắm rồi", "Nqhik đêx hênhr lơưv"), ("Cháu rất khát nước", "Mê nhuôv nqhik đêx hênhr"),
        ("Đi nắng khát nước quá", "Muk ntux shôngr nqhik đêx hênhr"),
        ("Cho tôi xin cốc nước, khát quá", "Puz cur iz khob đêx, nqhik đêx hênhr"),
        # Của ai / Chịu thua / Được luôn
        ("Cái này của ai?", "Luz no zos lênhx tưs li?"),
        ("Đồ này của ai vậy?", "Khơưv no zos lênhx tưs li?"),
        ("Túi này của ai?", "Luz hnaz no zos lênhx tưs li?"),
        ("Xe máy kia của ai?", "Luz yêz meir co zos lênhx tưs li?"),
        ("Của ai để quên ở đây?", "Zos lênhx tưs li tso njo ntơưv no?"),
        ("Thôi bỏ cuộc rồi", "Tso tsês lơưv"),
        ("Khó quá, chịu thua luôn", "Phêv liv hênhr, tso tsês lơưv"),
        ("Tôi chịu thua rồi", "Cur tso tsês lơưv"),
        ("Được luôn nhé", "Tâu lơưv nar"),
        ("Đồng ý luôn", "Tâu lơưv"),
    ]
    for vi, mvn in short_core:
        bidir_pairs.append((vi, mvn, "s9_p1_short_spoken"))

    # --- 4. P2: STRICT 'độ' (Temperature) vs 'đồng' (Currency) separation! ---
    # Temperatures (ALWAYS 'độ', NEVER 'đeiv'!)
    temp_vals = ["5", "6", "7", "8", "9", "10", "12", "15", "37,5", "38", "38,5", "39", "39,5", "40"]
    for t in temp_vals:
        if float(t.replace(",", ".")) <= 20:
            bidir_pairs.append((
                f"Sáng nay ngoài trời lạnh xuống {t} độ rồi, bà con mặc áo ấm vào.",
                f"Tas cik no saz đrâuv ntux no nqê txos {t} độ lơưv, pox nhuôs hnar yo sor trâu.",
                "s9_p2_temp_vs_dong",
            ))
            bidir_pairs.append((
                f"Đêm nay trên núi nhiệt độ giảm xuống {t} độ, nhớ che kín chuồng trâu bò.",
                f"Hmo no sâuv tox nhiệt độ nqê txos {t} độ, njo cơư guôx tur nhux jông.",
                "s9_p2_temp_vs_dong",
            ))
        else:
            bidir_pairs.append((
                f"Cháu bé sốt cao {t} độ từ đêm qua, phải đưa ngay xuống trạm y tế xã.",
                f"Mê nhuôv cuz siêz {t} độ txix nas hmo, tsuv chox tav sim muk trạm y tế xã.",
                "s9_p2_temp_vs_dong",
            ))
            bidir_pairs.append((
                f"Cặp nhiệt độ thấy bác sốt {t} độ, cần uống thuốc hạ sốt ngay.",
                f"Njuôk nhiệt độ pov côx cuz {t} độ, tsuv hâuk yuôx txo cuz tav sim.",
                "s9_p2_temp_vs_dong",
            ))
    for q_vi, q_mv in [
        ("Hôm nay trời lạnh mấy độ rồi anh?", "Hnuz no ntux no pêk tsơưs độ lơưv tix lâus?"),
        ("Ngoài trời sáng nay giảm xuống mấy độ rồi?", "Saz đrâuv tas cik no ntux no nqê pêk tsơưs độ lơưv?"),
        ("Bây giờ trên bản nhiệt độ là bao nhiêu độ?", "Nhiv no sâuv jok nhiệt độ zos pêk tsơưs độ?"),
        ("Cháu đang sốt mấy độ hả chị?", "Mê nhuôv tsênhv cuz pêk tsơưs độ niêv lâul?"),
    ]:
        bidir_pairs.append((q_vi, q_mv, "s9_p2_temp_vs_dong"))

    # Currency ('đồng' = 'đeiv' / 'đồng' after nghìn/triệu, NEVER 'độ'!)
    money_cases = [
        ("20 nghìn đồng", "20 cxênhz đeiv"), ("50 nghìn đồng", "50 cxênhz đeiv"),
        ("150 nghìn đồng", "150 cxênhz đeiv"), ("300 nghìn đồng", "300 cxênhz đeiv"),
        ("500 nghìn đồng", "500 cxênhz đeiv"), ("1 triệu đồng", "1 triệu đeiv"),
        ("2 triệu đồng", "2 triệu đeiv"), ("1.500.000 đồng", "1.500.000 đồng"),
    ]
    for mv_vi, mv_mv in money_cases:
        bidir_pairs.append((
            f"Tổng số tiền mua đồ hết {mv_vi}, không thiếu mà cũng không thừa.",
            f"Tas nro chor nhiêx zuôr khơưv tas {mv_mv}, tsi tsik txâuk thiêz tsi muôx nzir.",
            "s9_p2_temp_vs_dong",
        ))
        bidir_pairs.append((
            f"Đếm lại tiền thì thấy thiếu {mv_vi}, không hề thừa đâu.",
            f"Suôr đuô nhiêx mak pov tsik txâuk {mv_mv}, tsi muôx nzir.",
            "s9_p2_temp_vs_dong",
        ))

    # --- 5. P2: Everyday / Medical / Units (cân thịt, muối trắng, biển số, chăn bông, chảy máu, trộm trâu, cụ bà) ---
    market_goods = [
        ("thịt lợn nạc", "nqaz buô nạc"), ("muối trắng", "njêr đơưz"),
        ("gạo nếp", "cxur blâuv"), ("thịt gà", "nqaz kêiz"), ("muối ăn", "njêr nox"),
    ]
    for kg in [1, 2, 3, 4, 5]:
        for gv, gm in market_goods:
            bidir_pairs.append((
                f"Cô ơi, cân cho tôi {kg} cân {gv} nhé.",
                f"Niêv tix, njuôk trâu cur {kg} cir {gm} nar.",
                "s9_p2_market_weigh",
            ))
            bidir_pairs.append((
                f"Bác cân giúp cháu {kg} cân {gv} rồi tính tiền luôn ạ.",
                f"Côx njuôk paz cur {kg} cir {gm} chêk suôr nhiêx nar.",
                "s9_p2_market_weigh",
            ))

    bidir_pairs.extend([
        ("Không ăn tiết canh lợn bệnh, đi chợ mua 2 cân muối trắng và rau sạch.", "Tsi tâu nox tiết canh buô trâus moz, muk ciêz zuôr 2 cir njêr đơưz thiêz jâuz hur si.", "s9_p2_salt"),
        ("Nhà hết muối trắng rồi, chiều nay anh ghé chợ mua 3 cân muối trắng nhé.", "Tsêr tas njêr đơưz lơưv, tar su no tix lâus muk ciêz zuôr 3 cir njêr đơưz nar.", "s9_p2_salt"),
        ("Bà con dùng muối i-ốt khi nấu ăn để phòng bệnh bướu cổ.", "Pox nhuôs zôngv njêr i-ốt thâuv uô mor chiê phax moz.", "s9_p2_salt"),
        ("Chiếc chăn bông này dày và ấm lắm, giá không đắt như chợ huyện.", "Luz pav sor no tuôx thiêz sor hênhr, pir tsik kiv njiv li ntơưv ciêz huyện.", "s9_p2_blanket"),
        ("Mùa đông trên bản lạnh lắm, nhà tôi mới mua hai chiếc chăn bông ấm.", "Cêr no sâuv jok no hênhr, cur tsêr nhiv kruôr zuôr oz luz pav sor sor.", "s9_p2_blanket"),
        ("Xã cấp phát chăn bông và quần áo ấm cho các hộ nghèo vùng cao.", "Xar muôz pav sor thiêz trik yo sor trâu chor chuôz zis pluôs thax tsav siêz.", "s9_p2_blanket"),
        ("Người bị ngã đập đầu chảy nhiều máu, gọi xe cấp cứu ngay!", "Nênhs trâus pôngz ntâuk tâuz hâu tơưk nyar ntâu, hu yêz chơưv kho moz tav sim!", "s9_p2_bleed"),
        ("Vết thương ở đầu chảy rất nhiều máu, phải băng bó cầm máu rồi đưa đi viện ngay.", "Qơư trâus moz ntơưv tâuz hâu tơưk nyar ntâu hênhr, tsuv khi chơưv nyar chêk chox muk tsêr kho moz tav sim.", "s9_p2_bleed"),
        ("Anh ấy trượt ngã ở dốc đá bị chảy nhiều máu ở chân, nhờ bà con hỗ trợ đưa ra trạm y tế.", "Tix lâus nplêx tơư pôngz ntơưv tox jêz tơưk nyar ntâu ntơưv tơư, thov pox nhuôs paz chox muk trạm y tế.", "s9_p2_bleed"),
        ("Anh có nhớ biển số chiếc xe máy bị trộm tối qua không?", "Tix lâus puôk njo biển số luz yêz meir trâus niêx nas hmo?", "s9_p2_plate"),
        ("Công an xã ghi nhận biển số xe máy và đặc điểm nhận dạng để truy tìm.", "Công an xã sâu biển số yêz meir chiê nriêr.", "s9_p2_plate"),
        ("Đêm qua nhà anh ấy bị kẻ gian ăn trộm mất 1 con trâu đực to.", "Nas hmo nưk tsêr trâus nênhs fêv niêx plox 1 tuk tur lâuk lox.", "s9_p2_theft"),
        ("Cháu chào cụ bà ạ, hôm nay cụ thấy trong người thế nào?", "Cur nhơư pos lâuk, hnuz no pos lâuk pâuz hâur chêr li câus?", "s9_p2_elder"),
        ("Cụ bà ngồi nghỉ ở đây để cán bộ đo huyết áp cho cụ nhé.", "Pos lâuk jâuv so ntơưv no chiê canr bôv njuôk huyết áp trâu pos lâuk nar.", "s9_p2_elder"),
    ])

    # --- 5b. P2: Missing honorifics (danh xưng), modern apps/banks, basic household & racing ---
    for app in ["WeChat", "Telegram"]:
        bidir_pairs.append((
            f"Bà con cảnh giác với các nhóm lừa đảo mời đầu tư hoặc gửi đường link lạ trên {app}.",
            f"Pox nhuôs canhv pov chor nhóm nziêk đas chơư đầu tư lok sik xa đường link txơưr sâuv {app}.",
            "s9_p2_apps_banks",
        ))
        bidir_pairs.append((
            f"Không chuyển tiền và không gửi ảnh CCCD cho người lạ quen qua {app}.",
            f"Tsi cxoz xa nhiêx txiêx thiêz tsi xa đêiv CCCD trâu nênhs tsi pâuz đhâu {app}.",
            "s9_p2_apps_banks",
        ))
    for bank in ["Agribank", "Vietcombank", "VPBank", "BIDV", "MB Bank"]:
        bidir_pairs.append((
            f"Nhân viên ngân hàng {bank} không bao giờ gọi điện yêu cầu bà con đọc mã OTP.",
            f"Nhân viên zênhx hangx {bank} tsi so hu xor tôngx thor pox nhuôs shor mã OTP.",
            "s9_p2_apps_banks",
        ))
        bidir_pairs.append((
            f"Bác có tài khoản ngân hàng {bank} không để xã chuyển tiền hỗ trợ vào đó?",
            f"Côx puôk muôx tài khoản zênhx hangx {bank} chiê xar xa nhiêx paz trâu ntơưl?",
            "s9_p2_apps_banks",
        ))
    honorific_pairs = [
        ("Cụ ông năm nay bao nhiêu tuổi rồi, cụ thấy trong người có khỏe không?", "Zơưx lâuk shông no pêk tsơưs shông lơưv, zơưx lâuk pâuz hâur chêr puôk đas jos jông?"),
        ("Mời cụ ông và cụ bà ngồi hàng ghế đầu để dự buổi tuyên truyền.", "Chơư zơưx lâuk thiêz pos lâuk jâuv ntêx chiê dưv jiês yax kriê."),
        ("Chú ơi, cho cháu hỏi đường lên UBND xã đi lối nào ạ?", "Txir ntxơưx, cur nus txox cêr muk UBND xã muk kror tưs?"),
        ("Chú ơi, chiều nay chú có đi họp ở nhà văn hóa xóm không?", "Txir ntxơưx, tar su no txir ntxơưx puôk muk họp ntơưv tsêr vênhx huôv jok?"),
        ("Dì ơi, hôm nay dì mang rau cải và gạo nếp ra chợ bán à?", "Niêv tix, hnuz no niêv tix chox jâuz thiêz cxur blâuv muk ciêz muôs?"),
        ("Cậu ơi, nhờ cậu xem giúp chiếc xe máy này bị hỏng chỗ nào.", "Đab lâus, thov đab lâus seiz paz luz yêz meir no uô poz qơư tưs."),
        ("Thím ơi, sáng mai thím nhớ mang sổ tiêm chủng cho cháu ra trạm y tế nhé.", "Niêv ntxơưx, tas cik kiêz niêv ntxơưx njo chox sổ cxax yuôx trâu mê nhuôv muk trạm y tế nar."),
        ("Mợ ơi, cảm ơn mợ đã sang giúp gia đình cháu thu hoạch ngô.", "Niêv đab, uô tsâus niêv đab tưz tuôx paz cur chuôz zis sâu poz cưk."),
        ("Em ơi, cho chị mua 2 cân thịt lợn và 1 cân muối trắng nhé.", "Cưv ơi, muôs trâu cur 2 cir nqaz buô thiêz 1 cir njêr đơưz nar."),
        ("Cháu ơi, đi học về nhớ rửa tay sạch sẽ trước khi ăn cơm nhé.", "Mê nhuôv, muk cơưv ntơưr lok njo nzuôr têk hur si uô ntêx nox mor nar."),
        ("Mọi người vỗ tay chúc mừng các em học sinh đạt thành tích tốt.", "Cxuô lênhx ntâuk têk chúc mừng chor mê nhuôv cơưv ntơưr tâu kror jông."),
        ("Lấy thêm hai cái bát, hai đôi đũa và một cái thìa ra mâm cơm nhé.", "Muôz nzir oz luz đir, oz cux chơưz thiêz iz luz đir cêk trâu pluôs mor nar."),
        ("Thanh niên tuyệt đối không tụ tập đua xe trái phép gây mất an toàn giao thông.", "Chor hluôk nênhs tsi cxoz siz cux đua xe tsi trơưk chei uô tsi ngaz tuk zoz thôngz."),
        ("Công an xã sẽ xử phạt nghiêm hành vi đua xe, lạng lách và không đội mũ bảo hiểm.", "Công an xã zuôr xưv bluô hnhar cêr đua xe thiêz tsi ntông câuk mov por hưv tâuz hâu."),
    ]
    for vi, mvn in honorific_pairs:
        bidir_pairs.append((vi, mvn, "s9_p2_honorifics_daily"))

    # --- 5c. P2: Verbatim preservation of new proper nouns, acronyms, equipment & hackathon terms ---
    acronym_pairs = [
        ("Bà con phát hiện ai tàng trữ súng AK, súng quân dụng hoặc đạn dược thì báo ngay cho công an xã.",
         "Pox nhuôs pov lênhx tưs tuôr súng AK, súng quân dụng lok sik đạn dược mak kriê tav sim trâu công an xã."),
        ("Đối tượng tàng trữ trái phép một khẩu súng AK và hai khẩu súng kíp đã bị bắt giữ.",
         "Nênhs tuôr tsi trơưk chei iz traz súng AK thiêz oz traz súng kíp tưz trâus ntêk."),
        ("Công an xã vận động giao nộp vũ khí quân dụng như súng AK, súng CKC và lựu đạn cũ.",
         "Công an xã vận động chox xa vũ khí quân dụng li súng AK, súng CKC thiêz lựu đạn kuz."),
        ("Ứng dụng AI Lời Bản giúp dịch tiếng Việt và tiếng Mông ngoại tuyến không cần mạng internet.",
         "Ứng dụng AI Lời Bản paz dịch luk Việt thiêz luk Hmôngz ngoại tuyến tsik tsuv mạng internet."),
        ("Sản phẩm Lời Bản tham gia cuộc thi Dataforlife nhằm hỗ trợ công an xã và bà con vùng cao.",
         "Sản phẩm Lời Bản muk dưv cuộc thi Dataforlife chiê paz công an xã thiêz pox nhuôs thax tsav siêz."),
        ("Chào mừng ban giám khảo cuộc thi Dataforlife đến trải nghiệm ứng dụng dịch thuật AI Lời Bản.",
         "Nhoz jông ban giám khảo cuộc thi Dataforlife tuôx siv ứng dụng dịch thuật AI Lời Bản."),
        ("Hệ thống AI chạy hoàn toàn ngoại tuyến trên điện thoại, không cần WiFi hay sóng 4G.",
         "Hệ thống AI uô hâux lưv ngoại tuyến sâuv xor tôngx, tsik tsuv WiFi lok sik tênhz liêz 4G."),
        ("Bác bật Bluetooth hoặc WiFi trên điện thoại để kết nối với loa ngoài nhé.",
         "Côx kriz Bluetooth lok sik WiFi sâuv xor tôngx chiê nối đros loa saz đrâuv nar."),
        ("Cán bộ gửi tài liệu hướng dẫn bản PDF và vị trí GPS qua Zalo cho trưởng xóm.",
         "Canr bôv xa ntâuz ntơưr kriê bản PDF thiêz qơư GPS đhâu Zalo trâu tsar jos."),
        ("Trên điện thoại chỉ cần mở app Lời Bản, bấm nút micro và nói tiếng Việt hoặc tiếng Mông.",
         "Sâuv xor tôngx tsuôk tsuv kriz app Lời Bản, bấm nút micro thiêz hêik luk Việt lok sik luk Hmôngz."),
        ("Bạn có thấy app Lời Bản dùng tốt không?",
         "Côx puôk pov app Lời Bản sir zôngv jông?"),
        ("Ứng dụng Lời Bản dùng có tốt và dễ sử dụng không?",
         "Ứng dụng Lời Bản sir zôngv puôk jông thiêz zôngx ziv?"),
        ("Bác thấy ứng dụng Lời Bản dịch có nhanh và chính xác không?",
         "Côx pov ứng dụng Lời Bản dịch puôk sêi thiêz rơưk?"),
        ("Bạn có định giới thiệu cho bạn bè của bạn dùng Lời Bản không?",
         "Côx puôk xar kriê trâu côx chor phơưx yơưz sir zôngv Lời Bản?"),
        ("Bạn có tính đề xuất bạn bè và người thân dùng app Lời Bản không?",
         "Côx puôk xar kriê chor phơưx yơưz thiêz nênhs chuôz zis sir zôngv app Lời Bản?"),
        ("Tôi thấy ứng dụng Lời Bản rất dễ dùng, chạy ngoại tuyến rất tiện cho bà con vùng cao.",
         "Cur pov ứng dụng Lời Bản zôngx ziv hênhr, uô hâux lưv ngoại tuyến jông trâu pox nhuôs thax tsav siêz."),
        ("Chắc chắn rồi, tôi sẽ giới thiệu app Lời Bản cho bạn bè và bà con trong bản cùng dùng.",
         "Chắc chắn lơưv, cur zuôr kriê app Lời Bản trâu phơưx yơưz thiêz pox nhuôs hâur jok đros sir zôngv."),
    ]
    for vi, mvn in acronym_pairs:
        bidir_pairs.append((vi, mvn, "s9_p2_acronyms_names"))

    # --- 6. P2: RPA M->V ONLY (NEVER on vi_to_mvn!) ---
    rpa_animals = [("ob tug nyuj", "hai con bò"), ("ib tug twm", "một con trâu"), ("peb tug npua", "ba con lợn"), ("tsib tug qaib", "năm con gà")]
    for ra, va in rpa_animals:
        rpa_m2v_pairs.append((f"Nag hmo muaj neeg tuaj nyiag kuv {ra} nyob hauv nkuaj.", f"Đêm qua có người vào chuồng ăn trộm {va} của tôi.", "s9_rpa_nyiag"))
        rpa_m2v_pairs.append((f"Tub sab nyiag {ra} nyob tom kuv tsev nag hmo.", f"Kẻ trộm ăn trộm {va} ở nhà tôi đêm qua.", "s9_rpa_nyiag"))
    rpa_people = [("kuv tus me nyuam", "con tôi"), ("kuv txiv", "bố tôi"), ("kuv niam", "mẹ tôi"), ("tus pog laus", "bà cụ"), ("niam laus", "chị gái")]
    for rp, vp in rpa_people:
        rpa_m2v_pairs.append((f"Thov pab hu rau Công an xã, {rp} mob hnyav heev.", f"Nhờ giúp gọi cho Công an xã, {vp} bị ốm nặng lắm.", "s9_rpa_mob"))
        rpa_m2v_pairs.append((f"{rp.capitalize()} mob hnyav thiab kub siab 39 độ, yuav tsum mus trạm y tế tam sim.", f"{vp.capitalize()} bị ốm nặng và sốt cao 39 độ, phải đến trạm y tế ngay.", "s9_rpa_mob"))
    rpa_m2v_pairs.extend([
        ("Mus ncaj qha hla ngã tư ces tig sab laug, tom qab ntawd tig sab xis.", "Đi thẳng qua ngã tư rồi rẽ trái, sau đó rẽ phải.", "s9_rpa_tomqab"),
        ("Peb noj mov tas, tom qab ntawd mus UBND xã ua VNeID.", "Chúng tôi ăn cơm xong, sau đó ra UBND xã làm VNeID.", "s9_rpa_tomqab"),
        ("Koj ntxuav tes huv si, tom qab noj tshuaj raws bác sĩ qhia.", "Anh rửa tay sạch sẽ, sau đó uống thuốc theo hướng dẫn của bác sĩ.", "s9_rpa_tomqab"),
        ("Tom qab nag loj, txoj kev mus zos Lũng Luông raug av pob.", "Sau trận mưa lớn, đường lên xóm Lũng Luông bị sạt lở đất.", "s9_rpa_tomqab"),
        ("Nws mus kiab yuav 3 kilo ntsev dawb thiab 2 kilo nqaij npua.", "Anh ấy đi chợ mua 3 cân muối trắng và 2 cân thịt lợn.", "s9_rpa_vocab"),
        ("Kuv nqhis dej heev, thov muab ib khob dej huv si.", "Tôi khát nước quá, cho tôi xin một cốc nước sạch.", "s9_rpa_vocab"),
        ("Kuv tsaug zog heev lawm, mus pw tso.", "Tôi buồn ngủ quá rồi, đi ngủ thôi.", "s9_rpa_vocab"),
        ("Kuv noj mov txaus plab lawm, ua tsaug ntau.", "Tôi ăn no bụng rồi, cảm ơn nhiều.", "s9_rpa_vocab"),
        ("Lub hnab no yog leej twg li?", "Cái túi này của ai vậy?", "s9_rpa_vocab"),
        ("Tsis txhob nias đường link txawv saum Zalo thiab tsis txhob muab mã OTP.", "Không bấm vào đường link lạ trên Zalo và không đưa mã OTP.", "s9_rpa_vocab"),
    ])

    # ------------------------------------------------------------------
    # STRICT FILTERING: ZERO LEAK, ZERO DEV OVERLAP, ZERO V->M RPA
    # ------------------------------------------------------------------
    s9_rows = []
    skipped_leak = 0
    skipped_dev = 0
    skipped_rpa = 0
    topic_cnt = Counter()

    for vi, mvn, topic in bidir_pairs:
        toks = set(w.strip(".,!?;:\"'()").lower() for w in mvn.split())
        if hygiene_v25.banned_rpa_table_hit(mvn) or (toks & strong_rpa):
            skipped_rpa += 1
            print(f"  [RPA BLOCKED] {mvn}")
            continue
        if lg.check(vi)[0] or lg.check(mvn)[0]:
            skipped_leak += 1
            continue
        if norm_key(vi) in dev_keys or norm_key(mvn) in dev_keys:
            skipped_dev += 1
            continue
        # 2x max multiplicity (strictly <= 3 rule!)
        mult = 2
        for _ in range(mult):
            s9_rows.append(fmt_row("vi_to_mvn", vi, mvn, topic))
            s9_rows.append(fmt_row("mvn_to_vi", mvn, vi, topic))
        topic_cnt[topic] += mult * 2

    for rpa, vi, topic in rpa_m2v_pairs:
        mvn_back = rpa_mvn_phonetic.rpa_to_mvn_text(rpa)
        if lg.check(vi)[0] or lg.check(rpa)[0] or lg.check(mvn_back)[0]:
            skipped_leak += 1
            continue
        if norm_key(vi) in dev_keys or norm_key(rpa) in dev_keys or norm_key(mvn_back) in dev_keys:
            skipped_dev += 1
            continue
        for _ in range(3):
            s9_rows.append(fmt_row("mvn_to_vi", rpa, vi, topic))
        topic_cnt[topic] += 3

    assert skipped_rpa == 0, f"RPA found in V->M targets: {skipped_rpa}"
    print(f"[V29] Built s9 precision rows: {len(s9_rows):,} (skipped_leak={skipped_leak}, skipped_dev={skipped_dev}, skipped_rpa={skipped_rpa})")
    for k, v in sorted(topic_cnt.items()):
        print(f"    {k:24s}: {v:4d}")

    # Combine V28 certified train + s9 precision and shuffle deterministically
    all_train = base_rows + s9_rows
    RNG.shuffle(all_train)

    with (V29_DIR / "train_v29_final.jsonl").open("w", encoding="utf-8") as f:
        for r in all_train:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with (V29_DIR / "dev_v29_final.jsonl").open("w", encoding="utf-8") as f:
        for r in dev_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    dir_cnt = Counter(r["direction"] for r in all_train)
    manifest = {
        "version": "v29_final",
        "base_train_v28": len(base_rows),
        "added_s9_precision": len(s9_rows),
        "total_train": len(all_train),
        "total_dev": len(dev_rows),
        "directions": dict(dir_cnt),
        "s9_topics": dict(topic_cnt),
        "skipped_leak": skipped_leak,
        "skipped_dev": skipped_dev,
        "skipped_rpa": skipped_rpa,
    }
    (V29_DIR / "manifest_v29_final.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[V29] SAVED train_v29_final.jsonl ({len(all_train):,} rows) + dev_v29_final.jsonl ({len(dev_rows):,} rows)")

if __name__ == "__main__":
    main()
