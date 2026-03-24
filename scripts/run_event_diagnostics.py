#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import yaml
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from economic_stability_space_vector.diagnostics import run_event_diagnostics


def main() -> None:
    run_cfg = yaml.safe_load(Path("configs/run_config.yaml").read_text(encoding="utf-8"))
    panel_path = Path(run_cfg["files"]["processed_dir"]) / "dimension_panel.csv"
    crisis_path = Path(run_cfg["files"]["raw_manual_dir"]) / "crisis_events.csv"
    run_event_diagnostics(
        panel_path=panel_path,
        crisis_path=crisis_path,
        reports_dir=Path(run_cfg["files"]["output_reports_dir"]),
    )


if __name__ == "__main__":
    main()
