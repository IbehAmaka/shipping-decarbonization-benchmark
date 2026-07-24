"""Turn per-indicator results into pillar scores and a 0-100 company total.

Company total = 100 * sum(weight_i * score_i/3) / sum(weight_i), taken over
*applicable* indicators only. Financial indicators that a Tier-2 private simply
cannot disclose are marked not-applicable and dropped from that company's
denominator, so privates aren't penalised for lacking filings.
"""
from __future__ import annotations


def _applicable(indicator: dict, peer: dict, result: dict) -> bool:
    # Tier-2 privates: financial indicators are "not disclosable", not "not disclosed".
    if indicator.get("financial") and peer["tier"] == 2:
        return False
    if result.get("score") is None:  # e.g. B4 with no MRV data for the company
        return False
    return True


def score_company(peer: dict, results: dict[str, dict], indicators: list[dict]) -> dict:
    """results: {indicator_id: result-dict}. Returns pillar scores + total + row."""
    pillar_num: dict[str, float] = {}
    pillar_den: dict[str, float] = {}
    total_num = total_den = 0.0
    row: dict = {"company": peer["name"], "tier": peer["tier"]}

    for ind in indicators:
        res = results.get(ind["id"], {"score": None})
        row[ind["id"]] = res.get("score")
        if not _applicable(ind, peer, res):
            continue
        w = ind["weight"]
        contrib = w * (res["score"] / 3.0)
        p = ind["pillar"]
        pillar_num[p] = pillar_num.get(p, 0) + contrib
        pillar_den[p] = pillar_den.get(p, 0) + w
        total_num += contrib
        total_den += w

    for p in ("A", "B", "C", "D"):
        row[f"pillar_{p}"] = round(100 * pillar_num.get(p, 0) / pillar_den[p], 1) if pillar_den.get(p) else None
    row["total"] = round(100 * total_num / total_den, 1) if total_den else None
    return row


def build_matrix(scored_rows: list[dict]) -> "list[dict]":
    """Sort companies by total desc and attach rank."""
    ranked = sorted(scored_rows, key=lambda r: (r["total"] is not None, r["total"] or 0), reverse=True)
    for i, r in enumerate(ranked, start=1):
        r["rank"] = i
    return ranked
