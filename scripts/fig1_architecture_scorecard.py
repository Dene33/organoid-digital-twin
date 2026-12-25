"""Figure 1: OrganoidV2 + fs8_v2 architecture, spontaneous spike rasters, and 19-metric biophysical scorecard."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def draw_architecture(ax) -> None:
    ax.set_xlim(0, 11.4)
    ax.set_ylim(0, 7.2)
    ax.axis("off")

    # Background card
    ax.add_patch(patches.FancyBboxPatch(
        (0.08, 0.12), 11.22, 6.92, boxstyle="round,pad=0.08,rounding_size=0.22",
        facecolor=PAL["panel"], edgecolor="#D3DAE3", linewidth=0.9,
    ))
    ax.text(5.7, 6.76, "Digital Twin v2.0 (OrganoidV2 + fs8_v2, frozen b2_a6_mid)",
            ha="center", va="center", fontsize=6.7, fontweight="bold", color=PAL["ink"])

    # Left: 3-cluster dome schematic + 8-electrode 2-4-2 MEA footprint
    cx, cy, R = 2.08, 4.02, 1.54
    ax.add_patch(patches.Circle((cx, cy), R, facecolor=PAL["twin_bg"], edgecolor=PAL["twin"], linewidth=1.5, alpha=0.55))

    rng = np.random.default_rng(7)
    cluster_centers = [(-0.62, 0.52), (0.64, 0.42), (0.0, -0.68)]
    cluster_cols = ["#0B7580", "#2A8F99", "#467599"]
    for idx, (dx, dy) in enumerate(cluster_centers):
        ccx, ccy = cx + dx, cy + dy
        ax.add_patch(patches.Circle((ccx, ccy), 0.72, facecolor=cluster_cols[idx], edgecolor="none", alpha=0.14))
        ax.add_patch(patches.Circle((ccx, ccy), 0.72, facecolor="none", edgecolor=cluster_cols[idx],
                                    linestyle="--", linewidth=0.75, alpha=0.65))
        pts_r = 0.60 * np.sqrt(rng.random(44))
        pts_th = 2 * np.pi * rng.random(44)
        px = ccx + pts_r * np.cos(pts_th)
        py = ccy + pts_r * np.sin(pts_th)
        is_inh = rng.random(44) < 0.2
        is_ib = (~is_inh) & (rng.random(44) < 0.25)
        is_rs = (~is_inh) & (~is_ib)
        ax.scatter(px[is_rs], py[is_rs], s=5.5, color=PAL["twin"], alpha=0.65, linewidths=0, zorder=3)
        ax.scatter(px[is_ib], py[is_ib], s=10, color=PAL["gold"], edgecolor=PAL["ink"], linewidths=0.35, zorder=4)
        ax.scatter(px[is_inh], py[is_inh], s=6.5, color=PAL["real"], marker="^", alpha=0.82, linewidths=0, zorder=4)

    for (a, b) in [((cx - 0.14, cy + 0.50), (cx + 0.16, cy + 0.44)),
                   ((cx - 0.30, cy + 0.05), (cx - 0.14, cy - 0.20)),
                   ((cx + 0.34, cy - 0.05), (cx + 0.16, cy - 0.22))]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=PAL["muted"], lw=0.75, ls=":", alpha=0.85, zorder=2)

    el_pts = [(-0.5, 1.0), (0.5, 1.0), (-1.5, 0.0), (-0.5, 0.0), (0.5, 0.0), (1.5, 0.0), (-0.5, -1.0), (0.5, -1.0)]
    for ex, ey in el_pts:
        ax.add_patch(patches.Circle((cx + ex * 0.62, cy + ey * 0.62), 0.10,
                                    facecolor=PAL["white"], edgecolor=PAL["ink"], linewidth=1.0, zorder=5))
    ax.add_patch(patches.Circle((cx - 0.5 * 0.62, cy), 0.10, facecolor="#F5C71A", edgecolor=PAL["ink"], lw=1.1, zorder=6))
    ax.add_patch(patches.Circle((cx - 0.5 * 0.62, cy), 0.29, facecolor="none", edgecolor="#C88A00", lw=0.95, zorder=5))

    ax.plot([cx - 0.80, cx + 0.80], [2.08, 2.08], color=PAL["ink"], lw=1.0)
    ax.text(cx, 1.88, "900 $\\mu$m dome (250 $\\mu$m high)\n6,000 cells/org $\\times$ 4 orgs/chip",
            ha="center", va="top", fontsize=5.15, color=PAL["muted"], linespacing=1.22)

    # Clean non-overlapping 2-row mini cell legend strictly left of x=4.22
    ax.scatter([0.22], [0.88], s=8.5, color=PAL["twin"])
    ax.text(0.37, 0.88, "E-RS", fontsize=4.85, va="center", color=PAL["ink"])
    ax.scatter([1.14], [0.88], s=10.5, color=PAL["gold"], edgecolor=PAL["ink"], lw=0.35)
    ax.text(1.29, 0.88, "E-IB (25%)", fontsize=4.85, va="center", color=PAL["ink"])
    ax.scatter([2.98], [0.88], s=8.5, color=PAL["real"], marker="^")
    ax.text(3.13, 0.88, "I (20%)", fontsize=4.85, va="center", color=PAL["ink"])
    ax.add_patch(patches.Circle((0.22, 0.42), 0.07, facecolor=PAL["white"], edgecolor=PAL["ink"], lw=0.8))
    ax.text(0.37, 0.42, "MEA site (200 $\\mu$m, 2–4–2)", fontsize=4.8, va="center", color=PAL["muted"])

    # Right: 4 stacked biophysical mechanism callout boxes sized for PDF vector font metrics
    boxes = [
        ("1. Conductance LIF + 3-Cluster Dome",
         "AMPA + Mg$^{2+}$-NMDA + GABA$_A$ + GABA$_B$\n3 clusters (bridge 0.004), 2-scale E, STP",
         PAL["twin"]),
        ("2. Gated Layer-5 IB Plateaus",
         "25% E cells, Mg$^{2+}$-NMDA & GABA$_B$ shunt\nSustains 0.8–2.0 s bursts without seizure",
         "#A87400"),
        ("3. Terminal-Free axon_p + 3 ms MEA",
         "Axons stop 40 $\\mu$m pre-soma; inh 0.55$\\times$\nAmplitude falloff + FinalSpark 3 ms rule",
         PAL["frozen"]),
        ("4. Stabilized Reversed Plasticity",
         "Reversed STDP (rev_mir_05) + Het. pull\n+ slow InhibitoryScaling ($\\eta$=3e-7, $\\tau$=20 s)",
         PAL["real"]),
    ]
    bx, bw, bh = 4.28, 6.92, 1.34
    for i, (title, body, col) in enumerate(boxes):
        by = 5.02 - i * 1.54
        ax.add_patch(patches.FancyBboxPatch(
            (bx, by), bw, bh, boxstyle="round,pad=0.03,rounding_size=0.12",
            facecolor=PAL["white"], edgecolor=col, linewidth=0.95,
        ))
        ax.add_patch(patches.Rectangle((bx, by + 0.06), 0.10, bh - 0.12, facecolor=col, edgecolor="none"))
        ax.text(bx + 0.20, by + bh - 0.27, title, fontsize=5.65, fontweight="bold", color=col, va="center")
        ax.text(bx + 0.20, by + 0.44, body, fontsize=5.08, color=PAL["ink"], va="center", linespacing=1.26)


def draw_rasters(ax_top, ax_mid, ax_bot) -> None:
    ras = np.load(DATA / "rasters_fig1.npz")
    specs = [
        (ax_top, ras["tum_t"], ras["tum_ch"], PAL["real"],
         "Real (TU Munich)", "0.9 bursts/min | 789 ms"),
        (ax_mid, ras["v2_t"], ras["v2_ch"], PAL["twin"],
         "Twin v2.0 (s0)", "1.55 bursts/min | 1.9 s"),
        (ax_bot, ras["v1_20k_t"], ras["v1_20k_ch"], PAL["v1"],
         "Legacy v1 (gpu_20k)", "39.3 bursts/min | 41 ms"),
    ]
    for idx, (ax, tt, ch, col, title, stat) in enumerate(specs):
        ax.set_facecolor(PAL["white"])
        if len(tt):
            ax.vlines(tt, ch - 0.38, ch + 0.38, color=col, linewidth=0.62, alpha=0.88)
        ax.set_xlim(0, 60)
        ax.set_ylim(-0.6, 7.6)
        ax.set_yticks([0, 7])
        ax.set_yticklabels(["1", "8"], fontsize=6.4)
        ax.set_title(title, loc="left", fontsize=7.1, fontweight="bold", color=col, pad=2.5)
        ax.text(1.0, 1.05, stat, transform=ax.transAxes, ha="right", va="bottom",
                fontsize=6.1, color=PAL["muted"])
        clean_axes(ax, grid_axis="")
        if idx < 2:
            ax.set_xticklabels([])
            ax.tick_params(axis="x", length=0)
        else:
            ax.set_xlabel("Time (s)", fontsize=7.5)
        if idx == 1:
            ax.set_ylabel("MEA electrode", fontsize=7.4)


def draw_scorecard(ax) -> None:
    card = load_json("card.json")
    s2ab = load_json("stage2ab_bracket.json")["cards"]["b2_a6_mid"]
    s2c = load_json("stage2c_holdout.json")
    fs437 = load_json("fs437_summary.json")

    must_feats = [f for f in card["features"] if f["level"] == "organoid" and f["tier"] == "must"]
    base_sc = card["base_model"]["score"]
    v2_s0 = s2ab["seed0"]["vals"]
    v2_unseen = s2c["holdout_cards"]["pooled_unseen"]["vals"]

    labels = {
        "rate_hz": "Electrode rate (Hz)",
        "bursts_min": "Bursts / min",
        "burst_ms": "Burst duration (ms)",
        "rise_ms": "Burst rise 10–90% (ms)",
        "join_ms": "Electrode join span (ms)",
        "burst_hz": "In-burst rate (Hz)",
        "within": "Within-group corr.",
        "between": "Between-group corr.",
        "local_share": "Local-event share",
        "small_all8": "Small pulse ign. (80–160 pC)",
        "large_all8": "Large pulse ign. (300–450 pC)",
        "trend": "Pulse charge trend",
        "single": "Single-electrode ign. (400 pC)",
        "same_fast": "Same-group reply (150–300 ms)",
        "same_slow": "Same-group reply (0.7–1.5 s)",
        "other_fast": "Cross-group reply (150–300 ms)",
        "other_slow": "Cross-group reply (0.7–1.5 s)",
        "rest_ratio": "Rested / fast reply ratio",
        "wires": "Held-out wire yield",
    }

    def norm_val(val: float | None, real: dict) -> float | None:
        if val is None:
            return None
        lo = 0.0 if real["p5"] is None else float(real["p5"])
        hi = float(real["p95"])
        span = max(hi - lo, 1e-6)
        return (float(val) - lo) / span

    n = len(must_feats)
    xs = np.arange(n)

    ax.axhspan(0.0, 1.0, facecolor=PAL["real_bg"], alpha=0.72, zorder=0, label="Real organoid p5–p95 band")
    ax.axhline(0.0, color=PAL["real"], lw=0.8, ls="--", alpha=0.65, zorder=1)
    ax.axhline(1.0, color=PAL["real"], lw=0.8, ls="--", alpha=0.65, zorder=1)

    med_y = [norm_val(f["real"]["median"], f["real"]) for f in must_feats]
    ax.scatter(xs, med_y, marker="_", s=95, linewidths=2.0, color=PAL["real"], zorder=3, label="Real median")

    for div in (8.5, 12.5):
        ax.axvline(div, color="#BCC5D1", lw=0.9, ls=":", zorder=1)
    ax.text(4.0, 1.70, "Quiet spontaneous (9)", ha="center", va="top", fontsize=7.2, fontweight="bold", color=PAL["muted"])
    ax.text(10.5, 1.70, "Pulse ignition (4)", ha="center", va="top", fontsize=7.2, fontweight="bold", color=PAL["muted"])
    ax.text(15.5, 1.70, "Evoked pathway replies (6)", ha="center", va="top", fontsize=7.2, fontweight="bold", color=PAL["muted"])

    YLO, YHI = -0.62, 1.52
    series = [
        ("v1 base (6/13 read; 6 unread)", base_sc, True, PAL["v1"], "s", -0.22, 24),
        ("v2.0 tuning s0 (18/19 PASS)", v2_s0, False, PAL["twin_lt"], "D", 0.0, 26),
        ("v2.0 unseen s2–3 (16/19)", v2_unseen, False, PAL["twin"], "o", 0.22, 34),
    ]
    for name, src, is_base, col, mk, dx, sz in series:
        px, py = [], []
        for i, f in enumerate(must_feats):
            k = f["feature"]
            raw = (src.get(k) or {}).get("value") if is_base else src.get(k)
            nv = norm_val(raw, f["real"])
            if nv is None:
                if is_base:
                    ax.text(i + dx, 0.5, "?", ha="center", va="center", fontsize=7.2, fontweight="bold", color=PAL["v1"])
                continue
            clipped = float(np.clip(nv, YLO + 0.05, YHI - 0.05))
            px.append(i + dx)
            py.append(clipped)
            if nv > YHI - 0.05:
                ax.annotate("", xy=(i + dx, YHI + 0.02), xytext=(i + dx, YHI - 0.10),
                            arrowprops=dict(arrowstyle="->", color=col, lw=0.85))
            elif nv < YLO + 0.05:
                ax.annotate("", xy=(i + dx, YLO - 0.02), xytext=(i + dx, YLO + 0.10),
                            arrowprops=dict(arrowstyle="->", color=col, lw=0.85))
        ax.scatter(px, py, s=sz, color=col, marker=mk, edgecolor=PAL["white"], linewidths=0.5, zorder=5, label=name)

    # Clean non-overlapping callouts for all 3 unseen v2.0 misses
    ax.annotate("467 ms (>442)", xy=(4.22, 1.075), xytext=(4.22, 1.32), ha="center", va="center",
                fontsize=5.8, color=PAL["twin"], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc=PAL["white"], ec=PAL["twin"], lw=0.55),
                arrowprops=dict(arrowstyle="->", color=PAL["twin"], lw=0.65))
    ax.annotate("0.604 (<0.741)", xy=(8.22, -0.53), xytext=(6.65, -0.45), ha="center", va="center",
                fontsize=5.8, color=PAL["twin"], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc=PAL["white"], ec=PAL["twin"], lw=0.55),
                arrowprops=dict(arrowstyle="->", color=PAL["twin"], lw=0.65))
    ax.annotate("0.879 (<1.031)", xy=(13.22, -0.072), xytext=(11.4, -0.44), ha="center", va="center",
                fontsize=5.8, color=PAL["twin"], fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc=PAL["white"], ec=PAL["twin"], lw=0.55),
                arrowprops=dict(arrowstyle="->", color=PAL["twin"], lw=0.65))

    ax.set_xlim(-0.7, n - 0.3)
    ax.set_ylim(YLO - 0.08, 1.78)
    ax.set_xticks(xs)
    ax.set_xticklabels([labels[f["feature"]] for f in must_feats], rotation=35, ha="right", fontsize=6.7)
    ax.set_yticks([0.0, 0.5, 1.0])
    ax.set_yticklabels(["p5\n(floor)", "mid", "p95\n(ceiling)"], fontsize=6.9)
    ax.set_ylabel("Position within real\np5–p95 band", fontsize=7.6)
    clean_axes(ax, grid_axis="")

    tum = s2c["tum_standalone"]
    badge = (
        f"Standalone spontaneous (unseen s2–3): "
        f"TU Munich (44 orgs) {tum['all_in']}/9 in p5–p95 ({tum['gated_in']}/5 gated, {tum['iqr_in']}/9 IQR)  |  "
        f"fs369 {fs437['in_fs369_count']}/9  |  near-silent fs437 {fs437['in_fs437_count']}/9"
    )
    ax.text(0.50, 1.015, badge, transform=ax.transAxes, ha="center", va="bottom", fontsize=6.15,
            color=PAL["ink"], fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc=PAL["panel"], ec="#C5CEDB", lw=0.7))
    ax.legend(loc="upper center", ncol=3, fontsize=6.4, frameon=True, bbox_to_anchor=(0.50, 1.24))


def main() -> None:
    setup_style()
    fig = plt.figure(figsize=(7.5, 7.5))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.02, 1.15], width_ratios=[1.22, 1.0],
                  hspace=0.46, wspace=0.20)

    ax_arch = fig.add_subplot(gs[0, 0])
    draw_architecture(ax_arch)
    panel_label(ax_arch, "A", x=-0.02, y=1.03)

    gs_ras = gs[0, 1].subgridspec(3, 1, hspace=0.45)
    ax_r0 = fig.add_subplot(gs_ras[0])
    ax_r1 = fig.add_subplot(gs_ras[1])
    ax_r2 = fig.add_subplot(gs_ras[2])
    draw_rasters(ax_r0, ax_r1, ax_r2)
    panel_label(ax_r0, "B", x=-0.12, y=1.18)

    ax_card = fig.add_subplot(gs[1, :])
    draw_scorecard(ax_card)
    panel_label(ax_card, "C", x=-0.06, y=1.20)

    save_fig(fig, "fig1_architecture_scorecard")


if __name__ == "__main__":
    main()
