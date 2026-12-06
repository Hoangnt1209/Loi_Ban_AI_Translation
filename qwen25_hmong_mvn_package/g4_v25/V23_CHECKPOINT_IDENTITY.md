# V23 checkpoint identity: model-003 / model-004 / model-005

Date: 2026-12-05. Scope: identify the three Hy-MT3-1.8B (HunYuanDenseV1, BF16, 354 tensors, tied embeddings) checkpoints in
`monglink_v23/` that came from the Colab G4 run with no recorded names.

## Verdict

| File | Identity | Pipeline stage / original Colab dir | Confidence |
|---|---|---|---|
| `model-005.safetensors` | **CPT** (monolingual MVN continued pre-training, no translation SFT) | `student_cpt` -> `models/hy_mt3_1_8b_v23_cpt` | very high |
| `model-003.safetensors` | **SFT** (full-parameter translation SFT, initialised from the CPT) | `student_sft` -> `models/hy_mt3_1_8b_v23_sft` | high |
| `model-004.safetensors` | **CPO** (SFT + CPO, `cpo_alpha=1.0`, `beta=0.1`, lr 3e-6) | `student_cpo` -> `models/hy_mt3_1_8b_v23_blackwell_cpo` | high |

Lineage: `tencent/Hy-MT3-1.8B` -> **005 (CPT)** -> **003 (SFT)** -> **004 (CPO)**.

What this means for the existing work:
- `monglink_v23/v23_sft_hf/model.safetensors` is a hardlink to `model-003` (same file ID `23080948090611510`; the link is made in
  `export_and_eval_v23_sft.ps1`). So the "V23-SFT" label used by `export_and_eval_v23_sft.ps1`, `build_v23_sft_imatrix.ps1`,
  `train_v23_apex_polish.py` and `train_v24_hy_mt3_apex.py` was **correct**. V23-apex and V24 were trained on top of the real SFT
  checkpoint, not on the CPT or the CPO checkpoint.
- The `*-v23-blackwell-imatrix-q4_k_m.gguf` export comes from the pipeline's `export_gguf` stage, which uses
  `hy_mt3_1_8b_v23_blackwell_cpo` when that folder exists. That makes it the CPO model (004), not the SFT model.
- Independent GGUF check (reviewer): the local `*-v23-blackwell-imatrix-q4_k_m.gguf` has CRC32 `5f615abc`, the same as the 18:44
  copy in `-1-002.zip` (not the older 11:31 copy in `T233751Z-1-001.zip`, CRC `7f8f5b42`). After dequantizing 56 attn/mlp tensors
  (every 4th layer), it is closer to **004** than to 003 on all 56 of them. `*-v23-sft-q4_k_m.gguf` and `*-v23-sft-imatrix-q4_k_m.gguf`
  are closer to **003** on all 56. That fits 004 = `blackwell_cpo` output and 003 = SFT.
- For V25 on Colab: if you want a Hy-MT3 starting point that has seen MVN but has not been trained on the poisoned V23
  translation data, **005 (CPT)** is the candidate. It was trained only on authentic monolingual MVN (`_vi_` sources removed, V23
  blocklist-filtered). **However, it does NOT meet the V25 zero-leak standard** (see side finding 3: 1,648 of its training lines are
  flagged by `hygiene_v25.LeakGuard`). For a strict zero-leak V25 run, re-run CPT from base on Colab with the V25 guard.
  Do not start from 003 or 004: both absorbed `train_v23_platinum` (289,859 rows) and its known poison.

## Evidence

### (b) Expected magnitudes from the pipeline and the recovered `training_args.bin`

I unpickled the three `training_args.bin` files from the backup zips with a restricted unpickler that runs no code
(`-1-006.zip` cpo, `-1-007.zip` cpt, `-1-008.zip` sft). Their settings match `g4_v23/run_v23_pipeline.py`:

| Stage | Config class | Init | LR (cosine) | Epochs | Eff. batch | Rows | ~Optimizer steps |
|---|---|---|---|---|---|---|---|
| CPT | SFTConfig, `completion_only_loss=None`, max_len 512 | base Hy-MT3-1.8B | 1.2e-5 | 1 | 16x4=64 | 99,018 auth MVN lines (99,027 non-`_vi_` minus V23 filters: >=5 words, CJK, hard-RPA, `is_leaked`; `clean_mvn_rpa` rewrote 0) | ~1,550 |
| SFT | SFTConfig, `completion_only_loss=True`, max_len 768 | CPT dir (if present) | 2e-5 | 2 | 16x4=64 | 289,859 (`train_v23_platinum.jsonl`) | ~9,060 |
| CPO | CPOConfig, `cpo_alpha=1.0`, `beta=0.1`, sigmoid | SFT dir | 3e-6 | 1 | 8x4=32 | 6,929 (`s5c_onpolicy_cpo_triples.jsonl`) | ~217 |

Predicted geometry: CPT stays close to base. SFT moves far from both base and CPT. CPO is a tiny step away from SFT, so
d(SFT,CPO) << d(base,CPT) << d(CPT,SFT). If SFT started from CPT, the SFT delta should contain the CPT delta.

Zip timestamps (Colab, UTC): cpt files 15:58-15:59, sft 18:29, cpo 18:41, all on 2026-12-04. Only 12 minutes passed between SFT
and CPO, which fits ~217 CPO steps.

### (a) Weight distances (fp32 on GPU, all 354 tensors, base = `tencent/Hy-MT3-1.8B` `model.safetensors` from HF)

| Pair | total L2 | rel. to ‖base‖ | embed | attn | mlp |
|---|---|---|---|---|---|
| base - 005 | **6.848** | 0.95% | 3.69 | 2.67 | 5.11 |
| base - 003 | 19.199 | 2.65% | 7.76 | 8.37 | 15.44 |
| base - 004 | 19.202 | 2.65% | 7.76 | 8.37 | 15.44 |
| 003 - 005 | 17.306 | 2.39% | 5.72 | 7.85 | 14.32 |
| 004 - 005 | 17.309 | 2.39% | 5.72 | 7.85 | 14.33 |
| 003 - 004 | **0.270** | 0.04% | 0.022 | 0.144 | 0.227 |

Deltas from base (D_x = W_x - W_base):
- cos(D003, D004) = 0.9999. The two are the same model up to a very small step.
- cos(D003, D005) = 0.441, and <D003, D005> / ‖D005‖² = **1.237**. The SFT delta contains all of the CPT delta and goes further
  along it. This is the signature of "SFT initialised from CPT". The Pythagoras check also holds:
  6.848² + 17.306² + 2·(1.237-1)·6.848² = 368.6 = 19.199².
- ‖D004‖ > ‖D003‖ (19.2022 vs 19.1988), and <D004, D003> / ‖D003‖² = 1.0001. This means 004 = 003 plus a small extra step,
  not the other way round.
- Per layer, the 003-004 distance is spread across all 32 layers (L0 0.032, L15 0.064, L31 0.052) and is tiny in the embeddings
  (0.022). That fits a short low-LR full-parameter preference stage, not a soup or a partial reload.

The measured ordering is d(003,004)=0.27 << d(base,005)=6.85 << d(005,003)=17.3, which is exactly the predicted
CPO << CPT << SFT ordering.

### (c) Behavioural probe: local RTX 5070 Ti, BF16, transformers, one model per process, greedy decoding

Config and tokenizer come from `monglink_v23/v23_sft_hf`. Prompts use the exact student template
(`<｜hy_begin▁of▁sentence｜>SYS<｜hy_place▁holder▁no▁3｜><｜hy_User｜>{inst}\n{src}<｜hy_Assistant｜>`), eos 120020.
Probe data comes from TRAINING files only, never from the test suites:
- 10 V->M and 10 M->V single-turn rows sampled from `train_v23_platinum.jsonl`, using the stored prompt and completion.
- 50 authentic MVN lines (8-40 words) from `untapped_authentic_mvn.jsonl`, with `_vi_` sources removed.
- 200 CPO triples from `s5c_onpolicy_cpo_triples.jsonl`.

| Metric | base | **005** | **003** | **004** |
|---|---|---|---|---|
| Authentic-MVN LM: NLL/token (PPL) | 5.659 (286.8) | **1.668 (5.30)** | 1.849 (6.35) | 1.863 (6.45) |
| V->M chrF++ vs training reference (10) | 15.2 | 16.9 | **72.5** | 68.3 |
| M->V chrF++ vs training reference (10) | 19.3 | 19.7 | **78.5** | 74.2 |
| Gold-completion NLL/token, V->M | 5.39 | 2.00 | **0.43** | 0.49 |
| Gold-completion NLL/token, M->V | 2.13 | 1.93 | **0.21** | 0.24 |
| CPO triples: chosen NLL/token | 4.06 | 2.08 | 0.503 | 0.544 |
| CPO triples: rejected NLL/token | 3.85 | 1.85 | 0.194 | **0.324** |
| CPO triples: mean margin logp(chosen)-logp(rejected), nats | -21.9 | -18.0 | -19.8 | **-14.6** |
| CPO triples: chosen > rejected (len-norm) win rate | 38% | 26% | 8% | **16.5%** |
| Greedy output == stored `rejected` (40 triples) | 0 | 0 | **14** | 10 |

Replication with a second probe sample (seed 777, different rows, `scratchpad\v25_reviewE\probe_m00*.json`):
- LM PPL: 005 = 4.95, 003 = 6.21, 004 = 6.30.
- V->M chrF++: 005 = 10.3, 003 = 76.0, 004 = 65.7.
- CPO margin: 003 = -18.0, 004 = -12.8.
- Rejected NLL: 003 = 0.194, 004 = 0.325.
- Greedy output == `rejected`: 003 = 14/40, 004 = 3/40.

Every metric points the same way as in the first sample.

How to read the table:
- **005 = CPT.** It is by far the best language model on authentic MVN (PPL 5.30, against 6.35/6.45 for the translation models and
  286.8 for base). It does not translate. On V->M it mostly echoes or paraphrases the Vietnamese source
  ("Cán bộ có thể giải thích bằng câu ngắn …" returned unchanged; "Doanh nghiệp đề nghị tỉnh làm rõ thông tin …" returned in
  Vietnamese). On M->V it often keeps writing Hmong ("Cur puôk sau tuk xor tongx cur tuk khenhx tov kaz ndo tau.",
  "Hội đồng không so kriz uô tov kaz …"). Its chrF++ is at base level. It still emits EOS (EOS rate 100%) because base
  Hy-MT3-1.8B already knows the chat template and CPT did not erase that. So "fails the format" shows up as wrong-language or
  echoed output, not as runaway text. Base itself translates V->M into English or Vietnamese.
- **003 and 004 = translation-tuned.** Both reproduce training references closely (several are exact matches, chrF++ 100).
- **004 = CPO, 003 = SFT.** On the CPO training triples, 004 raised the rejected NLL by +0.13 nats/token but the chosen NLL by
  only +0.04. Its margin improved by 5.2 nats and its win rate doubled (8% to 16.5%), and it reproduces the stored `rejected`
  string less often (10/40 against 14/40). That is what a sigmoid preference loss on these triples does. The reverse
  (003 = CPO trained from 004) would mean preference training made the rejected outputs *more* likely, which contradicts the
  objective. 003 has the lowest NLL on SFT gold completions, as the plain SFT endpoint should. 004 pays a small SFT-fit cost
  (chrF++ -4 in both directions on the 20 training rows; n=20, so the size of that gap is indicative only).

## Side findings relevant to V25

1. **The CPO triples were not mined on-policy from this SFT.** `s5c_onpolicy_cpo_triples.jsonl` is dated 2026-12-04 11:31 in both
   backups, and the same backup holds a `blackwell` GGUF from 11:31. The CPT and SFT used here were saved at 15:58 and 18:29.
   `stage_mine_cpo` has no skip guard and would have overwritten the file, so it was not re-run after this SFT. The CPO stage
   reused the triples file from an earlier student run. 003 still
   reproduces 14/40 `rejected` strings exactly, so the earlier student was similar. Even so, the V23 CPO was partly off-policy,
   and it lowered SFT-fit on gold completions. For V25, if any preference stage is kept, re-mine triples from the exact SFT
   checkpoint it will be applied to.
2. **The `manifest_v23.json` in the backups is a smoke-run manifest** (`total_rows: 240`). It does not describe the real
   `train_v23_platinum.jsonl`, which has 289,859 rows. Do not quote it as the V23 data hygiene report.
3. **The CPT changed embeddings a lot relative to its size** (embed L2 3.69 out of total 6.85). This is expected for a new-language
   LM stage. It also means 005 is a reasonable clean Hy-MT3 starting point for V25 SFT: about 1,550 steps at 1.2e-5 on
   authentic, blocklist-filtered MVN only, with no translation data and no poison from `train_v22_apex` or `train_v23_platinum`.
   (Its input filter used the V23 blocklist, `is_leaked` with exact match + Jaccard. It did not use the new V25 substring/n-gram
   `LeakGuard`.) **Measured by the reviewer:** when the V23 CPT corpus is rebuilt exactly as `stage_student_cpt` builds it (99,018
   lines) and run through `hygiene_v25.LeakGuard` (1,028 protected strings), **1,648 lines (1.7%) are flagged**: 1,296 by a shared
   word 6/5-gram, 351 by containment, 1 by edit distance. Those lines touch 112 distinct protected strings. Most are `baosonla_mvn_v10*`
   article sentences that share long n-grams with the article-dev suite strings, plus 281 lines containing the protected string
   `qơư uô hâux lưv`. So 005 has seen protected text as LM data and **cannot back a strict V25 zero-leak claim**. Re-run CPT on Colab
   from base with the V25-guarded corpus. CPT is cheap: about 1,550 steps.
4. **Probe-set note.** Every probe row came from training files. Even so, 2 of the 50 `auth50` LM lines share a word 6-gram with a
   protected string. These lines were used only for local scoring and never trained on, so they do not change any conclusion.

## Reproduction

Scratch scripts and raw outputs (not part of the repo):
`C:\Users\Admin\AppData\Local\Temp\claude\s\001532383663\scratchpad\v25_ckpt_id\`
- `read_args.py`: code-free unpickling of `training_args.bin`
- `dist.py` -> `dist.json`: pairwise and per-layer L2, delta cosines and projections
- `prep.py` -> `probe20.json`, `auth50.json`, `cpo200.json`: probe sets (seed 2025)
- `probe.py` -> `probe_{base,m003,m004,m005}.json`: LM NLL, greedy translations, gold NLL, CPO margins

Reviewer re-checks are in `...\scratchpad\v25_reviewE2\`:
- `dist2.py`: float64 distances, which match the table above to 4 decimals.
- `ggufcmp.py` and `crc.py`: GGUF lineage.
- `cptleak.py`: V25 LeakGuard over the V23 CPT corpus.
- `args/`: the three `training_args.bin` files, re-decoded. `v23_sft_hf/training_args.bin` is byte-identical to the SFT one.

The base weights `tencent/Hy-MT3-1.8B/model.safetensors` (3.58 GB) were missing from the HF cache (it held config and tokenizer
only). They were downloaded into `~/.cache/huggingface/hub/models--tencent--Hy-MT3-1.8B` for this comparison. Each probe ran in
its own process (about 1 min per model) and freed the GPU on exit.
