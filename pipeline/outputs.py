"""Build the publishable artifacts from the scored matrix."""
from __future__ import annotations

import json
from pathlib import Path


def write_scores_csv(ranked: list[dict], indicators: list[dict], out: Path, year: int) -> Path:
    import pandas as pd

    cols = (["rank", "company", "tier", "report_year"] + [i["id"] for i in indicators]
            + [f"pillar_{p}" for p in "ABCD"] + ["total"])
    df = pd.DataFrame(ranked)
    for c in cols:
        if c not in df.columns:
            df[c] = None
    df = df[cols]
    path = out / f"benchmark_{year}.csv"
    df.to_csv(path, index=False, encoding="utf-8")
    return path


def write_heatmap(ranked: list[dict], out: Path, year: int) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    companies = [r["company"] for r in ranked]
    pillars = ["pillar_A", "pillar_B", "pillar_C", "pillar_D"]
    labels = ["A: Regulatory", "B: Performance", "C: Credibility", "D: Transparency"]
    data = np.array([[ (r.get(p) if r.get(p) is not None else np.nan) for p in pillars] for r in ranked])

    fig, ax = plt.subplots(figsize=(8, 0.5 * len(companies) + 2))
    im = ax.imshow(data, cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(len(labels)), labels, rotation=20, ha="right", fontsize=9)
    ax.set_yticks(range(len(companies)), companies, fontsize=9)
    for i in range(len(companies)):
        for j in range(len(pillars)):
            v = data[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8,
                        color="black" if 25 < v < 75 else "white")
    ax.set_title(f"Container-line decarbonization benchmark — {year}", fontsize=11, pad=12)
    fig.colorbar(im, ax=ax, shrink=0.6, label="Pillar score (0-100)")
    fig.tight_layout()
    path = out / f"heatmap_{year}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def write_leaderboard(ranked: list[dict], out: Path, year: int) -> Path:
    lines = [f"# Container-line decarbonization benchmark — {year}\n",
             "| Rank | Company | FY | Total | A | B | C | D |",
             "|---|---|---|---|---|---|---|---|"]
    for r in ranked:
        fmt = lambda v: "n/a" if v is None else f"{v:.0f}"
        lines.append(f"| {r['rank']} | {r['company']} | {r.get('report_year', '—')} | "
                     f"**{fmt(r['total'])}** | {fmt(r.get('pillar_A'))} | {fmt(r.get('pillar_B'))} | "
                     f"{fmt(r.get('pillar_C'))} | {fmt(r.get('pillar_D'))} |")
    lines += ["", "_Scores are 0-100. **FY** = fiscal year the carrier's report covers; "
              "mixed years are compared with that caveat and each B4 cross-check uses the "
              "matching MRV year. Financial indicators are excluded for private carriers "
              "without filings._"]
    path = out / f"leaderboard_{year}.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_deltas(ranked: list[dict], scores_dir: Path, out: Path, year: int) -> Path:
    """Compare each company's total to the most recent prior year, if present."""
    import pandas as pd

    priors = sorted(int(p.stem.split("_")[1]) for p in scores_dir.glob("benchmark_*.csv")
                    if p.stem.split("_")[1].isdigit() and int(p.stem.split("_")[1]) < year)
    path = out / f"deltas_{year}.md"
    if not priors:
        path.write_text(f"# Movers — {year}\n\nBaseline year: no prior benchmark to compare against yet.\n", encoding="utf-8")
        return path

    prev_year = priors[-1]
    prev = pd.read_csv(scores_dir / f"benchmark_{prev_year}.csv").set_index("company")["total"].to_dict()
    lines = [f"# Movers: {prev_year} → {year}\n", "| Company | Prev | Now | Δ |", "|---|---|---|---|"]
    movers = []
    for r in ranked:
        old = prev.get(r["company"])
        if old is not None and r["total"] is not None:
            movers.append((r["company"], old, r["total"], r["total"] - old))
    for name, old, now, d in sorted(movers, key=lambda x: abs(x[3]), reverse=True):
        lines.append(f"| {name} | {old:.0f} | {now:.0f} | {d:+.0f} |")
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_methodology(config: dict, out: Path) -> Path:
    ind = config["indicators"]
    lines = ["# Methodology\n",
             f"Benchmark year: {config['benchmark_year']}. Model: `{config['model']}`.\n",
             "## Scoring", "Each indicator is scored 0-3 against fixed anchors. "
             "Company total = weighted mean of applicable indicators, rescaled to 0-100. "
             "Every extracted value carries a report + page citation, and the quoted "
             "evidence is verified against the cited page; unverifiable claims are "
             "capped at 1 and flagged. EU MRV verified data overrides self-reporting on "
             "any conflict (indicator B4).\n",
             "## Indicators (weight)", "| ID | Pillar | Indicator | Weight |", "|---|---|---|---|"]
    for i in ind:
        lines.append(f"| {i['id']} | {i['pillar']} | {i['name']} | {i['weight']} |")
    path = out / "methodology.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_extractions(company_id: str, results: list[dict], extracted_dir: Path) -> None:
    (extracted_dir / f"{company_id}.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
