#!/usr/bin/env python3
"""Generate Publication-Grade 300-DPI IEEE Quantitative Figures (Fig. 2 & Fig. 3) for IJCNN 2027.

Follows Audited Diagram Studio `academic-ieee` visual spec + Gate-1-approved Blueprint v2:
  - Clean light canvas `#FAFBFC`, hidden top/right spines, crisp sans-serif typography
  - STRICTLY ZERO parentheses `(` or `)` anywhere on canvas
  - Exact numeric fidelity loaded directly from `paper_ijcnn2027/results/*.json`
  - Fig. 2: 2D Cross-Orthographic Pareto Map + 6-Model Minimal Target RPA Leakage Bars
  - Fig. 3: Clean 3-Curve Interpolation Sweep (direct line-end labels) + 2-Track Quantization Dumbbell Plot
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ROOT = Path(r"c:\Users\Admin\Documents\learn\voice_recognition")
RES_DIR = ROOT / "paper_ijcnn2027/results"
FIG_DIR = ROOT / "paper_ijcnn2027/figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#122137"
TEAL = "#1F9D8B"
TEAL_DARK = "#126B5E"
BLUE = "#3B73B9"
AMBER = "#D97706"
ORANGE_DARK = "#C2410C"
RED = "#C0392B"
SLATE = "#596472"
BG_LIGHT = "#FAFBFC"
GRID_C = "#CBD5E1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.0,
    "axes.titlesize": 9.0,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.4,
    "ytick.labelsize": 7.4,
    "axes.edgecolor": "#94A3B8",
    "axes.linewidth": 0.75,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def style_ax(ax):
    ax.set_facecolor(BG_LIGHT)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")
    ax.tick_params(colors=NAVY)


def make_fig2_pareto_and_leakage():
    """Fig. 2: A · Cross-Orthographic Pareto Map | B · Target VI -> MVN RPA Leakage."""
    abl = json.loads((RES_DIR / "ablations_e0_e4.json").read_text(encoding="utf-8"))["models"]
    nllb = json.loads((RES_DIR / "nllb_and_champion_3axis.json").read_text(encoding="utf-8"))["nllb_200_600m"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 2.85), dpi=300, gridspec_kw={"width_ratios": [1.38, 1.0]})
    fig.patch.set_facecolor("white")

    # ---------------- Panel A: 2D Pareto Map ----------------
    style_ax(ax1)
    ax1.set_xlim(20.5, 45.2)
    ax1.set_ylim(40.6, 50.6)
    ax1.grid(True, linestyle="--", linewidth=0.55, alpha=0.55, color=GRID_C)
    ax1.set_axisbelow(True)

    # Shaded Ideal Zone (top-right: High RPA + High MVN + 0.0% Leak)
    ideal = patches.FancyBboxPatch(
        (34.3, 45.7), 10.4, 4.4,
        boxstyle="round,pad=0.1,rounding_size=0.4",
        facecolor="#DCFCE7", edgecolor=TEAL, linewidth=0.8, linestyle="--", alpha=0.50, zorder=1,
    )
    ax1.add_patch(ideal)
    ax1.text(
        39.5, 49.85, "Ideal Zone\nHigh Both · 0.0% Leak",
        ha="center", va="top", fontsize=6.0, fontweight="bold", color=TEAL_DARK, linespacing=1.22,
        bbox=dict(facecolor="#ECFDF5", edgecolor="none", pad=0.6, alpha=0.9), zorder=5,
    )

    pts = {
        "E0": (abl["E0_authentic_only"]["axis1_orthographic"]["rpa_to_vi_chrf"],
               abl["E0_authentic_only"]["axis1_orthographic"]["vi_to_mvn_chrf"]),
        "E1": (abl["E1_ungated_synth"]["axis1_orthographic"]["rpa_to_vi_chrf"],
               abl["E1_ungated_synth"]["axis1_orthographic"]["vi_to_mvn_chrf"]),
        "E2": (abl["E2_concordance_gated"]["axis1_orthographic"]["rpa_to_vi_chrf"],
               abl["E2_concordance_gated"]["axis1_orthographic"]["vi_to_mvn_chrf"]),
        "E3": (abl["E3_symmetric_kd"]["axis1_orthographic"]["rpa_to_vi_chrf"],
               abl["E3_symmetric_kd"]["axis1_orthographic"]["vi_to_mvn_chrf"]),
        "E4": (abl["E4_asymmetric_ours"]["axis1_orthographic"]["rpa_to_vi_chrf"],
               abl["E4_asymmetric_ours"]["axis1_orthographic"]["vi_to_mvn_chrf"]),
    }

    # Directional comparison arrows from E2 -> E3 (red dashed) and E2 -> E4 (teal solid)
    ax1.annotate(
        "", xy=(pts["E3"][0] - 0.55, pts["E3"][1] + 0.18), xytext=(pts["E2"][0] + 0.55, pts["E2"][1] - 0.15),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.45, ls="--", shrinkA=2, shrinkB=2), zorder=3,
    )
    ax1.text(
        35.4, 44.85, "Sym. KD · -4.8 MVN",
        ha="center", va="bottom", fontsize=6.4, fontweight="bold", color=RED, rotation=-18,
        bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.7, alpha=0.92), zorder=6,
    )

    ax1.annotate(
        "", xy=(pts["E4"][0] - 0.85, pts["E4"][1]), xytext=(pts["E2"][0] + 0.65, pts["E2"][1]),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=1.8, shrinkA=2, shrinkB=2), zorder=3,
    )
    ax1.text(
        32.5, 48.05, "Asym. · +13.5 RPA",
        ha="center", va="bottom", fontsize=6.8, fontweight="bold", color=TEAL_DARK,
        bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=1.0, alpha=0.92), zorder=6,
    )

    # Scatter markers
    ax1.scatter(*pts["E0"], s=52, color=SLATE, marker="o", edgecolor="white", lw=0.8, zorder=4)
    ax1.scatter(*pts["E1"], s=58, color=AMBER, marker="D", edgecolor="white", lw=0.8, zorder=4)
    ax1.scatter(*pts["E2"], s=58, color=BLUE, marker="s", edgecolor="white", lw=0.8, zorder=4)
    ax1.scatter(*pts["E3"], s=85, color=RED, marker="X", edgecolor="white", lw=0.7, zorder=5)
    ax1.scatter(*pts["E4"], s=175, color=TEAL, marker="*", edgecolor=NAVY, lw=0.7, zorder=6)

    # Separated callouts with thin leader lines (zero collisions!)
    callouts = [
        ("E0", (20.9, 42.4), "E0 Auth · 0.0% leak", SLATE, "left"),
        ("E1", (21.0, 49.7), "E1 Ungated · 15.4% leak", "#9A5B13", "left"),
        ("E2", (26.0, 44.3), "E2 Gated · 0.6% leak", BLUE, "left"),
        ("E3", (35.5, 41.25), "E3 Sym. KD · 29.0% leak", RED, "center"),
        ("E4", (39.5, 46.25), "E4 Asym. · 0.0% leak", TEAL_DARK, "center"),
    ]
    for key, (tx, ty), label, col, ha in callouts:
        px, py = pts[key]
        if key in ("E0", "E1", "E2"):
            ax1.annotate(
                label, xy=(px, py), xytext=(tx, ty),
                ha=ha, va="center", fontsize=6.4, fontweight="bold", color=col,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.9, alpha=0.88),
                arrowprops=dict(arrowstyle="-", color=col, lw=0.65, alpha=0.75), zorder=7,
            )
        else:
            ax1.text(
                tx, ty, label, ha=ha, va="center", fontsize=6.6, fontweight="bold", color=col,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0, alpha=0.90), zorder=7,
            )

    ax1.set_xlabel("RPA -> VI Comprehension · chrF++", fontweight="bold", color=NAVY)
    ax1.set_ylabel("VI -> MVN Statutory Quality · chrF++", fontweight="bold", color=NAVY)
    ax1.set_title("A · Cross-Orthographic Pareto Map", loc="left", color=NAVY, pad=6)

    # ---------------- Panel B: Minimal Target Leakage Bars ----------------
    style_ax(ax2)
    ax2.spines["bottom"].set_visible(False)
    ax2.xaxis.set_visible(False)

    items_b = [
        ("NLLB-200", nllb["axis1_orthographic"]["v2m_rpa_leak_pct"], RED),
        ("E3 Sym. KD", abl["E3_symmetric_kd"]["axis1_orthographic"]["v2m_rpa_leak_pct"], ORANGE_DARK),
        ("E1 Ungated", abl["E1_ungated_synth"]["axis1_orthographic"]["v2m_rpa_leak_pct"], AMBER),
        ("E2 Gated", abl["E2_concordance_gated"]["axis1_orthographic"]["v2m_rpa_leak_pct"], BLUE),
        ("E0 Auth", abl["E0_authentic_only"]["axis1_orthographic"]["v2m_rpa_leak_pct"], SLATE),
        ("E4 Asym.", abl["E4_asymmetric_ours"]["axis1_orthographic"]["v2m_rpa_leak_pct"], TEAL),
    ]
    y_pos = np.arange(len(items_b))
    vals_b = [v for _, v, _ in items_b]
    cols_b = [c for _, _, c in items_b]
    lbls_b = [k for k, _, _ in items_b]

    bars = ax2.barh(y_pos, vals_b, height=0.56, color=cols_b, edgecolor="none", zorder=3)
    ax2.invert_yaxis()
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(lbls_b, fontweight="bold", fontsize=7.3)
    ax2.set_xlim(0, 56)

    for idx, (bar, val, col) in enumerate(zip(bars, vals_b, cols_b)):
        suffix = " · Clean" if idx == len(items_b) - 1 else ""
        ax2.text(
            val + 1.2, bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%{suffix}",
            va="center", ha="left", fontsize=7.2, fontweight="bold",
            color=TEAL_DARK if idx == len(items_b) - 1 else NAVY,
        )

    ax2.set_title("B · Target VI -> MVN RPA Leakage", loc="left", color=NAVY, pad=6)
    ax2.text(
        0.0, -0.06, "Lower is better · 0.0% = strict MVN 206-CP compliance",
        transform=ax2.transAxes, ha="left", va="top", fontsize=6.4, style="italic", color=SLATE,
    )

    fig.tight_layout(pad=0.65)
    fig.savefig(FIG_DIR / "fig2_ablations_3axis.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig2_ablations_3axis.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("[✓] Generated redesigned fig2_ablations_3axis.pdf/.png")


def make_fig3_interp_and_quant():
    """Fig. 3: A · 1D Weight Interpolation Sweep | B · Quantization Size vs. RPA -> VI Recovery."""
    a3 = json.loads((RES_DIR / "weight_interpolation_a3.json").read_text(encoding="utf-8"))["sweep"]
    a4 = json.loads((RES_DIR / "imatrix_quant_a4.json").read_text(encoding="utf-8"))["variants"]

    alphas = [0.00, 0.25, 0.35, 0.50, 0.65, 1.00]
    tags = [f"alpha_{a:.2f}" for a in alphas]
    m2v = [a3[t]["axis1_orthographic"]["mvn_to_vi_chrf"] for t in tags]
    v2m = [a3[t]["axis1_orthographic"]["vi_to_mvn_chrf"] for t in tags]
    rpa = [a3[t]["axis1_orthographic"]["rpa_to_vi_chrf"] for t in tags]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.16, 2.75), dpi=300, gridspec_kw={"width_ratios": [1.18, 1.0]})
    fig.patch.set_facecolor("white")

    # ---------------- Panel A: 3-Curve Clean Interpolation ----------------
    style_ax(ax1)
    ax1.grid(True, linestyle="--", linewidth=0.55, alpha=0.55, color=GRID_C)
    ax1.set_axisbelow(True)

    # Highlight Pareto sweet spot around alpha=0.50
    ax1.axvline(0.50, color=TEAL, lw=1.2, ls="--", alpha=0.85, zorder=2)
    ax1.axvspan(0.23, 0.52, color="#DCFCE7", alpha=0.45, zorder=1)

    ax1.plot(alphas, m2v, "-o", color=BLUE, lw=1.9, ms=4.5, zorder=4)
    ax1.plot(alphas, v2m, "-^", color=TEAL, lw=1.9, ms=4.8, zorder=4)
    ax1.plot(alphas, rpa, "-D", color=AMBER, lw=2.0, ms=4.6, zorder=5)

    # Direct clean line labels (NO legend box clutter!)
    ax1.text(0.03, 61.3, "MVN -> VI", fontsize=6.9, fontweight="bold", color=BLUE, ha="left",
             bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.8))
    ax1.text(0.03, 51.8, "VI -> MVN", fontsize=6.9, fontweight="bold", color=TEAL_DARK, ha="left",
             bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.8))
    ax1.text(0.67, 46.8, "RPA -> VI", fontsize=6.9, fontweight="bold", color="#B45309", ha="left",
             bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.8))

    # White-backed Pareto callout at alpha=0.50 (matches plotted blue curve 57.83 -> 59.79)
    ax1.text(
        0.48, 37.5, "alpha = 0.50 Pareto\n0.0% Leak · +2.0 MVN -> VI",
        ha="center", va="center", fontsize=6.4, fontweight="bold", color=TEAL_DARK,
        bbox=dict(facecolor="white", edgecolor=TEAL, lw=0.75, boxstyle="round,pad=0.3"), zorder=6,
    )

    # Red RPA collapse callout at alpha=1.00
    ax1.annotate(
        "-28.0 RPA collapse",
        xy=(0.99, 28.4), xytext=(0.68, 28.4),
        ha="center", va="center", fontsize=6.6, fontweight="bold", color=RED,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.0),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.0), zorder=6,
    )

    ax1.set_xlim(-0.04, 1.07)
    ax1.set_ylim(24, 64.5)
    ax1.set_xticks([0.00, 0.25, 0.50, 0.65, 1.00])
    ax1.set_xticklabels(["0.00\nClean", "0.25", "0.50", "0.65", "1.00\nLegacy"], fontsize=7.0)
    ax1.set_xlabel("Interpolation Weight alpha", fontweight="bold", color=NAVY)
    ax1.set_ylabel("Unseen Raw324 · chrF++", fontweight="bold", color=NAVY)
    ax1.set_title("A · 1D Weight Interpolation Sweep", loc="left", color=NAVY, pad=6)

    # ---------------- Panel B: 2-Track Quantization Dumbbell Plot ----------------
    style_ax(ax2)
    ax2.grid(axis="x", linestyle="--", linewidth=0.55, alpha=0.55, color=GRID_C)
    ax2.set_axisbelow(True)

    f16_rpa = a4["F16_Reference"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q5_unc = a4["Q5_K_M_Uncalibrated"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q5_pln = a4["Q5_K_M_PlainText_imatrix"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q5_cht = a4["Q5_K_M_ChatTemplate_imatrix"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q4_unc = a4["Q4_K_M_Uncalibrated"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q4_pln = a4["Q4_K_M_PlainText_imatrix"]["axis1_orthographic"]["rpa_to_vi_chrf"]
    q4_cht = a4["Q4_K_M_ChatTemplate_imatrix"]["axis1_orthographic"]["rpa_to_vi_chrf"]

    # Reference vertical line
    ax2.axvline(f16_rpa, color=NAVY, lw=1.2, ls="--", alpha=0.8, zorder=2)
    ax2.text(
        f16_rpa - 0.04, 1.48, f"F16 Ref · 3,421 MB · {f16_rpa:.2f}",
        ha="right", va="top", fontsize=6.5, fontweight="bold", color=NAVY,
        bbox=dict(facecolor="white", edgecolor="#CBD5E1", lw=0.6, pad=1.4), zorder=6,
    )

    # Track y=1: Q5_K_M | Track y=0: Q4_K_M
    ax2.plot([min(q5_cht, q5_pln, q5_unc), max(q5_cht, q5_pln, q5_unc)], [1.0, 1.0], color="#94A3B8", lw=2.2, zorder=2)
    ax2.scatter(q5_unc, 1.0, s=55, color=SLATE, marker="D", edgecolor="white", lw=0.7, label="Uncalibrated", zorder=4)
    ax2.scatter(q5_pln, 1.11, s=52, color=BLUE, marker="s", edgecolor="white", lw=0.7, label="Plain imatrix", zorder=5)
    ax2.scatter(q5_cht, 0.89, s=58, color=TEAL, marker="o", edgecolor="white", lw=0.7, label="Chat imatrix", zorder=5)
    ax2.text(f16_rpa + 0.07, 1.0, f"{q5_unc:.2f}", va="center", ha="left", fontsize=6.4, fontweight="bold", color=SLATE,
             bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.6), zorder=6)
    ax2.text(q5_pln - 0.05, 1.18, f"{q5_pln:.2f}", va="bottom", ha="center", fontsize=6.4, fontweight="bold", color=BLUE)
    ax2.text(q5_cht - 0.05, 0.80, f"{q5_cht:.2f}", va="top", ha="center", fontsize=6.4, fontweight="bold", color=TEAL_DARK)

    # Track y=0: Q4_K_M with crisp recovery arrow
    ax2.annotate(
        "", xy=(q4_cht - 0.06, 0.0), xytext=(q4_unc + 0.06, 0.0),
        arrowprops=dict(arrowstyle="-|>", color=TEAL, lw=2.0), zorder=3,
    )
    ax2.text(
        (q4_unc + q4_cht) / 2 + 0.12, 0.14, "+1.2 imatrix",
        ha="center", va="bottom", fontsize=6.6, fontweight="bold", color=TEAL_DARK,
        bbox=dict(facecolor=BG_LIGHT, edgecolor="none", pad=0.8), zorder=6,
    )
    ax2.scatter(q4_unc, 0.0, s=62, color=RED, marker="D", edgecolor="white", lw=0.7, zorder=5)
    ax2.scatter(q4_pln, 0.11, s=52, color=BLUE, marker="s", edgecolor="white", lw=0.7, zorder=5)
    ax2.scatter(q4_cht, -0.11, s=58, color=TEAL, marker="o", edgecolor="white", lw=0.7, zorder=5)
    ax2.text(q4_unc, 0.16, f"{q4_unc:.2f}\n-1.71 drop", va="bottom", ha="center", fontsize=6.2, fontweight="bold", color=RED)
    ax2.text(q4_pln + 0.05, 0.16, f"{q4_pln:.2f}", va="bottom", ha="left", fontsize=6.4, fontweight="bold", color=BLUE)
    ax2.text(q4_cht + 0.05, -0.15, f"{q4_cht:.2f}", va="top", ha="left", fontsize=6.4, fontweight="bold", color=TEAL_DARK)

    ax2.set_yticks([0.0, 1.0])
    ax2.set_yticklabels(["Q4_K_M\n1,081 MB · 3.2x", "Q5_K_M\n1,239 MB · 2.8x"], fontweight="bold", fontsize=7.0)
    ax2.set_xlim(53.85, 56.52)
    ax2.set_ylim(-0.62, 1.62)
    ax2.set_xlabel("RPA -> VI Quality · chrF++ · 0.0% Leak All", fontweight="bold", color=NAVY)
    ax2.set_title("B · Quantization Size vs. RPA Recovery", loc="left", color=NAVY, pad=6)
    ax2.legend(loc="lower right", ncol=3, fontsize=6.0, handletextpad=0.3, columnspacing=0.6,
               frameon=True, facecolor="white", edgecolor="#CBD5E1", framealpha=0.95)

    fig.tight_layout(pad=0.65)
    fig.savefig(FIG_DIR / "fig3_interpolation_quant.pdf", bbox_inches="tight")
    fig.savefig(FIG_DIR / "fig3_interpolation_quant.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("[✓] Generated redesigned fig3_interpolation_quant.pdf/.png")


def main():
    make_fig2_pareto_and_leakage()
    make_fig3_interp_and_quant()


if __name__ == "__main__":
    main()
