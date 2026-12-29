"""Figure 4: Experiment 2 — 7-arm plasticity dissection across 12 fresh chips.
Plain-English labels and compact height for letter-format readability.
"""
from __future__ import annotations

import csv
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, assert_points_in_bounds, ci95, clean_axes, load_json, panel_label, save_fig, setup_style


def read_chips() -> list[dict]:
    with open(DATA / "v3_tables" / "exp2_chips.csv", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    setup_style()
    e2 = load_json("exp2_ablation.json")["result"]
    ba = e2["by_arm"]
    chips = read_chips()

    arms = ["ee_only", "full", "stdp_only", "scaling_only", "frozen", "conv_stdp", "ei_only"]
    a_lbls = ["Exc→Exc\nonly", "Full\nmodel", "STDP\nonly", "Brake\nonly", "Frozen", "Standard\nSTDP", "Exc→Inh\nonly"]
    a_cols = ["#0A5C4A", PAL["twin"], PAL["twin_lt"], PAL["stdp_off"], PAL["frozen"], "#9E5B88", PAL["v1"]]

    fig = plt.figure(figsize=(7.2, 4.95))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.12, 1.04], width_ratios=[1.12, 1.0],
                  hspace=0.52, wspace=0.50)

    # Panel A: Online & post-rest novelty score
    ax_a = fig.add_subplot(gs[0, 0])
    xs = np.arange(len(arms))

    by_arm_po = {a: [] for a in arms}
    for r in chips:
        by_arm_po[r["arm"]].append(float(r["po_auc_a7"]))

    all_on_a = np.concatenate([np.asarray(ba[a]["per_chip_on_auc_a7"], float) for a in arms])
    lo_a = min(all_on_a.min(), min(np.mean(by_arm_po[a]) - ci95(by_arm_po[a]) for a in arms))
    hi_a = max(all_on_a.max(), max(np.mean(by_arm_po[a]) + ci95(by_arm_po[a]) for a in arms))
    ylo_a = min(-0.02, lo_a - 0.03)
    yhi_a = max(0.89, hi_a + 0.06)

    ax_a.axhspan(ylo_a, 0.50, facecolor="#FDF2F0", alpha=0.75, zorder=0)
    ax_a.axhline(0.50, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_a.text(6.45, yhi_a - 0.02, "Adaptation (rare > frequent)", ha="right", va="top",
              fontsize=5.2, fontweight="bold", color=PAL["twin"])
    ax_a.text(-0.42, 0.16, "Direction reversed (repetition boost):\nStandard STDP (0.68); Exc→Inh only (0.82/0.87)",
              ha="left", va="top", fontsize=4.65, style="italic", color=PAL["v1"])

    rng = np.random.default_rng(19)
    pts_ax, pts_ay = [], []
    for i, a in enumerate(arms):
        on_ys = np.asarray(ba[a]["per_chip_on_auc_a7"], float)
        po_ys = np.asarray(by_arm_po[a], float)
        jx = np.full(len(on_ys), i - 0.14) + rng.uniform(-0.05, 0.05, len(on_ys))
        pts_ax.extend(jx.tolist())
        pts_ay.extend(on_ys.tolist())
        ax_a.scatter(jx, on_ys, s=8, color=a_cols[i], alpha=0.45, linewidths=0, zorder=3)
        ax_a.errorbar(i - 0.14, on_ys.mean(), yerr=ci95(on_ys), fmt="o", ms=4.5, color=a_cols[i],
                      ecolor=PAL["ink"], elinewidth=0.85, capsize=1.8,
                      markeredgecolor=PAL["white"], markeredgewidth=0.5, zorder=5)
        ax_a.errorbar(i + 0.16, po_ys.mean(), yerr=ci95(po_ys), fmt="s", ms=4.0, color=PAL["white"],
                      ecolor=a_cols[i], elinewidth=0.85, capsize=1.8,
                      markeredgecolor=a_cols[i], markeredgewidth=0.95, zorder=5)

    h_on = plt.Line2D([0], [0], marker="o", ls="", ms=4.5, color=PAL["ink"], label="Online (late stream)")
    h_po = plt.Line2D([0], [0], marker="s", ls="", ms=4.1, color=PAL["white"], mec=PAL["ink"], mew=0.9, label="After 30 s frozen rest")
    ax_a.legend(handles=[h_on, h_po], loc="lower left", bbox_to_anchor=(0.0, 0.24), fontsize=4.9)

    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(a_lbls, fontsize=5.4)
    ax_a.set_xlim(-0.55, 6.55)
    ax_a.set_ylim(ylo_a, yhi_a)
    ax_a.set_yticks([0.0, 0.25, 0.50, 0.75])
    ax_a.set_ylabel("Novelty score (ROC-AUC)", fontsize=7.0)
    ax_a.set_title("7-arm plasticity dissection (12 chips)", loc="left")
    clean_axes(ax_a)
    assert_points_in_bounds(ax_a, pts_ax, pts_ay, "Fig4A")
    panel_label(ax_a, "A", x=-0.18, y=1.08)

    # Panel B: Paired contrasts forest plot
    ax_b = fig.add_subplot(gs[0, 1])
    ct = e2["contrasts"]["on_auc_a7"]
    rows_b = [
        ("Reversed STDP effect", ct["confirmatory_4"]["stdp_main"], PAL["twin"]),
        ("Inhibitory brake effect", ct["confirmatory_4"]["scaling_main"], PAL["muted"]),
        ("STDP × brake interaction", ct["confirmatory_4"]["interaction_2x2"], PAL["muted"]),
        ("Reversed vs. standard STDP", ct["confirmatory_4"]["full_vs_conv_stdp"], "#9E5B88"),
        ("Exc→Exc vs. brake only", ct["synaptic_class"]["ee_only_vs_scaling"], "#0A5C4A"),
        ("Exc→Inh vs. brake only", ct["synaptic_class"]["ei_only_vs_scaling"], PAL["v1"]),
        ("Exc→Exc vs. Exc→Inh", ct["synaptic_class"]["ee_only_vs_ei_only"], PAL["ink"]),
        ("Full vs. Exc→Exc only", ct["synaptic_class"]["full_vs_ee_only"], PAL["twin"]),
        ("STDP only vs. frozen*", ct["simple_effects_2x2"]["stdp_only_vs_frozen"], PAL["twin_lt"]),
        ("Brake only vs. frozen*", ct["simple_effects_2x2"]["scaling_only_vs_frozen"], PAL["stdp_off"]),
    ]
    yb = np.arange(len(rows_b))[::-1]
    ax_b.axvline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_b.axhline(5.5, color="#D8DEE6", lw=0.75, ls=":")
    ax_b.axhline(1.5, color="#D8DEE6", lw=0.75, ls=":")

    for y_i, (lbl, st, col) in zip(yb, rows_b):
        m, (lo, hi), ph = st["diff"], st["ci95"], st["p_holm"]
        ax_b.plot([lo, hi], [y_i, y_i], color=col, lw=1.45, zorder=3)
        ax_b.scatter([m], [y_i], s=19, color=col, edgecolor=PAL["white"], lw=0.4, zorder=4)
        sig = "***" if ph < 1e-3 else ("**" if ph < 0.01 else ("*" if ph < 0.05 else "n.s."))
        extra = dict(bbox=dict(boxstyle="square,pad=0.04", fc=PAL["white"], ec="none", alpha=0.88)) if m < -0.15 else {}
        ax_b.text(hi + 0.02, y_i, f"{m:+.2f} ({sig})", va="center", ha="left", fontsize=4.8, color=col,
                  fontweight="bold" if sig != "n.s." else "normal", **extra)

    ax_b.text(0.88, 8.3, "Main tests", ha="right", va="center", fontsize=4.65, color=PAL["muted"], style="italic")
    ax_b.text(0.88, 4.3, "Synapse class", ha="right", va="center", fontsize=4.65, color=PAL["muted"], style="italic")
    ax_b.text(0.88, 0.5, "Exploratory*", ha="right", va="center", fontsize=4.65, color=PAL["muted"], style="italic")

    ax_b.set_yticks(yb)
    ax_b.set_yticklabels([r[0] for r in rows_b], fontsize=5.1)
    ax_b.set_xlim(-0.44, 0.92)
    ax_b.set_xticks([-0.4, -0.2, 0.0, 0.2, 0.4, 0.6])
    ax_b.set_xlabel("Change in novelty score (95% CI)")
    ax_b.set_title("Paired mechanistic effects", loc="left")
    clean_axes(ax_b, grid_axis="x")
    panel_label(ax_b, "B", x=-0.46, y=1.08)

    # Panel C: Per-class weight remodeling & immutability
    ax_c = fig.add_subplot(gs[1, 0])
    w_c = 0.25
    ee_g = [ba[a]["weights"]["ee_gt10"] * 100.0 for a in arms]
    ei_g = [ba[a]["weights"]["ei_gt10"] * 100.0 for a in arms]
    ie_g = [ba[a]["weights"]["ie_gt10"] * 100.0 for a in arms]

    ax_c.bar(xs - w_c, ee_g, width=w_c, color=PAL["twin"], label="Exc→Exc")
    ax_c.bar(xs, ei_g, width=w_c, color=PAL["v1"], label="Exc→Inh")
    ax_c.bar(xs + w_c, ie_g, width=w_c, color=PAL["gold"], label="Inh→Exc")

    ax_c.text(6.0, 10.7, "10.4%", ha="center", va="bottom", fontsize=5.2, fontweight="bold", color=PAL["v1"])
    ax_c.text(2.8, 8.2, "All disabled classes verified\n0.0% changed across 144 runs",
              ha="center", va="center", fontsize=5.1, color=PAL["muted"],
              bbox=dict(boxstyle="round,pad=0.22", fc=PAL["panel"], ec="none"))

    ax_c.set_xticks(xs)
    ax_c.set_xticklabels(a_lbls, fontsize=5.4)
    ax_c.set_ylim(0, 13.8)
    ax_c.set_yticks([0, 3, 6, 9, 12])
    ax_c.set_ylabel("Synapses changed >10% (%)", fontsize=6.8)
    ax_c.set_title("Weight remodeling by synapse class", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper left", fontsize=5.0, ncol=3, columnspacing=0.65, handletextpad=0.3)
    panel_label(ax_c, "C", x=-0.18, y=1.08)

    # Panel D: Firing stability vs novelty discrimination
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.axhline(0.50, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    by_arm_rr = {a: [] for a in arms}
    by_arm_on = {a: [] for a in arms}
    for r in chips:
        by_arm_rr[r["arm"]].append(float(r["rate_ratio_end"]))
        by_arm_on[r["arm"]].append(float(r["on_auc_a7"]))

    label_offsets = {
        "ee_only": (0.05, 0.085, "center"),
        "full": (0.28, 0.062, "left"),
        "stdp_only": (0.30, -0.042, "left"),
        "scaling_only": (0.28, 0.036, "left"),
        "frozen": (0.24, -0.048, "left"),
        "conv_stdp": (-0.02, -0.095, "center"),
        "ei_only": (0.05, 0.140, "center"),
    }
    clean_names = {
        "ee_only": "Exc→Exc only",
        "full": "Full",
        "stdp_only": "STDP only",
        "scaling_only": "Brake only",
        "frozen": "Frozen",
        "conv_stdp": "Standard STDP",
        "ei_only": "Exc→Inh only\n(elevated rate)",
    }

    pts_dx, pts_dy = [], []
    for i, a in enumerate(arms):
        rx = np.asarray(by_arm_rr[a], float)
        ry = np.asarray(by_arm_on[a], float)
        pts_dx.extend(rx.tolist())
        pts_dy.extend(ry.tolist())
        ax_d.scatter(rx, ry, s=9, color=a_cols[i], alpha=0.34, linewidths=0, zorder=2)
        mx, my = rx.mean(), ry.mean()
        ax_d.errorbar(mx, my, xerr=ci95(rx), yerr=ci95(ry), fmt="o", ms=5.2, color=a_cols[i],
                      ecolor=PAL["ink"], elinewidth=0.85, capsize=1.8,
                      markeredgecolor=PAL["white"], markeredgewidth=0.55, zorder=5)
        ox, oy, ha = label_offsets[a]
        ax_d.text(mx + ox, my + oy, clean_names[a], fontsize=5.0, fontweight="bold",
                  color=a_cols[i], ha=ha, va="center")

    xlo_d = min(1.35, min(pts_dx) - 0.15)
    xhi_d = max(4.85, max(pts_dx) + 0.18)
    ylo_d = min(-0.03, min(pts_dy) - 0.03)
    yhi_d = max(0.86, max(pts_dy) + 0.07)
    ax_d.set_xlim(xlo_d, xhi_d)
    ax_d.set_ylim(ylo_d, yhi_d)
    ax_d.set_xticks([1.5, 2.5, 3.5, 4.5])
    ax_d.set_yticks([0.0, 0.25, 0.50, 0.75])
    ax_d.set_xlabel("End firing rate (× rest)")
    ax_d.set_ylabel("Online novelty score", fontsize=7.0)
    ax_d.set_title("Stability vs. discrimination push–pull", loc="left")
    clean_axes(ax_d)
    assert_points_in_bounds(ax_d, pts_dx, pts_dy, "Fig4D")
    panel_label(ax_d, "D", x=-0.20, y=1.08)

    save_fig(fig, "fig4_mechanistic_ablation_v4")


if __name__ == "__main__":
    main()
