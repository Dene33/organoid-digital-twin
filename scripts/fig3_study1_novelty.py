"""Figure 3: Primary Confirmatory Study 1 (V-app2-confirm, n = 12 fresh chips, s6-17)."""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
from PIL import Image
from scipy import stats

from common_style import DATA, PAL, clean_axes, load_json, panel_label, save_fig, setup_style


def ci95(xs: np.ndarray) -> float:
    x = np.asarray(xs, float)
    return float(stats.t.ppf(0.975, df=len(x) - 1) * np.std(x, ddof=1) / np.sqrt(len(x)))


def main() -> None:
    setup_style()
    d = load_json("app2_confirm.json")["result"]
    ba = d["by_arm"]
    arms = ["live_plastic", "stdp_off", "frozen", "dead"]
    arm_labels = ["Live plastic\n(rev_mir_05)", "STDP off\n(InhScale)", "Frozen\n(plast. off)", "Dead\n(CNQX+APV)"]
    arm_cols = [PAL["twin"], PAL["stdp_off"], PAL["frozen"], PAL["dead"]]

    fig = plt.figure(figsize=(7.5, 6.3))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.10, 1.0], width_ratios=[1.18, 1.0],
                  hspace=0.44, wspace=0.30)

    # Panel A: Online & 30 s post-washout ROC-AUC across n=12 chips with paired slopes
    ax_a = fig.add_subplot(gs[0, 0])
    x_on = np.array([0.0, 1.0, 2.0, 3.0])
    x_po = np.array([4.6, 5.6, 6.6, 7.6])

    ax_a.axhline(0.50, color=PAL["muted"], lw=0.9, ls="--", zorder=1)
    ax_a.axhline(0.65, color=PAL["gold"], lw=0.85, ls=":", zorder=1)
    ax_a.text(8.05, 0.654, "legacy 0.65", ha="right", va="bottom", fontsize=5.7, color="#9C7200")
    ax_a.axvline(3.8, color="#CCD3DE", lw=0.85, ls="-", zorder=1)

    for grp_x, key, ttl in [(x_on, "per_chip_on_a7", "Online 5:1 oddball"),
                            (x_po, "per_chip_po_a7", "30 s frozen washout")]:
        mat = np.array([ba[a][key] for a in arms], float)
        for j in range(mat.shape[1]):
            ax_a.plot(grp_x, mat[:, j], color="#B8C2CF", lw=0.65, alpha=0.55, zorder=2)
        for i, a in enumerate(arms):
            ys = mat[i]
            m, e = float(np.mean(ys)), ci95(ys)
            ax_a.scatter(np.full(len(ys), grp_x[i]), ys, s=15, color=arm_cols[i], alpha=0.55, zorder=3, linewidths=0)
            ax_a.errorbar([grp_x[i]], [m], yerr=[e], fmt="o", color=arm_cols[i], ecolor=PAL["ink"],
                          markersize=5.6, markeredgecolor=PAL["white"], markeredgewidth=0.6,
                          capsize=2.6, elinewidth=1.1, zorder=6)
        ax_a.text(grp_x.mean(), 0.835, ttl, ha="center", va="top", fontsize=7.3, fontweight="bold", color=PAL["ink"])

    ax_a.annotate("12/12 vs all\np < 10$^{-5}$", xy=(0.05, 0.68), xytext=(1.75, 0.755),
                  ha="center", va="center", fontsize=6.0, fontweight="bold", color=PAL["twin"],
                  arrowprops=dict(arrowstyle="->", color=PAL["twin"], lw=0.8))
    ax_a.annotate("12/12 vs all\np $\\leq$ 6.4$\\times$10$^{-5}$", xy=(4.65, 0.70), xytext=(6.25, 0.765),
                  ha="center", va="center", fontsize=6.0, fontweight="bold", color=PAL["twin"],
                  arrowprops=dict(arrowstyle="->", color=PAL["twin"], lw=0.8))

    ax_a.set_xlim(-0.55, 8.15)
    ax_a.set_ylim(0.38, 0.855)
    ax_a.set_xticks(np.concatenate([x_on, x_po]))
    ax_a.set_xticklabels(["Live\nplast.", "STDP\noff", "Frozen", "Dead"] * 2, fontsize=6.3)
    ax_a.set_ylabel("Single-trial novelty ROC-AUC")
    ax_a.set_title("Study 1 (n = 12 chips s6–17): 2A PASS", loc="left")
    clean_axes(ax_a)
    panel_label(ax_a, "A", x=-0.14, y=1.06)

    # Panel B: Mechanistic decomposition (83% reversed E->E STDP + 17% InhibitoryScaling)
    ax_b = fig.add_subplot(gs[0, 1])
    tot = d["vs_on_auc_a7"]["frozen"]["diff"]
    inh = d["stdp_off_vs_frozen"]["on_auc_a7"]["diff"]
    stdp = d["vs_on_auc_a7"]["stdp_off"]["diff"]
    pct_stdp = 100.0 * stdp / tot
    pct_inh = 100.0 * inh / tot

    bx = [0, 1, 2]
    ax_b.bar([0], [inh], width=0.56, color=PAL["stdp_off"], edgecolor=PAL["ink"], lw=0.7)
    ax_b.bar([1], [stdp], bottom=[inh], width=0.56, color=PAL["twin"], edgecolor=PAL["ink"], lw=0.7)
    ax_b.bar([2], [tot], width=0.56, color="#1D4E56", edgecolor=PAL["ink"], lw=0.7, alpha=0.88)
    ax_b.plot([0.28, 0.72], [inh, inh], color=PAL["muted"], ls=":", lw=0.9)
    ax_b.plot([1.28, 1.72], [tot, tot], color=PAL["muted"], ls=":", lw=0.9)

    ax_b.text(0, inh + 0.005, f"+{inh:.4f}\n({pct_inh:.0f}%)\np = 0.011", ha="center", va="bottom",
              fontsize=6.3, fontweight="bold", color=PAL["stdp_off"])
    ax_b.text(1, inh + stdp / 2.0, f"+{stdp:.4f}\n({pct_stdp:.0f}%)\np = 10$^{{-6}}$", ha="center", va="center",
              fontsize=6.5, fontweight="bold", color=PAL["white"])
    ax_b.text(2, tot + 0.005, f"+{tot:.4f}\n(100%)\np < 10$^{{-6}}$", ha="center", va="bottom",
              fontsize=6.3, fontweight="bold", color=PAL["ink"])

    ax_b.text(0.03, 0.97, "stdp_off: 24/24 bit-exact $\\Delta w_{EE} = 0$\n4-org boost: +0.064 online / +0.075 post",
              transform=ax_b.transAxes, ha="left", va="top", fontsize=5.8, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.22", fc=PAL["panel"], ec="#C5CEDB", lw=0.7))

    ax_b.set_xticks(bx)
    ax_b.set_xticklabels(["Inhibitory\nScaling", "Reversed\nE$\\to$E STDP", "Total lift\nvs. frozen"], fontsize=6.7)
    ax_b.set_ylim(0, 0.242)
    ax_b.set_ylabel("Online novelty $\\Delta$ROC-AUC")
    ax_b.set_title("83% E$\\to$E STDP + 17% InhibitoryScaling", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Fixed 15% FA push TPR & live MuJoCo push survival
    ax_c = fig.add_subplot(gs[1, 0])
    idx = np.arange(4)
    w = 0.36
    tprs = [ba[a]["tpr15_a7"] * 100.0 for a in arms]
    survs = [ba[a]["reflex_mean_s"] for a in arms]
    surv_ci = [ci95(ba[a]["per_chip_reflex_s"]) for a in arms]

    ax_c.bar(idx - w / 2, tprs, width=w, color=arm_cols, alpha=0.88, edgecolor=PAL["ink"], lw=0.65)
    ax_c.axhline(15.0, color=PAL["muted"], lw=0.8, ls="--")
    for i, v in enumerate(tprs):
        ax_c.text(i - w / 2, v + 0.85, f"{v:.1f}%", ha="center", va="bottom", fontsize=5.9, fontweight="bold", color=arm_cols[i])
    ax_c.set_ylim(0, 48)
    ax_c.set_ylabel("Deviant push TPR @ 15% FA (%)")
    ax_c.set_xticks(idx)
    ax_c.set_xticklabels(arm_labels, fontsize=6.4)

    ax_c2 = ax_c.twinx()
    ax_c2.bar(idx + w / 2, survs, width=w, color=arm_cols, alpha=0.36, edgecolor=PAL["ink"],
              lw=0.65, hatch="///", yerr=surv_ci, capsize=2.2, error_kw=dict(lw=0.85))
    ax_c2.axhline(d["reflex_baselines"]["stance_only"]["mean_s"], color=PAL["ink"], lw=0.85, ls=":")
    for i, v in enumerate(survs):
        ax_c2.text(i + w / 2, v + surv_ci[i] + 0.20, f"{v:.2f}s", ha="center", va="bottom", fontsize=5.8, color=PAL["ink"])
    ax_c2.set_ylim(0, 10.0)
    ax_c2.set_ylabel("Live Asimov 1 push survival (s)")
    ax_c2.spines["top"].set_visible(False)

    ax_c.spines["top"].set_visible(False)
    ax_c.grid(True, axis="y", linestyle="-", alpha=0.65)
    # Compact legend explaining solid vs hatched
    h_sol = patches.Patch(facecolor="#5B6B7A", edgecolor=PAL["ink"], lw=0.6, label="Solid: TPR @ 15% FA (%)")
    h_hat = patches.Patch(facecolor="#B0BCC7", edgecolor=PAL["ink"], lw=0.6, hatch="///", label="Hatched: survival (s $\\pm$ 95% CI)")
    ax_c.legend(handles=[h_sol, h_hat], loc="upper right", fontsize=5.55)
    ax_c.text(0.98, 0.78, "Survival vs ctrls: p = 0.0003–0.0021\nStance floor: 4.73 s (dotted) | Oracle: 19.84 s",
              transform=ax_c.transAxes, ha="right", va="top", fontsize=5.45, color=PAL["ink"],
              bbox=dict(boxstyle="round,pad=0.20", fc=PAL["white"], ec="#C5CEDB", lw=0.65, alpha=0.95))
    ax_c.set_title("Alarm sensitivity & Asimov 1 push survival", loc="left")
    panel_label(ax_c, "C", x=-0.14, y=1.06)

    # Panel D: Side-by-side light-background MuJoCo push stills (seed 14)
    gs_d = gs[1, 1].subgridspec(1, 2, wspace=0.07)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1])
    im1 = Image.open(DATA / "stills/push_live.png")
    im2 = Image.open(DATA / "stills/push_ctrl.png")
    for ax_i, im, ttl, sub, col in [
        (ax_d1, im1, "live_plastic (s14)", "Alarm $\\to$ reflex (13.1 s)", PAL["twin"]),
        (ax_d2, im2, "stdp_off ctrl (s14)", "Missed push $\\to$ fall (7.0 s)", PAL["stdp_off"]),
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

    save_fig(fig, "fig3_study1_novelty")


if __name__ == "__main__":
    main()
