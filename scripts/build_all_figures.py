"""Regenerate all five publication figures (PDF + 300 DPI PNG) from frozen summary JSONs."""
from __future__ import annotations

import fig1_architecture_scorecard
import fig2_plasticity_endurance
import fig3_study1_novelty
import fig4_study2_adaptation
import fig5_cautionary_benchmarks


def main() -> None:
    fig1_architecture_scorecard.main()
    fig2_plasticity_endurance.main()
    fig3_study1_novelty.main()
    fig4_study2_adaptation.main()
    fig5_cautionary_benchmarks.main()
    print("All 5 publication figures generated successfully.")


if __name__ == "__main__":
    main()
