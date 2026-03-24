#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import yaml
import sys
import traceback

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from economic_stability_space_vector.panel_builder import build_country_year_panel


def main() -> None:
    print("[info] loading configs")
    run_cfg = yaml.safe_load(Path("configs/run_config.yaml").read_text(encoding="utf-8"))
    ind_cfg = yaml.safe_load(Path("configs/indicators.yaml").read_text(encoding="utf-8"))
    print("[info] configs loaded")

    print("[info] building panel")
    panel = build_country_year_panel(
        world_bank_dir=Path(run_cfg["files"]["raw_world_bank_dir"]),
        manual_dir=Path(run_cfg["files"]["raw_manual_dir"]),
        indicators_cfg=ind_cfg,
    )
    print(f"[info] panel built shape={panel.shape}")

    out = Path(run_cfg["files"]["interim_dir"]) / "country_year_panel.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"[info] writing {out}")
    panel.to_csv(out, index=False)
    print(f"[ok] wrote panel to {out}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
