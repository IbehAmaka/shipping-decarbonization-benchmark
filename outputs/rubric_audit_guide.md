# Scoring rubric — audit guide

How to read a score and check it against the source PDF. Every indicator is
scored **0–3**; weights sum to exactly 100.

---

## The universal ladder

Almost every indicator follows the same logic. Internalise this and you can score
most things without looking up the specific anchor:

| Score | What it means | What it looks like in the PDF |
|---|---|---|
| **0** | Silence | The topic isn't mentioned at all |
| **1** | Words | Mentioned, but no numbers — "we are committed to…", "we monitor…" |
| **2** | Partial numbers | A figure exists, but it's incomplete — one year only, some categories, a number with no strategy |
| **3** | Complete, comparable numbers | Multi-year, full breakdown, or quantified *and* accompanied by a plan |

**The rubric rewards specificity and verifiability — not ambition or sentiment.**
A company writing three passionate pages about its climate commitment with no
figures scores 1. A company printing one dry table scores 3.

> **Audit instinct:** if you find yourself impressed by the *prose*, you're
> probably looking at a 1. If you're looking at a *table*, you're probably
> looking at a 2 or 3.

---

## How scores roll up

1. Each indicator scores 0–3.
2. Converted to a percentage of its weight: `weight × (score ÷ 3)`.
3. Pillar score = weighted mean of its indicators, rescaled 0–100.
4. Company total = weighted mean of **all applicable** indicators, rescaled 0–100.

| Pillar | Name | Weight |
|---|---|---|
| **A** | Regulatory readiness & compliance exposure | 30 |
| **B** | Decarbonization performance | 30 |
| **C** | Transition credibility | 25 |
| **D** | Transparency & governance | 15 |

**"Applicable" matters.** A2 (EU ETS exposure) and C5 (decarbonization capex) are
marked *financial*. Private carriers with no financial filings — **MSC, CMA CGM,
ONE** — have these dropped from their denominator entirely. They are *not
disclosable*, not *not disclosed*, so those carriers aren't penalised. Don't go
hunting for them in a private carrier's report.

**Weights tell you what to audit first.** B4 (10) and A3 (9) carry the most; D3
(3) and C5 (4) the least. If you only have time to check a few values, check the
heavy ones.

---

## Pillar A — Regulatory readiness (weight 30)

*Is this carrier disclosing where it actually stands against the 2025 rulebook?*
This is the pillar most companies fail, and the most interesting one.

### A1 — CII rating profile (weight 8)
**Asks:** does the carrier disclose its fleet's Carbon Intensity Indicator ratings?

| Score | In the PDF |
|---|---|
| 0 | No mention of CII at all |
| 1 | "We monitor our CII performance" — no numbers |
| 2 | Some rating data, but incomplete (e.g. only "most vessels rated A–C") |
| 3 | Full breakdown: % or count of fleet in each band A, B, C, D, E |

**Look for:** a bar chart or table with A/B/C/D/E bands.
**Also search:** "Carbon Intensity Indicator" spelled out, not just "CII".

### A2 — EU ETS exposure (weight 8) — *financial, skipped for private carriers*
**Asks:** has the carrier quantified its EU emissions-trading cost or allowance volume?

| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | "We are subject to the EU ETS" — no figures |
| 2 | A partial figure — e.g. *% of emissions falling under trading schemes* |
| 3 | Allowances surrendered/purchased, or the cost in € for the year |

**Look for:** a euro figure, a tonne figure, or "allowances" with a number.
**Also search:** "emission trading scheme(s)", "EUA", "carbon cost".

### A3 — FuelEU Maritime position (weight 9) — *the heaviest A indicator*
**Asks:** does the carrier state its GHG-intensity position against the FuelEU target?

| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | "FuelEU Maritime enters force in 2025" — descriptive only |
| 2 | States its intensity figure or the target, but no compliance strategy |
| 3 | Quantified gap vs target **plus** a pooling/banking/compliance strategy |

**Look for:** `gCO₂e/MJ`, "well-to-wake", "compliance balance", "pooling".
**Note:** the difference between 2 and 3 is *strategy*. A number alone is a 2.

### A4 — EEXI compliance (weight 5)
**Asks:** what share of the fleet meets the Energy Efficiency Existing Ship Index?

| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | "Our vessels comply with EEXI" — no figures |
| 2 | Partial fleet status |
| 3 | Quantified compliant / non-compliant vessel share |

**Also search:** "Energy Efficiency Existing Ship Index", "EEDI".

---

## Pillar B — Decarbonization performance (weight 30)

*Are the actual emissions numbers there, and do they hold up?*

### B1 — Absolute Scope 1 trend (weight 7)
**Asks:** how many consecutive years of Scope 1 GHG data are shown?

| Score | In the PDF |
|---|---|
| 0 | No Scope 1 figure |
| 1 | One year only |
| 2 | Two years |
| 3 | Three or more consecutive years |

> **⚠️ Trap:** you are counting **years**, not judging the quality of the number.
> A single perfectly-audited, beautifully-presented figure is still a **1**.
> Look at the *columns* of the emissions table, not the value.

### B2 — Carbon intensity trend (weight 7)
Same year-counting logic, but for a *normalized* intensity metric.

**Look for:** AER, `gCO₂/TEU-km`, `gCO₂/dwt-nm`, EEOI.
**Trap:** absolute emissions ≠ intensity. If the table shows only total tonnes,
that's B1, not B2.

### B3 — Scope 3 completeness (weight 6)
| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | Scope 3 named, no data |
| 2 | Some categories quantified, with method stated |
| 3 | All material categories quantified, with method |

**Look for:** numbered GHG Protocol categories, "well-to-tank", "value chain".

### B4 — MRV cross-check (weight 10) — **computed, not read from the PDF**
The credibility anchor. Compares the carrier's self-reported CO₂ against the EU's
verified per-ship MRV total.

| Score | Meaning |
|---|---|
| 0 | Self-reported figure is **below** the verified EU-only total — contradicted |
| 1 | Large unexplained gap |
| 2 | Global figure exceeds EU-only MRV, as expected — plausibly scope-driven |
| 3 | Reconciles within tolerance (±10%) |

**Don't audit this against the PDF** — it comes from the MRV dataset. A **0 here
is your most publishable finding**, but verify it isn't a units or scope error
before making anything of it. Note that 2 is the *normal, healthy* result: a
global figure should be larger than an EU-only one.

---

## Pillar C — Transition credibility (weight 25)

*Are the promises backed by anything real?*

### C1 — Net-zero + interim targets (weight 5)
| Score | In the PDF |
|---|---|
| 0 | No target |
| 1 | Long-term target only ("net-zero by 2050") |
| 2 | Long-term plus a vague interim ("significant reductions by 2030") |
| 3 | Long-term **plus a quantified ≤2030 interim** ("−9% by 2030") |

> **⚠️ Trap:** a 3 needs **both**. A bold 2040 net-zero pledge with no numbered
> near-term milestone is a **1**. Distant ambition is cheap; the near-term number
> is the commitment.

### C2 — SBTi validation (weight 5)
| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | "Committed to setting science-based targets" |
| 2 | Targets submitted for validation |
| 3 | **Validated** by SBTi |

**Trap:** "committed" and "validated" are very different stages. Read the exact
verb — that's the whole indicator.

### C3 — Green orderbook share (weight 5)
| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | Qualitative ("we are investing in dual-fuel vessels") |
| 2 | Vessel count only ("18 methanol newbuilds on order") |
| 3 | Expressed as **% of fleet or TEU capacity** |

### C4 — Alternative fuel actually burned (weight 6)
**The anti-greenwashing indicator.**

| Score | In the PDF |
|---|---|
| 0 | No mention |
| 1 | Intends to use ("we will bunker green methanol from 2027") |
| 2 | Pilot volumes ("completed a biofuel trial voyage") |
| 3 | **Volume actually consumed** disclosed (tonnes of alternative fuel burned) |

> **⚠️ The most important trap in the whole rubric: C3 vs C4.**
> C3 = ships **ordered**. C4 = fuel **burned**. A carrier can score 3 on C3 and 0
> on C4 — twenty methanol newbuilds on paper, not a drop of methanol actually
> consumed. That divergence is the single most revealing pattern in the dataset.
> When auditing, always check these two together.

### C5 — Decarbonization capex (weight 4) — *financial, skipped for private carriers*
0 = nothing · 1 = qualitative · 2 = partial figure · 3 = quantified capital allocation.

---

## Pillar D — Transparency & governance (weight 15)

*Can the disclosure be trusted and traced?*

### D1 — Framework alignment (weight 4)
| Score | In the PDF |
|---|---|
| 0 | No framework named |
| 1 | One named (e.g. GRI) |
| 2 | Multiple named |
| 3 | Multiple named **plus a content index / mapping table** |

**Look for:** a "GRI Content Index" or SASB/TCFD mapping table, usually at the back.

### D2 — Third-party assurance (weight 4)
| Score | In the PDF |
|---|---|
| 0 | None |
| 1 | Internal review only |
| 2 | **Limited** assurance |
| 3 | **Reasonable** assurance of emissions data |

> **⚠️ Trap:** "limited" vs "reasonable" is one word and a whole score point.
> Limited assurance is far more common. Find the independent assurance statement
> (usually near the back, on auditor letterhead) and read the exact wording —
> look for "ISAE 3000" and whether it says limited or reasonable.

### D3 — Disclosure granularity (weight 3)
0 = fleet aggregate only · 1 = some segment split · 2 = route or vessel-class
breakdown · 3 = **per-vessel** data.

### D4 — Numeric density (weight 4) — **computed, not read from the PDF**
Numeric data points ÷ page count. Catches the "long report, few numbers" pattern.

| Score | Density |
|---|---|
| 0 | < 3 data points/page |
| 1 | 3–8 |
| 2 | 8–20 |
| 3 | 20+ |

Don't audit this by hand — it's calculated. But it's a good sanity check: a
138-page report scoring 0–1 here is telling you something real.

---

## How to audit a single value — the three-step check

For any indicator in `data/extracted/{carrier}.json`:

**1. Is the citation real?**
Open the cited page and find the `quote_snippet`.
→ *Use the PDF's physical page number, not the printed folio.* Cited "page 26"
means the 26th page of the file, which may be printed as page 48.

**2. Does the value match?**
Compare the `value` field to what the page actually says. Check the unit too.

**3. Does the score match the anchor?**
Re-read the anchor for that indicator and ask: does the evidence on this page
genuinely earn this number? Most scoring errors are a 3 given for what is really
a 2 — a figure present but incomplete, or a number without the strategy.

Also read the `flags` field:

| Flag | Meaning |
|---|---|
| *(empty)* | Clean — extracted and citation verified |
| `unverified_citation` | Quote couldn't be found; score capped at 1 — check by hand |
| `no_candidate_pages` | The keyword search never found pages to read. **This is not a real zero** — it may be a keyword gap |
| `parse_error` | Model output was unreadable; re-run that carrier |
| `mock` | Not real data — this file came from a `--mock` run |

> **The single most important distinction:** *"looked and found nothing"* (a real
> 0) versus *"never looked"* (`no_candidate_pages`). Only the first is a finding.

---

## Quick reference

| ID | Indicator | W | The one thing that separates 2 from 3 |
|---|---|---|---|
| A1 | CII rating profile | 8 | Full A–E band breakdown |
| A2 | EU ETS exposure | 8 | Allowance volume or € cost |
| A3 | FuelEU position | 9 | A compliance **strategy**, not just a number |
| A4 | EEXI compliance | 5 | Quantified fleet share |
| B1 | Scope 1 trend | 7 | Three+ years of columns |
| B2 | Intensity trend | 7 | Three+ years of columns |
| B3 | Scope 3 | 6 | All material categories, not some |
| B4 | MRV cross-check | 10 | *Computed* — reconciles within ±10% |
| C1 | Targets | 5 | A **quantified ≤2030** interim |
| C2 | SBTi | 5 | "Validated", not "submitted" |
| C3 | Green orderbook | 5 | Expressed as % of fleet/TEU |
| C4 | Fuel actually burned | 6 | Volume **consumed**, not ordered |
| C5 | Decarb capex | 4 | A full quantified figure |
| D1 | Frameworks | 4 | A content index/mapping table |
| D2 | Assurance | 4 | "Reasonable", not "limited" |
| D3 | Granularity | 3 | Per-vessel data |
| D4 | Numeric density | 4 | *Computed* — 20+ data points/page |

**Heaviest first:** B4 (10) → A3 (9) → A1, A2 (8) → B1, B2 (7) → B3, C4 (6).
If time is short, audit those.
