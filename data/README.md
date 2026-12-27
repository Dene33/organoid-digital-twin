# Exported Summary-Only Benchmark Data (`data/`)

All JSON and NPZ files in this directory are **aggregate summary-only snapshots** exported from the frozen `biocomputing` codebase (`https://github.com/Dene33/biocomputing`, commit `d15b224`).

## Confidentiality Guarantee

- **Zero confidential FinalSpark raw recordings, spike trains, or per-organoid / per-day tables** are present in this repository.
- Where FinalSpark `fs369` or `fs437` recordings inform calibration targets (`card.json`, `evoked.json`, `fs437_summary.json`), only pooled aggregate summary statistics (5th–95th percentile bands and medians across organoids/group-days) are included.
- The single real-organoid 60-second spike raster in `rasters_fig1.npz` (`tum_t`, `tum_ch`) comes exclusively from the **public CC BY 4.0 TU Munich FinalSpark dataset** (`Zenodo 10.5281/zenodo.22755004`, Itatani & Zavaglia, 2026, organoid `fs426-org2`).

## File Manifest

- **Calibration & hold-out:** `card.json`, `stage2ab_bracket.json`, `stage2c_holdout.json`, `tum_targets.json`, `evoked.json`, `fs437_summary.json`, `rasters_fig1.npz`
- **Legacy v1 failure baselines:** `drift.json`, `drift_multiplicative.json`, `takeover_results.json`
- **60-min Tier 1 & Tier 2 plasticity:** `tier1_b2.json`, `tier1_traces_60m.json`, `tier2_opt1.json`, `tier2_pre3b.json`, `stage2b2.json`
- **Primary Confirmatory Study 1 (`V-app2-confirm`, `n = 12` chips `s6–17`):** `app2_confirm.json` (pilot: `app2_ssa_push.json`)
- **Secondary Confirmatory Study 2 (`V-app1-confirm`, `n = 12` chips `s6–17`):** `app1_confirm.json` (pilot: `app1_asimov_adapt.json`, `seed11_traj.json`, `classical_baseline.json`)
- **Cautionary benchmarks:** `app4a_cartpole.json`, `app4a_drift_10m.json` (10-min reconstructed mean/SE firing rates across 16 wells), `app4b_vestibular.json`
- **Full Track V transparency ledger (all 32 `V-*` entries):** `track_v_ledger.json`
- **MuJoCo Asimov 1 stills (`stills/`):** `push_live.png`, `push_ctrl.png`, `adapt_fall.png`, `adapt_stand.png` (rendered from saved `qpos` trajectories for Figures 3D and 4D)
