<div align="center">
  <h1>Has Technological Progress Become Unstuck?</h1>
  <p>
    <a href="#key-takeaways">Key takeaways</a> ·
    <a href="#us-since-1945">Overview</a> ·
    <a href="#sector-by-sector">Sectors</a> ·
    <a href="#explore-the-evidence">Analyses</a> ·
    <a href="#setup">Setup</a> ·
    <a href="downloads/unstuck-pilot.zip">Complete download</a>
  </p>
</div>

---

<!-- BEGIN GENERATED TAKEAWAYS -->
## Key takeaways

**Real progress is evident, but it is uneven across technologies, industries and final outcomes. The evidence supports sectoral advances more clearly than a durable, broad-based post-2011 acceleration.** This is not a verdict that nothing improved: it distinguishes cheaper capabilities, actual deployment and improvements in people's lives. Computing alone cannot settle an argument that already allows computing progress.

**Rising output is not the same as a new growth regime.** Output/hour grew 2.25% a year in 2019-2025, against 1.19% in 2011-2019 and 2.78% in 1947-1973. Recent improvement must be tested against temporary shocks and longer windows.

**Breadth looks different when industries are counted or economically weighted.** 37 of 63 industries had positive measured TFP growth in 2019-2024, versus 39 in 2011-2019. With fixed 2011 nominal weights, positive industries cover 66.7% of the account versus 77.8% before. The mean TFP contribution moved from 0.464 to 0.860 pp/year.

**Plant costs, deployment and household prices answer different questions.** In LBNL's changing project sample, preliminary 2025 solar capex per DC watt changed -72.3% since 2011. Wind plus utility-scale solar reached 17.2% of generation, while real residential electricity prices changed +3.1%.

**Disease-specific progress is not the whole population-health story.** Age-adjusted cancer mortality changed -17.9% since 2011, while period life expectancy gained 0.3 years through 2024. The pre-pandemic 2011-2019 life-expectancy gain was also small: 0.1 years.

**Delivery time tests a different part of physical-world progress.** Published mean one-unit building duration moved from 6.6 months in 2011 to 7.4 in 2025, a +12.1% change.

**Lower relative fares are a genuine but narrow price outcome.** Published airline fares relative to all-items CPI changed -41.1% since 2011; the last endpoint with 12 available monthly observations gives -38.3%.

**Computing needs a capability measure, not just an accounting price index.** The BEA computer-investment price index changed -0.24% in 2011-2025. That does not establish an equivalent change in fixed-task compute performance, software capability or AI adoption.

[Full inference-led synthesis, counterevidence and robustness](reports/overview.md) · [Traceable claim ledger](reports/claims.json)
<!-- END GENERATED TAKEAWAYS -->

## U.S. since 1945

Peter Thiel's stagnation argument already allows rapid progress in computing.
The harder question is whether advances beyond computing have produced sustained,
widespread improvements in what society can do, what gets deployed, and how people
live. This project tests that question rather than assuming stagnation has ended.

The historical frame begins in **1945**, anchored by published GDP, population
and national life-table estimates. It covers real output per person, labor and
total factor productivity, electricity, solar costs, sequencing costs and health.
These measure different parts
of progress; they are **not a composite index or a society-wide verdict**. Annual
economic and electricity observations run through 2025, health outcomes through
2024, while the NHGRI sequencing
workbook ends in May 2022. Partial 2026 productivity quarters remain separate.

<p align="center">
  <img src="publication/substack/real_gdp_per_capita.png" width="1200" alt="U.S. real output per person from actual 1945 observations through 2025, in chained 2017 dollars on a logarithmic scale">
</p>

Higher output levels do not establish accelerating technology or household
welfare. **1945 is a wartime baseline**; the report also compares 1947 and 1950
starts. The [coverage table](reports/historical_coverage.csv) records actual
source starts. Later series are not backcast or filled with zero to manufacture
a common 1945 history.

## Sector by sector

The [sector analysis](sectors/README.md) covers **63 industries in 20
non-overlapping major sectors**, including manufacturing, construction,
transport, utilities, agriculture, information, health, education and government.
It separates within-industry productivity growth, nominal economic size and
the publisher's additive contributions to economy-wide growth. It does not
average industry indexes into a sector score or equate measured TFP with
service quality or causal technological progress.

The comparable current account spans **1997-2024**. Separate **1947-2016
historical research tables** provide postwar context with their experimental,
lower-confidence status explicit; the two vintages are never stitched together.
The [sector comparison](publication/substack/sector_contributions.png),
[historical matrix](publication/substack/sector_history.png), and
[complete industry growth table](reports/industry_productivity_windows.csv)
accompany the report, with every current industry retained.

Direct outcome checks sit alongside the accounts: [home-building duration](publication/substack/construction_time.png)
from 1971, [airline fares relative to overall prices](publication/substack/airline_fares.png)
from 1964, and the [computer-investment price benchmark](publication/substack/computer_prices.png)
from 1959. These cover specific activities, not every service within a sector,
and neither cheaper fares nor an accounting residual identifies a causal
technology effect. The sector report retains definitions, endpoint sensitivities
and the distinction between hardware prices and AI capabilities.

## Explore the evidence

**Economy and productivity:** the [pilot report](reports/pilot.md) compares recent
output-per-hour growth with earlier periods and tests sensitivity to the chosen
window. [Historical comparisons](reports/productivity_windows.csv) and the
[complete annual index](data/processed/productivity_annual.csv) retain the numbers
behind the discussion. Separate [total factor productivity evidence](reports/pilot.md#beyond-the-first-pilot)
tests growth after accounting for combined capital and labor inputs. Its full
1948-2025 history is checked against direct BLS observations from 1987 onward.
[The TFP figure](publication/substack/total_factor_productivity.png) retains the
same five- and ten-year sensitivity comparison, with its own sector coverage.
Causal attribution and the links to wider service outcomes remain open questions.
The [1945-onward macro context](publication/substack/real_gdp_per_capita.png)
uses same-year BEA GDP and population, not median income or output per hour.

**Energy and household costs:** [generation and retail-price evidence](reports/pilot.md)
distinguishes wind and utility-scale solar deployment from the price paid per kWh.
The [electricity figure](publication/substack/electricity.png) keeps the measures
in separate panels, uses inflation-adjusted prices, and marks the 1996 retail
coverage change. It does not estimate renewables' causal effect on prices or bills.
The [Berkeley Lab cost data](data/processed/solar_capex_annual.csv) add installed
PV plant costs; [LCOE estimates](data/processed/solar_lcoe_estimates_annual.csv)
are explicitly modeled, not observed retail prices. Both retain the source's
2024-2025 preliminary-data qualification.
The [installation-cost figure](publication/substack/solar_costs.png) marks the
preliminary points with open circles and dashes rather than treating them as final.
The [postwar energy history](publication/substack/postwar_energy.png) starts
generation at its first observation in 1949 and retail prices in 1960, leaving
the earlier spans blank. Historical coverage changes are marked. The official
2025 CPI annual index is retained, with October's unavailability disclosed.

**Biotechnology and health:** [sequencing production costs](publication/substack/sequencing.png)
document a large technical advance, including the 2008 platform/coverage change.
They are not clinical prices or evidence that sequencing caused better health.
[Observed cancer mortality](data/processed/cancer_mortality_annual.csv) supplies
a separate national outcome measure, age-adjusted to the 2000 U.S. population.
The [mortality figure](publication/substack/cancer_mortality.png) plots observed
death rates, not publisher-modeled trends or projected death counts.
Treatment uptake, other diseases and causal links to new technologies still
require evidence.
The [life-expectancy history](publication/substack/life_expectancy.png) supplies
a broader health outcome from 1945. These are **period life-table estimates**,
not forecasts of how long a birth cohort will actually live.

The [research design](research/README.md) defines capability, deployment and public
benefit as separate tests. The [evidence matrix](reports/evidence_matrix.csv)
records remaining gaps, including fixed-task computing costs, AI adoption,
journey times, fixed-quality building costs and access.

## Working with the charts

The [figure collection](publication/substack/) uses the shared UK Decline visual
language: warm paper, serif type, restrained gridlines, centered headings,
direct labels and italic source notes. The implementation is local to this
repository; no sibling checkout is needed.

[Page-background versions](publication/page_background/) use **#F5F5F5** for an
article page. Only fully opaque source-background pixels change; chart colors,
labels, dimensions and transparency are preserved. The existing
[Margin of Error paper versions](publication/marginoferror/) remain available.
Every figure also has an SVG, [exact plotted CSV](publication/data/),
[caption and alt text](publication/captions.json), and verified article/mobile
previews. All collecting organizations and important qualifications are named
on the figures or in the [data documentation](data/README.md).

## Setup

Use Python 3.12 or newer, from the repository root:

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.lock
```

The archived source inputs support a complete offline rebuild:

```bash
./.venv/bin/python -m unstuck build
./.venv/bin/python -m unstuck analyze
./.venv/bin/python -m unstuck charts
./.venv/bin/python -m unstuck bundle
./.venv/bin/python -m unstuck verify
```

For new observations, run `./.venv/bin/python -m unstuck fetch --refresh` before
rebuilding. Review source vintages, coverage changes and chart exports before
publishing; there is no scheduled automatic refresh yet.

## Data integrity

No API keys are required. Public-source responses, complete selected Berkeley Lab
source sheets, retrieval times, request parameters, rights and hashes are retained
under [`data/raw/`](data/raw/). The full Berkeley Lab workbook remains at its
official download URL; the offline bundle contains all three queried sheets.
The [data documentation](data/README.md) defines populations, units, deflation,
coverage breaks, missingness and reproduction commands. Missing observations
are never replaced with zero or invented extensions.

The [complete download](downloads/unstuck-pilot.zip) contains source data,
normalized observations, analysis tables, figures, documentation and reproduction
code, not metadata alone. Verification checks every archived member against
the published files. Tests and style checks run with:

```bash
./.venv/bin/python -m pytest
./.venv/bin/ruff check .
./.venv/bin/ruff format --check .
```
