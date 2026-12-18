"""Industry growth and sector accounting: separate rates, weights, and contributions."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from .analysis import annualized_growth, read_table
from .data import number, write_csv
from .sector_data import MEASUREMENT_CAUTION_SECTORS, SECTORS
from .sources import sha256

PERIODS = [(1997, 2011), (2011, 2019), (2019, 2024), (2021, 2024), (1997, 2024)]


def mean_contribution(values: dict[int, float | None], start: int, end: int) -> float | None:
    annual = [values.get(year) for year in range(start + 1, end + 1)]
    return sum(annual) / len(annual) if all(value is not None for value in annual) else None


def format_value(value: float | None, *, signed: bool = False, digits: int = 2) -> str:
    if value is None:
        return "N.A."
    return f"{value:+.{digits}f}" if signed else f"{value:.{digits}f}"


def outcome_summary(processed: Path) -> dict:
    result = {}
    for key, name, field in [
        ("construction", "construction_time_annual", "mean_months_start_to_completion"),
        ("airfares", "airline_fares_annual", "relative_fare_price_2011_100"),
        ("computer_prices", "computer_investment_prices_annual", "published_price_index_2017_100"),
    ]:
        rows = read_table(processed / f"{name}.csv")
        values = {int(row["year"]): number(row[field]) for row in rows}
        available = {year: value for year, value in values.items() if value is not None}
        end = max(available)
        if available.get(2011, 0) <= 0 or any(value <= 0 for value in available.values()):
            raise ValueError(f"{name}: invalid outcome comparison levels")
        result[key] = {
            "first_year": min(available),
            "latest_year": end,
            "baseline_year": 2011,
            "baseline_value": values[2011],
            "latest_value": values[end],
            "change_since_2011_pct": 100 * (values[end] / values[2011] - 1),
        }
        if key == "construction":
            peak = max(available, key=available.get)
            result[key].update(peak_year=peak, peak_value=available[peak])
        if key == "airfares":
            complete = [
                row
                for row in rows
                if row["fare_available_monthly_observations"] == "12"
                and row["cpi_available_monthly_observations"] == "12"
                and number(row[field]) is not None
            ]
            sensitivity = max(complete, key=lambda row: int(row["year"]))
            result[key].update(
                last_full_monthly_coverage_year=int(sensitivity["year"]),
                change_to_full_coverage_endpoint_pct=100
                * (float(sensitivity[field]) / values[2011] - 1),
            )
    return result


def analyze_sectors(root: Path) -> tuple[dict, list[dict]]:
    processed, reports = root / "data/processed", root / "reports"
    industry_rows = read_table(processed / "industry_productivity_annual.csv")
    contribution_rows = read_table(processed / "industry_growth_contributions_annual.csv")
    sector_rows = read_table(processed / "sector_growth_contributions_annual.csv")
    by_industry = defaultdict(list)
    for row in industry_rows:
        by_industry[row["industry_code"]].append(row)
    windows = []
    for code, rows in sorted(by_industry.items()):
        lookup = {int(row["year"]): row for row in rows}
        for start, end in PERIODS:
            record = {
                "industry_code": code,
                "industry": rows[0]["industry"],
                "sector_code": rows[0]["sector_code"],
                "sector": rows[0]["sector"],
                "period_start": start,
                "period_end": end,
                "elapsed_years": end - start,
                "share_of_account_nominal_value_added_pct_at_end": number(
                    lookup[end]["share_of_account_nominal_value_added_pct"]
                ),
                "measurement_caution": rows[0]["measurement_caution"] == "True",
            }
            for label, field in [
                ("tfp_cagr_pct", "tfp_index"),
                ("gross_output_per_hour_cagr_pct", "gross_output_per_hour_index"),
                ("gross_output_cagr_pct", "gross_output_quantity_index"),
                ("real_value_added_cagr_pct", "value_added_quantity_index"),
            ]:
                record[label] = annualized_growth(
                    {year: number(row[field]) for year, row in lookup.items()}, start, end
                )
            windows.append(record)
    by_sector = defaultdict(list)
    for row in sector_rows:
        by_sector[row["sector_code"]].append(row)
    sector_windows = []
    for code, rows in sorted(by_sector.items()):
        lookup = {int(row["year"]): row for row in rows}
        for start, end in PERIODS:
            record = {
                "sector_code": code,
                "sector": SECTORS[code],
                "period_start": start,
                "period_end": end,
                "elapsed_years": end - start,
                "industry_count": int(lookup[end]["industry_count"]),
                "share_of_account_nominal_value_added_pct_at_end": number(
                    lookup[end]["share_of_account_nominal_value_added_pct"]
                ),
            }
            for component, field in [
                ("value_added", "value_added_contribution_pp"),
                ("capital", "capital_contribution_pp"),
                ("labor", "labor_contribution_pp"),
                ("tfp", "integrated_tfp_growth_contribution_pp"),
            ]:
                record[f"mean_annual_{component}_contribution_pp"] = mean_contribution(
                    {year: number(row[field]) for year, row in lookup.items()}, start, end
                )
            members = [
                row
                for row in windows
                if row["sector_code"] == code
                and row["period_start"] == start
                and row["period_end"] == end
            ]
            eligible = [row for row in members if row["tfp_cagr_pct"] is not None]
            record["industries_with_available_tfp_growth"] = len(eligible)
            record["industries_with_positive_measured_tfp_growth"] = sum(
                row["tfp_cagr_pct"] > 0 for row in eligible
            )
            sector_windows.append(record)
    aggregate = {
        int(row["year"]): number(row["value"])
        for row in contribution_rows
        if row["industry_code"] == "ALL" and row["component"] == "Integrated TFP Growth"
    }
    breadth = []
    for start, end in PERIODS:
        rows = [row for row in windows if row["period_start"] == start and row["period_end"] == end]
        eligible = [row for row in rows if row["tfp_cagr_pct"] is not None]
        breadth.append(
            {
                "period_start": start,
                "period_end": end,
                "available_industries": len(eligible),
                "positive_measured_tfp_industries": sum(
                    row["tfp_cagr_pct"] > 0 for row in eligible
                ),
                "negative_measured_tfp_industries": sum(
                    row["tfp_cagr_pct"] < 0 for row in eligible
                ),
                "aggregate_mean_tfp_contribution_pp": mean_contribution(aggregate, start, end),
            }
        )
    before = {
        row["industry_code"]: row
        for row in windows
        if (row["period_start"], row["period_end"]) == (2011, 2019)
    }
    recent = {
        row["industry_code"]: row
        for row in windows
        if (row["period_start"], row["period_end"]) == (2019, 2024)
    }
    higher = [
        code
        for code in recent
        if recent[code]["tfp_cagr_pct"] is not None
        and before[code]["tfp_cagr_pct"] is not None
        and recent[code]["tfp_cagr_pct"] > before[code]["tfp_cagr_pct"]
    ]
    snapshots = []
    for code in sorted(SECTORS):
        old = next(
            row
            for row in sector_windows
            if row["sector_code"] == code
            and (row["period_start"], row["period_end"]) == (2011, 2019)
        )
        new = next(
            row
            for row in sector_windows
            if row["sector_code"] == code
            and (row["period_start"], row["period_end"]) == (2019, 2024)
        )
        snapshots.append(
            {
                "sector_code": code,
                "sector": SECTORS[code],
                "industry_count": new["industry_count"],
                "nominal_account_value_added_share_pct_2024": new[
                    "share_of_account_nominal_value_added_pct_at_end"
                ],
                "tfp_contribution_pp_2011_2019": old["mean_annual_tfp_contribution_pp"],
                "tfp_contribution_pp_2019_2024": new["mean_annual_tfp_contribution_pp"],
                "industries_positive_tfp_2019_2024": new[
                    "industries_with_positive_measured_tfp_growth"
                ],
                "industries_available_2019_2024": new["industries_with_available_tfp_growth"],
                "measurement_caution": code in MEASUREMENT_CAUTION_SECTORS,
            }
        )
    summary = {
        "industry_count": len(by_industry),
        "sector_count": len(by_sector),
        "current_first_year": 1997,
        "current_last_year": 2024,
        "current_release": "2026-04-27",
        "historical_first_year": 1947,
        "historical_last_year": 2016,
        "historical_vintage": "2020 experimental research",
        "breadth": breadth,
        "industries_with_higher_tfp_growth_than_2011_2019": len(higher),
        "sector_snapshot": snapshots,
        "domain_outcomes": outcome_summary(processed),
    }
    write_csv(reports / "industry_productivity_windows.csv", windows)
    write_csv(reports / "sector_contribution_windows.csv", sector_windows)
    write_csv(reports / "sector_snapshot.csv", snapshots)
    (reports / "sectors.json").write_text(json.dumps(summary, indent=2) + "\n")
    destination = root / "sectors/README.md"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(sector_report(summary, windows, sector_windows))
    files = [
        {"path": path, "sha256": sha256(root / path)}
        for path in [
            "reports/industry_productivity_windows.csv",
            "reports/sector_contribution_windows.csv",
            "reports/sector_snapshot.csv",
            "reports/sectors.json",
            "sectors/README.md",
        ]
    ]
    return summary, files


def sector_report(summary: dict, industries: list[dict], sector_windows: list[dict]) -> str:
    construction, airfares, computers = (
        summary["domain_outcomes"][key] for key in ("construction", "airfares", "computer_prices")
    )
    latest = next(
        row
        for row in summary["breadth"]
        if (row["period_start"], row["period_end"]) == (2019, 2024)
    )
    prior = next(
        row
        for row in summary["breadth"]
        if (row["period_start"], row["period_end"]) == (2011, 2019)
    )
    sensitivity = next(
        row
        for row in summary["breadth"]
        if (row["period_start"], row["period_end"]) == (2021, 2024)
    )
    leaders = sorted(
        (
            row
            for row in summary["sector_snapshot"]
            if row["tfp_contribution_pp_2019_2024"] is not None
        ),
        key=lambda row: row["tfp_contribution_pp_2019_2024"],
        reverse=True,
    )[:3]
    leading_text = "; ".join(
        f"{row['sector']} ({row['tfp_contribution_pp_2019_2024']:.3f} pp/year)" for row in leaders
    )
    text = f"""<div align="center">
  <h1>Technological Progress, Sector by Sector</h1>
  <p><a href="#the-comparable-sector-view">Overview</a> ·
  <a href="#all-major-sectors">Sectors</a> ·
  <a href="#historical-context-from-1947">Historical context</a> ·
  <a href="#data-and-reproduction">Data</a></p>
</div>

---

## The comparable sector view

The current BEA-BLS integrated account contains **{summary["industry_count"]} industries**,
grouped here into **{summary["sector_count"]} non-overlapping major sectors**.
It covers 1997-2024, in the April 2026 release. All industries are retained,
not just the fastest-growing or most technology-associated examples.

The [thematic chapters](../reports/chapters/README.md) connect accounting to
capability, deployment and public outcomes. The
[20-sector coverage map](../reports/sector_outcome_coverage.md)
states which measures are direct, selected-subsector context or still missing;
national outcomes are not silently assigned to a single producer industry.

**These are integrated production-account estimates, not the official BLS
industry productivity series.** Industry TFP uses gross output and KLEMS
inputs. Integrated labor productivity is **gross output per hour**, not the
aggregate value-added-per-hour measure in the main report. Nonmarket output,
quality adjustment, prices, utilization and measurement can materially affect
the estimates; negative measured TFP is not proof of technological regression
or worse service quality.

Three different questions stay separate:

1. **Within an industry:** how fast did its published TFP or output/hour index grow?
2. **Economic relevance:** how much current-dollar value added does it represent in this account?
3. **Aggregate contribution:** how much did its TFP contribute in the publisher's growth accounting?

The industry table uses compound annual growth rates. The broad-sector chart
**sums published additive contributions**, never averages productivity indexes.
Contributions are mean annual **percentage points of aggregate real
value-added growth**, not a sector's own percentage growth rate. Nominal shares
come from the same account and vintage, not the latest macro GDP release, and
are neither real-output shares nor a progress score.

In 2019-2024, **{latest["positive_measured_tfp_industries"]} of
{latest["available_industries"]} industries** had positive measured TFP growth.
**{summary["industries_with_higher_tfp_growth_than_2011_2019"]}** had higher measured
TFP growth than in 2011-2019. These are unweighted counts, not significance tests
or a causal AI finding. The account-wide mean TFP contribution was
**{latest["aggregate_mean_tfp_contribution_pp"]:.3f} pp/year**, versus
**{prior["aggregate_mean_tfp_contribution_pp"]:.3f}** in 2011-2019. The 2021-2024
window gives **{sensitivity["aggregate_mean_tfp_contribution_pp"]:.3f} pp/year**,
showing why pandemic-era endpoint sensitivity matters.

Positive measured growth was present in **{prior["positive_measured_tfp_industries"]} of
{prior["available_industries"]} industries** in 2011-2019. A larger aggregate
contribution therefore must not be read as a wider prevalence of positive
industry productivity growth. The largest recent broad-sector TFP contributions
were {leading_text}. These contributions combine economic weight and measured
TFP; they are not a ranking of technological breakthroughs. In particular,
imputation-sensitive property output is not direct evidence of better building
technology. All industries remain included; caution flags are interpretive,
not grounds for dropping inconvenient results.

![Sector contributions from integrated TFP](../publication/substack/sector_contributions.png)

## All major sectors

Latest shares are of this account's nominal value added. The contribution
columns are pp/year; the final column counts positive measured industry TFP
growth, not the number of sectors in which social welfare improved.

| Sector | Industries | 2024 share | TFP pp 2011-19 | TFP pp 2019-24 | Positive TFP industries |
| --- | --- | --- | --- | --- | --- |
"""
    for row in summary["sector_snapshot"]:
        text += (
            f"| [{row['sector']}](#sector-{row['sector_code']}) | {row['industry_count']} | "
            f"{format_value(row['nominal_account_value_added_share_pct_2024'])}% | "
            f"{format_value(row['tfp_contribution_pp_2011_2019'], signed=True, digits=3)} | "
            f"{format_value(row['tfp_contribution_pp_2019_2024'], signed=True, digits=3)} | "
            f"{row['industries_positive_tfp_2019_2024']}/"
            f"{row['industries_available_2019_2024']} |\n"
        )
    text += """

## Industry detail within each sector

Index growth below is within an industry. The 2017=100 source bases and 2011
comparison dates do not make index levels comparable measures of technology
or social value across industries. Digital hardware, software/data services
and computer-systems design sit in different economic sectors; there is no
unique official "AI industry" and these results do not identify an AI effect.

"""
    lookup = {
        (row["industry_code"], row["period_start"], row["period_end"]): row for row in industries
    }
    for code, name in SECTORS.items():
        text += f'<a id="sector-{code}"></a>\n\n### {name}\n\n'
        if code in MEASUREMENT_CAUTION_SECTORS:
            text += (
                "**Measurement caution:** imputation, nonmarket output or quality measurement "
                "is especially important here. This flag does not mean all activity in the "
                "sector is nonmarket. Accounting productivity is not a direct measure of "
                "service quality, social value or technological progress.\n\n"
            )
        text += (
            "| Industry | TFP growth 2011-2019 | TFP growth 2019-2024 | "
            "Output/hour growth 2019-2024 | 2024 nominal account share |\n"
            "| --- | --- | --- | --- | --- |\n"
        )
        members = [
            row
            for row in industries
            if row["sector_code"] == code
            and (row["period_start"], row["period_end"]) == (2019, 2024)
        ]
        for row in members:
            before = lookup[(row["industry_code"], 2011, 2019)]
            text += (
                f"| {row['industry']} | {format_value(before['tfp_cagr_pct'], signed=True)}% | "
                f"{format_value(row['tfp_cagr_pct'], signed=True)}% | "
                f"{format_value(row['gross_output_per_hour_cagr_pct'], signed=True)}% | "
                f"{format_value(row['share_of_account_nominal_value_added_pct_at_end'])}% |\n"
            )
        text += "\n"
    text += f"""
## Historical context from 1947

The overall study is framed from 1945; the historical sector research starts in
**1947**, not 1945. The 2020 research tables cover 1947-2016 and publish nine
broad-group contributions. **The authors explicitly describe these estimates
as experimental and significantly lower quality than the current account**,
because of assumptions needed for the long history.

They are kept as a separate vintage, not spliced, rebased or appended to create
a supposedly harmonized 1947-2024 series. The graphic uses the publisher's
non-overlapping periods and groups. Cell values are pp/year contributions to
aggregate real value-added growth, not industry growth rates or welfare gains.

![Historical sector TFP contributions](../publication/substack/sector_history.png)

## Sector production is not the whole technological story

The sector accounts complement, rather than replace, the [1945-framed main
analysis](../reports/pilot.md). Mortality, life expectancy, electricity costs
and deployment measure different outcomes. A health-sector accounting residual
does not identify the effect of genomics, nor does a manufacturing growth rate
measure all physical technological progress. Economic sectors and technology
domains do not line up one-to-one.

### Construction: delivery duration

Census/HUD's published national one-unit total rose from
**{construction["baseline_value"]:.1f} months in 2011** to
**{construction["latest_value"]:.1f} in {construction["latest_year"]}**
({construction["change_since_2011_pct"]:+.1f}%), below the series peak of
{construction["peak_value"]:.1f} in {construction["peak_year"]}. These are new
private buildings completed in permit-issuing places, grouped by completion
year. The total includes built-for-rent units; it is not an average of the
displayed builder subgroups. The observed history begins in 1971, not 1945.

This is a delivery-time outcome, not output/hour or a fixed-quality
construction cost. Project mix, size, financing, weather and capacity affect
duration. It excludes time before the start of construction. Census uses
published month conventions, not exact elapsed-day measurements; historical
uncertainty bands are not available in this workbook. Annual changes are not
treated as significance tests or causal effects of technology.

![One-unit construction duration](../publication/substack/construction_time.png)

### Passenger aviation: relative fares

The published airline-fare CPI divided by all-items CPI, rebased to 2011=100,
is **{airfares["latest_value"]:.1f} in {airfares["latest_year"]}**
({airfares["change_since_2011_pct"]:+.1f}% since 2011). The
{airfares["last_full_monthly_coverage_year"]} endpoint with 12 available monthly
observations gives **{airfares["change_to_full_coverage_endpoint_pct"]:+.1f}%**.
Published BLS `M13` annuals are used throughout, including sparse early sampling
from 1964. October 2025 is unavailable for both fare and all-items CPI; the
official annual indexes are retained, not replaced by an analyst monthly mean.

This is a relative consumer-price index, not dollars per trip, a fare quote,
passenger-mile cost, travel time, access, income affordability or evidence
about all freight/warehousing. Competition, regulation, taxes, energy and
service quality also matter; lower relative fares do not isolate innovation.
The long history is the published CPI ratio, not a reconstruction under one
constant collection/weighting method. Current BLS pricing includes applicable
taxes and fees, with a first checked bag assigned to a carrier-specific share
of quotes; carry-on and extra checked bags and frequent-flyer discounts are
not tracked. See the [BLS method](https://www.bls.gov/cpi/factsheets/airline-fares.htm).

![Airline fares relative to all-items prices](../publication/substack/airline_fares.png)

### Computing hardware: a price benchmark, not an AI score

BEA's quality-adjusted chained price index for computers and peripherals in
private fixed investment spans 1959-{computers["latest_year"]}. In its published
2017=100 units it moves from **{computers["baseline_value"]:.3f} in 2011** to
**{computers["latest_value"]:.3f} in {computers["latest_year"]}**
({computers["change_since_2011_pct"]:+.2f}%). The dramatic historical decline
must not be assumed to continue at the same pace after 2011 in this series.

The chart uses the published price index, with no CPI deflation. It is not a
retail price, fixed-task compute-per-dollar benchmark, frontier GPU price,
software capability or measure of AI adoption. Quality adjustment and changing
equipment composition matter. Computing-related activity also crosses
manufacturing, information and professional services; no single sector is
"all computing."

![Computer investment price index](../publication/substack/computer_prices.png)

Alongside the previous energy and health measures, these additions broaden
the outcome evidence. The portfolio still lacks comprehensive sector-specific
welfare/delivery measures. These are explicit examples, not a representative
sample of all technologies or a scorecard that declares society unstuck.

## Data and reproduction

The complete source workbooks, concordance, notes and original historical
quality warning are archived under `data/raw/`. The
[industry-year panel](../data/processed/industry_productivity_annual.csv)
contains every current industry and year. All published
[contribution components](../data/processed/industry_growth_contributions_annual.csv)
retain their hierarchy: capital/labor details must not be added again to their
parent totals. [Broad-sector aggregates](../data/processed/sector_growth_contributions_annual.csv)
sum only non-overlapping industries and additive quantities.

The [historical published periods](../data/processed/sector_historical_contributions.csv)
retain their source vintage. The [checks](../data/processed/sector_data_checks.csv)
verify the gross-output/hour concept within source rounding precision,
industry-to-aggregate contributions and source equations. These are internal
accounting checks, not independent validation of the economic model or causal
proof of technical progress. Missing values are not zero and incomplete
sector inputs are not silently reweighted.

Rebuild with the normal `build`, `analyze`, `charts`, `bundle`, and `verify`
commands from the repository root; see [setup and methods](../data/README.md).
The [full replayable download](../downloads/unstuck-pilot.zip) includes the data,
source workbooks, exact plotted CSVs, reports and code, not metadata alone.

Sources: [BEA-BLS KLEMS catalogue](https://www.bea.gov/data/special-topics/integrated-industry-level-production-account-klems),
[2026 account methods](https://apps.bea.gov/scb/issues/2026/04-april/0426-integrated-industry-level-production.htm),
and the historical research workbooks linked from that catalogue.
"""
    return text
