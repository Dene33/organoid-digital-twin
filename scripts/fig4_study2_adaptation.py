"""Figure 4: Minimalist confirmatory Study 2 — oracle-free adaptation & 60 s washout retention."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

from common_style import DATA, PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def main() -> None:
    setup_style()
    d = load_json("app1_confirm.json")["result"]
    cb = load_json("classical_baseline.json")
    s11 = load_json("seed11_traj.json")
    bm = d["by_mode"]

    modes = ["coached", "frozen", "random", "none"]
    m_lbls = ["Coached", "Frozen", "Random", "No coach"]
    m_cols = [PAL["twin"], PAL["frozen"], PAL["random"], PAL["none"]]

    fig = plt.figure(figsize=(7.2, 5.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.10, 1.0], width_ratios=[1.38, 1.0],
                  hspace=0.46, wspace=0.34)

    # Panel A: Clean single-axis online & 60 s washout bipedal standing survival
    ax_a = fig.add_subplot(gs[0, 0])
    x_on = np.array([0.0, 0.85, 1.70, 2.55, 3.40])
    x_rt = np.array([4.65, 5.50, 6.35, 7.20])

    ax_a.axvline(4.02, color="#D8DEE6", lw=0.8, zorder=1)
    ax_a.axhline(cb["toggle_on_1_fall_late"] * 100.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    ax_a.text(7.55, cb["toggle_on_1_fall_late"] * 100.0 + 1.5, "Classical 1-fall toggle (93.9% exp. / 93.1% replay)",
              ha="right", va="bottom", fontsize=5.7, color=PAL["muted"], style="italic")

    rng = np.random.default_rng(11)
    # Online bars (4 modes + uncorrected teacher)
    on_vals = [bm[m]["full_late"] * 100.0 for m in modes] + [d["uncorrected"]["full_late"] * 100.0]
    on_cis = [ci95(np.array(bm[m]["per_chip_full"]) * 100.0) for m in modes] + [0.0]
    on_cols = m_cols + [PAL["dead"]]
    ax_a.bar(x_on, on_vals, width=0.62, color=on_cols, alpha=0.86, edgecolor="none",
             yerr=on_cis, capsize=2.2, error_kw=dict(lw=0.85, ecolor=PAL["ink"]))
    for i, m in enumerate(modes):
        ys = np.array(bm[m]["per_chip_full"]) * 100.0
        ax_a.scatter(np.full(len(ys), x_on[i]) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                     s=9, color=PAL["ink"], alpha=0.42, linewidths=0, zorder=4)
    ax_a.text(x_on[0], 6.0, f"{on_vals[0]:.0f}%", ha="center", va="bottom", fontsize=6.3, fontweight="bold", color=PAL["white"])
    ax_a.text(x_on[4], on_vals[4] + 2.5, "3.9%", ha="center", va="bottom", fontsize=6.0, color=PAL["muted"])

    # Washout bars (4 modes)
    rt_vals = [bm[m]["ret_full"] * 100.0 for m in modes]
    rt_cis = [ci95(np.array(bm[m]["per_chip_ret_full"]) * 100.0) for m in modes]
    ax_a.bar(x_rt, rt_vals, width=0.62, color=m_cols, alpha=0.86, edgecolor="none",
             yerr=rt_cis, capsize=2.2, error_kw=dict(lw=0.85, ecolor=PAL["ink"]))
    for i, m in enumerate(modes):
        ys = np.array(bm[m]["per_chip_ret_full"]) * 100.0
        ax_a.scatter(np.full(len(ys), x_rt[i]) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                     s=9, color=PAL["ink"], alpha=0.42, linewidths=0, zorder=4)
    ax_a.text(x_rt[0], 6.0, f"{rt_vals[0]:.0f}%", ha="center", va="bottom", fontsize=6.3, fontweight="bold", color=PAL["white"])

    sig_bracket(ax_a, x_on[0], x_on[1], 75.5, 2.2, "*", fontsize=7.0)
    sig_bracket(ax_a, x_on[0], x_on[3], 82.0, 2.2, "***", fontsize=6.8)
    sig_bracket(ax_a, x_rt[0], x_rt[1], 78.5, 2.2, "**", fontsize=7.0)
    sig_bracket(ax_a, x_rt[0], x_rt[3], 85.0, 2.2, "*", fontsize=6.8)

    ax_a.text(1.70, 107.5, "Online late-block", ha="center", va="top", fontsize=7.0, fontweight="bold", color=PAL["ink"])
    ax_a.text(5.92, 107.5, "After 60 s rest", ha="center", va="top", fontsize=7.0, fontweight="bold", color=PAL["ink"])

    ax_a.set_xticks(np.concatenate([x_on, x_rt]))
    ax_a.set_xticklabels(m_lbls + ["Uncorr."] + m_lbls, fontsize=6.2, rotation=26, ha="right")
    ax_a.set_xlim(-0.55, 7.75)
    ax_a.set_ylim(0, 110)
    ax_a.set_yticks([0, 25, 50, 75, 100])
    ax_a.set_ylabel("Full-20 s standing (%)")
    ax_a.set_title("Bipedal adaptation & retention (n = 12)", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.13, y=1.06)

    # Panel B: Dedicated clean panel for 60 s frozen post-washout neural shift (12/12 positive)
    ax_b = fig.add_subplot(gs[0, 1])
    xb = np.arange(4)
    ax_b.axhline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    for i, m in enumerate(modes):
        ys = np.array(bm[m]["per_chip_ret_z"])
        mean_y, err_y = ys.mean(), ci95(ys)
        ax_b.scatter(np.full(len(ys), i) + rng.uniform(-0.12, 0.12, len(ys)), ys,
                     s=16, color=m_cols[i], alpha=0.55, linewidths=0, zorder=3)
        ax_b.errorbar(i, mean_y, yerr=err_y, fmt="o", ms=5.4, color=m_cols[i],
                      ecolor=PAL["ink"], elinewidth=1.0, capsize=2.8,
                      markeredgecolor=PAL["white"], markeredgewidth=0.65, zorder=5)

    sig_bracket(ax_b, 0, 1, 0.325, 0.015, "***", fontsize=6.8)
    sig_bracket(ax_b, 0, 3, 0.370, 0.015, "** (12/12 pooled)", fontsize=6.0)

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels(m_lbls, fontsize=6.7, rotation=16, ha="right")
    ax_b.set_ylim(-0.29, 0.44)
    ax_b.set_yticks([-0.2, 0.0, 0.2, 0.4])
    ax_b.set_ylabel("Pooled post-rest shift (z)")
    ax_b.set_title("Post-rest neural preference (60 s)", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.20, y=1.06)

    # Panel C: Single-chip online learning & unannounced fault reversal
    ax_c = fig.add_subplot(gs[1, 0])
    b0 = s11["coached"]["blocks"][0]["trials"]
    b1 = s11["coached"]["blocks"][1]["trials"]
    ts = np.arange(1, 61)
    zs = np.array([t["chip_z"] for t in b0] + [t["chip_z"] for t in b1])
    fells = np.array([t["fell"] for t in b0] + [t["fell"] for t in b1])

    ax_c.axvspan(0.5, 30.5, ymin=0.0, ymax=0.5, facecolor=PAL["twin_bg"], alpha=0.85, zorder=0)
    ax_c.axvspan(30.5, 60.5, ymin=0.5, ymax=1.0, facecolor=PAL["twin_bg"], alpha=0.85, zorder=0)
    ax_c.axhline(0.0, color=PAL["muted"], lw=0.75, ls=":", zorder=1)
    ax_c.axvline(30.5, color=PAL["stdp_off"], lw=1.2, ls="--", zorder=2)

    ax_c.plot(ts, zs, color="#AAB5C0", lw=0.8, zorder=2)
    win = 5
    smooth = np.convolve(zs, np.ones(win) / win, mode="same")
    ax_c.plot(ts, smooth, color=PAL["twin"], lw=1.6, zorder=3, label="5-trial mean")
    ax_c.scatter(ts[~fells], zs[~fells], s=14, color=PAL["twin"], edgecolor=PAL["white"], lw=0.3, zorder=4, label="Stood 20 s")
    ax_c.scatter(ts[fells], zs[fells], s=18, color=PAL["v1"], marker="x", lw=1.05, zorder=5, label="Fell (coached)")

    ax_c.text(15.5, 1.56, "Block 1: +20 kg pelvis\n(80% late standing)", ha="center", va="top",
              fontsize=6.3, fontweight="bold", color=PAL["ink"])
    ax_c.text(31.6, 1.56, "Unannounced flip", ha="left", va="top",
              fontsize=6.2, fontweight="bold", color=PAL["stdp_off"])
    ax_c.text(46.0, -1.56, "Block 2: weakened knees\n(60% late standing)", ha="center", va="bottom",
              fontsize=6.3, fontweight="bold", color=PAL["ink"])

    ax_c.set_xlim(0.5, 60.5)
    ax_c.set_ylim(-1.72, 1.72)
    ax_c.set_xlabel("Trial number (representative chip)")
    ax_c.set_ylabel("Chip readout score (z)")
    ax_c.set_title("Single-chip acquisition & unannounced reversal", loc="left")
    clean_axes(ax_c, grid_axis="")
    ax_c.legend(loc="lower left", fontsize=5.8, ncol=1, frameon=True, facecolor=PAL["white"],
                edgecolor="none", framealpha=0.88)
    panel_label(ax_c, "C", x=-0.13, y=1.06)

    # Panel D: Clean side-by-side MuJoCo Asimov 1 frames
    gs_d = gs[1, 1].subgridspec(1, 2, wspace=0.08)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1])
    im1 = Image.open(DATA / "stills/adapt_fall.png")
    im2 = Image.open(DATA / "stills/adapt_stand.png")
    for ax_i, im, ttl, sub, col in [
        (ax_d1, im1, "Trial 2: wrong fix", "Falls (1.6 s) $\\to$ coached", PAL["v1"]),
        (ax_d2, im2, "Trial 5: right fix", "Stands full 20 s", PAL["twin"]),
    ]:
        ax_i.imshow(im)
        ax_i.set_xticks([])
        ax_i.set_yticks([])
        for sp in ax_i.spines.values():
            sp.set_edgecolor("#CBD2D9")
            sp.set_linewidth(0.8)
        ax_i.set_title(ttl, fontsize=7.0, fontweight="bold", color=col, pad=3.5)
        ax_i.set_xlabel(sub, fontsize=6.3, color=PAL["muted"], labelpad=3.5)
    panel_label(ax_d1, "D", x=-0.10, y=1.12)

    save_fig(fig, "fig4_study2_adaptation")


if __name__ == "__main__":
    main()
