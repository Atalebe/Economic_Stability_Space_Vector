from __future__ import annotations

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def save_dimension_histograms(df: pd.DataFrame, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    for col in ["H", "R", "S", "M"]:
        if col not in df.columns:
            continue
        plt.figure(figsize=(7, 4))
        df[col].dropna().hist(bins=40)
        plt.xlabel(col)
        plt.ylabel("Count")
        plt.title(f"Distribution of {col}")
        plt.tight_layout()
        plt.savefig(outdir / f"hist_{col}.png", dpi=160)
        plt.close()


def save_hr_scatter(df: pd.DataFrame, outdir: Path) -> None:
    if not {"H", "R"}.issubset(df.columns):
        return
    plt.figure(figsize=(6, 5))
    plt.scatter(df["H"], df["R"], s=8, alpha=0.5)
    plt.xlabel("H")
    plt.ylabel("R")
    plt.title("Economic state space, H versus R")
    plt.tight_layout()
    plt.savefig(outdir / "scatter_H_R.png", dpi=160)
    plt.close()
