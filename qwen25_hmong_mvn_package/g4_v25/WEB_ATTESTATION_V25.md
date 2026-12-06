# WEB ATTESTATION V25 — Bằng chứng web cho các khoảng trống từ vựng MVN

> **ĐỌC TRƯỚC KHI DÙNG.** Tài liệu này là **bằng chứng** để (1) viết dữ liệu mới bằng người và (2) chọn giữa các cách viết mâu thuẫn trong corpus.
> Nó **TUYỆT ĐỐI KHÔNG** được dùng làm bảng tra cứu, glossary nhồi vào prompt, hay vá hậu dịch. Quy tắc zero-hardcoding của dự án vẫn giữ nguyên.
> Mọi câu trích từ các nguồn bên dưới phải qua **`hygiene_v25.LeakGuard`** (và các cổng khác trong `hygiene_v25.py`) trước khi vào bất kỳ shard nào.
> Bản máy đọc: [`web_attestation_v25.json`](web_attestation_v25.json) (80 khái niệm, đủ URL, câu trích và số đếm corpus).

**Cách làm.** Có 7 nhóm nghiên cứu (daily-short, border-abroad, residence-admin, weekdays-dates, numbers, agents-md-disputes, parallel-corpora). Mỗi nhóm có một verifier độc lập mở lại URL và kiểm nguyên văn. Trên web có tìm kiếm, nhưng công cụ tìm kiếm gần như không index chữ MVN. Phần lớn bằng chứng vì vậy đến từ việc crawl trực tiếp VOV4 tiếng Mông và Báo Sơn La tiếng Mông.

**Quy ước trạng thái**
- **confirmed**: verifier thấy nguyên văn bằng chữ MVN. Nghĩa đã được chú giải hoặc đối chiếu, hoặc có từ 2 nguồn độc lập trở lên. "confirmed" nghĩa là **có bằng chứng**, không có nghĩa là đã được chọn làm đích.
- **weak**: câu trích có thật nhưng chỉ một nguồn, nghĩa phải suy ra, hoặc chỉ ghép theo vị trí cột.
- **refuted / unattested / rpa_only**: không có nguồn, chỉ có trong dữ liệu tổng hợp, hoặc là chữ RPA.

Chỉ dạng **confirmed** được ghi vào cột "dạng MVN có bằng chứng". Dạng weak hay refuted chỉ xuất hiện ở phần ghi chú.

**Viết tắt nguồn**

| Mã | Nguồn |
|---|---|
| TQ444 | QĐ 444/QĐ-UBND Tuyên Quang 2019, tài liệu bồi dưỡng tiếng Mông (caselaw.vn). Song ngữ, chính tả địa phương. |
| LC | Tờ gấp luật bầu cử Việt–Thái–Mông, Sở Tư pháp Lai Châu 2021 (PDF) |
| VOV4 | vov4.vov.vn/mong, chuẩn VOV4, đơn ngữ |
| BSL | Báo Sơn La tiếng Mông (tm.baosonla.org.vn), biến thể Sơn La, đơn ngữ |
| GA | Tập huấn dạy tiếng Mông cho giáo viên tiểu học 2011-12 (giaoantieuhoc.com) |
| MOET | Chương trình GDPT môn Tiếng Mông 2020 (bản chính thức + bản nháp) |
| SS | Slide "Học Tiếng HMông" (SlideShare) |
| GH | Từ điển Mông–Việt cộng đồng (GitHub data.js) |
| ND / VOV.vn | Bài tiếng Việt cùng sự kiện (Nhân Dân post992177, VOV.vn post1328185 / post1314467) |

Số đếm corpus ghi theo dạng `legacy_purified / new_v21_shards / new_v22_shards`; `untapped` là `untapped_authentic_mvn`. Mỗi số là số dòng khớp chuỗi, không phân biệt hoa thường, đếm chung hai phía VI và MVN.

---

## (a) Bảng theo khái niệm

### Giao tiếp hằng ngày, gia đình

| Khái niệm | Dạng MVN có bằng chứng (confirmed) | Nguồn | Độ tin cậy | Corpus local đồng ý? |
|---|---|---|---|---|
| xin chào | `[xưng hô] + nhaz jông` (biến thể TQ; vd "Txir pêv nhaz jông !" ↔ "Chào bác") | TQ444 | medium cho mẫu câu, low cho dạng đứng một mình | **Không hẳn**: corpus có `nhoz jông` 272/117/20 nhưng `nhaz jông` chỉ 3. Chưa nguồn nào dịch "Nhoz jông" đứng một mình là "Xin chào", và corpus còn dùng chuỗi này cho "Ngủ ngon". Hai verifier lệch nhau: một xếp confirmed, một xếp weak. |
| tạm biệt | — | — | chưa giải quyết | `Muk jông nar`: 0 nguồn web, 0 dòng corpus. "Chêr, xe, xe ndeiv" (weak) nghĩa là *đưa tiễn*. "Sib ntsib dua" là RPA. |
| khỏe | — | — | low | Chỉ có `muôx jas` (weak, TQ444), corpus 0. Không nguồn nào chú giải `hur si` (1169/517/12) là "khỏe". |
| mệt | — | — | chưa giải quyết | `txơưk mêt` **bị bác**: 0/114/0, chỉ có ở dòng tổng hợp v21. |
| ngủ / nằm ngủ / giấc ngủ | `pư`; `pư tsâus jâus`; `tsâus jâus` (**chỉ dạng phương ngữ**) | GH, TQ444 | medium | Một phần: `pư` 295/61/44, `tsâus jâus` 0 |
| buồn ngủ | — | — | chưa giải quyết | — |
| ngủ ngon | — | — | chưa giải quyết | `Nhoz jông hmo ntux` chỉ có trong corpus, không có nguồn |
| đứng / dậy | `sơưr` | GH, TQ444, VOV4 | high (riêng cụm "đứng dậy" chưa có) | Có: 2325/889/0 |
| ngồi | `jâuv` | GH, TQ444 | high | Có: 1138/201/0. `nhoz kaz` không có nguồn web (24/98/0, phần lớn tổng hợp). |
| anh (trai, xưng hô) | `tix lâus` (biến thể `tix lâul`) | TQ444, SS, VOV4 | high | Có: 4490/1059/76 |
| chị gái / chị | — | — | low-medium | `niêv lâul` weak (292/198/32). `muôv` mâu thuẫn. |
| em trai | — | — | low-medium | `cưr` weak. Từ người chị dùng chưa biết. `nhuôs tuz` mâu thuẫn. |
| em gái | — | — | chưa giải quyết | muôv / pus / nhuôs nxeik mỗi dạng một nguồn và mâu thuẫn nhau. Corpus cũng không thống nhất. |
| vui / phấn khởi | `jông siêz` | TQ444 (chú giải ngay dòng), VOV4 | high | Có: 1135/284/0 |
| cảm ơn | `uô tsâus` | TQ444 (3 lần có đối chiếu) | high | Có: 701/159/0 |

### Biên giới, nước ngoài

| Khái niệm | Dạng MVN có bằng chứng | Nguồn | Độ tin cậy | Corpus đồng ý? |
|---|---|---|---|---|
| nước ngoài | `saz đrâuv têz qơưk` (ngắn: `đrâuv têz qơưk`); biến thể `têz qơưk đrâuv`, `oz chas têz qơưk` / `2 chas têz qơưk` | VOV4 ↔ VOV.vn (bài Sơn La) | high cho dạng chữ, chưa có cho văn nói ngắn | Có: 135/78 và 150/86. Dạng này chiếm 33/120 dòng VI "nước ngoài". |
| về nước | — | — | low-medium | `tror lok têz qơưk` weak, corpus 0 |
| biên giới | `ntus đriv` (`ntus đriv têz qơưk` = biên giới quốc gia) | VOV4 ↔ ND | high | Có: 1005/412. `đriv têz` weak, **không** phải "nước ngoài". |
| qua biên giới | `đhâu ntus đriv` | VOV4 (+ ND gián tiếp) | high | Có: 30/22 |
| cửa khẩu (quốc tế) | `trôngx đriv`; `Trôngx đriv Ntiêx têz` | VOV4 ↔ VOV.vn (khớp theo tên đơn vị) | medium-high | Có: 92/66 |
| xuất cảnh trái phép | cụm mô tả `muk đhâu ntus đriv tsi trơưk chei trâu têz qơưk X` | VOV4 ↔ ND | medium (chỉ một sự kiện) | Có: 8/6 |
| trái phép | `tsi trơưk chei` | VOV4 ↔ ND, VOV.vn | high | Có: 35/49 |
| nhập cảnh trái phép | — | — | low | `tuôx Việt Nam tsi trơưk chei` weak, corpus 0 |
| xuất nhập cảnh trái phép (cụm) | — | — | không có | Corpus để nguyên chữ Việt. Một số dòng còn dùng dạng xung đột với VOV4 (`hla biên giới`, `uô thuê`). |
| đi làm việc ở nước ngoài | `muk uô hâux lưv saz đrâuv têz qơưk` | VOV4 ↔ VOV.vn | high | Có |
| đi làm thuê (ở Trung Quốc) | — | — | medium cho `uô jos`, chưa có cho cả câu | `muk uô jos` weak (33/19) |
| mua bán người | `zuôr muôs lênhx nênhs` | VOV4 ↔ VOV.vn (bài tương đương) | high | Có: 11/6 |
| bộ đội biên phòng | `Bôv đôiv Pênhz phax` | VOV4 ↔ ND | high | Có: 120/37. `Tuz lênhv Pênhz phax` weak. |
| đồn biên phòng | `Zênhx Pênhz phax` | VOV4 ↔ ND, VOV.vn | high | Có: 183/60 |
| lừa đảo | `nziêk đas` | VOV4 + corpus | medium-high | Có: 109/77. Không sinh dạng đảo `đas nziêk`. |

### Cư trú, hành chính

| Khái niệm | Dạng MVN có bằng chứng | Nguồn | Độ tin cậy | Corpus đồng ý? |
|---|---|---|---|---|
| tạm trú | từ mượn `tạm trú` (`đăng cir tạm trú`, `thẻ tạm trú`) | VOV4, BSL | high cho từ mượn | Có: 384/88/22. `nhoz iz ntu`, `ntơưr nhoz muk lok`, `kêr nhoz` đều weak. |
| tạm vắng | — | — | không có | Chỉ có dòng tổng hợp (26/6/10) |
| thường trú | — | — | low | `nhoz uô nênhx`, `nhoz truôx qơư`, `zuk nhoz` đều weak và đa nghĩa |
| khai báo tạm trú | — | — | low | Corpus giữ nguyên chữ Việt (37/11/22), không có nguồn |
| cư trú / nơi cư trú | — | — | medium cho nghĩa "nơi ở" | `qơư nhoz` weak khi dùng làm thuật ngữ pháp lý |
| CCCD | `căn cước công dân` / `đeiv căn cước công dân`; BSL: `căn cước pêx xênhv`, `ntơưr căn cước` | VOV4, BSL | high | Có: 166/62/10 (`căn cước pêx xênhv` 0) |
| VNeID / định danh | `VNeID` + `tài khoản định danh điện tử phênhv 2` | VOV4 | high (`phênhv` = mức chỉ ở mức medium) | Có: 238/42/12 |
| giấy khai sinh | — | — | không có | Corpus giữ chữ Việt (493/116), không có nguồn |
| hộ khẩu | `ntơưr hộ khẩu` | VOV4 (2 trang) | high | Một phần: 0/2 (từ `hộ khẩu` 64/22) |
| công an xã | `Công an xã` / `Công an xar`; `Tsar công an xã` | VOV4, BSL | high | Có: 1066/262/54 |
| trạm y tế xã | `qơư y tế xã`; từ mượn `Trạm Y tế xã` | VOV4 (có chú giải), BSL | high | Có: 19/24 và 778/247/38 |
| UBND xã | `Ủy ban xar` / `UBND xã` (VOV4); `UBPX xã` (BSL) | VOV4, BSL | high | Có: 314/46; UBPX 1562/300 |
| người nước ngoài | — | — | medium | `nênhs oz chas têz (qơưk)` weak (chỉ BSL) |

### Thứ, ngày, tháng

| Khái niệm | Dạng MVN có bằng chứng | Nguồn | Độ tin cậy | Corpus đồng ý? |
|---|---|---|---|---|
| chủ nhật | `hnuz ciêz` | VOV4 (tự chú giải "Ca nhạc chủ nhật"; 11 số phát sóng có ngày đều rơi vào Chủ nhật) | medium-high | **Không**: corpus chỉ có 5/6, còn `hnuz chủ nhật` (29/2) không có nguồn nào |
| thứ bảy | — | — | low | 3 dạng VOV4 đều weak: `hnuz thưr 7`, `thưr sha`, `hnuz tiv 7`. `hnuz thứ bảy` (7/80) không có nguồn. |
| thứ hai – thứ sáu | — | — | chưa giải quyết | `Hnuz tiv aoz` = Thứ hai (GA) là weak. `hnuz thứ N` (42/198) không có nguồn. |
| cuối tuần | — | — | medium | `kaz ciêz` (VOV4) và `hnuz kaz tuần` (BSL) đều weak |
| tuần / tuần sau | — | — | low | từ mượn `tuần` weak; "tuần sau" không có nguồn |
| hôm nay | `hnuz no`; `Hnuz ni` (biến thể TQ) | VOV4 + corpus; TQ444 | high | Có: 3897/1059 |
| ngày mai | — | — | low | `cex ntus` (TQ) weak, corpus 0 |
| hôm qua / hôm kia / ngày kia | — | — | low | Dạng TQ weak, chỉ ghép theo vị trí |
| ngày, mồng | `hnuz DD/MM`; `hnuz xiêz N` (mồng 1–10); BSL `hnuz xiaz N` | TQ444, VOV4, BSL | high | Có: 224/120 và 362/54 |
| tháng | `hli N` (chữ số) | VOV4, TQ444 | high | Có. Dãy tên tháng bằng chữ của TQ là weak. |
| năm / ngày đầy đủ | `shông YYYY`; `hnuz DD hli MM shông YYYY` | VOV4, TQ444 | high | Có: 4073/1124 |

### Số

| Khái niệm | Dạng MVN có bằng chứng | Nguồn | Độ tin cậy | Corpus đồng ý? |
|---|---|---|---|---|
| 1 | `iz` | TQ444, GA | high | Có |
| 2 | `oz` (hiện hành); `aoz` (sách giáo khoa cũ); `az` (TQ) | VOV4, BSL; MOET, GA, SS; TQ444 | high | Có: `oz` 5767/1329/60, `aoz` 0. `ôz` bị bác. |
| 3 / 4 / 5 | `pêz` / `plâuz` / `tsiz` | MOET, TQ444, GA | high | Có |
| 6 | `trâu` | MOET, TQ444, GA | high | Có (`trâu châuv` 66/8) |
| 7 | `shang` (sách); `she` (TQ) | GA, MOET, SS; TQ444 | **chưa giải quyết** | **Không**: `shang` 0, `she` 13/1. Corpus dùng `sha` (129/45, untapped 168); dạng này chỉ weak, không có nguồn web. |
| 8 | `ziv` | TQ444, GA | high | Có |
| 9 | `chuôx` | MOET (nháp), TQ444, GA | high | Có: 719/130/38. `chuôs` weak (có thể là lỗi gõ). |
| 10–19 | `câuv`, `câuv + đơn vị` | TQ444, GA | high | Có |
| 20 | `nênhs gâuv` / `nênhl gâuv` / `Nênhl câuv` (mỗi dạng một nguồn) | GA / TQ444 / MOET | low | Gần như không có |
| 30–90 | `N + châuv` (30: `pêz châus` hoặc `pêz châuv`) | GA, TQ444 | medium | Có: `pêz châus` 98/11 |
| 100 | `iz puôs` (GA); `iz puôk` (TQ) | GA; TQ444 | **chưa giải quyết** | Cả hai: 229/20 và 163/14. `iz pua` bị bác. |
| 1000 | `cxênhz`; `cxiêz` (TQ) | GA, VOV4; TQ444 | high | Có: 2602/1267/88 |
| triệu | `triệu` (mượn); `tsov` | VOV4, BSL | medium (chưa chọn dạng cho đầu ra) | Có cả hai: 2406/680 và 2149/770 |
| tỷ | `tỷ` (mượn) | VOV4, BSL | medium | Có |
| số thứ tự | `tiv + số` | GA, VOV4, BSL | high | Có |
| phần trăm | chỉ ký hiệu `N%` | VOV4 | dạng viết: high; cách đọc: chưa giải quyết | `fênhv pua` 0. `fênhv puô` 39/6 nhưng không có nguồn. |
| số thập phân | `N,N` (dấu phẩy) | VOV4 | cách đọc: chưa giải quyết | — |
| tiền | `N cxênhz/triệu/tỷ đêiv (nhiêx)`; BSL `đaiv`/`nhiax` | VOV4, BSL | medium | Có |
| số điện thoại | — | — | chưa giải quyết | — |

### Các mục AGENTS.md đang tranh chấp

| Khái niệm | Dạng MVN có bằng chứng | Nguồn | Độ tin cậy | Corpus đồng ý? |
|---|---|---|---|---|
| rửa | `nzuôr` (`nzuôr têk`, `nzuôr muôs`) | TQ444, SS (có chú giải), VOV4, BSL | high | **Shard huấn luyện không đồng ý**: `ntxuôr` 371/48/10 so với `nzuôr` 34/23/0. File thật untapped: nzuôr 374, ntxuôr 0. |
| tiêu chảy | `trơưk plaz`; `thox plaz` | VOV4, BSL (ngữ cảnh vắc xin Rota) | medium-high | `râur plaz` 37/8/10 (untapped 0); `trơưk plaz` 41/6 (untapped 29) |
| nếp | `cxur blâuv` (gạo nếp), `blêx blâuv` (thóc nếp), `mor blâuv` (xôi) | BSL, VOV4, TQ444, SS, vjol | high | `nplơưz` 36/32 (untapped 0); `cxur blâuv` 119/26 |
| nợ | — | — | low | `tov qaz` **bị bác** dù có 1073/208/10 dòng (untapped 0). `nhiax txaik tsik tâu thêv` weak. |
| trái / phải | `saz lâus`, `saz xik`; TQ `sez lâux` / `sez xik`; rẽ = `cheik` | BSL, VOV4, TQ444 | high cho từ vị | Có: 237/293/64 và 225/278/56 |
| cửa / cổng | `kror trôngx` (cửa; `krar trôngx` ↔ "cửa chính"); `trôngx vas` (**cổng**) | TQ444, vjol, BSL, VOV4 | medium-high | Có, nhưng `trôngx vas` (673/712) đang bị dùng cả cho cửa nhà |
| đóng / mở cửa | — | — | low-medium | `kriz kror trôngx` và `cơư kror trôngx` đều weak. `khuôv trôngx vas` **bị bác** (0/90/0, chỉ có trong shard tổng hợp s3b, s3f). |

---

## (b) Hệ thứ và cách viết số chiếm ưu thế trong MVN thật

### Thứ và ngày
- **Hệ chiếm ưu thế tuyệt đối là ngày dương lịch bằng chữ số**, không phải tên thứ: `hnuz DD/MM`, `hnuz 28 hli 11 shông 2026`. Số đếm của researcher (verifier không chạy lại):
  - `shông YYYY`: khoảng 187 câu VOV4, 138 câu BSL.
  - `hli N`: khoảng 55 câu VOV4, 10 câu BSL.
  - `xiêz` (VOV4) / `xiaz` (BSL) đứng trước khoảng 30–35 ngày trong khoảng 1–10, và **0 lần** trước ngày từ 11 trở lên.
  - `hnuz no` (hôm nay): khoảng 32 câu VOV4 và 2 câu BSL. Corpus có 3897/1059.
- Tên thứ đang có **4–5 hệ cạnh tranh**:

| Hệ | Nguồn | Trạng thái | Corpus (legacy / v21) |
|---|---|---|---|
| `hnuz ciêz` (CN), `kaz ciêz` | VOV4 | hnuz ciêz confirmed; kaz ciêz weak | 5/6; 16/16 |
| `hnuz thưr N` (`thưr 7`, `thưr sha`) | VOV4, mỗi dạng 1 lần | weak | 0/4; 0/0 |
| `hnuz tiv N` (`Hnuz tiv aoz` = Thứ hai, `Hnuz lik paiv` = CN) | GA 2011-12, cộng `hnuz tiv 7` của VOV4 | weak khi hiểu là thứ (mẫu số thứ tự thì confirmed) | 46/11 (mọi số thứ tự) |
| `hnuz thứ N` / `hnuz chủ nhật` (quy ước AGENTS.md) | **không có nguồn web** | unattested | 42/198; thứ bảy 7/80; CN 29/2 |
| `hnuz ziv` | VOV4 chỉ dùng trong thành ngữ `ziv hnuz ziv` (ngày càng) | không phải tên thứ | 473/194 |

**Kết luận:** chỉ `hnuz ciêz` (chủ nhật) và hệ ngày bằng số là có bằng chứng. Hệ mà corpus đang dùng nhiều nhất (`hnuz thứ N`) không có nguồn thật nào.

### Số
- **2 = `oz`**. Theo researcher: VOV4 có 52 lần trong 100 bài, BSL 59 lần trong 90 bài, và 0 lần `aoz` hay `ôz`. Verifier chỉ tái hiện được 17 + 6 lần trên các trang được dẫn. Corpus có 5767 / 1329 / 60 (untapped 2068). `aoz` là chính tả sách giáo khoa cũ, `az` là Tuyên Quang.
- **6 = `trâu`**: mọi nguồn thống nhất.
- **7 xung đột**: sách giáo khoa và MOET viết `shang` (corpus 0); TQ viết `she` (13/1); corpus và BSL cục bộ dùng `sha` (129/45, untapped 168), nhưng không có trang web nào mở lại được có `sha`. Bằng chứng cục bộ: "tiv sha, hnuz 22/3", và ngày 22/3/2025 đúng là thứ Bảy.
- **9 = `chuôx`** (719/130/38). `chuôs` trong bản MOET chính thức có thể là lỗi gõ.
- **1000 = `cxênhz`**: hơn 30 lần trên VOV4; corpus 2602/1267/88, so với `cxiêz` (TQ) 435/78.
- **triệu**: tin VOV4 dùng cả `triệu` lẫn `tsov`; BSL chỉ dùng `triệu` (24 lần theo researcher). **tỷ**: dùng từ mượn `tỷ`.
- **100**: `iz puôs` (GA) hoặc `iz puôk` (TQ), chưa thống nhất. **20**: có 3 cách viết, chưa thống nhất.
- **%**: nguồn chỉ viết `N%`. Chưa thấy từ đọc nào; cả `fênhv pua` lẫn `fênhv puô` đều không có nguồn.

---

## (c) Các mục tranh chấp trong AGENTS.md: giữ / đổi / chưa giải quyết

> Mục này chỉ là **khuyến nghị kèm bằng chứng**. File này không sửa AGENTS.md hay bất kỳ file nào khác.

| Mục AGENTS.md | Kết luận | Bằng chứng |
|---|---|---|
| `ntxuôr` (rửa) | **ĐỔI → `nzuôr`** | Có chú giải "nzuôr muôs (rửa mặt)" ở TQ444 và SS. VOV4 viết "Nzuôr têk hur si txix xaz phongx". BSL viết "xaz phôngx nzuôr têk". Không nguồn nào có `ntxuôr`. |
| `râur plaz` (tiêu chảy) | **ĐỔI → `trơưk plaz`** (biến thể `thox plaz`) | VOV4 viết "vắc xin Rota phax phôngz moz trơưk plaz". BSL nói về tiêu chảy ở lợn. Không nguồn nào có `râur plaz`. |
| `nplơưz` / `cxur nplơưz` (nếp) | **ĐỔI → `blâuv` / `cxur blâuv`** | "Blêx blâuv/ thóc nếp" (TQ444), "maor blâuv (cơm nếp)" (SS), "cxur blâuv" (BSL, VOV4). Không nguồn nào có `nplơưz`. |
| `tov qaz` (nợ) | **BỎ → chưa giải quyết** | Không nguồn nào. `tov kaz` (BSL) nghĩa là "sau khi". Từ đích cho "nợ" còn bỏ trống. |
| `khuôv trôngx vas` (đóng cửa) | **BỎ → chưa giải quyết** | Không nguồn nào; chỉ có trong shard tổng hợp s3b, s3f. `cơư kror trôngx` và `kriz kror trôngx` mỗi dạng một lần đơn ngữ (weak). |
| `txơưk mêt` (mệt) | **BỎ → chưa giải quyết** | Không có nguồn web; 114 dòng đều là tổng hợp v21. |
| `Muk jông nar` (tạm biệt) | **BỎ → chưa giải quyết** | 0 nguồn web, 0 dòng corpus. Trông như phiên chữ từ RPA "mus zoo". |
| `saz lâus` / `saz xik` (trái / phải) | **GIỮ** | BSL "(lênhx tiv oz ntơưv saz lâus muk)". VOV4 "cêr lơưr saz xik". TQ444 "cheik sez lâux" ↔ "rẽ trái", "Sez xik" ↔ "Bên phải". |
| `kror trôngx` / `trôngx vas` (cửa) | **GIỮ, thu hẹp phạm vi**: `kror trôngx` = cửa, `trôngx vas` = cổng | TQ444 "muôx krar trôngx" ↔ "có cửa chính". BSL và VOV4 dùng `trôngx vas` cho cổng UBND, cổng trường, cổng đơn vị. |
| `jông siêz` (vui) | **GIỮ** | TQ444 "cur jông siêz hênhr (Được đi học, em phấn khởi lắm)". VOV4 cũng có. |
| `hur si` (khỏe) | **CHƯA GIẢI QUYẾT** | Không nguồn nào chú giải là "khỏe". Trong câu trích đã kiểm, nó mang nghĩa "sạch" ("Nzuôr têk hur si") và "toàn" ("Hur si tỉnh muôx…"). TQ viết khỏe = `muôx jas` (weak). |
| `Nhoz jông` (xin chào) | **CHƯA GIẢI QUYẾT** | Chỉ mẫu "[xưng hô] + nhaz jông" (TQ) là có nguồn. Đừng thêm dòng "Nhoz jông" đứng một mình. |
| `nhoz kaz` (ngồi xuống) | **CHƯA GIẢI QUYẾT** | `jâuv` = ngồi (confirmed). `nhoz kaz` không có nguồn. |
| `hnuz thứ bảy`, `chủ nhật` | **Đổi một phần**: CN → `hnuz ciêz`; thứ bảy chưa giải quyết | Xem mục (b). Hỏi người bản ngữ trước khi bỏ `hnuz chủ nhật`. |
| "không dùng `hnuz ziv` đứng một mình" | **GIỮ** | Trên VOV4, `hnuz ziv` chỉ xuất hiện trong thành ngữ `ziv hnuz ziv`. |
| TTS `%` → `fênhv pua` | **CHƯA GIẢI QUYẾT** | 0 nguồn web, 0 dòng corpus. Corpus dùng `fênhv puô`, cũng không có nguồn. |
| `niêv txir` (bố mẹ) | **Chưa nghiên cứu, cần kiểm** | Câu VOV4 đã kiểm "đas nziêk siz zuôr uô niêv txir" nằm trong ngữ cảnh môi giới kết hôn, gợi ý `niêv txir` có thể nghĩa là *vợ chồng*. |
| `zôngx ziv`, `hlơưr`, `txir ntxơưx`, `phơưx`, `phênhx zis`/`grê qik`, `nhangz`, `kuz`, `khơưv`, `tav sim`/`tơưv`, `saz hnuz tuôx`/`pôngz`, `tshuôv`, `tsik txâuk`, `siz cêr`/`siz ntâuk`, `zais cog`/`tsik puz`, `Uô tiêr lơưv` | **Chưa nghiên cứu** | Đợt này không có phán quyết. |

**Cảnh báo dữ liệu:** shard `legacy_purified` và các shard tổng hợp v21 vẫn chứa các dạng AGENTS.md vừa bị bác: `ntxuôr` khoảng 430 dòng, `tov qaz` khoảng 1.290, `râur plaz` khoảng 55, `nplơưz` khoảng 68, `khuôv trôngx` 90. Theo quy tắc "không lọc lại dữ liệu cũ", cách xử lý là bổ sung một shard mới viết bằng người, không lọc lại legacy. Việc này cần quyết định riêng.

---

## (d) Nguồn song ngữ dùng được cho shard mới viết bằng người (xếp hạng)

Chỉ liệt kê các nguồn đã **mở lại được** và **là MVN**.

| # | Nguồn | Nội dung / ước lượng | Giấy phép | Độ khó trích |
|---|---|---|---|---|
| 1 | **TQ444**: QĐ 444/QĐ-UBND Tuyên Quang 2019 ([caselaw.vn](https://caselaw.vn/van-ban-phap-luat/327682-quyet-dinh-so-444-qd-ubnd-ngay-13-12-2019-ve-phe-duyet-chuong-trinh-tai-lieu-boi-duong-tieng-dan-toc-mong-chinh-sua-bo-sung-nam-2019-danh-cho-can-bo-cong-chuc-vien-chuc-dang-cong-tac-tai-vung-dan-toc-mien-nui-tinh-tuyen-quang)) | Hội thoại cán bộ–dân, bảng từ vựng (~800–1000 mục), số và ngày tháng, ~20 bài khóa có bản dịch Việt. Tổng khoảng **400–600 cặp**. | Văn bản hành chính, không thuộc đối tượng bảo hộ theo Luật SHTT Điều 15. Phần giáo trình đính kèm có thể có tác giả, cần xác nhận. | **Trung bình.** Cột từ vựng bị tách và lệch tới 4 vị trí, nên lấy bản Word. Chính tả địa phương (nhaz, sez, mul, tsi, az, she) phải gắn nhãn hoặc chuẩn hóa cùng người bản ngữ. Có lỗi nguồn: năm 2019 đọc thành 1909. |
| 2 | **LC**: tờ gấp bầu cử Việt–Thái–Mông, Lai Châu ([PDF](https://pbgdpl.laichau.gov.vn/tin-tuc-su-kien/so-tu-phap-phat-hanh-02-loai-to-gap-tim-hieu-phap-luat-ve-bau-cu-522.html?download=1&id=0)) | Khoảng **120–180 câu** pháp luật bầu cử, song song theo mục đánh số | Tài liệu nhà nước phát miễn phí | **Dễ.** PDF 12 trang có lớp text. Lưu ý: nguồn viết `tsis`, nên cổng lọc RPA có thể loại nhầm. |
| 3 | **VOV4 + bài Việt cùng sự kiện** (VOV.vn, Nhân Dân) | Kho đơn ngữ lớn. Cặp đã kiểm: bài Sơn La về lao động ra nước ngoài (khoảng 8–10 câu), bài Điện Biên về Nậm Đích (khoảng 3–4 câu). | © VOV; vov.vn cấm sao chép khi chưa có văn bản đồng ý, **cần xin phép** | **Khó** nếu dùng làm dữ liệu song song (phải ghép tay); dễ nếu chỉ lấy đơn ngữ |
| 4 | **BSL** (bản Mông, Việt, Anh) | Khoảng 3.160 bài Mông; ghép theo văn bản, ước 40–60% số câu ghép được. Đã kiểm 1 cặp (bài vay vốn). | © Báo Sơn La, cần xin phép. Dự án đã khai thác nguồn này, nên **phải khử trùng lặp**. | Trung bình đến khó |
| 5 | **GA**: tập huấn giáo viên tiểu học 2011-12 | Bảng số từ 1 đến 1.000.000, thứ/ngày/tháng, khoảng 130 mục | Do người dùng tải lên, bản quyền không rõ | Dễ (regex), nhưng bảng bị rút gọn bằng "…" |
| 6 | **MOET**: chương trình Tiếng Mông 2020 | Chỉ có danh sách số | Văn bản nhà nước, công khai | Dễ; giá trị thấp |
| 7 | **SS**: Học Tiếng HMông | Khoảng 100 từ, vài chục câu ngắn có chú giải | Không rõ, chỉ dùng tham khảo | Dễ |
| 8 | **GH**: Từ điển Mông–Việt cộng đồng | Khoảng 1.500 cặp từ (phương ngữ) | Không có giấy phép, phải hỏi chủ repo | Dễ (JSON); có lỗi ("Tix lâul" = "Nghề nghiệp") |
| 9 | Bài báo vjol (trích Từ điển Việt–Mông 1996) | Vài chục cặp từ | Chỉ dùng tham khảo. **Nên mua hoặc xin chính cuốn từ điển 1996.** | Dễ |

**Đã loại hoặc chưa xác minh:**
- Loại vì là RPA: hmong.tempisite.com, BachDo/hmong-tts-dataset, Kinh Thánh CQD2024.
- Loại vì lẫn RPA, có lỗi OCR và không có giấy phép: HF ThaiKami/data_core.csv.
- Chỉ có audio, không có chữ MVN: ThaiKami/hmong-vn-audio, nhatminh/hmong_low_bleu, Báo Lào Cai.
- Sai bài: Tiền Phong post1871047.
- Không truy cập được: violet.vn Mai Sơn (lỗi TLS), PDF Bình Phước về điều tra 53 dân tộc (từ chối kết nối, nên thử lại).
- Đầu mối chưa kiểm: bài VOV4 về Luật Lâm nghiệp (chưa đối chiếu được với Điều 9).

**Đề xuất ngoài web:** xin tờ gấp song ngữ Việt–Mông của Sở Tư pháp, Công an và Biên phòng các tỉnh. Báo chí cho biết loại tờ gấp này đã được in ở Sà Phìn và Hà Giang, nhưng không được đăng lên mạng.

---

## (e) Khái niệm chưa giải quyết, cần người bản ngữ viết

**Giao tiếp ngắn**
- tạm biệt
- mệt
- buồn ngủ
- ngủ ngon
- khỏe (dạng chuẩn VOV4) và phạm vi nghĩa của `hur si`
- "ngủ" theo chính tả VOV4 (đang chỉ có `pư` phương ngữ)
- "đứng dậy" và "ngồi xuống" ở dạng cụm
- xin chào: dạng chuẩn VOV4, và có được dùng `Nhoz jông` đứng một mình không

**Gia đình** (từ phụ thuộc giới tính người nói)
- em gái
- em trai: người chị gọi em trai thế nào
- chị gái hay chị (`niêv lâul` hay `muôv`)
- `niêv txir`: bố mẹ hay vợ chồng

**Thứ và ngày**
- thứ hai đến thứ sáu (chọn một hệ)
- cách viết thứ bảy
- cuối tuần: nghĩa cả cuối tuần hay chỉ Chủ nhật
- tuần sau
- ngày mai, hôm qua, hôm kia, ngày kia theo chính tả VOV4

**Số**
- 7 (`shang` / `she` / `sha`)
- 20
- 100 (`puôs` / `puôk`)
- triệu khi xuất ra: `triệu` hay `tsov`
- cách đọc `%`
- cách đọc số thập phân
- cách đọc số điện thoại

**Pháp luật, biên giới**
- tạm vắng
- khai báo tạm trú
- thường trú (thuật ngữ pháp lý)
- cư trú (thuật ngữ pháp lý)
- giấy khai sinh
- nhập cảnh (trái phép)
- xuất nhập cảnh trái phép (cụm hai chiều)
- về nước
- đi làm thuê ở Trung Quốc
- câu nói ngắn có "nước ngoài"
- người nước ngoài (cần thêm ví dụ VOV4)
- nghĩa của `đriv têz`
- nợ / mắc nợ
- "rẽ phải" trọn câu
- đóng cửa / mở cửa (cửa nhà)

**Quyết định chính sách**
- Chọn **một kiểu chính tả** cho đích V→M: VOV4 (thiêz, nhiêx, xar) hay Báo Sơn La (thiaz, nhiax, UBPX) hay Tuyên Quang (nhaz, sez, mul, tsi). Các kiểu còn lại chấp nhận ở đầu vào M→V.
- Rà lại 1.073 dòng legacy có chứa `tov qaz`.

Mọi dữ liệu do người bản ngữ viết phải được tạo **theo cả hai chiều** (V→M và M→V), rồi đi qua `hygiene_v25` / `LeakGuard` trước khi đưa vào shard `new_v25_shards/`.
