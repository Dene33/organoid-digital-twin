"""Shared publication styling and colorblind-safe palette for Organoid Digital Twin v2.0 figures."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"
FIGURES = REPO / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

# Colorblind-safe Okabe-Ito / Tol-inspired publication palette (light background)
PAL = {
    "real": "#A3276B",        # Deep berry-magenta for real organoids
    "real_bg": "#F5D9E8",     # Soft berry tint for real p5-p95 bands
    "twin": "#0B7580",        # Deep teal for Digital Twin v2.0 (live_plastic / coached)
    "twin_bg": "#D9EFF1",     # Soft teal tint
    "twin_lt": "#49A6AF",     # Lighter teal (tuning / secondary)
    "stdp_off": "#D95F02",    # Burnt orange for stdp_off (InhibitoryScaling only)
    "frozen": "#4A658A",      # Slate steel-blue for plasticity-OFF frozen control
    "dead": "#7A828C",        # Neutral cool grey for CNQX+APV dead control
    "random": "#B07AA1",      # Muted mauve for random coaching control
    "none": "#7C6B9E",        # Muted violet for no-coaching control
    "v1": "#C0392B",          # Crimson for legacy v1 failures / runaways
    "v1_bg": "#FADBD8",       # Soft crimson tint
    "gold": "#D49B00",        # Warm amber/gold for accents & thresholds
    "ink": "#181B20",         # Primary dark text
    "muted": "#555D6B",       # Secondary label text
    "grid": "#E1E5EB",        # Subtle gridlines
    "panel": "#FAFBFD",       # Very subtle light panel tint
    "white": "#FFFFFF",
}


def setup_style() -> None:
    mpl.rcParams.update({
        "figure.facecolor": PAL["white"],
        "axes.facecolor": PAL["white"],
        "savefig.facecolor": PAL["white"],
        "savefig.edgecolor": "none",
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial"],
        "font.size": 8.0,
        "axes.titlesize": 8.8,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.0,
        "axes.labelcolor": PAL["ink"],
        "axes.edgecolor": "#B8C0CC",
        "axes.linewidth": 0.75,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "xtick.color": PAL["ink"],
        "ytick.color": PAL["ink"],
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "legend.fontsize": 7.0,
        "legend.frameon": True,
        "legend.facecolor": PAL["white"],
        "legend.edgecolor": "#D5DBE3",
        "legend.framealpha": 0.92,
        "grid.color": PAL["grid"],
        "grid.linewidth": 0.55,
        "lines.linewidth": 1.4,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "mathtext.default": "regular",
    })


def load_json(name: str) -> dict | list:
    return json.loads((DATA / name).read_text())


def panel_label(ax, letter: str, x: float = -0.10, y: float = 1.07) -> None:
    ax.text(
        x, y, letter, transform=ax.transAxes,
        fontsize=10.5, fontweight="bold", color=PAL["ink"],
        va="bottom", ha="left",
    )


def clean_axes(ax, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid_axis:
        ax.grid(True, axis=grid_axis, linestyle="-", alpha=0.8)
        ax.set_axisbelow(True)


def save_fig(fig: plt.Figure, stem: str) -> None:
    pdf_path = FIGURES / f"{stem}.pdf"
    png_path = FIGURES / f"{stem}.png"
    fig.savefig(pdf_path, bbox_inches="tight", pad_inches=0.06)
    fig.savefig(png_path, dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"Saved {pdf_path.name} and {png_path.name}")
