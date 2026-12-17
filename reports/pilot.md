# Unstuck: first evidence, not a verdict

Source snapshot retrieved through 2026-12-17.
Annual observations end in 2025; the sequencing workbook ends on 2022-05-31.
All comparisons below are descriptive, not causal estimates or formal break tests.

## The first three results

**Productivity shows improvement, but the result is window-sensitive.** U.S.
nonfarm business output per hour grew 2.25% a year from 2019
to 2025, compared with 1.19% from 2011 to 2019 and
2.78% from 1947 to 1973. The latest five-year rate is
1.66%, versus
1.92% over ten years. The five-year window starts
in 2020, when pandemic employment-composition changes affected measured output
per hour. Do not select only the most favorable endpoint or call this proof of
a durable new technological regime. Partial 2026 quarters remain available in
the data but are not substituted for complete annual observations.

**Wind and solar reached the grid; that alone does not establish cheaper
household electricity.** Wind plus utility-scale solar rose from
2.98% of U.S. generation in 2011 to
17.16% in 2025. Over the same
years, residential retail prices went from
16.77 to
17.30 cents/kWh in
2025 dollars: 3.1% higher.
The generation numerator and denominator exclude small-scale solar. Retail
prices include delivery and other costs; this comparison does not estimate
the effect of renewables, measure household bills, or test affordability
relative to income.

**Sequencing is a major production-cost advance, not yet a clinical-outcome
finding.** NHGRI's estimated production cost per human-sized genome fell from
$95,263,072 on 2001-09-30 to
$525 on 2022-05-31, a roughly
181,583-fold reduction in nominal dollars across
78 observations. The series crosses a January 2008 change in
sequencing platforms and coverage assumptions. It excludes downstream
interpretation and does not show treatment access or improved health. It must
not be represented as a current clinical price.

## Historical-window sensitivity

These are elapsed-year compound growth rates of published annual productivity
indexes, not averages of quarterly annualized growth rates. The periods differ
in length and overlap where used as robustness comparisons. Historical windows
were set out for the pilot before interpreting the comparisons; they are not
estimated structural break dates.

| Start | End | Elapsed years | Annualized growth |
| --- | --- | --- | --- |
| 1947 | 1973 | 26 | 2.78% |
| 1973 | 1995 | 22 | 1.44% |
| 1995 | 2004 | 9 | 3.09% |
| 2004 | 2011 | 7 | 1.92% |
| 2011 | 2019 | 8 | 1.19% |
| 2019 | 2025 | 6 | 2.25% |
| 2015 | 2025 | 10 | 1.92% |
| 2020 | 2025 | 5 | 1.66% |

## What this says about Thiel

The pilot documents substantial non-computing advances in sequencing production
and renewable deployment. That challenges an absolute claim that nothing useful
happened outside computing. It does **not** yet establish broad-based escape
from stagnation, nor resolve Thiel's more nuanced argument about uneven progress
and economic prosperity. His 2011 argument already allows rapid computing gains.

Do not classify the full thesis as supported or refuted from these selected
series. The initial portfolio is deliberately incomplete and contains no formal
causal identification. No composite progress score is calculated.

## Evidence still needed

| Domain | Measured in this pilot | Evidence still needed |
| --- | --- | --- |
| Productivity | Nonfarm business output per hour; rolling growth and historical windows | Total factor productivity, sectoral breadth, causal AI contribution |
| Energy | Wind + utility-scale solar deployment; real residential unit prices | Generation and system costs, reliability, rooftop solar, income access |
| Biotechnology | Sequencing production costs through May 2022 | Treatment access, clinical effectiveness, disease-specific outcomes |
| Computing and AI | Not yet acquired | Fixed-task cost and quality, actual use, realized productivity |
| Transport and construction | Not yet acquired | Delivered service costs, productivity, completion times, access |

Before a society-wide verdict, pre-specify breadth and persistence criteria,
acquire transport and construction counterexamples, and connect frontier gains
to adoption and distributional outcomes. Prioritize observed energy/system
costs, treatment uptake and age-standardized health outcomes, and total factor
productivity next. The pilot has not measured these links; their absence here
is not evidence that the underlying progress is absent.

## Figures, data, and reproduction

The publication directory contains three chart bundles, each with a PNG, SVG,
exact plotted CSV, caption, alt text, and provenance. Warm-paper and neutral
article-page copies preserve the same content. The download includes complete
source responses,
normalized observations, chart data, reports, and reproduction code, not just
metadata. See `data/README.md` for definitions and commands.

![Five- and ten-year U.S. productivity growth](../publication/substack/productivity.png)

![Generation share and real retail price](../publication/substack/electricity.png)

![NHGRI genome sequencing production costs](../publication/substack/sequencing.png)

Primary sources: [BLS public API](https://www.bls.gov/developers/),
[EIA electricity data](https://www.eia.gov/electricity/data.php), and
[NHGRI sequencing costs](https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data).
The thesis being tested is Peter Thiel's
[The End of the Future (2011)](https://www.nationalreview.com/articles/end-future-peter-thiel).
