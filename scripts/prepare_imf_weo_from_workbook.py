#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/raw/manual/WEOhistorical.xlsx")
OUT_PATH = Path("data/raw/manual/imf_weo.csv")

SHEET_MAP = {
    "bca_gdp_bp6": "imf_current_account_pct_gdp",
    # optional later:
    # "ngdp_rpch": "imf_real_gdp_growth",
    # "pcpi_pch": "imf_inflation_pct",
}


def extract_sheet(df: pd.DataFrame, sheet_name: str, output_name: str) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    needed = {"ISOAlpha_3Code", "year"}
    missing = needed.difference(df.columns)
    if missing:
        raise ValueError(f"{sheet_name} missing columns: {sorted(missing)}")

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df[df["year"].notna()].copy()
    df["year"] = df["year"].astype(int)

    df["country_code"] = df["ISOAlpha_3Code"].astype(str).str.strip().str.upper()
    df = df[df["country_code"].notna() & (df["country_code"] != "")].copy()

    def pick_actual_value(row: pd.Series):
        col = f"S{row['year']}{sheet_name}"
        if col in df.columns:
            return row[col]
        return None

    df[output_name] = df.apply(pick_actual_value, axis=1)
    df[output_name] = pd.to_numeric(df[output_name], errors="coerce")

    out = df[["country_code", "year", output_name]].copy()
    out = out.dropna(subset=["country_code", "year", output_name])
    out = out.drop_duplicates(subset=["country_code", "year"], keep="first")
    out = out.sort_values(["country_code", "year"]).reset_index(drop=True)
    return out


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"IMF workbook not found: {RAW_PATH}")

    all_parts = []

    for sheet_name, output_name in SHEET_MAP.items():
        df = pd.read_excel(RAW_PATH, sheet_name=sheet_name)
        tidy = extract_sheet(df, sheet_name=sheet_name, output_name=output_name)
        all_parts.append(tidy)
        print(f"[ok] extracted {sheet_name} -> {output_name}, shape={tidy.shape}")

    if not all_parts:
        raise ValueError("No IMF WEO sheets extracted")

    merged = all_parts[0]
    for part in all_parts[1:]:
        merged = merged.merge(part, on=["country_code", "year"], how="outer")

    merged = merged.sort_values(["country_code", "year"]).reset_index(drop=True)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(OUT_PATH, index=False)

    print(f"[ok] wrote IMF WEO tidy file to {OUT_PATH}")
    print(f"[ok] shape: {merged.shape}")
    print(merged.head(20).to_string(index=False))


if __name__ == "__main__":
    main()
