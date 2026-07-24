# CLAUDE.md — Container Shipping Decarbonization Benchmark

> Project instructions for Claude Code. This file is read automatically on every
> run. It defines the peer set, the scoring rubric, the data sources, and the
> methodology rules that keep the benchmark consistent across companies and across
> annual refreshes.

## 1. Project goal

Produce a **recurring, defensible benchmark** of the major container shipping lines
on decarbonization readiness and performance. Output feeds a LinkedIn analysis
series. The benchmark must be:

- **Reproducible** — same rubric applied to every company, every year.
- **Auditable** — every scored value cites its source (report + page, or dataset).
- **Primary-data-anchored** — company claims are cross-checked against the EU's
  verified per-ship MRV data, not taken at face value.

Refresh cadence is tied to the EU compliance calendar (see §7), which also supplies
the annual news hook for each post.

## 2. Peer set

### Tier 1 — Core benchmark (listed, financial filings + sustainability reports)
- A.P. Moller–Maersk (Copenhagen) — net-zero target 2040
- Hapag-Lloyd (Frankfurt) — net-zero target 2045
- ZIM Integrated Shipping (NYSE) — files Form 20-F, ESG reports since 2018
- COSCO Shipping (HK/Shanghai)
- Evergreen Marine (Taiwan)
- Yang Ming (Taiwan)
- HMM (Korea)
- Orient Overseas / OOCL (OOIL, HK)

### Tier 2 — Include, flag as "private / report-only" (no financial filings)
- MSC (Mediterranean Shipping Company)
- CMA CGM
- ONE (Ocean Network Express)

> Together the top three (MSC, Maersk, CMA CGM) hold ~48% of global capacity, so
> Tier 2 cannot be dropped — but score their financial-exposure indicators as
> "not disclosable" rather than "not disclosed" where filings simply don't exist.

## 3. Scoring rubric

Score each indicator 0–3. **0 = not disclosed / not addressed. 1 = qualitative
mention only. 2 = quantified but partial or unverified. 3 = quantified, verified /
assured, and comparable.** Pillar weights in brackets. Company score = weighted mean,
rescaled 0–100.

### Pillar A — Regulatory readiness & compliance exposure [30%]
- **A1 CII rating profile** — discloses fleet share by CII rating band (A–E). 3 = full
  band breakdown; 1 = mentions CII without numbers.
- **A2 EU ETS exposure** — discloses allowance volume/cost or modelled exposure for the
  compliance year. (Score "not disclosable" for Tier 2 privates without filings.)
- **A3 FuelEU Maritime position** — discloses GHG-intensity vs the FuelEU target and any
  pooling/banking strategy. 3 = quantified gap + strategy.
- **A4 EEXI compliance** — discloses fleet EEXI status / non-compliant vessel share.

### Pillar B — Decarbonization performance (quantitative core) [30%]
- **B1 Absolute Scope 1 trend** — reports Scope 1 GHG for ≥3 consecutive years.
- **B2 Carbon intensity trend** — reports a normalized intensity metric (AER, gCO₂/dwt-nm,
  or gCO₂/TEU-km) year-over-year.
- **B3 Scope 3 completeness** — discloses material Scope 3 categories with method.
- **B4 MRV cross-check** — self-reported CO₂ reconciles with EU THETIS-MRV per-ship data
  (>5,000 GT ships calling at EU ports). 3 = reconciles within tolerance; 0 = unreconcilable
  or contradicted by MRV. *This indicator is the credibility anchor of the whole benchmark.*

### Pillar C — Transition credibility [25%]
- **C1 Net-zero + interim targets** — target year AND a near-term (≤2030) interim target.
- **C2 SBTi validation** — targets validated by the Science Based Targets initiative.
- **C3 Green orderbook** — dual-fuel / green-methanol / ammonia newbuilds as % of fleet or TEU.
- **C4 Fuel actually burned** — alternative-fuel volume *consumed* (not just ordered). Penalize
  "orderbook theatre" where big orders exist but zero low-carbon fuel is actually used.
- **C5 Decarbonization capex** — capital allocated to transition, disclosed.

### Pillar D — Transparency & governance [15%]
- **D1 Framework alignment** — GRI / SASB / TCFD-ISSB / CSRD alignment stated and applied.
- **D2 Third-party assurance** — emissions data externally assured (limited or reasonable).
- **D3 Disclosure granularity** — vessel- or route-level data vs fleet-aggregate only.
- **D4 Numeric density** — hard data points per page (report substance vs length). Flags the
  "long report, few numbers" pattern. Compute as: quantified ESG data points ÷ report pages.

## 4. Data sources (priority order)

1. **EU THETIS-MRV** — verified per-ship annual CO₂ and fuel for vessels >5,000 GT calling at
   EU ports. Objective backbone; overrides company self-reporting on conflict.
2. **Company sustainability / ESG reports** (latest full year) — PDF, in `/data/reports/`.
3. **Financial filings** — annual reports, SEC 20-F (ZIM), for ETS exposure and capex.
4. **SBTi Target Dashboard** — validation status.
5. **IMO / classification-society data** — CII, EEXI where published.

> Do NOT invent figures. If a value is absent, record `null` and score the indicator 0
> (or "not disclosable" for Tier-2 financial indicators). Never estimate a company's number
> and present it as reported.

## 5. Pipeline (what Claude Code runs each cycle)

1. **Ingest** — read every PDF in `/data/reports/` and the MRV export in `/data/mrv/`.
2. **Extract** — for each company, pull each indicator into `/data/extracted/{company}.json`.
   Every extracted value MUST carry `{value, unit, source_file, page, quote_snippet}`.
   Record `null` + reason when absent.
3. **Cross-check (B4)** — reconcile self-reported CO₂ against MRV totals; log deltas.
4. **Score** — apply §3 rubric → `/data/scores/{year}.csv` (companies × indicators + pillar
   scores + total).
5. **Build outputs** — see §6.
6. **Audit pass** — re-open 3 random scored values per company and confirm the cited page
   supports the score. Flag any that don't. **Human reviews the flag list before publishing.**

## 6. Output artifacts

- `outputs/benchmark_{year}.csv` — full scored matrix.
- `outputs/heatmap_{year}.png` — companies × pillars.
- `outputs/leaderboard_{year}.md` — ranked table + 3 headline findings.
- `outputs/methodology.md` — rubric + data sources + tolerances (publish alongside posts;
  transparency is part of the credibility).
- `outputs/deltas_{year}.md` — biggest movers vs prior year (this is the recurring-post engine).

## 7. Recurring cadence (EU compliance calendar = your posting calendar)

- **Jan–Mar** — FuelEU verification + EU ETS verified-emissions submissions land → fresh data.
- **~Apr–Jun** — FuelEU penalties issued → "who paid" post.
- **~Sep** — EU ETS allowance surrender deadline → exposure/cost post.
- **Rolling** — IMO Net-Zero Framework negotiations (adoption was deferred to Oct 2026) →
  policy-reaction posts.

Refresh the benchmark when new verified data lands (Q1) and re-run `deltas` at each milestone.

## 8. Methodology guardrails (non-negotiable)

- Cite source + page for every scored value. No citation → score 0.
- MRV verified data wins over self-reported data on any conflict.
- Distinguish **not disclosed** (scored 0) from **not disclosable** (Tier-2 financial indicators).
- Never fabricate or estimate a figure and attribute it to a company.
- Where you construct any derived metric (e.g. numeric density), label it clearly as *your*
  calculation, not the company's disclosure.
- Keep the rubric frozen within a benchmark year; version it if you change it between years so
  trends stay comparable.
