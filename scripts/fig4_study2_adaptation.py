"""Figure 4: Secondary Confirmatory Study 2 (V-app1-confirm, n = 12 fresh chips, s6-17)."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D
from matplotlib.gridspec import GridSpec
from PIL import Image
from scipy import stats

from common_style import DATA, PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def ci95(xs: np.ndarray) -> float:
    x = np.asarray(xs, float)
    return float(stats.t.ppf(0.975, df=len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)))


def main() -> None:
    setup_style()
    d = load_json("app1_confirm.json")["result"]
    bm = d["by_mode"]
    cb = load_json("classical_baseline.json")
    s11 = load_json("seed11_traj.json")

    modes = ["coached", "frozen", "random", "none"]
    m_labels = ["Coached\n(rev_mir_05)", "Frozen\n(plast. off)", "Random\n(yoked)", "None\n(no coach)"]
    m_cols = [PAL["twin"], PAL["frozen"], PAL["random"], PAL["none"]]

    fig = plt.figure(figsize=(7.5, 6.5))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.08, 1.0], width_ratios=[1.14, 1.0],
                  hspace=0.45, wspace=0.32)

    # Panel A: Online live Asimov 1 full-20 s standing survival (n=12 fresh chips)
    ax_a = fig.add_subplot(gs[0, 0])
    xs = np.arange(5)
    vals = [bm[m]["full_late"] * 100.0 for m in modes] + [d["uncorrected"]["full_late"] * 100.0]
    cols_a = m_cols + ["#3B3F46"]
    ax_a.bar(xs, vals, width=0.58, color=cols_a, alpha=0.84, edgecolor=PAL["ink"], lw=0.7, zorder=2)

    rng = np.random.default_rng(42)
    for i, m in enumerate(modes):
        ys = np.array(bm[m]["per_chip_full"]) * 100.0
        ax_a.scatter(i + rng.uniform(-0.14, 0.14, len(ys)), ys, s=13, color=PAL["ink"], alpha=0.55, zorder=4)
        ax_a.errorbar([i], [vals[i]], yerr=[ci95(ys)], fmt="none", ecolor=PAL["ink"], capsize=2.8, elinewidth=1.1, zorder=5)
        # Put crisp white bold value inside lower bar (zero collision with dots!)
        ax_a.text(i, 12.0, f"{vals[i]:.1f}%", ha="center", va="center",
                  fontsize=6.6, fontweight="bold", color=PAL["white"], zorder=6)
    ax_a.text(4, vals[4] + 2.2, f"{vals[4]:.1f}%", ha="center", va="bottom", fontsize=6.5, fontweight="bold", color=cols_a[4])

    # Classical toggle & oracle ceiling reference lines cleanly at top
    ax_a.axhline(cb["toggle_on_1_fall_late"] * 100.0, color=PAL["muted"], lw=0.95, ls="--", zorder=1)
    ax_a.text(4.42, cb["toggle_on_1_fall_late"] * 100.0 + 2.2,
              f"Classical 1-fall toggle ({cb['toggle_on_1_fall_late']*100:.1f}%) / oracle ({cb['oracle_ceiling_late']*100:.1f}%)",
              ha="right", va="bottom", fontsize=5.75, color=PAL["muted"], style="italic")

    ax_a.text(0.02, 0.80, "Coached (B0 68.3%, B1 rev. 52.2%):\nvs frozen p=0.015 | random p=0.00036 | none p=0.00049",
              transform=ax_a.transAxes, ha="left", va="top", fontsize=5.7, color=PAL["twin"], fontweight="bold",
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["white"], ec=PAL["twin"], lw=0.65))

    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(m_labels + ["Uncorr.\nteacher"], fontsize=6.2)
    ax_a.set_ylim(0, 114)
    ax_a.set_ylabel("Full-20 s standing survival (%)")
    ax_a.set_title("Study 2 (n = 12 chips s6–17): 1A PASS", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.14, y=1.06)

    # Panel B: 60 s frozen washout retention (ret_full & continuous ret_z_shift)
    ax_b = fig.add_subplot(gs[0, 1])
    x_m = np.arange(4)
    w = 0.36
    ret_f = [bm[m]["ret_full"] * 100.0 for m in modes]
    ret_f_ci = [ci95(np.array(bm[m]["per_chip_ret_full"]) * 100.0) for m in modes]
    ret_z = [bm[m]["ret_z_shift"] for m in modes]
    ret_z_ci = [ci95(np.array(bm[m]["per_chip_ret_z"])) for m in modes]

    ax_b.bar(x_m - w / 2, ret_f, width=w, color=m_cols, alpha=0.85, edgecolor=PAL["ink"], lw=0.65,
             yerr=ret_f_ci, capsize=2.2, error_kw=dict(lw=0.85))
    ax_b.axhline(50.0, color=PAL["muted"], lw=0.8, ls="--")
    for i, v in enumerate(ret_f):
        ax_b.text(i - w / 2, v + ret_f_ci[i] + 1.4, f"{v:.1f}%", ha="center", va="bottom",
                  fontsize=5.9, fontweight="bold", color=m_cols[i])
    ax_b.set_ylim(0, 92)
    ax_b.set_ylabel("60 s frozen washout standing (%)")
    ax_b.set_xticks(x_m)
    ax_b.set_xticklabels(m_labels, fontsize=6.3)

    ax_b2 = ax_b.twinx()
    ax_b2.errorbar(x_m + w / 2, ret_z, yerr=ret_z_ci, fmt="D", color=PAL["ink"], markerfacecolor=PAL["gold"],
                   markersize=5.0, capsize=2.4, elinewidth=1.0, zorder=6)
    ax_b2.axhline(0.0, color=PAL["gold"], lw=0.75, ls=":", alpha=0.85)
    rz_c = np.array(bm["coached"]["per_chip_ret_z"])
    ax_b2.scatter(np.full(len(rz_c), 0 + w / 2) + rng.uniform(-0.07, 0.07, len(rz_c)), rz_c,
                  s=10, color=PAL["twin"], alpha=0.68, zorder=5)
    ax_b2.set_ylim(-0.18, 0.39)
    ax_b2.set_ylabel("60 s frozen synaptic shift (ret_z)", color="#8C6200")
    ax_b2.tick_params(axis="y", labelcolor="#8C6200")
    ax_b2.spines["top"].set_visible(False)

    ax_b.spines["top"].set_visible(False)
    ax_b.grid(True, axis="y", linestyle="-", alpha=0.65)
    ax_b.text(0.98, 0.97, "60 s washout beats all 3 ctrls:\nret_full p = 0.0040–0.0295\nret_z = +0.145 (12/12+, p $\\leq$ 0.0018)",
              transform=ax_b.transAxes, ha="right", va="top", fontsize=5.65, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["white"], ec=PAL["gold"], lw=0.7))
    h_bar = patches.Patch(facecolor="#5B6B7A", edgecolor=PAL["ink"], lw=0.6, label="Bars: standing %")
    h_dia = Line2D([0], [0], marker="D", color="none", markerfacecolor=PAL["gold"], markeredgecolor=PAL["ink"], ms=4.5, label="Diamonds: ret_z")
    ax_b.legend(handles=[h_bar, h_dia], loc="lower right", fontsize=5.4)
    ax_b.set_title("60 s frozen washout (plasticity OFF)", loc="left")
    panel_label(ax_b, "B", x=-0.16, y=1.06)

    # Panel C: Seed 11 Block 0 (payload_20kg) -> unannounced flip -> Block 1 (knees_0.45) trajectory
    ax_c = fig.add_subplot(gs[1, 0])
    b0_t = s11["coached"]["blocks"][0]["trials"]
    b1_t = s11["coached"]["blocks"][1]["trials"]
    all_tr = b0_t + b1_t
    ts = np.arange(1, len(all_tr) + 1)
    zs = np.array([tr["chip_z"] for tr in all_tr], float)
    fells = np.array([tr["fell"] for tr in all_tr], bool)

    ax_c.fill_between([0.5, 30.5], -1.85, 0.0, facecolor=PAL["twin_bg"], alpha=0.55, zorder=0)
    ax_c.fill_between([30.5, 60.5], 0.0, 1.85, facecolor=PAL["twin_bg"], alpha=0.55, zorder=0)
    ax_c.axhline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_c.axvline(30.5, color=PAL["stdp_off"], lw=1.4, ls="--", zorder=2)

    ax_c.plot(ts, zs, color=PAL["twin"], lw=1.05, alpha=0.85, zorder=3)
    ax_c.scatter(ts[~fells], zs[~fells], s=20, color=PAL["twin"], edgecolor=PAL["white"], lw=0.4, zorder=4, label="Stood 20 s (no coach)")
    ax_c.scatter(ts[fells], zs[fells], s=26, color=PAL["v1"], marker="x", linewidths=1.25, zorder=5, label="Fell $\\to$ 15 pairs")

    roll = np.convolve(zs, np.ones(5) / 5.0, mode="same")
    ax_c.plot(ts, roll, color=PAL["ink"], lw=1.2, alpha=0.65, ls="-", zorder=3, label="5-trial mean")

    ax_c.text(15.0, 1.72, "Block 0: 20 kg load (z < 0)\nlate standing: 80%", ha="center", va="top",
              fontsize=5.9, fontweight="bold", color=PAL["ink"])
    ax_c.text(46.0, -1.72, "Block 1: weak knees (z > 0)\nlate standing: 60%", ha="center", va="bottom",
              fontsize=5.9, fontweight="bold", color=PAL["ink"])
    ax_c.text(31.8, 1.72, "Unannounced flip", ha="left", va="top", fontsize=5.8, fontweight="bold", color=PAL["stdp_off"])

    ax_c.set_xlim(0.5, 60.5)
    ax_c.set_ylim(-1.85, 1.85)
    ax_c.set_xlabel("Trial number (seed 11 coached chip)")
    ax_c.set_ylabel("Chip readout score (chip_z)")
    ax_c.set_title("Single-chip acquisition & unannounced reversal", loc="left")
    clean_axes(ax_c, grid_axis="")
    ax_c.legend(loc="lower left", fontsize=5.5, handletextpad=0.4, borderpad=0.3)
    panel_label(ax_c, "C", x=-0.14, y=1.06)

    # Panel D: Crisp light-background MuJoCo adaptation stills (seed 11, 20 kg load)
    gs_d = gs[1, 1].subgridspec(1, 2, wspace=0.07)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1])
    im_f = Image.open(DATA / "stills/adapt_fall.png")
    im_s = Image.open(DATA / "stills/adapt_stand.png")
    for ax_i, im, ttl, sub, col in [
        (ax_d1, im_f, "Trial 2: wrong fix", "Falls at 1.6 s $\\to$ coached", PAL["v1"]),
        (ax_d2, im_s, "Trial 5: right fix", "Stands full 20 s (+20 kg)", PAL["twin"]),
    ]:
        ax_i.imshow(im)
        ax_i.set_xticks([])
        ax_i.set_yticks([])
        for sp in ax_i.spines.values():
            sp.set_edgecolor(col)
            sp.set_linewidth(1.3)
        ax_i.set_title(ttl, fontsize=7.0, fontweight="bold", color=col, pad=3)
        ax_i.set_xlabel(sub, fontsize=6.2, color=PAL["ink"], labelpad=3)
    panel_label(ax_d1, "D", x=-0.08, y=1.12)

    save_fig(fig, "fig4_study2_adaptation")


if __name__ == "__main__":
    main()
