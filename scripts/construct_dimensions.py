#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import yaml
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from economic_stability_space_vector.dimensions import construct_dimension_panel


def main() -> None:
    run_cfg = yaml.safe_load(Path("configs/run_config.yaml").read_text(encoding="utf-8"))
    dim_cfg = yaml.safe_load(Path("configs/dimensions.yaml").read_text(encoding="utf-8"))

    interim_dir = Path(run_cfg["files"]["interim_dir"])
    enriched_path = interim_dir / "country_year_panel_enriched.csv"
    base_path = interim_dir / "country_year_panel.csv"
    panel_path = enriched_path if enriched_path.exists() else base_path

    out_path = Path(run_cfg["files"]["processed_dir"]) / "dimension_panel.csv"

    print(f"[info] using panel input: {panel_path}")

    df = construct_dimension_panel(
        panel_path=panel_path,
        dim_cfg=dim_cfg,
        standardize_within_year=run_cfg["baseline"]["standardize_within_year"],
        winsorize_quantiles=tuple(run_cfg["baseline"]["winsorize_quantiles"]),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    print(f"[ok] wrote dimension panel to {out_path}")


if __name__ == "__main__":
    main()
