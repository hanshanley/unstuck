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
    from .baseline_report import pilot_text
    from .breadth import analyze_breadth
    from .causal_analysis import analyze_causal
    from .chapters import build_chapters
    from .frontier_analysis import analyze_frontier
    from .holistic_analysis import analyze_holistic
    from .inference import analyze_inference
    from .international import analyze_international
    from .preregistration import evaluate as evaluate_preregistration
    from .registry import load_contract
    from .robustness import analyze_robustness
    from .sector_analysis import analyze_sectors
    from .synthesis import claim_facts, render_synthesis
    from .tech_analysis import analyze_technology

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
    summary["preregistration"], prereg_files = evaluate_preregistration(root, contract)
    summary["holistic"], holistic_files = analyze_holistic(root)
    summary["frontier"], frontier_files = analyze_frontier(root)
    summary["technology"], technology_files = analyze_technology(root)
    summary["international"], international_files = analyze_international(
        root, summary["frontier"]["pip"]
    )
    summary["causal"], causal_files = analyze_causal(root)
    summary["chapters"], chapter_files = build_chapters(root, summary, claim_facts(summary))
    synthesis_files = render_synthesis(root, summary, contract, claims)
    evidence = [
        {
            "domain": "Technology frontier panel",
            "measured": "13 registered capability/cost series with era trend tests since 1947",
            "not_yet_measured": "Transport speed, battery prices, delivered fixed-task performance",
        },
        {
            "domain": "Productivity and households",
            "measured": "1945-onward GDP/person; labor/TFP era tests; Census income and Gini",
            "not_yet_measured": "Wealth; U.S. equivalised disposable income; AI share",
        },
        {
            "domain": "Sector production account",
            "measured": "63 industries / 20 sectors; counts, weights and concentration",
            "not_yet_measured": "Causality, service quality and harmonized postwar sector data",
        },
        {
            "domain": "Energy",
            "measured": "PV capex/LCOE, module price, wind LCOE, fossil heat rate, deployment, "
            "prices, reliability, energy CO2, budget",
            "not_yet_measured": "Firm delivered-system cost, observed bills, rooftop solar",
        },
        {
            "domain": "Biotechnology and health",
            "measured": "Life expectancy, cancer mortality, sequencing cost, FDA approvals, RCTs",
            "not_yet_measured": "National treatment uptake, cause-specific attribution, access",
        },
        {
            "domain": "Computing and AI",
            "measured": "Transistors, supercomputers, memory/disk prices, BEA prices, AI "
            "compute, accelerator price-performance, one writing-task RCT",
            "not_yet_measured": "Delivered fixed-task performance, representative adoption",
        },
        {
            "domain": "Transport and construction",
            "measured": "Industry accounts; build duration, airfares, vehicle fuel economy, "
            "launch cost",
            "not_yet_measured": "Fixed-quality building costs, journey times, freight, safety",
        },
        {
            "domain": "Agriculture, learning and peers",
            "measured": "USDA farm TFP and corn yield; NAEP grade 4; peer GDP, longevity, "
            "disposable income",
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
                "baseline_report.py",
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
                "frontier_analysis.py",
                "preregistration.py",
                "tech_analysis.py",
                "tech_data.py",
                "tech_report.py",
            )
        },
        "research_inputs_sha256": {
            path: sha256(root / path)
            for path in (
                "research/metrics.toml",
                "research/claims.toml",
                "research/sector_domain_map.csv",
                "research/causal_studies.toml",
                "research/preregistration.toml",
                "research/technology.toml",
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
        + frontier_files
        + technology_files
        + prereg_files
        + synthesis_files
        + holistic_files
        + international_files
        + causal_files
        + chapter_files,
    }
    (reports / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return summary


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
