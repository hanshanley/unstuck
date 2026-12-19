"""Takeaway-led thematic chapters and an honest bridge to all accounting sectors."""

from __future__ import annotations

from pathlib import Path

from .analysis import read_table
from .data import write_csv
from .sector_data import SECTORS
from .sources import sha256


def chapter_key(domain: str) -> str:
    return "services" if domain in {"education", "market_services", "public_services"} else domain


def build_chapters(root: Path, s: dict, f: dict) -> tuple[list[dict], list[dict]]:
    h = s["holistic"]
    income, gini, budget = (h[key] for key in ["income", "gini", "electricity_budget"])
    all_outages, ordinary = (h[key] for key in ["outages_all", "outages_ordinary"])
    reading = next(
        row for row in h["education"] if row["subject"] == "RED" and int(row["target_year"]) == 2019
    )
    math = next(
        row for row in h["education"] if row["subject"] == "MAT" and int(row["target_year"]) == 2019
    )
    sector = {row["sector_code"]: row for row in s["sectors"]["sector_snapshot"]}
    topics = {
        "economy": {
            "title": "Economy, productivity and household prosperity",
            "finding": f"Since 2011, output-per-hour growth has averaged {f['lp_era_recent']:.2f} "
            f"log points a year versus {f['lp_era_postwar']:.2f} in 1947-1973 and "
            f"{f['lp_era_slowdown']:.2f} in the 1973-1995 slowdown. The faster "
            f"{f['lp_recent']:.2f}% pace in 2019-{f['end']} is too short to establish a "
            "new regime.",
            "capability": "GDP/productivity cross-checks, not frontier capability.",
            "deployment": "All 63 industries; counts, fixed/end-period weights and concentration.",
            "benefit": f"Real median household income: {income['change_pct']:+.1f}% in "
            f"2019-{income['end_year']}; money-income Gini change {gini['change']:+.3f}.",
            "attribution": "Exploratory temporal inference/accounting; no causal AI effect.",
            "limits": "GDP/person and household income have different populations, deflators "
            "and meanings. Their growth gap is not an inequality decomposition. "
            "CPS processing/questionnaire changes limit pre-2017 comparisons. "
            "Source income sampling errors are not supplied in the FRED extract.",
            "figures": [
                "era_growth",
                "productivity",
                "rate_comparison",
                "income_uncertainty",
                "household_income",
            ],
            "tables": [
                "productivity_annual",
                "total_factor_productivity_annual",
                "household_income_annual",
            ],
        },
        "energy": {
            "title": "Energy: plant cost, deployment, delivery and environmental outcomes",
            "finding": f"Preliminary PV capex changed {f['solar_change']:+.1f}% since 2011, "
            f"wind/utility-solar generation reached {f['renewables']:.1f}%, and "
            f"real residential prices changed {f['power_change']:+.1f}%. "
            f"Energy CO2 per person changed {f['co2_change']:+.1f}%.",
            "capability": "Sampled PV installation costs; modeled LCOE kept separate.",
            "deployment": "Wind/utility-solar generation, excluding rooftop output.",
            "benefit": f"IEEE all-event SAIDI: {all_outages['first_value']:.1f} to "
            f"{all_outages['last_value']:.1f} minutes/customer/year in 2015-2025; "
            f"without major-event days: {ordinary['first_value']:.1f} to "
            f"{ordinary['last_value']:.1f}. The fixed-use cost/income benchmark "
            f"moves from {budget['first_value']:.2f}% to {budget['last_value']:.2f}% "
            "in 2019-2025; it is not observed household energy burden.",
            "attribution": "No causal effect of renewables is inferred from national co-movement.",
            "limits": "Event classification, utility coverage and weather affect reliability. "
            "Electricity prices are not total bills. The affordability illustration "
            "uses same-year nominal prices and income, not mixed real deflators. "
            "Energy CO2 excludes other GHGs and embodied imports. Preliminary solar "
            "sample mix, grid/storage costs, land and financing matter.",
            "figures": ["electricity", "electricity_reliability", "energy_co2"],
            "tables": [
                "solar_capex_annual",
                "electricity_mix_annual",
                "electricity_reliability_annual",
                "electricity_affordability_benchmark",
                "energy_co2_per_person_annual",
            ],
        },
        "health": {
            "title": "Biotechnology, treatment and population health",
            "finding": f"Cancer mortality changed {f['cancer_change']:+.1f}% since 2011, "
            f"while NCHS period life expectancy gained {f['life_gain']:.1f} years "
            f"through {f['health_end']}. The pre-pandemic 2011-2019 gain was "
            f"{f['life_gain_precovid']:.1f} years, so the flattening is not solely "
            "a result of choosing the pandemic trough as the endpoint.",
            "capability": "NHGRI production costs to May 2022, not clinical prices. FDA "
            f"approved {f['nme_recent']:.1f} new molecular entities a year in "
            f"2011-{f['nme_end']} vs {f['nme_prior']:.1f} in 2004-2010 (same definition; "
            f"rate ratio {f['nme_rr']:.2f}, 95% interval {f['nme_rr_low']:.2f}-"
            f"{f['nme_rr_high']:.2f}).",
            "deployment": "National uptake/access are not inferred from approvals or cost.",
            "benefit": "Observed age-adjusted cancer mortality and national period life tables; "
            "selected randomized clinical endpoints are assessed separately.",
            "attribution": "FOURIER/DAPA-HF identify scoped treatment contrasts; EVOLVE supplies "
            "a primary-null counterexample. These do not identify a genomics "
            "effect on national mortality or all healthcare productivity.",
            "limits": "Prevention, smoking, cardiovascular disease, injuries, public health, "
            "access and other causes affect population outcomes. Period estimates "
            "are not cohort forecasts. International WDI/UN/NCHS differences are "
            "reconciled rather than spliced. Drug-trial benefits do not establish "
            "national uptake, net cost-effectiveness or the absence of harms.",
            "figures": ["drug_approvals", "sequencing", "cancer_mortality", "life_expectancy"],
            "tables": [
                "fda_new_molecular_entities_annual",
                "sequencing_costs",
                "cancer_mortality_annual",
                "life_expectancy_annual",
            ],
        },
        "computing": {
            "title": "Computing and AI: hardware slowed while AI compute accelerated",
            "finding": f"Transistors per chip doubled every {f['d_transistors_recent']:.1f} "
            f"years after 2011, against {f['d_transistors_it']:.1f} in 1995-2011, and memory "
            f"prices halved every {f['d_memory_price_recent']:.1f} years, against "
            f"{f['d_memory_price_it']:.1f}; {f['computing_slower_n']} of "
            f"{f['computing_tested']} registered computing measures slowed. Training compute "
            f"of the largest AI model grew about {f['ai_multiple']:.1f} times a year. "
            "Peak AI-accelerator performance per release-price dollar doubled every "
            f"{f['hw_best']:.1f} years at each chip's best precision (95% interval "
            f"{f['hw_best_low']:.1f}-{f['hw_best_high']:.1f}), but only every "
            f"{f['hw_fp32']:.1f} years at FP32. A randomized writing experiment found "
            "40% less task time and 18% higher rated quality. Neither is a national AI effect.",
            "capability": "The technology panel's six computing series, Epoch AI accelerator "
            "price-performance and one controlled writing-task result.",
            "deployment": "Representative firm workflow use is not established by experimental "
            "exposure or self-reported follow-up adoption.",
            "benefit": "Studied task time/rated quality; not measured GDP spillovers.",
            "attribution": "Random assignment to availability, not identical actual usage. "
            "Published estimates, not our participant-level reanalysis.",
            "limits": "Short incentivised tasks, selected college-educated participants, "
            "control-group usage and evaluator scores limit transportability. "
            "Peak FLOP/s at list price is not delivered performance or AI capability, and "
            "much of the best-precision trend comes from lower-precision formats. "
            "Near-flat BEA investment prices alone would not establish a slowdown; the panel's "
            "transistor, supercomputer, memory and disk series are needed alongside it. "
            "Computing progress alone cannot refute a thesis that already allows it.",
            "figures": ["computing_frontier", "hardware_price_performance", "computer_prices"],
            "tables": [
                "technology_series",
                "ml_hardware_price_performance",
                "computer_investment_prices_annual",
                "industry_productivity_annual",
            ],
        },
        "built_environment": {
            "title": "Housing, construction and infrastructure delivery",
            "finding": f"Published one-unit completion duration moved from {f['build_start']:.1f} "
            f"to {f['build_end']:.1f} months in 2011-{f['build_year']}. This is a "
            "direct delivery-time outcome, not a pure technology measure.",
            "capability": "Construction-industry productivity is an accounting cross-check, "
            "not a fixed-quality engineering cost frontier.",
            "deployment": "National one-unit completion cohorts in permit-issuing places; "
            "not all infrastructure projects or permitting stages.",
            "benefit": "Duration; fixed-quality costs and housing access remain gaps.",
            "attribution": "Mix, size, capacity, finance, weather and regulation compete.",
            "limits": "Imputed real-estate service output is not evidence of better building "
            "technology. Land and financing are not construction technique. "
            "The latest duration is below the pandemic-era peak; the series does "
            "not imply continuous worsening. No historical survey error band is invented.",
            "figures": ["construction_time"],
            "tables": ["construction_time_annual", "industry_productivity_annual"],
        },
        "transport": {
            "title": "Transport and logistics: a narrow price gain is not the whole system",
            "finding": f"Relative airline fares changed {f['fare_change']:+.1f}% since 2011; "
            f"the last full-month-coverage endpoint gives {f['fare_sensitivity']:+.1f}%. "
            "This is a consumer-price outcome, not an all-transport performance index.",
            "capability": "No comprehensive fixed-quality passenger/freight frontier.",
            "deployment": "The economic account covers transport/warehousing; route availability "
            "and actual technology adoption are not inferred from that output.",
            "benefit": "Relative airfare CPI, not affordability relative to income.",
            "attribution": "Fuel, competition, tax, regulation and service are not separated.",
            "limits": "Published M13 values are not means of the available monthly quotes. "
            "October 2025 is missing in both CPI series; no month is imputed. "
            "Fares are not dollars/trip, passenger-mile cost, journey time, safety, "
            "freight performance or access. Long-run CPI methods also change.",
            "figures": ["airline_fares"],
            "tables": ["airline_fares_annual", "industry_productivity_annual"],
        },
        "space": {
            "title": "Space launch: a long stall, then a break",
            "finding": "The cheapest launch to low Earth orbit was "
            f"${f['launch_plateau_cost']:,.0f}/kg with {f['launch_plateau_vehicle']} in "
            f"{f['launch_plateau_year']} and ${f['launch_stall_cost']:,.0f} with "
            f"{f['launch_stall_vehicle']} in {f['launch_stall_from']}, then fell to "
            f"${f['launch_break_cost']:,.0f} with {f['launch_break_vehicle']} in "
            f"{f['launch_break_year']} and ${f['launch_best_cost']:,.0f} with "
            f"{f['launch_best_vehicle']} in {f['launch_best_year']} (constant 2021 dollars).",
            "capability": "CSIS dedicated-launch cost per kg by vehicle, an engineering-cost "
            "frontier.",
            "deployment": "Launch counts and realised prices with reuse are not measured here.",
            "benefit": "Indirect: cheaper launch enables services such as satellite broadband, "
            "which are not measured.",
            "attribution": "A descriptive frontier; it does not identify which design, "
            "management or policy changes caused the break.",
            "limits": "Estimates at each vehicle's first launch, not prices over its life. The "
            "series ends with vehicles first launched in 2019, so later reuse gains and "
            "newer vehicles are absent. The post-stall frontier is "
            f"{f['launch_post_stall']} alone.",
            "figures": ["launch_costs"],
            "tables": ["launch_cost_vehicles"],
        },
        "agriculture": {
            "title": "Agriculture and food: a substantial physical-production counterexample",
            "finding": f"Farm output is {f['farm_output_fold']:.2f} times its 1948 level by "
            f"{f['farm_end']}, with aggregate inputs changing {f['farm_input_change']:+.1f}%. "
            f"TFP is {f['farm_tfp_fold']:.2f} times the initial level. "
            f"Its recent 2011-{f['farm_end']} CAGR is {f['farm_recent_rate']:.2f}%, "
            f"versus {f['farm_postwar_rate']:.2f}% in 1948-1973.",
            "capability": "Accounting input efficiency, not an isolated innovation effect.",
            "deployment": "Farm output/input indexes, not technology adoption shares.",
            "benefit": "Production efficiency, not food/consumer/environmental welfare.",
            "attribution": "The log output change decomposes into log inputs plus log TFP within "
            "source rounding. The residual is not pure technology.",
            "limits": "Weather, composition, quality and unmeasured externalities matter. "
            "Indexes are not tonnes of food or headcounts. Labor input includes "
            "the publisher's input concept. A large long-run advance can coexist "
            "with slower recent growth and a short post-2019 rebound.",
            "figures": ["farm_productivity"],
            "tables": ["agricultural_productivity_annual", "holistic_data_checks"],
        },
        "manufacturing": {
            "title": "Manufacturing, materials and automation: inspect the industries",
            "finding": "Manufacturing is not one uniform technology. Its summed integrated-TFP "
            f"contribution moved from {sector['31-33']['tfp_contribution_pp_2011_2019']:+.3f} "
            f"to {sector['31-33']['tfp_contribution_pp_2019_2024']:+.3f} pp/year; "
            "that is not its own productivity growth rate.",
            "capability": "Within-industry TFP/output-hour; hardware prices are a subset.",
            "deployment": "Industry real-output/input indexes, not automation adoption.",
            "benefit": "Contributions/output, not complete consumer/environmental effects.",
            "attribution": "Capital, outsourcing, industry shifts and TFP are not AI effects.",
            "limits": "Falling employment or nominal output share does not by itself establish "
            "falling real capability. Chained indexes are not added into a fabricated "
            "sector index. Hardware, software/data and systems design sit in different "
            "industries. All manufacturing industries are retained below.",
            "figures": ["sector_contributions"],
            "tables": ["industry_productivity_annual", "industry_growth_contributions_annual"],
        },
        "services": {
            "title": "Learning, public services and market services",
            "finding": "NCES grade-4 changes, 2024 minus 2019: reading "
            f"{float(reading['difference_points']):+.2f} scale points; mathematics "
            f"{float(math['difference_points']):+.2f}. "
            "Both official paired comparisons classify 2024 as LOWER. "
            "These are measured learning outcomes, not an education-technology effect.",
            "capability": "No broad service-quality frontier is inferred from inputs or spending.",
            "deployment": "Accounting coverage includes all market/public service sectors; "
            "representative EdTech and workflow adoption are not yet established.",
            "benefit": "National grade-4 means; not all learning or public services.",
            "attribution": "Official paired-year statistical comparisons, not causal effects of "
            "screens, pandemic policy, resources or a particular curriculum.",
            "limits": "Different student cohorts, assessment conditions and subject scales "
            "must be respected. Scores are not percentages correct or grade-equivalent "
            "years. Publicly funded education crosses industry boundaries; NAEP is "
            "not a direct measure of all private education or government output. "
            "Finance, retail, hospitality and other services still need direct quality measures.",
            "figures": ["learning_outcomes"],
            "tables": [
                "learning_outcomes_assessments",
                "learning_official_comparisons",
                "industry_productivity_annual",
            ],
        },
    }
    directory = root / "reports/chapters"
    directory.mkdir(parents=True, exist_ok=True)
    files, chapters = [], []
    manufacturing = [
        row
        for row in read_table(root / "reports/industry_productivity_windows.csv")
        if row["sector_code"] == "31-33"
        and row["period_start"] == "2019"
        and row["period_end"] == "2024"
    ]
    mfg_path = root / "reports/manufacturing_industry_detail.csv"
    write_csv(mfg_path, manufacturing)
    for key, topic in topics.items():
        text = f"# {topic['title']}\n\n**Key takeaway:** {topic['finding']}\n\n"
        text += (
            "[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · "
            "[Coverage map](../sector_outcome_coverage.md)\n\n"
        )
        text += (
            "## Keep the evidence chain separate\n\n| Role | Evidence and scope |\n| --- | --- |\n"
        )
        for field in ["capability", "deployment", "benefit", "attribution"]:
            text += f"| {field.replace('_', ' ').title()} | {topic[field]} |\n"
        text += f"\n## Counterevidence and interpretation limits\n\n{topic['limits']}\n\n"
        for name in topic["figures"]:
            text += f"![{topic['title']}](../../publication/substack/{name}.png)\n\n"
        if key == "manufacturing":
            text += (
                f"## All {len(manufacturing)} manufacturing industries, 2019-2024\n\n"
                "Rates are within-industry CAGRs, not aggregate contributions.\n\n"
                "| Industry | TFP %/year | Output/hour %/year | Real output %/year |\n"
                "| --- | --- | --- | --- |\n"
            )
            for row in manufacturing:
                text += (
                    f"| {row['industry']} | {float(row['tfp_cagr_pct']):+.2f} | "
                    f"{float(row['gross_output_per_hour_cagr_pct']):+.2f} | "
                    f"{float(row['gross_output_cagr_pct']):+.2f} |\n"
                )
        if key in {"health", "computing"}:
            text += "\n[Assessed studies and design gates](../causal_evidence.md).\n\n"
        if key == "health":
            text += "[Peer longevity and provider reconciliation](../international.md).\n\n"
        if key == "agriculture":
            text += "[Exact farm growth accounting](../farm_growth_accounting.csv).\n\n"
        text += "\n## Data and reproduction\n\n"
        for table in topic["tables"]:
            if not (root / "data/processed" / f"{table}.csv").exists():
                raise ValueError(f"Chapter references an unknown processed table: {table}")
            text += f"[{table}](../../data/processed/{table}.csv) · "
        text += (
            "[Definitions and sources](../../data/README.md).\n\n"
            "Rebuild from the repository root with `python -m unstuck analyze` and "
            "`python -m unstuck charts`. The complete bundle includes source responses, "
            "all selected observations, exact plotted data, methods and code. "
            "Unmeasured outcomes remain gaps, not evidence of no progress.\n"
        )
        path = directory / f"{key}.md"
        path.write_text(text)
        files.append(path)
        chapters.append(
            {"id": key, "title": topic["title"], "path": path.relative_to(root).as_posix()}
        )
    direct = {
        "11": (
            "production_accounting",
            "Farm production and input efficiency, not consumer welfare",
            "Food affordability, nutrition and environmental outcomes",
        ),
        "21": (
            "cross_sector_context",
            "Energy-system outcomes are not mining-specific",
            "Extraction quality, worker/environmental harms and delivery costs",
        ),
        "22": (
            "selected_subsector",
            "Electricity prices, outage duration and energy-CO2 context",
            "All utility services, net firm-system costs and household burdens",
        ),
        "23": (
            "selected_subsector",
            "One-unit construction completion duration",
            "Fixed-quality costs, permitting, infrastructure and housing access",
        ),
        "31-33": (
            "production_accounting",
            "All manufacturing industries; hardware price context",
            "Representative automation adoption and consumer/environmental effects",
        ),
        "48-49": (
            "selected_subsector",
            "Airline-fare CPI relative to overall prices",
            "All freight, route access, journey time and safety",
        ),
        "51": (
            "cross_sector_context",
            "Hardware price context and cross-occupation writing experiment",
            "Industry-representative adoption, service quality and realised spillovers",
        ),
        "53": (
            "cross_sector_context",
            "Building duration is not imputed property-service quality",
            "Land/finance-adjusted housing access and direct property-service quality",
        ),
        "54": (
            "cross_sector_context",
            "Writing experiment is not a representative professional-sector sample",
            "Direct quality, access, cost and representative workflow use",
        ),
        "61": (
            "cross_sector_context",
            "NAEP includes public and private students, beyond this producer industry",
            "All ages and education quality, affordability and adoption",
        ),
        "62": (
            "national_context",
            "Mortality/longevity and selected clinical trials, not healthcare attribution",
            "Treatment uptake, equitable access, costs and overall service quality",
        ),
        "GOV": (
            "cross_sector_context",
            "Selected national learning outcomes, not all government services",
            "Direct public-service quality and technology attribution",
        ),
    }
    mapping = read_table(root / "research/sector_domain_map.csv")
    coverage = []
    matrix = "# Outcome coverage across all 20 sectors\n\n"
    matrix += (
        "Every sector has production-account coverage; direct outcome evidence is "
        "uneven and must not be inferred from TFP alone. Themes overlap, so their "
        "indicators are not added as disjoint GDP contributions.\n\n"
        "| Sector | Evidence scope | Outcome evidence/context | Important gap |\n"
        "| --- | --- | --- | --- |\n"
    )
    for row in mapping:
        code = row["sector_code"]
        topic = chapter_key(row["primary_domain"])
        scope, evidence, gap = direct.get(
            code,
            (
                "accounting_only",
                "Industry production account; no direct service-quality measure",
                "Representative capability, adoption, quality, access and consumer outcomes",
            ),
        )
        coverage.append(
            {
                "sector_code": code,
                "sector": SECTORS[code],
                "primary_domain": row["primary_domain"],
                "other_domains": row["other_domains"],
                "chapter": f"reports/chapters/{topic}.md",
                "evidence_scope": scope,
                "outcome_evidence_or_context": evidence,
                "important_gap": gap,
                "classification_qualification": row["qualification"],
            }
        )
        matrix += (
            f"| [{SECTORS[code]}](../sectors/README.md#sector-{code}) | {scope} | "
            f"[{evidence}](chapters/{topic}.md) | {gap} |\n"
        )
    coverage_path = root / "reports/sector_outcome_coverage.csv"
    write_csv(coverage_path, coverage)
    coverage_md = root / "reports/sector_outcome_coverage.md"
    coverage_md.write_text(matrix)
    index = directory / "README.md"
    index.write_text(
        "# Thematic evidence\n\n"
        + "\n".join(f"- [{row['title']}]({row['id']}.md)" for row in chapters)
        + "\n\n[Synthesis](../overview.md) · [All-sector coverage](../sector_outcome_coverage.md)\n"
    )
    files.extend([mfg_path, coverage_path, coverage_md, index])
    return chapters, [
        {"path": path.relative_to(root).as_posix(), "sha256": sha256(path)} for path in files
    ]
