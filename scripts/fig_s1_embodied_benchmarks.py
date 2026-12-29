"""Supplementary Figure S1: Historical embodied robotics benchmarks archived from the
prior v3 evaluation (Asimov 1 oddball push replay, Asimov 1 fall-contingent adaptation,
Cart-Pole reflex habituation, and 50 Hz 32-electrode vestibular relay).
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def main() -> None:
    setup_style()
    a2 = load_json("app2_confirm.json")["result"]
    a1 = load_json("app1_confirm.json")["result"]
    cb = load_json("classical_baseline.json")
    a4a = load_json("app4a_cartpole.json")
    a4b = load_json("app4b_vestibular.json")["result"]

    fig = plt.figure(figsize=(7.2, 5.5))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.05, 1.05], width_ratios=[1.06, 1.0],
                  hspace=0.48, wspace=0.35)

    rng = np.random.default_rng(17)

    # Panel A: Historical Asimov 1 oddball AUC & offline push survival (n = 12 chips, seeds 6-17)
    ax_a = fig.add_subplot(gs[0, 0])
    arms2 = ["live_plastic", "stdp_off", "frozen", "dead"]
    lbl2 = ["Plastic", "No STDP", "Frozen", "Blocked"]
    col2 = [PAL["twin"], PAL["stdp_off"], PAL["frozen"], PAL["dead"]]
    ba2 = a2["by_arm"]
    xa = np.arange(4)
    survs = [ba2[a]["reflex_mean_s"] for a in arms2]
    cis = [ci95(ba2[a]["per_chip_reflex_s"]) for a in arms2]

    ax_a.bar(xa, survs, width=0.56, color=col2, alpha=0.86, yerr=cis, capsize=2.2,
             error_kw=dict(lw=0.85, ecolor=PAL["ink"]), zorder=3)
    for i, a in enumerate(arms2):
        ys = ba2[a]["per_chip_reflex_s"]
        ax_a.scatter(np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                     s=9, color=PAL["ink"], alpha=0.42, linewidths=0, zorder=4)
        ax_a.text(i, 0.85, f"AUC\n{ba2[a]['on_auc_a7']:.2f}", ha="center", va="bottom",
                  fontsize=5.4, fontweight="bold", color=PAL["white"], zorder=5)

    floor_s = a2["reflex_baselines"]["stance_only"]["mean_s"]
    ax_a.axhline(floor_s, color=PAL["muted"], lw=0.8, ls="--", zorder=2)
    ax_a.annotate(f"No-reflex ({floor_s:.1f} s)", xy=(3.32, floor_s), xytext=(2.68, 7.6),
                  ha="center", va="bottom", fontsize=5.4, color=PAL["muted"],
                  arrowprops=dict(arrowstyle="->", color=PAL["muted"], lw=0.65))
    sig_bracket(ax_a, 0, 1, 8.7, 0.25, "**", fontsize=6.4)
    sig_bracket(ax_a, 0, 3, 9.6, 0.25, "***", fontsize=6.4)

    ax_a.set_xticks(xa)
    ax_a.set_xticklabels(lbl2, fontsize=6.5)
    ax_a.set_ylim(0, 11.2)
    ax_a.set_ylabel("Offline-replay survival (s)")
    ax_a.set_title("Asimov 1 oddball push replay (n = 12)", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: Historical Asimov 1 fall-contingent standing adaptation (n = 12 chips, seeds 6-17)
    ax_b = fig.add_subplot(gs[0, 1])
    modes1 = ["coached", "frozen", "random", "none"]
    lbl1 = ["Coached", "Frozen", "Random", "No coach"]
    col1 = [PAL["twin"], PAL["frozen"], PAL["random"], PAL["none"]]
    bm1 = a1["by_mode"]
    xb = np.arange(4)
    w_b = 0.34
    on_s = [bm1[m]["full_late"] * 100.0 for m in modes1]
    rt_s = [bm1[m]["ret_full"] * 100.0 for m in modes1]
    on_ci = [ci95(np.asarray(bm1[m]["per_chip_full"]) * 100.0) for m in modes1]
    rt_ci = [ci95(np.asarray(bm1[m]["per_chip_ret_full"]) * 100.0) for m in modes1]

    ax_b.axhline(cb["direct_replay_1_fall_late"] * 100.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    ax_b.text(3.42, 94.5, "1-fall toggle (93.1%)", ha="right", va="bottom", fontsize=5.3, style="italic", color=PAL["muted"])
    ax_b.bar(xb - w_b / 2, on_s, width=w_b, color=col1, alpha=0.88, yerr=on_ci, capsize=1.8,
             error_kw=dict(lw=0.75, ecolor=PAL["ink"]), label="Online pooled")
    ax_b.bar(xb + w_b / 2, rt_s, width=w_b, color=col1, alpha=0.42, edgecolor=col1, lw=0.8,
             yerr=rt_ci, capsize=1.8, error_kw=dict(lw=0.75, ecolor=PAL["ink"]), label="After 60 s rest")

    sig_bracket(ax_b, -0.17, 0.83, 76.0, 2.2, "*", fontsize=6.4)
    ax_b.text(-0.17, 4.0, "B1\n68%\nB2\n52%", ha="center", va="bottom", fontsize=4.6,
              fontweight="bold", color=PAL["white"], linespacing=1.08)

    ax_b.set_xticks(xb)
    ax_b.set_xticklabels(lbl1, fontsize=6.3)
    ax_b.set_ylim(0, 104)
    ax_b.set_ylabel("Full-20 s standing (%)")
    ax_b.set_title("Asimov 1 fall adaptation (n = 12)", loc="left")
    clean_axes(ax_b)
    ax_b.legend(loc="upper right", bbox_to_anchor=(1.0, 0.87), fontsize=5.5)
    panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Cart-Pole reflex habituation (n = 4 chips)
    ax_c = fig.add_subplot(gs[1, 0])
    modes_cp = ["frozen", "adaptive", "adaptive_coach", "random", "null"]
    lbl_cp = ["Frozen", "Adaptive", "Wrong-wire", "Random", "No coach"]
    col_cp = [PAL["frozen"], PAL["twin"], PAL["twin_lt"], PAL["random"], PAL["muted"]]
    bm_cp = a4a["part2_cartpole"]["by_mode"]
    xc = np.arange(len(modes_cp))
    means_cp = [bm_cp[m]["mean_s"] for m in modes_cp]
    p90_cp = [bm_cp[m]["p90_mean_s"] for m in modes_cp]

    ax_c.bar(xc, means_cp, width=0.56, color=col_cp, alpha=0.86, label="Mean duration")
    ax_c.scatter(xc, p90_cp, s=24, marker="D", color=PAL["gold"], edgecolor=PAL["ink"], lw=0.45, zorder=6, label="90th pct.")
    ax_c.axhline(20.85, color=PAL["gold"], lw=0.9, ls="--", zorder=2)
    ax_c.text(4.42, 20.1, "Proficiency (20.85 s)", ha="right", va="top", fontsize=5.4, color="#8A6100", fontweight="bold")
    for i, m in enumerate(modes_cp):
        ys = bm_cp[m]["per_chip_mean_s"]
        ax_c.scatter(np.full(len(ys), i), ys, s=10, color=PAL["ink"], alpha=0.55, zorder=5)
        ax_c.text(i, 1.8, f"{means_cp[i]:.1f} s", ha="center", va="bottom", fontsize=5.6, fontweight="bold", color=PAL["white"])

    ax_c.set_xticks(xc)
    ax_c.set_xticklabels(lbl_cp, fontsize=6.0, rotation=14, ha="right")
    ax_c.set_ylim(0, 29.0)
    ax_c.set_ylabel("Balance duration (s)")
    ax_c.set_title("Cart-Pole reflex habituation (n = 4)", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper left", fontsize=5.6, ncol=2)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # Panel D: 50 Hz closed-loop vestibular relay (40 fresh seeds)
    ax_d = fig.add_subplot(gs[1, 1])
    tb = a4b["table"]
    arms_v = [
        ("ideal_imu", "Ideal\nIMU", PAL["green"]),
        ("zero_action", "Passive\nfall", "#5C646E"),
        ("live_50hz_edit", "Live\n50 Hz", PAL["twin"]),
        ("live_200hz_edit", "Live\n200 Hz", PAL["twin_lt"]),
        ("dead_50hz_edit", "Blocked", PAL["dead"]),
        ("live_50hz_plastic_edit", "Plastic\n50 Hz", PAL["stdp_off"]),
        ("silenced", "Silent", PAL["v1"]),
    ]
    xd = np.arange(len(arms_v))
    surv_v = [tb[k]["mean_s"] for k, _, _ in arms_v]
    se_v = [tb[k]["se_s"] for k, _, _ in arms_v]
    col_v = [c for _, _, c in arms_v]

    ax_d.bar(xd, surv_v, width=0.60, color=col_v, alpha=0.86, yerr=se_v, capsize=1.8,
             error_kw=dict(lw=0.75, ecolor=PAL["ink"]))
    for i, (k, _, _) in enumerate(arms_v):
        ax_d.text(i, surv_v[i] + se_v[i] + 0.45, f"{surv_v[i]:.1f}", ha="center", va="bottom", fontsize=5.5, color=PAL["ink"])
    ax_d.text(4.1, 15.2, "All 32-electrode dish arms:\n0/40 full stands; live $R^2$=0.15\nvs. blocked $R^2$=−0.004 (0.24 Hz)",
              ha="center", va="center", fontsize=5.6, fontweight="bold", color=PAL["v1"])

    ax_d.set_xticks(xd)
    ax_d.set_xticklabels([l for _, l, _ in arms_v], fontsize=5.4)
    ax_d.set_ylim(0, 23.0)
    ax_d.set_ylabel("Bipedal survival (s)")
    ax_d.set_title("50 Hz vestibular relay (40 seeds)", loc="left")
    clean_axes(ax_d)
    panel_label(ax_d, "D", x=-0.18, y=1.06)

    save_fig(fig, "fig_s1_embodied_benchmarks")


if __name__ == "__main__":
    main()
