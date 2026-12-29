# Exported Benchmark Data & Shareable Synthetic Raw Tables (`data/`)

All JSON, NPZ, CSV, and CSV.GZ files in this directory are exported from the frozen `biocomputing` codebase (`https://github.com/Dene33/biocomputing`, frozen commit `d03b651`; advance specs `2ad8bfe`, 360 main + 6 exploratory confirmatory Track V v3 experiment jobs = 366 jobs at `98a28a7`).

## Confidentiality Guarantee

- **Zero confidential FinalSpark raw recordings, spike trains, or per-organoid / per-day tables** are present anywhere in this repository or its git history.
- Where FinalSpark `fs369` or `fs437` recordings inform calibration targets (`card.json`, `fs437_summary.json`), only pooled aggregate summary bands and medians are included in this manuscript repository.
- The real-organoid 60-second spike raster in `rasters_fig1.npz` (`tum_t`, `tum_ch`) comes exclusively from the **public CC BY 4.0 TU Munich FinalSpark dataset** (`Zenodo 10.5281/zenodo.22755004`, Itatani & Zavaglia, 2026, organoid `fs426-org2`).
- Every file in `v3_tables/` is a **100% synthetic simulation output** exported directly from the frozen v3 confirmatory job archives.

## File Manifest

- **Track V v3 Confirmatory Summary JSONs (`d03b651`, byte-exact `--score-only`):**
  - `exp1_transplant.json` — Exp 1: Causal synaptic memory transplantation (`n = 12` chips `s18–29`, 6 conditions × 3 delays)
  - `exp2_ablation.json` — Exp 2: Complete 7-arm mechanistic ablation (`n = 12` chips `s18–29`, 144 jobs)
  - `exp3_60m.json` — Exp 3: Independent 60-minute endurance replication (`n = 8` unseen chips `s18–25` = 32 organoids)
  - `exp3_180m.json` — Exp 3B: Exploratory 3-hour extension (`n = 2` nested chips `s18–19` = 8 organoids)
  - `exp4_deviance.json` — Exp 4: Many-standards deviance detection & TOST equivalence (`n = 12` chips `s18–29`)
  - `exp5_reversal.json` — Exp 5: Robot-independent multi-reversal with yoked open-loop replay (`n = 12` chips `s18–29`)
  - `v3_manifest.json` — Complete SHA-256 hash manifest, per-job git revision & GPU-stack audit, and protocol deviations log
- **Shareable Full-Precision Raw-Job & Event/Trial Tables (`v3_tables/`, 15 files, 2.27 MB total):**
  - `exp1_chips.csv`, `exp1_weights.csv`, `exp1_probes.csv.gz` (17,280 frozen probes)
  - `exp2_chips.csv`, `exp2_sessions.csv`, `exp2_events.csv.gz` (57,120 online + post events)
  - `exp3_organoids_60m.csv`, `exp3_traces_60m.csv`, `exp3b_organoids_180m.csv`, `exp3b_traces_180m.csv`
  - `exp4_chips.csv`, `exp4_companions.csv`, `exp4_events.csv.gz` (36,000 events)
  - `exp5_chips.csv` (exact integer numerators/denominators + float64), `exp5_trials.csv.gz` (9,000 online trials & 60 s frozen retention probes)
- **Calibration & hold-out:** `card.json`, `stage2ab_bracket.json`, `stage2c_holdout.json`, `tum_targets.json`, `fs437_summary.json`, `rasters_fig1.npz`
- **Legacy v1 failure baselines:** `drift.json`, `drift_multiplicative.json`, `takeover_results.json`
- **Archived earlier Track V & robotics benchmarks (Supplementary Section S2 & Fig. S1):** `tier1_b2.json`, `tier1_traces_60m.json`, `tier2_opt1.json`, `tier2_pre3b.json`, `stage2b2.json`, `app1_confirm.json`, `app1_asimov_adapt.json`, `app2_confirm.json`, `app2_ssa_push.json`, `app4a_cartpole.json`, `app4a_drift_10m.json`, `app4b_vestibular.json`, `seed11_traj.json`, `classical_baseline.json`
- **Complete Track V transparency ledger (all 38 `V-*` entries):** `track_v_ledger.json`
