"""Automated Paper v4 truth, integrity, provenance & readability audit.

Verifies every quantitative claim in paper/main.tex, paper/supp.tex, and generated
LaTeX tables against the frozen JSON snapshots in data/, checks zero internal repo
jargon leaks into narrative prose, verifies zero p = 0.0 underflow, confirms all
SHA-256 hashes in v3_manifest.json, and checks zero confidential wetware files.

Exits 0 iff 100% of assertions pass.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PAPER = ROOT / "paper"


def load(name: str):
    return json.loads((DATA / name).read_text())


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    main_tex = (PAPER / "main.tex").read_text()
    supp_tex = (PAPER / "supp.tex").read_text()
    t_s1 = (PAPER / "table_s1_ledger.tex").read_text()
    t_s2 = (PAPER / "table_s2_fs437.tex").read_text()
    t_s4 = (PAPER / "table_s4_card19.tex").read_text()
    t_s5 = (PAPER / "table_s5_deviations.tex").read_text()
    t_s6 = (PAPER / "table_s6_v3_stats.tex").read_text()
    all_tex = "\n".join([main_tex, supp_tex, t_s1, t_s2, t_s4, t_s5, t_s6])

    # Isolate narrative main text (Abstract + Intro + Results + Discussion, strictly before Methods)
    prose_before_methods = main_tex.split(r"\section{Methods}")[0]

    checks: list[tuple[str, bool, str]] = []

    def check(label: str, cond: bool, detail: str = "") -> None:
        checks.append((label, bool(cond), detail))

    def has_in(text: str, needle: str, label: str) -> None:
        check(label, needle in text, f"expected '{needle}'")

    # ------------------------------------------------------------------
    # 1. Zero repo-jargon leaks in Abstract / Intro / Results / Discussion
    # ------------------------------------------------------------------
    jargon_tokens = [
        "b2_a6_mid", "rev_mir_05", "fs8_v2", "V-exp1", "V-exp2", "V-exp3", "V-exp4", "V-exp5",
        "V-app2-confirm", "V-app1-confirm", "V-tier1-b2", "V-app4a", "V-app4b",
        "on_auc_a7", "po_auc_a7", "delta_raw_all7", "ret_z_shift", "legacy_bar_065",
        "gpu_20k", "knees_0.45", "payload_20kg", "fs369", "fs437",
        "2A_primary_and_stdp", "1A_confirmed", "ee_gt10", "ie_ratio", "thin-targets",
        "stand_push", "t1_strict", "t1_full_persist", "t1_evoked", "v1 base",
        "stdp_only", "ee_only", "ei_only", "conv_stdp", "scaling_only",
        "yoked_replay", "yoked_frozen", "yoked_random", "s18-29", "s18--29",
    ]
    for tok in jargon_tokens:
        escaped = tok.replace("_", "\\_")
        check(f"no_jargon_in_prose_{tok}",
              (tok not in prose_before_methods) and (escaped not in prose_before_methods),
              f"internal repo token '{tok}' leaked into main narrative prose")

    # ------------------------------------------------------------------
    # 2. Zero p = 0.0 underflow & mandatory scientific guardrails
    # ------------------------------------------------------------------
    p_zero_re = re.compile(r"p(?:_\{?[^}=\s]*\}?)?\s*=\s*0\.0+(?:\b|[^0-9])")
    check("zero_p_underflow_all_tex", p_zero_re.search(all_tex) is None, "found p = 0.0 underflow in LaTeX")

    low_main = main_tex.lower()
    check("no_hype_independently_validated", "independently validated digital twin" not in low_main, "overclaimed validation")
    check("no_hype_first_of_its_kind", "first of its kind" not in low_main, "overclaimed priority")
    check("no_hype_publicly_preregistered", "publicly pre-registered" not in low_main, "overclaimed public prereg")
    check("no_multi_hour_overclaim", "multi-hour" not in low_main and "multi-hour" not in supp_tex.lower(), "must say hour-long / 3-hour exploratory")
    check("no_83_17_decomp", re.search(r"(?<![0-9.])(?:83|17)\\%", main_tex) is None, "order-dependent 83/17 shares must stay removed")
    check("no_erased_completely", "erased preference completely" not in low_main, "must not claim complete erasure")
    check("no_zero_saturated_synapses", "zero saturated synapses" not in low_main, "must report measured near-cap I->E precision")
    check("no_frozen_synaptic_trace", "frozen synaptic trace" not in low_main, "must say retained preference with plasticity disabled")
    check("no_matches_replay_overclaim", "just as well" not in low_main and "just as strongly" not in low_main, "must not imply equivalence with replay")
    check("honest_calibrated_phrase", "population-level biophysical digital twin calibrated to" in low_main, "missing calibrated phrase")
    check("honest_local_commits", all(c in main_tex for c in ("2ad8bfe", "98a28a7", "d03b651")) and "without an external public timestamp" in supp_tex,
          "must cite frozen commits 2ad8bfe, 98a28a7, d03b651 in main.tex and disclose local-commit timestamping in supp.tex")
    check("honest_no_asymptotic_overclaim",
          "asymptotic convergence not established" in low_main and "cannot prove asymptotic convergence" in low_main,
          "must note 2-chip 180m cannot establish asymptotic convergence")
    check("honest_not_exclusively_synaptic",
          "exclusively synaptic" in low_main and "without claiming" in low_main,
          "must avoid claiming all memory is exclusively synaptic")
    check("honest_exp4_narrow_conclusion",
          "smaller effects cannot be ruled out" in low_main and "inconclusive" in low_main,
          "must narrow Exp 4 conclusion and mark gap-5 regularity inconclusive")
    abs_block = main_tex.split(r"\begin{editorialbox}{Abstract}")[1].split(r"\end{editorialbox}")[0]
    abs_words = len(abs_block.split())
    check("abstract_concise_and_readable", abs_words <= 250 and "p =" not in abs_block and "p <" not in abs_block,
          f"Abstract should be concise & readable without inline p-value walls (got {abs_words} words)")
    check("key_terms_box_present", "Key Terms at a Glance" in main_tex, "missing Key Terms box")
    check("honest_exp5_contingency_and_timing",
          "24.0000~s" in main_tex and "24.0045~s" in main_tex and "4.5" in main_tex and "equivalence between" in low_main,
          "must disclose Exp 5 +4.5 ms timing and non-equivalence between coached and yoked replay")
    check("honest_pharmacological_caveat", "do not map one-to-one onto pharmacological receptor blockers" in low_main,
          "must distinguish computational ablations from pharmacological blockers")
    check("ai_and_cyclotron_disclosures",
          "AI Assistance Disclosure" in main_tex and "cyclotron" in main_tex and "policy.onnx" in main_tex,
          "missing AI or cyclotron disclosure")

    # ------------------------------------------------------------------
    # 3. Calibration & legacy baselines
    # ------------------------------------------------------------------
    card = load("card.json")
    s2ab = load("stage2ab_bracket.json")
    s2c = load("stage2c_holdout.json")
    fs437 = load("fs437_summary.json")
    check("card_scores_18_17_16",
          (s2ab["cards"]["b2_a6_mid"]["seed0"]["inside"],
           s2ab["cards"]["b2_a6_mid"]["seed1"]["inside"],
           s2c["holdout_cards"]["pooled_unseen"]["inside"]) == (18, 17, 16), "card scores mismatch")
    check("tum_9_and_fs437_1", s2c["tum_standalone"]["all_in"] == 9 and fs437["in_fs437_count"] == 1, "cohort counts mismatch")
    for tok in ["6 of 13", "18/19", "17/19", "16/19", "9/9", "2/8", "1/9"]:
        has_in(main_tex, tok, f"main_calib_{tok}")
    for tok in ["0.604", "0.879", "467"]:
        has_in(t_s4, tok, f"table_s4_calib_{tok}")

    # ------------------------------------------------------------------
    # 4. Exp 3 (60m) & Exploratory Exp 3B (180m)
    # ------------------------------------------------------------------
    e60 = load("exp3_60m.json")["rev_mir_05"]
    e180 = load("exp3_180m.json")["rev_mir_05"]
    check("exp3_60m_gates",
          e60["pass"] is True and e60["runaways"] == 0 and e60["eligible"] == 32
          and e60["passing_50"] == 26 and e60["passing_55"] == 24
          and e60["hour_rel_50"]["rate_vs_off_block_range"] == [0.828, 1.064]
          and e60["t1_strict"]["tested"] is False
          and e60["t1_full_persist"]["pass"] is True and e60["t1_full_persist"]["organoids"] == [27, 28]
          and e60["t1_evoked"]["pass"] is False and e60["t1_evoked"]["organoids"] == [32, 32],
          "exp3 60m mismatch")
    check("exp3_180m_gates",
          e180["pass"] is True and e180["exploratory"] is True and e180["runaways"] == 0
          and e180["eligible"] == 8 and e180["passing_50"] == 6 and e180["passing_55"] == 6
          and e180["hour_rel_50"]["rate_vs_off_block_range"] == [0.786, 1.029]
          and e180["t1_full_persist"]["organoids"] == [7, 8]
          and e180["t1_evoked"]["pass"] is False,
          "exp3 180m mismatch")
    for tok in ["26/32", "27/32", "81.3\\%", "24/32", "75.0\\%", "5 retention", "1 separation", "2.908", "2.482", "0.00000", "0.00001", "0.00002",
                "0.828", "1.064", "5.90\\%", "4.84\\%", "0.9933", "1.0268", "0.0065",
                "0.786", "1.029", "6/8", "6.43\\%", "5.25\\%", "1.0374", "+0.0051", "+0.0062", "+0.0001", "+0.0012",
                "27 stimulated and 28 unstimulated", "7 stimulated and 8 unstimulated", "0.506", "0.408", "2.049", "2.752", "2.818", "5.923"]:
        has_in(main_tex, tok, f"main_exp3_{tok}")

    # ------------------------------------------------------------------
    # 5. Exp 1: Causal synaptic memory transplantation
    # ------------------------------------------------------------------
    e1 = load("exp1_transplant.json")["result"]
    c60 = e1["by_delay"]["60"]["by_cond"]
    ct60 = e1["by_delay"]["60"]["contrasts"]["delta_raw_all7"]
    check("exp1_pass_5of5",
          e1["causal_memory_pass"] is True and e1["runaways"] == 0 and e1["n_chips_used"] == 12
          and all(e1["components"].values())
          and c60["A"]["delta_raw_all7"] == 0.8307 and c60["B"]["delta_raw_all7"] == 0.9141
          and c60["E"]["delta_raw_all7"] == -1.1
          and ct60["B_vs_D_sufficiency"]["n_pos"] == 12 and ct60["A_vs_C_necessity"]["n_pos"] == 12
          and ct60["E_vs_C_reversal"]["n_pos"] == 0 and ct60["A_active_vs_D_natural"]["n_pos"] == 12,
          "exp1 mismatch")
    e300_auc_lt = sum(x < 0.5 for x in e1["by_delay"]["300"]["by_cond"]["E"]["per_chip_auc_all7"])
    check("exp1_300s_auc_11_of_12", e300_auc_lt == 11, f"expected 11/12 <0.5 at 300s, got {e300_auc_lt}")
    for tok in ["+0.8307", "+0.8812", "+0.9141", "-0.0875", "-0.2198", "-1.1000",
                "+1.1339", "+0.9182", "1.23\\times 10^{-4}", "1.79\\times 10^{-5}", "5.02\\times 10^{-5}",
                "+1.0542", "+1.0224", "+0.8380", "-1.1036", "11/12", "-0.2161", "-0.1604", "-0.2042"]:
        has_in(main_tex, tok, f"main_exp1_{tok}")
    for tok in ["-1.0125", "+1.1010", "+0.0833", "+0.1323", "+0.0505", "1.89\\times 10^{-5}", "-0.2161", "-0.1604", "-0.2042"]:
        has_in(t_s6, tok, f"table_s6_exp1_{tok}")

    # ------------------------------------------------------------------
    # 6. Exp 2: 7-arm mechanistic ablation
    # ------------------------------------------------------------------
    e2 = load("exp2_ablation.json")["result"]
    ba2 = e2["by_arm"]
    ct2 = e2["contrasts"]["on_auc_a7"]
    check("exp2_immutability_and_values",
          e2["all_immutability_ok"] is True and e2["n_chips_used"] == 12
          and ba2["ee_only"]["on_auc_a7"] == 0.7029 and ba2["full"]["on_auc_a7"] == 0.6315
          and ba2["stdp_only"]["on_auc_a7"] == 0.6245 and ba2["scaling_only"]["on_auc_a7"] == 0.4824
          and ba2["frozen"]["on_auc_a7"] == 0.4549 and ba2["conv_stdp"]["on_auc_a7"] == 0.3192
          and ba2["ei_only"]["on_auc_a7"] == 0.1767
          and ct2["confirmatory_4"]["stdp_main"]["diff"] == 0.1593
          and ct2["confirmatory_4"]["full_vs_conv_stdp"]["diff"] == 0.3123
          and ct2["synaptic_class"]["full_vs_ee_only"]["diff"] == -0.0714,
          "exp2 mismatch")
    for tok in ["0.7029", "0.6315", "0.6245", "0.4824", "0.4549", "0.3192", "0.1767",
                "+0.1593", "+0.0173", "-0.0206", "+0.3123", "+0.2205", "-0.3057", "+0.5262", "-0.0714",
                "+0.1696", "+0.0276", "0.823", "0.681", "-13.9792", "10.44\\%", "3.43\\times"]:
        has_in(main_tex, tok, f"main_exp2_{tok}")

    # ------------------------------------------------------------------
    # 7. Exp 4: Many-standards deviance detection
    # ------------------------------------------------------------------
    e4 = load("exp4_deviance.json")["result"]
    ld4 = e4["late_all_wells"]["raw_dec"]
    check("exp4_tost_and_ssa",
          e4["primary_outcome"] == "pure_ssa_equivalent_to_zero" and e4["runaways"] == 0
          and ld4["ssa"]["diff"] == 0.4443 and ld4["mmr"]["diff"] == 0.478
          and ld4["dd_interaction"]["diff"] == 0.0622
          and ld4["dd_interaction_tost"]["equivalent"] is True
          and ld4["dd_interaction_tost"]["bound"] == 0.25
          and ld4["reg_gap5_matched"]["diff"] == 0.0766
          and e4["companion_overlap"]["n_all_le_015"] == 86 and e4["companion_overlap"]["n_wire_roles"] == 96,
          "exp4 mismatch")
    for tok in ["+0.4443", "+0.4780", "+0.7655", "+0.0622", "0.00332", "86/96", "0.0224", "0.0467", "0.169", "0.100", "+0.0766", "0.426", "0.432"]:
        has_in(main_tex, tok, f"main_exp4_{tok}")
    check("table_s6_separated_tost", "tab:s6b_tost" in t_s6 and "TOST" not in t_s6.split("\\end{longtable}")[0].split("\\endlastfoot")[1],
          "Table S6 difference rows must stay separated from Table S6B TOST rows")

    # ------------------------------------------------------------------
    # 8. Exp 5: Multi-reversal & yoked replay
    # ------------------------------------------------------------------
    e5 = load("exp5_reversal.json")["result"]
    bm5 = e5["by_mode"]
    c5 = e5["contrasts"]["rev_late_acc"]
    check("exp5_dissociation",
          e5["feedback_reversal_pass"] is True and e5["closed_loop_contingency_pass"] is False
          and e5["yoke_counts_exact_equal"] is True and e5["runaways"] == 0
          and bm5["coached"]["rev_late_acc"] == 0.5611 and bm5["yoked_replay"]["rev_late_acc"] == 0.5806
          and bm5["yoked_frozen"]["rev_late_acc"] == 0.5083 and bm5["yoked_random"]["rev_late_acc"] == 0.4806
          and bm5["uncoached"]["rev_late_acc"] == 0.4944
          and bm5["coached"]["total_fb_trains_sum"] == 500
          and c5["closed_loop_contingency_vs_replay"]["diff"] == -0.0194,
          "exp5 mismatch")
    for tok in ["56.11\\%", "58.06\\%", "50.83\\%", "48.06\\%", "49.44\\%", "500", "259/500", "0.0508",
                "51.81\\%", "50.42\\%", "52.78\\%", "49.58\\%",
                "0.0345", "0.0213", "0.0234", "+0.0964", "-1.94", "0.573", "0.639", "0.0235", "+12.50"]:
        has_in(main_tex, tok, f"main_exp5_{tok}")

    # ------------------------------------------------------------------
    # 9. Archived robotics numbers in Supplementary Section S2
    # ------------------------------------------------------------------
    for tok in ["0.6367", "0.4924", "6.88", "5.55", "60.28\\%", "52.22\\%", "93.06\\%", "16.69", "16.00", "0.152", "-0.004", "0.24"]:
        has_in(supp_tex, tok, f"supp_s2_robotics_{tok}")
    for tok in ["0.693", "0.980", "1.15", "20.0\\text{ nS}", "\\tau_{\\text{dur}}", "k_{\\text{forget}} = 20", "1 - \\frac{\\Delta t}{\\tau_{\\text{forget}}}", "summed per channel", "exc\\_target", "A_+^{\\text{conv}}"]:
        has_in(supp_tex, tok, f"supp_s3_eq_{tok}")

    # ------------------------------------------------------------------
    # 10. Full 38-entry Track V ledger + manifest SHA-256 verification
    # ------------------------------------------------------------------
    lg = load("track_v_ledger.json")
    check("ledger_38_entries", len(lg["experiments"]) == 38, f"got {len(lg['experiments'])}")
    for e in lg["experiments"]:
        eid_tex = e["id"].replace("_", "\\_")
        check(f"table_s1_has_{e['id']}", eid_tex in t_s1, f"missing {e['id']} in Table S1")

    man = load("v3_manifest.json")
    for fname, meta in man["summary_jsons"].items():
        p = DATA / fname
        check(f"sha256_summary_{fname}", p.exists() and sha256_file(p) == meta["sha256"], f"hash mismatch for {fname}")
    for tmeta in man["exported_tables"]:
        p = DATA / tmeta["file"]
        check(f"sha256_table_{tmeta['file']}", p.exists() and sha256_file(p) == tmeta["sha256"], f"hash mismatch for {tmeta['file']}")

    # ------------------------------------------------------------------
    # 11. Zero confidential FinalSpark raw/per-organoid files in data/
    # ------------------------------------------------------------------
    forbidden = ["spontaneous.json", "evoked.json", "fs369_raw", "fs437_raw", "group_days"]
    bad_files = [p.name for p in DATA.rglob("*") if p.is_file() and any(f in p.name for f in forbidden)]
    check("zero_confidential_files", len(bad_files) == 0, f"found forbidden files: {bad_files}")

    failed = [(lbl, det) for lbl, ok, det in checks if not ok]
    print(f"Verified {len(checks)} assertions across Paper v4 main.tex, supp.tex, tables, manifest, and data/.")
    if failed:
        print(f"FAILED ({len(failed)}):")
        for lbl, det in failed:
            print(f"  [FAIL] {lbl}: {det}")
        return 1
    print("ALL PAPER v4 CHECKS PASSED (100%).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
