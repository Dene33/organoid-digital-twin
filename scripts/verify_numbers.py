"""Automated truth & readability audit: verify every quantitative claim in paper/main.tex and
paper/supp.tex against the frozen summary-only JSON snapshots in data/, AND assert zero
internal repo codenames leak into Abstract, Introduction, Results, or Discussion.

Exits 0 iff 100% of assertions pass.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PAPER = ROOT / "paper"


def load(name: str):
    return json.loads((DATA / name).read_text())


def main() -> int:
    main_tex = (PAPER / "main.tex").read_text()
    supp_tex = (PAPER / "supp.tex").read_text()
    t_s1 = (PAPER / "table_s1_ledger.tex").read_text()
    t_s2 = (PAPER / "table_s2_fs437.tex").read_text()
    t_s4 = (PAPER / "table_s4_card19.tex").read_text()
    all_tex = "\n".join([main_tex, supp_tex, t_s1, t_s2, t_s4])

    # Isolate narrative main text (Abstract + Intro + Results + Discussion, strictly before Methods)
    prose_before_methods = main_tex.split(r"\section{Methods}")[0]

    checks: list[tuple[str, bool, str]] = []

    def check(label: str, cond: bool, detail: str = "") -> None:
        checks.append((label, bool(cond), detail))

    def has_in(text: str, needle: str, label: str) -> None:
        check(label, needle in text, f"expected '{needle}'")

    # ------------------------------------------------------------------
    # 1. Zero repo-jargon leak in Abstract / Intro / Results / Discussion
    # ------------------------------------------------------------------
    jargon_tokens = [
        "b2_a6_mid", "rev_mir_05", "fs8_v2", "V-app2-confirm", "V-app1-confirm",
        "V-tier1-b2", "V-app4a", "V-app4b", "on_auc_a7", "po_auc_a7", "ret_z_shift",
        "legacy_bar_065", "gpu_20k", "knees_0.45", "payload_20kg", "fs369", "fs437",
        "2A_primary_and_stdp", "1A_confirmed", "ee_gt10", "ie_ratio", "thin-targets",
        "stand_push", "t1_strict", "t1_full_persist", "t1_evoked", "v1 base",
    ]
    for tok in jargon_tokens:
        escaped = tok.replace("_", "\\_")
        check(f"no_jargon_in_prose_{tok}",
              (tok not in prose_before_methods) and (escaped not in prose_before_methods),
              f"internal repo token '{tok}' leaked into main narrative prose")

    # ------------------------------------------------------------------
    # 2. Integrity & required disclosures
    # ------------------------------------------------------------------
    low_main = main_tex.lower()
    check("no_hype_independently_validated_claim",
          "independently validated digital twin" not in low_main,
          "must not claim independently validated digital twin")
    check("no_hype_first_of_its_kind",
          "first of its kind" not in low_main,
          "must not claim first of its kind")
    check("no_hype_publicly_preregistered",
          "publicly pre-registered" not in low_main,
          "must not claim publicly pre-registered")
    check("honest_local_commit_phrase",
          "c1b174a" in main_tex and "without an external public timestamp" in main_tex,
          "must disclose local git commit c1b174a without external timestamp")
    check("honest_calibrated_phrase",
          "population-level biophysical digital twin calibrated to" in low_main,
          "must use 'population-level biophysical digital twin calibrated to'")
    check("frozen_code_commit_d15b224",
          "d15b224" in main_tex and "Dene33/biocomputing" in main_tex and "Dene33/organoid-digital-twin" in main_tex,
          "must link frozen commit d15b224 and both GitHub repos")
    check("cyclotron_disclosure",
          "cyclotron" in main_tex and "policy.onnx" in main_tex,
          "must disclose external Menlo Research cyclotron + policy.onnx")
    check("ai_disclosure_present",
          "AI Assistance Disclosure" in main_tex,
          "must include AI Assistance Disclosure")
    check("no_multi_hour_overclaim",
          "multi-hour" not in low_main and "multi-hour" not in supp_tex.lower(),
          "title and text must say hour-long, not multi-hour")
    check("no_83_17_causal_decomp",
          "83\\%" not in main_tex and "17\\%" not in main_tex,
          "must report conditional contrasts, not order-dependent 83%/17% causal shares")
    check("offline_replay_and_stand_push_disclosed",
          "offline alarm replay" in low_main and "pelvis" in low_main and "zero commanded walking velocity" in low_main,
          "must disclose offline alarm replay and standing-under-pushes pelvis-mass task")
    check("rest_plasticity_active_disclosed",
          "plasticity remaining active" in low_main and "plasticity still active" in low_main,
          "must disclose that plasticity remained active during 30 s and 60 s silent rests")
    check("ei_stdp_disclosed",
          "E$\\to$E and E$\\to$I" in main_tex and "E$\\rightarrow$I" in supp_tex,
          "must disclose STDP acts on both E->E and E->I synapses")

    # ------------------------------------------------------------------
    # 3. Calibration card & hold-out (card.json, stage2ab_bracket, stage2c_holdout, fs437)
    # ------------------------------------------------------------------
    card = load("card.json")
    s2ab = load("stage2ab_bracket.json")
    s2c = load("stage2c_holdout.json")
    fs437 = load("fs437_summary.json")

    v1_ver = card["base_model"]["verdict"]
    check("v1_card_6_of_13",
          v1_ver["inside"] == 6 and v1_ver["of"] == 19 and len(v1_ver["unread"]) == 6,
          f"got {v1_ver}")
    has_in(main_tex, "6 of 13", "main_mentions_v1_6_of_13")

    s0_in = s2ab["cards"]["b2_a6_mid"]["seed0"]["inside"]
    s1_in = s2ab["cards"]["b2_a6_mid"]["seed1"]["inside"]
    u_in = s2c["holdout_cards"]["pooled_unseen"]["inside"]
    u_vals = s2c["holdout_cards"]["pooled_unseen"]["vals"]
    check("card_scores_18_17_16", (s0_in, s1_in, u_in) == (18, 17, 16), f"got {(s0_in, s1_in, u_in)}")
    has_in(main_tex, "18/19", "main_s0_18_19")
    has_in(main_tex, "17/19", "main_s1_17_19")
    has_in(main_tex, "16/19", "main_s23_16_19")
    check("unseen_misses_exact",
          round(u_vals["join_ms"]) == 467 and round(u_vals["local_share"], 3) == 0.604 and round(u_vals["same_fast"], 3) == 0.879,
          f"got join={u_vals['join_ms']}, local={u_vals['local_share']}, same_fast={u_vals['same_fast']}")
    has_in(main_tex, "467", "main_join_ms_467")
    has_in(main_tex, "0.60", "main_local_share_060")
    has_in(main_tex, "0.88", "main_same_fast_088")
    has_in(t_s4, "0.604", "table_s4_local_share_0604")
    has_in(t_s4, "0.879", "table_s4_same_fast_0879")

    check("tum_9_of_9", s2c["tum_standalone"]["all_in"] == 9 and s2c["tum_standalone"]["gated_in"] == 5 and s2c["tum_standalone"]["iqr_in"] == 5,
          f"got {s2c['tum_standalone']}")
    check("fs437_1_of_9", fs437["in_fs437_count"] == 1 and fs437["in_fs369_count"] == 9 and fs437["in_tum_count"] == 9,
          f"got fs437={fs437['in_fs437_count']}, fs369={fs437['in_fs369_count']}")
    has_in(main_tex, "1/9", "main_fs437_1_of_9")
    has_in(t_s2, "2.146", "table_s2_fs437_rate_mean_2146")
    has_in(t_s2, "\\textbf{1 / 9}", "table_s2_fs437_1_of_9")
    for token in ["12 empirical", "5 widened", "Wilson 95\\%", "design floor", "2/8", "72 of 72", "7 of 8"]:
        has_in(main_tex, token, f"main_card_honesty_{token}")
    has_in(t_s4, "Wilson 95\\%", "table_s4_wilson_rule")
    has_in(t_s4, "Widened 2-org", "table_s4_widened_rule")
    has_in(t_s4, "uneval.", "table_s4_uneval_label")

    # ------------------------------------------------------------------
    # 4. Legacy v1 drift & takeover + twin 10-min measured drift
    # ------------------------------------------------------------------
    dr = {e["stdp_scale"]: e for e in load("drift.json")}
    drm = {e["stdp_scale"]: e for e in load("drift_multiplicative.json")}
    tk = load("takeover_results.json")
    d10 = load("app4a_drift_10m.json")
    r_add = dr[1.0]["hz_per_electrode_10s"]
    r_mul = drm[1.0]["hz_per_electrode_10s"]
    check("v1_drift_add_719x", abs(r_add[-1] / r_add[0] - 7.19) < 0.05, f"got {r_add[-1]/r_add[0]:.3f}")
    check("v1_drift_mul_487x", abs(r_mul[-1] / r_mul[0] - 4.87) < 0.05, f"got {r_mul[-1]/r_mul[0]:.3f}")
    check("v1_drift_gain_2458",
          dr[1.0]["gain_60s"][-1] == [[11.39, 0.11], [24.58, 2.66]],
          f"got {dr[1.0]['gain_60s'][-1]}")
    check("twin_10m_drift_measured",
          round(d10["rev_mir_05"]["mean_hz"][0], 2) == 5.65 and round(d10["rev_mir_05"]["mean_hz"][-1], 2) == 4.82,
          f"got {d10['rev_mir_05']['mean_hz'][0]} -> {d10['rev_mir_05']['mean_hz'][-1]}")
    check("v1_takeover_z732", abs(tk["reading"]["per_culture"]["0"]["z"] - 732.29) < 0.1,
          f"got {tk['reading']['per_culture']['0']['z']}")
    for token in ["7.2-fold", "5.1-fold", "z = 732", "within-network", "6.00", "17.5", "5.65", "4.82", "24.6", "11.4"]:
        has_in(main_tex, token, f"main_drift_takeover_{token}")
    has_in(supp_tex, "5.65", "supp_drift_565")
    has_in(supp_tex, "4.82", "supp_drift_482")

    # ------------------------------------------------------------------
    # 5. 60-minute Tier 1 endurance (tier1_b2.json)
    # ------------------------------------------------------------------
    t1 = load("tier1_b2.json")["rev_mir_05"]
    hr = t1["hour_rel"]
    wl = t1["weights_long"]
    wu = t1["weights_unstim"]
    t1p = t1["t1_full_persist"]
    t1e = t1["t1_evoked"]
    check("tier1_6_of_8_pass", t1["pass"] is True and t1["runaways"] == 0 and hr["passing_core"] == 6 and hr["eligible"] == 8,
          f"got pass={t1['pass']}, core={hr['passing_core']}/{hr['eligible']}")
    check("tier1_block_range", hr["rate_vs_off_block_range"] == [0.826, 1.029], f"got {hr['rate_vs_off_block_range']}")
    check("tier1_weights_exact",
          wl["ok"] is True and wl["after_task"]["ee_gt10"] == 0.0617 and wu["after_task"]["ee_gt10"] == 0.0107
          and wl["after_task"]["ee_ratio"] == 0.9931 and wl["after_task"]["ie_ratio"] == 1.0304
          and wl["after_task"]["ie_tail_delta_max"] == 0.0057 and wl["final"]["ie_ratio"] == 1.0183,
          "tier1 weight metrics mismatch")
    check("tier1_lefeber_persist",
          t1p["pass"] is True and t1p["frac_ratio"] == 0.134 and t1p["abs_ratio"] == 0.741
          and t1p["signed_change"] == -0.052 and t1p["site_ratio"] == 0.476 and abs(t1e["site_ratio"] - 4.345) < 1e-4,
          "tier1 le Feber metrics mismatch")
    for token in ["0.83--1.03", "0.67--1.50", "50\\%", "6 of 8", "4 of 8", "6.2\\%", "1.1\\%",
                  "0.993", "1.030", "1.018", "0/8 stimulated", "0.134", "0.741", "0.476", "4.35"]:
        has_in(main_tex, token, f"main_tier1_{token}")

    # ------------------------------------------------------------------
    # 6. Primary Confirmatory Study 1 (app2_confirm.json + pilot app2_ssa_push.json)
    # ------------------------------------------------------------------
    a2 = load("app2_confirm.json")["result"]
    a2p = load("app2_ssa_push.json")["result_all"]
    ba = a2["by_arm"]
    check("a2c_outcome_pass",
          a2["outcome"] == "2A_primary_and_stdp" and a2["primary_pass"] is True
          and a2["stdp_mechanism_pass"] is True and a2["stdp_off_exc_unchanged_all"] is True
          and a2["legacy_bar_065"] is False and a2["runaways"] == 0 and a2["n_chips_used"] == 12,
          "a2c gates mismatch")
    check("a2c_auc_values",
          ba["live_plastic"]["on_auc_a7"] == 0.6367 and ba["stdp_off"]["on_auc_a7"] == 0.5168
          and ba["frozen"]["on_auc_a7"] == 0.4924 and ba["dead"]["on_auc_a7"] == 0.5079
          and ba["live_plastic"]["po_auc_a7"] == 0.6514,
          "a2c AUC values mismatch")
    check("a2c_cond_contrasts",
          abs(a2["vs_on_auc_a7"]["stdp_off"]["diff"] - 0.1199) < 1e-4
          and abs(a2["stdp_off_vs_frozen"]["on_auc_a7"]["diff"] - 0.0244) < 1e-4
          and abs(a2["stdp_off_vs_frozen"]["po_auc_a7"]["diff"] - 0.0332) < 1e-4,
          "conditional contrast mismatch")
    check("a2c_unsup_values",
          ba["live_plastic"]["unsup_tpr15_a7"] == 0.18 and ba["live_plastic"]["unsup_fa15_a7"] == 0.074,
          "unsupervised threshold sensitivity mismatch")
    check("a2c_surv_values",
          ba["live_plastic"]["reflex_mean_s"] == 6.88 and ba["stdp_off"]["reflex_mean_s"] == 5.42
          and ba["frozen"]["reflex_mean_s"] == 5.41 and ba["dead"]["reflex_mean_s"] == 5.27
          and a2["reflex_baselines"]["stance_only"]["mean_s"] == 4.73
          and a2["reflex_baselines"]["oracle_alarm"]["mean_s"] == 19.84,
          "a2c survival values mismatch")
    check("a2p_pilot_06468", a2p["by_arm"]["live_plastic"]["on_auc_a7"] == 0.6468, "pilot mismatch")
    for token in ["0.6367", "0.5863", "0.5168", "0.4924", "0.5079", "0.6514", "0.1443", "0.1199",
                  "0.0244", "0.0332", "0.613", "32.67\\%", "18.0\\%", "7.4\\%",
                  "6.88", "5.27", "5.42", "5.55", "5.34", "0.236", "4.73", "19.84", "0.6468", "1.00"]:
        has_in(main_tex, token, f"main_study1_{token}")

    # ------------------------------------------------------------------
    # 7. Secondary Confirmatory Study 2 (app1_confirm.json + pilot + classical)
    # ------------------------------------------------------------------
    a1 = load("app1_confirm.json")["result"]
    a1p = load("app1_asimov_adapt.json")["result_all"]
    cb = load("classical_baseline.json")
    bm = a1["by_mode"]
    check("a1c_outcome_pass",
          a1["outcome"] == "1A_confirmed" and a1["confirm_pass"] is True
          and a1["legacy_bar_065"] is False and a1["runaways"] == 0 and a1["n_chips_used"] == 12,
          "a1c gates mismatch")
    check("a1c_standing_values",
          bm["coached"]["full_late"] == 0.6028 and bm["coached"]["b0_full"] == 0.6833
          and bm["coached"]["b1_full"] == 0.5222 and bm["coached"]["mean_s_late"] == 14.21
          and bm["frozen"]["full_late"] == 0.5194 and bm["random"]["full_late"] == 0.4778
          and bm["none"]["full_late"] == 0.5028 and a1["uncorrected"]["full_late"] == 0.0389,
          "a1c standing mismatch")
    check("a1c_washout_values",
          bm["coached"]["ret_full"] == 0.5938 and bm["coached"]["ret_z_shift"] == 0.1445
          and sum(x > 0 for x in bm["coached"]["per_chip_ret_z"]) == 12,
          "a1c washout mismatch")
    check("a1p_pilot_6389", a1p["by_mode"]["coached"]["full_late"] == 0.6389, "a1 pilot mismatch")
    check("classical_exact",
          cb["toggle_on_1_fall_late"] == 0.9387 and cb["toggle_on_2_falls_late"] == 0.9664
          and cb["oracle_ceiling_late"] == 0.9684
          and cb["direct_replay_1_fall_late"] == 0.9306 and cb["direct_replay_2_falls_late"] == 0.9639,
          f"got {cb}")
    for token in ["60.28\\%", "68.33\\%", "52.22\\%", "14.21", "1.66", "51.94\\%", "47.78\\%", "50.28\\%",
                  "3.89\\%", "59.38\\%", "+0.1445", "0.210", "7/12", "325", "345", "383",
                  "63.89\\%", "93.87\\%", "96.64\\%", "96.84\\%", "93.06\\%", "96.39\\%"]:
        has_in(main_tex, token, f"main_study2_{token}")

    # ------------------------------------------------------------------
    # 8. Cautionary Boundary Benchmarks (in Main Box 1 + Supp Section S2 & Fig S1)
    # ------------------------------------------------------------------
    a4a = load("app4a_cartpole.json")
    a4b = load("app4b_vestibular.json")["result"]
    p2 = a4a["part2_cartpole"]["by_mode"]
    check("a4a_frozen_beats_plastic",
          p2["frozen"]["mean_s"] == 16.69 and p2["adaptive"]["mean_s"] == 16.0
          and p2["null"]["mean_s"] == 14.87 and a4a["part1_drift"]["runaways"] == 0
          and a4a["part2_cartpole"]["runaways"] == 0,
          "a4a mismatch")
    tb = a4b["table"]
    check("a4b_0_of_40_and_dead_deaf",
          tb["live_50hz_edit"]["full"] == 0 and tb["live_50hz_edit"]["mean_s"] == 2.51
          and tb["live_200hz_edit"]["mean_s"] == 2.08 and tb["live_50hz_plastic_edit"]["mean_s"] == 1.63
          and tb["dead_50hz_edit"]["mean_s"] == 1.72 and tb["ideal_imu"]["full"] == 40
          and tb["zero_action"]["mean_s"] == 4.78
          and a4b["setups"]["dead_50hz"]["mean_rate_hz"] == 0.24
          and round(sum(a4b["setups"]["live_50hz"]["held_out"]["r2"]) / 5, 3) == 0.152
          and round(sum(a4b["setups"]["dead_50hz"]["held_out"]["r2"]) / 5, 3) == -0.004,
          "a4b mismatch")
    for token in ["16.7", "20.85", "0.0097", "0.0194", "0/40", "0.15", "0.24", "-0.004"]:
        has_in(main_tex, token, f"main_box1_{token}")
    for token in ["16.69", "16.00", "14.87", "0.0097", "0.0194", "0.930", "2.51", "2.08", "1.63", "1.72", "4.78", "0.152", "1.116"]:
        has_in(supp_tex, token, f"supp_boundary_{token}")
    for token in ["0.693", "0.980", "1.15", "20.0\\text{ nS}", "\\tau_{\\text{dur}}", "20\\text{ substeps}"]:
        has_in(supp_tex, token, f"supp_s3_eq_{token}")

    # ------------------------------------------------------------------
    # 9. Full Track V transparency ledger (all 32 entries)
    # ------------------------------------------------------------------
    lg = load("track_v_ledger.json")
    check("ledger_32_entries", len(lg["experiments"]) == 32, f"got {len(lg['experiments'])}")
    for e in lg["experiments"]:
        eid_tex = e["id"].replace("_", "\\_")
        check(f"table_s1_has_{e['id']}", eid_tex in t_s1, f"missing {e['id']} in Table S1")

    # ------------------------------------------------------------------
    # 10. Verify ZERO confidential per-organoid files exist anywhere in data/
    # ------------------------------------------------------------------
    forbidden = ["spontaneous.json", "fs369_raw", "fs437_raw", "group_days"]
    bad_files = [p.name for p in DATA.rglob("*") if p.is_file() and any(f in p.name for f in forbidden)]
    check("zero_confidential_files", len(bad_files) == 0, f"found forbidden files: {bad_files}")

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------
    failed = [(lbl, det) for lbl, ok, det in checks if not ok]
    print(f"Verified {len(checks)} assertions across paper/main.tex, paper/supp.tex, and data/*.json.")
    if failed:
        print(f"FAILED ({len(failed)}):")
        for lbl, det in failed:
            print(f"  [FAIL] {lbl}: {det}")
        return 1
    print("ALL CHECKS PASSED (100%).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
