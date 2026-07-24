#!/usr/bin/env python3
"""Convert the official EU MRV 'Publication of information' .xlsx into the flat
CSV the benchmark pipeline expects (data/mrv/mrv.csv).

The source file has a 3-row stacked header and 113 columns. We keep only:
  - Company name   (group 'Company' -> leaf 'Name', col index 9)
  - Total CO2       (leaf 'Total CO\u2082 emissions [m tonnes]', col index 28)
  - Reporting Period(group 'Ship' -> leaf 'Reporting Period', col index 3)
and emit them under the ASCII headers config/benchmark_config.json already maps.

'[m tonnes]' = metric tonnes per ship (NOT million). Attribution is by DoC/ISM
operator name, which is a directional proxy for the commercial brand, not exact.

Usage:
    python prep_mrv.py /path/to/EU_MRV_Publication_of_information.xlsx
    # writes data/mrv/mrv.csv
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

# Fixed column positions in the EMSA publication layout (0-based, row-3 leaves).
SHIP_REPORTING_PERIOD = 3
COMPANY_NAME = 9
TOTAL_CO2 = 28
FIRST_DATA_ROW = 4  # rows 1-3 are the stacked header

OUT_COMPANY = "Company"
OUT_CO2 = "Total CO2 emissions [m tonnes]"
OUT_PERIOD = "Reporting Period"


def convert(xlsx_path: str | Path, out_dir: str | Path) -> tuple[Path, int]:
    """Read the EMSA xlsx, write data/mrv/mrv_<year>.csv, return (path, rows)."""
    import re
    from openpyxl import load_workbook

    wb = load_workbook(str(xlsx_path), read_only=True, data_only=True)
    out_dir = Path(out_dir)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows_out: list[list] = []
    years: dict[int, int] = {}
    for sheet in wb.sheetnames:              # 'Full ERs' + 'Partial ERs'
        ws = wb[sheet]
        for i, row in enumerate(ws.iter_rows(values_only=True), start=1):
            if i < FIRST_DATA_ROW:
                continue
            company = row[COMPANY_NAME] if len(row) > COMPANY_NAME else None
            co2 = row[TOTAL_CO2] if len(row) > TOTAL_CO2 else None
            period = row[SHIP_REPORTING_PERIOD] if len(row) > SHIP_REPORTING_PERIOD else None
            if not company:
                continue
            try:
                co2 = float(co2)
            except (TypeError, ValueError):
                co2 = 0.0
            m = re.search(r"(\d{4})", str(period))
            if m:
                years[int(m.group(1))] = years.get(int(m.group(1)), 0) + 1
            rows_out.append([str(company).strip(), co2, period])

    year = max(years, key=years.get) if years else "unknown"   # modal reporting year
    out_csv = out_dir / f"mrv_{year}.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([OUT_COMPANY, OUT_CO2, OUT_PERIOD])
        w.writerows(rows_out)
    return out_csv, len(rows_out)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else None
    if not src:
        sys.exit("usage: python prep_mrv.py <EU_MRV_Publication.xlsx>")
    out_dir = Path(__file__).parent / "data" / "mrv"
    path, n = convert(src, out_dir)
    print(f"Wrote {n:,} ship rows -> {path}")
    print("Run this once per MRV year (2024 and 2025); the pipeline reads all "
          "mrv_*.csv in data/mrv/ and matches each carrier to its report year.")
