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
    }
    evidence = [
        {
            "domain": "Productivity",
            "measured": "Nonfarm business output per hour; rolling growth and historical windows",
            "not_yet_measured": (
                "Total factor productivity, sectoral breadth, causal AI contribution"
            ),
        },
        {
            "domain": "Energy",
            "measured": "Wind + utility-scale solar deployment; real residential unit prices",
            "not_yet_measured": (
                "Generation and system costs, reliability, rooftop solar, income access"
            ),
        },
        {
            "domain": "Biotechnology",
            "measured": "Sequencing production costs through May 2022",
            "not_yet_measured": (
                "Treatment access, clinical effectiveness, disease-specific outcomes"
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
    text = f"""# Unstuck: first evidence, not a verdict

Source snapshot retrieved through {summary["snapshot_retrieved_at_utc"][:10]}.
Annual observations end in {end}; the sequencing workbook ends on {s["last_date"]}.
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
"""
    for row in evidence:
        text += f"| {row['domain']} | {row['measured']} | {row['not_yet_measured']} |\n"
    text += """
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
