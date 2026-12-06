# V28 Corpus Hunt & Hmong Linguistic Research Report

**Project**: Lời Bản (Offline Vietnamese <-> Hmong MVN 206-CP Voice Translator, Công an xã Nguyễn Huệ, Cao Bằng)  
**Target Scale**: **250,000–300,000 zero-leak, non-repetitive rows** (up from V28 baseline `151,029` rows / `132,775` unique row keys)  
**Deliverables**:
- Research & Blueprint: `c:\Users\Admin\Documents\learn\voice_recognition\qwen25_hmong_mvn_package\g4_v25\v28_corpus_research.md`
- Verified PDF/DOCX/TXT Bilingual Extractions: `c:\Users\Admin\Documents\learn\voice_recognition\qwen25_hmong_mvn_package\g4_v25\pdf_extracted_pairs.jsonl` (`128` pairs, verified `0` `LeakGuard` hits & `0` `dev_v26_final` hits)

---

## 1. Executive Summary & Key Findings

1. **V28 Baseline (`train_v28_master.jsonl`)**:
   - `total_rows = 151,029`, `unique_row_keys = 132,775`, `unique_pairs = 74,318`
   - Directions: `vi_to_mvn = 70,133` (`46.4%`), `mvn_to_vi = 80,896` (`53.6%`)
   - Word-length buckets: `1-2w = 7,010` (`4.64%`), `3-4w = 10,957` (`7.25%`), `5-12w = 27,054` (`17.91%`), `13-30w = 72,965` (`48.31%`), `>=31w = 33,043` (`21.88%`)
   - Multi-turn rows: `22,630` (`s5b_multiturn_dialogue`: `22,602`; `s5b_multiturn_dialogue__rescued`: `28`)
2. **Untapped Strict-Clean Capacity Already on Disk (`+111,363` net-new unique rows)**:
   - Deduplicating across existing repo shards (strictly clean, zero-leak) yields **`244,138` unique clean rows** before adding `cache_101k_pass2_14b` (`10,416` strict-clean high-agreement `M->V` unseen pairs), expanded synthetic daily/police/multi-turn/RPA shards (`s8a/b/c/d/e`), or Colab-distilled `s6a/s6b` (`42,372` + `40,000` raw web/short clauses).
3. **PDF / DOCX / TXT Mining (`tool-results/` -> `pdf_extracted_pairs.jsonl`)**:
   - Inspected `37` files -> `30` unique SHA256 files (`14` `.txt`, `15` unique `.pdf`, `1` `.docx`), plus `vov4_crawler/data/articles.jsonl` section headers.
   - Saved **`128` LeakGuard-clean, `dev_v26_final`-disjoint bilingual pairs** (`VOV4_206CP: 32`, `MOET_206CP: 73`, `TQ_variant: 19`, `RPA: 4`).
   - **Strict Orthography Guard**: Only `VOV4_206CP` (`v2m_safe=true`, `32` pairs) may be used as `vi_to_mvn` targets. `MOET_206CP`, `TQ_variant`, `BSL_variant`, and `RPA` (`96` pairs) must stay `mvn_to_vi`-only unless re-aligned to VOV4 attestations.
4. **Critical P0 Semantic Bugs Caught in Existing `build_v28_master_data.py`**:
   - Direct `s5a` concordance probing proved 5 concrete semantic errors/unattested guesses in `build_v28_master_data.py` (`hluôr tơưk` used for *"Thuốc nổ"*, `pôngz` used for *"kẹt núi"*, `xâur` used for *"Khóa cửa"*, `ndax đrêiv` used for *"Đi thẳng"*, bare `cơưv jok` used for *"Họp bản"*). All 5 have exact verified `s5a` replacements documented in Section 5.

---

## 2. Repo-Wide Dataset Audit (`151k -> 250k-300k`)

### 2.1 Current V26 / V28 & Key Repo Shards on Disk
| File / Archive | Rows | Role & Status |
|---|---:|---|
| `qwen25_hmong_mvn_package/data_v26_final/train_v26_final.jsonl` | 123,096 | 26-gate clean baseline (`dev_v26_final=2,000`, `quarantine_v26_final=71,756`) |
| `qwen25_hmong_mvn_package/data_v27_clean_from_cpt/train_v27_clean.jsonl` | 132,102 | Adds `s7_v26_field_cure.jsonl` (`2,312`) + `1.5x` MultiTurn |
| `qwen25_hmong_mvn_package/data_v28_master/train_v28_master.jsonl` | 151,029 | Current V28 (`132,775` unique row keys, `74,318` unique pairs) |
| `monglink_v23/*.zip` (`s5a_101k_consensus_vov4_bsl.jsonl`) | 110,398 | Inside `monglink_v23_backup-20261204T233751Z-1-001.zip` (`s5b`, `s5c`, `stage1_v23_ultra_clean`, `cache_101k_pass1_7b`, `cache_101k_pass2_14b`, `train_v23_platinum`) |
| `qwen25_hmong_mvn_package/data_v21_platinum/legacy_purified/stage1_clean_base.jsonl` | 109,593 | Modular legacy base shard (`stage1_clean_base.jsonl` at root = `109,600`) |
| `qwen25_hmong_mvn_package/data_v21_platinum/new_v21_shards/s2_7b_distilled_vov4_bsl_qe.jsonl` | 13,024 | Clean 7B distilled VOV4/BSL QE shard |
| `qwen25_hmong_mvn_package/data_v21_platinum/new_v21_shards/s3c_long_paragraphs.jsonl` | 4,000 | Long VOV4 paragraphs |
| `qwen25_hmong_mvn_package/data_v21_platinum/new_v21_shards/s3d_asr_noise_dialect.jsonl` | 9,064 | Spoken ASR/dialect (`4,298` used in V28) |
| `qwen25_hmong_mvn_package/data_v25_hy_mt3/s6_pool/s6a_web_new_sentences.jsonl` | 42,372 | Raw VOV4/BSL web sentences (`dev_hit=252`, `16,755` `bidir_VOV4`, `25,365` `m2v_only_BSL`) |
| `qwen25_hmong_mvn_package/data_v25_hy_mt3/s6_pool/s6b_short_clauses.jsonl` | 40,000 | Raw short clauses (`dev_hit=603`, `38,938` `bidir_VOV4`, `459` `m2v_only_BSL`; `1-2w: 3,185`, `3-4w: 14,209`, `5-12w: 22,003`) |
| `qwen25_hmong_mvn_package/data_v25_hy_mt3/s6_pool/quarantine_s6_pool.jsonl` | 28,307 | Pre-filtered quarantined `s6` rows |
| `vov4_crawler/data/segments/segments.jsonl` & `segments_v4_daily/segments.jsonl` | 31,586 + 44,020 | Crawled VOV4 audio/transcript segments (source for `s6` / ASR) |
| `colab_hy_mt_7b_bundle/unlabeled_mvn_new_pool.jsonl` & `unlabeled_vi_new_pool.jsonl` | 6,448 + 3,141 | Monolingual scraped pools (duplicated inside `scraped_raw/`) |

### 2.2 V28 Shard Caps vs Deduplicated Net-New Clean Rows Available on Disk
Current V28 shard counts (`total | unique_row_keys`):
- `s5a`: `43,500 | 43,302`; `legacy_purified`: `35,500 | 29,263`; `s5b`: `22,635 | 14,988`; `s8b`: `9,868 | 9,868`; `s2`: `9,139 | 9,118`; `s8a`: `8,612 | 8,612`; `s8d`: `5,485 | 5,485`; `s3d`: `4,298 | 4,298`; `legacy__rescued`: `2,013 | 2,013`; `s3c`: `1,496 | 1,496`; `s8c`: `1,484 | 1,484`.

Deduplicated **net-new strict-clean zero-leak rows beyond V28 (`132,775` unique keys)**:
| Source Pool | Net-New Clean Rows | Length / Direction Profile | Action for V28 (250k–300k) |
|---|---:|---|---|
| **`s5a` unused (non-quarantined, dev-clean)** | **50,974** | `mvn_to_vi=25,454`, `vi_to_mvn=25,520`; `>=31w: 31,370`, `13-30w: 19,511`, `5-12w: 93` | Cap `s5a` (`80k` Plan A / `65k` Plan B) so long news stays `<= 36.5%` |
| **`2a_legacy_non_v12_unused`** | **12,116** | `>=31w: 870`, `13-30w: 7,712`, `5-12w: 3,534` (`corpus_30k +5,661`, `pairs_vi_mvn +3,109`, `codex_vov4 +2,162`, `v12_7b_v12_* +1,184`) | **Unlock all** |
| **`2b_legacy_data_v12_clean_unused`** | **35,164** | `13-30w: 19,117`, `>=31w: 12,531`, `5-12w: 3,514`, `3-4w: 2` | Filtered unlock (`<= 31k` Plan A / `<= 10k` Plan B) |
| **`3_v25_extra_clean`** | **4,773** | `legacy: 3,098`, `s5a: 549`, `s3d: 517`, `s2: 358`, `s3c: 233`, `s5b: 17`, `s4b: 1` (`>=31w: 2,252`, `13-30w: 1,892`, `5-12w: 617`, `3-4w: 12`) | **Unlock** |
| **`4_quarantine_bsl_tq_m2v`** | **2,929** | Clean `M->V` out of `7,189` BSL/TQ candidates (`legacy: 2,861`, `s5a: 50`, `s3c: 6`, `s5b: 6`, `s2: 4`, `s4b: 2`; `5-12w: 433`, `13-30w: 1,120`, `>=31w: 1,375`, `3-4w: 1`) | **Unlock strictly for `mvn_to_vi` only** |
| **`5a_pairs_vi_mvn`** | **1,683** | `13-30w: 1,157`, `5-12w: 521`, `>=31w: 5` | **Unlock** |
| **`5b_v9_7b_m2v` / `5c_v9_7b_v2m`** | **191** | `107` M->V + `84` V->M | **Unlock** |
| **`5f_v26_plus_polish`** | **713** | Clean V26 polish pairs | **Unlock** |
| **`5d_v2_universal`** | **1,848** | Audited noisy/OpenSubtitles domain | **Hold / filter strictly before use** |
| **`5e_v2_shpie`** | **972** | Truncated sentence fragments | **REJECT** |
| **Net-New Clean Union Total** | **+111,363** | Raises strict-clean unique pool to **`244,138`** | Ready on disk today |

Secondary pools:
- **`cache_101k_pass2_14b`** (`99,018` rows, `43,819` non-`s5a`): yields **`10,416` strict `M->V`-clean, unseen high-agreement (`word-jaccard >= 0.65`) pairs** beyond V28 (pre-V28 subset `10,841`: `>=31w: 2,322`, `13-30w: 6,752`, `5-12w: 1,767`, `BSL_M2V_only=600`).
- **`quarantine_v26_final.jsonl` `leak_ngram` single-reason rows (`8,875` rows: `4,616` M->V, `4,259` V->M)**: dominated by shared generic news/legal/medical preambles (`[2,321]` `"những người bệnh là đồng bào dân tộc thiểu số..."`, `[1,266]` `"têx lênhx nênhs moz zos tsôngv box mênhx cxưx tsơưs nênhs..."`, `[421]` PCCC, `[309]` Vi Thị Bình, `[249]` `"theo quy định của pháp luật về..."`). Because `+111,363` clean zero-leak rows already exist on disk, **do NOT relax `leak_ngram`**.

---

## 3. Target 250k–300k Mix Budget (Plan A & Plan B)

Constraints enforced:
- Long VOV4 news `<= 36.5%` (target `<= 35-40%`)
- `1-2w >= 4.5%`, `1-4w >= 12%`, `5-12w >= 20%`
- Multi-turn dialogue (`s5b` + synthetic police/village Q&A `s8e`) `>= 41,000` rows
- **RPA M->V (`s8d`)** = `20,000` rows (**STRICTLY `mvn_to_vi`-only**, `completion_only_loss=True`, back-converted MVN `LeakGuard == 0` & `dev_overlap == 0`)

| Component | Plan A: Pure On-Disk (`~273k`) | Plan B: + Distilled `s6` (`~285k–295k`) | Notes |
|---|---:|---:|---|
| `s5a` (VOV4 core; prioritize `<= 12w`, cap long) | 80,000 | 65,000 | Controls long-news ratio |
| `s2` + `s3c` + `cache_14b_m2v` (`word-jaccard >= 0.65`) | 19,700 | 19,700 | Plan A news share = `99.7k / 272.9k = 36.5%` |
| `s6b` + `s6a_short` (Colab teacher distilled `2-12w`) | 0 | 58,000 | Organic human VOV4/BSL clauses (`~30%` long news) |
| `legacy` clean `non-v12` (`corpus_30k`, `pairs_vi_mvn`, `codex_vov4`, etc.) | 29,300 | 29,300 | 100% unlocked clean `non-v12` |
| `legacy` clean `data_v12` filtered subset | 31,000 | 10,000 | Swapped down in Plan B for distilled `s6` |
| Surgically rescued + clean `BSL/TQ M->V` (`4_quarantine_bsl_tq_m2v`) | 5,200 | 5,200 | `BSL/TQ` strictly `mvn_to_vi`-only |
| `s3d` + `s7` + anchors | 11,300 | 11,300 | Spoken ASR + high-priority anchors |
| `s8a` expanded (Daily `1-9w`: greetings, kinship, bargaining, farming, health/weather) | 16,000 | 16,000 | Diverse non-boilerplate phrasing |
| `s8b` bugfixed & expanded (Police/admin, 8 thin topics, emergencies, civil reg) | 17,500 | 17,500 | Fixed Section 5 semantic bugs first |
| `s8c` (Hmong personal names & Cao Bằng hamlets) | 1,900 | 1,900 | Verbatim entity preservation |
| MultiTurn (`s5b` 2x + `s8e` police/village Q&A multi-turn) | 41,000 | 41,000 | Meets `35k-45k` target |
| `s8d` RPA M->V (`daily` + `police` + `thin domains`) | 20,000 | 20,000 | **STRICTLY `mvn_to_vi`-only** |
| **Total** | **272,900** | **294,900** | Trim `s5a`/`s6` by `~10k` in Plan B for exact `285k` |

---

## 4. `tool-results/` PDF, DOCX & TXT Audit + Verified Extractions (`pdf_extracted_pairs.jsonl`)

### 4.1 Unique File Inventory (`37` files -> `30` unique SHA256 hashes)
- **PDFs (`15` unique SHA256)**:
  1. `webfetch-1796460157013-r6xu2i.pdf` (dup: `0srmj7.pdf`, `gxn2sq.pdf`): MOET Dự thảo Chương trình GDPT Môn Tiếng Mông (2020) — phoneme/grapheme inventory & curriculum themes
  2. `webfetch-1796460958123-e6mr0c.pdf`: MOET Chương trình GDPT Môn Tiếng Mông (TT 34/2020/TT-BGDĐT final) — letters, tones, curriculum topics
  3. `webfetch-1796460339409-6ruel2.pdf` (dup: `20cdti.pdf`): Trần Trí Dõi (2020), *Vấn đề lựa chọn chữ Latin tiếng Mông...* — MVN 206-CP vs RPA phonology & orthography mapping
  4. `webfetch-1796460364923-5tiufj.pdf` (dup: `0rxu2b.pdf`): *Từ điển học & Bách khoa thư*, 3(65) 5-2020 — Hmong script comparison (`MVN 206-CP` vs `RPA` / variants)
  5. `webfetch-1796460630670-nc0qa4.pdf`: Phạm Thị..., *Ngôn ngữ* số 10 (2025), *Đặc trưng văn hóa của người Mông qua trường nghĩa chỉ đồ ăn (Từ điển Việt - Mông)* — primary source of MOET/dictionary food, flora/fauna & household pairs
  6. `webfetch-1796460561706-h12283.pdf` (dup: `tq4iq7.pdf`): Nguyễn Trung Kiên, *Cảnh huống ngôn ngữ của cộng đồng người Mông ở huyện Bắc Yên, tỉnh Sơn La* — sociolinguistic context & orthography examples
  7. `webfetch-1796460630888-9ap9i0.pdf` (dup: `vi0gbt.pdf`): Sa Thị Thanh Nga, *Biến đổi trang phục Nùng và Hmông ở vùng biên giới Cao Bằng* — Cao Bằng Hmong cultural/clothing context
  8. `webfetch-1796460663514-b7dwje.pdf` & `webfetch-1796460890527-00b0zz.pdf`: *Khoa học Xã hội và Nhân văn* 66(4) 4.2024 (separate PDF encodes of same journal paper) — minority language policy
  9. `webfetch-1796460847524-kch154.pdf`: Jean Michaud, *The Art of Not Being Scripted So Much: The Politics of Writing Hmong Language(s)* — RPA/Romanized script context
  10. `webfetch-1796460367811-byj34t.pdf` (dup: `ofi5jd.pdf`): Kensuke Yamabe (2014), *Language Education as a Policy...* — policy background (no MVN bilingual table)
  11. `webfetch-1796460379246-incoeh.pdf`: Nghị định 82/2010/NĐ-CP (minority language teaching decree)
  12. `webfetch-1796460790290-dtkk2d.pdf`: Công văn BGDĐT triển khai Quyết định 920/QĐ-TTg
  13. `webfetch-1796460857425-b6zrqv.pdf`: CEMA & UN Women 53-ethnic-group statistics (2015–2019) — Hmong literacy rates
  14. `webfetch-1796460354971-bjaqt7.pdf`: Đề cương Tiếng Anh cơ bản 2 (non-Hmong noise PDF; excluded)
- **DOCX (`1`)**: `webfetch-1796460728730-535252.docx` (Thông tư tuyển sinh trong CAND — non-Hmong legal reference; excluded)
- **TXTs (`14` unique)**:
  - Bilingual / linguistic notes mined: `b153oioix.txt`, `bm8i14tw2.txt`, `b33jw87ff.txt`, `br5otl09f.txt`, `b4jn5l0jg.txt` (BSL crawl log)
  - Project audit / concordance / eval logs: `b326207mj.txt`, `b8qgh8eqh.txt`, `b9u9v7y6x.txt`, `bb06n132z.txt`, `bbwt7l42b.txt`, `bgarjfi00.txt`, `bid2t5c5j.txt`, `brd81r0e5.txt`, `byulvf72s.txt`

### 4.2 `pdf_extracted_pairs.jsonl` Verification Summary
- **Total rows**: `128` (`0` `LeakGuard` hits across `vi`, `mvn`, `check_row`, and `RPA->MVN` back-conversion; `0` `dev_v26_final` hits)
- **By orthography**: `VOV4_206CP: 32` (`v2m_safe=true`, `s5a_verified=true`), `MOET_206CP: 73` (`v2m_safe=false`), `TQ_variant: 19` (`v2m_safe=false`), `RPA: 4` (`v2m_safe=false`)
- **By source**: `nc0qa4.pdf: 52`, `bm8i14tw2.txt: 21`, `b153oioix.txt: 16`, `vov4_crawler/articles.jsonl: 14`, `r6xu2i.pdf: 8`, `6ruel2.pdf: 7`, `e6mr0c.pdf: 5`, `5tiufj.pdf: 2`, `kch154.pdf: 2`, `h12283.pdf: 1`
- **By domain**: `food_culinary: 31`, `flora_fauna: 17`, `numbers: 13`, `border_abroad: 12`, `ethnonym_script: 9`, `media_category: 9`, `agriculture_food: 7`, `daily_household: 5`, `directions: 4`, `daily_conversation: 4`, plus `2` each (`daily_hygiene`, `daily_emotion`, `education`, `weekdays_dates`, `admin_law`, `health`) and `1` each (`daily_health`, `daily_grammar`, `dialogue_history`, `admin_residence`, `kinship`).

---

## 5. Topic Gaps, Semantic Bug Fixes & `s5a`-Verified Lexicon

### 5.1 Current Thin Topics in `train_v28_master.jsonl`
Targeted corpus scans across `151,029` rows found severe under-coverage:
- `T_electric_charcoal_moto`: `10` rows (`đứt dây điện`, `thủng lốp`, `hết xăng`, `hỏng xe` = `0`)
- `T_gambling_loanshark`: `15` rows (`đánh bạc`, `lô đề`, `vay nặng lãi`, `tín dụng đen`, `cầm cố đất`)
- `T_rabies_livestock_epi`: `60` rows (`tiêm phòng dại` = `0`)
- `T_poisoning_firstaid`: `91` rows (`nấm độc`, `lá ngón`, `say sắn` = `0`)
- `T_lost_docs_missing`: `127` rows (`rơi ví`, `mất điện thoại`, `trẻ đi lạc`, `tìm người thân` = `0`)
- `T_border_trafficking_lure`: `233` rows (`lao động chui` = `0`)
- `T_forest_wildlife`: `337` rows (`gỗ lậu`, `bẫy thú` = `0`)
- `T_daily_symptoms_weather`: `540` rows (`sổ mũi` = `0`)
- `T_daily_bargain_change`: `659` rows (`tiền thừa` = `0`)
- `T_interrogation_civilreg`: `1,185` rows (`lấy lời khai`, `khai tử` = `0`)
- `T_daily_farming_cooking`: `1,231` rows

### 5.2 Confirmed Semantic Bugs in `build_v28_master_data.py` (with Exact `s5a` Proof)
| Buggy MVN in `build_v28_master_data.py` | Lines | What V28 Paired It With | Actual `s5a` Attested Meaning & Replacement |
|---|---:|---|---|
| **`Hluôr tơưk`** | L486 (vs L421) | `"Thuốc nổ"` (`L486`) | `s5a` (`262` hits): `hluôr tơưk` = **lửa / đám cháy** (`phax tar hluôr tơưk` = phòng cháy; `tuô hluôr tơưk` = chữa cháy, L421). Attested `"vật liệu nổ"` in `s5a` = **`chuôz zênhx cuz tơưs`** (`20` VI hits). |
| **`pôngz`** | L847, L1905 | `"kẹt núi"` (`Muôx nênhs pôngz sâuv tox`) | `s5a` (`2,270` hits): `pôngz` = **rơi / rớt / bỏ lại** (`pôngz trâu hâur ar` = rơi xuống đất; `pôngz kaz` = bị bỏ lại sau; `Hnuz Pôngz` = phía tây). Attested `"mắc kẹt"` in `s5a` (`38` VI hits) = **`trâus đeis`** / **`tơưv khiar tsik tâu`**. |
| **`xâur` / `Xâur trôngx`** | L279, L570, L655 | `"Khóa cửa"` / `"khóa"` | `s5a` (`28` hits): `Xâur` only occurs as a Hmong name (`Xâur Xênhv Zax`). Attested `"đóng cửa"` in `s5a` (`62` VI hits) = **`cơư trôngx`** (`32` `s5a` hits) / **`cơư kror trôngx`** (`22` `s5a` hits). |
| **`ndax đrêiv`** | L319, L806, L807 | `"Đi thẳng"` (`Muk ndax đrêiv`) | **`0 | 0` unattested**. Attested `"đi thẳng đến..."` in `s5a` = **`muk ciês trâu...`** (`4` VI hits). |
| **`Cơưv jok`** | L427, L898, L922 | `"Họp bản"` | `s5a` (`22` hits): `"tsêr cơưv jok Chít"` = **điểm trường bản Chít** (`cơưv` = học). Attested `"họp bản"` (`52` VI hits) = **`cơưv jêx jok`** (`98` `s5a` hits) and `"hội nghị"` = **`jias cơưv`** (`74` `s5a` hits). |
| **Unattested `0\|0` forms** | — | Synthetic generation danger | Never generate in `vi_to_mvn`: `tuv xav`, `hnaz nhiêx`, `cok bê`, `nhiêx mê`, `kir tâuz hâu`, `cuz tâuz hâu`, `kheik`, `kaw`, `kriz phuôv`, `ntêk ntiv têk` (`0\|0`), `txo grê` (`1\|0`), `đêr tom` (`s5a=0`). |

### 5.3 `AuthIndex` + `s5a`-Attested `VOV4_206CP` Lexicon Blueprint
| Topic | Attested VOV4 MVN Expression | `AuthIndex \| s5a` (`s5a_101k`) | Verified Parallel Meaning |
|---|---|---:|---|
| Daily / Greeting | `uô tsâus` (avoid `uô tsâuk` `4\|2`), `tsik muôx đaz tsi`, `jâuv`, `sơưr`, `đas jos`, `jông siêz` | `358\|225`, `8\|4`, `201\|71`, `5479\|2845`, `3564\|1873`, `1222\|733` | cảm ơn, không có gì, bạn, thức dậy/thăm, khỏe mạnh, vui lòng |
| Daily / Eat & Drink | `hâuk đêx`, `nox mor`, `kêiz hâu siêr`, `nduôr poz cưk chuz` | `63\|22`, `149\|79`, `4\|1` (`s5a=2`), `5\|4` (`s5a=8`) | uống nước, ăn cơm, gà luộc, bánh ngô nướng |
| Daily / Farming | `lêix têz`, `lêix liêx`, `nriêr`, `khơưk`, `tsêz nôngz`, `hlêik blêx`, `jiêz kruôr` | `38\|11`, `43\|10`, `2787\|1766`, `967\|483`, `22\|8`, `16\|9`, `23\|8` | làm nương/cày bừa, gieo hạt, tuốt lúa, làm cỏ |
| Community / Door | `cơưv jêx jok`, `jias cơưv`, `cơư trôngx`, `cơư kror trôngx` | `76\|51` (`98`), `64\|37` (`74`), `35\|16` (`32`), `23\|11` (`22`) | họp bản, hội nghị, đóng cửa |
| Gambling / Debt | `ntâuk lô`, `nhiêx liv siêz`, `thêv`, `nux gri`, `tso txeik` | `3\|3` (`4`), `7\|5` (`10`), `1755\|1013`, `40\|13` (`26`), `22\|15` | đánh lô (`ntâuk lô, đề`), cho vay nặng lãi, vay/nợ, nợ gốc, thả/trả |
| Forest / Wildlife | `jôngr phax phưv`, `ntông`, `txiêr ntông`, `kok ntông`, `luôx`, `por vêv jôngr` | `268\|195`, `3751\|1610`, `s5a=10 VI`, `367\|182`, `378\|155`, `5090\|1922` | rừng phòng hộ, cây, chặt cây, bảo vệ rừng |
| Border / Fraud | `ntus đriv`, `đhâu ntus đriv`, `nziêk đas`, `nênhs txơưr`, `trâus tưx` | `2368\|1504`, `132\|87`, `613\|289`, `165\|88`, `147\|54` | biên giới, vượt biên, lừa đảo, tội phạm/người xấu, bị phạt/bắt |
| Dogs / Livestock / Tox | `đêr tov`, `cxax yuôx phax moz vưv`, `moz ơưk buô`, `tuô lov caz moz`, `ndêz muôx tưx` | `17\|8` (`16`), `807\|428` / `202\|65`, `66\|49`, `106\|48`, `35\|5` (`s5a=2 VI`) | chó cắn (avoid `đêr tom`), tiêm phòng dại, lở mồm long móng, dập dịch, nấm độc |
| Power / Accident / Rescue | `trâus tênhv nquô`, `xor tênhv tu`, `trâus đeis`, `tiv xoz tuô`, `chơưv nênhs`, `kho yêz meir` | `2\|1` (`2`), `7\|4` (`8`), `4\|3`, `3\|3` (`6`), `65\|10`, `2\|1` | điện giật, đứt dây điện, mắc kẹt, sét đánh, cứu người, sửa xe máy |
| Directions / Civil Reg | `muk ciês`, `tuk qox`, `saz xik`, `qơư cêr siz yuôv`, `uô ntâuz ntơưr`, `sâu tsês`, `sâu bê`, `xưv bluô`, `ntơưr kriz xênhz`, `siz zuôr`, `tror muôz` | `s5a=4 VI`, `51\|29`, `16\|5`, `6\|5`, `415\|250`, `319\|180`, `72\|28`, `376\|231`, `8\|5` (`10`), `620\|183`, `68\|33` | đi thẳng, ngã ba, rẽ phải, làm giấy tờ, ghi chép, xử phạt, giấy khai sinh, kết hôn, trả lại |

---

## 6. Actionable Rules for `v28_data_generator`

1. Fix the 5 confirmed semantic bugs in `build_v28_master_data.py` (`hluôr tơưk` != thuốc nổ, `pôngz` != mắc kẹt, `xâur` != khóa cửa, `ndax đrêiv` != đi thẳng, `cơưv jok` != họp bản) using the `s5a`-verified replacements above before scaling `s8a`/`s8b`/`s8d`/`s8e`.
2. Unlock clean unused repo pools (`+111,363` deduplicated strict-clean rows -> `244,138` unique clean pool) per **Plan A (`~273k`)** or optionally run Colab `distill_s6_colab.py` on `s6b` (`40k`) + `s6a` (`42.4k`) for **Plan B (`~285k`)**, keeping long news `<= 36.5%`, `1-2w >= 4.5%`, `1-4w >= 12%`, `5-12w >= 20%`, `MultiTurn >= 41k`, and `RPA M->V == 20k`.
3. Enforce strict `hygiene_v25.LeakGuard` + `dev` disjointness + `rpa_mvn_phonetic.rpa_to_mvn_text()` back-conversion leak checks on every single generated/extracted/RPA row, and NEVER place `MOET_206CP` (unverified), `TQ_variant`, `BSL_variant`, or `RPA` on `vi_to_mvn` targets.
