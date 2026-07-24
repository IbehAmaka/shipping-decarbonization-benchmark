#!/usr/bin/env python3
"""Diagnose every carrier's B4 (MRV cross-check) score. No API calls.

Shows, per carrier, the three things that decide B4:
  1. what B1 reported (raw value + unit, and what it parses to in tonnes)
  2. what the MRV dataset holds for that carrier and year
  3. the resulting score and why

    python diagnose_b4.py

It also lists which MRV operator names matched each carrier's aliases, so you can
confirm the name matching is finding the right ships (and only those).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).parent
CFG = ROOT / "config" / "benchmark_config.json"
EXTRACTED = ROOT / "data" / "extracted"
MRV_DIR = ROOT / "data" / "mrv"

from pipeline import mrv as mrv_mod


def matched_operator_names(peer, cols, max_show=6):
    """Which DoC/operator names in the MRV files matched this carrier's aliases?"""
    import pandas as pd
    files = sorted(MRV_DIR.glob("*.csv"))
    if not files:
        return []
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    col = cols["company"]
    mask = pd.Series(False, index=df.index)
    for alias in [peer["name"], *peer.get("aliases", [])]:
        mask |= df[col].astype(str).str.contains(alias, case=False, na=False)
    excluded = 0
    for bad in peer.get("exclude_aliases", []):
        hit = df[col].astype(str).str.contains(bad, case=False, na=False)
        excluded += int((mask & hit).sum())
        mask &= ~hit
    names = df.loc[mask, col].astype(str).value_counts()
    return list(names.items())[:max_show], int(mask.sum()), excluded


def main() -> int:
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    peers = cfg["peers"]
    cols = cfg["mrv_columns"]
    tol = cfg["mrv_reconciliation_tolerance_pct"]
    default_year = cfg["benchmark_year"]

    if not list(MRV_DIR.glob("*.csv")):
        print("No mrv_*.csv in data/mrv/ — run prep_mrv.py on your .xlsx first.")
        return 1

    totals = mrv_mod.load_mrv_by_company(MRV_DIR, peers, cols)
    print("\n" + "=" * 74)
    print("  B4 DIAGNOSIS — why each carrier scored what it did")
    print("=" * 74)

    causes = {}
    for peer in peers:
        pid = peer["id"]
        ry = peer.get("report_year", default_year)
        f = EXTRACTED / f"{pid}.json"
        print(f"\n{peer['name']}  (FY{ry})")

        if not f.exists():
            print("   no extraction file — not yet run")
            continue
        rows = {r.get("indicator"): r for r in json.loads(f.read_text(encoding="utf-8"))}

        b1 = rows.get("B1", {})
        raw_val, raw_unit = b1.get("value"), b1.get("unit")
        parsed = mrv_mod.parse_co2_tonnes(raw_val, raw_unit)
        print(f"   B1 reported : value={raw_val!r}  unit={raw_unit!r}")
        print(f"   B1 parsed   : {f'{parsed:,.0f} t' if parsed else 'COULD NOT PARSE'}")

        peer_mrv = totals.get(pid, {})
        mrv_co2 = peer_mrv.get(ry)
        if peer_mrv:
            print(f"   MRV years   : {', '.join(f'{y}: {v:,.0f} t' for y, v in sorted(peer_mrv.items()))}")
        else:
            print("   MRV years   : NONE — carrier name matched no ships")
        print(f"   MRV @FY{ry}  : {f'{mrv_co2:,.0f} t' if mrv_co2 else 'not available'}")

        if peer.get("mrv_reconcilable", True) is False:
            res = {"score": None, "delta_pct": None,
                   "note": f"B4 excluded by config — {peer.get('mrv_note', '')}"}
        else:
            res = mrv_mod.reconcile(parsed, mrv_co2, tol)
        cached = rows.get("B4", {}).get("score", "?")
        print(f"   -> score {res['score']} (cached: {cached})")
        print(f"      {res['note']}")

        # classify the cause
        if peer.get("mrv_reconcilable", True) is False:
            cause = "B4 deliberately excluded (documented)"
        elif mrv_co2 is None:
            cause = "MRV name matching found nothing"
        elif parsed is None:
            cause = "B1 value/unit could not be parsed"
        elif res["score"] is None:
            cause = "probable UNIT ERROR in B1"
        elif res["score"] == 0:
            cause = "genuine contradiction (verify by hand!)"
        else:
            cause = "OK"
        causes.setdefault(cause, []).append(peer["name"])

        names, ships, excluded = matched_operator_names(peer, cols)
        if names:
            extra = f"  ({excluded} rows removed by exclude_aliases)" if excluded else ""
            print(f"   MRV matched {ships} ship-rows after exclusions{extra}:")
            for nm, cnt in names:
                print(f"      {cnt:>5} x  {nm}")
        elif peer.get("exclude_aliases"):
            print("   MRV matched 0 ship-rows after exclusions — exclusions may be too broad")

    print("\n" + "=" * 74)
    print("  SUMMARY BY CAUSE")
    for cause, who in sorted(causes.items()):
        print(f"   {cause}: {', '.join(who)}")
    print("=" * 74 + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
