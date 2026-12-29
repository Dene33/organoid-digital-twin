"""Figure 5: Computational boundary conditions — Experiment 4 (many-standards control)
and Experiment 5 (multi-reversal vs. open-loop replay), 12 fresh chips.
Plain-English labels and compact height for letter-format readability.
"""
from __future__ import annotations

import csv
import gzip
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, assert_points_in_bounds, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def read_exp4_chips() -> list[dict]:
    with open(DATA / "v3_tables" / "exp4_chips.csv", newline="") as f:
        return list(csv.DictReader(f))


def read_exp5_trials() -> list[dict]:
    with gzip.open(DATA / "v3_tables" / "exp5_trials.csv.gz", "rt", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    setup_style()
    e4 = load_json("exp4_deviance.json")["result"]
    e5 = load_json("exp5_reversal.json")["result"]
    e4_chips = read_exp4_chips()
    e5_trials = read_exp5_trials()

    fig = plt.figure(figsize=(7.2, 4.95))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.05, 1.12], width_ratios=[1.10, 1.0],
                  hspace=0.52, wspace=0.50)

    # Panel A (Exp 4): Same-stimulus responses
    ax_a = fig.add_subplot(gs[0, 0])
    late_dec_rows = [r for r in e4_chips if r["regime"] == "late_all_wells" and r["readout"] == "raw_dec"]
    cond_keys = [
        ("b_std_pl", "Frequent\n(plastic)", PAL["frozen"]),
        ("b_ms_pl", "5-stim\n(plastic)", PAL["twin_lt"]),
        ("b_dev_pl", "Oddball\n(plastic)", PAL["twin"]),
        ("b_pred_pl", "Periodic\n(plastic)", "#1B8A72"),
        ("b_ms_fr", "5-stim\n(frozen)", PAL["dead"]),
        ("b_dev_fr", "Oddball\n(frozen)", "#6E7B8B"),
    ]
    xa = np.arange(len(cond_keys))
    rng = np.random.default_rng(23)

    pts_5ax, pts_5ay = [], []
    for i, (k, lbl, col) in enumerate(cond_keys):
        ys = np.array([float(r[k]) for r in late_dec_rows], float)
        ax_a.bar(i, ys.mean(), width=0.58, color=col, alpha=0.84, edgecolor="none",
                 yerr=ci95(ys), capsize=1.8, error_kw=dict(lw=0.8, ecolor=PAL["ink"]), zorder=3)
        jx = np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys))
        pts_5ax.extend(jx.tolist())
        pts_5ay.extend(ys.tolist())
        ax_a.scatter(jx, ys, s=8, color=PAL["ink"], alpha=0.40, linewidths=0, zorder=4)

    ax_a.axvline(3.5, color="#D8DEE6", lw=0.8, ls=":")
    sig_bracket(ax_a, 0, 1, 3.66, 0.10, "Local adapt. (12/12)", fontsize=5.1, color=PAL["twin"])
    sig_bracket(ax_a, 1, 2, 3.28, 0.08, "No extra jump", fontsize=4.9, color=PAL["muted"])

    ax_a.set_xticks(xa)
    ax_a.set_xticklabels([c[1] for c in cond_keys], fontsize=5.3)
    ax_a.set_xlim(-0.58, 5.58)
    ax_a.set_ylim(0, max(4.35, max(pts_5ay) + 0.15))
    ax_a.set_yticks([0, 1, 2, 3, 4])
    ax_a.set_ylabel("Target-site spikes / event", fontsize=7.0)
    ax_a.set_title("Exp 4: Same-stimulus replies (late)", loc="left")
    clean_axes(ax_a)
    assert_points_in_bounds(ax_a, pts_5ax, pts_5ay, "Fig5A")
    panel_label(ax_a, "A", x=-0.18, y=1.08)

    # Panel B (Exp 4): Equivalence bounds & regularity
    ax_b = fig.add_subplot(gs[0, 1])
    ld = e4["late_all_wells"]["raw_dec"]
    ll = e4["late_low_overlap_le_015"]["raw_dec"]
    fd = e4["full_all_wells"]["raw_dec"]

    tost_rows = [
        ("Extra deviance\n(late, target site)", ld["dd_interaction"], PAL["twin"], "Equiv. (p=0.003)"),
        ("Low-overlap sites\n(86/96 wire roles)", ll["dd_interaction"], PAL["twin_lt"], "Equiv. (p=0.022)"),
        ("Extra deviance\n(full stream)", fd["dd_interaction"], "#1B8A72", "Equiv. (p<10⁻⁴)"),
        ("Sequence regularity\n(gap-5 matched)", ld["reg_gap5_matched"], PAL["stdp_off"], "Inconclusive"),
        ("Local adaptation\n(5-stim − frequent)", ld["ssa"], PAL["real"], "Strong (12/12)"),
    ]
    yb = np.arange(len(tost_rows))[::-1]
    ax_b.axvspan(-0.25, 0.25, facecolor=PAL["twin_bg"], alpha=0.85, zorder=0)
    ax_b.axvline(-0.25, color=PAL["twin"], lw=0.75, ls=":", zorder=1)
    ax_b.axvline(0.25, color=PAL["twin"], lw=0.75, ls=":", zorder=1)
    ax_b.axvline(0.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)

    for y_i, (lbl, st, col, tag) in zip(yb, tost_rows):
        m = st["diff"]
        lo95, hi95 = st["ci95"]
        lo90, hi90 = st["ci90"]
        ax_b.plot([lo95, hi95], [y_i, y_i], color=col, lw=0.9, alpha=0.65, zorder=3)
        ax_b.plot([lo90, hi90], [y_i, y_i], color=col, lw=2.2, zorder=4)
        ax_b.scatter([m], [y_i], s=21, color=col, edgecolor=PAL["white"], lw=0.45, zorder=5)
        ax_b.text(max(hi95, 0.27) + 0.03, y_i, tag, va="center", ha="left", fontsize=5.0,
                  fontweight="bold" if ("Equiv." in tag or "12/12" in tag) else "normal", color=col)

    ax_b.text(0.0, 4.55, "Equivalent to zero (±0.25 spikes)", ha="center", va="bottom",
              fontsize=5.0, fontweight="bold", color=PAL["twin"])
    ax_b.set_yticks(yb)
    ax_b.set_yticklabels([r[0] for r in tost_rows], fontsize=5.15)
    ax_b.set_xlim(-0.34, 1.05)
    ax_b.set_xticks([-0.25, 0.0, 0.25, 0.50])
    ax_b.set_ylim(-0.55, 4.98)
    ax_b.set_xlabel("Spike difference (90% thick / 95% thin CI)")
    ax_b.set_title("Equivalence test & regularity", loc="left")
    clean_axes(ax_b, grid_axis="x")
    panel_label(ax_b, "B", x=-0.46, y=1.08)

    # Panel C (Exp 5): Trial trajectories across 2 reversals
    ax_c = fig.add_subplot(gs[1, 0])
    modes = ["coached", "yoked_replay", "yoked_frozen", "yoked_random", "uncoached"]
    m_lbls = ["Coached", "Open-loop replay", "Frozen", "Random wire", "Uncoached"]
    m_cols = [PAL["twin"], PAL["gold"], PAL["frozen"], PAL["random"], PAL["dead"]]

    acc_grid = {m: np.zeros((12, 90), float) for m in modes}
    seed_to_i = {sd: i for i, sd in enumerate(e5["valid_seeds"])}
    for row in e5_trials:
        if row["phase"] == "online":
            acc_grid[row["mode"]][seed_to_i[int(row["seed"])], int(row["block"]) * 30 + int(row["idx"])] = float(row["correct"]) * 100.0

    ax_c.axhline(50.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    for b_end in (30, 60):
        ax_c.axvline(b_end + 0.5, color=PAL["stdp_off"], lw=1.0, ls="--", zorder=2)

    for m, lbl, col in zip(modes, m_lbls, m_cols):
        lw = 1.65 if m in ("coached", "yoked_replay") else 1.0
        ls = "-" if m in ("coached", "yoked_replay") else (":" if m == "uncoached" else "--")
        alpha = 0.95 if m in ("coached", "yoked_replay") else 0.70
        for bi in range(3):
            binned = acc_grid[m][:, bi * 30 : (bi + 1) * 30].reshape(12, 6, 5).mean(axis=2)
            xb = bi * 30 + np.array([3, 8, 13, 18, 23, 28], float)
            ax_c.plot(xb, binned.mean(axis=0), color=col, lw=lw, ls=ls, alpha=alpha,
                      label=lbl if bi == 0 else None, zorder=4 if m in ("coached", "yoked_replay") else 3)

    ax_c.text(15, 76.5, "Block 0\n(learn)", ha="center", va="top", fontsize=5.3, fontweight="bold", color=PAL["ink"])
    ax_c.text(45, 76.5, "Block 1\n(flip 1)", ha="center", va="top", fontsize=5.3, fontweight="bold", color=PAL["ink"])
    ax_c.text(75, 76.5, "Block 2\n(flip 2)", ha="center", va="top", fontsize=5.3, fontweight="bold", color=PAL["ink"])

    ax_c.set_xlim(1, 90)
    ax_c.set_xticks([1, 15, 30, 45, 60, 75, 90])
    ax_c.set_ylim(18, 79)
    ax_c.set_yticks([30, 40, 50, 60, 70])
    ax_c.set_xlabel("Trial (5-trial bins, 12 chips)")
    ax_c.set_ylabel("Choice accuracy (%)", fontsize=7.0)
    ax_c.set_title("Exp 5: Multi-reversal learning", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="lower center", fontsize=4.7, ncol=3, columnspacing=0.6, handlelength=1.2,
                frameon=True, facecolor=PAL["white"], edgecolor="none", framealpha=0.92)
    panel_label(ax_c, "C", x=-0.18, y=1.08)

    # Panel D (Exp 5): Pooled reversal accuracy & 60 s frozen memory
    gs_d = gs[1, 1].subgridspec(2, 1, hspace=0.40)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1], sharex=ax_d1)

    bm = e5["by_mode"]
    xd = np.arange(len(modes))
    short_m = ["Coach", "Replay", "Frozen", "Rand.", "Uncoach"]

    ax_d1.axhline(50.0, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    vals_acc = [bm[m]["rev_late_acc"] * 100.0 for m in modes]
    cis_acc = [ci95(np.asarray(bm[m]["per_chip_rev_late_acc"]) * 100.0) for m in modes]
    ax_d1.bar(xd, vals_acc, width=0.58, color=m_cols, alpha=0.86, yerr=cis_acc, capsize=1.6,
              error_kw=dict(lw=0.75, ecolor=PAL["ink"]), zorder=3)
    pts_d1x, pts_d1y = [], []
    for i, m in enumerate(modes):
        ys = np.asarray(bm[m]["per_chip_rev_late_acc"]) * 100.0
        jx = np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys))
        pts_d1x.extend(jx.tolist())
        pts_d1y.extend(ys.tolist())
        ax_d1.scatter(jx, ys, s=6.5, color=PAL["ink"], alpha=0.38, linewidths=0, zorder=4)
    sig_bracket(ax_d1, 0, 1, 75.5, 2.0, "No gain (p=0.57)", fontsize=4.75, color=PAL["muted"])
    sig_bracket(ax_d1, 0, 3, 85.0, 2.0, "Beats controls", fontsize=4.85, color=PAL["twin"])

    ax_d1.set_ylim(min(34.0, min(pts_d1y) - 3.0), max(96.0, max(pts_d1y) + 22.0))
    ax_d1.set_yticks([40, 60, 80])
    ax_d1.set_ylabel("Late rev. (%)", fontsize=6.4)
    ax_d1.set_title("Primary late rev. & 60 s mem. (sec.)", loc="left")
    clean_axes(ax_d1)
    assert_points_in_bounds(ax_d1, pts_d1x, pts_d1y, "Fig5D_top")
    plt.setp(ax_d1.get_xticklabels(), visible=False)
    ax_d1.tick_params(axis="x", length=0)

    ax_d2.axhline(0.0, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    vals_z = [bm[m]["rev_ret_z"] for m in modes]
    cis_z = [ci95(bm[m]["per_chip_rev_ret_z"]) for m in modes]
    ax_d2.bar(xd, vals_z, width=0.58, color=m_cols, alpha=0.86, yerr=cis_z, capsize=1.6,
              error_kw=dict(lw=0.75, ecolor=PAL["ink"]), zorder=3)
    pts_d2x, pts_d2y = [], []
    for i, m in enumerate(modes):
        ys = np.asarray(bm[m]["per_chip_rev_ret_z"], float)
        jx = np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys))
        pts_d2x.extend(jx.tolist())
        pts_d2y.extend(ys.tolist())
        ax_d2.scatter(jx, ys, s=6.5, color=PAL["ink"], alpha=0.38, linewidths=0, zorder=4)
    brk_y = max(max(pts_d2y) + 0.015, 0.295)
    sig_bracket(ax_d2, 0, 2, brk_y, 0.018, "11/12 vs. frozen", fontsize=4.8, color=PAL["twin"])

    ax_d2.set_xticks(xd)
    ax_d2.set_xticklabels(short_m, fontsize=5.6)
    ylo_d2 = min(-0.24, min(pts_d2y) - 0.03)
    yhi_d2 = max(0.39, brk_y + 0.09)
    ax_d2.set_ylim(ylo_d2, yhi_d2)
    ax_d2.set_yticks([-0.2, 0.0, 0.2])
    ax_d2.set_ylabel("60 s mem. (z)", fontsize=6.4)
    ax_d2.set_xlabel("Matched 500 trains (first 4 arms)")
    clean_axes(ax_d2)
    assert_points_in_bounds(ax_d2, pts_d2x, pts_d2y, "Fig5D_bot")
    panel_label(ax_d1, "D", x=-0.24, y=1.16)

    save_fig(fig, "fig5_boundary_conditions_v4")


if __name__ == "__main__":
    main()
