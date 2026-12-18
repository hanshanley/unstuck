<div align="center">
  <h1>Has Technological Progress Become Unstuck?</h1>
  <p>
    <a href="#key-takeaways">Key takeaways</a> ·
    <a href="#explore-the-thematic-evidence">Chapters</a> ·
    <a href="#historical-frame-and-sector-coverage">Scope</a> ·
    <a href="#setup">Setup</a> ·
    <a href="downloads/unstuck-pilot.zip">Complete download</a>
  </p>
</div>

---

<!-- BEGIN GENERATED TAKEAWAYS -->
## Key takeaways

**Real progress is evident, but it is uneven across technologies, industries and final outcomes. The evidence supports sectoral advances more clearly than a durable, broad-based post-2011 acceleration.** This is not a verdict that nothing improved: it distinguishes cheaper capabilities, actual deployment and improvements in people's lives. Computing alone cannot settle an argument that already allows computing progress.

<p align="center"><img src="publication/substack/outcomes_overview.png" width="1200" alt="Six selected U.S. outcomes in their own units and periods"></p>

[**Rising output is not the same as a new growth regime**](reports/overview.md#pace). Output/hour grew 2.25% a year in 2019-2025, against 1.19% in 2011-2019 and 2.78% in 1947-1973. Recent improvement must be tested against temporary shocks and longer windows.

[**Breadth looks different when industries are counted or economically weighted**](reports/overview.md#breadth). 37 of 63 industries had positive measured TFP growth in 2019-2024, versus 39 in 2011-2019. With fixed 2011 nominal weights, positive industries cover 66.7% of the account versus 77.8% before. The mean TFP contribution moved from 0.464 to 0.860 pp/year.

[**Plant costs, deployment and household prices answer different questions**](reports/overview.md#energy). Preliminary 2025 solar capex per DC watt changed -72.3% since 2011 in LBNL's changing sample, while real residential electricity prices changed +3.1%. Territorial energy CO2 per person changed -17.7% over the same baseline.

[**Disease-specific progress is not the whole population-health story**](reports/overview.md#health). Age-adjusted cancer mortality changed -17.9% since 2011, while period life expectancy gained 0.3 years through 2024. The pre-pandemic 2011-2019 life-expectancy gain was also small: 0.1 years.

[**Physical-world delivery is neither uniformly stuck nor uniformly improving**](reports/overview.md#physical_services). Mean one-unit building duration changed +12.1% since 2011, from 6.6 to 7.4 months. Relative airline fares changed -41.1%. These are different final-service outcomes, not votes in a technology score.

[**Output growth and typical-household income tell different stories**](reports/overview.md#households). Real median household money income changed +2.5% in 2019-2025, versus +11.7% for real output per person. The two measures have different populations and deflators; their gap is not an inequality decomposition.

[**Substantial physical productivity progress predates the AI boom**](reports/overview.md#agriculture). USDA accounts estimate farm output at 3.10 times its 1948 level by 2023, with aggregate inputs changing +9.1%. Farm TFP is 2.84 times its initial level, but its 2011-2023 growth rate is slower than in 1948-1973.

[**U.S. relative performance depends on the outcome**](reports/overview.md#peers). Over the common 2011-2025 window, real GDP/person changed +27.7% in the U.S., +13.2% in the UK and +36.8% in South Korea. In the matched 2024 WDI comparison, U.S. life expectancy is 78.9 years versus Japan's 84.0.

[Full inference-led synthesis, counterevidence and robustness](reports/overview.md) · [Traceable claim ledger](reports/claims.json) · [Assessed causal evidence](reports/causal_evidence.md)

## Explore the thematic evidence

- [Economy, productivity and household prosperity](reports/chapters/economy.md)
- [Energy: plant cost, deployment, delivery and environmental outcomes](reports/chapters/energy.md)
- [Biotechnology, treatment and population health](reports/chapters/health.md)
- [Computing and AI: task capability versus realised use](reports/chapters/computing.md)
- [Housing, construction and infrastructure delivery](reports/chapters/built_environment.md)
- [Transport and logistics: a narrow price gain is not the whole system](reports/chapters/transport.md)
- [Agriculture and food: a substantial physical-production counterexample](reports/chapters/agriculture.md)
- [Manufacturing, materials and automation: inspect the industries](reports/chapters/manufacturing.md)
- [Learning, public services and market services](reports/chapters/services.md)

[International benchmarks](reports/international.md) · [All-sector outcome coverage](reports/sector_outcome_coverage.md)
<!-- END GENERATED TAKEAWAYS -->

## Historical frame and sector coverage

The main study is U.S.-focused and framed from **1945**, with selected international
benchmarks. Peter Thiel's argument already allows computing progress. The harder
question is whether progress beyond computing has accelerated, spread widely,
and improved what people actually experience—not whether anything improved at all.

GDP and national life tables have genuine 1945 observations. Later-starting
measures keep their actual coverage; no values are backcast or filled with zero.
1945 is a wartime baseline, so peacetime 1947/1950 sensitivities remain explicit.
Each measure uses its own observed or published-estimate endpoint; partial 2026
productivity quarters are not substituted for complete annual observations.

The [sector backbone](sectors/README.md) retains **63 industries in 20 major
non-overlapping groups**. Current integrated accounts cover **1997–2024**;
separate **1947–2016 experimental research tables** provide postwar context,
not a supposedly harmonised splice. Growth rates, nominal economic weights
and additive contributions are kept distinct. The
[coverage map](reports/sector_outcome_coverage.md) identifies selected-subsector
and cross-sector context rather than pretending every sector has complete
capability, adoption and welfare evidence.

## Methods and evidence

The [flagship synthesis](reports/overview.md) gives the answer, quantitative
takeaways, contrary evidence and what would change the interpretation.
[Research questions and methods](research/inference.md) distinguish observed
facts, statistical rate comparisons, accounting and causality. The
[claim ledger](reports/claims.json) binds numeric statements to exact metrics
and source vintages. [Registered contracts](research/) make assumptions visible.

The [technical baseline](reports/pilot.md) retains the full descriptive
comparisons and historical sensitivities. The
[international analysis](reports/international.md) uses complete shared periods
and publishes the NCHS/WDI/UN longevity reconciliation. The
[causal evidence](reports/causal_evidence.md) assesses specific randomized
studies, including null results, without extrapolating them into national
technology effects. No composite progress score is calculated.

## Working with the charts

The [figure collection](publication/substack/) follows the UK Decline visual
language: restrained paper backgrounds, serif headings, readable native units,
direct labels and compact source notes. The implementation is local; no sibling
checkout is needed. Each figure has PNG/SVG exports, [exact plotted data](publication/data/),
[captions and alt text](publication/captions.json), and source-bound article/mobile previews.

[Article-page copies](publication/page_background/) use **#F5F5F5**;
[Margin of Error copies](publication/marginoferror/) use the alternate paper.
Only opaque source-background pixels change. Dimensions, transparency, marks
and non-background content are verified across variants.

## Setup

Use Python 3.12 or newer, from the repository root:

```bash
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.lock
```

The archived inputs support an offline rebuild once dependencies are installed:

```bash
./.venv/bin/python -m unstuck build
./.venv/bin/python -m unstuck analyze
./.venv/bin/python -m unstuck charts
./.venv/bin/python -m unstuck bundle
./.venv/bin/python -m unstuck verify
./.venv/bin/python -m unstuck.replay
```

New source vintages require deliberate `fetch --refresh`, validation and review.
Refreshes stage source changes before promotion; failed/partial queries cannot
silently become a complete source snapshot. Some live downloads use TLS-verified
system `curl` for provider compatibility; offline rebuilding needs no live source access.

## Data integrity

No API keys are required. [Data definitions](data/README.md) document populations,
units, deflators, uncertainty, source breaks and rights. Complete source responses,
complete queried Berkeley Lab sheets, selected-source metadata/licenses, request
parameters, retrieval times and checksums are retained. Missing observations are
not zero, forecasts are not silently presented as historical observations, and
an accounting residual is not relabelled pure technology.

The [complete download](downloads/unstuck-pilot.zip) contains data, reports,
research contracts, code, tests and figures—not metadata alone. Its legacy filename
is retained for compatibility; it contains the current verified release.
Verification checks every member, and releases are replayed from an extracted
archive and checked against the hosted downloadable bytes.
The validation workflow rebuilds from archived inputs and replays its own
generated bundle; it does not refresh live sources or publish revised conclusions.

```bash
./.venv/bin/python -m pytest -q
./.venv/bin/ruff check .
./.venv/bin/ruff format --check .
./.venv/bin/python -m pip check
```
