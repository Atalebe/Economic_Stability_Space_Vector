from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from .transforms import winsorize_series, zscore_by_year, safe_mean


def _prepare_proxy_matrix(df: pd.DataFrame, candidate_cols: list[str], winsorize_quantiles: tuple[float, float]) -> pd.DataFrame:
    out = df.copy()
    for col in candidate_cols:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
            out[col] = winsorize_series(out[col], winsorize_quantiles[0], winsorize_quantiles[1])
    return out


def construct_dimension_panel(
    panel_path: Path,
    dim_cfg: dict,
    standardize_within_year: bool = True,
    winsorize_quantiles: tuple[float, float] = (0.01, 0.99),
) -> pd.DataFrame:
    df = pd.read_csv(panel_path)

    all_proxy_cols = []
    for section in ["subcomponents", "commitment_subcomponents"]:
        for _, meta in dim_cfg.get(section, {}).items():
            all_proxy_cols.extend(meta.get("proxies", []))
    all_proxy_cols = sorted(set(c for c in all_proxy_cols if c in df.columns))

    df = _prepare_proxy_matrix(df, all_proxy_cols, winsorize_quantiles)
    if standardize_within_year and all_proxy_cols:
        df = zscore_by_year(df, all_proxy_cols)

    # subcomponents
    for sub_name, meta in dim_cfg["subcomponents"].items():
        cols = [c for c in meta["proxies"] if c in df.columns]
        score = safe_mean(df, cols)
        if not meta.get("higher_is_better", True):
            score = -score
        df[sub_name] = score

    # dimensions
    for dim_name, meta in dim_cfg["dimensions"].items():
        df[dim_name] = safe_mean(df, meta["subcomponents"])

    # commitment subcomponents, kept as separate diagnostics for now
    for sub_name, meta in dim_cfg.get("commitment_subcomponents", {}).items():
        cols = [c for c in meta["proxies"] if c in df.columns]
        score = safe_mean(df, cols)
        if not meta.get("higher_is_better", True):
            score = -score
        df[sub_name] = score

    df["vector_norm"] = np.sqrt(np.nansum(np.square(df[[c for c in ["H", "R", "S", "M"] if c in df.columns]]), axis=1))
    return df
