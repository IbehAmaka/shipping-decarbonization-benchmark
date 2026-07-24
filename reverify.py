#!/usr/bin/env python3
"""Re-verify cached citations against the FULL reports — no API calls.

The first real run used a strict matcher that falsely flagged real quotes (and
capped their scores). This re-checks every cached quote_snippet against the whole
report with the hardened matcher, so you can confirm the fix on your own data
before deciding whether to spend a full re-run.

    python reverify.py

For each carrier it re-reads data/reports/<pdf>, re-matches every cached quote,
clears false unverified_citation flags, corrects page numbers, and (where the
raw model_score was saved) restores the score the cap had lowered. Scores that
were capped by the OLD extractor (no model_score saved) are marked
`rerun_for_score` — do one `python run.py` to restore those correctly.
"""
from __future__ import annotations

import json
from pathlib import Path

from pipeline import pdf_reader, extractor

ROOT = Path(__file__).parent
CFG = ROOT / "config" / "benchmark_config.json"
EXTRACTED = ROOT / "data" / "extracted"
REPORTS = ROOT / "data" / "reports"


def main() -> int:
    cfg = json.loads(CFG.read_text())
    peers = {p["id"]: p for p in cfg["peers"]}
    files = sorted(EXTRACTED.glob("*.json"))
    if not files:
        print("No extraction files in data/extracted/ — run the benchmark first.")
        return 1

    tot_newly = tot_still = tot_norerun = 0
    for f in files:
        pid = f.stem
        peer = peers.get(pid)
        if peer is None:
            continue
        rows = json.loads(f.read_text())
        pdf = pdf_reader.find_report_pdf(REPORTS, peer)
        if not pdf:
            print(f"{pid:<14} no report PDF found — skipped")
            continue
        pages = pdf_reader.extract_pages(pdf)

        newly = still = 0
        for r in rows:
            q = r.get("quote_snippet")
            if not q:
                continue
            verified, mp = extractor.match_quote(q, pages)
            flags = r.get("flags") or []
            r["citation_verified"] = verified
            if verified:
                if mp:
                    r["page"] = mp
                if "unverified_citation" in flags:
                    flags.remove("unverified_citation")
                    newly += 1
                    if "model_score" in r:
                        r["score"] = r["model_score"]          # undo the false cap
                    elif "rerun_for_score" not in flags:
                        flags.append("rerun_for_score")
                        tot_norerun += 1
            elif r.get("disclosed") and "unverified_citation" not in flags:
                flags.append("unverified_citation")
                still += 1
            r["flags"] = flags

        f.write_text(json.dumps(rows, indent=2))
        tot_newly += newly
        tot_still += still
        print(f"{pid:<14} {len(pages):>4} pages | {newly:>3} citations now verify | {still:>3} still unverified")

    print("\n" + "=" * 60)
    print(f"  {tot_newly} previously-flagged citations are REAL (found in report)")
    print(f"  {tot_still} remain genuinely unverified — eyeball these")
    if tot_norerun:
        print(f"  {tot_norerun} had capped scores with no saved raw score:")
        print(f"     run `python run.py` once to restore them correctly.")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
