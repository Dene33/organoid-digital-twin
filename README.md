# Organoid Digital Twin — Manuscript, Raw-Job Tables & Standalone Verification Repository

Self-contained LaTeX manuscript, Supplementary Material, minimalist vector figures, exported summary JSONs + full-precision raw event/trial CSV tables, and standalone CPU-only statistical recomputation & truth audit for:

> **Stable Synaptic Plasticity and Causal Memory in Simulated Human Cortical Organoids**

- **Project website:** [`dene33.github.io/organoid-digital-twin`](https://dene33.github.io/organoid-digital-twin/)
- **7-minute explainer film:** [Watch on YouTube](https://youtu.be/bE9lq2xd47k)
- **Frozen simulation engine & benchmark codebase:** [`Dene33/biocomputing`](https://github.com/Dene33/biocomputing) (frozen commit [`d03b651`](https://github.com/Dene33/biocomputing/tree/d03b651), tagged `v2.0-frozen`; advance specs `2ad8bfe`, 360 main + 6 exploratory = 366 experiment jobs at `98a28a7`)
- **Manuscript & verification repository:** [`Dene33/organoid-digital-twin`](https://github.com/Dene33/organoid-digital-twin)

## Explainer Video (7 Minutes)

[![A Digital Twin of a Brain Organoid — Watch on YouTube](https://img.youtube.com/vi/bE9lq2xd47k/maxresdefault.jpg)](https://youtu.be/bE9lq2xd47k)

*Click the preview above (or [open on YouTube](https://youtu.be/bE9lq2xd47k)) for a visual walkthrough covering the biophysical model, calibration against living organoids, and all five confirmatory in silico experiments.*

## Simulator Engine & Latest Model

This repository holds the self-contained manuscript, figures, raw synthetic data, and CPU-only statistical verifier. To run new simulations or build your own *in silico* organoid experiments, use the companion open-source simulator engine in [`Dene33/biocomputing`](https://github.com/Dene33/biocomputing):

- **Reusable simulator engine (`src/biocompute/`):** Deterministic PyTorch + fused Triton CUDA engine (`OrganoidV2`, with automatic CPU fallback) supporting 3D clustered conductance-based domes (AMPA, Mg²⁺-NMDA, GABA_A/GABA_B, STP, Layer-5 IB dendritic plateaus), customizable virtual MEAs (`MEA`), modular plasticity (`STDP` with `all`/`ee`/`ei` masks, `Heterosynaptic`, `InhibitoryScaling`), full state/weight checkpointing, and the `Biocomputer` closed-loop interface (`stimulate` + `step`).
- **Latest calibrated model (`Digital Twin v2.0`):** The frozen FinalSpark-calibrated preset (`b2_a6_mid` + `fs8_v2` 8-electrode MEA + `rev_mir_05` reversed STDP & inhibitory scaling; exact parameters `ARM_PARAMS` / `PLAST_BASE` in `scripts/v3_common.py`, frozen at tag `v2.0-frozen`).
- **Using it for your own research:** See the [Quickstart & Research Guide in `Dene33/biocomputing`](https://github.com/Dene33/biocomputing#3-quickstart--using-it-for-your-own-research) for a runnable Python snippet and recipes for customizing biology/plasticity, running causal weight transplants, plugging in custom closed-loop tasks, or recalibrating to your own MEA recordings.

## Repository Structure

```text
organoid-digital-twin/
├── index.html                # GitHub Pages project website (embedded video & interactive data visuals)
├── assets/site-data.js       # Compact frozen JSON bundle powering interactive web visuals (31 KB)
├── .nojekyll                 # Static GitHub Pages marker
├── paper/
│   ├── main.tex              # Main preprint manuscript (eLife / bioRxiv style)
│   ├── main.pdf              # Compiled main manuscript PDF
│   ├── supp.tex              # Supplementary Material (Tables S1–S7, Eqs. S1–S15, Figs. S1–S2)
│   ├── supp.pdf              # Compiled Supplementary Material PDF
│   ├── refs.bib              # Verified bibliography (30 entries)
│   ├── table_s1_ledger.tex   # Auto-generated full 38-entry Track V ledger (zero omissions)
│   ├── table_s2_fs437.tex    # Auto-generated active vs. near-silent spontaneous comparison
│   ├── table_s4_card19.tex   # Auto-generated 19-metric biophysical calibration card
│   ├── table_s5_deviations.tex # Auto-generated provenance, hardware & statistical deviations audit
│   └── table_s6_v3_stats.tex # Auto-generated Table S6 (47 key two-sided contrasts) & Table S7 (all 6 Exp 4 TOST tests)
├── figures/
│   ├── fig1_architecture_scorecard.{pdf,png}
│   ├── fig2_endurance_v4.{pdf,png}
│   ├── fig3_memory_transplant_v4.{pdf,png}
│   ├── fig4_mechanistic_ablation_v4.{pdf,png}
│   ├── fig5_boundary_conditions_v4.{pdf,png}
│   ├── fig_s1_embodied_benchmarks.{pdf,png}
│   └── fig_s2_weight_summaries.{pdf,png}
├── scripts/
│   ├── common_style.py       # Shared minimalist styling & scatter-bounds assertions
│   ├── fig1_architecture_scorecard.py ... fig5_boundary_conditions_v4.py
│   ├── fig_s1_embodied_benchmarks.py, fig_s2_weight_summaries.py
│   ├── build_all_figures.py  # Rebuilds all 5 main figures + 2 Supplementary Figures (with bounds checks)
│   ├── gen_supp_tables.py    # Regenerates Tables S1, S2, S4, S5, and S6–S7 directly from data/
│   ├── recompute_v3_stats.py # Standalone CPU-only verifier (recomputes Exps 1/2/4/5 stats & checks Exp 3/3B exported tallies/traces; 3,128 checks)
│   └── verify_numbers.py     # Automated string/number, manifest SHA-256 & jargon-leak audit
├── data/                     # Exported summary JSONs + raw synthetic event/trial tables (zero confidential raw data)
│   ├── v3_manifest.json      # Exact SHA-256 hashes, git commits, hardware stacks & deviations
│   └── v3_tables/            # 15 full-precision CSV / CSV.GZ tables (119,400 probe/event/trial rows)
├── LICENSE                   # MIT License (code & figure-generation scripts)
└── LICENSE-PAPER             # CC BY 4.0 (manuscript text & figures)
```

## Quick Reproduction (CPU-Only, Fully Self-Contained)

```bash
# 1. Independently recompute Exps 1, 2, 4, 5 statistics from raw event/trial CSVs
#    and verify Exp 3/3B exported pass tallies & trace summaries (3,128 assertions,
#    including exact permutation Wilcoxon & exact rational sign-flips)
python scripts/recompute_v3_stats.py

# 2. Regenerate all 5 main figures + 2 Supplementary Figures (vector PDF + 300 DPI PNG)
python scripts/build_all_figures.py

# 3. Regenerate Supplementary Tables S1, S2, S4, S5, and S6–S7 (S7 inside table_s6_v3_stats.tex)
python scripts/gen_supp_tables.py

# 4. Run the automated manuscript numerical & readability audit (exits 0 on 100% pass)
python scripts/verify_numbers.py

# 5. Compile PDFs with Tectonic
tectonic -X compile paper/main.tex
tectonic -X compile paper/supp.tex
```

## Confidentiality & External Dependencies

- **Zero confidential wetware recordings** are distributed in this manuscript repository. Only pooled aggregate calibration bands and medians derived from FinalSpark `fs369`/`fs437` recordings are included here (`card.json`, `fs437_summary.json`); the real-organoid raster in Figure 1B uses exclusively the public CC BY 4.0 TU Munich FinalSpark dataset ([Zenodo 10.5281/zenodo.22755004](https://doi.org/10.5281/zenodo.22755004), Itatani & Zavaglia, 2026). All 15 tables in `data/v3_tables/` are 100% synthetic simulation outputs.
- All statistical recomputations (Exps 1, 2, 4, 5 from raw event/trial CSVs; Exp 3/3B pass tallies and trace summaries from exported per-organoid/trace CSVs—not re-deriving baseline eligibility or CFP connectivity from spike trains), figure builds, table generation, and manuscript checks run purely on CPU with zero PyTorch, GPU, or robotics dependencies. Re-executing archived Asimov 1 MuJoCo episodes inside `Dene33/biocomputing` additionally requires Menlo Research's external `cyclotron` interface and reference policy (`policy.onnx`), which are not redistributed.

## Citation & Licenses

If you use the manuscript, synthetic verification tables, or companion simulator engine, please cite:

```bibtex
@misc{cera2026organoidtwin,
  author       = {Denis Cera},
  title        = {Stable Synaptic Plasticity and Causal Memory in Simulated Human Cortical Organoids},
  year         = {2026},
  howpublished = {Preprint; manuscript and verification package at GitHub},
  url          = {https://dene33.github.io/organoid-digital-twin/}
}
```

- Code (`scripts/`): [MIT License](LICENSE)
- Manuscript & figures (`paper/`, `figures/`): [CC BY 4.0](LICENSE-PAPER)
