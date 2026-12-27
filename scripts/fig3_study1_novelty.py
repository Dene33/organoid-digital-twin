"""Figure 3: Minimalist confirmatory Study 1 — unsupervised novelty detection & push survival."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from PIL import Image

from common_style import DATA, PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def main() -> None:
    setup_style()
    d = load_json("app2_confirm.json")["result"]
    ba = d["by_arm"]
    arms = ["live_plastic", "stdp_off", "frozen", "dead"]
    arm_labels = ["Plastic", "No STDP", "Frozen", "Blocked"]
    arm_cols = [PAL["twin"], PAL["stdp_off"], PAL["frozen"], PAL["dead"]]

    fig = plt.figure(figsize=(7.2, 5.2))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.12, 1.0], width_ratios=[1.28, 1.0],
                  hspace=0.45, wspace=0.34)

    # Panel A: Online & 30 s washout single-trial novelty ROC-AUC (paired 12 chips)
    ax_a = fig.add_subplot(gs[0, 0])
    x_on = np.array([0.0, 0.9, 1.8, 2.7])
    x_po = np.array([4.1, 5.0, 5.9, 6.8])

    ax_a.axhline(0.50, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    ax_a.axvline(3.4, color="#D8DEE6", lw=0.8, zorder=1)

    for block_x, key in [(x_on, "per_chip_on_a7"), (x_po, "per_chip_po_a7")]:
        mat = np.array([ba[a][key] for a in arms])
        for c in range(mat.shape[1]):
            ax_a.plot(block_x, mat[:, c], color="#C7D0DA", lw=0.6, alpha=0.65, zorder=2)
        for i, a in enumerate(arms):
            ys = mat[i]
            m, e = ys.mean(), ci95(ys)
            ax_a.scatter(np.full(len(ys), block_x[i]), ys, s=13, color=arm_cols[i], alpha=0.48, linewidths=0, zorder=3)
            ax_a.errorbar(block_x[i], m, yerr=e, fmt="o", ms=5.0, color=arm_cols[i],
                          ecolor=PAL["ink"], elinewidth=1.0, capsize=2.4,
                          markeredgecolor=PAL["white"], markeredgewidth=0.6, zorder=5)

    sig_bracket(ax_a, x_on[0], x_on[1], 0.728, 0.015, "***", fontsize=6.8)
    sig_bracket(ax_a, x_on[0], x_on[3], 0.768, 0.015, "*** (12/12)", fontsize=6.2)
    sig_bracket(ax_a, x_po[0], x_po[1], 0.752, 0.015, "***", fontsize=6.8)
    sig_bracket(ax_a, x_po[0], x_po[3], 0.792, 0.015, "*** (12/12)", fontsize=6.2)

    ax_a.text(1.35, 0.925, "Late 5:1 oddball\n(events 151–300)", ha="center", va="top", fontsize=6.4, fontweight="bold", color=PAL["ink"])
    ax_a.text(5.45, 0.925, "After 30 s rest\n(probes frozen)", ha="center", va="top", fontsize=6.4, fontweight="bold", color=PAL["ink"])

    ax_a.set_xticks(np.concatenate([x_on, x_po]))
    ax_a.set_xticklabels(arm_labels * 2, fontsize=6.5, rotation=20, ha="right")
    ax_a.set_xlim(-0.55, 7.35)
    ax_a.set_ylim(0.38, 0.94)
    ax_a.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8])
    ax_a.set_ylabel("Novelty ROC-AUC")
    ax_a.set_title("Unsupervised oddball detection (n = 12)", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.14, y=1.06)

    # Panel B: Conditional ablation contrasts (no additive independence claimed)
    ax_b = fig.add_subplot(gs[0, 1])
    d_inh = d["stdp_off_vs_frozen"]["on_auc_a7"]["diff"]
    d_stdp = d["vs_on_auc_a7"]["stdp_off"]["diff"]
    d_tot = d["vs_on_auc_a7"]["frozen"]["diff"]

    ax_b.bar([0], [d_inh], width=0.62, color=PAL["stdp_off"], edgecolor="none", alpha=0.9)
    ax_b.bar([1], [d_stdp], bottom=[d_inh], width=0.62, color=PAL["twin"], edgecolor="none", alpha=0.92)
    ax_b.bar([2], [d_tot], width=0.62, color="#335361", edgecolor="none", alpha=0.92)
    ax_b.plot([0.31, 0.69], [d_inh, d_inh], color=PAL["muted"], lw=0.75, ls=":")
    ax_b.plot([1.31, 1.69], [d_tot, d_tot], color=PAL["muted"], lw=0.75, ls=":")

    ax_b.text(0, d_inh + 0.008, f"+{d_inh:.3f}\n(p=0.011)", ha="center", va="bottom",
              fontsize=6.0, fontweight="bold", color=PAL["stdp_off"])
    ax_b.text(1, d_inh + d_stdp / 2.0, f"+{d_stdp:.3f}\n(***)", ha="center", va="center",
              fontsize=6.0, fontweight="bold", color=PAL["white"])
    ax_b.text(2, d_tot + 0.008, f"+{d_tot:.3f}\nTotal (***)", ha="center", va="bottom",
              fontsize=6.1, fontweight="bold", color=PAL["ink"])

    ax_b.set_xticks([0, 1, 2])
    ax_b.set_xticklabels(["Scaling only\nvs. frozen", "+ Exc. STDP\n(E$\\to$E & E$\\to$I)", "Total lift\nvs. frozen"], fontsize=6.4)
    ax_b.set_ylim(0, 0.205)
    ax_b.set_yticks([0.0, 0.05, 0.10, 0.15, 0.20])
    ax_b.set_ylabel("Late-window $\\Delta$ROC-AUC")
    ax_b.set_title("Conditional ablation contrasts", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Clean single-axis live Asimov 1 push survival (zero dual-axis clutter!)
    ax_c = fig.add_subplot(gs[1, 0])
    idx = np.arange(4)
    survs = [ba[a]["reflex_mean_s"] for a in arms]
    cis = [ci95(ba[a]["per_chip_reflex_s"]) for a in arms]

    ax_c.bar(idx, survs, width=0.54, color=arm_cols, alpha=0.86, edgecolor="none",
             yerr=cis, capsize=2.8, error_kw=dict(lw=0.9, ecolor=PAL["ink"]))

    rng = np.random.default_rng(42)
    for i, a in enumerate(arms):
        ys = ba[a]["per_chip_reflex_s"]
        ax_c.scatter(np.full(len(ys), i) + rng.uniform(-0.10, 0.10, len(ys)), ys,
                     s=11, color=PAL["ink"], alpha=0.45, linewidths=0, zorder=4)
        ax_c.text(i, 1.15, f"{survs[i]:.1f} s", ha="center", va="bottom",
                  fontsize=6.6, fontweight="bold", color=PAL["white"], zorder=5)

    floor_s = d["reflex_baselines"]["stance_only"]["mean_s"]
    ax_c.axhline(floor_s, color=PAL["muted"], lw=0.85, ls="--", zorder=2)
    ax_c.annotate(f"No-reflex floor ({floor_s:.1f} s)", xy=(3.32, floor_s), xytext=(2.85, 7.6),
                  ha="center", va="bottom", fontsize=6.0, color=PAL["muted"],
                  arrowprops=dict(arrowstyle="->", color=PAL["muted"], lw=0.65))

    sig_bracket(ax_c, 0, 1, 9.0, 0.28, "**", fontsize=7.0)
    sig_bracket(ax_c, 0, 3, 9.9, 0.28, "***", fontsize=7.0)

    ax_c.set_xticks(idx)
    ax_c.set_xticklabels(arm_labels, fontsize=7.0)
    ax_c.set_ylim(0, 11.4)
    ax_c.set_yticks([0, 2, 4, 6, 8, 10])
    ax_c.set_ylabel("Bipedal push survival (s)")
    ax_c.set_title("Offline alarm replay (15% FA)", loc="left")
    clean_axes(ax_c)
    panel_label(ax_c, "C", x=-0.14, y=1.06)

    # Panel D: Clean side-by-side MuJoCo Asimov 1 push snapshots (plain English labels)
    gs_d = gs[1, 1].subgridspec(1, 2, wspace=0.08)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1])
    im1 = Image.open(DATA / "stills/push_live.png")
    im2 = Image.open(DATA / "stills/push_ctrl.png")
    for ax_i, im, ttl, sub, col in [
        (ax_d1, im1, "Plastic chip", "Braces on push (13.1 s)", PAL["twin"]),
        (ax_d2, im2, "No-STDP control", "Misses push (7.0 s)", PAL["stdp_off"]),
    ]:
        ax_i.imshow(im)
        ax_i.set_xticks([])
        ax_i.set_yticks([])
        for sp in ax_i.spines.values():
            sp.set_edgecolor("#CBD2D9")
            sp.set_linewidth(0.8)
        ax_i.set_title(ttl, fontsize=7.0, fontweight="bold", color=col, pad=3.5)
        ax_i.set_xlabel(sub, fontsize=6.3, color=PAL["muted"], labelpad=3.5)
    panel_label(ax_d1, "D", x=-0.08, y=1.12)

    save_fig(fig, "fig3_study1_novelty")


if __name__ == "__main__":
    main()
