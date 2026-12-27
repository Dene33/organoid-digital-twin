"""Supplementary Figure S1: Boundary conditions — Cart-Pole habituation & 50 Hz vestibular relay."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def main() -> None:
    setup_style()
    a4a = load_json("app4a_cartpole.json")
    a4b = load_json("app4b_vestibular.json")["result"]

    fig = plt.figure(figsize=(7.2, 5.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.05, 1.05], width_ratios=[1.08, 1.0],
                  hspace=0.46, wspace=0.34)

    # Panel A: Cart-Pole mean balance duration (n = 4 chips) — frozen outperforms plastic arms
    ax_a = fig.add_subplot(gs[0, 0])
    modes = ["frozen", "adaptive", "adaptive_coach", "random", "null"]
    m_lbls = ["Frozen", "Adaptive", "Wrong-wire", "Random", "No coach"]
    m_cols = [PAL["frozen"], PAL["twin"], PAL["twin_lt"], PAL["random"], PAL["muted"]]
    bm = a4a["part2_cartpole"]["by_mode"]

    xs = np.arange(len(modes))
    means = [bm[m]["mean_s"] for m in modes]
    p90s = [bm[m]["p90_mean_s"] for m in modes]

    ax_a.bar(xs, means, width=0.56, color=m_cols, alpha=0.86, edgecolor="none", label="Mean duration")
    ax_a.scatter(xs, p90s, s=26, marker="D", color=PAL["gold"], edgecolor=PAL["ink"], lw=0.5, zorder=6, label="90th percentile")
    ax_a.axhline(20.85, color=PAL["gold"], lw=0.95, ls="--", zorder=2)
    ax_a.text(4.42, 20.35, "Proficiency bar (20.85 s)", ha="right", va="top",
              fontsize=6.0, color="#8A6100", fontweight="bold")

    for i, m in enumerate(modes):
        ys = bm[m]["per_chip_mean_s"]
        ax_a.scatter(np.full(len(ys), i), ys, s=11, color=PAL["ink"], alpha=0.55, zorder=5)
        ax_a.text(i, 2.2, f"{means[i]:.1f} s", ha="center", va="bottom",
                  fontsize=6.1, fontweight="bold", color=PAL["white"], zorder=6)

    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(m_lbls, fontsize=6.6, rotation=16, ha="right")
    ax_a.set_ylim(0, 29.5)
    ax_a.set_ylabel("Balance duration (s)")
    ax_a.set_title("Cart-Pole: reflex habituation", loc="left")
    clean_axes(ax_a)
    ax_a.legend(loc="upper left", fontsize=6.2, ncol=2)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: 50 Hz closed-loop vestibular relay (40 fresh seeds)
    ax_b = fig.add_subplot(gs[0, 1])
    tb = a4b["table"]
    arms_b = [
        ("ideal_imu", "Ideal\nIMU", PAL["green"]),
        ("zero_action", "Passive\nfall", "#5C646E"),
        ("live_50hz_edit", "Live\n50 Hz", PAL["twin"]),
        ("live_200hz_edit", "Live\n200 Hz", PAL["twin_lt"]),
        ("dead_50hz_edit", "Blocked", PAL["dead"]),
        ("live_50hz_plastic_edit", "Plastic\n50 Hz", PAL["stdp_off"]),
        ("silenced", "Silent", PAL["v1"]),
    ]
    xb = np.arange(len(arms_b))
    surv_b = [tb[k]["mean_s"] for k, _, _ in arms_b]
    se_b = [tb[k]["se_s"] for k, _, _ in arms_b]
    cols_b = [c for _, _, c in arms_b]

    ax_b.bar(xb, surv_b, width=0.60, color=cols_b, alpha=0.86, edgecolor="none",
             yerr=se_b, capsize=2.0, error_kw=dict(lw=0.8, ecolor=PAL["ink"]))
    for i, (k, _, _) in enumerate(arms_b):
        ax_b.text(i, surv_b[i] + se_b[i] + 0.5, f"{surv_b[i]:.1f} s",
                  ha="center", va="bottom", fontsize=5.8, color=PAL["ink"])
    ax_b.text(4.0, 15.8, "All 32-electrode dish arms:\n0 / 40 full 20 s stands",
              ha="center", va="center", fontsize=6.6, fontweight="bold", color=PAL["v1"])

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels([l for _, l, _ in arms_b], fontsize=5.5)
    ax_b.set_ylim(0, 23.5)
    ax_b.set_ylabel("Closed-loop bipedal survival (s)")
    ax_b.set_title("50 Hz vestibular relay (40 seeds)", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.16, y=1.06)

    # Panel C: Held-out linear IMU decoding R^2 (synaptic necessity)
    ax_c = fig.add_subplot(gs[1, 0])
    ch_names = ["Gyro X", "Gyro Y", "Gyro Z", "Gravity X", "Gravity Y"]
    r2_l50 = a4b["setups"]["live_50hz"]["held_out"]["r2"]
    r2_l200 = a4b["setups"]["live_200hz"]["held_out"]["r2"]
    r2_dead = a4b["setups"]["dead_50hz"]["held_out"]["r2"]

    xc = np.arange(5)
    wc = 0.26
    ax_c.bar(xc - wc, r2_l50, width=wc, color=PAL["twin"], edgecolor="none",
             label=f"Live 50 Hz (mean {np.mean(r2_l50):.2f})")
    ax_c.bar(xc, r2_l200, width=wc, color=PAL["twin_lt"], edgecolor="none",
             label=f"Live 200 Hz (mean {np.mean(r2_l200):.2f})")
    ax_c.bar(xc + wc, r2_dead, width=wc, color=PAL["dead"], edgecolor="none",
             label=f"Blocked (mean {np.mean(r2_dead):.3f}, 0.24 Hz)")
    ax_c.axhline(0.0, color=PAL["ink"], lw=0.75)

    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(ch_names, fontsize=6.7)
    ax_c.set_ylim(-0.04, 0.38)
    ax_c.set_ylabel("Held-out open-loop $R^2$")
    ax_c.set_title("Linear decoding & synaptic necessity", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper right", fontsize=6.2)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # Panel D: Stacked twin-free continuous 50 Hz plastic stability across 40 episodes
    gs_d = gs[1, 1].subgridspec(2, 1, hspace=0.22)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1], sharex=ax_d1)

    wt = tb["live_50hz_plastic_edit"]["weight_trace"]
    eps = [0] + [r["ep"] for r in wt]
    ie_tr = [1.0] + [r["ie_ratio"] for r in wt]
    ee_gt10 = [0.0] + [r["ee_gt10"] * 100.0 for r in wt]

    ax_d1.plot(eps, ee_gt10, color=PAL["twin"], lw=1.6, marker="s", ms=3.5)
    ax_d1.text(39, 35.5, "32.6% (0 runaways)", ha="right", va="bottom", fontsize=6.1, fontweight="bold", color=PAL["twin"])
    ax_d1.set_ylim(-2, 44)
    ax_d1.set_yticks([0, 20, 40])
    ax_d1.set_ylabel("E$\\to$E |$\\Delta w$|>10% (%)", fontsize=6.7)
    ax_d1.set_title("Plastic stability under 50 Hz drive", loc="left")
    clean_axes(ax_d1)
    plt.setp(ax_d1.get_xticklabels(), visible=False)
    ax_d1.tick_params(axis="x", length=0)

    ax_d2.plot(eps, ie_tr, color=PAL["real"], lw=1.6, marker="o", ms=3.5)
    ax_d2.axhline(1.0, color=PAL["muted"], lw=0.7, ls=":")
    ax_d2.text(39, 1.124, "1.116 (0.24% capped)", ha="right", va="bottom", fontsize=6.1, color=PAL["real"])
    ax_d2.set_xlim(-2, 42)
    ax_d2.set_xticks([0, 10, 20, 30, 40])
    ax_d2.set_ylim(0.985, 1.155)
    ax_d2.set_yticks([1.00, 1.07, 1.14])
    ax_d2.set_xlabel("Continuous non-reset 50 Hz episode")
    ax_d2.set_ylabel("Mean I$\\to$E ratio", fontsize=6.7)
    clean_axes(ax_d2)
    panel_label(ax_d1, "D", x=-0.18, y=1.14)

    save_fig(fig, "fig_s1_boundary_conditions")


if __name__ == "__main__":
    main()
