from __future__ import annotations

from pathlib import Path
import pandas as pd


def _load_indicator_csv(path: Path, value_name: str) -> pd.DataFrame:
    df = pd.read_csv(path)

    required = {"country_name", "country_code", "year", "value"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")

    df = df[["country_name", "country_code", "year", "value"]].copy()
    df = df[df["country_code"].notna()].copy()
    df = df[df["year"].notna()].copy()

    df["country_code"] = df["country_code"].astype(str).str.strip()
    df["country_name"] = df["country_name"].astype(str).str.strip()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    df = df[df["year"].notna()].copy()
    df["year"] = df["year"].astype(int)

    df = df.sort_values(["country_code", "year", "country_name"]).drop_duplicates(
        subset=["country_code", "year"], keep="first"
    )

    df = df.rename(columns={"value": value_name})
    return df


def _resolve_manual_path(path_str: str, manual_dir: Path) -> Path:
    p = Path(path_str)
    if p.exists():
        return p
    candidate = manual_dir / p.name
    return candidate


def _load_manual_csv(path: Path, merge_keys: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path)

    missing = [k for k in merge_keys if k not in df.columns]
    if missing:
        raise ValueError(f"{path} missing merge keys: {missing}")

    if "country_code" in df.columns:
        df["country_code"] = df["country_code"].astype(str).str.strip()
        df = df[df["country_code"].notna()].copy()

    if "year" in df.columns:
        df["year"] = pd.to_numeric(df["year"], errors="coerce")
        df = df[df["year"].notna()].copy()
        df["year"] = df["year"].astype(int)

    df = df.drop_duplicates(subset=merge_keys, keep="first").copy()
    return df


def build_country_year_panel(
    world_bank_dir: Path,
    manual_dir: Path,
    indicators_cfg: dict,
) -> pd.DataFrame:
    wb_map = (
        indicators_cfg.get("world_bank")
        or indicators_cfg.get("world_bank_indicators")
        or indicators_cfg.get("sources", {}).get("world_bank")
        or indicators_cfg.get("indicators", {}).get("world_bank")
        or {}
    )

    if not wb_map:
        raise ValueError(
            "No world_bank indicators found in configs/indicators.yaml. "
            "Expected one of: world_bank, world_bank_indicators, "
            "sources.world_bank, or indicators.world_bank"
        )

    pieces: list[pd.DataFrame] = []

    for _, variable_name in wb_map.items():
        csv_path = world_bank_dir / f"{variable_name}.csv"
        if not csv_path.exists():
            print(f"[warn] missing World Bank file for {variable_name}: {csv_path}")
            continue

        df = _load_indicator_csv(csv_path, variable_name)
        print(
            f"[info] loaded {variable_name}: shape={df.shape}, "
            f"countries={df['country_code'].nunique()}, years={df['year'].nunique()}"
        )
        pieces.append(df)

    if not pieces:
        raise RuntimeError("No indicator files were loaded successfully")

    country_name_map = pd.concat(
        [p[["country_code", "country_name"]] for p in pieces],
        ignore_index=True,
    )
    country_name_map = country_name_map.drop_duplicates(subset=["country_code"], keep="first")

    value_frames = []
    for p in pieces:
        cols = [c for c in p.columns if c != "country_name"]
        value_frames.append(p[cols].copy())

    panel = value_frames[0]
    for df in value_frames[1:]:
        panel = panel.merge(df, on=["country_code", "year"], how="outer")

    panel = panel.merge(country_name_map, on="country_code", how="left")

    # Merge optional manual files
    manual_cfg = indicators_cfg.get("manual_optional_files", {})
    for manual_name, meta in manual_cfg.items():
        path = _resolve_manual_path(meta["path"], manual_dir)
        merge_keys = meta.get("merge_keys", ["country_code", "year"])

        if not path.exists():
            print(f"[warn] manual file not found for {manual_name}: {path}")
            continue

        manual_df = _load_manual_csv(path, merge_keys=merge_keys)
        print(
            f"[info] loaded manual {manual_name}: shape={manual_df.shape}, "
            f"merge_keys={merge_keys}"
        )
        panel = panel.merge(manual_df, on=merge_keys, how="left")

    value_cols = [c for c in panel.columns if c not in {"country_name", "country_code", "year"}]
    panel = panel[["country_name", "country_code", "year"] + value_cols]
    panel = panel.sort_values(["country_code", "year"]).reset_index(drop=True)

    print(
        f"[ok] final panel shape={panel.shape}, "
        f"countries={panel['country_code'].nunique()}, years={panel['year'].nunique()}"
    )

    return panel
