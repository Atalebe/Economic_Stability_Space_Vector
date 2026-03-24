#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import yaml
import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[1] / "src"))


def rolling_std_by_group(df: pd.DataFrame, group_col: str, value_col: str, window: int) -> pd.Series:
    return (
        df.groupby(group_col)[value_col]
        .transform(lambda s: s.rolling(window=window, min_periods=window).std())
    )


def rolling_mean_by_group(df: pd.DataFrame, group_col: str, value_col: str, window: int) -> pd.Series:
    return (
        df.groupby(group_col)[value_col]
        .transform(lambda s: s.rolling(window=window, min_periods=window).mean())
    )


def rolling_lag1_autocorr_by_group(df: pd.DataFrame, group_col: str, value_col: str, window: int) -> pd.Series:
    def _autocorr_rolling(s: pd.Series) -> pd.Series:
        vals = []
        for i in range(len(s)):
            if i + 1 < window:
                vals.append(np.nan)
                continue
            w = s.iloc[i - window + 1 : i + 1].astype(float)
            if w.isna().sum() > 0:
                vals.append(np.nan)
                continue
            vals.append(w.autocorr(lag=1))
        return pd.Series(vals, index=s.index)

    return df.groupby(group_col)[value_col].transform(_autocorr_rolling)


def rolling_scar_by_group(df: pd.DataFrame, group_col: str, value_col: str, window: int) -> pd.Series:
    def _scar(s: pd.Series) -> pd.Series:
        vals = []
        for i in range(len(s)):
            if i + 1 < window:
                vals.append(np.nan)
                continue
            w = s.iloc[i - window + 1 : i + 1].astype(float)
            if w.isna().sum() > 0:
                vals.append(np.nan)
                continue
            vals.append(w.iloc[-1] - w.min())
        return pd.Series(vals, index=s.index)

    return df.groupby(group_col)[value_col].transform(_scar)


def main() -> None:
    run_cfg = yaml.safe_load(Path("configs/run_config.yaml").read_text(encoding="utf-8"))

    interim_dir = Path(run_cfg["files"]["interim_dir"])
    in_path = interim_dir / "country_year_panel.csv"
    out_path = interim_dir / "country_year_panel_enriched.csv"

    df = pd.read_csv(in_path)
    df = df.sort_values(["country_code", "year"]).reset_index(drop=True)

    numeric_candidates = [
        "inflation_pct",
        "unemployment_pct",
        "central_government_debt_pct_gdp",
        "exports_pct_gdp",
        "wgi_government_effectiveness",
    ]
    for col in numeric_candidates:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Rolling volatility for stability
    if "inflation_pct" in df.columns:
        df["inflation_vol_5y"] = rolling_std_by_group(df, "country_code", "inflation_pct", 5)

    if "unemployment_pct" in df.columns:
        df["unemployment_vol_5y"] = rolling_std_by_group(df, "country_code", "unemployment_pct", 5)
        df["unemployment_scarring_5y"] = rolling_scar_by_group(df, "country_code", "unemployment_pct", 5)

    # Persistence style memory features
    if "central_government_debt_pct_gdp" in df.columns:
        df["debt_persistence_5y"] = rolling_lag1_autocorr_by_group(
            df, "country_code", "central_government_debt_pct_gdp", 5
        )

    if "inflation_pct" in df.columns:
        df["inflation_persistence_5y"] = rolling_lag1_autocorr_by_group(
            df, "country_code", "inflation_pct", 5
        )

    if "wgi_government_effectiveness" in df.columns:
        df["wgi_government_effectiveness_5y_mean"] = rolling_mean_by_group(
            df, "country_code", "wgi_government_effectiveness", 5
        )

    if "exports_pct_gdp" in df.columns:
        df["export_dependence_persistence_5y"] = rolling_lag1_autocorr_by_group(
            df, "country_code", "exports_pct_gdp", 5
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)

    created = [
        c for c in [
            "inflation_vol_5y",
            "unemployment_vol_5y",
            "unemployment_scarring_5y",
            "debt_persistence_5y",
            "inflation_persistence_5y",
            "wgi_government_effectiveness_5y_mean",
            "export_dependence_persistence_5y",
        ] if c in df.columns
    ]

    print(f"[ok] wrote enriched panel to {out_path}")
    print(f"[ok] engineered columns: {created}")
    for c in created:
        print(f"[info] {c}: non-null={int(df[c].notna().sum())}")


if __name__ == "__main__":
    main()
