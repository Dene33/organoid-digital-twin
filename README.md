# Organoid Digital Twin — Manuscript & Figure Reproduction Repository

Self-contained LaTeX manuscript, Supplementary Material, minimalist vector figures, exported summary-only benchmark snapshots, and automated numerical + readability audit for:

> **A Biophysical Digital Twin of Human Cortical Organoids for Multi-Hour Plasticity and Closed-Loop Benchmarks**

- **Frozen simulation engine & benchmark codebase:** [`Dene33/biocomputing`](https://github.com/Dene33/biocomputing) (commit `d15b224`)
- **Manuscript & figure reproduction repository:** [`Dene33/organoid-digital-twin`](https://github.com/Dene33/organoid-digital-twin)

## Repository Structure

```text
organoid-digital-twin/
├── paper/
│   ├── main.tex              # Main preprint manuscript (eLife / bioRxiv style)
│   ├── main.pdf              # Compiled main manuscript PDF
│   ├── supp.tex              # Supplementary Material (Tables S1–S4, Eqs. S1–S9, Fig. S1)
│   ├── supp.pdf              # Compiled Supplementary Material PDF
│   ├── refs.bib              # Verified bibliography (26 entries)
│   ├── table_s1_ledger.tex   # Auto-generated full 32-entry Track V ledger (zero omissions)
│   ├── table_s2_fs437.tex    # Auto-generated active vs. near-silent spontaneous comparison
│   └── table_s4_card19.tex   # Auto-generated 19-metric biophysical calibration card
├── figures/
│   ├── fig1_architecture_scorecard.{pdf,png}
│   ├── fig2_plasticity_endurance.{pdf,png}
│   ├── fig3_study1_novelty.{pdf,png}
│   ├── fig4_study2_adaptation.{pdf,png}
│   └── fig_s1_boundary_conditions.{pdf,png}
├── scripts/
│   ├── common_style.py
│   ├── fig1_architecture_scorecard.py ... fig4_study2_adaptation.py
│   ├── fig_s1_boundary_conditions.py
│   ├── build_all_figures.py  # Rebuilds all 4 main figures + Supplementary Figure S1
│   ├── gen_supp_tables.py    # Regenerates Tables S1, S2, S4 directly from data/
│   └── verify_numbers.py     # Automated numerical, integrity, and jargon-leak audit
├── data/                     # Exported summary-only JSON snapshots & public raster (zero confidential raw data)
├── LICENSE                   # MIT License (code & figure-generation scripts)
└── LICENSE-PAPER             # CC BY 4.0 (manuscript text & figures)
```

## Quick Reproduction (CPU-Only, Fully Self-Sustained)

```bash
# 1. Regenerate all 4 main figures + Supplementary Figure S1 (vector PDF + 300 DPI PNG)
python scripts/build_all_figures.py

# 2. Regenerate Supplementary Tables S1, S2, and S4 from frozen JSONs
python scripts/gen_supp_tables.py

# 3. Run the automated numerical & readability audit (exits 0 on 100% pass)
python scripts/verify_numbers.py

# 4. Compile PDFs with Tectonic
tectonic -X compile paper/main.tex
tectonic -X compile paper/supp.tex
```

## Confidentiality & External Dependencies

- **Zero confidential wetware recordings** are distributed in this repository. Only pooled aggregate calibration bands (5th–95th percentiles and medians) derived from FinalSpark `fs369`/`fs437` recordings are included; the real-organoid raster in Figure 1B uses exclusively the public CC BY 4.0 TU Munich FinalSpark dataset ([Zenodo 10.5281/zenodo.22755004](https://doi.org/10.5281/zenodo.22755004), Itatani & Zavaglia, 2026).
- All figure regeneration, table compilation, and numerical audits in this repository run purely on CPU without external robotics dependencies. Re-executing live MuJoCo Asimov 1 simulations inside `Dene33/biocomputing` additionally requires Menlo Research's external `cyclotron` interface and reference policy (`policy.onnx`), which are not redistributed.

## Licenses

- Code (`scripts/`): [MIT License](LICENSE)
- Manuscript & figures (`paper/`, `figures/`): [CC BY 4.0](LICENSE-PAPER)
