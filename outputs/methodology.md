# Container-Line Decarbonization Benchmark — Methodology

**2025 edition** · Published July 2026

---

## 1. Purpose

This benchmark scores the world's largest container shipping lines on how well
their public sustainability reporting addresses decarbonization — with particular
weight on **regulatory readiness**, given that 2025 was the first year in which
the EU's maritime climate rules (EU ETS full phase-in, FuelEU Maritime) carried
real financial consequences.

It measures **disclosure quality against a fixed rubric**, cross-checked where
possible against independently verified emissions data. It does not measure
operational carbon performance directly, and a high score means a carrier
discloses well — not necessarily that it emits less.

---

## 2. Peer set

Ten carriers, selected by fleet capacity and reporting availability.

| Carrier | Tier | Report FY |
|---|---|---|
| CMA CGM | Private | 2025 |
| Yang Ming | Listed | 2024 |
| Hapag-Lloyd | Listed | 2025 |
| COSCO Shipping | Listed | 2025 |
| ZIM | Listed | 2025 |
| A.P. Moller-Maersk | Listed | 2025 |
| OOIL / OOCL | Listed | 2025 |
| MSC | Private | 2024 |
| Evergreen Marine | Listed | 2024 |
| Ocean Network Express (ONE) | Private | 2025 |

**Tier matters for scoring.** MSC, CMA CGM and ONE do not publish financial
filings, so two financial indicators (A2 EU ETS exposure, C5 decarbonization
capex) are marked *not disclosable* and removed from their denominator rather
than scored zero. They are not penalised for the absence of documents they do
not publish.

**HMM was excluded** from this edition. The English-language document available
was a nine-page summary rather than a full sustainability report, and the
complete report is published in Korean. Including it would have produced a
misleading score. It is a candidate for the next edition.

---

## 3. Data sources

1. **Carrier sustainability reports** — the latest full report published by each
   carrier, downloaded from the company's own website.
2. **EU MRV (THETIS-MRV)** — the European Commission's published database of
   *verified* per-ship annual CO₂ for vessels over 5,000 GT calling at EU ports.
   Used as an independent check on self-reported emissions (indicator B4).

Where a carrier's self-reported figure and the verified MRV data conflict, **the
MRV data takes precedence.**

---

## 4. Reporting period

The benchmark covers each carrier's most recent published report. Because
sustainability reporting runs on a lag, and carriers publish on different
schedules, **the peer set spans two fiscal years**: seven carriers on FY2025 and
three (Yang Ming, MSC, Evergreen) on FY2024.

The fiscal year is stated for every carrier in the leaderboard, and each carrier's
MRV cross-check uses the MRV data for **its own** reporting year. Comparisons
across different fiscal years should be read with that caveat.

---

## 5. Scoring framework

Every indicator is scored **0–3** against fixed written anchors:

| Score | Meaning |
|---|---|
| 0 | Not disclosed |
| 1 | Qualitative mention only, no figures |
| 2 | Quantified but partial (single year, some categories, or a figure without a strategy) |
| 3 | Quantified, complete and comparable |

The rubric rewards **specificity and verifiability, not ambition**. A carrier
writing at length about its climate commitment without figures scores 1; a carrier
publishing a plain data table scores 3.

### Pillars and weights

| Pillar | Focus | Weight |
|---|---|---|
| **A** | Regulatory readiness & compliance exposure | 30 |
| **B** | Decarbonization performance | 30 |
| **C** | Transition credibility | 25 |
| **D** | Transparency & governance | 15 |

### Indicators

| ID | Indicator | Weight |
|---|---|---|
| A1 | CII rating profile | 8 |
| A2 | EU ETS exposure *(financial)* | 8 |
| A3 | FuelEU Maritime position | 9 |
| A4 | EEXI compliance | 5 |
| B1 | Absolute Scope 1 trend | 7 |
| B2 | Carbon intensity trend | 7 |
| B3 | Scope 3 completeness | 6 |
| B4 | MRV cross-check *(computed)* | 10 |
| C1 | Net-zero + interim targets | 5 |
| C2 | SBTi validation | 5 |
| C3 | Green orderbook share | 5 |
| C4 | Alternative fuel actually burned | 6 |
| C5 | Decarbonization capex *(financial)* | 4 |
| D1 | Framework alignment | 4 |
| D2 | Third-party assurance | 4 |
| D3 | Disclosure granularity | 3 |
| D4 | Numeric density *(computed)* | 4 |

Two indicator pairs are designed to work together:

- **C3 vs C4** separates ships *ordered* from fuel *actually burned* — a carrier
  can hold a large dual-fuel orderbook while consuming almost no alternative fuel.
- **D4 vs report length** captures the "long report, few numbers" pattern by
  measuring quantified data points per page.

### Calculation

```
company total = 100 × Σ(weight × score/3) ÷ Σ(weight)
```

taken over **applicable** indicators only. Pillar scores use the same formula
within each pillar.

---

## 6. Verification

Extraction is performed by a large language model reading the report text, with
four controls:

1. **Every scored value carries a citation** — a verbatim quote plus the page it
   came from.
2. **Citations are machine-verified** against the text of the cited page. A value
   whose quote cannot be located is flagged and its score capped at 1.
3. **Computed indicators are recalculated on every run** rather than cached, so
   corrections to parsing or source data propagate immediately.
4. **Human sign-off.** All flagged values were reviewed manually, and a sample of
   unflagged values was hand-checked against the source PDFs to confirm the quote
   was present, the value accurate, and the score correctly applied.

Manual verification changed the results materially during preparation. In one
case a carrier's initial score was based on a short summary document rather than
its full report; substituting the correct document moved it six places. Documents
were subsequently checked for completeness and comparability.

---

## 7. Limitations

These are stated plainly because they affect how the results should be read.

### 7.1 MRV attributes emissions to the legal operator, not the brand
EU MRV records emissions against the Document of Compliance holder — the legal
ship-management entity — rather than the commercial carrier brand. For most
carriers this maps cleanly. For two it does not:

- **COSCO Shipping** — the container line is not separately identifiable; entities
  matching "COSCO" in MRV are predominantly the group's bulk, tanker and
  specialised-carrier arms.
- **Ocean Network Express** — its vessels report under other operator names and
  could not be attributed at all.

**Both carriers are excluded from indicator B4**, which is removed from their
denominator rather than scored zero.

### 7.2 Partial coverage affects two carriers' totals
Because B4 (weight 10) is excluded for COSCO and ONE, their totals are calculated
across 90 weight points rather than 100. This mechanically benefits a carrier
whose remaining scores average above roughly 67%. **COSCO's ranking should be read
as partial coverage**, not as directly comparable to fully-covered carriers.

### 7.3 B4 is a contradiction check, not a graded scale
A carrier's *global* Scope 1 emissions will always substantially exceed its
*EU-scope* MRV total, so the top score is effectively unreachable and a score of 2
is the normal, healthy result. B4 functions as a detector for figures that are
implausibly low relative to independently verified data, not as a means of
separating good performers from better ones.

### 7.4 Document scope
Only sustainability reports were assessed. Some indicators — particularly C5
(decarbonization capex) and parts of A2 (EU ETS exposure) — are commonly disclosed
in annual reports or securities filings that were outside this scope. A low score
on those indicators means *not disclosed in the sustainability report*, not
necessarily not disclosed anywhere.

### 7.5 One figure is not relied upon
COSCO's reported Scope 1 figure is implausibly small for a global container
carrier and is likely drawn from a subset table. It is not cited in any published
finding, and B4 is excluded for that carrier in any case.

### 7.6 Page references
Citations refer to the **physical page index of the PDF**, not the printed page
number in the document footer. These frequently differ.

### 7.7 What this does not measure
This benchmark scores *disclosure*, not operational emissions performance. A
carrier could reduce emissions substantially while reporting poorly, and score
low here.

---

## 8. Reproducibility

The benchmark is generated by an automated pipeline: reports and the MRV export
are ingested, each indicator is extracted with a citation, citations are verified,
scores are computed against the fixed rubric, and outputs are regenerated.

The rubric is **frozen within an edition**. Any change to indicators, weights or
anchors starts a new version, so year-over-year comparisons remain valid.

Corrections are welcome. If a carrier believes a score misrepresents its
disclosure, the specific indicator and page reference can be checked directly
against the cited evidence.
