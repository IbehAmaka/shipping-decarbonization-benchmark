#!/usr/bin/env python3
"""One-command audit for the Phase 5 sign-off.

Scans every data/extracted/{carrier}.json and prints ONLY the values a human
should eyeball before publishing — instead of opening eleven files by hand.

    python verify.py

It surfaces, per carrier:
  - MOCK results         (not a real extraction — re-run without --mock)
  - NO REPORT READ       (PDF missing/misnamed — every score is a false 0)
  - B4 CONTRADICTION     (self-reported CO2 below verified MRV — greenwashing signal)
  - UNVERIFIED CITATION  (claimed a figure but the quote didn't match the page; capped at 1)
  - PARSE ERROR          (extractor returned unparseable JSON)
  - KEYWORD MISS         (no candidate pages matched — may be a real 0 or a tuning gap)

Clean, verified indicators are not printed. Exit code is non-zero if anything
needs attention, so it can gate a publish step if you want.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

EXTRACTED = Path(__file__).parent / "data" / "extracted"

# Colors only when attached to an interactive terminal that supports them.
if os.name == "nt":
    os.system("")  # enables ANSI escape processing in modern Windows terminals
_USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
if _USE_COLOR:
    RED = "\033[91m"; YEL = "\033[93m"; CYN = "\033[96m"; GRN = "\033[92m"; DIM = "\033[2m"; END = "\033[0m"
else:
    RED = YEL = CYN = GRN = DIM = END = ""


def no_report_read(rows: list[dict]) -> bool:
    """D4 density justification reveals whether a PDF was actually read."""
    for r in rows:
        if r.get("indicator") == "D4":
            j = str(r.get("score_justification", ""))
            return "over 1 pages" in j or "over 0 pages" in j
    return False


def audit_file(path: Path) -> dict:
    rows = json.loads(path.read_text())
    carrier = path.stem
    issues = {"mock": [], "b4": [], "unverified": [], "parse": [], "keyword": []}
    verified_ok = 0

    is_mock = any("mock" in (r.get("flags") or []) for r in rows)

    for r in rows:
        ind = r.get("indicator")
        flags = r.get("flags") or []
        note = str(r.get("score_justification", ""))

        if "mock" in flags:
            continue  # whole-file mock handled at summary level
        if ind == "B4" and r.get("score") == 0 and ("contradict" in note.lower() or "below" in note.lower()):
            issues["b4"].append((ind, r.get("score"), note))
        elif "unverified_citation" in flags:
            issues["unverified"].append((ind, r.get("score"), r.get("page"), r.get("quote_snippet"), note))
        elif "parse_error" in flags:
            issues["parse"].append((ind, note))
        elif "no_candidate_pages" in flags:
            issues["keyword"].append((ind, note))
        elif r.get("disclosed") and r.get("citation_verified"):
            verified_ok += 1

    return {"carrier": carrier, "rows": rows, "issues": issues,
            "verified_ok": verified_ok, "is_mock": is_mock,
            "no_report": no_report_read(rows)}


def main() -> int:
    if not EXTRACTED.exists() or not list(EXTRACTED.glob("*.json")):
        print("No extraction files in data/extracted/ — run the benchmark first.")
        return 1

    total_flags = 0
    print(f"\n{'='*64}\n  PHASE 5 AUDIT — values needing your sign-off\n{'='*64}")

    for path in sorted(EXTRACTED.glob("*.json")):
        a = audit_file(path)
        iss = a["issues"]
        n = sum(len(v) for v in iss.values())

        header_bits = [f"{a['verified_ok']} verified"]
        if a["is_mock"]:
            header_bits.append(f"{RED}MOCK — not real data{END}")
        if a["no_report"]:
            header_bits.append(f"{RED}NO REPORT READ{END}")
        status = GRN + "clean" + END if (n == 0 and not a["is_mock"] and not a["no_report"]) else ""
        print(f"\n{CYN}{a['carrier']}{END}  ({', '.join(header_bits)}) {status}")

        if a["is_mock"]:
            print(f"  {RED}! This file is mock output. Re-run `python run.py` (no --mock).{END}")
            total_flags += 1
            continue
        if a["no_report"]:
            print(f"  {RED}! No PDF was read — check the filename in data/reports/ matches this carrier.{END}")
            total_flags += 1

        for ind, score, note in iss["b4"]:
            print(f"  {RED}B4  CONTRADICTION{END}  score={score}  {note}")
        for ind, score, page, quote, note in iss["unverified"]:
            q = (quote[:70] + "…") if quote and len(quote) > 70 else (quote or "—")
            print(f"  {YEL}{ind}  UNVERIFIED CITATION{END}  score={score}  p.{page}")
            print(f"       claimed quote: {DIM}{q}{END}")
            print(f"       -> open p.{page} of the report and confirm this exists")
        for ind, note in iss["parse"]:
            print(f"  {YEL}{ind}  PARSE ERROR{END}  {note}")
        for ind, note in iss["keyword"]:
            print(f"  {DIM}{ind}  keyword miss — no candidate pages (real 0, or tune keywords){END}")

        total_flags += len(iss["b4"]) + len(iss["unverified"]) + len(iss["parse"]) + len(iss["keyword"])

    print(f"\n{'='*64}")
    if total_flags:
        print(f"  {total_flags} item(s) need review before publishing.")
    else:
        print(f"  {GRN}No flags — but still spot-check a few cited pages by hand.{END}")
    print(f"{'='*64}\n")
    return 1 if total_flags else 0


if __name__ == "__main__":
    sys.exit(main())
