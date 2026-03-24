#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import yaml
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from economic_stability_space_vector.diagnostics import run_descriptive_pass


def main() -> None:
    run_cfg = yaml.safe_load(Path("configs/run_config.yaml").read_text(encoding="utf-8"))
    panel_path = Path(run_cfg["files"]["processed_dir"]) / "dimension_panel.csv"
    run_descriptive_pass(
        panel_path=panel_path,
        figures_dir=Path(run_cfg["files"]["output_figures_dir"]),
        reports_dir=Path(run_cfg["files"]["output_reports_dir"]),
        cluster_k=run_cfg["baseline"]["cluster_k"],
    )


if __name__ == "__main__":
    main()
