#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import pandas as pd


def main() -> None:
    candidates = [
        Path("data/interim/country_year_panel_enriched.csv"),
        Path("data/interim/country_year_panel.csv"),
        Path("data/processed/dimension_panel.csv"),
    ]
    path = next((p for p in candidates if p.exists()), None)
    if path is None:
        raise FileNotFoundError("No panel file found")

    df = pd.read_csv(path)
    print(f"[info] inspecting: {path}")
    print(f"[info] shape: {df.shape}")

    cols = [
        "historical_memory_score",
        "institutional_lock_in_score",
        "exchange_rate_regime_rigidity",
        "wgi_government_effectiveness",
        "wgi_rule_of_law",
        "crisis_flag",
        "inflation_vol_5y",
        "unemployment_vol_5y",
        "debt_persistence_5y",
        "inflation_persistence_5y",
        "wgi_government_effectiveness_5y_mean",
        "unemployment_scarring_5y",
        "export_dependence_persistence_5y",
        "H", "R", "S", "M",
    ]

    for c in cols:
        if c in df.columns:
            print(f"{c}: non-null={int(df[c].notna().sum())}")


if __name__ == "__main__":
    main()
