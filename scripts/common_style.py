"""Shared minimalist editorial plotting style for Organoid Digital Twin v2 figures."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGS = ROOT / "figures"
FIGS.mkdir(parents=True, exist_ok=True)

# Editorial colorblind-safe palette (eLife / Nature inspired)
PAL = {
    "twin": "#0D6E7A",        # Primary organoid twin (deep teal)
    "twin_lt": "#58A6B0",     # Secondary / tuning / light teal
    "twin_bg": "#E9F4F5",     # Soft teal wash
    "real": "#8E3B63",        # Real human organoid (muted plum)
    "real_bg": "#F6EAF0",     # Soft plum band
    "v1": "#C44E36",          # Legacy point-neuron model (terracotta)
    "v1_bg": "#FCEEEB",
    "stdp_off": "#D46A1E",    # No-STDP ablation (warm ochre)
    "frozen": "#4D627A",      # Frozen plasticity-off control (slate)
    "dead": "#8C959F",        # Synaptically blocked CNQX+APV (cool gray)
    "random": "#9E5B88",      # Random-wire control (dusty orchid)
    "none": "#7E6B9E",        # No-feedback control (muted violet)
    "gold": "#B58516",        # Accent / threshold
    "green": "#2E7D4F",       # Ideal reference
    "ink": "#1F2933",         # Primary dark ink
    "muted": "#5A6573",       # Secondary gray text
    "grid": "#ECEFF3",        # Hairline grid
    "panel": "#F7F9FB",       # Subtle diagram backdrop
    "white": "#FFFFFF",
}


def setup_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Liberation Sans", "Arial", "Helvetica"],
        "font.size": 8.0,
        "axes.titlesize": 8.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.0,
        "axes.labelcolor": PAL["ink"],
        "axes.edgecolor": "#BFC7D1",
        "axes.linewidth": 0.65,
        "xtick.labelsize": 7.2,
        "ytick.labelsize": 7.2,
        "xtick.color": PAL["ink"],
        "ytick.color": PAL["ink"],
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 2.8,
        "ytick.major.size": 2.8,
        "legend.fontsize": 6.8,
        "legend.frameon": False,
        "grid.color": PAL["grid"],
        "grid.linewidth": 0.55,
        "figure.facecolor": PAL["white"],
        "axes.facecolor": PAL["white"],
        "savefig.facecolor": PAL["white"],
        "savefig.dpi": 300,
        "pdf.fonttype": 42,      # Embed TrueType fonts so PDF matches PNG metrics identically
        "ps.fonttype": 42,
        "svg.fonttype": "none",
    })


def load_json(name: str):
    return json.loads((DATA / name).read_text())


def panel_label(ax: plt.Axes, letter: str, x: float = -0.14, y: float = 1.07) -> None:
    ax.text(
        x, y, letter,
        transform=ax.transAxes,
        fontsize=10.5,
        fontweight="bold",
        color=PAL["ink"],
        va="bottom",
        ha="left",
    )


def clean_axes(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_axisbelow(True)
    if grid_axis:
        ax.grid(True, axis=grid_axis, linestyle="-", alpha=0.85)
    else:
        ax.grid(False)


def sig_bracket(
    ax: plt.Axes,
    x1: float,
    x2: float,
    y: float,
    h: float,
    label: str,
    fontsize: float = 6.8,
    color: str | None = None,
) -> None:
    """Draw a crisp Nature/eLife-style significance bracket between x1 and x2."""
    c = color or PAL["ink"]
    ax.plot([x1, x1, x2, x2], [y, y + h, y + h, y], lw=0.75, color=c, clip_on=False)
    ax.text(
        (x1 + x2) / 2.0,
        y + h + h * 0.15,
        label,
        ha="center",
        va="bottom",
        fontsize=fontsize,
        fontweight="bold" if "*" in label else "normal",
        color=c,
    )


def ci95(vals) -> float:
    arr = np.asarray(vals, dtype=float)
    n = len(arr)
    if n < 2:
        return 0.0
    t_crit = {4: 3.182, 6: 2.571, 8: 2.365, 12: 2.201}.get(n, 1.96)
    return float(t_crit * np.std(arr, ddof=1) / np.sqrt(n))


def assert_points_in_bounds(ax: plt.Axes, xs, ys, label: str = "") -> None:
    """Assert that every finite scatter-point center sits strictly inside axis limits."""
    xlo, xhi = ax.get_xlim()
    ylo, yhi = ax.get_ylim()
    xa = np.asarray(xs, dtype=float).ravel()
    ya = np.asarray(ys, dtype=float).ravel()
    mask = np.isfinite(xa) & np.isfinite(ya)
    xa, ya = xa[mask], ya[mask]
    bad_x = np.where((xa < xlo) | (xa > xhi))[0]
    bad_y = np.where((ya < ylo) | (ya > yhi))[0]
    if len(bad_x) or len(bad_y):
        raise AssertionError(
            f"[{label}] Scatter centers outside bounds: "
            f"x in [{xa.min():.4f}, {xa.max():.4f}] vs xlim ({xlo:.4f}, {xhi:.4f}); "
            f"y in [{ya.min():.4f}, {ya.max():.4f}] vs ylim ({ylo:.4f}, {yhi:.4f})"
        )


def save_fig(fig: plt.Figure, stem: str) -> None:
    for ext in ("pdf", "png"):
        out = FIGS / f"{stem}.{ext}"
        fig.savefig(out, dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print(f"Saved {stem}.pdf and {stem}.png")
