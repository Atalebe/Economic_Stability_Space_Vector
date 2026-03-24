# Economic_Stability_Space_Vector

A starter research repo for building an **economic homeostatic vector space** around four core dimensions:

- **H**: Resource depth
- **R**: Regenerative capacity
- **S**: Structural stability
- **M**: Memory

This repository is designed for a **data driven, proxy constructed** workflow. It starts with a transparent country-year panel built from official or widely used public data sources, then constructs subcomponents, dimensions, descriptive state-space outputs, and first-pass crisis diagnostics.

## What this repo does now

This initial version is built to:

1. Download a usable baseline panel from the **World Bank Indicators API**.
2. Accept optional manual files for IMF WEO, governance, crisis, or trade complexity inputs.
3. Build a harmonized country-year panel.
4. Construct proxy-based subcomponents and dimensions.
5. Generate first-pass outputs:
   - country-year state vectors
   - dimension summaries
   - simple clustering labels
   - crisis distance diagnostics
   - descriptive plots and reports

## What this repo does not yet do

- It does **not** impose a scalar homeostatic potential by default.
- It does **not** assume one universal weighting scheme.
- It does **not** treat structural commitment as a final scalar yet.

Those are deliberately delayed until the geometry and trajectories prove meaningful.

## Data sources used in this starter version

- **World Bank Indicators API (official)** for core macro series and many baseline proxies. The World Bank provides programmatic access to thousands of time series indicators through its V2 API. citeturn648399search0turn648399search12turn648399search21
- **IMF APIs / WEO download page (official)** are referenced for optional macro backfills and alternative series. IMF states that its data are available through SDMX 2.1 and SDMX 3.0 APIs, and the WEO database page provides downloadable macroeconomic datasets. citeturn648399search1turn648399search28
- **OEC / Economic Complexity data (optional)** can later support productive memory and productive commitment extensions. OEC documents API access and trade-based complexity data, though some advanced access may depend on subscription tier. citeturn648399search2turn648399search5turn648399search8

## Repo layout

```text
Economic_Stability_Space_Vector/
├── configs/
│   ├── indicators.yaml
│   ├── dimensions.yaml
│   └── run_config.yaml
├── data/
│   ├── raw/
│   │   ├── world_bank/
│   │   └── manual/
│   ├── interim/
│   └── processed/
├── logs/
├── outputs/
│   ├── figures/
│   └── reports/
├── scripts/
│   ├── bootstrap_repo.sh
│   ├── download_world_bank.py
│   ├── download_optional_imf_weo.py
│   ├── build_country_panel.py
│   ├── construct_dimensions.py
│   ├── run_descriptive_pass.py
│   └── run_event_diagnostics.py
├── src/economic_stability_space_vector/
│   ├── __init__.py
│   ├── io_utils.py
│   ├── wb_api.py
│   ├── panel_builder.py
│   ├── transforms.py
│   ├── dimensions.py
│   ├── diagnostics.py
│   └── plotting.py
├── tests/
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Quick start

```bash
cd Economic_Stability_Space_Vector
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash scripts/bootstrap_repo.sh
python scripts/download_world_bank.py --start-year 1995 --end-year 2024
python scripts/build_country_panel.py
python scripts/construct_dimensions.py
python scripts/run_descriptive_pass.py
python scripts/run_event_diagnostics.py
```

## Optional manual files

Place optional files in `data/raw/manual/`. The starter pipeline can ingest these if present:

- `imf_weo.csv` or `imf_weo.xlsx`
- `wgi.csv`
- `crisis_events.csv`
- `eci_country_year.csv`

Templates and expected columns are documented in:

- `data/raw/manual/README.md`
- `configs/indicators.yaml`

## Suggested first research mode

Run the baseline World Bank-only version first. That will give you:

- a transparent panel,
- a first pass at H, R, S, M,
- plots of country trajectories,
- early crisis distance and clustering outputs.

Then add optional files one by one and watch how the geometry changes. That is the clean way to let the data squeeze the theory rather than letting the theory bully the data.
# Economic_Stability_Space_Vector
