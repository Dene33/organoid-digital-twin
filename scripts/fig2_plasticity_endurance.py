"""Figure 2: Breaking the v1 plasticity bottlenecks — 60-minute 0.25 Hz endurance and le Feber T1."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def main() -> None:
    setup_style()
    drift = {r["stdp_scale"]: r for r in load_json("drift.json")}
    takeover = load_json("takeover_results.json")
    t1 = load_json("tier1_b2.json")
    tr60 = load_json("tier1_traces_60m.json")
    a4a = load_json("app4a_cartpole.json")

    fig = plt.figure(figsize=(7.5, 6.0))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.08], hspace=0.42, wspace=0.34)

    # Panel A: v1 STDP runaway (2 min) vs v2.0 calm rate ratio
    ax_a = fig.add_subplot(gs[0, 0])
    t_s = np.arange(1, 13) * 10.0
    v1_on = np.array(drift[1.0]["hz_per_electrode_10s"], float)
    v1_off = np.array(drift[0.0]["hz_per_electrode_10s"], float)
    run_x = float(v1_on[-6:].mean() / v1_off[-6:].mean())
    ax_a.plot(t_s, v1_on, color=PAL["v1"], lw=2.0, marker="o", ms=3.5, label=f"v1 STDP on ({run_x:.1f}$\\times$ off in 2 min)")
    ax_a.plot(t_s, v1_off, color=PAL["muted"], lw=1.4, ls="--", marker="s", ms=3.0, label="v1 plasticity off (~6.4 Hz)")
    ax_a.fill_between(t_s, v1_off, v1_on, color=PAL["v1_bg"], alpha=0.50)
    v2_dec_rev = a4a["part1_drift"]["dec_end_hz_rev"]
    ax_a.axhline(v2_dec_rev, color=PAL["twin"], lw=1.8, ls="-",
                 label=f"v2.0 rev_mir_05 (10-min: {a4a['part1_drift']['rate_vs_off_mean']:.2f}$\\times$ off)")
    ax_a.annotate(f"Peak {v1_on.max():.1f} Hz\n(runaway)", xy=(90, v1_on[8]), xytext=(52, 52),
                  fontsize=6.5, fontweight="bold", color=PAL["v1"],
                  arrowprops=dict(arrowstyle="->", color=PAL["v1"], lw=0.85))
    ax_a.set_xlim(5, 125)
    ax_a.set_ylim(0, 62)
    ax_a.set_xlabel("Time under Cart-Pole stimulation (s)")
    ax_a.set_ylabel("Firing rate (Hz / electrode)")
    ax_a.set_title("Legacy v1 rate runaway vs. v2.0", loc="left")
    clean_axes(ax_a)
    ax_a.legend(loc="center right", bbox_to_anchor=(0.99, 0.34), fontsize=6.0)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: v1 pathway takeover vs v2.0 end-of-hour 16/16 separated wires
    ax_b = fig.add_subplot(gs[0, 1])
    r1 = t1["rev_mir_05"]
    orgs = r1["hour_rel"]["organoids"]
    own_v2, cross_v2 = [], []
    for od in orgs.values():
        own_v2.extend(od["own_end"])
        cross_v2.extend(od["cross_end"])
    g1_on = np.array(drift[1.0]["gain_60s"][-1], float)
    v1_own = [g1_on[0, 0], g1_on[1, 1]]
    v1_cross = [abs(g1_on[0, 1]), abs(g1_on[1, 0])]

    x_pos = np.array([0.0, 1.0, 2.5, 3.5])
    vals_mean = [np.mean(v1_own), np.mean(v1_cross), np.mean(own_v2), np.mean(cross_v2)]
    cols_b = [PAL["v1"], "#E74C3C", PAL["twin"], PAL["twin_lt"]]
    hatches = ["", "//", "", "//"]
    bars = ax_b.bar(x_pos, vals_mean, width=0.68, color=cols_b, alpha=0.82, edgecolor=PAL["ink"], linewidth=0.7)
    for bar, h in zip(bars, hatches):
        bar.set_hatch(h)

    rng = np.random.default_rng(11)
    ax_b.scatter(np.full(len(v1_own), 0.0) + [-0.08, 0.08], v1_own, color=PAL["ink"], s=20, zorder=5)
    ax_b.scatter(np.full(len(v1_cross), 1.0) + [-0.08, 0.08], v1_cross, color=PAL["ink"], s=20, zorder=5)
    ax_b.scatter(2.5 + rng.uniform(-0.16, 0.16, len(own_v2)), own_v2, color=PAL["ink"], s=14, alpha=0.75, zorder=5)
    ax_b.scatter(3.5 + rng.uniform(-0.16, 0.16, len(cross_v2)), cross_v2, color=PAL["ink"], s=14, alpha=0.75, zorder=5)

    ax_b.annotate(f"Cross = {max(v1_cross):.1f}\n(takeover!)", xy=(1.10, max(v1_cross)), xytext=(1.62, 23.0),
                  fontsize=6.4, fontweight="bold", color=PAL["v1"],
                  arrowprops=dict(arrowstyle="->", color=PAL["v1"], lw=0.85))
    ax_b.text(3.0, 6.2, f"16/16 live wires\nown: {min(own_v2):.2f}–{max(own_v2):.2f}\ncross $\\leq$ {max(cross_v2):.2f}\n(0 takeovers)",
              ha="center", va="bottom", fontsize=6.1, color=PAL["twin"], fontweight="bold",
              bbox=dict(boxstyle="round,pad=0.24", fc=PAL["twin_bg"], ec=PAL["twin"], lw=0.7))

    tk_scores = [takeover["reading"]["per_culture"][str(i)]["score"] for i in range(3)]
    ax_b.text(2.95, 16.5, f"v1 outward E$\\to$E tilt:\n+{min(tk_scores):.1f} to +{max(tk_scores):.1f}\n(~500$\\times$ control)",
              ha="center", va="center", fontsize=5.8, color=PAL["muted"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["panel"], ec="#D3DAE3", lw=0.6))

    ax_b.set_xticks(x_pos)
    ax_b.set_xticklabels(["v1 Own\n(2 min)", "v1 Cross\n(2 min)", "v2.0 Own\n(60 min)", "v2.0 Cross\n(60 min)"], fontsize=6.6)
    ax_b.set_ylim(0, 28.5)
    ax_b.set_ylabel("Evoked wire gain (spikes / pulse)")
    ax_b.set_title("Pathway takeover (v1) vs. 1-h v2.0", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.16, y=1.06)

    # Panel C: 60-minute 0.25 Hz endurance — 48/48 calm 10-min blocks across 8 organoids
    ax_c = fig.add_subplot(gs[1, 0])
    blks = np.arange(1, 7) * 10.0
    ax_c.axhspan(2.0 / 3.0, 1.5, facecolor=PAL["twin_bg"], alpha=0.55, zorder=0, label="Calm band [0.67, 1.50]$\\times$ off")
    ax_c.axhline(1.0, color=PAL["muted"], lw=0.9, ls="--", zorder=1)
    ax_c.axhline(2.0 / 3.0, color=PAL["twin"], lw=0.7, ls=":", alpha=0.8)
    ax_c.axhline(1.5, color=PAL["twin"], lw=0.7, ls=":", alpha=0.8)

    plotted_pass = plotted_tamed = False
    for oid, od in orgs.items():
        rb = od["rel_blocks"]
        if od["pass_core"]:
            lbl = "Full pass (6/8 organoids)" if not plotted_pass else None
            ax_c.plot(blks, rb, color=PAL["twin"], lw=1.45, marker="o", ms=3.4, alpha=0.85, label=lbl, zorder=4)
            plotted_pass = True
        else:
            lbl = "Hot wire tamed to 3.7–4.1 spk (2/8)" if not plotted_tamed else None
            ax_c.plot(blks, rb, color=PAL["stdp_off"], lw=1.35, ls="--", marker="^", ms=3.4, alpha=0.9, label=lbl, zorder=4)
            plotted_tamed = True

    ax_c.text(0.98, 0.94, "0/8 runaways\n48/48 calm blocks [0.83, 1.03]$\\times$ off\n6/8 full pass (core & moved $\\leq$ 1)",
              transform=ax_c.transAxes, ha="right", va="top", fontsize=6.1, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.24", fc=PAL["white"], ec=PAL["twin"], lw=0.75))
    ax_c.set_xlim(6, 64)
    ax_c.set_xticks(blks)
    ax_c.set_ylim(0.55, 1.62)
    ax_c.set_xlabel("Stimulation time at 0.25 Hz doublets (min)")
    ax_c.set_ylabel("Firing rate relative to plasticity-off")
    ax_c.set_title("60-min endurance (V-tier1-b2, n = 8)", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="lower left", fontsize=6.0)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # Panel D: Weight remodeling (ee_gt10) & I->E brake plateau across 80-min protocol
    ax_d = fig.add_subplot(gs[1, 1])
    mins_task = np.arange(1, 61)
    ee_long_0 = np.array(r1["weights_long"]["ee_gt10_traces"]["0"]) * 100.0
    ee_long_1 = np.array(r1["weights_long"]["ee_gt10_traces"]["1"]) * 100.0
    ee_un_0 = np.array(r1["weights_unstim"]["ee_gt10_traces"]["0"]) * 100.0
    ee_un_1 = np.array(r1["weights_unstim"]["ee_gt10_traces"]["1"]) * 100.0
    ee_long_m = 0.5 * (ee_long_0 + ee_long_1)
    ee_un_m = 0.5 * (ee_un_0 + ee_un_1)

    l1, = ax_d.plot(mins_task, ee_long_m, color=PAL["twin"], lw=2.0, label="E$\\to$E |$\\Delta w$| > 10% (stim: 6.17%)")
    ax_d.fill_between(mins_task, np.minimum(ee_long_0, ee_long_1), np.maximum(ee_long_0, ee_long_1),
                      color=PAL["twin"], alpha=0.18)
    l2, = ax_d.plot(mins_task, ee_un_m, color=PAL["muted"], lw=1.4, ls="--", label="E$\\to$E |$\\Delta w$| > 10% (unstim: 1.07%)")
    ax_d.set_xlim(0, 80)
    ax_d.set_ylim(0, 8.6)
    ax_d.axvspan(60, 80, facecolor="#F0F2F6", alpha=0.8, zorder=0)
    ax_d.text(70, 8.1, "20 min\nrest", ha="center", va="top", fontsize=6.1, color=PAL["muted"])
    ax_d.set_xlabel("Protocol minute (0–60 stim, 60–80 rest)")
    ax_d.set_ylabel("Remodeled E$\\to$E synapses (%)", color=PAL["twin"])
    ax_d.tick_params(axis="y", labelcolor=PAL["twin"])

    ax_d2 = ax_d.twinx()
    ie_0 = np.array(tr60["long"]["0"]["task_ie"] + tr60["long"]["0"]["post_ie"])
    ie_1 = np.array(tr60["long"]["1"]["task_ie"] + tr60["long"]["1"]["post_ie"])
    ie_m = 0.5 * (ie_0 + ie_1)
    mins_80 = np.arange(1, 81)
    l3, = ax_d2.plot(mins_80, ie_m, color=PAL["real"], lw=1.8, label="I$\\to$E ratio (1.030 $\\to$ 1.018, 0% cap)")
    ax_d2.set_ylim(0.985, 1.058)
    ax_d2.set_ylabel("Mean I$\\to$E weight ratio", color=PAL["real"])
    ax_d2.tick_params(axis="y", labelcolor=PAL["real"])
    ax_d2.spines["top"].set_visible(False)

    ax_d.spines["top"].set_visible(False)
    ax_d.grid(True, axis="y", linestyle="-", alpha=0.7)

    ax_d.legend([l1, l2, l3], [l.get_label() for l in (l1, l2, l3)], loc="upper left", fontsize=5.8)
    ax_d.text(0.98, 0.04, "5/5 weights_ok | ee=0.993 | |$\\Delta$ie|=0.0057\nle Feber T1 (20-min persist): 4/4 PASS",
              transform=ax_d.transAxes, ha="right", va="bottom", fontsize=5.8, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.22", fc=PAL["white"], ec="#C5CEDB", lw=0.7))
    ax_d.set_title("Remodeling & homeostatic plateau", loc="left")
    panel_label(ax_d, "D", x=-0.16, y=1.06)

    save_fig(fig, "fig2_plasticity_endurance")


if __name__ == "__main__":
    main()
