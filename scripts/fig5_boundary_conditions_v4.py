"""Figure 5: Computational boundary conditions — Experiment 4 (many-standards deviance
detection with TOST equivalence) and Experiment 5 (robot-independent multi-reversal
with yoked open-loop replay control).
"""
from __future__ import annotations

import csv
import gzip
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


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

    fig = plt.figure(figsize=(7.2, 5.9))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.08, 1.14], width_ratios=[1.10, 1.0],
                  hspace=0.48, wspace=0.48)

    # ------------------------------------------------------------------
    # Panel A (Exp 4): Same-physical-stimulus responses on target decoder (late window)
    # ------------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, 0])
    late_dec_rows = [r for r in e4_chips if r["regime"] == "late_all_wells" and r["readout"] == "raw_dec"]
    cond_keys = [
        ("b_std_pl", "Std.\n(plastic)", PAL["frozen"]),
        ("b_ms_pl", "Many-std\n(plastic)", PAL["twin_lt"]),
        ("b_dev_pl", "Odd. rand\n(plastic)", PAL["twin"]),
        ("b_pred_pl", "Odd. pred\n(plastic)", "#1B8A72"),
        ("b_ms_fr", "Many-std\n(frozen)", PAL["dead"]),
        ("b_dev_fr", "Odd. rand\n(frozen)", "#6E7B8B"),
    ]
    xa = np.arange(len(cond_keys))
    rng = np.random.default_rng(23)

    for i, (k, lbl, col) in enumerate(cond_keys):
        ys = np.array([float(r[k]) for r in late_dec_rows], float)
        m, err = ys.mean(), ci95(ys)
        ax_a.bar(i, m, width=0.58, color=col, alpha=0.84, edgecolor="none",
                 yerr=err, capsize=2.0, error_kw=dict(lw=0.85, ecolor=PAL["ink"]), zorder=3)
        ax_a.scatter(np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                     s=9, color=PAL["ink"], alpha=0.42, linewidths=0, zorder=4)

    ax_a.axvline(3.5, color="#D8DEE6", lw=0.8, ls=":")
    sig_bracket(ax_a, 0, 1, 3.68, 0.10, "+0.44 *** (12/12)", fontsize=5.3, color=PAL["twin"])
    sig_bracket(ax_a, 1, 2, 3.30, 0.08, "n.s.", fontsize=5.3, color=PAL["muted"])

    ax_a.set_xticks(xa)
    ax_a.set_xticklabels([c[1] for c in cond_keys], fontsize=5.5)
    ax_a.set_xlim(-0.58, 5.58)
    ax_a.set_ylim(0, 4.35)
    ax_a.set_yticks([0, 1, 2, 3, 4])
    ax_a.set_ylabel("Target-decoder spikes / event")
    ax_a.set_title("Exp 4: Same-stimulus replies (late)", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # ------------------------------------------------------------------
    # Panel B (Exp 4): TOST equivalence & regularity contrasts
    # ------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[0, 1])
    ld = e4["late_all_wells"]["raw_dec"]
    ll = e4["late_low_overlap_le_015"]["raw_dec"]
    fd = e4["full_all_wells"]["raw_dec"]
    la7 = e4["late_all_wells"]["raw_all7"]

    tost_rows = [
        ("Primary $\\Delta_{\\mathrm{DD}}$\n(late, decoder)", ld["dd_interaction"], ld["dd_interaction_tost"], PAL["twin"], "$p_{\\mathrm{TOST}}$=0.0033"),
        ("Low-overlap $\\Delta_{\\mathrm{DD}}$\n(86/96 roles ≤0.15)", ll["dd_interaction"], ll["dd_interaction_tost"], PAL["twin_lt"], "$p_{\\mathrm{TOST}}$=0.022"),
        ("Full-stream $\\Delta_{\\mathrm{DD}}$\n(events 1–300)", fd["dd_interaction"], fd["dd_interaction_tost"], "#1B8A72", "$p_{\\mathrm{TOST}}$=4.0e−5"),
        ("Gap-5 regularity\n(rand vs. periodic)", ld["reg_gap5_matched"], None, PAL["stdp_off"], "Inconclusive"),
        ("Local SSA\n(many-std − std)", ld["ssa"], None, PAL["real"], "$p$=2.1e−5 (12/12)"),
    ]
    yb = np.arange(len(tost_rows))[::-1]
    ax_b.axvspan(-0.25, 0.25, facecolor=PAL["twin_bg"], alpha=0.85, zorder=0)
    ax_b.axvline(-0.25, color=PAL["twin"], lw=0.75, ls=":", zorder=1)
    ax_b.axvline(0.25, color=PAL["twin"], lw=0.75, ls=":", zorder=1)
    ax_b.axvline(0.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)

    for y_i, (lbl, st, tost, col, tag) in zip(yb, tost_rows):
        m = st["diff"]
        lo95, hi95 = st["ci95"]
        lo90, hi90 = st["ci90"]
        ax_b.plot([lo95, hi95], [y_i, y_i], color=col, lw=0.95, alpha=0.65, zorder=3)
        ax_b.plot([lo90, hi90], [y_i, y_i], color=col, lw=2.3, zorder=4)
        ax_b.scatter([m], [y_i], s=24, color=col, edgecolor=PAL["white"], lw=0.5, zorder=5)
        ax_b.text(max(hi95, 0.27) + 0.03, y_i, tag, va="center", ha="left", fontsize=5.2,
                  fontweight="bold" if ("p_TOST" in tag or "12/12" in tag) else "normal", color=col)

    ax_b.text(0.0, 4.55, "TOST equivalence (±0.25 spikes)", ha="center", va="bottom",
              fontsize=5.2, fontweight="bold", color=PAL["twin"])
    ax_b.set_yticks(yb)
    ax_b.set_yticklabels([r[0] for r in tost_rows], fontsize=5.3)
    ax_b.set_xlim(-0.34, 1.05)
    ax_b.set_xticks([-0.25, 0.0, 0.25, 0.50])
    ax_b.set_ylim(-0.55, 4.95)
    ax_b.set_xlabel("Spike difference (thick 90% / thin 95% CI)")
    ax_b.set_title("Equivalence bounds & regularity", loc="left")
    clean_axes(ax_b, grid_axis="x")
    panel_label(ax_b, "B", x=-0.42, y=1.06)

    # ------------------------------------------------------------------
    # Panel C (Exp 5): Trial-by-trial trajectory across 3 blocks (B0 -> B1 -> B2)
    # ------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 0])
    modes = ["coached", "yoked_replay", "yoked_frozen", "yoked_random", "uncoached"]
    m_lbls = ["Coached", "Yoked replay", "Yoked frozen", "Yoked random", "Uncoached"]
    m_cols = [PAL["twin"], PAL["gold"], PAL["frozen"], PAL["random"], PAL["dead"]]

    acc_grid = {m: np.zeros((12, 90), float) for m in modes}
    seed_to_i = {sd: i for i, sd in enumerate(e5["valid_seeds"])}
    for row in e5_trials:
        if row["phase"] == "online":
            m = row["mode"]
            si = seed_to_i[int(row["seed"])]
            t_glob = int(row["block"]) * 30 + int(row["idx"])
            acc_grid[m][si, t_glob] = float(row["correct"]) * 100.0

    ax_c.axhline(50.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    for b_end in (30, 60):
        ax_c.axvline(b_end + 0.5, color=PAL["stdp_off"], lw=1.05, ls="--", zorder=2)

    # Plot 5-trial binned accuracy within each 30-trial block (6 points per block) so curves don't smear across reversals
    for m, lbl, col in zip(modes, m_lbls, m_cols):
        lw = 1.7 if m in ("coached", "yoked_replay") else 1.05
        ls = "-" if m in ("coached", "yoked_replay") else (":" if m == "uncoached" else "--")
        alpha = 0.95 if m in ("coached", "yoked_replay") else 0.72
        for bi in range(3):
            sl = acc_grid[m][:, bi * 30 : (bi + 1) * 30]  # (12, 30)
            binned = sl.reshape(12, 6, 5).mean(axis=2)    # (12, 6)
            xb = bi * 30 + np.array([3, 8, 13, 18, 23, 28], float)
            mean_b = binned.mean(axis=0)
            ax_c.plot(xb, mean_b, color=col, lw=lw, ls=ls, alpha=alpha,
                      label=lbl if bi == 0 else None, zorder=4 if m in ("coached", "yoked_replay") else 3)

    ax_c.text(15, 76.5, "Block 0\n(acq.)", ha="center", va="top", fontsize=5.6, fontweight="bold", color=PAL["ink"])
    ax_c.text(45, 76.5, "Block 1\n(rev. 1)", ha="center", va="top", fontsize=5.6, fontweight="bold", color=PAL["ink"])
    ax_c.text(75, 76.5, "Block 2\n(rev. 2)", ha="center", va="top", fontsize=5.6, fontweight="bold", color=PAL["ink"])

    ax_c.set_xlim(1, 90)
    ax_c.set_xticks([1, 15, 30, 45, 60, 75, 90])
    ax_c.set_ylim(20, 79)
    ax_c.set_yticks([30, 40, 50, 60, 70])
    ax_c.set_xlabel("Trial number (5-trial bins, n = 12 chips)")
    ax_c.set_ylabel("Choice accuracy (%)")
    ax_c.set_title("Exp 5: Multi-reversal trajectories", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="lower center", fontsize=5.0, ncol=3, columnspacing=0.75, handlelength=1.35,
                frameon=True, facecolor=PAL["white"], edgecolor="none", framealpha=0.92)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # ------------------------------------------------------------------
    # Panel D (Exp 5): Pooled reversal accuracy (B1+B2) & frozen 60 s retention z
    # ------------------------------------------------------------------
    gs_d = gs[1, 1].subgridspec(2, 1, hspace=0.38)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1], sharex=ax_d1)

    bm = e5["by_mode"]
    xd = np.arange(len(modes))
    short_m = ["Coach", "Replay", "Frozen", "Rand.", "Uncoach"]

    # Top: Pooled reversal late accuracy (%)
    ax_d1.axhline(50.0, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    vals_acc = [bm[m]["rev_late_acc"] * 100.0 for m in modes]
    cis_acc = [ci95(np.asarray(bm[m]["per_chip_rev_late_acc"]) * 100.0) for m in modes]
    ax_d1.bar(xd, vals_acc, width=0.58, color=m_cols, alpha=0.86, yerr=cis_acc, capsize=1.8,
              error_kw=dict(lw=0.8, ecolor=PAL["ink"]), zorder=3)
    for i, m in enumerate(modes):
        ys = np.asarray(bm[m]["per_chip_rev_late_acc"]) * 100.0
        ax_d1.scatter(np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                      s=7, color=PAL["ink"], alpha=0.38, linewidths=0, zorder=4)
    sig_bracket(ax_d1, 0, 1, 75.0, 2.0, "n.s. ($p$=0.57)", fontsize=5.0, color=PAL["muted"])
    sig_bracket(ax_d1, 0, 3, 83.5, 2.0, "* vs. controls", fontsize=5.1, color=PAL["twin"])

    ax_d1.set_ylim(34, 93)
    ax_d1.set_yticks([40, 50, 60, 70, 80])
    ax_d1.set_ylabel("Rev. acc. (%)", fontsize=6.6)
    ax_d1.set_title("Reversal & strictly frozen 60 s retention", loc="left")
    clean_axes(ax_d1)
    plt.setp(ax_d1.get_xticklabels(), visible=False)
    ax_d1.tick_params(axis="x", length=0)

    # Bottom: Strictly frozen 60 s retention neural z
    ax_d2.axhline(0.0, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    vals_z = [bm[m]["rev_ret_z"] for m in modes]
    cis_z = [ci95(bm[m]["per_chip_rev_ret_z"]) for m in modes]
    ax_d2.bar(xd, vals_z, width=0.58, color=m_cols, alpha=0.86, yerr=cis_z, capsize=1.8,
              error_kw=dict(lw=0.8, ecolor=PAL["ink"]), zorder=3)
    for i, m in enumerate(modes):
        ys = np.asarray(bm[m]["per_chip_rev_ret_z"], float)
        ax_d2.scatter(np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                      s=7, color=PAL["ink"], alpha=0.38, linewidths=0, zorder=4)
    sig_bracket(ax_d2, 0, 2, 0.212, 0.015, "*** (11/12)", fontsize=5.1, color=PAL["twin"])

    ax_d2.set_xticks(xd)
    ax_d2.set_xticklabels(short_m, fontsize=5.9)
    ax_d2.set_ylim(-0.08, 0.285)
    ax_d2.set_yticks([-0.05, 0.0, 0.10, 0.20])
    ax_d2.set_ylabel("60 s ret. (z)", fontsize=6.6)
    ax_d2.set_xlabel("Matched 500 feedback trains (first 4 arms)")
    clean_axes(ax_d2)
    panel_label(ax_d1, "D", x=-0.22, y=1.14)

    save_fig(fig, "fig5_boundary_conditions_v4")


if __name__ == "__main__":
    main()
