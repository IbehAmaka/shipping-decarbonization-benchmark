# Shipping decarbonization benchmark

Turns a folder of carrier sustainability-report PDFs plus an EU THETIS-MRV export
into a scored, cited, publishable benchmark matrix. Built to be re-run every year.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY= "input your key"
```

## Layout

```
config/benchmark_config.json   peer set, indicators, weights, rubric anchors, MRV column map
data/reports/                  carrier report PDFs (filename must contain the carrier name)
data/mrv/                      THETIS-MRV CSV export (one file)
pipeline/                      pdf_reader, mrv, extractor, scorer, outputs
run.py                         orchestrator
```

## Run

```bash
python run.py --mock     # dry run: no API, no PDFs — proves the plumbing end to end
python run.py            # real run
python run.py --year 2026
```

Outputs land in `outputs/`: `benchmark_{year}.csv`, `heatmap_{year}.png`,
`leaderboard_{year}.md`, `deltas_{year}.md`, `methodology.md`. Per-company
evidence with citations is written to `data/extracted/{company}.json`, and a copy
of the scored matrix is kept in `data/scores/` so next year's `deltas` can find it.

## How scoring works

Each indicator is scored 0–3 against fixed anchors defined in the config.
Company total = weighted mean of **applicable** indicators, rescaled to 0–100.

Three indicator types:
- **llm** — Claude extracts the value from the report's candidate pages and proposes
  a score, returning a verbatim quote + page number.
- **computed_mrv** (B4) — self-reported CO₂ is reconciled against the aggregated MRV
  total. MRV wins on conflict; a self-reported figure *below* the verified EU-only
  total is flagged and scored 0.
- **computed_density** (D4) — numeric data points per page (the "long report, few
  numbers" tell).

## Guardrails baked in

- Every LLM-extracted value must carry a quote that is **verified against the cited
  page**. Unverifiable claims are capped at score 1 and flagged `unverified_citation`.
- Missing data is scored 0 (`not disclosed`); financial indicators a private carrier
  can't file are dropped from its denominator (`not disclosable`), not penalised.
- Nothing is fabricated: no candidate pages → score 0 with a reason.

## Tuning

- Edit weights, keywords, and rubric anchors in `config/benchmark_config.json`.
  Keep the rubric frozen within a year; bump the year to re-run.
- `model` and `candidate_pages_per_indicator` are also in the config.
- For scanned or very table-heavy reports, consider swapping the text extraction in
  `pipeline/extractor.py` for the Anthropic API's native PDF document input (higher
  fidelity on tables, at higher token cost).

## Human-in-the-loop

Review `data/extracted/*.json` for any `flags` before publishing — especially
`unverified_citation` and B4 contradictions. Treat the AI pass as a first draft an
analyst signs off, not ground truth.
