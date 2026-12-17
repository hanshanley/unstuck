"""Describe the pilot evidence without treating associations as causal effects."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

from .data import number, verify_processed, write_csv
from .sources import ROOT, sha256


def read_table(path: Path) -> list[dict]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def annualized_growth(values: dict[int, float | None], start: int, end: int) -> float | None:
    if end <= start:
        raise ValueError("Growth requires a positive elapsed interval")
    window = [values.get(year) for year in range(start, end + 1)]
    if any(value is None for value in window):
        return None
    if any(value <= 0 for value in window):
        raise ValueError("Growth requires positive observed levels")
    return 100 * math.expm1(math.log(values[end] / values[start]) / (end - start))


def analyze(root: Path = ROOT) -> dict:
    verify_processed(root)
    processed = root / "data" / "processed"
    reports = root / "reports"
    reports.mkdir(exist_ok=True)
    productivity = {
        int(row["year"]): number(row["index_2017_100"])
        for row in read_table(processed / "productivity_annual.csv")
    }
    latest = max(year for year, value in productivity.items() if value is not None)
    first = min(productivity)
    comparisons = [
        (1947, 1973),
        (1973, 1995),
        (1995, 2004),
        (2004, 2011),
        (2011, 2019),
        (2019, latest),
        (latest - 10, latest),
        (latest - 5, latest),
    ]
    windows = [
        {
            "start_year": start,
            "end_year": end,
            "elapsed_years": end - start,
            "annualized_growth_pct": annualized_growth(productivity, start, end),
            "start_index": productivity.get(start),
            "end_index": productivity.get(end),
        }
        for start, end in comparisons
    ]
    rolling = [
        {
            "year": year,
            "five_year_cagr_pct": annualized_growth(productivity, year - 5, year),
            "ten_year_cagr_pct": annualized_growth(productivity, year - 10, year),
        }
        for year in range(first + 10, latest + 1)
    ]
    mix = {int(row["year"]): row for row in read_table(processed / "electricity_mix_annual.csv")}
    prices = {
        int(row["year"]): row
        for row in read_table(processed / "residential_electricity_annual.csv")
    }
    common = [
        year
        for year in mix.keys() & prices.keys()
        if number(mix[year]["wind_solar_share_pct"]) is not None
        and number(prices[year]["real_cents_per_kwh"]) is not None
    ]
    end = max(common)
    baseline = 2011
    if baseline not in common:
        raise ValueError("The pre-specified 2011 energy baseline is unavailable")
    costs = read_table(processed / "sequencing_costs.csv")
    start_cost, end_cost = (float(row["cost_per_genome_usd"]) for row in (costs[0], costs[-1]))
    tfp_rows = read_table(processed / "total_factor_productivity_annual.csv")
    tfp = {int(row["year"]): number(row["index_2017_100"]) for row in tfp_rows}
    tfp_end = max(tfp)
    tfp_windows = [
        {
            "start_year": start,
            "end_year": stop,
            "elapsed_years": stop - start,
            "annualized_growth_pct": annualized_growth(tfp, start, stop),
            "start_index": tfp.get(start),
            "end_index": tfp.get(stop),
        }
        for start, stop in [
            (1948, 1973),
            (1973, 1995),
            (1995, 2004),
            (2004, 2011),
            (2011, 2019),
            (2019, tfp_end),
            (tfp_end - 10, tfp_end),
            (tfp_end - 5, tfp_end),
        ]
    ]
    tfp_rolling = [
        {
            "year": year,
            "five_year_cagr_pct": annualized_growth(tfp, year - 5, year),
            "ten_year_cagr_pct": annualized_growth(tfp, year - 10, year),
        }
        for year in range(min(tfp) + 10, tfp_end + 1)
    ]
    cancer = {
        int(row["year"]): number(row["observed_deaths_per_100k"])
        for row in read_table(processed / "cancer_mortality_annual.csv")
    }
    cancer_end = max(year for year, value in cancer.items() if value is not None)
    solar = {int(row["year"]): row for row in read_table(processed / "solar_capex_annual.csv")}
    solar_end = max(solar)
    final_solar_year = max(
        year for year, row in solar.items() if row["source_preliminary"] == "False"
    )
    lcoe = {
        int(row["year"]): row for row in read_table(processed / "solar_lcoe_estimates_annual.csv")
    }
    summary = {
        "snapshot_retrieved_at_utc": max(
            source["retrieved_at_utc"]
            for source in json.loads((root / "data" / "raw" / "manifest.json").read_text())[
                "sources"
            ]
        ),
        "productivity": {
            "latest_complete_year": latest,
            "windows": windows,
            "latest_five_year_cagr_pct": rolling[-1]["five_year_cagr_pct"],
            "latest_ten_year_cagr_pct": rolling[-1]["ten_year_cagr_pct"],
        },
        "energy": {
            "baseline_year": baseline,
            "latest_common_year": end,
            "wind_solar_share_start_pct": float(mix[baseline]["wind_solar_share_pct"]),
            "wind_solar_share_end_pct": float(mix[end]["wind_solar_share_pct"]),
            "real_residential_price_start_cents": float(prices[baseline]["real_cents_per_kwh"]),
            "real_residential_price_end_cents": float(prices[end]["real_cents_per_kwh"]),
            "real_price_base_year": int(prices[end]["real_base_year"]),
            "real_price_change_pct": 100
            * (
                float(prices[end]["real_cents_per_kwh"])
                / float(prices[baseline]["real_cents_per_kwh"])
                - 1
            ),
        },
        "sequencing": {
            "first_date": costs[0]["date"],
            "last_date": costs[-1]["date"],
            "observations": len(costs),
            "first_cost_usd": start_cost,
            "last_cost_usd": end_cost,
            "fold_reduction": start_cost / end_cost,
        },
        "total_factor_productivity": {
            "first_year": min(tfp),
            "latest_year": tfp_end,
            "direct_bls_checked_years": sum(
                bool(row["bls_validation_source_id"]) for row in tfp_rows
            ),
            "windows": tfp_windows,
            "latest_five_year_cagr_pct": tfp_rolling[-1]["five_year_cagr_pct"],
            "latest_ten_year_cagr_pct": tfp_rolling[-1]["ten_year_cagr_pct"],
        },
        "cancer_mortality": {
            "first_year": min(cancer),
            "latest_year": cancer_end,
            "baseline_year": baseline,
            "baseline_deaths_per_100k": cancer[baseline],
            "latest_deaths_per_100k": cancer[cancer_end],
            "change_since_2011_pct": 100 * (cancer[cancer_end] / cancer[baseline] - 1),
        },
        "solar_costs": {
            "first_year": min(solar),
            "latest_year": solar_end,
            "baseline_year": baseline,
            "dollar_base_year": int(solar[solar_end]["dollar_base_year"]),
            "baseline_weighted_mean_dc": float(solar[baseline]["weighted_mean_usd_per_w_dc"]),
            "latest_weighted_mean_dc": float(solar[solar_end]["weighted_mean_usd_per_w_dc"]),
            "capex_change_since_2011_pct": 100
            * (
                float(solar[solar_end]["weighted_mean_usd_per_w_dc"])
                / float(solar[baseline]["weighted_mean_usd_per_w_dc"])
                - 1
            ),
            "baseline_dc_sample_projects": int(solar[baseline]["sample_projects_dc"]),
            "latest_dc_sample_projects": int(solar[solar_end]["sample_projects_dc"]),
            "latest_source_preliminary": solar[solar_end]["source_preliminary"] == "True",
            "last_nonpreliminary_year": final_solar_year,
            "last_nonpreliminary_weighted_mean_dc": float(
                solar[final_solar_year]["weighted_mean_usd_per_w_dc"]
            ),
            "latest_vs_nonpreliminary_change_pct": 100
            * (
                float(solar[solar_end]["weighted_mean_usd_per_w_dc"])
                / float(solar[final_solar_year]["weighted_mean_usd_per_w_dc"])
                - 1
            ),
            "latest_estimated_lcoe_without_itc_ptc": float(
                lcoe[solar_end]["estimated_lcoe_without_itc_ptc_usd_per_mwh"]
            ),
            "latest_lcoe_sample_projects": int(lcoe[solar_end]["sample_projects"]),
        },
    }
    evidence = [
        {
            "domain": "Productivity",
            "measured": "Labor productivity and private nonfarm TFP; historical-window sensitivity",
            "not_yet_measured": "Sectoral breadth, distributional outcomes, causal AI contribution",
        },
        {
            "domain": "Energy",
            "measured": "PV capex, modeled LCOE, generation shares and real residential prices",
            "not_yet_measured": (
                "Full system costs, reliability, rooftop solar, income access, causal attribution"
            ),
        },
        {
            "domain": "Biotechnology",
            "measured": "Sequencing production costs; observed age-adjusted cancer mortality",
            "not_yet_measured": (
                "Treatment uptake, other diseases, causal links to sequencing and new therapies"
            ),
        },
        {
            "domain": "Computing and AI",
            "measured": "Not yet acquired",
            "not_yet_measured": "Fixed-task cost and quality, actual use, realized productivity",
        },
        {
            "domain": "Transport and construction",
            "measured": "Not yet acquired",
            "not_yet_measured": "Delivered service costs, productivity, completion times, access",
        },
    ]
    write_csv(reports / "productivity_windows.csv", windows)
    write_csv(reports / "rolling_productivity.csv", rolling)
    write_csv(reports / "total_factor_productivity_windows.csv", tfp_windows)
    write_csv(reports / "rolling_total_factor_productivity.csv", tfp_rolling)
    write_csv(reports / "evidence_matrix.csv", evidence)
    (reports / "pilot.json").write_text(json.dumps(summary, indent=2) + "\n")
    (reports / "pilot.md").write_text(pilot_text(summary, evidence))
    manifest = {
        "processed_manifest_sha256": sha256(processed / "manifest.json"),
        "code_sha256": sha256(ROOT / "unstuck" / "analysis.py"),
        "files": [
            {"path": f"reports/{name}", "sha256": sha256(reports / name)}
            for name in [
                "pilot.json",
                "pilot.md",
                "productivity_windows.csv",
                "rolling_productivity.csv",
                "total_factor_productivity_windows.csv",
                "rolling_total_factor_productivity.csv",
                "evidence_matrix.csv",
            ]
        ],
    }
    (reports / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return summary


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
    text = f"""# Unstuck: first evidence, not a verdict

Source snapshot retrieved through {summary["snapshot_retrieved_at_utc"][:10]}.
Annual economic observations end in {end}, observed cancer mortality in
{c["latest_year"]}, and the sequencing workbook on {s["last_date"]}.
All comparisons below are descriptive, not causal estimates or formal break tests.

## The first three results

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
## What this says about Thiel

The expanded pilot documents cheaper sequencing and solar installation, deployed
renewables, and lower age-adjusted cancer mortality. Those are different kinds
of progress, not interchangeable evidence or a demonstrated causal chain.
They challenge an absolute claim that nothing useful happened outside computing.
They do **not** yet establish broad-based escape
from stagnation, nor resolve Thiel's more nuanced argument about uneven progress
and economic prosperity. His 2011 argument already allows rapid computing gains.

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
acquire transport and construction counterexamples, and connect frontier gains
to adoption and distributional outcomes. Full energy-system costs, treatment
uptake and other disease outcomes, and industry-level productivity remain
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

![Five- and ten-year U.S. productivity growth](../publication/substack/productivity.png)

![Total factor productivity growth](../publication/substack/total_factor_productivity.png)

![Generation share and real retail price](../publication/substack/electricity.png)

![Solar installation costs with preliminary points marked](../publication/substack/solar_costs.png)

![NHGRI genome sequencing production costs](../publication/substack/sequencing.png)

![Observed age-adjusted U.S. all-cancer mortality](../publication/substack/cancer_mortality.png)

Primary sources: [BLS public API](https://www.bls.gov/developers/),
[EIA electricity data](https://www.eia.gov/electricity/data.php), and
[NHGRI sequencing costs](https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data).
Additional sources: [BLS TFP via FRED](https://fred.stlouisfed.org/series/MFPNFBS),
[NCI SEER mortality](https://seer.cancer.gov/statfacts/html/all.html), and
[Berkeley Lab's 2026 solar data](https://energyanalysis.lbl.gov/publications/us-utility-scale-solar-2026-edition).
The thesis being tested is Peter Thiel's
[The End of the Future (2011)](https://www.nationalreview.com/articles/end-future-peter-thiel).
"""
    return text


def verify_analysis(root: Path = ROOT) -> dict:
    verify_processed(root)
    manifest = json.loads((root / "reports" / "manifest.json").read_text())
    if (
        sha256(root / "data" / "processed" / "manifest.json")
        != manifest["processed_manifest_sha256"]
    ):
        raise ValueError("Processed data changed; rerun the analysis")
    if sha256(ROOT / "unstuck" / "analysis.py") != manifest["code_sha256"]:
        raise ValueError("Analysis code changed; rerun the analysis")
    for item in manifest["files"]:
        if sha256(root / item["path"]) != item["sha256"]:
            raise ValueError(f"{item['path']}: analysis checksum mismatch")
    return manifest
