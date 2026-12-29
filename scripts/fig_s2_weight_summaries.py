"""Supplementary Figure S2: Per-chip synaptic weight-remodeling summaries across
Experiments 1, 2, 3 (60 min & exploratory 180 min), and 5.
Explicitly displays per-chip summary distributions (distinct from individual-synapse distributions).
"""
from __future__ import annotations

import csv
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, assert_points_in_bounds, clean_axes, panel_label, save_fig, setup_style


def read_csv(rel: str) -> list[dict]:
    with open(DATA / "v3_tables" / rel, newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    setup_style()
    e1_w = read_csv("exp1_weights.csv")
    e2_c = read_csv("exp2_chips.csv")
    e3_t60 = read_csv("exp3_traces_60m.csv")
    e3_t180 = read_csv("exp3b_traces_180m.csv")
    e5_c = read_csv("exp5_chips.csv")

    fig = plt.figure(figsize=(7.2, 5.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.05, 1.05], width_ratios=[1.15, 1.0],
                  hspace=0.48, wspace=0.36)
    rng = np.random.default_rng(31)

    # Panel A: Exp 2 per-chip weight ratios (E->E, E->I, I->E) across 7 arms
    ax_a = fig.add_subplot(gs[0, 0])
    arms = ["ee_only", "full", "stdp_only", "scaling_only", "frozen", "conv_stdp", "ei_only"]
    a_lbls = ["E$\\to$E", "Full", "STDP", "Scale", "Froz.", "Conv.", "E$\\to$I"]
    by_a = defaultdict(list)
    for r in e2_c:
        by_a[r["arm"]].append(r)

    ax_a.axhline(1.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    xs = np.arange(len(arms))
    pts_ax, pts_ay = [], []
    for off, col_k, col, lbl in [(-0.22, "ee_ratio", PAL["twin"], "E$\\to$E ratio"),
                                  (0.0, "ei_ratio", PAL["v1"], "E$\\to$I ratio"),
                                  (0.22, "ie_ratio", PAL["gold"], "I$\\to$E ratio")]:
        for i, a in enumerate(arms):
            ys = np.array([float(r[col_k]) for r in by_a[a]], float)
            jx = np.full(len(ys), i + off) + rng.uniform(-0.04, 0.04, len(ys))
            pts_ax.extend(jx.tolist())
            pts_ay.extend(ys.tolist())
            ax_a.scatter(jx, ys, s=9, color=col, alpha=0.48, linewidths=0, zorder=3)
            ax_a.plot([i + off - 0.09, i + off + 0.09], [ys.mean(), ys.mean()],
                      color=col, lw=1.8, zorder=5, label=lbl if i == 0 else None)

    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(a_lbls, fontsize=6.2)
    ylo_a = min(0.950, min(pts_ay) - 0.005)
    yhi_a = max(1.025, max(pts_ay) + 0.005)
    ax_a.set_ylim(ylo_a, yhi_a)
    ax_a.set_yticks([0.96, 0.98, 1.00, 1.02])
    ax_a.set_ylabel("Per-chip mean weight ratio")
    ax_a.set_title("Exp 2: Per-chip mean ratios (n = 12 chips)", loc="left")
    clean_axes(ax_a)
    assert_points_in_bounds(ax_a, pts_ax, pts_ay, "FigS2A")
    ax_a.legend(loc="lower left", fontsize=5.6, ncol=3, columnspacing=0.8)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: Exp 1 active-rest weight trajectory (train -> 30 s -> 60 s -> 300 s, n = 12 chips)
    ax_b = fig.add_subplot(gs[0, 1])
    phases = ["train", "active_rest_30s", "active_rest_60s", "active_rest_300s"]
    p_lbls = ["End\ntrain", "+30 s\nrest", "+60 s\nrest", "+300 s\nrest"]
    by_p = defaultdict(lambda: defaultdict(list))
    for r in e1_w:
        by_p[r["phase"]][int(r["seed"])].append(r)

    xp = np.arange(len(phases))
    pts_bx, pts_by = [], []
    for col_k, col, lbl in [("ee_gt10", PAL["twin"], "E$\\to$E"),
                            ("ei_gt10", PAL["real"], "E$\\to$I"),
                            ("ie_gt10", PAL["gold"], "I$\\to$E")]:
        means = []
        for i, ph in enumerate(phases):
            chip_v = [np.mean([float(x[col_k]) * 100 for x in by_p[ph][sd]]) for sd in sorted(by_p[ph])]
            means.append(np.mean(chip_v))
            jx = np.full(len(chip_v), i) + rng.uniform(-0.08, 0.08, len(chip_v))
            pts_bx.extend(jx.tolist())
            pts_by.extend(chip_v)
            ax_b.scatter(jx, chip_v, s=10, color=col, alpha=0.45, linewidths=0, zorder=3)
        ax_b.plot(xp, means, color=col, lw=1.6, marker="o", ms=4.0, label=lbl, zorder=5)

    ax_b.set_xticks(xp)
    ax_b.set_xticklabels(p_lbls, fontsize=6.1)
    ax_b.set_ylim(0, max(7.0, max(pts_by) + 0.8))
    ax_b.set_yticks([0, 2, 4, 6])
    ax_b.set_ylabel("Per-chip remodeled (%)")
    ax_b.set_title("Exp 1: Natural active rest (n = 12)", loc="left")
    clean_axes(ax_b)
    assert_points_in_bounds(ax_b, pts_bx, pts_by, "FigS2B")
    ax_b.legend(loc="upper center", fontsize=5.1, ncol=3, columnspacing=0.6, handlelength=1.2)
    panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Exp 3 (60 m, n=8) & Exp 3B (180 m, n=2) end-of-task per-chip summaries
    ax_c = fig.add_subplot(gs[1, 0])
    def end_by_seed(rows, kind):
        m = defaultdict(list)
        for r in rows:
            if r["kind"] == kind and r["phase"] == "task":
                m[int(r["seed"])].append(r)
        return [m[sd][-1] for sd in sorted(m)]

    groups_c = [
        ("60 m\nstim (8)", end_by_seed(e3_t60, "long")),
        ("60 m\nunstim (8)", end_by_seed(e3_t60, "unstim")),
        ("180 m\nstim (2)", end_by_seed(e3_t180, "long")),
        ("180 m\nunstim (2)", end_by_seed(e3_t180, "unstim")),
    ]
    xc = np.arange(len(groups_c))
    w_c = 0.24
    pts_cx, pts_cy = [], []
    for off, col_k, col, lbl in [(-w_c, "ee_gt10", PAL["twin"], "E$\\to$E"),
                                  (0.0, "ei_gt10", PAL["real"], "E$\\to$I"),
                                  (w_c, "ie_gt10", PAL["gold"], "I$\\to$E")]:
        ms = [np.mean([float(r[col_k]) * 100 for r in rows]) for _, rows in groups_c]
        ax_c.bar(xc + off, ms, width=w_c, color=col, alpha=0.84, label=lbl, zorder=3)
        for i, (_, rows) in enumerate(groups_c):
            ys = [float(r[col_k]) * 100 for r in rows]
            jx = np.full(len(ys), i + off) + rng.uniform(-0.04, 0.04, len(ys))
            pts_cx.extend(jx.tolist())
            pts_cy.extend(ys)
            ax_c.scatter(jx, ys, s=11, color=PAL["ink"], alpha=0.55, linewidths=0, zorder=5)

    ax_c.set_xticks(xc)
    ax_c.set_xticklabels([g[0] for g in groups_c], fontsize=6.1)
    ax_c.set_ylim(0, max(16.5, max(pts_cy) + 1.5))
    ax_c.set_ylabel("Per-chip |$\\Delta w$|>10% (%)")
    ax_c.set_title("Exp 3 & 3B: Per-chip end remodeling", loc="left")
    clean_axes(ax_c)
    assert_points_in_bounds(ax_c, pts_cx, pts_cy, "FigS2C")
    ax_c.legend(loc="upper left", fontsize=5.6, ncol=3)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # Panel D: Exp 5 end-of-protocol per-chip remodeling across 5 arms (n = 12 chips)
    ax_d = fig.add_subplot(gs[1, 1])
    modes5 = ["coached", "yoked_replay", "yoked_frozen", "yoked_random", "uncoached"]
    lbl5 = ["Coach", "Replay", "Frozen", "Rand.", "Uncoach"]
    by_m5 = defaultdict(list)
    for r in e5_c:
        by_m5[r["mode"]].append(r)

    xd = np.arange(len(modes5))
    w_d = 0.25
    pts_dx, pts_dy = [], []
    for off, col_k, col, lbl in [(-w_d, "w_final_ee_gt10", PAL["twin"], "E$\\to$E"),
                                  (0.0, "w_final_ei_gt10", PAL["real"], "E$\\to$I"),
                                  (w_d, "w_final_ie_gt10", PAL["gold"], "I$\\to$E")]:
        ms = [np.mean([float(r[col_k]) * 100 for r in by_m5[m]]) for m in modes5]
        ax_d.bar(xd + off, ms, width=w_d, color=col, alpha=0.84, label=lbl, zorder=3)
        for i, m in enumerate(modes5):
            ys = [float(r[col_k]) * 100 for r in by_m5[m]]
            jx = np.full(len(ys), i + off) + rng.uniform(-0.04, 0.04, len(ys))
            pts_dx.extend(jx.tolist())
            pts_dy.extend(ys)
            ax_d.scatter(jx, ys, s=8, color=PAL["ink"], alpha=0.45, linewidths=0, zorder=5)

    ax_d.set_xticks(xd)
    ax_d.set_xticklabels(lbl5, fontsize=6.0)
    ax_d.set_ylim(0, max(12.0, max(pts_dy) + 1.2))
    ax_d.set_ylabel("Per-chip |$\\Delta w$|>10% (%)")
    ax_d.set_title("Exp 5: Per-chip end remodeling (n = 12)", loc="left")
    clean_axes(ax_d)
    assert_points_in_bounds(ax_d, pts_dx, pts_dy, "FigS2D")
    ax_d.legend(loc="upper right", fontsize=5.5, ncol=3)
    panel_label(ax_d, "D", x=-0.18, y=1.06)

    save_fig(fig, "fig_s2_weight_summaries")


if __name__ == "__main__":
    main()
