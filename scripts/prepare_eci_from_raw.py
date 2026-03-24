#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/manual/eci_raw.csv")
OUT_PATH = Path("data/raw/manual/eci_country_year.csv")


def main() -> None:
    df = pd.read_csv(RAW_PATH)

    expected = {"year", "country_id", "eci"}
    missing = expected.difference(df.columns)
    if missing:
        raise ValueError(f"ECI raw file missing columns: {sorted(missing)}")

    df = df.rename(columns={"country_id": "country_code"}).copy()

    keep_cols = [c for c in ["country_code", "year", "eci"] if c in df.columns]
    df = df[keep_cols].copy()

    df["country_code"] = df["country_code"].astype(str).str.strip().str.upper()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["eci"] = pd.to_numeric(df["eci"], errors="coerce")

    df = df.dropna(subset=["country_code", "year", "eci"]).copy()
    df["year"] = df["year"].astype(int)

    df = df.drop_duplicates(subset=["country_code", "year"], keep="first").copy()
    df = df.sort_values(["country_code", "year"]).reset_index(drop=True)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)

    print(f"[ok] wrote tidy ECI file to {OUT_PATH}")
    print(f"[ok] shape: {df.shape}")
    print(df.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
