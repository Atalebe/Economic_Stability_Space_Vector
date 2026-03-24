from __future__ import annotations

from pathlib import Path
import time
import requests
import pandas as pd

BASE = "https://api.worldbank.org/v2/country/all/indicator/{indicator}"

HEADERS = {
    "User-Agent": "Economic-Stability-Space-Vector/0.1 (+research pipeline)"
}


def fetch_indicator(indicator: str, start_year: int, end_year: int, max_retries: int = 3) -> pd.DataFrame:
    params = {
        "format": "json",
        "per_page": 20000,
        "date": f"{start_year}:{end_year}",
    }
    url = BASE.format(indicator=indicator)

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=120)
            r.raise_for_status()
            payload = r.json()

            if not isinstance(payload, list) or len(payload) < 2:
                raise ValueError(f"Unexpected World Bank response for {indicator}: {payload}")

            rows = []
            for item in payload[1]:
                if item.get("date") is None:
                    continue
                year = int(item["date"])
                if year < start_year or year > end_year:
                    continue

                country = item.get("country", {})
                rows.append(
                    {
                        "country_name": country.get("value"),
                        "country_code": item.get("countryiso3code"),
                        "year": year,
                        "value": item.get("value"),
                    }
                )

            return pd.DataFrame(rows)

        except Exception as e:
            last_err = e
            print(f"[warn] World Bank fetch failed for {indicator}, attempt {attempt}/{max_retries}")
            print(f"[warn] URL: {url}")
            print(f"[warn] params: {params}")
            print(f"[warn] error: {repr(e)}")
            if attempt < max_retries:
                time.sleep(2 * attempt)

    raise RuntimeError(f"Failed World Bank fetch for {indicator} after {max_retries} attempts") from last_err


def download_world_bank_bundle(
    indicator_map: dict[str, str],
    start_year: int,
    end_year: int,
    outdir: Path,
) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    manifest = []
    failures = []

    for code, name in indicator_map.items():
        print(f"[info] downloading {code} -> {name}")
        try:
            df = fetch_indicator(code, start_year, end_year)
            outfile = outdir / f"{name}.csv"
            df.to_csv(outfile, index=False)
            manifest.append(
                {
                    "indicator_code": code,
                    "variable": name,
                    "rows": len(df),
                    "file": str(outfile),
                    "status": "ok",
                }
            )
            print(f"[ok] wrote {outfile} rows={len(df)}")
        except Exception as e:
            failures.append(
                {
                    "indicator_code": code,
                    "variable": name,
                    "error": repr(e),
                }
            )
            manifest.append(
                {
                    "indicator_code": code,
                    "variable": name,
                    "rows": 0,
                    "file": "",
                    "status": "failed",
                }
            )
            print(f"[fail] {code} -> {name}: {e}")

    pd.DataFrame(manifest).to_csv(outdir / "manifest.csv", index=False)

    if failures:
        pd.DataFrame(failures).to_csv(outdir / "failures.csv", index=False)
        print(f"[warn] {len(failures)} indicators failed, see {outdir / 'failures.csv'}")
    else:
        print("[ok] all World Bank indicators downloaded successfully")
