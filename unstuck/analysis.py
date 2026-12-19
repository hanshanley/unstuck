"""Describe the pilot evidence without treating associations as causal effects."""

from __future__ import annotations

import csv
import json
import math
from importlib.metadata import version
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


def postwar_context(processed: Path) -> dict:
    output = {
        int(row["year"]): number(row["derived_real_gdp_per_capita_chained_2017_usd"])
        for row in read_table(processed / "real_gdp_per_capita_annual.csv")
    }
    life = {
        int(row["year"]): number(row["period_life_expectancy_at_birth_years"])
        for row in read_table(processed / "life_expectancy_annual.csv")
    }
    end = max(year for year, value in output.items() if value is not None)
    life_end = max(year for year, value in life.items() if value is not None)
    output_windows = [
        {
            "start_year": start,
            "end_year": stop,
            "elapsed_years": stop - start,
            "annualized_real_gdp_per_capita_growth_pct": annualized_growth(output, start, stop),
        }
        for start, stop in [
            (1945, 1973),
            (1947, 1973),
            (1950, 1973),
            (1973, 2011),
            (2011, 2019),
            (2019, end),
            (2011, end),
            (end - 10, end),
            (end - 5, end),
        ]
    ]
    life_windows = [
        {
            "start_year": start,
            "end_year": stop,
            "elapsed_years": stop - start,
            "change_in_period_life_expectancy_years": life[stop] - life[start],
            "mean_annual_gain_years": (life[stop] - life[start]) / (stop - start),
        }
        for start, stop in [
            (1945, 1973),
            (1973, 2011),
            (2011, 2019),
            (2011, life_end),
            (2019, life_end),
        ]
    ]
    coverage = []
    for label, name, field, start, frequency, note in [
        (
            "Real GDP per person",
            "real_gdp_per_capita_annual",
            "derived_real_gdp_per_capita_chained_2017_usd",
            1945,
            "annual",
            "Derived from BEA GDP and population",
        ),
        (
            "Period life expectancy",
            "life_expectancy_annual",
            "period_life_expectancy_at_birth_years",
            1945,
            "annual estimates",
            "National from 1929; earlier death-registration states",
        ),
        (
            "Labor productivity",
            "productivity_annual",
            "index_2017_100",
            None,
            "annual",
            "Ten-year growth needs ten earlier years",
        ),
        (
            "Total factor productivity",
            "total_factor_productivity_annual",
            "index_2017_100",
            None,
            "annual",
            "SIC/NAICS historical link; direct BLS overlap from 1987",
        ),
        (
            "Electricity generation per person",
            "postwar_energy_annual",
            "generation_kwh_per_person",
            None,
            "annual",
            "Utility-scale producer coverage expands in 1989",
        ),
        (
            "Real residential electricity price",
            "postwar_energy_annual",
            "real_residential_price_cents_per_kwh",
            None,
            "annual",
            "Historical utility coverage changes; 2025 CPI has 11 available months",
        ),
        (
            "Wind plus utility-scale solar share",
            "electricity_mix_annual",
            "wind_solar_share_pct",
            1990,
            "annual",
            "Focused comparison uses the post-1989 producer coverage",
        ),
        (
            "Sequencing production cost",
            "sequencing_costs",
            "cost_per_genome_usd",
            None,
            "irregular snapshots",
            "2008 platform/coverage change; not clinical prices",
        ),
        (
            "Solar plant capital cost",
            "solar_capex_annual",
            "weighted_mean_usd_per_w_dc",
            None,
            "annual project samples",
            "Sparse early years; 2024-2025 preliminary",
        ),
        (
            "Cancer mortality",
            "cancer_mortality_annual",
            "observed_deaths_per_100k",
            None,
            "annual",
            "2000 age standard; observed rates only",
        ),
        (
            "All-items CPI deflator",
            "cpi_annual",
            "index_1982_84_100",
            1945,
            "published annual",
            "2025 October unavailable; published annual value is retained",
        ),
        (
            "One-unit building duration",
            "construction_time_annual",
            "mean_months_start_to_completion",
            None,
            "annual completion cohorts",
            "New private buildings in permit-issuing places; not permitting time or output/hour",
        ),
        (
            "Airline fares relative to CPI",
            "airline_fares_annual",
            "relative_fare_price_2011_100",
            None,
            "published annual indexes",
            "Published M13; sparse early fare sampling; 2025 October unavailable",
        ),
        (
            "Computer investment price",
            "computer_investment_prices_annual",
            "published_price_index_2017_100",
            None,
            "annual price index",
            "BEA investment price index, not fixed-task computing cost or AI capability",
        ),
    ]:
        rows = [
            row for row in read_table(processed / f"{name}.csv") if number(row[field]) is not None
        ]
        period = "date" if "date" in rows[0] else "year"
        periods = sorted(row[period] for row in rows)
        analysed = str(start) if start is not None else periods[0]
        coverage.append(
            {
                "measure": label,
                "first_source_period": periods[0],
                "analysed_from": analysed,
                "latest_source_period": periods[-1],
                "source_observations": len(rows),
                "study_window_observations": sum(
                    int(row[period][:4]) >= int(analysed[:4]) for row in rows
                ),
                "frequency": frequency,
                "qualification": note,
            }
        )
    industry_panel = read_table(processed / "industry_productivity_annual.csv")
    historical_panel = [
        row
        for row in read_table(processed / "sector_historical_contributions.csv")
        if row["component"] == "MFP" and row["sector_key"] != "ALL"
    ]
    coverage.extend(
        [
            {
                "measure": "Integrated industry productivity",
                "first_source_period": "1997",
                "analysed_from": "1997",
                "latest_source_period": "2024",
                "source_observations": len(industry_panel),
                "study_window_observations": len(industry_panel),
                "frequency": "industry-year panel",
                "qualification": "63 industries; integrated gross-output concept, not official BLS",
            },
            {
                "measure": "Historical sector contributions",
                "first_source_period": "1947-1963",
                "analysed_from": "1947",
                "latest_source_period": "2007-2016",
                "source_observations": len(historical_panel),
                "study_window_observations": sum(
                    (int(row["period_start"]), int(row["period_end"])) != (1947, 2016)
                    for row in historical_panel
                ),
                "frequency": "published sector-period averages",
                "qualification": "2020 experimental research vintage; no link to current account",
            },
        ]
    )
    energy = read_table(processed / "postwar_energy_annual.csv")
    generated = [row for row in energy if row["generation_kwh_per_person"]]
    priced = [row for row in energy if row["real_residential_price_cents_per_kwh"]]
    return {
        "frame_start_year": 1945,
        "real_gdp_per_capita": {
            "latest_year": end,
            "first_value": output[1945],
            "latest_value": output[end],
            "dollar_base_year": 2017,
            "fold_change": output[end] / output[1945],
            "growth_windows": output_windows,
        },
        "life_expectancy": {
            "latest_year": life_end,
            "first_value": life[1945],
            "latest_value": life[life_end],
            "change_since_1945_years": life[life_end] - life[1945],
            "value_2011": life[2011],
            "change_since_2011_years": life[life_end] - life[2011],
            "growth_windows": life_windows,
        },
        "energy": {
            "first_generation_year": int(generated[0]["year"]),
            "first_generation_kwh_per_person": float(generated[0]["generation_kwh_per_person"]),
            "latest_generation_year": int(generated[-1]["year"]),
            "latest_generation_kwh_per_person": float(generated[-1]["generation_kwh_per_person"]),
            "first_price_year": int(priced[0]["year"]),
            "first_real_price_cents": float(priced[0]["real_residential_price_cents_per_kwh"]),
            "latest_price_year": int(priced[-1]["year"]),
            "latest_real_price_cents": float(priced[-1]["real_residential_price_cents_per_kwh"]),
        },
        "coverage": coverage,
        "cpi_monthly_gaps": [
            {
                "year": int(row["year"]),
                "available_months": int(row["available_monthly_observations"]),
                "note": row["monthly_coverage_notes"],
            }
            for row in read_table(processed / "cpi_annual.csv")
            if int(row["available_monthly_observations"]) < 12
        ],
    }


def analyze(root: Path = ROOT) -> dict:
    from .breadth import analyze_breadth
    from .causal_analysis import analyze_causal
    from .chapters import build_chapters
    from .holistic_analysis import analyze_holistic
    from .inference import analyze_inference
    from .international import analyze_international
    from .registry import load_contract
    from .robustness import analyze_robustness
    from .sector_analysis import analyze_sectors
    from .synthesis import claim_facts, render_synthesis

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
    history = postwar_context(processed)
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
    full_price_year = max(
        year
        for year, row in prices.items()
        if row["cpi_available_monthly_observations"] == "12" and row["real_cents_per_kwh"]
    )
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
        "historical_context": history,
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
            "latest_deflator_available_months": int(
                prices[end]["cpi_available_monthly_observations"]
            ),
            "latest_deflator_coverage_note": prices[end]["cpi_monthly_coverage_notes"],
            "latest_full_monthly_cpi_year": full_price_year,
            "real_price_change_full_cpi_pct": 100
            * (
                float(prices[full_price_year]["real_cents_per_kwh"])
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
    sector_summary, sector_files = analyze_sectors(root)
    summary["sectors"] = sector_summary
    contract, claims = load_contract(root)
    summary["inference"], inference_files = analyze_inference(root, contract)
    summary["breadth"], breadth_files = analyze_breadth(root, contract)
    summary["robustness"], robustness_files = analyze_robustness(root, contract, claims)
    summary["holistic"], holistic_files = analyze_holistic(root)
    summary["international"], international_files = analyze_international(root)
    summary["causal"], causal_files = analyze_causal(root)
    summary["chapters"], chapter_files = build_chapters(root, summary, claim_facts(summary))
    synthesis_files = render_synthesis(root, summary, contract, claims)
    evidence = [
        {
            "domain": "Productivity and households",
            "measured": "1945-onward GDP/person; labor/TFP era tests; Census income and Gini",
            "not_yet_measured": "Equivalised disposable income, survey sampling error, AI share",
        },
        {
            "domain": "Sector production account",
            "measured": "63 industries / 20 sectors; counts, weights and concentration",
            "not_yet_measured": "Causality, service quality and harmonized postwar sector data",
        },
        {
            "domain": "Energy",
            "measured": "PV capex/LCOE, deployment, prices, reliability, energy CO2, budget",
            "not_yet_measured": "Firm delivered-system cost, observed bills, rooftop solar",
        },
        {
            "domain": "Biotechnology and health",
            "measured": "Life expectancy, cancer mortality, sequencing cost, selected RCTs",
            "not_yet_measured": "National treatment uptake, cause-specific attribution, access",
        },
        {
            "domain": "Computing and AI",
            "measured": "Industry accounts, BEA hardware prices, one writing-task RCT",
            "not_yet_measured": "Fixed-task cost/performance series, representative adoption",
        },
        {
            "domain": "Transport and construction",
            "measured": "Industry accounts; one-unit build duration and relative airfares",
            "not_yet_measured": "Fixed-quality building costs, journey times, freight, safety",
        },
        {
            "domain": "Agriculture, learning and peers",
            "measured": "USDA farm TFP; NAEP grade 4; G7/selected-peer GDP and longevity",
            "not_yet_measured": "Food affordability, adult learning, harmonised peer income",
        },
    ]
    write_csv(reports / "productivity_windows.csv", windows)
    write_csv(reports / "rolling_productivity.csv", rolling)
    write_csv(reports / "total_factor_productivity_windows.csv", tfp_windows)
    write_csv(reports / "rolling_total_factor_productivity.csv", tfp_rolling)
    write_csv(reports / "evidence_matrix.csv", evidence)
    write_csv(reports / "historical_coverage.csv", history["coverage"])
    write_csv(
        reports / "real_gdp_per_capita_windows.csv",
        history["real_gdp_per_capita"]["growth_windows"],
    )
    write_csv(reports / "life_expectancy_windows.csv", history["life_expectancy"]["growth_windows"])
    (reports / "pilot.json").write_text(json.dumps(summary, indent=2) + "\n")
    (reports / "pilot.md").write_text(pilot_text(summary, evidence))
    manifest = {
        "processed_manifest_sha256": sha256(processed / "manifest.json"),
        "code_sha256": {
            name: sha256(ROOT / "unstuck" / name)
            for name in (
                "analysis.py",
                "sector_analysis.py",
                "registry.py",
                "inference.py",
                "breadth.py",
                "synthesis.py",
                "holistic_analysis.py",
                "international.py",
                "causal_analysis.py",
                "chapters.py",
                "robustness.py",
            )
        },
        "research_inputs_sha256": {
            path: sha256(root / path)
            for path in (
                "research/metrics.toml",
                "research/claims.toml",
                "research/sector_domain_map.csv",
                "research/causal_studies.toml",
            )
        },
        "requirements_lock_sha256": sha256(root / "requirements.lock"),
        "statistical_environment": {
            name: version(name) for name in ("statsmodels", "numpy", "scipy", "pandas")
        },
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
                "historical_coverage.csv",
                "real_gdp_per_capita_windows.csv",
                "life_expectancy_windows.csv",
            ]
        ]
        + sector_files
        + inference_files
        + breadth_files
        + robustness_files
        + synthesis_files
        + holistic_files
        + international_files
        + causal_files
        + chapter_files,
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


def verify_analysis(root: Path = ROOT) -> dict:
    verify_processed(root)
    manifest = json.loads((root / "reports" / "manifest.json").read_text())
    if (
        sha256(root / "data" / "processed" / "manifest.json")
        != manifest["processed_manifest_sha256"]
    ):
        raise ValueError("Processed data changed; rerun the analysis")
    for name, digest in manifest["code_sha256"].items():
        if sha256(ROOT / "unstuck" / name) != digest:
            raise ValueError(f"{name} changed; rerun the analysis")
    for path, digest in manifest["research_inputs_sha256"].items():
        if sha256(root / path) != digest:
            raise ValueError(f"{path} changed; rerun the analysis")
    if sha256(root / "requirements.lock") != manifest["requirements_lock_sha256"]:
        raise ValueError("Dependency lock changed; rerun the analysis")
    if any(version(name) != value for name, value in manifest["statistical_environment"].items()):
        raise ValueError("Statistical environment changed; rerun the analysis")
    for item in manifest["files"]:
        if sha256(root / item["path"]) != item["sha256"]:
            raise ValueError(f"{item['path']}: analysis checksum mismatch")
    return manifest
