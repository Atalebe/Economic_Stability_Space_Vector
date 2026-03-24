#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import re
import pandas as pd

RAW_PATH = Path("data/raw/manual/wgi_raw.csv")
OUT_PATH = Path("data/raw/manual/wgi.csv")

SERIES_MAP = {
    "GOV_WGI_GE.EST": "wgi_government_effectiveness",
    "GOV_WGI_RL.SC": "wgi_rule_of_law",
}

YEAR_RE = re.compile(r"^(\d{4})\s*\[YR\d{4}\]$")


def main() -> None:
    df = pd.read_csv(RAW_PATH, dtype=str)
    df.columns = [str(c).strip() for c in df.columns]

    if "Series Code" not in df.columns or "Country Code" not in df.columns:
        raise ValueError(
            f"Expected 'Series Code' and 'Country Code' columns. Got: {df.columns.tolist()[:20]}"
        )

    df = df[df["Series Code"].isin(SERIES_MAP.keys())].copy()

    if df.empty:
        raise ValueError(
            "No matching WGI estimate series found. Check that the raw file contains "
            "GOV_WGI_GE.EST and GOV_WGI_RL.EST."
        )

    df = df.rename(columns={
        "Country Code": "country_code",
        "Series Code": "series_code",
    })

    year_cols = []
    year_name_map = {}
    for c in df.columns:
        m = YEAR_RE.match(str(c))
        if m:
            year_cols.append(c)
            year_name_map[c] = int(m.group(1))

    if not year_cols:
        raise ValueError(
            f"No year columns found. Example columns: {df.columns.tolist()[:20]}"
        )

    long_df = df[["country_code", "series_code"] + year_cols].melt(
        id_vars=["country_code", "series_code"],
        value_vars=year_cols,
        var_name="year_col",
        value_name="value",
    )

    long_df["year"] = long_df["year_col"].map(year_name_map)
    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce")
    long_df = long_df.dropna(subset=["country_code", "year", "value"]).copy()
    long_df["year"] = long_df["year"].astype(int)
    long_df["variable"] = long_df["series_code"].map(SERIES_MAP)

    tidy = long_df.pivot_table(
        index=["country_code", "year"],
        columns="variable",
        values="value",
        aggfunc="first",
    ).reset_index()

    tidy.columns.name = None
    tidy = tidy.sort_values(["country_code", "year"]).reset_index(drop=True)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    tidy.to_csv(OUT_PATH, index=False)

    print(f"[ok] wrote tidy WGI file to {OUT_PATH}")
    print(f"[ok] shape: {tidy.shape}")
    print(f"[ok] columns: {tidy.columns.tolist()}")
    print(tidy.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
