"""Build all 5 main-text publication figures and 2 Supplementary Figures for Paper v4."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
FIG_SCRIPTS = [
    "fig1_architecture_scorecard.py",
    "fig2_endurance_v4.py",
    "fig3_memory_transplant_v4.py",
    "fig4_mechanistic_ablation_v4.py",
    "fig5_boundary_conditions_v4.py",
    "fig_s1_embodied_benchmarks.py",
    "fig_s2_weight_summaries.py",
]

for name in FIG_SCRIPTS:
    subprocess.run([sys.executable, str(SCRIPTS / name)], check=True)
print("Built all 5 main figures + 2 Supplementary Figures.")
