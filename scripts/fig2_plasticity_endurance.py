"""Figure 2: Minimalist view of plasticity instability in legacy models vs. 60-minute endurance."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def main() -> None:
    setup_style()
    drift_add = load_json("drift.json")
    drift_mul = load_json("drift_multiplicative.json")
    drift_tw = load_json("app4a_drift_10m.json")
    t1 = load_json("tier1_b2.json")
    traces = load_json("tier1_traces_60m.json")

    fig = plt.figure(figsize=(7.2, 5.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.0, 1.08], hspace=0.44, wspace=0.34)

    # Panel A: Legacy 2-minute STDP firing-rate explosion vs. measured 10-minute twin drift
    ax_a = fig.add_subplot(gs[0, 0])
    d_add = {e["stdp_scale"]: e for e in drift_add}
    d_mul = {e["stdp_scale"]: e for e in drift_mul}
    t_leg_min = np.arange(1, len(d_add[1.0]["hz_per_electrode_10s"]) + 1) / 6.0

    add_y = d_add[1.0]["hz_per_electrode_10s"]
    mul_y = d_mul[1.0]["hz_per_electrode_10s"][: len(t_leg_min)]
    off_y = d_add[0.0]["hz_per_electrode_10s"]
    ax_a.plot(t_leg_min, add_y, color=PAL["v1"], lw=1.6, marker="o", ms=2.2,
              label="Legacy additive (2 min)")
    ax_a.plot(t_leg_min, mul_y, color=PAL["stdp_off"], lw=1.35, ls="--", marker="^", ms=2.2,
              label="Legacy mult. (2 min)")
    ax_a.plot(t_leg_min, off_y, color=PAL["frozen"], lw=1.15, ls=":",
              label="Legacy off (2 min)")

    t_tw = np.asarray(drift_tw["minutes"], float)
    tw_m = np.asarray(drift_tw["rev_mir_05"]["mean_hz"], float)
    tw_ci = np.asarray(drift_tw["rev_mir_05"]["se_hz"], float) * 2.131
    off_m = np.asarray(drift_tw["off"]["mean_hz"], float)
    ax_a.fill_between(t_tw, tw_m - tw_ci, tw_m + tw_ci, color=PAL["twin"], alpha=0.22, lw=0)
    ax_a.plot(t_tw, tw_m, color=PAL["twin"], lw=1.7, marker="s", ms=2.3,
              label="Organoid twin, plastic (10 min)")
    ax_a.plot(t_tw, off_m, color=PAL["twin_lt"], lw=1.1, ls="--",
              label="Organoid twin, frozen (10 min)")

    ax_a.text(2.15, add_y[-1], f"{add_y[-1]/add_y[0]:.1f}$\\times$", va="center", ha="left",
              fontsize=6.6, fontweight="bold", color=PAL["v1"])
    ax_a.text(2.15, mul_y[-1], f"{mul_y[-1]/mul_y[0]:.1f}$\\times$", va="center", ha="left",
              fontsize=6.6, fontweight="bold", color=PAL["stdp_off"])
    ax_a.text(10.0, tw_m[-1] + 2.8, f"{tw_m[0]:.2f}$\\to${tw_m[-1]:.2f} Hz", va="bottom", ha="right",
              fontsize=6.1, fontweight="bold", color=PAL["twin"])

    ax_a.set_xlim(0.0, 10.6)
    ax_a.set_ylim(0, 62)
    ax_a.set_xticks([0, 2, 4, 6, 8, 10])
    ax_a.set_xlabel("Stimulation time (min)")
    ax_a.set_ylabel("Firing rate (Hz / electrode)")
    ax_a.set_title("Firing-rate runaway vs. measured drift", loc="left")
    clean_axes(ax_a)
    ax_a.legend(loc="upper right", fontsize=5.6, ncol=1, borderaxespad=0.25)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: Pathway takeover (archived legacy drift.json minute 2) vs. twin final 3-min mean
    ax_b = fig.add_subplot(gs[0, 1])
    g_leg = np.asarray(d_add[1.0]["gain_60s"][-1], float)
    v1_own = np.diag(g_leg)
    v1_cross = np.array([g_leg[0, 1], g_leg[1, 0]])
    orgs = t1["rev_mir_05"]["hour_rel"]["organoids"]
    v2_own = np.array([v for o in orgs.values() for v in o["own_end"]])
    v2_cross = np.array([v for o in orgs.values() for v in o["cross_end"]])

    xs = np.array([0.0, 1.0, 2.35, 3.35])
    means = [v1_own.mean(), v1_cross.mean(), v2_own.mean(), v2_cross.mean()]
    cols = [PAL["v1"], PAL["v1"], PAL["twin"], PAL["twin"]]
    alphas = [0.78, 0.28, 0.84, 0.26]
    for x, m, c, al in zip(xs, means, cols, alphas):
        ax_b.bar(x, m, width=0.62, color=c, alpha=al, edgecolor=c, lw=0.9)

    rng = np.random.default_rng(1)
    ax_b.scatter(np.full(len(v1_own), 0.0) + rng.uniform(-0.10, 0.10, len(v1_own)), v1_own, s=16, color=PAL["ink"], zorder=5)
    ax_b.scatter(np.full(len(v1_cross), 1.0) + rng.uniform(-0.10, 0.10, len(v1_cross)), v1_cross, s=16, color=PAL["ink"], zorder=5)
    ax_b.scatter(np.full(len(v2_own), 2.35) + rng.uniform(-0.14, 0.14, len(v2_own)), v2_own, s=12, color=PAL["ink"], alpha=0.65, zorder=5)
    ax_b.scatter(np.full(len(v2_cross), 3.35) + rng.uniform(-0.14, 0.14, len(v2_cross)), v2_cross, s=12, color=PAL["ink"], alpha=0.65, zorder=5)

    ax_b.axvline(1.68, color="#D8DEE6", lw=0.8, ls=":", zorder=1)
    ax_b.annotate(f"Takeover\n({v1_cross.max():.1f})", xy=(1.0, v1_cross.max()), xytext=(1.58, 22.8),
                  fontsize=6.4, fontweight="bold", color=PAL["v1"], va="center",
                  arrowprops=dict(arrowstyle="->", color=PAL["v1"], lw=0.75))
    ax_b.text(2.85, 6.4, "16/16 wires\nseparated", ha="center", va="bottom",
              fontsize=6.5, fontweight="bold", color=PAL["twin"])

    ax_b.text(0.5, 28.4, "Legacy (2 min)", ha="center", va="top", fontsize=6.2, fontweight="bold", color=PAL["v1"])
    ax_b.text(2.85, 28.4, "Twin (min 58–60)", ha="center", va="top", fontsize=6.2, fontweight="bold", color=PAL["twin"])

    ax_b.set_xticks(xs)
    ax_b.set_xticklabels(["Own", "Cross", "Own", "Cross"], fontsize=6.7)
    ax_b.set_ylim(0, 29)
    ax_b.set_ylabel("Pathway gain (spikes / pulse)")
    ax_b.set_title("Pathway separation vs. takeover", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.16, y=1.06)

    # Panel C: 60-minute endurance firing-rate stability (8 organoids)
    ax_c = fig.add_subplot(gs[1, 0])
    blocks_min = np.array([10, 20, 30, 40, 50, 60])
    ax_c.axhspan(0.67, 1.50, facecolor=PAL["twin_bg"], alpha=0.9, zorder=0, label="Target calm band")
    ax_c.axhline(1.0, color=PAL["muted"], lw=0.8, ls=":", zorder=1)
    pass_labeled = False
    fail_labeled = False
    for oid, od in sorted(orgs.items()):
        rel = od["rel_blocks"]
        if od["pass_core"]:
            ax_c.plot(blocks_min, rel, color=PAL["twin"], lw=1.25, alpha=0.85, marker="o", ms=2.6,
                      label="Full endurance pass (6/8)" if not pass_labeled else None)
            pass_labeled = True
        else:
            ax_c.plot(blocks_min, rel, color=PAL["stdp_off"], lw=1.25, ls="--", marker="^", ms=2.8,
                      label="Calm; one wire < 0.50$\\times$ (2/8)" if not fail_labeled else None)
            fail_labeled = True

    ax_c.set_xlim(8, 62)
    ax_c.set_xticks(blocks_min)
    ax_c.set_ylim(0.55, 1.62)
    ax_c.set_xlabel("Stimulation time at 0.25 Hz (min)")
    ax_c.set_ylabel("Firing rate relative to frozen")
    ax_c.set_title("60-minute firing-rate stability", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper right", fontsize=6.2)
    panel_label(ax_c, "C", x=-0.16, y=1.06)

    # Panel D: Stacked twin-free weight-health panels (top: E->E remodeled; bottom: I->E plateau)
    gs_d = gs[1, 1].subgridspec(2, 1, hspace=0.22)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1], sharex=ax_d1)

    wl = t1["rev_mir_05"]["weights_long"]
    wu = t1["rev_mir_05"]["weights_unstim"]
    stim_ee_60 = np.mean([traces["long"]["0"]["task_ee_gt10"], traces["long"]["1"]["task_ee_gt10"]], axis=0)
    unst_ee_60 = np.mean([traces["unstim"]["0"]["task_ee_gt10"], traces["unstim"]["1"]["task_ee_gt10"]], axis=0)
    t_ee = np.concatenate([[0.0], np.arange(1, 61, dtype=float), [80.0]])
    y_ee_stim = np.concatenate([[wl["after_pre"]["ee_gt10"]], stim_ee_60, [wl["final"]["ee_gt10"]]]) * 100.0
    y_ee_unst = np.concatenate([[wu["after_pre"]["ee_gt10"]], unst_ee_60, [wu["final"]["ee_gt10"]]]) * 100.0

    stim_ie_80 = np.mean([
        traces["long"]["0"]["task_ie"] + traces["long"]["0"]["post_ie"],
        traces["long"]["1"]["task_ie"] + traces["long"]["1"]["post_ie"],
    ], axis=0)
    t_ie = np.concatenate([[0.0], np.arange(1, 81, dtype=float)])
    y_ie_stim = np.concatenate([[wl["after_pre"]["ie_ratio"]], stim_ie_80])

    ax_d1.axvspan(60, 80, facecolor="#F3F5F8", zorder=0)
    ax_d2.axvspan(60, 80, facecolor="#F3F5F8", zorder=0)
    ax_d1.axvline(60, color=PAL["muted"], lw=0.7, ls=":")
    ax_d2.axvline(60, color=PAL["muted"], lw=0.7, ls=":")

    ax_d1.plot(t_ee, y_ee_stim, color=PAL["twin"], lw=1.6, label="Stimulated")
    ax_d1.plot(t_ee, y_ee_unst, color=PAL["dead"], lw=1.2, ls="--", label="Unstimulated")
    ax_d1.text(70, 7.8, "Rest", ha="center", va="top", fontsize=6.2, color=PAL["muted"])
    ax_d1.set_ylim(0, 8.6)
    ax_d1.set_yticks([0, 4, 8])
    ax_d1.set_ylabel("E$\\to$E |$\\Delta w$|>10% (%)", fontsize=6.8)
    ax_d1.set_title("Synaptic remodeling & homeostatic plateau", loc="left")
    clean_axes(ax_d1)
    ax_d1.legend(loc="upper left", fontsize=6.0)
    plt.setp(ax_d1.get_xticklabels(), visible=False)
    ax_d1.tick_params(axis="x", length=0)

    ax_d2.plot(t_ie, y_ie_stim, color=PAL["real"], lw=1.6, label="I$\\to$E weight ratio")
    ax_d2.axhline(1.0, color=PAL["muted"], lw=0.7, ls=":")
    ax_d2.text(59.0, 1.033, "1.030", fontsize=6.0, color=PAL["real"], ha="right", va="bottom")
    ax_d2.text(79.5, 1.021, "1.018", fontsize=6.0, color=PAL["real"], ha="right", va="bottom")
    ax_d2.set_xlim(0, 80)
    ax_d2.set_xticks([0, 20, 40, 60, 80])
    ax_d2.set_ylim(0.992, 1.045)
    ax_d2.set_yticks([1.00, 1.02, 1.04])
    ax_d2.set_xlabel("Protocol time (min)")
    ax_d2.set_ylabel("Mean I$\\to$E ratio", fontsize=6.8)
    clean_axes(ax_d2)
    panel_label(ax_d1, "D", x=-0.16, y=1.14)

    save_fig(fig, "fig2_plasticity_endurance")


if __name__ == "__main__":
    main()
