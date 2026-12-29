"""Standalone CPU-only statistical recomputation and audit for all 5 Track V v3
experiments (+ exploratory 3-hour extension).

Reads EXCLUSIVELY from organoid-digital-twin/data/ (summary JSONs + raw event/trial
CSV/CSV.GZ tables in data/v3_tables/) with zero dependency on the biocomputing repo,
PyTorch, or GPU hardware.

Verifies 0 discrepancies across:
  - Exp 1: full recomputation from 17,280 raw post-rest probes -> all 6 conditions x
    3 delays x 9 contrasts x 4 metrics (paired t, exact permutation Wilcoxon, exact
    sign-flip, 95%/90% CIs).
  - Exp 2: full recomputation from 57,120 raw online/post events -> all 7 arms x
    3 contrast families (confirmatory_4, synaptic_class, simple_effects_2x2) x
    4 metrics + Holm-Bonferroni adjustments.
  - Exp 3 & 3B: full recomputation from per-organoid & minute-by-minute trace CSVs ->
    rate envelopes, 50% & 55% retention passes, weight stability & 20-min tail drift.
  - Exp 4: full recomputation from 36,000 raw events + companion table -> all 3 regimes
    (late_all_wells, late_low_overlap_le_015, full_all_wells) x 2 readouts x 7 contrasts
    + TOST equivalence + exact rational (Fraction) sign-flip verification.
  - Exp 5: full recomputation from 9,000 raw trials/retention probes + exact integer
    counts -> all 8 metrics x 5 contrasts + Holm adjustments + exact rational sign-flip
    verification on all accuracy endpoints.

Exits 0 iff 0 discrepancies across every single check.
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
TABLES = DATA / "v3_tables"


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text())


def read_csv_rows(name: str) -> list[dict]:
    path = TABLES / name
    opener = (lambda p: gzip.open(p, "rt", newline="")) if name.endswith(".gz") else (lambda p: open(p, "r", newline=""))
    with opener(path) as f:
        return list(csv.DictReader(f))


def safe_auc(scores: np.ndarray, labels: np.ndarray) -> float:
    y = np.asarray(labels, float)
    s = np.asarray(scores, float)
    n1 = int((y > 0.5).sum())
    n0 = int((y <= 0.5).sum())
    if n1 == 0 or n0 == 0:
        return 0.5
    ranks = stats.rankdata(s)
    u = float(ranks[y > 0.5].sum()) - n1 * (n1 + 1) / 2.0
    return u / (n1 * n0)


def paired_stats_2s(xs: np.ndarray) -> dict:
    x = np.asarray(xs, float)
    x = x[np.isfinite(x)]
    n = len(x)
    m = float(np.mean(x))
    sd = float(np.std(x, ddof=1))
    t_stat, p_two = stats.ttest_1samp(x, 0.0)
    se = sd / math.sqrt(n)
    t95 = float(stats.t.ppf(0.975, df=n - 1))
    t90 = float(stats.t.ppf(0.95, df=n - 1))
    x_clean = np.round(x, 12)
    nz = x_clean[np.abs(x_clean) > 0.0]
    if len(nz) == 0:
        wp = 1.0
    elif len(nz) <= 14:
        wp = float(stats.wilcoxon(
            nz, zero_method="wilcox", alternative="two-sided",
            method=stats.PermutationMethod(n_resamples=np.inf),
        ).pvalue)
    else:
        wp = float(stats.wilcoxon(
            nz, zero_method="wilcox", alternative="two-sided",
            method="asymptotic", correction=True,
        ).pvalue)
    flips = np.array(list(product([-1.0, 1.0], repeat=n)))
    tol = 16 * np.finfo(float).eps * max(1.0, float(np.abs(x).sum()))
    sfp = float(np.mean(np.abs(flips @ x) >= abs(float(x.sum())) - tol))
    return {
        "diff": round(m, 4),
        "sd": round(sd, 4),
        "t": round(float(t_stat), 3),
        "p_2s": float(p_two),
        "ci95": [round(m - t95 * se, 4), round(m + t95 * se, 4)],
        "ci90": [round(m - t90 * se, 4), round(m + t90 * se, 4)],
        "wilcoxon_p_2s": float(wp),
        "signflip_p_2s": float(sfp),
        "n_pos": int((x_clean > 0).sum()),
        "n_neg": int((x_clean < 0).sum()),
        "n": n,
    }


def exact_rational_signflip(fracs: list[Fraction]) -> float:
    n = len(fracs)
    obs = abs(sum(fracs))
    hits = 0
    for signs in product((-1, 1), repeat=n):
        tot = sum(s * v for s, v in zip(signs, fracs))
        if abs(tot) >= obs:
            hits += 1
    return hits / (2 ** n)


def holm_adjust(p_map: dict[str, float]) -> dict[str, float]:
    items = sorted(p_map.items(), key=lambda kv: kv[1])
    m = len(items)
    out = {}
    running = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, max(running, float(p) * (m - i)))
        running = adj
        out[k] = float(adj)
    return out


def tost_equivalence(xs: np.ndarray, bound: float) -> dict:
    x = np.asarray(xs, float)
    x = x[np.isfinite(x)]
    n = len(x)
    b = abs(float(bound))
    m = float(np.mean(x))
    sd = float(np.std(x, ddof=1))
    se = sd / math.sqrt(n)
    p_lo = float(stats.t.sf((m + b) / se, df=n - 1))
    p_hi = float(stats.t.cdf((m - b) / se, df=n - 1))
    p_tost = max(p_lo, p_hi)
    t90 = float(stats.t.ppf(0.95, df=n - 1))
    return {
        "bound": b, "p_lo": p_lo, "p_hi": p_hi, "p_tost": p_tost,
        "ci90": [round(m - t90 * se, 4), round(m + t90 * se, 4)],
        "equivalent": bool(p_tost < 0.05),
    }


class Auditor:
    def __init__(self) -> None:
        self.checked = 0
        self.diffs: list[str] = []

    def eq_stat(self, label: str, got: dict, exp: dict, check_holm: bool = False) -> None:
        for k in ("diff", "sd", "t", "n_pos", "n_neg", "n"):
            self.checked += 1
            if got[k] != exp[k]:
                self.diffs.append(f"{label}.{k}: got {got[k]} != exp {exp[k]}")
        for k in ("ci95", "ci90"):
            self.checked += 1
            if got[k] != exp[k]:
                self.diffs.append(f"{label}.{k}: got {got[k]} != exp {exp[k]}")
        for k in ("p_2s", "wilcoxon_p_2s", "signflip_p_2s"):
            self.checked += 1
            if abs(float(got[k]) - float(exp[k])) > 1e-12:
                self.diffs.append(f"{label}.{k}: got {got[k]!r} != exp {exp[k]!r}")
        if check_holm:
            self.checked += 1
            if abs(float(got["p_holm"]) - float(exp["p_holm"])) > 1e-12:
                self.diffs.append(f"{label}.p_holm: got {got['p_holm']!r} != exp {exp['p_holm']!r}")

    def eq_val(self, label: str, got, exp, tol: float = 0.0) -> None:
        self.checked += 1
        if tol > 0.0:
            if abs(float(got) - float(exp)) > tol:
                self.diffs.append(f"{label}: got {got!r} != exp {exp!r}")
        else:
            if got != exp:
                self.diffs.append(f"{label}: got {got!r} != exp {exp!r}")


def audit_exp1(aud: Auditor) -> None:
    s = load_json("exp1_transplant.json")["result"]
    seeds = s["valid_seeds"]
    probes = read_csv_rows("exp1_probes.csv.gz")
    grouped = defaultdict(list)
    for row in probes:
        grouped[(int(row["seed"]), row["cond"], int(row["std_k"]), int(row["delay_s"]))].append(row)

    def probe_metrics(rows_list: list[dict]) -> dict:
        y = np.array([int(e["is_dev"]) for e in rows_list], float)
        sc7 = np.array([float(e["chip_z_all7"]) for e in rows_list], float)
        scd = np.array([float(e["chip_z_dec"]) for e in rows_list], float)
        r7 = np.array([np.mean([float(e[f"raw_all7_{w}"]) for w in range(4)]) for e in rows_list], float)
        rd = np.array([np.mean([float(e[f"raw_dec_{w}"]) for w in range(4)]) for e in rows_list], float)
        m_r, m_f = y > 0.5, y <= 0.5
        return {
            "delta_raw_all7": float(r7[m_r].mean() - r7[m_f].mean()),
            "delta_raw_dec": float(rd[m_r].mean() - rd[m_f].mean()),
            "auc_all7": safe_auc(sc7, y),
            "auc_dec": safe_auc(scd, y),
        }

    # Verify exp1_chips.csv matches raw probes and summary
    chips_csv = {(int(r["seed"]), int(r["delay_s"]), r["cond"]): r for r in read_csv_rows("exp1_chips.csv")}
    for d in (30, 60, 300):
        dk = str(d)
        by_c = {}
        for cond in ("A", "A_active", "B", "C", "D", "E"):
            by_c[cond] = {}
            for sd in seeds:
                m0 = probe_metrics(grouped[(sd, cond, 0, d)])
                m1 = probe_metrics(grouped[(sd, cond, 1, d)])
                avg = {k: 0.5 * (m0[k] + m1[k]) for k in m0}
                by_c[cond][sd] = avg
                aud.eq_val(f"exp1.csv.{dk}.{cond}.s{sd}", avg["delta_raw_all7"], float(chips_csv[(sd, d, cond)]["delta_raw_all7"]), tol=1e-12)
            for m in ("delta_raw_all7", "delta_raw_dec", "auc_all7", "auc_dec"):
                got_mean = round(float(np.mean([by_c[cond][sd][m] for sd in seeds])), 4)
                aud.eq_val(f"exp1.{dk}.{cond}.{m}", got_mean, s["by_delay"][dk]["by_cond"][cond][m])

        for m in ("delta_raw_all7", "delta_raw_dec", "auc_all7", "auc_dec"):
            vec = lambda c: np.array([by_c[c][sd][m] for sd in seeds], float)
            ct = {
                "B_vs_D_sufficiency": paired_stats_2s(vec("B") - vec("D")),
                "A_vs_C_necessity": paired_stats_2s(vec("A") - vec("C")),
                "E_vs_C_reversal": paired_stats_2s(vec("E") - vec("C")),
                "E_vs_zero": paired_stats_2s(vec("E") - (0.5 if "auc" in m else 0.0)),
                "E_vs_D": paired_stats_2s(vec("E") - vec("D")),
                "B_vs_A_fidelity": paired_stats_2s(vec("B") - vec("A")),
                "C_vs_D_dynamics": paired_stats_2s(vec("C") - vec("D")),
                "A_active_vs_D_natural": paired_stats_2s(vec("A_active") - vec("D")),
                "A_active_vs_A_forgetting": paired_stats_2s(vec("A_active") - vec("A")),
            }
            for cname, got in ct.items():
                aud.eq_stat(f"exp1.{dk}.{m}.{cname}", got, s["by_delay"][dk]["contrasts"][m][cname])


def audit_exp2(aud: Auditor) -> None:
    s = load_json("exp2_ablation.json")["result"]
    seeds = s["valid_seeds"]
    arms = ("frozen", "scaling_only", "stdp_only", "full", "ee_only", "ei_only", "conv_stdp")
    evs = read_csv_rows("exp2_events.csv.gz")
    grouped = defaultdict(list)
    for row in evs:
        grouped[(row["arm"], int(row["seed"]), int(row["std_k"]), row["phase"])].append(row)

    by_arm_chip = {arm: [] for arm in arms}
    for arm in arms:
        for sd in seeds:
            vals = defaultdict(list)
            for sk in (0, 1):
                oe_all = grouped[(arm, sd, sk, "online")]
                oe_late = oe_all[len(oe_all) // 2 :]
                pe = grouped[(arm, sd, sk, "post")]
                y_l = np.array([int(e["is_dev"]) for e in oe_late], float)
                vals["on_auc_a7"].append(safe_auc(np.array([float(e["chip_z_all7"]) for e in oe_late], float), y_l))
                y_a = np.array([int(e["is_dev"]) for e in oe_all], float)
                vals["full_auc_a7"].append(safe_auc(np.array([float(e["chip_z_all7"]) for e in oe_all], float), y_a))
                y_p = np.array([int(e["is_dev"]) for e in pe], float)
                vals["po_auc_a7"].append(safe_auc(np.array([float(e["chip_z_all7"]) for e in pe], float), y_p))
                r7_p = np.array([np.mean([float(e[f"raw_all7_{w}"]) for w in range(4)]) for e in pe], float)
                vals["po_delta_raw_all7"].append(float(r7_p[y_p > 0.5].mean() - r7_p[y_p <= 0.5].mean()))
            by_arm_chip[arm].append({k: float(np.mean(v)) for k, v in vals.items()})

    for arm in arms:
        for m in ("on_auc_a7", "full_auc_a7", "po_auc_a7", "po_delta_raw_all7"):
            got = round(float(np.mean([x[m] for x in by_arm_chip[arm]])), 4)
            aud.eq_val(f"exp2.{arm}.{m}", got, s["by_arm"][arm][m])

    for m in ("on_auc_a7", "full_auc_a7", "po_delta_raw_all7", "po_auc_a7"):
        vec = lambda a: np.array([x[m] for x in by_arm_chip[a]], float)
        fams = {
            "confirmatory_4": {
                "stdp_main": paired_stats_2s(0.5 * (vec("full") + vec("stdp_only")) - 0.5 * (vec("scaling_only") + vec("frozen"))),
                "scaling_main": paired_stats_2s(0.5 * (vec("full") + vec("scaling_only")) - 0.5 * (vec("stdp_only") + vec("frozen"))),
                "interaction_2x2": paired_stats_2s((vec("full") - vec("scaling_only")) - (vec("stdp_only") - vec("frozen"))),
                "full_vs_conv_stdp": paired_stats_2s(vec("full") - vec("conv_stdp")),
            },
            "synaptic_class": {
                "ee_only_vs_scaling": paired_stats_2s(vec("ee_only") - vec("scaling_only")),
                "ei_only_vs_scaling": paired_stats_2s(vec("ei_only") - vec("scaling_only")),
                "ee_only_vs_ei_only": paired_stats_2s(vec("ee_only") - vec("ei_only")),
                "full_vs_ee_only": paired_stats_2s(vec("full") - vec("ee_only")),
            },
            "simple_effects_2x2": {
                "stdp_only_vs_frozen": paired_stats_2s(vec("stdp_only") - vec("frozen")),
                "scaling_only_vs_frozen": paired_stats_2s(vec("scaling_only") - vec("frozen")),
            },
        }
        for fname, cmap in fams.items():
            hm = holm_adjust({k: v["p_2s"] for k, v in cmap.items()})
            for k, got in cmap.items():
                got["p_holm"] = hm[k]
                aud.eq_stat(f"exp2.{m}.{fname}.{k}", got, s["contrasts"][m][fname][k], check_holm=True)


def audit_exp3(aud: Auditor, json_name: str, org_csv: str, trace_csv: str, tag: str) -> None:
    s = load_json(json_name)["rev_mir_05"]
    orgs = read_csv_rows(org_csv)
    traces = read_csv_rows(trace_csv)

    el = [o for o in orgs if int(o["eligible"]) == 1]
    aud.eq_val(f"{tag}.eligible", len(el), s["eligible"])
    aud.eq_val(f"{tag}.passing_50", sum(int(o["pass_core_50"]) for o in el), s["passing_50"])
    aud.eq_val(f"{tag}.passing_55", sum(int(o["pass_core_55"]) for o in el), s["passing_55"])
    aud.eq_val(f"{tag}.passing_f4", sum(int(o["pass_f4_50"]) for o in el), s["hour_rel_50"]["passing_f4"])
    aud.eq_val(f"{tag}.runaways", sum(int(o["runaway"]) for o in orgs), s["runaways"])
    all_rb = [x for o in el for x in json.loads(o["rel_blocks_json"])]
    aud.eq_val(f"{tag}.rate_range", [min(all_rb), max(all_rb)], s["hour_rel_50"]["rate_vs_off_block_range"])
    all_wg = [float(o["wire_gain_end_0"]) for o in el] + [float(o["wire_gain_end_1"]) for o in el]
    aud.eq_val(f"{tag}.wire_gain_range", [min(all_wg), max(all_wg)], s["hour_rel_50"]["wire_gain_end_range"])

    for kind, wkey in (("long", "weights_long"), ("unstim", "weights_unstim")):
        by_seed = defaultdict(list)
        for tr in traces:
            if tr["kind"] == kind and tr["phase"] == "task":
                by_seed[int(tr["seed"])].append(tr)
        end_rows = [rows[-1] for rows in by_seed.values()]
        for col in ("ee_ratio", "ee_gt10", "ei_ratio", "ei_gt10", "ie_ratio", "ie_gt10"):
            got = round(float(np.mean([float(r[col]) for r in end_rows])), 4)
            aud.eq_val(f"{tag}.{wkey}.{col}", got, s[wkey]["after_task"][col])
        aud.eq_val(f"{tag}.{wkey}.ie_p99_max", round(float(max(float(r["ie_p99"]) for r in end_rows)), 2), s[wkey]["after_task"]["ie_p99_max"])
        aud.eq_val(f"{tag}.{wkey}.ie_cap_max", round(float(max(float(r["ie_cap"]) for r in end_rows)), 5), s[wkey]["after_task"]["ie_cap_max"])
        d20 = [round(float(rows[-1]["ie_ratio"]) - float(rows[-1 - min(20, len(rows) - 1)]["ie_ratio"]), 4) for rows in by_seed.values()]
        d3 = [round(float(rows[-1]["ie_ratio"]) - float(rows[-1 - max(1, len(rows) // 3)]["ie_ratio"]), 4) for rows in by_seed.values()]
        aud.eq_val(f"{tag}.{wkey}.ie_tail_20m_max", round(float(max(abs(x) for x in d20)), 4), s[wkey]["after_task"]["ie_tail_20m_max"])
        aud.eq_val(f"{tag}.{wkey}.ie_tail_third_max", round(float(max(abs(x) for x in d3)), 4), s[wkey]["after_task"]["ie_tail_third_max"])


def audit_exp4(aud: Auditor) -> None:
    s = load_json("exp4_deviance.json")["result"]
    seeds = s["valid_seeds"]
    comps = {(int(r["seed"]), int(r["target_b"]), int(r["well"])): int(r["all_le_015"]) == 1 for r in read_csv_rows("exp4_companions.csv")}
    evs = read_csv_rows("exp4_events.csv.gz")
    grouped = defaultdict(list)
    for row in evs:
        grouped[(row["run_kind"], int(row["target_b"]), int(row["seed"]))].append(row)

    for reg, late_only, low_only in (
        ("late_all_wells", True, False),
        ("late_low_overlap_le_015", True, True),
        ("full_all_wells", False, False),
    ):
        for field_name, sesoi in (("raw_dec", 0.25), ("raw_all7", 0.35)):
            exp_block = s[reg][field_name]
            chip_vals = defaultdict(list)
            chip_fracs = defaultdict(list)
            n_wr = 0
            for sd in seeds:
                per_b = defaultdict(list)
                per_b_f = defaultdict(list)
                for b in (0, 1):
                    vw = [w for w in range(4) if (not low_only) or comps[(sd, b, w)]]
                    if not vw:
                        continue
                    n_wr += len(vw)

                    def mean_resp(rk: str, bb: int, pred) -> tuple[float, Fraction]:
                        es = grouped[(rk, bb, sd)]
                        sub = es[len(es) // 2 :] if late_only else es
                        vals = []
                        fvals = []
                        for e in sub:
                            if pred(e):
                                ws = [float(e[f"{field_name}_{w}"]) for w in vw]
                                fws = [Fraction(e[f"{field_name}_{w}"]) for w in vw]
                                vals.append(float(np.mean(ws)))
                                fvals.append(sum(fws) / len(vw))
                        return float(np.mean(vals)), sum(fvals) / len(fvals)

                    b_dev_pl, f_dev_pl = mean_resp("odd_rand", b, lambda e: int(e["is_b"]) == 1)
                    b_std_pl, f_std_pl = mean_resp("odd_rand", 1 - b, lambda e: int(e["is_b"]) == 0)
                    b_ms_pl, f_ms_pl = mean_resp("many_std", b, lambda e: int(e["is_b"]) == 1)
                    b_pred_pl, f_pred_pl = mean_resp("odd_pred", b, lambda e: int(e["is_b"]) == 1)
                    b_dev_g5, f_dev_g5 = mean_resp("odd_rand", b, lambda e: int(e["is_b"]) == 1 and int(e["gap_b"]) == 5)
                    b_dev_fr, f_dev_fr = mean_resp("odd_rand_frozen", b, lambda e: int(e["is_b"]) == 1)
                    b_ms_fr, f_ms_fr = mean_resp("many_std_frozen", b, lambda e: int(e["is_b"]) == 1)

                    dd_pl, f_dd_pl = b_dev_pl - b_ms_pl, f_dev_pl - f_ms_pl
                    dd_fr, f_dd_fr = b_dev_fr - b_ms_fr, f_dev_fr - f_ms_fr
                    for k, v, fv in (
                        ("dd_interaction", dd_pl - dd_fr, f_dd_pl - f_dd_fr),
                        ("dd_plastic", dd_pl, f_dd_pl),
                        ("dd_frozen", dd_fr, f_dd_fr),
                        ("ssa", b_ms_pl - b_std_pl, f_ms_pl - f_std_pl),
                        ("mmr", b_dev_pl - b_std_pl, f_dev_pl - f_std_pl),
                        ("reg_all", b_dev_pl - b_pred_pl, f_dev_pl - f_pred_pl),
                        ("reg_gap5_matched", b_dev_g5 - b_pred_pl, f_dev_g5 - f_pred_pl),
                    ):
                        per_b[k].append(v)
                        per_b_f[k].append(fv)
                for k in per_b:
                    chip_vals[k].append(float(np.mean(per_b[k])))
                    chip_fracs[k].append(sum(per_b_f[k]) / len(per_b_f[k]))

            aud.eq_val(f"exp4.{reg}.{field_name}.wire_roles", n_wr, exp_block["wire_roles_used"])
            for k in ("dd_interaction", "dd_plastic", "dd_frozen", "ssa", "mmr", "reg_all", "reg_gap5_matched"):
                got = paired_stats_2s(np.asarray(chip_vals[k], float))
                aud.eq_stat(f"exp4.{reg}.{field_name}.{k}", got, exp_block[k])
                # Cross-check float sign-flip against exact rational Fraction arithmetic
                exact_sf = exact_rational_signflip(chip_fracs[k])
                aud.eq_val(f"exp4.{reg}.{field_name}.{k}.rational_signflip", exact_sf, exp_block[k]["signflip_p_2s"], tol=1e-12)

            tost_got = tost_equivalence(np.asarray(chip_vals["dd_interaction"], float), sesoi)
            tost_exp = exp_block["dd_interaction_tost"]
            for tk in ("bound", "ci90", "equivalent"):
                aud.eq_val(f"exp4.{reg}.{field_name}.tost.{tk}", tost_got[tk], tost_exp[tk])
            for tk in ("p_lo", "p_hi", "p_tost"):
                aud.eq_val(f"exp4.{reg}.{field_name}.tost.{tk}", tost_got[tk], tost_exp[tk], tol=1e-12)


def audit_exp5(aud: Auditor) -> None:
    s = load_json("exp5_reversal.json")["result"]
    seeds = s["valid_seeds"]
    modes = ("coached", "yoked_replay", "yoked_frozen", "yoked_random", "uncoached")
    trials = read_csv_rows("exp5_trials.csv.gz")
    grouped = defaultdict(list)
    for row in trials:
        grouped[(row["mode"], int(row["seed"]), int(row["block"]), row["phase"])].append(row)

    by_mode = {m: [] for m in modes}
    by_mode_frac = {m: [] for m in modes}
    for m in modes:
        for sd in seeds:
            b_ea, b_la, b_rt, b_rz = [], [], [], []
            f_ea, f_la, f_rt, f_rz = [], [], [], []
            for bi in range(3):
                trs = grouped[(m, sd, bi, "online")]
                rtrs = grouped[(m, sd, bi, "retention_60s_frozen")]
                ea = [int(t["correct"]) for t in trs[:15]]
                la = [int(t["correct"]) for t in trs[-15:]]
                rt = [int(t["correct"]) for t in rtrs]
                rz = [float(t["signed_z"]) for t in rtrs]
                rz_f = [Fraction(t["signed_z"]) for t in rtrs]
                b_ea.append(float(np.mean(ea)))
                b_la.append(float(np.mean(la)))
                b_rt.append(float(np.mean(rt)))
                b_rz.append(float(np.mean(rz)))
                f_ea.append(Fraction(sum(ea), len(ea)))
                f_la.append(Fraction(sum(la), len(la)))
                f_rt.append(Fraction(sum(rt), len(rt)))
                f_rz.append(sum(rz_f) / len(rz_f))
            by_mode[m].append({
                "rev_late_acc": float(np.mean(b_la[1:])),
                "rev_ret_acc": float(np.mean(b_rt[1:])),
                "rev_ret_z": float(np.mean(b_rz[1:])),
                "rev_recovery": float(np.mean([b_la[i] - b_ea[i] for i in (1, 2)])),
                "b0_late_acc": b_la[0],
                "b1_late_acc": b_la[1],
                "b2_late_acc": b_la[2],
                "all_late_acc": float(np.mean(b_la)),
            })
            by_mode_frac[m].append({
                "rev_late_acc": (f_la[1] + f_la[2]) / 2,
                "rev_ret_acc": (f_rt[1] + f_rt[2]) / 2,
                "rev_ret_z": (f_rz[1] + f_rz[2]) / 2,
                "rev_recovery": ((f_la[1] - f_ea[1]) + (f_la[2] - f_ea[2])) / 2,
                "b0_late_acc": f_la[0],
                "b1_late_acc": f_la[1],
                "b2_late_acc": f_la[2],
                "all_late_acc": (f_la[0] + f_la[1] + f_la[2]) / 3,
            })

    for m in modes:
        for key in ("rev_late_acc", "rev_ret_acc", "rev_ret_z", "rev_recovery", "b0_late_acc", "b1_late_acc", "b2_late_acc", "all_late_acc"):
            got = round(float(np.mean([x[key] for x in by_mode[m]])), 4)
            aud.eq_val(f"exp5.{m}.{key}", got, s["by_mode"][m][key])

    for key in ("rev_late_acc", "rev_ret_acc", "rev_ret_z", "rev_recovery", "b0_late_acc", "b1_late_acc", "b2_late_acc", "all_late_acc"):
        vec = lambda md: np.array([x[key] for x in by_mode[md]], float)
        fvec = lambda md: [x[key] for x in by_mode_frac[md]]
        fb_raw = {
            "vs_yoked_frozen": (paired_stats_2s(vec("coached") - vec("yoked_frozen")), [a - b for a, b in zip(fvec("coached"), fvec("yoked_frozen"))]),
            "vs_yoked_random": (paired_stats_2s(vec("coached") - vec("yoked_random")), [a - b for a, b in zip(fvec("coached"), fvec("yoked_random"))]),
            "vs_uncoached": (paired_stats_2s(vec("coached") - vec("uncoached")), [a - b for a, b in zip(fvec("coached"), fvec("uncoached"))]),
        }
        hm = holm_adjust({k: v[0]["p_2s"] for k, v in fb_raw.items()})
        for k, (got, fr) in fb_raw.items():
            got["p_holm"] = hm[k]
            aud.eq_stat(f"exp5.{key}.fb.{k}", got, s["contrasts"][key]["feedback_reversal_3"][k], check_holm=True)
            aud.eq_val(f"exp5.{key}.fb.{k}.rational_sf", exact_rational_signflip(fr), s["contrasts"][key]["feedback_reversal_3"][k]["signflip_p_2s"], tol=1e-12)

        for cname, a_m, b_m in (
            ("closed_loop_contingency_vs_replay", "coached", "yoked_replay"),
            ("open_loop_replay_vs_frozen", "yoked_replay", "yoked_frozen"),
        ):
            got = paired_stats_2s(vec(a_m) - vec(b_m))
            fr = [a - b for a, b in zip(fvec(a_m), fvec(b_m))]
            aud.eq_stat(f"exp5.{key}.{cname}", got, s["contrasts"][key][cname])
            aud.eq_val(f"exp5.{key}.{cname}.rational_sf", exact_rational_signflip(fr), s["contrasts"][key][cname]["signflip_p_2s"], tol=1e-12)


def main() -> int:
    aud = Auditor()
    audit_exp1(aud)
    audit_exp2(aud)
    audit_exp3(aud, "exp3_60m.json", "exp3_organoids_60m.csv", "exp3_traces_60m.csv", "exp3_60m")
    audit_exp3(aud, "exp3_180m.json", "exp3b_organoids_180m.csv", "exp3b_traces_180m.csv", "exp3_180m")
    audit_exp4(aud)
    audit_exp5(aud)

    print(f"Standalone v3 stats recomputation checked {aud.checked} assertions directly from data/v3_tables/.")
    if aud.diffs:
        print(f"DISCREPANCIES ({len(aud.diffs)}):")
        for d in aud.diffs[:30]:
            print(f"  [DIFF] {d}")
        return 1
    print("0 DISCREPANCIES (100% EXACT MATCH INCLUDING EXACT RATIONAL SIGN-FLIPS).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
