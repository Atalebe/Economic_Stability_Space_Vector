#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import yaml
import sys

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))

from economic_stability_space_vector.wb_api import download_world_bank_bundle


def main() -> None:
    parser = argparse.ArgumentParser(description="Download baseline World Bank indicators")
    parser.add_argument("--config", default="configs/indicators.yaml")
    parser.add_argument("--start-year", type=int, default=1995)
    parser.add_argument("--end-year", type=int, default=2024)
    parser.add_argument("--outdir", default="data/raw/world_bank")
    args = parser.parse_args()

    with open(args.config, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    indicators = cfg["world_bank_indicators"]
    download_world_bank_bundle(
        indicator_map=indicators,
        start_year=args.start_year,
        end_year=args.end_year,
        outdir=Path(args.outdir),
    )
    print("[ok] downloaded World Bank baseline bundle")


if __name__ == "__main__":
    main()
