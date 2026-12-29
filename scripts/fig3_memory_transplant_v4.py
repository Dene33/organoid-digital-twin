"""Figure 3 (Central Result): Experiment 1 — Causal synaptic memory transplantation
across 6 weight x dynamics conditions and 30/60/300 s independent checkpoint branches (n = 12 chips).
"""
from __future__ import annotations

import csv
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, ci95, clean_axes, load_json, panel_label, save_fig, setup_style, sig_bracket


def read_chips() -> list[dict]:
    with open(DATA / "v3_tables" / "exp1_chips.csv", newline="") as f:
        return list(csv.DictReader(f))


def draw_schematic(ax) -> None:
    ax.set_xlim(0, 12.0)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(0.1, 5.88, "Weight × dynamics transplant design (plasticity OFF before rest, except natural rest)",
            fontsize=7.3, fontweight="bold", color=PAL["ink"], va="center")

    cols = [
        ("A", "Trained", "Trained\nweights", "Trained\ndynamics", "Frozen\nrest", PAL["twin"]),
        ("A_active", "Natural rest", "Trained\nweights", "Trained\ndynamics", "Active rest\n(then frozen)", "#1B8A72"),
        ("B", "Transplant", "Trained\nweights", "Pre-train\ndynamics", "Frozen\nrest", PAL["gold"]),
        ("C", "Weight reset", "Pre-train\nweights", "Trained\ndynamics", "Frozen\nrest", PAL["frozen"]),
        ("D", "Naive ctrl", "Pre-train\nweights", "Pre-train\ndynamics", "Frozen\nrest", PAL["dead"]),
        ("E", "Opp. polar.", "Opposite\nweights", "Trained\ndynamics", "Frozen\nrest", PAL["real"]),
    ]

    # Row labels on left
    ax.text(0.1, 4.35, "Weights", fontsize=6.1, fontweight="bold", color=PAL["muted"], va="center")
    ax.text(0.1, 2.85, "Dynamics", fontsize=6.1, fontweight="bold", color=PAL["muted"], va="center")
    ax.text(0.1, 1.35, "Rest", fontsize=6.1, fontweight="bold", color=PAL["muted"], va="center")

    x0 = 1.65
    dx = 1.72
    bw = 1.50
    for idx, (code, name, w_txt, d_txt, r_txt, col) in enumerate(cols):
        cx = x0 + idx * dx
        # Column header pill
        ax.add_patch(patches.FancyBboxPatch((cx, 4.95), bw, 0.56, boxstyle="round,pad=0.04,rounding_size=0.10",
                                            facecolor=col, edgecolor="none", alpha=0.92))
        ax.text(cx + bw / 2, 5.23, f"{name}", ha="center", va="center", fontsize=6.0, fontweight="bold", color=PAL["white"])

        # Weights box
        w_bg = PAL["twin_bg"] if "Trained" in w_txt else (PAL["real_bg"] if "Opposite" in w_txt else PAL["panel"])
        w_ec = col if ("Trained" in w_txt or "Opposite" in w_txt) else "#CBD2D9"
        ax.add_patch(patches.Rectangle((cx, 3.82), bw, 1.00, facecolor=w_bg, edgecolor=w_ec, lw=0.85))
        ax.text(cx + bw / 2, 4.32, w_txt, ha="center", va="center", fontsize=5.6, color=PAL["ink"], linespacing=1.18)

        # Dynamics box
        d_bg = "#EEF3F7" if "Trained" in d_txt else PAL["panel"]
        ax.add_patch(patches.Rectangle((cx, 2.32), bw, 1.00, facecolor=d_bg, edgecolor="#CBD2D9", lw=0.75))
        ax.text(cx + bw / 2, 2.82, d_txt, ha="center", va="center", fontsize=5.6, color=PAL["ink"], linespacing=1.18)

        # Rest box
        r_bg = "#EAF7F2" if "Active" in r_txt else PAL["white"]
        ax.add_patch(patches.Rectangle((cx, 0.82), bw, 1.00, facecolor=r_bg, edgecolor="#D8DEE6", lw=0.70, ls="--"))
        ax.text(cx + bw / 2, 1.32, r_txt, ha="center", va="center", fontsize=5.4, color=PAL["muted"], linespacing=1.18)

    ax.text(6.8, 0.30, "Evaluated independently at 30 s, 60 s (primary), and 300 s with 40 balanced frozen probes (n = 12 fresh chips, both polarities)",
            ha="center", va="center", fontsize=5.8, style="italic", color=PAL["muted"])


def main() -> None:
    setup_style()
    e1 = load_json("exp1_transplant.json")["result"]
    chips = read_chips()

    conds = ["A", "A_active", "B", "C", "D", "E"]
    c_lbls = ["Trained\n(A)", "Natural\n(A*)", "Transplant\n(B)", "Reset W\n(C)", "Naive\n(D)", "Opposite\n(E)"]
    c_cols = [PAL["twin"], "#1B8A72", PAL["gold"], PAL["frozen"], PAL["dead"], PAL["real"]]

    fig = plt.figure(figsize=(7.2, 6.5))
    gs = GridSpec(3, 2, figure=fig, height_ratios=[0.78, 1.18, 1.14], width_ratios=[1.12, 1.0],
                  hspace=0.48, wspace=0.48)

    # ------------------------------------------------------------------
    # Panel A (top full width): Experimental schematic
    # ------------------------------------------------------------------
    ax_a = fig.add_subplot(gs[0, :])
    draw_schematic(ax_a)
    panel_label(ax_a, "A", x=-0.04, y=0.98)

    # ------------------------------------------------------------------
    # Panel B: Primary 60 s selectivity (delta_raw_all7) across 6 conditions
    # ------------------------------------------------------------------
    ax_b = fig.add_subplot(gs[1, 0])
    d60 = e1["by_delay"]["60"]["by_cond"]
    xs = np.arange(len(conds))
    mat60 = np.array([d60[c]["per_chip_delta_raw_all7"] for c in conds], float)  # (6, 12)

    ax_b.axhline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    for chip_i in range(mat60.shape[1]):
        ax_b.plot(xs, mat60[:, chip_i], color="#CBD4DF", lw=0.6, alpha=0.65, zorder=2)

    for i, c in enumerate(conds):
        ys = mat60[i]
        m, err = ys.mean(), ci95(ys)
        ax_b.scatter(np.full(len(ys), i), ys, s=14, color=c_cols[i], alpha=0.52, linewidths=0, zorder=3)
        ax_b.errorbar(i, m, yerr=err, fmt="o", ms=5.4, color=c_cols[i],
                      ecolor=PAL["ink"], elinewidth=1.05, capsize=2.5,
                      markeredgecolor=PAL["white"], markeredgewidth=0.65, zorder=5)

    sig_bracket(ax_b, 0, 3, 2.02, 0.10, "Necessity *** (12/12)", fontsize=5.5)
    sig_bracket(ax_b, 2, 4, 2.40, 0.10, "Sufficiency *** (12/12)", fontsize=5.5)
    # Clean bottom bracket for E vs C reversal
    ax_b.plot([3, 3, 5, 5], [-2.25, -2.38, -2.38, -2.25], lw=0.75, color=PAL["real"])
    ax_b.text(4.0, -2.44, "Reversal *** (12/12)", ha="center", va="top",
              fontsize=5.5, fontweight="bold", color=PAL["real"])

    ax_b.set_xticks(xs)
    ax_b.set_xticklabels(c_lbls, fontsize=5.9)
    ax_b.set_xlim(-0.55, 5.55)
    ax_b.set_ylim(-2.82, 2.92)
    ax_b.set_yticks([-2, -1, 0, 1, 2])
    ax_b.set_ylabel("Rare − freq. (spikes/probe)")
    ax_b.set_title("Primary 60 s selectivity (n = 12)", loc="left")
    clean_axes(ax_b)
    panel_label(ax_b, "B", x=-0.22, y=1.08)

    # ------------------------------------------------------------------
    # Panel C: Paired chip-level causal contrasts at 60 s (forest plot)
    # ------------------------------------------------------------------
    ax_c = fig.add_subplot(gs[1, 1])
    ct60 = e1["by_delay"]["60"]["contrasts"]["delta_raw_all7"]
    specs = [
        ("Sufficiency (B − D)", "B_vs_D_sufficiency", PAL["gold"], True),
        ("Natural rest (A* − D)", "A_active_vs_D_natural", "#1B8A72", True),
        ("Necessity (A − C)", "A_vs_C_necessity", PAL["twin"], True),
        ("Fidelity (B − A)", "B_vs_A_fidelity", PAL["muted"], False),
        ("Residual dyn. (C − D)", "C_vs_D_dynamics", PAL["muted"], False),
        ("Forgetting (A* − A)", "A_active_vs_A_forgetting", PAL["muted"], False),
        ("Opposite rev. (E − C)", "E_vs_C_reversal", PAL["real"], True),
        ("Opposite vs. 0 (E)", "E_vs_zero", PAL["real"], True),
    ]
    yc = np.arange(len(specs))[::-1]
    ax_c.axvline(0.0, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    for y_i, (lbl, key, col, is_sig) in zip(yc, specs):
        st = ct60[key]
        m = st["diff"]
        lo, hi = st["ci95"]
        ax_c.plot([lo, hi], [y_i, y_i], color=col, lw=1.6, zorder=3)
        ax_c.scatter([m], [y_i], s=26, color=col, edgecolor=PAL["white"], lw=0.5, zorder=4)
        p = st["p_2s"]
        ptxt = f"{m:+.2f} (***)" if p < 1e-3 else (f"{m:+.2f} (**)" if p < 0.01 else f"{m:+.2f} (n.s.)")
        if m < -0.5:
            ax_c.text(lo - 0.08, y_i, ptxt, va="center", ha="right", fontsize=5.2,
                      fontweight="bold" if is_sig else "normal", color=col)
        else:
            ax_c.text(hi + 0.08, y_i, ptxt, va="center", ha="left", fontsize=5.2,
                      fontweight="bold" if is_sig else "normal", color=col)

    ax_c.set_yticks(yc)
    ax_c.set_yticklabels([s[0] for s in specs], fontsize=5.6)
    ax_c.set_xlim(-2.55, 2.55)
    ax_c.set_xticks([-2.0, -1.0, 0.0, 1.0, 2.0])
    ax_c.set_xlabel("Paired difference (spikes / probe, 95% CI)")
    ax_c.set_title("60 s paired causal contrasts", loc="left")
    clean_axes(ax_c, grid_axis="x")
    panel_label(ax_c, "C", x=-0.42, y=1.06)

    # ------------------------------------------------------------------
    # Panel D (bottom full width split into left: 30/60/300 s trajectories, right: 300 s AUC)
    # ------------------------------------------------------------------
    ax_d = fig.add_subplot(gs[2, 0])
    delays = [30, 60, 300]
    xd = np.array([0.0, 1.0, 2.2])
    offsets = np.linspace(-0.08, 0.08, len(conds))
    short_names = ["Trained (A)", "Natural rest (A*)", "Transplant (B)", "Reset W (C)", "Naive (D)", "Opposite (E)"]
    markers = ["o", "s", "D", "^", "v", "P"]

    ax_d.axhline(0.0, color=PAL["muted"], lw=0.8, ls="--", zorder=1)
    for i, c in enumerate(conds):
        ms, es = [], []
        for d_s in delays:
            ys = np.asarray(e1["by_delay"][str(d_s)]["by_cond"][c]["per_chip_delta_raw_all7"], float)
            ms.append(ys.mean())
            es.append(ci95(ys))
        ls = "--" if c in ("A_active", "C", "D") else "-"
        ax_d.errorbar(xd + offsets[i], ms, yerr=es, fmt=markers[i] + ls, ms=4.5, lw=1.35,
                      color=c_cols[i], capsize=2.0, elinewidth=0.85, label=short_names[i], zorder=4)

    ax_d.set_xticks(xd)
    ax_d.set_xticklabels(["30 s", "60 s (primary)", "300 s (5 min)"], fontsize=6.6)
    ax_d.set_xlim(-0.35, 2.55)
    ax_d.set_ylim(-1.75, 2.48)
    ax_d.set_yticks([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    ax_d.set_xlabel("Independent checkpoint branch delay")
    ax_d.set_ylabel("Rare − freq. (spikes/probe)")
    ax_d.set_title("Retention at 30 s, 60 s, and 300 s", loc="left")
    clean_axes(ax_d)
    ax_d.legend(loc="upper center", fontsize=5.0, ncol=3, columnspacing=0.6, handlelength=1.3)
    panel_label(ax_d, "D", x=-0.22, y=1.08)

    # Panel E: ROC-AUC concordance at 60 s and 300 s
    ax_e = fig.add_subplot(gs[2, 1])
    x_e = np.arange(len(conds))
    w_e = 0.34
    auc60 = [e1["by_delay"]["60"]["by_cond"][c]["auc_all7"] for c in conds]
    auc300 = [e1["by_delay"]["300"]["by_cond"][c]["auc_all7"] for c in conds]
    ci60 = [ci95(e1["by_delay"]["60"]["by_cond"][c]["per_chip_auc_all7"]) for c in conds]
    ci300 = [ci95(e1["by_delay"]["300"]["by_cond"][c]["per_chip_auc_all7"]) for c in conds]

    ax_e.axhline(0.50, color=PAL["muted"], lw=0.85, ls="--", zorder=1)
    ax_e.bar(x_e - w_e / 2, auc60, width=w_e, color=c_cols, alpha=0.90, yerr=ci60, capsize=1.8,
             error_kw=dict(lw=0.75, ecolor=PAL["ink"]), label="60 s")
    ax_e.bar(x_e + w_e / 2, auc300, width=w_e, color=c_cols, alpha=0.45, edgecolor=c_cols, lw=0.8,
             yerr=ci300, capsize=1.8, error_kw=dict(lw=0.75, ecolor=PAL["ink"]), label="300 s")

    ax_e.text(5.0, 0.40, "12/12 < 0.5\n(60 & 300 s)", ha="center", va="bottom",
              fontsize=5.2, fontweight="bold", color=PAL["real"])

    ax_e.set_xticks(x_e)
    ax_e.set_xticklabels(["A", "A*", "B", "C", "D", "E"], fontsize=6.8)
    ax_e.set_ylim(0.15, 0.78)
    ax_e.set_yticks([0.2, 0.35, 0.5, 0.65])
    ax_e.set_xlabel("Transplant condition")
    ax_e.set_ylabel("Probe ROC-AUC (all-7)")
    ax_e.set_title("Single-trial ROC-AUC (60 vs. 300 s)", loc="left")
    clean_axes(ax_e)
    h1 = patches.Patch(facecolor=PAL["ink"], alpha=0.85, label="60 s")
    h2 = patches.Patch(facecolor=PAL["ink"], alpha=0.35, edgecolor=PAL["ink"], lw=0.7, label="300 s")
    ax_e.legend(handles=[h1, h2], loc="upper right", fontsize=5.8)
    panel_label(ax_e, "E", x=-0.22, y=1.06)

    save_fig(fig, "fig3_memory_transplant_v4")


if __name__ == "__main__":
    main()
