# AGENTS.md — Lời Bản Offline Vietnamese ↔ Hmong MVN Voice Translator

## Project Overview

**Lời Bản** (internal Android package `vn.caobang.police.monglink` — legacy codename `MongLink`) is a 100% offline, bidirectional Vietnamese ↔ Vietnamese Hmong (**Chữ Mông Việt Nam — MVN / Nghị định 206-CP / Thông tư 34/2020/TT-BGDĐT / VOV4 / VTV5**) AI voice translator built for Công an xã Nguyễn Huệ, Cao Bằng. It runs fully on-device on Android without internet access.

> **Why Voice-First + MVN 206-CP Core (+ RPA M→V Input Comprehension)**:
> - Committee for Ethnic Minority Affairs & UN Women 53-ethnic-group survey: only `24.2%` of Hmong men and `13.9%` of Hmong women are literate in an ethnic script (`~76–86%` rely strictly on speech).
> - Academic field studies in Cao Bằng (Trần Trí Dõi 2020; Nguyễn Văn Hiệp 2024; Sa Thị Thanh Nga): literate Hmong speakers in Cao Bằng are predominantly **Hmong Daw (Mông Trắng)** using community **RPA**, whereas official Vietnamese law, education (TT 34/2020), and media (VOV4/VTV5) mandate **MVN 206-CP** (based on Sa Pa Mông Hoa).
> - **Architecture**: Keep the entire AI output pipeline (`ASR → NMT V→M → TTS`) unified on **100% authentic VOV4 MVN 206-CP** (maximizing 1.8B accuracy and 1:1 Piper VITS phonetics), while training **`mvn_to_vi`-only RPA input comprehension** (`completion_only_loss=True`, so RPA never appears in any loss target!) so users typing either MVN or RPA get accurate Vietnamese translations.

### Core Pipeline Components (Current Staged & Production State)
1. **ASR (Hmong MVN → Text)**:
   - **Production deployed**: Streaming Zipformer2 RNN-T INT8 (`hmong_zipformer_vn/onnx_release_v4/`, `5.81%` WER on unseen frozen-898, **0 hotwords**) in `mobile_app_pkg/android/app/src/main/assets/zipformer/`.
   - **Latest staged (`V7` Heavy-Reverb + RNN-LM)**:
     - `hmong_zipformer_vn/onnx_release_v7_soup50/` (All-rounder: `7.53%` clean, `14.36%` ESC-50 SNR 0dB, `14.73%` phone-mic, `49.44%` heavy reverb)
     - `hmong_zipformer_vn/onnx_release_v7_avg12/` (Field/Reverb king: `12.96%` phone-mic, `44.29%` heavy reverb RT60=0.65s, `8.14%` quiet -28dB, `7.81%` clean)
     - Paired with `mvn_rnn_lm_v2.int8.onnx` and golden **`blank_penalty = 0.40`** (`0/5` silence hallucinations; never use `blank_penalty = 1.0`, which triggers `'ts'` silence hallucinations).
2. **LLM (VI ↔ MVN Translation)**:
   - Student architecture: `tencent/HY-MT1.5-1.8B` / `Hy-MT3-1.8B` (`hunyuan-dense`, `tokenizer.ggml.eos_token_id = 120020`), quantized to **GGUF imatrix `Q4_K_M` (`~1.13 GB`) or `Q5_K_M` (`~1.30 GB`, preferred fidelity `-0.20` chrF vs BF16)**, served locally by Android `libllama-server.so` on port `8080`.
   - **Verified staged GGUFs & baselines**:
     - `V22-Apex (HY-MT1.5)`: `qwen25_hmong_mvn_package/models/gguf/hmong-hy-mt1.5-1.8b-v22-apex-imatrix-q4_k_m.gguf` (`PoliceField24 90.03`, `Hackathon50 81.03`, `Field40 79.43`, `RedTeam80 78.15`, `Blind100 73.55`, `MultiTurn100 61.95`)
     - `V23-Apex Soup50 (Hy-MT3)`: `monglink_v23/hmong-hy-mt3-1.8b-v23-apex-soup50-imatrix-q4_k_m.gguf` (`VOV4Live15 68.99/65.58`, `PoliceField24 75.91`, `Field40 73.68`, `RedTeam80 73.44`, `Hackathon50 79.88`, `Blind100 70.33`, `MultiTurn100 61.99`, **`0/748` RPA**, **`243/243` = 100% digits**). HF dir: `monglink_v23/v23_apex_soup50_hf/`.
     - `V26 (Hy-MT3, 0% seen dev-300 = 67.54)`: All-time record on `VOV4Live15` (`M→V 69.62 / V→M 70.38`) and `Validation` (`56.86 / 59.76`), `225/225` digits, 0 poison — but domain-starved on police/field (`PoliceField24 62.89`, `Field40 52.88`) because 82% of `s4/s4b` was quarantined.
     - **Active datasets for clean Hy-MT3 SFT from `V23-CPT` (`monglink_v23/model-005.safetensors`)**:
       - `qwen25_hmong_mvn_package/data_v26_final/` (26-gate clean baseline)
       - `qwen25_hmong_mvn_package/data_v27_clean_from_cpt/` (`132k` rows, adds `S7` + `1.5x` MultiTurn)
       - **`qwen25_hmong_mvn_package/data_v28_master/` (RECOMMENDED — Master all-domain coverage + `1–2w`/`3–9w` short spoken + Northern highland/police/proper names + surgical rescue + RPA `M→V`-only, audited by `audit_v28_master.py`)**.
3. **TTS (Hmong MVN → Audio)**:
   - **Production deployed**: Piper VITS Hmong Voice-1 (`hmong_piper_vn/voice1_9h/hmong_voice1_ft9h_e924_sherpa.onnx`, `RTF=0.023`) in `mobile_app_pkg/android/app/src/main/assets/vits/`.
   - **Latest staged (`V4` Micro-LR Soup)**: `hmong_piper_vn/voice1_v4_microlr_soup/soup_ep02_25_ep05_50_ep17_25_sherpa.onnx` (`noiseScale = 0.50f`, `noiseScaleW = 0.65f`).
   - Vietnamese TTS uses Android Native `TextToSpeech` (`vi-VN`).
4. **Mobile App (`mobile_app_pkg/`)**:
   - App display name: **Lời Bản** (`strings.xml`, `capacitor.config.json`, `index.html`, `manifest.json`). Keep internal Android `appId` (`vn.caobang.police.monglink`) and `localStorage` keys intact for backward compatibility.
   - Capacitor 8 + vanilla ES-module frontend (`js/services/translatorService.js`, includes `splitIntoTranslationChunks(text, 42)` for long propaganda paragraphs) + Android Java native engines (`MainActivity.java`, `LlamaEngineManager.java`, `ZipformerEngineManager.java`, `VitsPiperEngineManager.java`).

---

## Hard Engineering Rules (NEVER VIOLATE)

- **ZERO hardcoding & ZERO hotwords**: Never add translation lookup tables, post-translation regex word patches, prompt glossary stuffing, or ASR hotword files (`hotwords.txt` / `bpe.vocab`). All translation and speech accuracy must come purely from model weights trained on clean data.
- **ZERO test leakage**: Every dataset builder & auditor MUST assert `leak_hits == 0` (`exact`, `containment`, `5/6-gram`, `short edit`) AND `jaccard < 0.80` (for `>= 6` words) against **all 1,028+ protected test strings** (`qwen25_hmong_mvn_package/data_v25_hy_mt3/protected_strings_v25.json`) covering all **8 unseen suites (`748+` cases)**: `Raw324`, `PoliceField24`, `FieldPropaganda40`, `RedTeam80`, `UserLive30`, `HackathonJudge50`, `Blind100`, `MultiTurn100`, and any future blind suites.
  - **RPA Back-Conversion Leak Rule**: For ANY `mvn_to_vi` RPA-input row, ALWAYS convert the RPA prompt back to MVN (`rpa_mvn_phonetic.rpa_to_mvn_text()`) and verify ZERO leak against `LeakGuard` AND ZERO overlap against `dev`!
- **NEVER trust a generator's self-audit**: Any new dataset (`V28+`) MUST follow the **2-Agent Generator + Independent Adversarial Auditor** protocol (`build_v28_master_data.py` → `audit_v28_master.py` + `>= 60` human-inspected random samples across every new/rescued shard) and achieve `VERDICT: PASS` before training.
- **Do not deploy new models into Android APK assets unless the user explicitly asks** — stage verified models cleanly on disk first.
- **Disk hygiene**: Always keep Windows `C:` free space `>= 100 GB`. Delete temporary `*_tmp_f16.gguf` and superseded intermediate HF checkpoints immediately after quantization/verification.
- **Git safety**: NEVER commit or push `slide_bao_cao_loi_ban.html`.

---

## Playbook: What Future Agents Should Do (Standard Workflow)

When picking up work on **Lời Bản**, follow this exact priority order:

1. **Before touching any data**: Check `qwen25_hmong_mvn_package/data_v28_master/manifest_v28_master.json` and run `python -X utf8 qwen25_hmong_mvn_package\g4_v25\audit_v28_master.py`. Never ship or train on a dataset with any P0/P1 audit failure.
2. **Training on Colab (`RTX PRO 6000 Blackwell 96 GB` or `A100 80 GB`)**:
   - Always train clean from **`V23-CPT` (`model-005.safetensors`)** with `--strict-base-check` (expect `CPT_OK`: `chrF ~33.8`, `NLL ~1.89`).
   - Always pass **`--quants Q4_K_M,Q5_K_M`** (skipping slow `Q6_K`/`Q8_0`) and coarse `--save-steps` (e.g. `2064`–`2400`) to avoid bloating Google Drive with redundant shards.
   - Always ship a **self-contained Colab ZIP** preserving repo paths (`train_v25_colab.py`, `hygiene_v25.py`, `hygiene_v23.py`, `protected_strings_v25.json`, `hy_mt3_base_config/`, `soup_hy_mt3_v26_v23.py`, plus `train_*.jsonl` & `dev_*.jsonl`).
3. **Post-Training Evaluation & Weight Soup**:
   - Evaluate ALL 8 unseen suites (`748+` cases) on GPU (`-ngl 99`; takes ~95s on Colab G4).
   - Compare directly against `V22-Apex`, `V23-Apex Soup50`, and `V26`.
   - If the fresh clean model beats `V26` on `VOV4Live15`/`Validation` + `MultiTurn100` + `RPA M→V` but still trails `V23-Apex Soup50` on stress suites, run **Same-Basin Weight Soup** (`soup_hy_mt3_v26_v23.py`, FP32 blend at `alpha = 0.50` and `0.35` with `monglink_v23/v23_apex_soup50_hf`), export imatrix `Q4_K_M` + `Q5_K_M`, and re-evaluate all 8 suites.
   - **Rule**: ONLY soup models sharing the exact `V23-CPT` ancestor (`model-005.safetensors`) AND verified `0` RPA on outputs. NEVER soup with dirty `data_v12` legacy models.
4. **App Integration & Release (ONLY when user explicitly asks to deploy)**:
   - Keep `mobile_app_pkg/js/services/translatorService.js` synced to `mobile_app_pkg/android/app/src/main/assets/public/js/services/translatorService.js`.
   - Run JS unit tests + Android `.\gradlew.bat compileDebugJavaWithJavac`.
   - Deploy winning `Q5_K_M` (or `Q4_K_M`) GGUF, `ASR V7` (`onnx_release_v7_avg12` or `soup50` + `mvn_rnn_lm_v2.int8.onnx` with `blank_penalty = 0.40`), and `TTS V4` (`soup_ep02_25_ep05_50_ep17_25_sherpa.onnx`, `noiseScale = 0.50f`, `noiseScaleW = 0.65f`).

---

## Data Generation, Phonetic & Linguistic Rules (MANDATORY)

### 1. Immutable Modular Shards & V28 Pipeline Layout
NEVER re-scan raw `data_v12` / `data_v10` / `data_corpus_30k`. Reuse modular shards (`legacy_purified`, `new_v21_shards`, `new_v22_shards`, `s5a`, `s5b`) via `hygiene_v25.py`:

```text
qwen25_hmong_mvn_package/
├── g4_v25/
│   ├── hygiene_v25.py                   # LeakGuard (1,028 protected strings), AuthIndex, RPA/EN/copy detectors
│   ├── rpa_mvn_phonetic.py              # Verified Decree 206-CP <-> RPA phonetic converter (M->V input ONLY!)
│   ├── build_v26_final_data.py          # 26-gate clean baseline builder
│   ├── build_v28_master_data.py         # V28 Master builder (clean core + surgical rescue + S7 + S8a/b/c/d)
│   ├── audit_v28_master.py              # Independent adversarial auditor (must print VERDICT: PASS)
│   ├── train_v25_colab.py               # Colab G4/A100 full SFT + imatrix GGUF export (--quants Q4_K_M,Q5_K_M)
│   ├── soup_hy_mt3_v26_v23.py           # FP32 same-basin weight soup for Hy-MT3-1.8B
│   ├── WEB_ATTESTATION_V25.md           # Web-verified MVN attestation report (80 concepts, VOV4/BSL/TQ444/MOET)
│   └── V23_CHECKPOINT_IDENTITY.md       # Exact mapping: model-005 = V23-CPT, model-003 = V23-SFT, model-004 = V23-CPO
└── data_v28_master/
    ├── train_v28_master.jsonl           # Full V28 Master training set (~150k rows, 0 leak, 0 V->M RPA/poison)
    ├── dev_v28_master.jsonl             # 2,000 disjoint dev rows (0 overlap on vi/mvn/history)
    └── manifest_v28_master.json         # Full verification asserts, shard breakdown, histograms, topic coverage
```

### 2. Evidence-Backed MVN 206-CP Orthography (VOV4 Standard vs Refuted & False-Friend Traps)
Every `vi_to_mvn` target MUST be **100% authentic VOV4 MVN 206-CP** (`0` RPA, `0` BSL/TQ spelling drift). Regional MVN variants (`BSL`: `thiaz, nhiax, UBPX, đaiv`; `TQ`: `nhaz, sez, mul, cxiêz`) and clean phonetic **RPA** (`s8d_rpa_input_m2v_only`) are **accepted ONLY on `mvn_to_vi` inputs** and **strictly blocked on `vi_to_mvn` targets**.

#### Confirmed Authentic VOV4 MVN Forms (`WEB_ATTESTATION_V25.md` & `s5a` Concordances)
| Banned RPA / Refuted Form | Required Authentic VOV4 MVN Form | Vietnamese Meaning |
|---|---|---|
| `ntxuav`, **`ntxuôr` (refuted!)** | **`nzuôr`** (`nzuôr têk`, `nzuôr muôs`) | rửa (tay, mặt, vết thương) |
| `raws plab`, **`râur plaz` (refuted!)** | **`trơưk plaz`** / `thox plaz` | tiêu chảy |
| `nplaum`, **`nplơưz` (refuted!)** | **`blâuv`** (`cxur blâuv`, `blêx blâuv`) | nếp (gạo nếp, thóc nếp) |
| `yooj yim` | `zôngx ziv` | dễ, dễ dàng |
| `hlawv` | `hlơưr` | đốt (nương, lửa, than) |
| `saz pêz` (wrong!) / `saz laug` | **`saz xik`** (phải) / **`saz lâus`** (trái) | bên phải / bên trái (`cheik` = rẽ) |
| `qhov trôngr` / `qhov rooj` | **`kror trôngx`** (cửa) / **`trôngx vas`** (cổng) | cửa nhà ≠ cổng |
| `đas nziêk` (reversed!) | **`nziêk đas`** | lừa đảo |
| — | **`ntus đriv`** (`đhâu ntus đriv` = qua biên giới) | biên giới (**NEVER** conflate with nước ngoài!) |
| — | **`saz đrâuv têz qơưk`** (short: `đrâuv têz qơưk`) | nước ngoài (attested VOV4 ↔ VOV.vn) |
| — | **`tạm trú`**, **`căn cước công dân`**, **`VNeID`**, **`Công an xã`** | hành chính / cư trú (VOV4/BSL loans) |
| `hnuz ziv` (standalone), `hnuz chủ nhật` | **`hnuz ciêz`** (Chủ nhật); dates `hnuz DD/MM`, `hli N`, `shông YYYY` | Chủ nhật / ngày tháng (`ziv hnuz ziv` = ngày càng) |
| `sim` (RPA!) | **`siv`** (`auth_hits=1,393`) | thử |
| bare `Tsi <V>` for *"Chưa"* | **`Tsi tâu <V>`** (`1,472` corpus hits) | chưa + động từ (`Tsi <V>` = không) |
| `aoz` / `ôz`, `iz pua` | **`oz`** (2), **`trâu`** (6), **`ziv`** (8), **`chuôx`** (9), **`cxênhz`** (1000) | core numbers |
| `lub`, `koj`, `kuv`, `peb`, `lawv`, `mus`, `tsis`, `xyoo`, `cem`, `txias` | `luz`, `côx`, `cur`, `pêz`, `lơưr`, `muk`, `tsik`/`tsi`, `shông`, `cêr`, `no` | core MVN function words |

#### Quarantined Synthetic Poisons & Proven False-Friend Traps (NEVER Synthesize Without `s5a` Concordance Proof!)
Before using ANY MVN content word in synthetic data, **verify its exact aligned meaning in `s5a` parallel concordances** (not just `AuthIndex` frequency!). Hard lessons caught by adversarial audit:
- **`tov qaz` / `tov kaz`**: means **`"sau / sau đó / sau khi"`** (`1,222` authentic rows) — **NEVER** pair with `"nợ"`.
- **`hur si`**: means **`"sạch / toàn bộ"`** (`Nzuôr têk hur si`) — **NEVER** pair with `"khỏe / mệt"`.
- **`khơưv`**: means **`"hàng hóa / đồ đạc"`** (`RPA khoom`) — **NEVER** use for `"khóa cửa/cổng"`.
- **`phôngv`**: means **`"phát biểu / chúc / phong"`** — **NEVER** use for `"khẩu súng"` or `"vật liệu nổ"`.
- **`qir`**: means **`"nguyên nhân / khởi đầu"`** — **NEVER** use for `"buộc garô"` or `"chìa khóa"`.
- **`ntêk`**: means **`"bắt giữ"`** (`ntêk cxov`, `RPA ntes`) — **NEVER** use for `"muối"`.
- **`hâur`**: means **`"trong"`** — **NEVER** use for `"ngoài"`.
- **`tuô`**: means **`"giết / mổ / dập tắt"`** — **NEVER** use for `"cưa đục bom"`.
- **`đêiv`**: bare `N đêiv` means **`"N tờ"`** (`đêiv` = đồng ONLY after `cxênhz / triệu / tỷ`).
- **`txơưk mêt`**, **`khuôv trôngx vas`**, **`Muk jông nar`**, **`Nhoz jông` ↔ `"ngủ ngon"`**, **`hnuz thứ N`**: 0 attestations — stay quarantined.

### 3. Official Decree 206-CP ↔ RPA Phonetic Rules (Verified via Trần Trí Dõi 2020 & MOET TT 34/2020)
When generating `s8d_rpa_input_m2v_only` (or any future RPA→MVN input normalizer):
- **7 RPA tones** (`b, j, v, s, g, m, Ø`), NOT 8 (`-d` is ONLY the sandhi allophone `ntawm→ntawd`!). MVN `-l` maps to **`-s` or `-g`** (`Hmôngz Lênhl → Moob Leeg`, `niêv lâul → niam laus`, `njêl → ntses`, `lul → lus`) — NEVER fake `-d` (`laud/Leed/ntsed`).
- **Lexical/consonant guards**: `fêv → phem` (not `fem`), `phâuk → faus` (not `phaus`), `qiv → qiv` (not `chim` = angry!), `njo → nco` (not `ntso`).
- **Normalize MVN-spelled Vietnamese loans BEFORE RPA conversion**: `xar → xã` (NEVER `xav` = want/think!), `canr bôv → cán bộ` (NEVER `Canr npom`), `đăng cir → đăng ký` (NEVER `đăng kiv`), `cir (kg) → kilo`, `Côx hôiv → Quốc hội` (NEVER `Koj hôiv`).
- **Skip diacritic-stripped MVN rows** (`hygiene_v25.stripped_mvn()`) before converting to RPA, and **reject** any converted RPA row retaining MVN diacritics or unconverted MVN tone codas.

### 4. Mandatory Hygiene, Rescue & Structural Gates
1. **Zero Foreign Script / Mojibake / Typo Leaks**: Hard-reject CJK, Thai/Lao, Cyrillic, unintended English in MVN, inline punctuation typos (`;âus`), 3x word repetitions, Tatoeba western names (note: Hmong RPA `tom` = "cắn/ở" is NOT western name "Tom"!), and MVN tokens leaked into Vietnamese targets.
2. **Surgical Rescue (`unattested_copy`-only)**: When computing Vietnamese copy ratios, **exclude digits and acronyms from the denominator** (otherwise phone numbers & license plates hide 50%+ Vietnamese loanword soup!). Keep `vi_only_rat <= 0.30` and `raw_ov_rat <= 0.35`; reject raw VI dates (`ngày DD tháng MM`), `ub`, and truncated trailing letters.
3. **Direction, Length & Domain Balance**: Keep `vi_to_mvn` within `45–55%`; target `1–2w >= 4.5%`, `1–4w >= 11%`, `31+w >= 20%`; ensure balanced coverage across Northern highland life (`lợn/heo`, `bắp ngô`, `nương rẫy`, `thịt trâu gác bếp`, `mèn mén`, `rượu/bia`), police/law/emergencies (`ăn trộm/ăn cắp`, `cháy nhà`, `thuốc nổ`, `tàng trữ súng`, `trồng thuốc phiện`, `vượt biên`, `kẹt/lạc trên núi`, `hết hạn bằng lái`, `tảo hôn`, `tiết canh`, `tiêu chảy`, `lừa đảo/OTP`, `tạm trú/CCCD/VNeID`), directions (`bên trái/phải`, `hướng này/đó/kia`, `đi thẳng`, `quay lại`), prices (`ngàn/nghìn/Việt Nam đồng/VNĐ`), and verbatim preservation of Hmong personal names & hamlet names.
4. **Exact Digit Preservation**: Strip Vietnamese thousands dots (`\b(\d{1,3})\.(\d{3})\b` → `\1\2`) before comparing digit multisets; reject any mismatch.

---

## Model Prompt Formats & Training Conventions

### Prompt Templates (EXACT — Do Not Modify)
- **Student `HY-MT1.5-1.8B` & `Hy-MT3-1.8B`** (`tokenizer.ggml.eos_token_id = 120020`):
  ```text
  <｜hy_begin▁of▁sentence｜>Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>{tgt}<｜hy_place▁holder▁no▁2｜>
  ```
- **Teacher `tencent/HY-MT1.5-7B`** (`eos_token_id = 127960`):
  ```text
  <|startoftext|>Bạn là hệ thống dịch thuật song ngữ chính xác giữa tiếng Việt và tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN). Chỉ trả về bản dịch tự nhiên sang ngôn ngữ đích.<|extra_4|>{inst}\n{src}<|extra_0|>{tgt}<|eos|>
  ```
- `{inst}` values:
  - V→M: `Dịch từ tiếng Việt sang tiếng Mông (Chữ Mông Việt Nam):`
  - M→V: `Dịch từ tiếng Mông (Chữ Mông Việt Nam) sang tiếng Việt:`

### Proven Training & Quantization Rules
- **Clean CPT Base Rule**:
  - `Hy-MT3-1.8B` SFT: ALWAYS start directly from **`V23-CPT` (`monglink_v23/model-005.safetensors`)** — NEVER fine-tune on top of `V23-SFT` (`model-003.safetensors`) or collapsed `V23-CPO` (`model-004.safetensors`).
  - `HY-MT1.5-1.8B` SFT: start from `qwen25_hmong_mvn_package/merged_hy_mt_1_8b_v6_cpt`.
- **No Unanchored Small-Batch DPO/RPO or Noisy On-Policy CPO**: Use clean full-parameter SFT + Same-Basin Weight Soup.
- **Colab G4 Blackwell (`RTX PRO 6000 96 GB`)**: `master=fp32`, `optim=adamw_torch_fused`, `gc=off`, `batch_size=32`, `grad_accum=2`, `token_budget=12288`, `lr=2e-5`, `epochs=2.0`, `completion_only_loss=True`, `--quants Q4_K_M,Q5_K_M`, pinned `llama.cpp` commit `6d8a8886fa44a4a404c58ace93052ea680193981` (`-DCMAKE_CUDA_ARCHITECTURES=120a-real`).
- **Local PC (`RTX 5070 Ti 16 GB VRAM`, Windows)**: `bf16=True`, `optim="adamw_bnb_8bit"`, `gradient_checkpointing=True`, `per_device_train_batch_size=4`, `gradient_accumulation_steps=8`, `completion_only_loss=True`, `dataloader_num_workers=0`, `dataloader_pin_memory=False`.
- **Imatrix Calibration Rule**: ALWAYS calibrate with the **EXACT student chat template** (`monglink_v23/imatrix_calib_v23_chattemplate.txt` or `imatrix_calib_v25.txt`) — plain-text calibration degrades `PoliceField24` by `-7.7` chrF++.
- **GGUF Export Mandatory Post-Step**: After EVERY `convert_hf_to_gguf.py` and `llama-quantize.exe`, enforce EOS `120020`:
  ```powershell
  python $env:TEMP\monglink-llama-cpp-converter\gguf-py\gguf\scripts\gguf_set_metadata.py <out.gguf> tokenizer.ggml.eos_token_id 120020 --force
  ```

---

## TTS & ASR Critical Gotchas

- **Piper VITS Hmong Voice-1 (`e924` / `V4 micro-LR soup`)**:
  - Character frontend (`has_espeak=0`, `dataDir=""`), **174 NFD lowercase symbols** (`tokens.txt`).
  - Input text MUST be **Unicode NFD + lowercase** — sending NFC silently drops accented vowels (`ô, ơ, ư, ê, â`) and doubles CER (`13% → 35%`).
  - Verbalizer in `VitsPiperEngineManager.java`: grouped `spellDigits()` (`4-3-3` for 10-digit phones, `3-3-3-3` for 12-digit CCCD, grouped license plates), `VNĐ`/`VND`/`(\d)đ\b` → `đồng`, acronyms (`AI`, `CCCD`, `VNeID`, `OTP`, `QR`, `Zalo`), strip Vietnamese thousands dots BEFORE decimals, percentages, comma decimals, plain integers up to `triệu`.
  - Never fine-tune `e924` with default `piper_train` LR (`2e-4`) or altered silence trimming — only micro-LR `2e-5` preserving original 9h text/audio.
- **Streaming Zipformer ASR (`V4` deployed / `V7` staged)**:
  - **0 hotwords** always.
  - With `mvn_rnn_lm_v2.int8.onnx`, use **`blank_penalty = 0.40`** (`0/5` silence hallucinations).
  - Inside `train_zipformer_v2.py` (`--enable-heavy-reverb-aug`), keep `apply_heavy_reverb_fbank_aug` wrapped in `torch.amp.autocast("cuda", enabled=False)` with `clamp(min=1e-7)` to prevent FP16 underflow NaN.

---

## Commands (Build, Audit, Soup, Test & Benchmark)

### V28 Master Data Build & Adversarial Audit
```powershell
python -X utf8 -u qwen25_hmong_mvn_package\g4_v25\rpa_mvn_phonetic.py
python -X utf8 -u qwen25_hmong_mvn_package\g4_v25\build_v28_master_data.py
python -X utf8 -u qwen25_hmong_mvn_package\g4_v25\audit_v28_master.py
```

### Same-Basin Weight Soup (`V27/V28` + `V23-Apex Soup50`)
```powershell
python -X utf8 qwen25_hmong_mvn_package\g4_v25\soup_hy_mt3_v26_v23.py `
  --model-a <path_to_v27_or_v28_model.safetensors> `
  --model-b monglink_v23\v23_apex_soup50_hf `
  --alpha 0.50 `
  --out monglink_v23\v28_v23_soup50_hf
```

### Mobile App Unit Tests & Android Compile
```powershell
cd mobile_app_pkg
node --experimental-vm-modules --test test\audio-resampling.cjs test\chat-voice-turn.cjs test\translation-stream.cjs

# Always sync edited JS files to Capacitor Android assets
Copy-Item js\services\translatorService.js android\app\src\main\assets\public\js\services\translatorService.js

# Verify Android Java compilation
cd android
.\gradlew.bat compileDebugJavaWithJavac
```

### LLM Evaluation Suite (ALL 8 Suites — 748 Unseen Cases)
```powershell
python -u evaluation\eval_v4_raw_q8.py --prompt-style hy_mt --gguf "tag=<model.gguf>" --output evaluation\daily_qa_round\<tag>_raw.json
python -u evaluation\eval_police_field_24.py --prompt-style hy_mt --gguf <model.gguf> --output evaluation\daily_qa_round\<tag>_police_field_24.json
python -u evaluation\field_propaganda_stress_40.py --gguf <model.gguf> --out evaluation\daily_qa_round\field40_<tag>.json
python -u evaluation\redteam_stress_80.py --gguf <model.gguf> --out evaluation\daily_qa_round\redteam_stress_80_<tag>.json
python -u evaluation\run_user_live_stress_30.py --gguf <model.gguf> --out evaluation\daily_qa_round\user_live_stress_30_<tag>.json
python -u evaluation\hackathon_judge_stress_50.py --gguf <model.gguf> --out evaluation\daily_qa_round\hackathon_judge_50_<tag>.json
python -u evaluation\eval_v21_blind_100.py --gguf <model.gguf> --out evaluation\daily_qa_round\blind100_<tag>.json
python -u evaluation\eval_v23_multiturn_100.py --gguf <model.gguf> --out evaluation\daily_qa_round\multiturn100_<tag>.json
```

### Environment Gotchas (Windows & WSL2)
- Windows PowerShell 5.1 does NOT support `&&` or `||`; use `; if ($LASTEXITCODE -eq 0) { ... }` or standalone `.py`/`.ps1` scripts.
- WSL2 Piper/ASR training environment: `wsl -d Ubuntu -u adaptive` with venv `/home/adaptive/venvs/piper_vn` (`torch 2.11.0+cu128`).

---

## Presentation & Chart Design Rules (MANDATORY)

1. **Model Name vs. Version Rule**:
   - **Different architectures are NEVER called `Version 1 / 2 / 3 / 4`** — name them directly by architecture: **`Qwen2.5-3B`**, **`Sailor2-1B`**, **`HY-MT1.5-1.8B`**, **`Hy-MT3-1.8B`**.
   - **Use `V1, V2, V3...` ONLY for upgrades within the SAME model architecture** (e.g., `Hy-MT3-1.8B V1 → V2`, `Zipformer V1 → V2`, `Piper VITS V1 → V2`). Never expose messy internal experiment tags (`V10.1`, `V14.3`, `V26`, `V28`) on external slides.
2. **Unified Model & Pillar Color Palette (NEVER deviate)**:
   - `Qwen2.5-3B`: Slate `#64748B`
   - `Sailor2-1B`: Sky Blue `#0284C7`
   - `HY-MT1.5-1.8B`: Royal Indigo `#4F46E5`
   - `Hy-MT3-1.8B` (Champion): Deep Teal `#0F766E`
   - 3 Core Pillars: **ASR** `#0D9488`, **LLM** `#4F46E5`, **TTS** `#D97706`
   - Typography & Canvas: Title/Label `#0F172A`, Subtitle/Muted `#475569`, Grid `#E2E8F0`, Canvas `#FFFFFF`.
3. **Zero Parentheses Clutter Rule**:
   - Do NOT wrap units, tags, or metadata in parentheses `(...)` across chart titles, axis labels, bar labels, or captions.
   - Use clean line breaks, middle dots `·`, or concise subtitles instead (e.g., `1,21 GB · Q5_K_M`, `MacroAvg12 chrF++`, `Tổng 187.731 mẫu · 0% rò rỉ kiểm thử`).
