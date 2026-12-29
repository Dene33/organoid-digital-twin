# Organoid Digital Twin — Manuscript, Raw-Job Tables & Standalone Verification Repository

Self-contained LaTeX manuscript, Supplementary Material, minimalist vector figures, exported summary JSONs + full-precision raw event/trial CSV tables, and standalone CPU-only statistical recomputation & truth audit for:

> **Biophysical Calibration, Hour-Long Plasticity Stability, and Causal Synaptic Memory in a Human Cortical Organoid Simulator**

- **Frozen simulation engine & benchmark codebase:** [`Dene33/biocomputing`](https://github.com/Dene33/biocomputing) (frozen commit `d03b651`; advance specs `2ad8bfe`, 366 confirmatory experiment jobs at `98a28a7`)
- **Manuscript & verification repository:** [`Dene33/organoid-digital-twin`](https://github.com/Dene33/organoid-digital-twin)

## Repository Structure

```text
organoid-digital-twin/
├── paper/
│   ├── main.tex              # Main preprint manuscript (eLife / bioRxiv style)
│   ├── main.pdf              # Compiled main manuscript PDF
│   ├── supp.tex              # Supplementary Material (Tables S1–S6, Eqs. S1–S15, Figs. S1–S2)
│   ├── supp.pdf              # Compiled Supplementary Material PDF
│   ├── refs.bib              # Verified bibliography (28 entries)
│   ├── table_s1_ledger.tex   # Auto-generated full 38-entry Track V ledger (zero omissions)
│   ├── table_s2_fs437.tex    # Auto-generated active vs. near-silent spontaneous comparison
│   ├── table_s4_card19.tex   # Auto-generated 19-metric biophysical calibration card
│   ├── table_s5_deviations.tex # Auto-generated provenance, hardware & statistical deviations audit
│   └── table_s6_v3_stats.tex # Auto-generated unrounded inferential statistics (Exps 1, 2, 4, 5)
├── figures/
│   ├── fig1_architecture_scorecard.{pdf,png}
│   ├── fig2_endurance_v4.{pdf,png}
│   ├── fig3_memory_transplant_v4.{pdf,png}
│   ├── fig4_mechanistic_ablation_v4.{pdf,png}
│   ├── fig5_boundary_conditions_v4.{pdf,png}
│   ├── fig_s1_embodied_benchmarks.{pdf,png}
│   └── fig_s2_weight_summaries.{pdf,png}
├── scripts/
│   ├── common_style.py
│   ├── fig1_architecture_scorecard.py ... fig5_boundary_conditions_v4.py
│   ├── fig_s1_embodied_benchmarks.py, fig_s2_weight_summaries.py
│   ├── build_all_figures.py  # Rebuilds all 5 main figures + 2 Supplementary Figures
│   ├── gen_supp_tables.py    # Regenerates Tables S1, S2, S4, S5, S6 directly from data/
│   ├── recompute_v3_stats.py # Standalone CPU-only audit from raw event/trial CSVs (3,128 checks)
│   └── verify_numbers.py     # Automated numerical, integrity, and jargon-leak audit
├── data/                     # Exported summary JSONs + raw synthetic event/trial tables (zero confidential raw data)
│   ├── v3_manifest.json      # Exact SHA-256 hashes, git commits, hardware stacks & deviations
│   └── v3_tables/            # 15 full-precision CSV / CSV.GZ tables (119,400 probe/event/trial rows)
├── LICENSE                   # MIT License (code & figure-generation scripts)
└── LICENSE-PAPER             # CC BY 4.0 (manuscript text & figures)
```

## Quick Reproduction (CPU-Only, Fully Self-Contained)

```bash
# 1. Independently recompute all v3 inferential statistics directly from raw event/trial CSVs
#    (checks 3,128 assertions including exact permutation Wilcoxon & exact rational sign-flips)
python scripts/recompute_v3_stats.py

# 2. Regenerate all 5 main figures + 2 Supplementary Figures (vector PDF + 300 DPI PNG)
python scripts/build_all_figures.py

# 3. Regenerate Supplementary Tables S1, S2, S4, S5, and S6 from frozen data/
python scripts/gen_supp_tables.py

# 4. Run the automated manuscript numerical & readability audit (exits 0 on 100% pass)
python scripts/verify_numbers.py

# 5. Compile PDFs with Tectonic
tectonic -X compile paper/main.tex
tectonic -X compile paper/supp.tex
```

## Confidentiality & External Dependencies

- **Zero confidential wetware recordings** are distributed in this repository. Only pooled aggregate calibration bands and medians derived from FinalSpark `fs369`/`fs437` recordings are included; the real-organoid raster in Figure 1B uses exclusively the public CC BY 4.0 TU Munich FinalSpark dataset ([Zenodo 10.5281/zenodo.22755004](https://doi.org/10.5281/zenodo.22755004), Itatani & Zavaglia, 2026). All 15 tables in `data/v3_tables/` are 100% synthetic simulation outputs.
- All statistical recomputations, figure builds, table generation, and manuscript audits in this repository run purely on CPU with zero PyTorch, GPU, or robotics dependencies. Re-executing archived Asimov 1 MuJoCo episodes inside `Dene33/biocomputing` additionally requires Menlo Research's external `cyclotron` interface and reference policy (`policy.onnx`), which are not redistributed.

## Licenses

- Code (`scripts/`): [MIT License](LICENSE)
- Manuscript & figures (`paper/`, `figures/`): [CC BY 4.0](LICENSE-PAPER)
