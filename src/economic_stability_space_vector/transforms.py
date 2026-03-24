from __future__ import annotations

import numpy as np
import pandas as pd


def winsorize_series(s: pd.Series, lower_q: float, upper_q: float) -> pd.Series:
    if s.dropna().empty:
        return s
    lo = s.quantile(lower_q)
    hi = s.quantile(upper_q)
    return s.clip(lower=lo, upper=hi)


def zscore_by_year(df: pd.DataFrame, columns: list[str], year_col: str = "year") -> pd.DataFrame:
    out = df.copy()
    for col in columns:
        out[col] = out.groupby(year_col)[col].transform(
            lambda x: (x - x.mean()) / x.std(ddof=0) if x.std(ddof=0) not in (0, np.nan) else x * np.nan
        )
    return out


def safe_mean(df: pd.DataFrame, cols: list[str]) -> pd.Series:
    available = [c for c in cols if c in df.columns]
    if not available:
        return pd.Series(np.nan, index=df.index)
    return df[available].mean(axis=1, skipna=True)
