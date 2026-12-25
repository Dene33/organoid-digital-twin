"""Build all 4 main-text publication figures and Supplementary Figure S1."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
FIG_SCRIPTS = [
    "fig1_architecture_scorecard.py",
    "fig2_plasticity_endurance.py",
    "fig3_study1_novelty.py",
    "fig4_study2_adaptation.py",
    "fig_s1_boundary_conditions.py",
]

for name in FIG_SCRIPTS:
    subprocess.run([sys.executable, str(SCRIPTS / name)], check=True)
print("Built all 4 main figures + Supplementary Figure S1.")
