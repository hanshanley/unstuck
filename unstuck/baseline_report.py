"""Writer for the technical baseline report (reports/pilot.md), separate from computation."""

from __future__ import annotations


def pilot_text(summary: dict, evidence: list[dict]) -> str:
    p, e, s = (summary[key] for key in ("productivity", "energy", "sequencing"))
    windows = p["windows"]
    rates = {(row["start_year"], row["end_year"]): row["annualized_growth_pct"] for row in windows}
    direction = "higher" if e["real_price_change_pct"] >= 0 else "lower"
    end = p["latest_complete_year"]
    t, c, solar = (
        summary[key] for key in ("total_factor_productivity", "cancer_mortality", "solar_costs")
    )
    tfp_rates = {
        (row["start_year"], row["end_year"]): row["annualized_growth_pct"] for row in t["windows"]
    }
    h = summary["historical_context"]
    g, life, energy_history = (
        h[key] for key in ("real_gdp_per_capita", "life_expectancy", "energy")
    )
    gdp_rates = {
        (row["start_year"], row["end_year"]): row["annualized_real_gdp_per_capita_growth_pct"]
        for row in g["growth_windows"]
    }
    cpi_gap_text = (
        "; ".join(
            f"{row['year']}: {row['available_months']} available monthly indexes ({row['note']})"
            for row in h["cpi_monthly_gaps"]
        )
        or "No missing monthly indexes in the archived annual CPI history."
    )
    sector = summary["sectors"]
    sector_recent = next(
        row for row in sector["breadth"] if (row["period_start"], row["period_end"]) == (2019, 2024)
    )
    sector_prior = next(
        row for row in sector["breadth"] if (row["period_start"], row["period_end"]) == (2011, 2019)
    )
    sector_sensitivity = next(
        row for row in sector["breadth"] if (row["period_start"], row["period_end"]) == (2021, 2024)
    )
    text = f"""# Unstuck: technological progress since 1945

Source snapshot retrieved through {summary["snapshot_retrieved_at_utc"][:10]}.
Annual economic observations end in {end}, national health series in
{c["latest_year"]}, and the sequencing workbook on {s["last_date"]}.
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
BEA-based real GDP per person increased from ${g["first_value"]:,.0f} in 1945 to
${g["latest_value"]:,.0f} in {g["latest_year"]}, in chained 2017 dollars:
{g["fold_change"]:.2f} times the initial level. The calculation joins annual
BEA real GDP in billions with the same year's BEA population in thousands:
`GDPCA * 1,000,000 / B230RC0A052NBEA`. GDP is already a volume measure; there is
no additional CPI or exchange-rate conversion. This is derived output per
person, not median income, output per hour, a welfare index or a technology
contribution estimate.

**1945 is a wartime baseline.** It is a useful historical anchor but not a neutral
peacetime comparison: GDP includes military production and subsequent
demobilization changes output composition. Growth to 1973 is
{gdp_rates[(1945, 1973)]:.2f}% a year from 1945, versus
{gdp_rates[(1947, 1973)]:.2f}% from 1947 and
{gdp_rates[(1950, 1973)]:.2f}% from 1950. These are exploratory endpoint
sensitivities, not estimated break dates or preregistered confirmation tests.
From 1973 to 2011 the rate is {gdp_rates[(1973, 2011)]:.2f}%, and from 2011 to
{g["latest_year"]} it is {gdp_rates[(2011, g["latest_year"])]:.2f}%.

**The longer health history changes the emphasis.** NCHS period life expectancy
at birth rose from {life["first_value"]:.1f} years in 1945 to
{life["latest_value"]:.1f} in {life["latest_year"]}, a
{life["change_since_1945_years"]:.1f}-year gain. But the gain since 2011 is only
{life["change_since_2011_years"]:.1f} years, despite falling cancer mortality.
This guards against treating one improving disease outcome as a verdict on
all population health. Period life expectancy applies a year's mortality rates
to a hypothetical life table cohort; it is **not a forecast of the actual
lifespan of babies born that year**. All values come from the historical Table
19 in the 2024 final NCHS report, rather than a splice of the retired dashboard
and newer releases. The source documents geographic and methodological changes,
including nonresident-death exclusion in 1970 and complete life tables from 1997.

**The energy history reaches its actual earlier observations.** Utility-scale
generation per person begins in {energy_history["first_generation_year"]}, at
{energy_history["first_generation_kwh_per_person"]:,.0f} kWh per person, and reaches
{energy_history["latest_generation_kwh_per_person"]:,.0f} in
{energy_history["latest_generation_year"]}. It is production, not household
consumption or a welfare score: efficiency, industrial structure and trade can
change the interpretation. The producer universe broadens in 1989. Real
residential prices begin in {energy_history["first_price_year"]}, at
{energy_history["first_real_price_cents"]:.2f} cents/kWh in 2025 dollars, versus
{energy_history["latest_real_price_cents"]:.2f} in
{energy_history["latest_price_year"]}. Utility sample definitions change in
1980, 1983, 1984 and 1996. The 1945-framed energy figure leaves the genuinely
unobserved early spans empty instead of implying earlier measurements.

## Sector-wide comparison, not selected breakthroughs alone

The [sector report](../sectors/README.md) covers **{sector["industry_count"]} industries**
in **{sector["sector_count"]} non-overlapping major groups**, retaining all industries
in the current BEA-BLS integrated account rather than selecting only frontier
successes. Comparable current data run from 1997 to 2024. The historical
1947-2016 research tables are kept separately with their lower-confidence,
experimental status prominent; no 1945 sector estimates are invented.

In 2019-2024, {sector_recent["positive_measured_tfp_industries"]} of
{sector_recent["available_industries"]} industries had positive measured TFP
growth, and {sector["industries_with_higher_tfp_growth_than_2011_2019"]} had a
higher measured rate than in 2011-2019. These are unweighted counts, not a
progress score or significance test. The integrated account's mean TFP
contribution to aggregate real value-added growth is
{sector_recent["aggregate_mean_tfp_contribution_pp"]:.3f} pp/year in 2019-2024,
versus {sector_prior["aggregate_mean_tfp_contribution_pp"]:.3f} in 2011-2019;
the 2021-2024 sensitivity is {sector_sensitivity["aggregate_mean_tfp_contribution_pp"]:.3f}.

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
nonfarm business output per hour grew {rates[(2019, end)]:.2f}% a year from 2019
to {end}, compared with {rates[(2011, 2019)]:.2f}% from 2011 to 2019 and
{rates[(1947, 1973)]:.2f}% from 1947 to 1973. The latest five-year rate is
{p["latest_five_year_cagr_pct"]:.2f}%, versus
{p["latest_ten_year_cagr_pct"]:.2f}% over ten years. The five-year window starts
in 2020, when pandemic employment-composition changes affected measured output
per hour. Do not select only the most favorable endpoint or call this proof of
a durable new technological regime. Partial 2026 quarters remain available in
the data but are not substituted for complete annual observations.

**Wind and solar reached the grid; that alone does not establish cheaper
household electricity.** Wind plus utility-scale solar rose from
{e["wind_solar_share_start_pct"]:.2f}% of U.S. generation in 2011 to
{e["wind_solar_share_end_pct"]:.2f}% in {e["latest_common_year"]}. Over the same
years, residential retail prices went from
{e["real_residential_price_start_cents"]:.2f} to
{e["real_residential_price_end_cents"]:.2f} cents/kWh in
{e["real_price_base_year"]} dollars: {abs(e["real_price_change_pct"]):.1f}% {direction}.
The generation numerator and denominator exclude small-scale solar. Retail
prices include delivery and other costs; this comparison does not estimate
the effect of renewables, measure household bills, or test affordability
relative to income.

Monthly CPI coverage qualification: {cpi_gap_text}. We retain the official published
annual CPI rather than impute the absent month. As a sensitivity, the latest
year with 12 available monthly CPI indexes is
{e["latest_full_monthly_cpi_year"]}; its real electricity-price change since 2011
is {e["real_price_change_full_cpi_pct"]:+.1f}%, versus the latest-year comparison above.

**Sequencing is a major production-cost advance, not yet a clinical-outcome
finding.** NHGRI's estimated production cost per human-sized genome fell from
${s["first_cost_usd"]:,.0f} on {s["first_date"]} to
${s["last_cost_usd"]:,.0f} on {s["last_date"]}, a roughly
{s["fold_reduction"]:,.0f}-fold reduction in nominal dollars across
{s["observations"]} observations. The series crosses a January 2008 change in
sequencing platforms and coverage assumptions. It excludes downstream
interpretation and does not show treatment access or improved health. It must
not be represented as a current clinical price.

## Beyond the first pilot

**Total factor productivity improves the test, not the certainty of the verdict.**
Private nonfarm business TFP adjusts output for combined capital and labor inputs.
It grew {tfp_rates[(2019, t["latest_year"])]:.2f}% a year from 2019 to
{t["latest_year"]}, versus {tfp_rates[(2011, 2019)]:.2f}% from 2011 to 2019,
{tfp_rates[(1995, 2004)]:.2f}% during 1995-2004, and
{tfp_rates[(1948, 1973)]:.2f}% from 1948 to 1973. The latest five- and ten-year
rates are {t["latest_five_year_cagr_pct"]:.2f}% and
{t["latest_ten_year_cagr_pct"]:.2f}%, respectively. Neither TFP nor labor
productivity is a pure technology measure; cycles, utilization, management and
measurement matter. Their business-sector coverage also differs, so the gap
between these rates is not an exact capital-deepening or AI decomposition.

The direct BLS TFP API series starts in 1987. FRED supplies the linked
1948-onward history, and all {t["direct_bls_checked_years"]} overlapping annual
observations through {t["latest_year"]} were checked against direct BLS data to
the published three-decimal precision. The long history links older SIC data to
NAICS data around 1987; it is not an independently reconstructed backcast.

**Observed cancer mortality supplies an outcome measure.** The age-adjusted U.S.
all-cancer death rate fell from {c["baseline_deaths_per_100k"]:.2f} per 100,000 in
2011 to {c["latest_deaths_per_100k"]:.2f} in {c["latest_year"]}, a
{abs(c["change_since_2011_pct"]):.1f}% reduction. These are observed NCHS mortality
rates reported by NCI SEER for all races and both sexes, standardized to the
2000 U.S. population. They are not crude death rates, patient survival
percentages, publisher-modeled trend points, or the page's 2026 death projections.
Prevention, smoking, screening, treatment and other factors all matter. This
aggregate trend does not identify a sequencing effect or show that every cancer
or population group improved. Historical cause-of-death coding can also affect
long comparisons; the 2011-onward comparison uses the later coding era.

**Solar became cheaper to build, but capital cost is not the price of firm power.**
In Berkeley Lab's sampled PV-only plants larger than 5 MWac, capacity-weighted
installed cost declined from ${solar["baseline_weighted_mean_dc"]:.2f}/Wdc in
2011 to ${solar["latest_weighted_mean_dc"]:.2f}/Wdc in {solar["latest_year"]}, in
{solar["dollar_base_year"]} dollars: {abs(solar["capex_change_since_2011_pct"]):.1f}%
lower. The DC cost samples contain {solar["baseline_dc_sample_projects"]} and
{solar["latest_dc_sample_projects"]} projects, respectively. AC and DC watt
bases and sample counts are retained separately, not silently interchanged.
Project sizes, locations and technology composition change over time, so this
is not a fixed-project panel or a pure estimate of technological learning.
The decline is not continuous: the last non-preliminary cost point is
${solar["last_nonpreliminary_weighted_mean_dc"]:.2f}/Wdc in
{solar["last_nonpreliminary_year"]}, versus the preliminary
${solar["latest_weighted_mean_dc"]:.2f}/Wdc in {solar["latest_year"]}.

**The 2024-2025 cost points are preliminary.** Berkeley Lab warns that the EIA
inputs may not be representative of final numbers and excludes some preliminary
points after review. Its latest estimated LCOE without ITC/PTC is
${solar["latest_estimated_lcoe_without_itc_ptc"]:.2f}/MWh for
{solar["latest_lcoe_sample_projects"]} projects. That is a model using project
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
"""
    for row in windows:
        value = row["annualized_growth_pct"]
        display = f"{value:.2f}%" if value is not None else "Unavailable"
        text += (
            f"| {row['start_year']} | {row['end_year']} | {row['elapsed_years']} | {display} |\n"
        )
    text += """

### Total factor productivity: separate coverage and historical windows

| Start | End | Elapsed years | Annualized TFP growth |
| --- | --- | --- | --- |
"""
    for row in t["windows"]:
        value = row["annualized_growth_pct"]
        display = f"{value:.2f}%" if value is not None else "Unavailable"
        text += (
            f"| {row['start_year']} | {row['end_year']} | {row['elapsed_years']} | {display} |\n"
        )
    text += """

### Real GDP per person: 1945 and peacetime-baseline sensitivities

| Start | End | Elapsed years | Annualized real output/person growth |
| --- | --- | --- | --- |
"""
    for row in g["growth_windows"]:
        value = row["annualized_real_gdp_per_capita_growth_pct"]
        display = f"{value:.2f}%" if value is not None else "Unavailable"
        text += (
            f"| {row['start_year']} | {row['end_year']} | {row['elapsed_years']} | {display} |\n"
        )
    text += """

### Period life expectancy: gains in years, not compound percentage growth

| Start | End | Gain in life expectancy (years) | Mean gain per calendar year |
| --- | --- | --- | --- |
"""
    for row in life["growth_windows"]:
        text += (
            f"| {row['start_year']} | {row['end_year']} | "
            f"{row['change_in_period_life_expectancy_years']:.1f} | "
            f"{row['mean_annual_gain_years']:.3f} |\n"
        )
    text += """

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
"""
    for row in h["coverage"]:
        text += (
            f"| {row['measure']} | {row['first_source_period']} | {row['analysed_from']} | "
            f"{row['latest_source_period']} | {row['frequency']} |\n"
        )
    text += """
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
"""
    for row in evidence:
        text += f"| {row['domain']} | {row['measured']} | {row['not_yet_measured']} |\n"
    text += """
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
"""
    return text
