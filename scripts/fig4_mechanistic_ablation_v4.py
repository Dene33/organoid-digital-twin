"""Figure 4: Experiment 2 — Complete 7-arm mechanistic plasticity dissection (n = 12 chips).
Includes online/post-rest ROC-AUC with inverted-polarity annotation, Holm-adjusted
factorial & synaptic-class forest plot, per-class weight remodeling, and rate-vs-AUC phase map.
"""
from __future__ import annotations

import csv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style


def read_chips() -> list[dict]:
    with open(DATA / "v3_tables" / "exp2_chips.csv", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    setup_style()
    e2 = load_json("exp2_ablation.json")["result"]
    ba = e2["by_arm"]
    chips = read_chips()

    # Ordered from strongest positive adaptation to strongest inverted repetition enhancement
    arms = ["ee_only", "full", "stdp_only", "scaling_only", "frozen", "conv_stdp", "ei_only"]
    a_lbls = ["E$\\to$E\nonly", "Full\nmodel", "STDP\nonly", "Scaling\nonly", "Frozen", "Conv.\nSTDP", "E$\\to$I\nonly"]
    a_cols = ["#0A5C4A", PAL["twin"], PAL["twin_lt"], PAL["stdp_off"], PAL["frozen"], "#9E5B88", PAL["v1"]]

    fig = plt.figure(figsize=(7.2, 5.9))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.14, 1.05], width_ratios=[1.12, 1.0],
                  hspace=0.48, wspace=0.50)

    # ------------------------------------------------------------------
    # Panel A: Online late-window & post-30 s frozen ROC-AUC across all 7 arms
    # ------------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, 0])
    xs = np.arange(len(arms))

    ax_a.axhspan(0.05, 0.50, facecolor="#FDF2F0", alpha=0.75, zorder=0)
    ax_a.axhline(0.50, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_a.text(6.45, 0.84, "Adaptation (rare > frequent)", ha="right", va="top",
              fontsize=5.4, fontweight="bold", color=PAL["twin"])
    ax_a.text(-0.42, 0.19, "Direction reversed (repetition enhancement):\nConv. STDP 1−AUC = 0.68; E$\\to$I 1−AUC = 0.82/0.87",
              ha="left", va="top", fontsize=4.85, style="italic", color=PAL["v1"])

    by_arm_po = {a: [] for a in arms}
    for r in chips:
        by_arm_po[r["arm"]].append(float(r["po_auc_a7"]))

    rng = np.random.default_rng(19)
    for i, a in enumerate(arms):
        on_ys = np.asarray(ba[a]["per_chip_on_auc_a7"], float)
        po_ys = np.asarray(by_arm_po[a], float)
        ax_a.scatter(np.full(len(on_ys), i - 0.14) + rng.uniform(-0.05, 0.05, len(on_ys)), on_ys,
                     s=9, color=a_cols[i], alpha=0.45, linewidths=0, zorder=3)
        ax_a.errorbar(i - 0.14, on_ys.mean(), yerr=ci95(on_ys), fmt="o", ms=4.8, color=a_cols[i],
                      ecolor=PAL["ink"], elinewidth=0.9, capsize=2.0,
                      markeredgecolor=PAL["white"], markeredgewidth=0.55, zorder=5)
        ax_a.errorbar(i + 0.16, po_ys.mean(), yerr=ci95(po_ys), fmt="s", ms=4.3, color=PAL["white"],
                      ecolor=a_cols[i], elinewidth=0.9, capsize=2.0,
                      markeredgecolor=a_cols[i], markeredgewidth=1.0, zorder=5)

    h_on = plt.Line2D([0], [0], marker="o", ls="", ms=4.8, color=PAL["ink"], label="Online late (151–300)")
    h_po = plt.Line2D([0], [0], marker="s", ls="", ms=4.4, color=PAL["white"], mec=PAL["ink"], mew=0.95, label="Post-30 s frozen")
    ax_a.legend(handles=[h_on, h_po], loc="lower left", bbox_to_anchor=(0.0, 0.25), fontsize=5.2)

    ax_a.set_xticks(xs)
    ax_a.set_xticklabels(a_lbls, fontsize=5.9)
    ax_a.set_xlim(-0.55, 6.55)
    ax_a.set_ylim(0.05, 0.87)
    ax_a.set_yticks([0.1, 0.3, 0.5, 0.7])
    ax_a.set_ylabel("Oddball ROC-AUC (original polarity)")
    ax_a.set_title("7-arm mechanistic ablation (n = 12)", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # ------------------------------------------------------------------
    # Panel B: Holm-adjusted contrast forest plot (late-window on_auc_a7)
    # ------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[0, 1])
    ct = e2["contrasts"]["on_auc_a7"]
    rows_b = [
        ("STDP main effect", ct["confirmatory_4"]["stdp_main"], PAL["twin"], "Conf."),
        ("Scaling main effect", ct["confirmatory_4"]["scaling_main"], PAL["muted"], "Conf."),
        ("2×2 interaction", ct["confirmatory_4"]["interaction_2x2"], PAL["muted"], "Conf."),
        ("Reversed − Conv. STDP", ct["confirmatory_4"]["full_vs_conv_stdp"], "#9E5B88", "Conf."),
        ("E→E only − Scaling", ct["synaptic_class"]["ee_only_vs_scaling"], "#0A5C4A", "Class"),
        ("E→I only − Scaling", ct["synaptic_class"]["ei_only_vs_scaling"], PAL["v1"], "Class"),
        ("E→E only − E→I only", ct["synaptic_class"]["ee_only_vs_ei_only"], PAL["ink"], "Class"),
        ("Full − E→E only", ct["synaptic_class"]["full_vs_ee_only"], PAL["twin"], "Class"),
        ("STDP only − Frozen*", ct["simple_effects_2x2"]["stdp_only_vs_frozen"], PAL["twin_lt"], "Expl."),
        ("Scaling only − Frozen*", ct["simple_effects_2x2"]["scaling_only_vs_frozen"], PAL["stdp_off"], "Expl."),
    ]
    yb = np.arange(len(rows_b))[::-1]
    ax_b.axvline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_b.axhline(5.5, color="#D8DEE6", lw=0.75, ls=":")
    ax_b.axhline(1.5, color="#D8DEE6", lw=0.75, ls=":")

    for y_i, (lbl, st, col, fam) in zip(yb, rows_b):
        m = st["diff"]
        lo, hi = st["ci95"]
        ph = st["p_holm"]
        ax_b.plot([lo, hi], [y_i, y_i], color=col, lw=1.55, zorder=3)
        ax_b.scatter([m], [y_i], s=22, color=col, edgecolor=PAL["white"], lw=0.45, zorder=4)
        sig = "***" if ph < 1e-3 else ("**" if ph < 0.01 else ("*" if ph < 0.05 else "n.s."))
        if m < -0.15:
            ax_b.text(hi + 0.02, y_i, f"{m:+.3f} ({sig})", va="center", ha="left", fontsize=5.0, color=col,
                      fontweight="bold" if sig != "n.s." else "normal",
                      bbox=dict(boxstyle="square,pad=0.05", fc=PAL["white"], ec="none", alpha=0.88))
        else:
            ax_b.text(hi + 0.02, y_i, f"{m:+.3f} ({sig})", va="center", ha="left", fontsize=5.0, color=col,
                      fontweight="bold" if sig != "n.s." else "normal")

    ax_b.text(0.86, 8.3, "Confirmatory\n(Holm-4)", ha="right", va="center", fontsize=4.85, color=PAL["muted"], style="italic")
    ax_b.text(0.86, 4.3, "Synaptic class\n(Holm-4)", ha="right", va="center", fontsize=4.85, color=PAL["muted"], style="italic")
    ax_b.text(0.86, 0.5, "Exploratory*\n(Holm-2)", ha="right", va="center", fontsize=4.85, color=PAL["muted"], style="italic")

    ax_b.set_yticks(yb)
    ax_b.set_yticklabels([r[0] for r in rows_b], fontsize=5.4)
    ax_b.set_xlim(-0.44, 0.90)
    ax_b.set_xticks([-0.4, -0.2, 0.0, 0.2, 0.4, 0.6])
    ax_b.set_xlabel("Late-window $\\Delta$ROC-AUC (95% CI)")
    ax_b.set_title("Paired factorial & class contrasts", loc="left")
    clean_axes(ax_b, grid_axis="x")
    panel_label(ax_b, "B", x=-0.42, y=1.06)

    # ------------------------------------------------------------------
    # Panel C: Per-class synaptic remodeling (|dw|>10%) & immutability
    # ------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 0])
    w_c = 0.25
    ee_g = [ba[a]["weights"]["ee_gt10"] * 100.0 for a in arms]
    ei_g = [ba[a]["weights"]["ei_gt10"] * 100.0 for a in arms]
    ie_g = [ba[a]["weights"]["ie_gt10"] * 100.0 for a in arms]

    ax_c.bar(xs - w_c, ee_g, width=w_c, color=PAL["twin"], label="E$\\to$E |$\\Delta w$|>10%")
    ax_c.bar(xs, ei_g, width=w_c, color=PAL["v1"], label="E$\\to$I |$\\Delta w$|>10%")
    ax_c.bar(xs + w_c, ie_g, width=w_c, color=PAL["gold"], label="I$\\to$E |$\\Delta w$|>10%")

    ax_c.text(6.0, 10.65, "10.4%", ha="center", va="bottom", fontsize=5.4, fontweight="bold", color=PAL["v1"])
    ax_c.text(2.8, 8.0, "All ablated classes verified\nbit-exact 0.0% across 144 jobs",
              ha="center", va="center", fontsize=5.4, color=PAL["muted"],
              bbox=dict(boxstyle="round,pad=0.25", fc=PAL["panel"], ec="none"))

    ax_c.set_xticks(xs)
    ax_c.set_xticklabels(a_lbls, fontsize=5.8)
    ax_c.set_ylim(0, 13.6)
    ax_c.set_yticks([0, 3, 6, 9, 12])
    ax_c.set_ylabel("Remodeled synapses (%)")
    ax_c.set_title("Per-class weight remodeling & immutability", loc="left")
    clean_axes(ax_c)
    ax_c.legend(loc="upper left", fontsize=5.2, ncol=3, columnspacing=0.65, handletextpad=0.3)
    panel_label(ax_c, "C", x=-0.18, y=1.06)

    # ------------------------------------------------------------------
    # Panel D: Stability-vs-discrimination phase map (rate_ratio_end vs on_auc_a7)
    # ------------------------------------------------------------------
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.axhline(0.50, color=PAL["muted"], lw=0.8, ls="--", zorder=1)

    by_arm_rr = {a: [] for a in arms}
    by_arm_on = {a: [] for a in arms}
    for r in chips:
        by_arm_rr[r["arm"]].append(float(r["rate_ratio_end"]))
        by_arm_on[r["arm"]].append(float(r["on_auc_a7"]))

    label_offsets = {
        "ee_only": (0.04, 0.058, "center"),
        "full": (0.20, 0.055, "left"),
        "stdp_only": (0.22, -0.048, "left"),
        "scaling_only": (0.14, 0.038, "left"),
        "frozen": (0.12, -0.046, "left"),
        "conv_stdp": (0.12, -0.042, "left"),
        "ei_only": (-0.06, 0.065, "right"),
    }
    clean_names = {
        "ee_only": "E→E only",
        "full": "Full",
        "stdp_only": "STDP only",
        "scaling_only": "Scaling only",
        "frozen": "Frozen",
        "conv_stdp": "Conv. STDP",
        "ei_only": "E→I only\n(disinhibited)",
    }

    for i, a in enumerate(arms):
        rx = np.asarray(by_arm_rr[a], float)
        ry = np.asarray(by_arm_on[a], float)
        ax_d.scatter(rx, ry, s=10, color=a_cols[i], alpha=0.35, linewidths=0, zorder=2)
        mx, my = rx.mean(), ry.mean()
        ax_d.errorbar(mx, my, xerr=ci95(rx), yerr=ci95(ry), fmt="o", ms=5.5, color=a_cols[i],
                      ecolor=PAL["ink"], elinewidth=0.9, capsize=2.0,
                      markeredgecolor=PAL["white"], markeredgewidth=0.6, zorder=5)
        ox, oy, ha = label_offsets[a]
        ax_d.text(mx + ox, my + oy, clean_names[a], fontsize=5.5, fontweight="bold",
                  color=a_cols[i], ha=ha, va="center")

    ax_d.set_xlim(1.35, 3.85)
    ax_d.set_ylim(0.08, 0.82)
    ax_d.set_xticks([1.5, 2.0, 2.5, 3.0, 3.5])
    ax_d.set_yticks([0.1, 0.3, 0.5, 0.7])
    ax_d.set_xlabel("End-of-sequence firing rate (rel. to rest)")
    ax_d.set_ylabel("Online ROC-AUC")
    ax_d.set_title("Stability vs. discrimination push–pull", loc="left")
    clean_axes(ax_d)
    panel_label(ax_d, "D", x=-0.20, y=1.06)

    save_fig(fig, "fig4_mechanistic_ablation_v4")


if __name__ == "__main__":
    main()
