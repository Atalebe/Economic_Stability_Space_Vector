from __future__ import annotations

from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans

from .plotting import save_dimension_histograms, save_hr_scatter


def run_descriptive_pass(panel_path: Path, figures_dir: Path, reports_dir: Path, cluster_k: int = 5) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(panel_path)

    all_dims = [c for c in ["H", "R", "S", "M"] if c in df.columns]
    used_dims = [c for c in all_dims if df[c].notna().sum() > 0]

    if not used_dims:
        raise ValueError("No non-null dimension columns found for descriptive diagnostics")

    keep = [c for c in ["country_code", "country_name", "year"] if c in df.columns] + all_dims
    work = df[keep].dropna(subset=used_dims).copy()

    if len(work) >= cluster_k:
        km = KMeans(n_clusters=cluster_k, n_init=20, random_state=42)
        work["cluster"] = km.fit_predict(work[used_dims])
    else:
        work["cluster"] = np.nan

    summary = work[used_dims].agg(["mean", "std", "min", "max"]).T
    summary.to_csv(reports_dir / "dimension_summary.csv")

    latest = work.sort_values("year").groupby("country_code", as_index=False).tail(1)

    out_cols = [c for c in ["country_code", "country_name", "year", "H", "R", "S", "M", "cluster"] if c in latest.columns]
    latest[out_cols].to_csv(reports_dir / "latest_country_vectors.csv", index=False)

    cluster_counts = latest["cluster"].value_counts(dropna=False).rename_axis("cluster").reset_index(name="count")
    cluster_counts.to_csv(reports_dir / "latest_cluster_counts.csv", index=False)

    save_dimension_histograms(work, figures_dir)
    if all(c in work.columns for c in ["H", "R"]):
        save_hr_scatter(work, figures_dir)

    with open(reports_dir / "descriptive_headline.txt", "w", encoding="utf-8") as f:
        f.write("Economic Stability Space Vector, descriptive first pass\n")
        f.write(f"Rows used: {len(work)}\n")
        f.write(f"Countries in latest slice: {latest['country_code'].nunique()}\n")
        f.write(f"Clusters requested: {cluster_k}\n")
        f.write(f"Dimensions used: {', '.join(used_dims)}\n")


def run_event_diagnostics(panel_path: Path, crisis_path: Path, reports_dir: Path) -> None:
    reports_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(panel_path)

    if not crisis_path.exists():
        with open(reports_dir / "event_diagnostics.txt", "w", encoding="utf-8") as f:
            f.write("No crisis_events.csv found in data/raw/manual. Event diagnostics skipped.\n")
        return

    crisis = pd.read_csv(crisis_path)
    if "crisis_flag" in df.columns:
        merged = df.copy()
        merged["crisis_flag"] = merged["crisis_flag"].fillna(0)
    else:
        merged = df.merge(crisis, on=["country_code", "year"], how="left")
        merged["crisis_flag"] = merged["crisis_flag"].fillna(0)

    dim_cols = [c for c in ["H", "R", "S", "M"] if c in merged.columns and merged[c].notna().sum() > 0]
    if not dim_cols:
        raise ValueError("No non-null dimension columns found for event diagnostics")

    summary = merged.groupby("crisis_flag")[dim_cols].mean().T
    summary.columns = [f"crisis_{int(c)}" for c in summary.columns]
    summary["delta_crisis_minus_noncrisis"] = summary.get("crisis_1", np.nan) - summary.get("crisis_0", np.nan)
    summary.to_csv(reports_dir / "event_dimension_comparison.csv")

    pre = merged.copy()
    pre["lead_crisis_flag"] = pre.groupby("country_code")["crisis_flag"].shift(-1)
    pre_summary = pre.groupby("lead_crisis_flag")[dim_cols].mean().T
    pre_summary.to_csv(reports_dir / "pre_crisis_dimension_comparison.csv")

    with open(reports_dir / "event_diagnostics.txt", "w", encoding="utf-8") as f:
        f.write("Event diagnostics completed.\n")
        f.write(f"Dimensions used: {', '.join(dim_cols)}\n")
        f.write(f"Crisis rows: {int((merged['crisis_flag'] == 1).sum())}\n")
