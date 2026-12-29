"""Figure 3: Experiment 1 — Causal synaptic memory transplantation across 6 conditions
and 30 s, 60 s, and 5 min checkpoint branches (12 fresh chips).
Plain-English labels and compact letter-format height.
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import PAL, assert_points_in_bounds, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def draw_schematic(ax) -> None:
    ax.set_xlim(0, 12.0)
    ax.set_ylim(-0.05, 6.0)
    ax.axis("off")

    ax.text(0.08, 5.65, "Weight vs. cell-state swap (learning switched OFF before rest, except natural rest)",
            fontsize=6.9, fontweight="bold", color=PAL["ink"], va="center")

    cols = [
        ("A", "Trained", "Trained\nweights", "Trained\ncell state", "Frozen\nrest", PAL["twin"]),
        ("A_active", "Natural rest", "Trained\nweights", "Trained\ncell state", "Active rest\n(then frozen)", "#1B8A72"),
        ("B", "Transplant", "Trained\nweights", "Naive\ncell state", "Frozen\nrest", PAL["gold"]),
        ("C", "Weights reset", "Naive\nweights", "Trained\ncell state", "Frozen\nrest", PAL["frozen"]),
        ("D", "Naive ctrl", "Naive\nweights", "Naive\ncell state", "Frozen\nrest", PAL["dead"]),
        ("E", "Opposite W", "Opposite\nweights", "Trained\ncell state", "Frozen\nrest", PAL["real"]),
    ]

    ax.text(0.08, 4.02, "Weights", fontsize=5.8, fontweight="bold", color=PAL["muted"], va="center")
    ax.text(0.08, 2.65, "Cell state", fontsize=5.8, fontweight="bold", color=PAL["muted"], va="center")
    ax.text(0.08, 1.28, "Rest", fontsize=5.8, fontweight="bold", color=PAL["muted"], va="center")

    x0, dx, bw = 1.65, 1.72, 1.50
    for idx, (code, name, w_txt, d_txt, r_txt, col) in enumerate(cols):
        cx = x0 + idx * dx
        ax.add_patch(patches.FancyBboxPatch((cx, 4.72), bw, 0.50, boxstyle="round,pad=0.04,rounding_size=0.10",
                                            facecolor=col, edgecolor="none", alpha=0.92))
        ax.text(cx + bw / 2, 4.97, name, ha="center", va="center", fontsize=5.7, fontweight="bold", color=PAL["white"])

        w_bg = PAL["twin_bg"] if "Trained" in w_txt else (PAL["real_bg"] if "Opposite" in w_txt else PAL["panel"])
        w_ec = col if ("Trained" in w_txt or "Opposite" in w_txt) else "#CBD2D9"
        ax.add_patch(patches.Rectangle((cx, 3.55), bw, 1.00, facecolor=w_bg, edgecolor=w_ec, lw=0.85))
        ax.text(cx + bw / 2, 4.05, w_txt, ha="center", va="center", fontsize=5.2, color=PAL["ink"], linespacing=1.15)

        d_bg = "#EEF3F7" if "Trained" in d_txt else PAL["panel"]
        ax.add_patch(patches.Rectangle((cx, 2.15), bw, 0.96, facecolor=d_bg, edgecolor="#CBD2D9", lw=0.75))
        ax.text(cx + bw / 2, 2.63, d_txt, ha="center", va="center", fontsize=5.4, color=PAL["ink"], linespacing=1.15)

        r_bg = "#EAF7F2" if "Active" in r_txt else PAL["white"]
        ax.add_patch(patches.Rectangle((cx, 0.78), bw, 0.96, facecolor=r_bg, edgecolor="#D8DEE6", lw=0.70, ls="--"))
        ax.text(cx + bw / 2, 1.26, r_txt, ha="center", va="center", fontsize=5.2, color=PAL["muted"], linespacing=1.15)

    ax.text(6.8, 0.25, "Tested independently after 30 s, 60 s (primary), and 5 min using 40 balanced frozen probes across 12 fresh chips",
            ha="center", va="center", fontsize=5.5, style="italic", color=PAL["muted"])


def main() -> None:
    setup_style()
    e1 = load_json("exp1_transplant.json")["result"]

    conds = ["A", "A_active", "B", "C", "D", "E"]
    c_lbls = ["Trained\n(A)", "Natural\n(A*)", "Transplant\n(B)", "Reset W\n(C)", "Naive\n(D)", "Opposite\n(E)"]
    c_cols = [PAL["twin"], "#1B8A72", PAL["gold"], PAL["frozen"], PAL["dead"], PAL["real"]]

    fig = plt.figure(figsize=(7.2, 5.45))
    gs = GridSpec(3, 2, figure=fig, height_ratios=[0.78, 1.12, 1.06], width_ratios=[1.10, 1.0],
                  hspace=0.58, wspace=0.50)

    # Panel A: Schematic
    ax_a = fig.add_subplot(gs[0, :])
    draw_schematic(ax_a)
    panel_label(ax_a, "A", x=-0.04, y=0.98)

    # Panel B: Primary 60 s selectivity
    ax_b = fig.add_subplot(gs[1, 0])
    d60 = e1["by_delay"]["60"]["by_cond"]
    xs = np.arange(len(conds))
    mat60 = np.array([d60[c]["per_chip_delta_raw_all7"] for c in conds], float)

    ax_b.axhline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    for chip_i in range(mat60.shape[1]):
        ax_b.plot(xs, mat60[:, chip_i], color="#CBD4DF", lw=0.55, alpha=0.65, zorder=2)

    for i, c in enumerate(conds):
        ys = mat60[i]
        ax_b.scatter(np.full(len(ys), i), ys, s=12, color=c_cols[i], alpha=0.50, linewidths=0, zorder=3)
        ax_b.errorbar(i, ys.mean(), yerr=ci95(ys), fmt="o", ms=5.0, color=c_cols[i],
                      ecolor=PAL["ink"], elinewidth=1.0, capsize=2.2,
                      markeredgecolor=PAL["white"], markeredgewidth=0.6, zorder=5)

    sig_bracket(ax_b, 0, 3, 2.02, 0.10, "Necessity (12/12)", fontsize=5.2)
    sig_bracket(ax_b, 2, 4, 2.42, 0.10, "Sufficiency (12/12)", fontsize=5.2)
    ax_b.plot([3, 3, 5, 5], [-2.22, -2.35, -2.35, -2.22], lw=0.75, color=PAL["real"])
    ax_b.text(4.0, -2.42, "Reversal (12/12)", ha="center", va="top",
              fontsize=5.2, fontweight="bold", color=PAL["real"])

    ax_b.set_xticks(xs)
    ax_b.set_xticklabels(c_lbls, fontsize=5.6)
    ax_b.set_xlim(-0.55, 5.55)
    ax_b.set_ylim(-2.88, 2.98)
    ax_b.set_yticks([-2, -1, 0, 1, 2])
    ax_b.set_ylabel("Rare − freq. (spikes/probe)", fontsize=7.0)
    ax_b.set_title("Memory at 60 s (12 fresh chips)", loc="left")
    clean_axes(ax_b)
    assert_points_in_bounds(ax_b, np.repeat(xs, mat60.shape[1]), mat60.ravel(), "Fig3B")
    panel_label(ax_b, "B", x=-0.22, y=1.08)

    # Panel C: Paired contrasts at 60 s
    ax_c = fig.add_subplot(gs[1, 1])
    ct60 = e1["by_delay"]["60"]["contrasts"]["delta_raw_all7"]
    specs = [
        ("Transplant − naive (suff.)", "B_vs_D_sufficiency", PAL["gold"], True),
        ("Natural rest − naive", "A_active_vs_D_natural", "#1B8A72", True),
        ("Trained − reset (nec.)", "A_vs_C_necessity", PAL["twin"], True),
        ("Transplant − trained", "B_vs_A_fidelity", PAL["muted"], False),
        ("Reset − naive (cell state)", "C_vs_D_dynamics", PAL["muted"], False),
        ("Natural − frozen rest", "A_active_vs_A_forgetting", PAL["muted"], False),
        ("Opposite − reset (rev.)", "E_vs_C_reversal", PAL["real"], True),
        ("Opposite vs. zero", "E_vs_zero", PAL["real"], True),
    ]
    yc = np.arange(len(specs))[::-1]
    ax_c.axvline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    for y_i, (lbl, key, col, is_sig) in zip(yc, specs):
        st = ct60[key]
        m, (lo, hi), p = st["diff"], st["ci95"], st["p_2s"]
        ax_c.plot([lo, hi], [y_i, y_i], color=col, lw=1.5, zorder=3)
        ax_c.scatter([m], [y_i], s=22, color=col, edgecolor=PAL["white"], lw=0.45, zorder=4)
        ptxt = f"{m:+.2f} (***)" if p < 1e-3 else f"{m:+.2f} (n.s.)"
        if m < -0.5:
            ax_c.text(lo - 0.08, y_i, ptxt, va="center", ha="right", fontsize=4.95,
                      fontweight="bold" if is_sig else "normal", color=col)
        else:
            ax_c.text(hi + 0.08, y_i, ptxt, va="center", ha="left", fontsize=4.95,
                      fontweight="bold" if is_sig else "normal", color=col)

    ax_c.set_yticks(yc)
    ax_c.set_yticklabels([s[0] for s in specs], fontsize=5.3)
    ax_c.set_xlim(-2.60, 2.55)
    ax_c.set_xticks([-2.0, -1.0, 0.0, 1.0, 2.0])
    ax_c.set_xlabel("Paired difference (spikes / probe, 95% CI)")
    ax_c.set_title("60 s paired causal tests", loc="left")
    clean_axes(ax_c, grid_axis="x")
    panel_label(ax_c, "C", x=-0.46, y=1.08)

    # Panel D: Persistence over 30 s, 60 s, 5 min
    ax_d = fig.add_subplot(gs[2, 0])
    delays = [30, 60, 300]
    xd = np.array([0.0, 1.0, 2.2])
    offsets = np.linspace(-0.08, 0.08, len(conds))
    short_names = ["Trained (A)", "Natural (A*)", "Transplant (B)", "Reset W (C)", "Naive (D)", "Opposite (E)"]
    markers = ["o", "s", "D", "^", "v", "P"]

    ax_d.axhline(0.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    for i, c in enumerate(conds):
        ms, es = [], []
        for d_s in delays:
            ys = np.asarray(e1["by_delay"][str(d_s)]["by_cond"][c]["per_chip_delta_raw_all7"], float)
            ms.append(ys.mean())
            es.append(ci95(ys))
        ls = "--" if c in ("A_active", "C", "D") else "-"
        ax_d.errorbar(xd + offsets[i], ms, yerr=es, fmt=markers[i] + ls, ms=4.2, lw=1.3,
                      color=c_cols[i], capsize=1.8, elinewidth=0.8, label=short_names[i], zorder=4)

    ax_d.set_xticks(xd)
    ax_d.set_xticklabels(["30 s", "60 s (primary)", "5 min"], fontsize=6.4)
    ax_d.set_xlim(-0.35, 2.55)
    ax_d.set_ylim(-1.75, 2.55)
    ax_d.set_yticks([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    ax_d.set_xlabel("Quiet rest duration")
    ax_d.set_ylabel("Rare − freq. (spikes/probe)", fontsize=7.0)
    ax_d.set_title("Persistence over 30 s, 60 s, and 5 min", loc="left")
    clean_axes(ax_d)
    ax_d.legend(loc="upper center", fontsize=4.8, ncol=3, columnspacing=0.55, handlelength=1.2)
    panel_label(ax_d, "D", x=-0.22, y=1.08)

    # Panel E: Novelty score at 60 s vs 5 min
    ax_e = fig.add_subplot(gs[2, 1])
    x_e = np.arange(len(conds))
    w_e = 0.34
    auc60 = [e1["by_delay"]["60"]["by_cond"][c]["auc_all7"] for c in conds]
    auc300 = [e1["by_delay"]["300"]["by_cond"][c]["auc_all7"] for c in conds]
    ci60 = [ci95(e1["by_delay"]["60"]["by_cond"][c]["per_chip_auc_all7"]) for c in conds]
    ci300 = [ci95(e1["by_delay"]["300"]["by_cond"][c]["per_chip_auc_all7"]) for c in conds]

    ax_e.axhline(0.50, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_e.bar(x_e - w_e / 2, auc60, width=w_e, color=c_cols, alpha=0.90, yerr=ci60, capsize=1.6,
             error_kw=dict(lw=0.75, ecolor=PAL["ink"]))
    ax_e.bar(x_e + w_e / 2, auc300, width=w_e, color=c_cols, alpha=0.45, edgecolor=c_cols, lw=0.8,
             yerr=ci300, capsize=1.6, error_kw=dict(lw=0.75, ecolor=PAL["ink"]))
    e60_aucs = np.asarray(e1["by_delay"]["60"]["by_cond"]["E"]["per_chip_auc_all7"], float)
    e300_aucs = np.asarray(e1["by_delay"]["300"]["by_cond"]["E"]["per_chip_auc_all7"], float)
    n60_lt = int((e60_aucs < 0.5).sum())
    n300_lt = int((e300_aucs < 0.5).sum())
    ax_e.text(5.05, 0.40, f"{n60_lt}/{len(e60_aucs)} (60 s)\n{n300_lt}/{len(e300_aucs)} (5 m)\n< 0.5",
              ha="center", va="bottom", fontsize=4.5, fontweight="bold", color=PAL["real"],
              linespacing=1.1, bbox=dict(boxstyle="square,pad=0.06", fc=PAL["white"], ec="none", alpha=0.80))

    ax_e.set_xticks(x_e)
    ax_e.set_xticklabels(["A", "A*", "B", "C", "D", "E"], fontsize=6.5)
    ax_e.set_xlim(-0.55, 5.70)
    ax_e.set_ylim(0.15, 0.78)
    ax_e.set_yticks([0.2, 0.35, 0.5, 0.65])
    ax_e.set_xlabel("Transplant condition")
    ax_e.set_ylabel("Novelty score (ROC-AUC)", fontsize=7.0)
    ax_e.set_title("Single-trial novelty score (60 s vs. 5 m)", loc="left")
    clean_axes(ax_e)
    h1 = patches.Patch(facecolor=PAL["ink"], alpha=0.85, label="60 s")
    h2 = patches.Patch(facecolor=PAL["ink"], alpha=0.35, edgecolor=PAL["ink"], lw=0.7, label="5 min")
    ax_e.legend(handles=[h1, h2], loc="upper right", fontsize=5.4)
    panel_label(ax_e, "E", x=-0.22, y=1.08)

    save_fig(fig, "fig3_memory_transplant_v4")


if __name__ == "__main__":
    main()
