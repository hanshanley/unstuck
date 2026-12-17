<div align="center">
  <h1>Has Technological Progress Become Unstuck?</h1>
  <p>
    <a href="#progress-beyond-the-frontier">Overview</a> ·
    <a href="#explore-the-evidence">Analyses</a> ·
    <a href="#setup">Setup</a> ·
    <a href="downloads/unstuck-pilot.zip">Complete download</a>
  </p>
</div>

---

## Progress beyond the frontier

Peter Thiel's stagnation argument already allows rapid progress in computing.
The harder question is whether advances beyond computing have produced sustained,
widespread improvements in what society can do, what gets deployed, and how people
live. This project tests that question rather than assuming stagnation has ended.

The first pilot examines U.S. productivity, renewable electricity deployment and
retail prices, and DNA sequencing production costs. These measure different parts
of progress; they are **not a composite index or a society-wide verdict**. Annual
economic and electricity observations run through 2025, while the NHGRI sequencing
workbook ends in May 2022. Partial 2026 productivity quarters remain separate.

<p align="center">
  <img src="publication/substack/productivity.png" width="1200" alt="Five- and ten-year U.S. nonfarm business labor productivity growth, showing sensitivity to the comparison window">
</p>

The productivity overview compares **compound growth over five and ten years**,
not quarterly annualized rates. Pandemic employment-composition changes affect
the result; labor productivity does not isolate technology's contribution.

## Explore the evidence

**Economy and productivity:** the [pilot report](reports/pilot.md) compares recent
output-per-hour growth with earlier periods and tests sensitivity to the chosen
window. [Historical comparisons](reports/productivity_windows.csv) and the
[complete annual index](data/processed/productivity_annual.csv) retain the numbers
behind the discussion. Total factor productivity and sectoral breadth remain
priorities for the next data expansion.

**Energy and household costs:** [generation and retail-price evidence](reports/pilot.md)
distinguishes wind and utility-scale solar deployment from the price paid per kWh.
The [electricity figure](publication/substack/electricity.png) keeps the measures
in separate panels, uses inflation-adjusted prices, and marks the 1996 retail
coverage change. It does not estimate renewables' causal effect on prices or bills.

**Biotechnology and health:** [sequencing production costs](publication/substack/sequencing.png)
document a large technical advance, including the 2008 platform/coverage change.
They are not clinical prices, treatment-access measures, or evidence that
sequencing caused better health. Disease-specific outcomes are still needed.

The [research design](research/README.md) defines capability, deployment and public
benefit as separate tests. The [evidence matrix](reports/evidence_matrix.csv)
records remaining gaps, including computing and AI, transport, and construction.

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

No API keys are required. Complete public-source responses, retrieval times,
request parameters, source rights and hashes are retained under [`data/raw/`](data/raw/).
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
