"""EU THETIS-MRV loading and reconciliation.

The MRV export is the objective backbone: verified per-ship annual CO2 for
vessels >5,000 GT calling at EU ports. We aggregate it to company level and
reconcile against each company's self-reported figure to score indicator B4.

THETIS-MRV column names vary by export; map them in config['mrv_columns'].
"""
from __future__ import annotations

import re
from pathlib import Path

# Multipliers to convert a reported figure to metric tonnes.
_UNIT_MULTIPLIERS = [
    (r"\b(?:gigatonnes?|gigatons?|billion\s+tonnes?|billion\s+tons?|bn\s+tonnes?|gt)\b", 1e9),
    # kt patterns are checked BEFORE Mt so "thousand Mt..." resolves to thousands
    (r"\b(?:kilotonnes?|kilotons?|thousand\s+tonnes?|thousand\s+tons?|thousand\s+mt\w*|thousand\s+m|1[,.]?000\s+tonnes?|1[,.]?000\s+tons?|kt)\b", 1e3),
    (r"\b(?:megatonnes?|megatons?|million\s+tonnes?|million\s+tons?|mn\s+tonnes?|m\s+tonnes?|mt)\b", 1e6),
]

# A number with proper thousands separators, or a plain/decimal number.
# Deliberately does NOT let "2024, 2025" merge into 20242025.
_NUM_RE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
# "29.6 (2025)" style value/year pairs
_VALUE_YEAR_RE = re.compile(r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s*[\(\[]\s*(19|20)(\d{2})\s*[\)\]]")


def _unit_multiplier(text):
    for pattern, mult in _UNIT_MULTIPLIERS:
        if re.search(pattern, text):
            return mult
    return 1.0


def _sanitize(text):
    """Strip chemical notation so the '2' in CO2/CO2e isn't read as a number."""
    return re.sub(r"co\s*[2\u2082]\s*e?|ch\s*4|n\s*[2\u2082]\s*o", " ", text)


def parse_co2_tonnes(value, unit=None):
    """Convert a reported CO2 figure to metric tonnes, unit-aware.

    Handles the shapes carriers actually report, including MULTI-YEAR SERIES,
    which B1 commonly returns because its own score counts years:

        44050707                                   + 't CO2e'
        '29.6 (2025), 29.0 (2024)'                 + 'MtCO2e'    -> picks 2025
        '34,416 (2022); ...; 33,953 (2025)'        + '1,000 tonnes'
        '8,149,604 / 9,601,110 / 11,812,726'       + 'tCO2e'     -> picks last
        '2.9, 4.5, 5.5, 5.8'                       + 'million tons'
        'Base year, 2024, 2025'                    -> None (headers, not data)

    Strategy: if the string contains value/year pairs, take the value for the
    LATEST year. Otherwise take the LAST number in the series (reports normally
    run oldest -> newest). Numbers are read from the VALUE only; the unit is used
    solely to pick a multiplier, so a unit like '1,000 tonnes' can't be mistaken
    for data. Returns None if nothing usable is found.
    """
    if value is None:
        return None

    value_text = _sanitize(str(value).lower())
    unit_text = _sanitize(f"{value} {unit or ''}".lower())
    mult = _unit_multiplier(unit_text)

    # 1) value/year pairs -> use the most recent year's value
    pairs = _VALUE_YEAR_RE.findall(value_text)
    if pairs:
        best_year, best_val = -1, None
        for val, cent, yy in pairs:
            year = int(cent + yy)
            if year > best_year:
                best_year, best_val = year, val
        if best_val is not None:
            try:
                return float(best_val.replace(",", "")) * mult
            except ValueError:
                return None

    # 2) otherwise take the last number in the series
    nums = _NUM_RE.findall(value_text)
    if not nums:
        return None
    try:
        candidates = [float(n.replace(",", "")) for n in nums]
    except ValueError:
        return None

    looks_like_year = lambda c: c.is_integer() and 1990 <= c <= 2099
    if all(looks_like_year(c) for c in candidates) and mult == 1.0:
        return None  # the string held only years (e.g. table headers)
    non_years = [c for c in candidates if not (looks_like_year(c) and mult == 1.0)]
    pool = non_years or candidates
    return pool[-1] * mult


def load_mrv_by_company(mrv_dir: str | Path, peers: list[dict], cols: dict) -> dict[str, dict[int, float]]:
    """Return {peer_id: {reporting_year: total_co2_tonnes}}.

    Reads every CSV in mrv_dir so one folder can hold several reporting years
    (e.g. mrv from the 2024 and 2025 publications). Each carrier is later
    reconciled against the MRV year that matches its report's fiscal year, so a
    FY2024 report is checked against 2024 MRV and a FY2025 report against 2025.
    """
    import pandas as pd

    mrv_dir = Path(mrv_dir)
    files = sorted(mrv_dir.glob("*.csv")) if mrv_dir.is_dir() else [mrv_dir]
    if not files:
        return {}

    frames = []
    for f in files:
        d = pd.read_csv(f)
        frames.append(d)
    df = pd.concat(frames, ignore_index=True)

    company_col = cols["company"]
    co2_col = cols["co2_tonnes"]
    period_col = cols["reporting_period"]

    df[co2_col] = pd.to_numeric(
        df[co2_col].astype(str).str.replace(",", "").str.extract(r"([\d.]+)")[0],
        errors="coerce",
    )
    # Normalise reporting period (e.g. "2025.0", "2025") to an int year.
    df["_year"] = pd.to_numeric(
        df[period_col].astype(str).str.extract(r"(\d{4})")[0], errors="coerce"
    ).astype("Int64")

    totals: dict[str, dict[int, float]] = {}
    for peer in peers:
        mask = pd.Series(False, index=df.index)
        for alias in [peer["name"], *peer.get("aliases", [])]:
            mask |= df[company_col].astype(str).str.contains(alias, case=False, na=False)
        # Negative filter: strip group entities that aren't the benchmarked
        # business (e.g. COSCO's bulk/tanker arms, MSC's cruise division).
        for bad in peer.get("exclude_aliases", []):
            mask &= ~df[company_col].astype(str).str.contains(bad, case=False, na=False)
        sub = df.loc[mask, ["_year", co2_col]].dropna(subset=["_year"])
        by_year = sub.groupby("_year")[co2_col].sum()
        year_map = {int(y): float(v) for y, v in by_year.items() if v > 0}
        if year_map:
            totals[peer["id"]] = year_map
    return totals


def reconcile(self_reported_co2: float | None, mrv_co2: float | None, tolerance_pct: float) -> dict:
    """Score B4 from the gap between self-reported and MRV CO2.

    Returns {score, delta_pct, note}. MRV data wins on any conflict.
    Note: MRV covers only EU-touching voyages, so a company's *global* figure
    is legitimately larger; we score the reconciliation, not raw equality.

    A self-reported figure that is orders of magnitude too small is treated as a
    UNIT-PARSING problem, not as evidence of under-reporting. Scoring that as a
    "contradiction" would produce a false greenwashing signal, so it is flagged
    for human review instead.
    """
    if mrv_co2 is None:
        return {"score": None, "delta_pct": None, "note": "no MRV data for company"}
    if self_reported_co2 is None:
        return {"score": 0, "delta_pct": None,
                "note": "no self-reported CO2 parsed from B1 — check B1's value/unit"}

    # Implausibly small => almost certainly a units mismatch (e.g. '4.2' read as
    # tonnes when the report meant 4.2 million tonnes).
    if self_reported_co2 < mrv_co2 / 100:
        return {"score": None, "delta_pct": None,
                "note": (f"self-reported {self_reported_co2:,.0f} t is >100x below MRV "
                         f"{mrv_co2:,.0f} t — probable UNIT ERROR, not a contradiction; "
                         "review B1 before scoring")}

    delta_pct = (self_reported_co2 - mrv_co2) / mrv_co2 * 100.0

    # Self-reported below MRV is a red flag (should be >= EU-only baseline).
    if self_reported_co2 + 1e-9 < mrv_co2 * (1 - tolerance_pct / 100.0):
        return {"score": 0, "delta_pct": delta_pct,
                "note": "self-reported CO2 is below verified EU MRV total — contradicted"}
    if abs(delta_pct) <= tolerance_pct:
        return {"score": 3, "delta_pct": delta_pct, "note": "reconciles within tolerance"}
    if self_reported_co2 > mrv_co2:
        return {"score": 2, "delta_pct": delta_pct,
                "note": "global figure exceeds EU-only MRV as expected; gap plausibly scope-driven"}
    return {"score": 1, "delta_pct": delta_pct, "note": "unexplained gap vs MRV"}
