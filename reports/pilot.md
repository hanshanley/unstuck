# Unstuck: technological progress since 1945

Source snapshot retrieved through 2026-12-19.
Annual economic observations end in 2025, national health series in
2024, and the sequencing workbook on 2022-05-31.
This technical baseline contains descriptive comparisons, not causal estimates.
See the [inference-led synthesis](overview.md) for rate comparisons, key takeaways
and their counterevidence; this file is the detailed baseline appendix.

## A 1945 historical frame, not invented 1945 data for every measure

The study now starts in **1945**. Actual published GDP, population and life-table
values support that date. Later-starting measures keep their real source dates;
no values are backcast, copied from nearby years or filled with zero to force
them onto the same historical span. Complete earlier source history remains in
the data where available, while the postwar context figures start at 1945.

**Output per person rose substantially, but rising levels are not acceleration.**
BEA-based real GDP per person increased from $17,867 in 1945 to
$70,021 in 2025, in chained 2017 dollars:
3.92 times the initial level. The calculation joins annual
BEA real GDP in billions with the same year's BEA population in thousands:
`GDPCA * 1,000,000 / B230RC0A052NBEA`. GDP is already a volume measure; there is
no additional CPI or exchange-rate conversion. This is derived output per
person, not median income, output per hour, a welfare index or a technology
contribution estimate.

**1945 is a wartime baseline.** It is a useful historical anchor but not a neutral
peacetime comparison: GDP includes military production and subsequent
demobilization changes output composition. Growth to 1973 is
1.72% a year from 1945, versus
2.50% from 1947 and
2.53% from 1950. These are exploratory endpoint
sensitivities, not estimated break dates or preregistered confirmation tests.
From 1973 to 2011 the rate is 1.70%, and from 2011 to
2025 it is 1.79%.

**The longer health history changes the emphasis.** NCHS period life expectancy
at birth rose from 65.9 years in 1945 to
79.0 in 2024, a
13.1-year gain. But the gain since 2011 is only
0.3 years, despite falling cancer mortality.
This guards against treating one improving disease outcome as a verdict on
all population health. Period life expectancy applies a year's mortality rates
to a hypothetical life table cohort; it is **not a forecast of the actual
lifespan of babies born that year**. All values come from the historical Table
19 in the 2024 final NCHS report, rather than a splice of the retired dashboard
and newer releases. The source documents geographic and methodological changes,
including nonresident-death exclusion in 1970 and complete life tables from 1997.

**The energy history reaches its actual earlier observations.** Utility-scale
generation per person begins in 1949, at
1,985 kWh per person, and reaches
12,954 in
2025. It is production, not household
consumption or a welfare score: efficiency, industrial structure and trade can
change the interpretation. The producer universe broadens in 1989. Real
residential prices begin in 1960, at
28.28 cents/kWh in 2025 dollars, versus
17.30 in
2025. Utility sample definitions change in
1980, 1983, 1984 and 1996. The 1945-framed energy figure leaves the genuinely
unobserved early spans empty instead of implying earlier measurements.

## Sector-wide comparison, not selected breakthroughs alone

The [sector report](../sectors/README.md) covers **63 industries**
in **20 non-overlapping major groups**, retaining all industries
in the current BEA-BLS integrated account rather than selecting only frontier
successes. Comparable current data run from 1997 to 2024. The historical
1947-2016 research tables are kept separately with their lower-confidence,
experimental status prominent; no 1945 sector estimates are invented.

In 2019-2024, 37 of
63 industries had positive measured TFP
growth, and 36 had a
higher measured rate than in 2011-2019. These are unweighted counts, not a
progress score or significance test. The integrated account's mean TFP
contribution to aggregate real value-added growth is
0.860 pp/year in 2019-2024,
versus 0.464 in 2011-2019;
the 2021-2024 sensitivity is 0.604.

Industry growth rates, nominal economic shares and contributions are different
objects. We do not average industry indexes to fabricate a broad-sector TFP
index. The group contributions are sums of the publisher's additive accounting
terms. Industry labor productivity here is **gross output/hour** and integrated
TFP differs from the official BLS measures used elsewhere. Nonmarket output,
quality, deflators, utilization and measurement limit interpretation, especially
for public and personal services. Negative measured TFP does not establish worse
care, learning or technology, and the data do not identify a causal AI effect.

## Focused technology and productivity results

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

Monthly CPI coverage qualification: 2025: 11 available monthly indexes (Data unavailable due to the 2025 lapse in appropriations). We retain the official published
annual CPI rather than impute the absent month. As a sensitivity, the latest
year with 12 available monthly CPI indexes is
2024; its real electricity-price change since 2011
is +0.8%, versus the latest-year comparison above.

**Sequencing is a major production-cost advance, not yet a clinical-outcome
finding.** NHGRI's estimated production cost per human-sized genome fell from
$95,263,072 on 2001-09-30 to
$525 on 2022-05-31, a roughly
181,583-fold reduction in nominal dollars across
78 observations. The series crosses a January 2008 change in
sequencing platforms and coverage assumptions. It excludes downstream
interpretation and does not show treatment access or improved health. It must
not be represented as a current clinical price.

## Beyond the first pilot

**Total factor productivity improves the test, not the certainty of the verdict.**
Private nonfarm business TFP adjusts output for combined capital and labor inputs.
It grew 1.10% a year from 2019 to
2025, versus 0.66% from 2011 to 2019,
1.52% during 1995-2004, and
1.88% from 1948 to 1973. The latest five- and ten-year
rates are 1.44% and
0.91%, respectively. Neither TFP nor labor
productivity is a pure technology measure; cycles, utilization, management and
measurement matter. Their business-sector coverage also differs, so the gap
between these rates is not an exact capital-deepening or AI decomposition.

The direct BLS TFP API series starts in 1987. FRED supplies the linked
1948-onward history, and all 39 overlapping annual
observations through 2025 were checked against direct BLS data to
the published three-decimal precision. The long history links older SIC data to
NAICS data around 1987; it is not an independently reconstructed backcast.

**Observed cancer mortality supplies an outcome measure.** The age-adjusted U.S.
all-cancer death rate fell from 169.34 per 100,000 in
2011 to 139.10 in 2024, a
17.9% reduction. These are observed NCHS mortality
rates reported by NCI SEER for all races and both sexes, standardized to the
2000 U.S. population. They are not crude death rates, patient survival
percentages, publisher-modeled trend points, or the page's 2026 death projections.
Prevention, smoking, screening, treatment and other factors all matter. This
aggregate trend does not identify a sequencing effect or show that every cancer
or population group improved. Historical cause-of-death coding can also affect
long comparisons; the 2011-onward comparison uses the later coding era.

**Solar became cheaper to build, but capital cost is not the price of firm power.**
In Berkeley Lab's sampled PV-only plants larger than 5 MWac, capacity-weighted
installed cost declined from $4.73/Wdc in
2011 to $1.31/Wdc in 2025, in
2025 dollars: 72.3%
lower. The DC cost samples contain 28 and
178 projects, respectively. AC and DC watt
bases and sample counts are retained separately, not silently interchanged.
Project sizes, locations and technology composition change over time, so this
is not a fixed-project panel or a pure estimate of technological learning.
The decline is not continuous: the last non-preliminary cost point is
$1.25/Wdc in
2023, versus the preliminary
$1.31/Wdc in 2025.

**The 2024-2025 cost points are preliminary.** Berkeley Lab warns that the EIA
inputs may not be representative of final numbers and excludes some preliminary
points after review. Its latest estimated LCOE without ITC/PTC is
$60.99/MWh for
181 projects. That is a model using project
inputs and financing assumptions, not an observed realized lifetime or retail
price. It includes MACRS depreciation benefits, so "without ITC/PTC" must not be
relabeled "unsubsidized." Storage, transmission, balancing and reliability costs
remain outside a comparison of PV plant cost with household electricity prices.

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


### Total factor productivity: separate coverage and historical windows

| Start | End | Elapsed years | Annualized TFP growth |
| --- | --- | --- | --- |
| 1948 | 1973 | 25 | 1.88% |
| 1973 | 1995 | 22 | 0.30% |
| 1995 | 2004 | 9 | 1.52% |
| 2004 | 2011 | 7 | 0.51% |
| 2011 | 2019 | 8 | 0.66% |
| 2019 | 2025 | 6 | 1.10% |
| 2015 | 2025 | 10 | 0.91% |
| 2020 | 2025 | 5 | 1.44% |


### Real GDP per person: 1945 and peacetime-baseline sensitivities

| Start | End | Elapsed years | Annualized real output/person growth |
| --- | --- | --- | --- |
| 1945 | 1973 | 28 | 1.72% |
| 1947 | 1973 | 26 | 2.50% |
| 1950 | 1973 | 23 | 2.53% |
| 1973 | 2011 | 38 | 1.70% |
| 2011 | 2019 | 8 | 1.74% |
| 2019 | 2025 | 6 | 1.86% |
| 2011 | 2025 | 14 | 1.79% |
| 2015 | 2025 | 10 | 1.84% |
| 2020 | 2025 | 5 | 2.75% |


### Period life expectancy: gains in years, not compound percentage growth

| Start | End | Gain in life expectancy (years) | Mean gain per calendar year |
| --- | --- | --- | --- |
| 1945 | 1973 | 5.5 | 0.196 |
| 1973 | 2011 | 7.3 | 0.192 |
| 2011 | 2019 | 0.1 | 0.012 |
| 2011 | 2024 | 0.3 | 0.023 |
| 2019 | 2024 | 0.2 | 0.040 |


## Observed coverage, not a progress scorecard

The historical frame starts in 1945, not every dataset. Source history is kept
even when it predates the study frame. Growth windows require earlier source
years, so the ten-year productivity curves start later than the annual levels.
Partial 2026 productivity quarters remain separate from annual comparisons.
The life-table source's pre-1929 rows cover death-registration states, not the
whole United States; none enter the 1945-onward study window. The full coverage
CSV records each series' qualifications as well as its dates.

| Measure | First source period | Analysed from | Latest source period | Frequency |
| --- | --- | --- | --- | --- |
| Real GDP per person | 1929 | 1945 | 2025 | annual |
| Period life expectancy | 1900 | 1945 | 2024 | annual estimates |
| Labor productivity | 1947 | 1947 | 2025 | annual |
| Total factor productivity | 1948 | 1948 | 2025 | annual |
| Electricity generation per person | 1949 | 1949 | 2025 | annual |
| Real residential electricity price | 1960 | 1960 | 2025 | annual |
| Wind plus utility-scale solar share | 1984 | 1990 | 2025 | annual |
| Sequencing production cost | 2001-09-30 | 2001-09-30 | 2022-05-31 | irregular snapshots |
| Solar plant capital cost | 2007 | 2007 | 2025 | annual project samples |
| Cancer mortality | 1975 | 1975 | 2024 | annual |
| All-items CPI deflator | 1945 | 1945 | 2025 | published annual |
| One-unit building duration | 1971 | 1971 | 2025 | annual completion cohorts |
| Airline fares relative to CPI | 1964 | 1964 | 2025 | published annual indexes |
| Computer investment price | 1959 | 1959 | 2025 | annual price index |
| Integrated industry productivity | 1997 | 1997 | 2024 | industry-year panel |
| Historical sector contributions | 1947-1963 | 1947 | 2007-2016 | published sector-period averages |

## What this says about Thiel

Large gains since 1945 are compatible with slower growth later. The relevant
question is the pace, breadth and public benefit of progress, not whether
anything improved at all. Cheaper sequencing and solar installation, deployed
renewables and falling cancer mortality are important sectoral gains. Nearly
flat life expectancy since 2011, real electricity prices and window-sensitive
productivity provide counterweights. These are not interchangeable measures or
a demonstrated causal chain. They do **not** yet establish broad-based escape
from stagnation or resolve Thiel's argument about uneven progress and prosperity.
His 2011 argument already allows rapid computing gains.

Do not classify the full thesis as supported or refuted from these selected
series. The initial portfolio is deliberately incomplete and contains no formal
causal identification. No composite progress score is calculated.

## Evidence still needed

| Domain | Measured in this pilot | Evidence still needed |
| --- | --- | --- |
| Technology frontier panel | 13 registered capability/cost series with era trend tests since 1947 | Transport speed, battery prices, delivered fixed-task performance |
| Productivity and households | 1945-onward GDP/person; labor/TFP era tests; Census income and Gini | Wealth; U.S. equivalised disposable income; AI share |
| Sector production account | 63 industries / 20 sectors; counts, weights and concentration | Causality, service quality and harmonized postwar sector data |
| Energy | PV capex/LCOE, module price, wind LCOE, fossil heat rate, deployment, prices, reliability, energy CO2, budget | Firm delivered-system cost, observed bills, rooftop solar |
| Biotechnology and health | Life expectancy, cancer mortality, sequencing cost, FDA approvals, RCTs | National treatment uptake, cause-specific attribution, access |
| Computing and AI | Transistors, supercomputers, memory/disk prices, BEA prices, AI compute, accelerator price-performance, one writing-task RCT | Delivered fixed-task performance, representative adoption |
| Transport and construction | Industry accounts; build duration, airfares, vehicle fuel economy, launch cost | Fixed-quality building costs, journey times, freight, safety |
| Agriculture, learning and peers | USDA farm TFP and corn yield; NAEP grade 4; peer GDP, longevity, disposable income | Food affordability, adult learning, harmonised peer income |

Before a society-wide verdict, pre-specify breadth and persistence criteria,
extend transport/construction outcomes beyond fares and build duration, and
connect frontier gains to adoption and distributional outcomes. Full energy-system costs, treatment
uptake and other disease outcomes, firm-level diffusion and sector service quality remain
priorities. The pilot has not established those links; their absence here is
not evidence that the underlying progress is absent.

## Figures, data, and reproduction

Each publication chart has a PNG, SVG, exact plotted CSV, caption, alt text and
provenance. Warm-paper and neutral article-page copies preserve the same content.
The download includes source responses, complete selected Berkeley Lab sheets,
normalized observations, chart data, reports and code, not just metadata. The
full 62.9 MB upstream workbook remains directly downloadable from Berkeley Lab;
its hash, sheet selection and attribution are preserved in the source manifest.
See `data/README.md` for definitions and reproduction commands.

![Real output per person since 1945](../publication/substack/real_gdp_per_capita.png)

![Period life expectancy since 1945](../publication/substack/life_expectancy.png)

![Postwar electricity generation and prices](../publication/substack/postwar_energy.png)

![Five- and ten-year U.S. productivity growth](../publication/substack/productivity.png)

![Total factor productivity growth](../publication/substack/total_factor_productivity.png)

![Generation share and real retail price](../publication/substack/electricity.png)

![Solar installation costs with preliminary points marked](../publication/substack/solar_costs.png)

![NHGRI genome sequencing production costs](../publication/substack/sequencing.png)

![Observed age-adjusted U.S. all-cancer mortality](../publication/substack/cancer_mortality.png)

![Sector contributions from integrated TFP](../publication/substack/sector_contributions.png)

![Historical sector contributions, experimental vintage](../publication/substack/sector_history.png)

Primary sources: [BLS public API](https://www.bls.gov/developers/),
[EIA electricity data](https://www.eia.gov/electricity/data.php), and
[NHGRI sequencing costs](https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data).
Additional sources: [BLS TFP via FRED](https://fred.stlouisfed.org/series/MFPNFBS),
[NCI SEER mortality](https://seer.cancer.gov/statfacts/html/all.html), and
[Berkeley Lab's 2026 solar data](https://energyanalysis.lbl.gov/publications/us-utility-scale-solar-2026-edition).
Postwar context: [BEA real GDP](https://fred.stlouisfed.org/series/GDPCA),
[BEA population](https://fred.stlouisfed.org/series/B230RC0A052NBEA), and
[NCHS life tables, 2024](https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf), Table 19.
The thesis being tested is Peter Thiel's
[The End of the Future (2011)](https://www.nationalreview.com/2011/10/end-future-peter-thiel).
