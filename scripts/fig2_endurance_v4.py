"""Figure 2: Independent 60-minute endurance replication (32 unseen organoids)
and exploratory 3-hour extension (8 organoids), plus 3-tier connectivity check.
Plain-English labels and compact height for letter-format readability.
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

from common_style import DATA, PAL, assert_points_in_bounds, clean_axes, load_json, panel_label, save_fig, setup_style


def read_csv(rel: str) -> list[dict]:
    with open(DATA / "v3_tables" / rel, newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    setup_style()
    e60 = load_json("exp3_60m.json")["rev_mir_05"]
    e180 = load_json("exp3_180m.json")["rev_mir_05"]
    orgs60 = read_csv("exp3_organoids_60m.csv")
    orgs180 = read_csv("exp3b_organoids_180m.csv")
    tr60 = read_csv("exp3_traces_60m.csv")
    tr180 = read_csv("exp3b_traces_180m.csv")

    fig = plt.figure(figsize=(7.2, 4.75))
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.02, 1.12], width_ratios=[1.12, 1.0],
                  hspace=0.50, wspace=0.46)

    # Panel A: Firing-rate envelope across 60 min (32 unseen) & exploratory 180 min (8)
    ax_a = fig.add_subplot(gs[0, 0])
    blocks_60 = np.array([10, 20, 30, 40, 50, 60], float)
    blocks_180 = np.arange(10, 181, 10, dtype=float)
    mat60 = np.array([json.loads(o["rel_blocks_json"]) for o in orgs60], float)
    mat180 = np.array([json.loads(o["rel_blocks_json"]) for o in orgs180], float)

    ax_a.axhspan(2.0 / 3.0, 1.50, facecolor=PAL["twin_bg"], alpha=0.85, zorder=0, label="Calm range (0.67–1.50×)")
    ax_a.axvspan(60, 185, facecolor="#F5F7FA", alpha=0.9, zorder=0)
    ax_a.axhline(1.0, color=PAL["muted"], lw=0.75, ls=":", zorder=1)
    ax_a.axvline(60, color=PAL["muted"], lw=0.85, ls="--", zorder=2)

    ax_a.fill_between(blocks_60, mat60.min(axis=0), mat60.max(axis=0),
                      color=PAL["twin"], alpha=0.22, lw=0, zorder=2, label="60 min range (32 orgs)")
    ax_a.plot(blocks_60, np.median(mat60, axis=0), color=PAL["twin"], lw=1.7, marker="o", ms=2.6,
              zorder=4, label="60 min median")
    ax_a.fill_between(blocks_180, mat180.min(axis=0), mat180.max(axis=0),
                      color=PAL["real"], alpha=0.16, lw=0, zorder=2, label="180 min expl. (8 orgs)")
    ax_a.plot(blocks_180, np.median(mat180, axis=0), color=PAL["real"], lw=1.4, ls="--", marker="s", ms=2.2,
              zorder=4, label="180 min median")

    ax_a.text(30, 1.54, "Confirmatory\n(8 chips, 32 orgs)", ha="center", va="bottom",
              fontsize=5.3, fontweight="bold", color=PAL["twin"])
    ax_a.text(122, 1.54, "Exploratory extension\n(2 chips, 8 orgs)", ha="center", va="bottom",
              fontsize=5.3, fontweight="bold", color=PAL["real"])
    ax_a.text(95, 0.68, "0 runaways (legacy sheet: 7.2× in 2 min)",
              ha="center", va="bottom", fontsize=5.2, color=PAL["v1"], fontweight="bold")

    ax_a.set_xlim(4, 185)
    ax_a.set_xticks([10, 30, 60, 90, 120, 150, 180])
    ax_a.set_ylim(0.60, 1.80)
    ax_a.set_yticks([0.67, 1.00, 1.50])
    ax_a.set_xlabel("Continuous slow stimulation (min)")
    ax_a.set_ylabel("Firing rate (× frozen)")
    ax_a.set_title("Firing-rate stability over 1–3 hours", loc="left")
    clean_axes(ax_a)
    ax_a.legend(loc="upper center", bbox_to_anchor=(0.50, 0.79), fontsize=4.6, ncol=2,
                columnspacing=0.6, handlelength=1.2, frameon=True, facecolor=PAL["white"],
                edgecolor="none", framealpha=0.84)
    panel_label(ax_a, "A", x=-0.16, y=1.06)

    # Panel B: End-of-session pathway retention
    ax_b = fig.add_subplot(gs[0, 1])
    rng = np.random.default_rng(7)
    ax_b.axhline(0.50, color=PAL["ink"], lw=0.95, ls="--", zorder=2)
    ax_b.axhline(0.55, color=PAL["muted"], lw=0.80, ls=":", zorder=2)
    ax_b.axhline(1.00, color=PAL["grid"], lw=0.8, zorder=1)

    pts_bx, pts_by = [], []
    for grp_x, rows in [(0.0, orgs60), (0.95, orgs180)]:
        for o in rows:
            wg_min = min(float(o["wire_gain_end_0"]), float(o["wire_gain_end_1"]))
            sep = int(o["separate"]) == 1
            p50 = int(o["pass_core_50"]) == 1
            p55 = int(o["pass_core_55"]) == 1
            jx = grp_x + rng.uniform(-0.20, 0.20)
            pts_bx.append(jx)
            pts_by.append(wg_min)
            if p55:
                ax_b.scatter(jx, wg_min, s=20, color=PAL["twin"], edgecolor=PAL["white"], lw=0.35, zorder=5)
            elif p50:
                ax_b.scatter(jx, wg_min, s=20, color=PAL["twin_lt"], edgecolor=PAL["ink"], lw=0.45, zorder=5)
            elif not sep:
                ax_b.scatter(jx, wg_min, s=26, marker="D", color=PAL["real"], edgecolor=PAL["white"], lw=0.4, zorder=6)
            else:
                ax_b.scatter(jx, wg_min, s=22, marker="^", color=PAL["stdp_off"], edgecolor=PAL["white"], lw=0.35, zorder=6)

    ax_b.text(1.94, 0.50, "50% gate", va="center", ha="right", fontsize=5.1, fontweight="bold", color=PAL["ink"],
              bbox=dict(boxstyle="square,pad=0.08", fc=PAL["white"], ec="none", alpha=0.85))
    ax_b.text(1.94, 0.565, "55% check", va="bottom", ha="right", fontsize=5.0, color=PAL["muted"])
    ax_b.text(0.0, 1.04, "26/32 (81%) @ 50%\n24/32 (75%) @ 55%", ha="center", va="bottom",
              fontsize=5.2, fontweight="bold", color=PAL["twin"])
    ax_b.text(0.95, 1.04, "6/8 (75%)\nat both gates", ha="center", va="bottom",
              fontsize=5.2, fontweight="bold", color=PAL["real"])

    h_p55 = plt.Line2D([0], [0], marker="o", ls="", ms=4.0, color=PAL["twin"], label="Pass ≥55%")
    h_p50 = plt.Line2D([0], [0], marker="o", ls="", ms=4.0, color=PAL["twin_lt"], mec=PAL["ink"], mew=0.4, label="50–55% (2)")
    h_ret = plt.Line2D([0], [0], marker="^", ls="", ms=4.3, color=PAL["stdp_off"], label="Below 50% (5)")
    h_sep = plt.Line2D([0], [0], marker="D", ls="", ms=4.0, color=PAL["real"], label="Cross-talk (1)")
    ax_b.legend(handles=[h_p55, h_p50, h_ret, h_sep], loc="lower right", fontsize=4.8, borderaxespad=0.12)

    ax_b.set_xlim(-0.46, 1.98)
    ax_b.set_xticks([0.0, 0.95])
    ax_b.set_xticklabels(["60 min\n(32 orgs)", "180 min expl.\n(8 orgs)"], fontsize=6.4)
    ax_b.set_ylim(0.14, 1.26)
    ax_b.set_yticks([0.2, 0.5, 0.8, 1.0])
    ax_b.set_ylabel("Weakest pathway (× frozen)")
    ax_b.set_title("End-of-session pathway retention", loc="left")
    clean_axes(ax_b)
    assert_points_in_bounds(ax_b, pts_bx, pts_by, "Fig2B")
    panel_label(ax_b, "B", x=-0.18, y=1.06)

    # Panel C: Stacked synaptic remodeling & inhibitory brake traces
    gs_c = gs[1, 0].subgridspec(2, 1, hspace=0.28)
    ax_c1 = fig.add_subplot(gs_c[0])
    ax_c2 = fig.add_subplot(gs_c[1], sharex=ax_c1)

    def traces_by_seed(rows: list[dict], kind: str) -> dict[int, list[dict]]:
        out = defaultdict(list)
        for r in rows:
            if r["kind"] == kind and r["phase"] == "task":
                out[int(r["seed"])].append(r)
        return out

    l60, u60 = traces_by_seed(tr60, "long"), traces_by_seed(tr60, "unstim")
    l180, u180 = traces_by_seed(tr180, "long"), traces_by_seed(tr180, "unstim")
    m60 = np.arange(1, 61, dtype=float)
    m180 = np.arange(1, 181, dtype=float)

    ee_60 = np.mean([[float(r["ee_gt10"]) * 100 for r in l60[s]] for s in sorted(l60)], axis=0)
    ei_60 = np.mean([[float(r["ei_gt10"]) * 100 for r in l60[s]] for s in sorted(l60)], axis=0)
    ee_u60 = np.mean([[float(r["ee_gt10"]) * 100 for r in u60[s]] for s in sorted(u60)], axis=0)
    ee_180 = np.mean([[float(r["ee_gt10"]) * 100 for r in l180[s]] for s in sorted(l180)], axis=0)
    ei_180 = np.mean([[float(r["ei_gt10"]) * 100 for r in l180[s]] for s in sorted(l180)], axis=0)

    ax_c1.axvline(60, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    ax_c1.plot(m180, ee_180, color=PAL["twin_lt"], lw=1.2, ls="--", label="Exc→Exc (180 m)")
    ax_c1.plot(m180, ei_180, color="#D8A7B8", lw=1.1, ls="--", label="Exc→Inh (180 m)")
    ax_c1.plot(m60, ee_60, color=PAL["twin"], lw=1.6, label="Exc→Exc (60 m)")
    ax_c1.plot(m60, ei_60, color=PAL["real"], lw=1.35, label="Exc→Inh (60 m)")
    ax_c1.plot(m60, ee_u60, color=PAL["dead"], lw=1.1, ls=":", label="Unstimulated")

    ax_c1.text(180, 6.9, "6.4% Exc→Exc\n5.3% Exc→Inh", ha="right", va="bottom", fontsize=4.8, color=PAL["ink"])
    ax_c1.set_ylim(0, 11.8)
    ax_c1.set_yticks([0, 4, 8])
    ax_c1.set_ylabel("Changed >10% (%)", fontsize=6.2)
    ax_c1.set_title("Remodeling & inhibitory brake", loc="left")
    clean_axes(ax_c1)
    ax_c1.legend(loc="upper left", fontsize=4.4, ncol=2, columnspacing=0.55, handlelength=1.15, borderaxespad=0.12)
    plt.setp(ax_c1.get_xticklabels(), visible=False)
    ax_c1.tick_params(axis="x", length=0)

    ax_c2.axvline(60, color=PAL["muted"], lw=0.75, ls="--", zorder=1)
    ax_c2.axhline(1.0, color=PAL["muted"], lw=0.7, ls=":", zorder=1)
    for sd in sorted(l60):
        ax_c2.plot(m60, [float(r["ie_ratio"]) for r in l60[sd]], color="#9EB5BC", lw=0.7, alpha=0.75, zorder=2)
    for sd, col, lbl in [(18, PAL["twin"], "Chip A (180 m)"), (19, PAL["real"], "Chip B (180 m)")]:
        ax_c2.plot(m180, [float(r["ie_ratio"]) for r in l180[sd]], color=col, lw=1.45, zorder=4, label=lbl)
        ax_c2.plot(m180, [float(r["ie_ratio"]) for r in u180[sd]], color=PAL["dead"], lw=0.9, ls=":", zorder=3,
                   label="Unstimulated" if sd == 18 else None)

    ax_c2.text(180, 1.044, "Late 20 m drift slows (2 chips)", ha="right", va="bottom", fontsize=4.8, color=PAL["ink"])
    ax_c2.set_xlim(0, 185)
    ax_c2.set_xticks([0, 30, 60, 90, 120, 150, 180])
    ax_c2.set_ylim(0.990, 1.062)
    ax_c2.set_yticks([1.00, 1.02, 1.04])
    ax_c2.set_xlabel("Stimulation time (min)")
    ax_c2.set_ylabel("Inh. brake (×)", fontsize=6.2)
    clean_axes(ax_c2)
    ax_c2.legend(loc="lower right", bbox_to_anchor=(1.0, 0.14), fontsize=4.6, ncol=2, columnspacing=0.55, handlelength=1.15)
    panel_label(ax_c1, "C", x=-0.16, y=1.18)

    # Panel D: Three-tier connectivity stability audit
    ax_d = fig.add_subplot(gs[1, 1])
    tiers = [
        ("Strict short-window\n(primary)", None, "0 qualifying (untestable)", PAL["dead"]),
        ("20 min full-window\n(60 m: 27 stim / 28 ctrl)", e60["t1_full_persist"]["frac_ratio"], "PASS", PAL["twin"]),
        ("20 min full-window\n(180 m: 7 stim / 8 ctrl)", e180["t1_full_persist"]["frac_ratio"], "PASS", PAL["twin_lt"]),
        ("Evoked map\n(60 m: 32 / 32)", e60["t1_evoked"]["frac_ratio"], "FAIL (2.8× local)", PAL["v1"]),
        ("Evoked map\n(180 m: 8 / 8)", e180["t1_evoked"]["frac_ratio"], "FAIL (5.9× local)", "#D97A65"),
    ]
    ys = np.arange(len(tiers))[::-1]
    ax_d.axvspan(0.0, 2.0, facecolor=PAL["twin_bg"], alpha=0.45, zorder=0)
    ax_d.axvline(1.0, color=PAL["muted"], lw=0.80, ls="--", zorder=1)
    ax_d.axvline(2.0, color=PAL["twin"], lw=0.85, ls=":", zorder=1)

    for yi, (lbl, fr, status, col) in zip(ys, tiers):
        if fr is None:
            ax_d.text(1.12, yi, status, va="center", ha="left", fontsize=5.2, style="italic", color=PAL["muted"])
        else:
            ax_d.barh(yi, fr, height=0.52, color=col, alpha=0.88, edgecolor="none", zorder=3)
            ax_d.text(fr + 0.08, yi, f"{fr:.2f}  [{status}]", va="center", ha="left",
                      fontsize=5.1, fontweight="bold", color=PAL["ink"] if "PASS" in status else PAL["v1"])

    ax_d.text(0.94, 4.65, "Parity (1.0)", ha="right", va="bottom", fontsize=4.9, color=PAL["muted"], fontweight="bold")
    ax_d.text(2.08, 4.65, "Pass limit (≤2.0)", ha="left", va="bottom", fontsize=4.9, color=PAL["twin"], fontweight="bold")

    ax_d.set_yticks(ys)
    ax_d.set_yticklabels([t[0] for t in tiers], fontsize=5.2)
    ax_d.set_xlim(0, 4.90)
    ax_d.set_xticks([0, 1, 2, 3, 4])
    ax_d.set_ylim(-0.55, 5.05)
    ax_d.set_xlabel("Link-change ratio (stimulated / control)")
    ax_d.set_title("Connectivity stability (all 3 checks)", loc="left")
    clean_axes(ax_d, grid_axis="x")
    panel_label(ax_d, "D", x=-0.42, y=1.06)

    save_fig(fig, "fig2_endurance_v4")


if __name__ == "__main__":
    main()
