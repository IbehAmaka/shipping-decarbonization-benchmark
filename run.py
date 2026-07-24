#!/usr/bin/env python3
"""Run the shipping decarbonization benchmark end to end.

    python run.py                      # full real run: PDFs in data/reports + MRV in data/mrv
    python run.py --mock               # dry run: no API, no PDFs — proves the plumbing
    python run.py --year 2025          # override benchmark year
    python run.py --only hmm           # re-extract ONLY hmm; reuse cached results for the rest
    python run.py --only hmm,zim       # re-extract several; comma-separated ids
    python run.py --reuse-cache        # extract only carriers missing a cached result

The leaderboard is always rebuilt for the whole peer set so rankings stay
consistent — but --only/--reuse-cache skip the slow PDF-reading + API extraction
for carriers whose evidence is already cached in data/extracted/{id}.json.
A single-company fix becomes ~2 minutes instead of a full ~30-minute run.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from pipeline import pdf_reader, mrv, extractor, scorer, outputs

ROOT = Path(__file__).parent
CFG = ROOT / "config" / "benchmark_config.json"


def load_config(year: int | None) -> dict:
    cfg = json.loads(CFG.read_text())
    if year:
        cfg["benchmark_year"] = year
    return cfg


def load_cached(pid: str, extracted_dir: Path) -> dict[str, dict] | None:
    """Rebuild a {indicator_id: result} map from a prior run's cached JSON."""
    path = extracted_dir / f"{pid}.json"
    if not path.exists():
        return None
    try:
        rows = json.loads(path.read_text())
        return {r["indicator"]: r for r in rows if "indicator" in r}
    except (json.JSONDecodeError, KeyError):
        return None


def extract_company(peer: dict, cfg: dict, indicators: list[dict], reports_dir: Path,
                    mrv_totals: dict, year: int, mock: bool) -> dict[str, dict]:
    """Full extraction for one carrier: read PDF, score each indicator, cross-check MRV."""
    pid, pname = peer["id"], peer["name"]
    pages: list[dict] = []
    if not mock:
        pdf_path = pdf_reader.find_report_pdf(reports_dir, peer)
        if pdf_path:
            pages = pdf_reader.extract_pages(
                pdf_path,
                ocr_if_sparse=cfg.get("ocr_if_sparse", True),
                min_avg_chars=cfg.get("ocr_min_avg_chars_per_page", 200),
            )
            print(f"{pname}: read {len(pages)} pages from {pdf_path.name}")
        else:
            print(f"{pname}: no report PDF found — indicators score 0 unless MRV applies.")

    results: dict[str, dict] = {}

    for ind in indicators:
        if ind["type"] == "computed_mrv":
            continue  # handled after we know self-reported CO2
        if ind["type"] == "computed_density":
            dp = pdf_reader.count_data_points(pages) if pages else 0
            pagecount = max(len(pages), 1)
            density = dp / pagecount
            score = 0 if density < 3 else 1 if density < 8 else 2 if density < 20 else 3
            results[ind["id"]] = {"indicator": ind["id"], "value": round(density, 1),
                                  "unit": "data points/page", "score": score,
                                  "score_justification": f"{dp} numeric points over {pagecount} pages",
                                  "citation_verified": True, "flags": [], "page": None,
                                  "quote_snippet": None, "disclosed": density > 0}
            continue

        cands = pdf_reader.select_candidate_pages(pages, ind.get("keywords", []),
                                                  cfg["candidate_pages_per_indicator"]) if pages else []
        res = extractor.extract_indicator(pname, ind, cands, cfg["model"], mock=mock)
        results[ind["id"]] = res

    results["B4"] = compute_b4(peer, results, mrv_totals, cfg, year)
    return results


def compute_b4(peer, results, mrv_totals, cfg, year):
    """Derive the MRV cross-check from cached B1 evidence + current MRV data.

    B4 is COMPUTED, never cached: it depends on the MRV files and on parsing
    rules that change independently of the extraction. Recomputing it on every
    run (including --reuse-cache) means a fixed parser or an updated MRV export
    is reflected immediately, at zero API cost.
    """
    b1 = results.get("B1", {}) or {}
    self_reported_co2 = (mrv.parse_co2_tonnes(b1.get("value"), b1.get("unit"))
                         if b1.get("disclosed") else None)
    report_year = peer.get("report_year", year)
    peer_mrv = mrv_totals.get(peer["id"], {})
    mrv_co2 = peer_mrv.get(report_year)

    if peer.get("mrv_reconcilable", True) is False:
        b4 = {"score": None, "delta_pct": None,
              "note": f"B4 excluded — {peer.get('mrv_note', 'not reconcilable in EU MRV')}"}
    else:
        b4 = mrv.reconcile(self_reported_co2, mrv_co2, cfg["mrv_reconciliation_tolerance_pct"])
        if mrv_co2 is None and peer_mrv:
            b4["note"] = f"no {report_year} MRV data for company (have years {sorted(peer_mrv)})"

    return {"indicator": "B4", "score": b4["score"], "value": b4["delta_pct"],
            "unit": f"% vs {report_year} MRV", "score_justification": b4["note"],
            "citation_verified": b4["score"] is not None, "flags": [],
            "page": None, "quote_snippet": None, "disclosed": b4["score"] is not None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true", help="deterministic dry run, no API/PDFs")
    ap.add_argument("--year", type=int, default=None)
    ap.add_argument("--only", type=str, default=None,
                    help="comma-separated peer ids to re-extract; others reuse cached results")
    ap.add_argument("--reuse-cache", action="store_true",
                    help="extract only carriers missing a cached result; reuse the rest")
    args = ap.parse_args()

    only_set = {s.strip() for s in args.only.split(",")} if args.only else None

    cfg = load_config(args.year)
    year = cfg["benchmark_year"]
    indicators = cfg["indicators"]
    peers = cfg["peers"]

    reports_dir = ROOT / "data" / "reports"
    mrv_dir = ROOT / "data" / "mrv"
    extracted_dir = ROOT / "data" / "extracted"
    scores_dir = ROOT / "data" / "scores"
    out_dir = ROOT / "outputs"
    for d in (extracted_dir, scores_dir, out_dir):
        d.mkdir(parents=True, exist_ok=True)

    if only_set:
        unknown = only_set - {p["id"] for p in peers}
        if unknown:
            print(f"Warning: --only ids not in peer set (ignored): {sorted(unknown)}")

    # --- MRV backbone (year-aware) -----------------------------------------
    mrv_totals: dict[str, dict[int, float]] = {}
    if not args.mock:
        mrv_files = list(mrv_dir.glob("*.csv")) if mrv_dir.exists() else []
        if mrv_files:
            mrv_totals = mrv.load_mrv_by_company(mrv_dir, peers, cfg["mrv_columns"])
            years = sorted({y for m in mrv_totals.values() for y in m})
            print(f"MRV: aggregated CO2 for {len(mrv_totals)} companies across years {years}")
        else:
            print("MRV: no export found in data/mrv/ — B4 will be null for all companies.")

    scored_rows = []
    for peer in peers:
        pid = peer["id"]

        # Decide: re-extract this carrier, or reuse its cached evidence?
        reuse = False
        if not args.mock:
            if only_set is not None:
                reuse = pid not in only_set
            elif args.reuse_cache:
                reuse = load_cached(pid, extracted_dir) is not None

        if reuse:
            cached = load_cached(pid, extracted_dir)
            if cached is None:
                print(f"{peer['name']}: no cached result — extracting instead.")
                results = extract_company(peer, cfg, indicators, reports_dir, mrv_totals, year, args.mock)
                outputs.write_extractions(pid, list(results.values()), extracted_dir)
            else:
                print(f"{peer['name']}: reused cached result (skipped extraction).")
                results = cached
                # B4 is derived, not extracted — always recompute it.
                results["B4"] = compute_b4(peer, results, mrv_totals, cfg, year)
                outputs.write_extractions(pid, list(results.values()), extracted_dir)
        else:
            results = extract_company(peer, cfg, indicators, reports_dir, mrv_totals, year, args.mock)
            outputs.write_extractions(pid, list(results.values()), extracted_dir)

        row = scorer.score_company(peer, results, indicators)
        row["report_year"] = peer.get("report_year", year)
        scored_rows.append(row)

    ranked = scorer.build_matrix(scored_rows)

    # persist scored matrix into scores/ too, so deltas can find prior years
    csv_path = outputs.write_scores_csv(ranked, indicators, out_dir, year)
    outputs.write_scores_csv(ranked, indicators, scores_dir, year)
    heat = outputs.write_heatmap(ranked, out_dir, year)
    board = outputs.write_leaderboard(ranked, out_dir, year)
    deltas = outputs.write_deltas(ranked, scores_dir, out_dir, year)
    method = outputs.write_methodology(cfg, out_dir)

    print("\nWrote:")
    for p in (csv_path, heat, board, deltas, method):
        print(f"  {p.relative_to(ROOT)}")
    print(f"\nTop of the board ({year}):")
    for r in ranked[:5]:
        print(f"  {r['rank']}. {r['company']:<26} {r['total']}")


if __name__ == "__main__":
    main()
