#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import requests


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download or copy an IMF WEO file into data/raw/manual."
    )
    parser.add_argument("--url", default=None, help="Direct CSV/XLSX URL if available")
    parser.add_argument("--local-file", default=None, help="Local CSV/XLSX file to copy")
    parser.add_argument("--outfile", default="data/raw/manual/imf_weo.csv")
    args = parser.parse_args()

    out = Path(args.outfile)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.local_file:
        shutil.copy2(args.local_file, out)
        print(f"[ok] copied local IMF file to {out}")
        return

    if args.url:
        r = requests.get(args.url, timeout=120)
        r.raise_for_status()
        out.write_bytes(r.content)
        print(f"[ok] downloaded IMF file to {out}")
        return

    raise SystemExit(
        "Provide either --local-file or --url. This script is intentionally conservative because IMF file endpoints can vary over time."
    )


if __name__ == "__main__":
    main()
