# IJCNN 2027 Paper — Camera-Ready 6-Page IEEEtran Draft & Reproducible Artifacts

- **Title**: *Concordance-Gated Synthetic Data and Asymmetric Cross-Orthographic Distillation for On-Device Extremely Low-Resource Neural Machine Translation*
- **Target Venue**: **IJCNN 2027** (IEEE CIS & INNS · CORE B · 6-page IEEEtran two-column format)
- **Status**: **Compiled & Visually Audited 6-Page PDF (`main.pdf`)** — `0` LaTeX errors, `0` warnings, `0` overfull boxes, `25` verified peer-reviewed references, `6` tables, `3` 300-DPI vector figures (`figures/fig1..fig3`), and `100%` genuine JSON-backed experimental logs (`results/`).

---

## Directory Layout

- [`main.tex`](main.tex) & [`main.pdf`](main.pdf) — Complete 6-page double-blind IEEEtran paper.
- [`references.bib`](references.bib) — 25 verified IEEE-formatted citations.
- [`human_eval_sheet_80.csv`](human_eval_sheet_80.csv) — Blind randomized 80-item A/B human evaluation instrument (`E3 Symmetric` vs. `E4 Asymmetric`) ready for native Hmong Hoa & Hmong Daw raters.
- [`figures/`](figures/) — 300-DPI IEEE vector figures (`fig1_architecture.pdf/.png`, `fig2_ablations_3axis.pdf/.png`, `fig3_interpolation_quant.pdf/.png`).
- [`scripts/`](scripts/) — End-to-end reproducible experiment scripts:
  - `run_p0_baselines.py` — Tokenizer fertility, `Hy-MT3-1.8B` zero-shot, and `V23-CPT` cross-orthographic forgetting.
  - `concordance_gate.py` — 5-signal corpus-derived Peaked-PPMI Concordance Gate benchmark (`2,000` clean dev vs. `2,000` noisy quarantine).
  - `eval_3axis_harness.py` — Shared frozen 3-Axis Evaluation Harness (*Orthographic · Phonological · Dialectal*).
  - `run_nllb_and_champion_3axis.py` — External baseline `NLLB-200-distilled-600M` vs. full on-device `Q5_K_M` champion.
  - `run_controlled_ablations_e0_e4.py` — Equal-budget (`24,000` rows, `750` steps, `LeakGuard = 0`) controlled ablations `E0–E4` + paired bootstrap (`B = 2,000`).
  - `run_weight_interpolation_a3.py` — Conditional 1D FP32 weight interpolation ($\alpha \in \{0, 0.25, 0.35, 0.50, 0.65, 1.0\}$) + Dev NLL loss barrier + paired bootstrap.
  - `run_imatrix_quant_a4.py` — Controlled GGUF `imatrix` quantization study (`F16`, `Q5_K_M`, `Q4_K_M` × `Uncalibrated`, `Plain-Text`, `Chat-Template`).
  - `make_ieee_figures.py` — Generates all 3 vector figures directly from `results/*.json`.
  - `export_human_eval_sheet.py` — Generates blind randomized `human_eval_sheet_80.csv`.
- [`results/`](results/) — Complete JSON outputs tracing every single table cell and plot point in `main.pdf`.

---

## Rebuilding the PDF Locally

```powershell
cd paper_ijcnn2027
pdflatex -interaction=nonstopmode main.tex
bibtex main
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
```
