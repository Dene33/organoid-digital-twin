"""Figure 1: Minimalist biophysical architecture, spontaneous spike rasters, and 19-metric calibration."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def draw_architecture(ax) -> None:
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 6.9)
    ax.axis("off")

    # Left: 3-cluster dome + 8-electrode 2-4-2 MEA schematic (airy, borderless)
    cx, cy, R = 1.94, 4.08, 1.52
    ax.add_patch(patches.Circle((cx, cy), R, facecolor=PAL["twin_bg"], edgecolor=PAL["twin"], linewidth=1.25, alpha=0.6))

    rng = np.random.default_rng(7)
    cluster_centers = [(-0.62, 0.50), (0.62, 0.42), (0.0, -0.66)]
    cluster_cols = ["#0D6E7A", "#2C8B96", "#4D627A"]
    for idx, (dx, dy) in enumerate(cluster_centers):
        ccx, ccy = cx + dx, cy + dy
        ax.add_patch(patches.Circle((ccx, ccy), 0.70, facecolor=cluster_cols[idx], edgecolor="none", alpha=0.12))
        ax.add_patch(patches.Circle((ccx, ccy), 0.70, facecolor="none", edgecolor=cluster_cols[idx],
                                    linestyle="--", linewidth=0.65, alpha=0.55))
        pts_r = 0.58 * np.sqrt(rng.random(42))
        pts_th = 2 * np.pi * rng.random(42)
        px = ccx + pts_r * np.cos(pts_th)
        py = ccy + pts_r * np.sin(pts_th)
        is_inh = rng.random(42) < 0.2
        is_ib = (~is_inh) & (rng.random(42) < 0.25)
        is_rs = (~is_inh) & (~is_ib)
        ax.scatter(px[is_rs], py[is_rs], s=5.0, color=PAL["twin"], alpha=0.62, linewidths=0, zorder=3)
        ax.scatter(px[is_ib], py[is_ib], s=9.5, color=PAL["gold"], edgecolor=PAL["ink"], linewidths=0.35, zorder=4)
        ax.scatter(px[is_inh], py[is_inh], s=6.0, color=PAL["real"], marker="^", alpha=0.80, linewidths=0, zorder=4)

    for (a, b) in [((cx - 0.14, cy + 0.48), (cx + 0.16, cy + 0.44)),
                   ((cx - 0.28, cy + 0.05), (cx - 0.12, cy - 0.20)),
                   ((cx + 0.32, cy - 0.05), (cx + 0.14, cy - 0.22))]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=PAL["muted"], lw=0.7, ls=":", alpha=0.8, zorder=2)

    el_pts = [(-0.5, 1.0), (0.5, 1.0), (-1.5, 0.0), (-0.5, 0.0), (0.5, 0.0), (1.5, 0.0), (-0.5, -1.0), (0.5, -1.0)]
    for ex, ey in el_pts:
        ax.add_patch(patches.Circle((cx + ex * 0.62, cy + ey * 0.62), 0.10,
                                    facecolor=PAL["white"], edgecolor=PAL["ink"], linewidth=0.95, zorder=5))
    ax.add_patch(patches.Circle((cx - 0.5 * 0.62, cy), 0.10, facecolor="#F5C71A", edgecolor=PAL["ink"], lw=1.0, zorder=6))
    ax.add_patch(patches.Circle((cx - 0.5 * 0.62, cy), 0.28, facecolor="none", edgecolor="#C88A00", lw=0.85, zorder=5))

    ax.plot([cx - 0.74, cx + 0.74], [2.20, 2.20], color=PAL["ink"], lw=0.9)
    ax.text(cx, 2.02, "900 $\\mu$m dome (250 $\\mu$m tall)\n6,000 cells $\\times$ 4 organoids / chip",
            ha="center", va="top", fontsize=5.15, color=PAL["muted"], linespacing=1.25)

    # Airy two-row legend strictly under dome with generous column gap
    ax.scatter([0.08], [0.88], s=8.0, color=PAL["twin"])
    ax.text(0.24, 0.88, "Excitatory", fontsize=5.0, va="center", color=PAL["ink"])
    ax.scatter([1.88], [0.88], s=10.0, color=PAL["gold"], edgecolor=PAL["ink"], lw=0.35)
    ax.text(2.04, 0.88, "Bursting (25%)", fontsize=5.0, va="center", color=PAL["ink"])
    ax.scatter([0.08], [0.40], s=8.0, color=PAL["real"], marker="^")
    ax.text(0.24, 0.40, "Inhib. (20%)", fontsize=5.0, va="center", color=PAL["ink"])
    ax.add_patch(patches.Circle((2.24, 0.40), 0.07, facecolor=PAL["white"], edgecolor=PAL["ink"], lw=0.85))
    ax.text(2.40, 0.40, "MEA site", fontsize=5.0, va="center", color=PAL["ink"])

    # Right: 4 clean left-accented biophysical strips (zero heavy boxes, zero repo jargon)
    strips = [
        ("1. Three-cluster conductance network",
         "Fast & slow excitatory (AMPA/NMDA) and inhibitory\nsynapses with short-term plasticity",
         PAL["twin"]),
        ("2. Gated dendritic plateaus",
         "25% of excitatory cells sustain 0.8–2.0 s bursts\nSlow inhibition shuts bursts off without seizures",
         PAL["gold"]),
        ("3. Passing-axon electrode physics",
         "Stimulation stops 40 $\\mu$m before target cell bodies\nDistance falloff and 3 ms detector dead time",
         PAL["frozen"]),
        ("4. Stabilized reversed learning",
         "Adult-human reversed STDP + stabilizing pull\nSlow self-braking inhibition prevents runaway",
         PAL["real"]),
    ]
    bx, bw, bh = 4.30, 7.05, 1.32
    for i, (title, body, col) in enumerate(strips):
        by = 5.25 - i * 1.56
        ax.add_patch(patches.Rectangle((bx, by), bw, bh, facecolor=PAL["panel"], edgecolor="none"))
        ax.add_patch(patches.Rectangle((bx, by), 0.10, bh, facecolor=col, edgecolor="none"))
        ax.text(bx + 0.24, by + bh - 0.28, title, fontsize=5.95, fontweight="bold", color=col, va="center")
        ax.text(bx + 0.24, by + 0.44, body, fontsize=5.45, color=PAL["ink"], va="center", linespacing=1.28)


def draw_rasters(ax_top, ax_mid, ax_bot) -> None:
    ras = np.load(DATA / "rasters_fig1.npz")
    specs = [
        (ax_top, ras["tum_t"], ras["tum_ch"], PAL["real"],
         "Human organoid", "0.9 bursts/min, 0.79 s"),
        (ax_mid, ras["v2_t"], ras["v2_ch"], PAL["twin"],
         "Organoid twin", "1.6 bursts/min, 1.9 s"),
        (ax_bot, ras["v1_20k_t"], ras["v1_20k_ch"], PAL["v1"],
         "Legacy 20k sheet", "39.3 bursts/min, 0.04 s"),
    ]
    for idx, (ax, tt, ch, col, title, stat) in enumerate(specs):
        ax.set_facecolor(PAL["white"])
        if len(tt):
            ax.vlines(tt, ch - 0.36, ch + 0.36, color=col, linewidth=0.60, alpha=0.88)
        ax.set_xlim(0, 60)
        ax.set_ylim(-0.6, 7.6)
        ax.set_yticks([0, 7])
        ax.set_yticklabels(["1", "8"], fontsize=6.5)
        ax.set_title(title, loc="left", fontsize=6.9, fontweight="bold", color=col, pad=2.5)
        ax.text(1.0, 1.05, stat, transform=ax.transAxes, ha="right", va="bottom",
                fontsize=5.8, color=PAL["muted"])
        clean_axes(ax, grid_axis="")
        if idx < 2:
            ax.set_xticklabels([])
            ax.tick_params(axis="x", length=0)
        else:
            ax.set_xlabel("Time (s)", fontsize=7.5)
        if idx == 1:
            ax.set_ylabel("MEA electrode", fontsize=7.5)


def draw_scorecard(ax) -> None:
    card = load_json("card.json")
    s2ab = load_json("stage2ab_bracket.json")
    s2c = load_json("stage2c_holdout.json")

    order = [
        ("rate_hz", "Electrode rate"),
        ("bursts_min", "Bursts / min"),
        ("burst_ms", "Burst duration"),
        ("rise_ms", "Burst rise time"),
        ("join_ms", "Electrode join span"),
        ("burst_hz", "In-burst rate"),
        ("within", "Within-group corr."),
        ("between", "Between-group corr."),
        ("local_share", "Local-event share"),
        ("small_all8", "Small-pulse ignition"),
        ("large_all8", "Large-pulse ignition"),
        ("trend", "Pulse charge trend"),
        ("single", "Single-site ignition"),
        ("same_fast", "Same-group (fast)"),
        ("same_slow", "Same-group (rested)"),
        ("other_fast", "Cross-group (fast)"),
        ("other_slow", "Cross-group (rested)"),
        ("rest_ratio", "Rested / fast ratio"),
        ("wires", "Usable wire yield"),
    ]
    feats = {f["feature"]: f for f in card["features"]}
    v1_score = card["base_model"]["score"]
    s0_vals = s2ab["cards"]["b2_a6_mid"]["seed0"]["vals"]
    unseen_vals = s2c["holdout_cards"]["pooled_unseen"]["vals"]

    def norm(val: float | None, lo: float | None, hi: float | None) -> float:
        if val is None:
            return np.nan
        lo_eff = 0.0 if lo is None else lo
        span = max(hi - lo_eff, 1e-6)
        return float(np.clip((val - lo_eff) / span, -0.52, 1.50))

    xs = np.arange(len(order))
    ax.axhspan(0.0, 1.0, facecolor=PAL["real_bg"], alpha=0.85, zorder=0)
    ax.axhline(0.0, color=PAL["real"], lw=0.75, ls="--", alpha=0.65, zorder=1)
    ax.axhline(1.0, color=PAL["real"], lw=0.75, ls="--", alpha=0.65, zorder=1)
    ax.axvline(8.5, color="#CFD6DF", lw=0.85, ls=":", zorder=1)
    ax.axvline(12.5, color="#CFD6DF", lw=0.85, ls=":", zorder=1)

    ax.text(4.0, 1.46, "Spontaneous activity (9)", ha="center", va="top", fontsize=7.0, fontweight="bold", color=PAL["muted"])
    ax.text(10.5, 1.46, "Pulse ignition (4)", ha="center", va="top", fontsize=7.0, fontweight="bold", color=PAL["muted"])
    ax.text(15.5, 1.46, "Evoked replies (6)", ha="center", va="top", fontsize=7.0, fontweight="bold", color=PAL["muted"])

    med_y, v1_y, s0_y, un_y = [], [], [], []
    for key, _ in order:
        real = feats[key]["real"]
        lo, hi, med = real["p5"], real["p95"], real["median"]
        med_y.append(norm(med, lo, hi))
        v1_entry = v1_score.get(key)
        v1_y.append(norm(v1_entry["value"], lo, hi) if v1_entry else np.nan)
        s0_y.append(norm(s0_vals.get(key), lo, hi))
        un_y.append(norm(unseen_vals.get(key), lo, hi))

    for i, ym in enumerate(med_y):
        ax.plot([i - 0.24, i + 0.24], [ym, ym], color=PAL["real"], lw=1.7, zorder=2)

    v1_mask = ~np.isnan(v1_y)
    ax.scatter(xs[v1_mask] - 0.20, np.array(v1_y)[v1_mask], s=20, marker="s",
               color=PAL["v1"], edgecolor=PAL["white"], linewidths=0.35, zorder=4,
               label="Legacy v1 card baseline (6/13; 6 uneval.)")
    for i in xs[~v1_mask]:
        ax.text(i - 0.16, 0.50, "?", ha="center", va="center", fontsize=7.0, fontweight="bold", color=PAL["v1"], zorder=4)

    ax.scatter(xs + 0.04, s0_y, s=22, marker="D", color=PAL["twin_lt"],
               edgecolor=PAL["white"], linewidths=0.35, zorder=5,
               label="Organoid twin, tuning (18/19)")
    ax.scatter(xs + 0.22, un_y, s=25, marker="o", color=PAL["twin"],
               edgecolor=PAL["white"], linewidths=0.4, zorder=6,
               label="Organoid twin, unseen hold-out (16/19)")

    # Minimal clean text callouts for the 3 unseen hold-out misses (no boxes)
    ax.annotate("467 ms", xy=(4.22, un_y[4]), xytext=(4.22, 1.24),
                ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=PAL["twin"],
                arrowprops=dict(arrowstyle="-", color=PAL["twin"], lw=0.65))
    ax.annotate("0.60", xy=(8.22, un_y[8]), xytext=(7.20, -0.44),
                ha="right", va="center", fontsize=6.2, fontweight="bold", color=PAL["twin"],
                arrowprops=dict(arrowstyle="-", color=PAL["twin"], lw=0.65))
    ax.annotate("0.88", xy=(13.22, un_y[13]), xytext=(11.9, -0.42),
                ha="right", va="center", fontsize=6.2, fontweight="bold", color=PAL["twin"],
                arrowprops=dict(arrowstyle="-", color=PAL["twin"], lw=0.65))

    ax.set_xlim(-0.7, len(order) - 0.25)
    ax.set_ylim(-0.62, 1.56)
    ax.set_yticks([0.0, 0.5, 1.0])
    ax.set_yticklabels(["Band low", "Mid", "Band high"], fontsize=7.0)
    ax.set_ylabel("Position in calibration band", fontsize=7.8)
    ax.set_xticks(xs)
    ax.set_xticklabels([lbl for _, lbl in order], rotation=36, ha="right", fontsize=6.7)
    clean_axes(ax, grid_axis="")

    h_band = patches.Patch(facecolor=PAL["real_bg"], edgecolor="none", label="Calibration target band")
    h_med = plt.Line2D([0], [0], color=PAL["real"], lw=1.7, label="Real median")
    handles, _ = ax.get_legend_handles_labels()
    ax.legend(handles=[h_band, h_med] + handles, loc="upper center", bbox_to_anchor=(0.5, 1.15),
              ncol=3, columnspacing=1.2, handletextpad=0.45, fontsize=6.8)


def main() -> None:
    setup_style()
    fig = plt.figure(figsize=(7.2, 5.45))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[0.98, 1.12], hspace=0.33)

    gs_top = gs[0].subgridspec(1, 2, width_ratios=[1.26, 1.0], wspace=0.18)
    ax_a = fig.add_subplot(gs_top[0])
    draw_architecture(ax_a)
    panel_label(ax_a, "A", x=-0.02, y=1.03)

    gs_ras = gs_top[1].subgridspec(3, 1, hspace=0.40)
    ax_r1 = fig.add_subplot(gs_ras[0])
    ax_r2 = fig.add_subplot(gs_ras[1])
    ax_r3 = fig.add_subplot(gs_ras[2])
    draw_rasters(ax_r1, ax_r2, ax_r3)
    panel_label(ax_r1, "B", x=-0.14, y=1.18)

    ax_c = fig.add_subplot(gs[1])
    draw_scorecard(ax_c)
    panel_label(ax_c, "C", x=-0.08, y=1.12)

    save_fig(fig, "fig1_architecture_scorecard")


if __name__ == "__main__":
    main()
