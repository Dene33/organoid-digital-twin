"""Figure 5: Cautionary benchmarks — App #4A Robbins Cart-Pole and App #4B 50 Hz vestibular relay."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def main() -> None:
    setup_style()
    a4a = load_json("app4a_cartpole.json")
    a4b = load_json("app4b_vestibular.json")["result"]

    fig = plt.figure(figsize=(7.5, 5.4))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.05, 1.0], width_ratios=[1.10, 1.0],
                  hspace=0.46, wspace=0.35)

    # Panel A: App #4A Robbins Cart-Pole (n=4 chips, frozen beats plastic arms)
    ax_a = fig.add_subplot(gs[0, 0])
    modes = ["frozen", "adaptive", "adaptive_coach", "random", "null"]
    m_lbls = ["Frozen\n(off)", "Robbins\nadaptive", "Wrong-wire\ncoach", "Random\nfb", "Null\n(no train)"]
    m_cols = [PAL["frozen"], PAL["twin"], PAL["twin_lt"], PAL["random"], PAL["muted"]]
    bm = a4a["part2_cartpole"]["by_mode"]

    xs = np.arange(len(modes))
    w = 0.36
    means = [bm[m]["mean_s"] for m in modes]
    p90s = [bm[m]["p90_mean_s"] for m in modes]

    ax_a.bar(xs - w / 2, means, width=w, color=m_cols, alpha=0.88, edgecolor=PAL["ink"], lw=0.65, label="Mean episode (s)")
    ax_a.bar(xs + w / 2, p90s, width=w, color=m_cols, alpha=0.36, edgecolor=PAL["ink"], lw=0.65, hatch="///", label="90th percentile (s)")
    ax_a.axhline(20.85, color=PAL["gold"], lw=1.0, ls="--", zorder=2)
    ax_a.text(4.42, 20.95, "Robbins proficiency (20.85 s)", ha="right", va="bottom", fontsize=5.55,
              color="#8C6200", fontweight="bold",
              bbox=dict(boxstyle="round,pad=0.12", fc=PAL["white"], ec="none", alpha=0.86), zorder=7)

    for i, m in enumerate(modes):
        ys = bm[m]["per_chip_mean_s"]
        ax_a.scatter(np.full(len(ys), i - w / 2), ys, s=11, color=PAL["ink"], alpha=0.65, zorder=5)
        ax_a.text(i - w / 2, 9.6, f"{means[i]:.1f}", ha="center", va="center",
                  fontsize=5.8, fontweight="bold", color=PAL["white"], zorder=6)

    ax_a.text(0.02, 0.96, "0 runaways (6.3 sim-h) | 75–100% proficient\nadaptive > null (+1.13 s, p = 0.0097), YET frozen > all plastic\n(reversed STDP gently habituates C1 reflex: 4.80$\\to$4.04 Hz)",
              transform=ax_a.transAxes, ha="left", va="top", fontsize=5.55, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["panel"], ec="#C5CEDB", lw=0.65))
    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(m_lbls, fontsize=6.2)
    ax_a.set_ylim(0, 33.5)
    ax_a.set_ylabel("Cart-Pole balance duration (s)")
    ax_a.set_title("App #4A: Robbins Cart-Pole (n = 4 chips)", loc="left")
    clean_axes(ax_a)
    ax_a.legend(loc="lower right", fontsize=5.5)
    panel_label(ax_a, "A", x=-0.15, y=1.06)

    # Panel B: App #4B Vestibular relay — closed-loop survival (v1 256-ch vs v2.0 32-ch fs8_v2)
    ax_b = fig.add_subplot(gs[0, 1])
    tb = a4b["table"]
    arms_b = [
        ("ideal_imu", "Ideal\nIMU", "#2E7D32"),
        ("zero_action", "Zero\nact.", "#4A4E57"),
        ("live_50hz_edit", "Live\n50 Hz", PAL["twin"]),
        ("live_200hz_edit", "Live\n200 Hz", PAL["twin_lt"]),
        ("dead_50hz_edit", "Dead\n(CNQX)", PAL["dead"]),
        ("live_50hz_plastic_edit", "Plast.\n50 Hz", PAL["stdp_off"]),
        ("silenced", "Silenced", PAL["v1"]),
    ]
    xb = np.arange(len(arms_b))
    surv_b = [tb[k]["mean_s"] for k, _, _ in arms_b]
    se_b = [tb[k]["se_s"] for k, _, _ in arms_b]
    cols_b = [c for _, _, c in arms_b]

    ax_b.bar(xb, surv_b, width=0.62, color=cols_b, alpha=0.86, edgecolor=PAL["ink"], lw=0.65,
             yerr=se_b, capsize=2.2, error_kw=dict(lw=0.85))
    for i, (k, _, c) in enumerate(arms_b):
        full_str = f"{tb[k]['full']}/40"
        ax_b.text(i, surv_b[i] + se_b[i] + 0.45, f"{surv_b[i]:.1f}s\n({full_str})",
                  ha="center", va="bottom", fontsize=5.5, color=PAL["ink"], linespacing=1.05)

    ax_b.text(0.98, 0.94, "All v2.0 fs8_v2 (32 ch) dish arms: 0/40\n(vs. legacy v1 A1b on 256-ch grid:\nlive 40/40, dead 36/40)",
              transform=ax_b.transAxes, ha="right", va="top", fontsize=5.65, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["v1_bg"], ec=PAL["v1"], lw=0.65, alpha=0.85))

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels([l for _, l, _ in arms_b], fontsize=5.7)
    ax_b.set_ylim(0, 24.8)
    ax_b.set_ylabel("Closed-loop Asimov 1 survival (s)")
    ax_b.set_title("App #4B: 50 Hz vestibular relay (40 seeds)", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.16, y=1.06)

    # Panel C: App #4B Held-out IMU R^2 (overturning v1's dead >= live artifact)
    ax_c = fig.add_subplot(gs[1, 0])
    ch_names = ["gyro_x", "gyro_y", "gyro_z", "grav_x", "grav_y"]
    r2_l50 = a4b["setups"]["live_50hz"]["held_out"]["r2"]
    r2_l200 = a4b["setups"]["live_200hz"]["held_out"]["r2"]
    r2_dead = a4b["setups"]["dead_50hz"]["held_out"]["r2"]

    xc = np.arange(5)
    wc = 0.26
    ax_c.bar(xc - wc, r2_l50, width=wc, color=PAL["twin"], edgecolor=PAL["ink"], lw=0.6,
             label=f"Live 50 Hz (mean R$^2$ = {a4b['synaptic_necessity']['live_50hz_mean_r2']:.3f}, 77.7 Hz)")
    ax_c.bar(xc, r2_l200, width=wc, color=PAL["twin_lt"], edgecolor=PAL["ink"], lw=0.6,
             label=f"Live 200 Hz (mean R$^2$ = {a4b['synaptic_necessity']['live_200hz_mean_r2']:.3f}, 87.2 Hz)")
    ax_c.bar(xc + wc, r2_dead, width=wc, color=PAL["dead"], edgecolor=PAL["ink"], lw=0.6,
             label=f"Dead CNQX+APV (mean R$^2$ = {a4b['synaptic_necessity']['dead_50hz_mean_r2']:.3f}, 0.24 Hz)")
    ax_c.axhline(0.0, color=PAL["ink"], lw=0.75)

    ax_c.text(0.99, 0.56, "Dead (CNQX+APV): deaf\n0.24 Hz, 85.4% zeros\nLive > dead (p < 10$^{-6}$)\nOverturns v1 dead $\\geq$ live",
              transform=ax_c.transAxes, ha="right", va="top", fontsize=5.35, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.18", fc=PAL["white"], ec=PAL["twin"], lw=0.65))
    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(ch_names, fontsize=6.7)
    ax_c.set_ylim(-0.04, 0.40)
    ax_c.set_ylabel("Held-out open-loop IMU R$^2$")
    ax_c.set_title("Open-loop IMU R$^2$ & synaptic necessity", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper right", fontsize=5.6)
    panel_label(ax_c, "C", x=-0.15, y=1.06)

    # Panel D: App #4B extreme-drive plasticity stability across 40 continuous 50 Hz episodes
    ax_d = fig.add_subplot(gs[1, 1])
    wt = tb["live_50hz_plastic_edit"]["weight_trace"]
    eps = [0] + [x["ep"] for x in wt]
    ie_tr = [1.0] + [x["ie_ratio"] for x in wt]
    ee_gt = [0.0] + [x["ee_gt10"] * 100.0 for x in wt]

    l1, = ax_d.plot(eps, ie_tr, color=PAL["real"], lw=2.0, marker="o", ms=4.5, label="I$\\to$E ratio (1.00 $\\to$ 1.116)")
    ax_d.set_xlim(-1, 42)
    ax_d.set_ylim(0.975, 1.155)
    ax_d.set_xlabel("Continuous non-reset 50 Hz episode")
    ax_d.set_ylabel("Mean I$\\to$E weight ratio", color=PAL["real"])
    ax_d.tick_params(axis="y", labelcolor=PAL["real"])

    ax_d2 = ax_d.twinx()
    l2, = ax_d2.plot(eps, ee_gt, color=PAL["twin"], lw=1.8, ls="--", marker="s", ms=4.0, label="E$\\to$E |$\\Delta w$| > 10% (32.6%)")
    ax_d2.set_ylim(-3, 44)
    ax_d2.set_ylabel("Remodeled E$\\to$E synapses (%)", color=PAL["twin"])
    ax_d2.tick_params(axis="y", labelcolor=PAL["twin"])
    ax_d2.spines["top"].set_visible(False)

    ax_d.spines["top"].set_visible(False)
    ax_d.grid(True, axis="y", linestyle="-", alpha=0.65)
    ax_d.legend([l1, l2], [l.get_label() for l in (l1, l2)], loc="upper left", fontsize=5.7)
    ax_d.text(0.98, 0.04, "0/40 runaways (all-32 50 Hz)\nActive braking: 74.5 $\\to$ 44.2 Hz\n(ee=0.943, ie_cap=0.24%)",
              transform=ax_d.transAxes, ha="right", va="bottom", fontsize=5.65, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["twin_bg"], ec=PAL["twin"], lw=0.65))
    ax_d.set_title("50 Hz plastic stability: 0 runaways", loc="left")
    panel_label(ax_d, "D", x=-0.16, y=1.06)

    save_fig(fig, "fig5_cautionary_benchmarks")


if __name__ == "__main__":
    main()
