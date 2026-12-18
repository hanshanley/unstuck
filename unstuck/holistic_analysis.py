"""Cross-domain outcomes and transparent farm growth accounting."""

from __future__ import annotations

import math
from pathlib import Path

from .analysis import annualized_growth, read_table
from .data import number, write_csv
from .sources import sha256


def observed_series(processed: Path, table: str, field: str) -> dict:
    return {int(row["year"]): number(row[field]) for row in read_table(processed / f"{table}.csv")}


def endpoint(values: dict, baseline: int) -> dict:
    available = {year: value for year, value in values.items() if value is not None}
    end = max(available)
    if baseline not in available:
        raise ValueError("Outcome baseline unavailable; no nearest-year substitution")
    start, stop = values[baseline], values[end]
    return {
        "start_year": baseline,
        "end_year": end,
        "first_value": start,
        "last_value": stop,
        "change": stop - start,
        "change_pct": 100 * (stop / start - 1) if start > 0 else None,
    }


def analyze_holistic(root: Path) -> tuple[dict, list[dict]]:
    processed = root / "data/processed"
    metrics = [
        ("income", "household_income_annual", "real_median_household_income_usd", 2019),
        ("gini", "household_inequality_annual", "money_income_gini", 2019),
        (
            "electricity_budget",
            "electricity_affordability_benchmark",
            "fixed_usage_cost_share_of_median_income_pct",
            2019,
        ),
        ("outages_all", "electricity_reliability_annual", "ieee_all_events_saidi_minutes", 2015),
        (
            "outages_ordinary",
            "electricity_reliability_annual",
            "ieee_without_major_days_saidi_minutes",
            2015,
        ),
        ("co2_person", "energy_co2_per_person_annual", "energy_co2_metric_tons_per_person", 2011),
        ("co2_total", "energy_co2_per_person_annual", "energy_co2_million_metric_tons", 2011),
    ]
    summary = {
        key: endpoint(observed_series(processed, table, field), baseline)
        for key, table, field, baseline in metrics
    }
    base_rows = read_table(processed / "household_income_annual.csv")
    summary["income"]["dollar_base_year"] = int(base_rows[-1]["dollar_base_year"])
    summary["gdp_person_since_2019"] = endpoint(
        observed_series(
            processed, "real_gdp_per_capita_annual", "derived_real_gdp_per_capita_chained_2017_usd"
        ),
        2019,
    )
    farms = read_table(processed / "agricultural_productivity_annual.csv")
    farm_values = {
        key: {int(row["year"]): number(row[key]) for row in farms}
        for key in ["output_index", "input_index", "tfp_index", "labor_index"]
    }
    first, end = min(farm_values["tfp_index"]), max(farm_values["tfp_index"])
    accounting = []
    for start, stop in [(first, 1973), (1973, 2011), (2011, end), (first, end)]:
        row = {"start_year": start, "end_year": stop, "elapsed_years": stop - start}
        for key in ["output_index", "input_index", "tfp_index"]:
            a, b = farm_values[key][start], farm_values[key][stop]
            row[key + "_fold_change"] = b / a
            row[key + "_cagr_pct"] = annualized_growth(farm_values[key], start, stop)
            row[key + "_log_change"] = math.log(b / a)
        row["log_identity_rounding_residual"] = (
            row["output_index_log_change"]
            - row["input_index_log_change"]
            - row["tfp_index_log_change"]
        )
        accounting.append(row)
    summary["agriculture"] = {
        **accounting[-1],
        "recent_tfp_cagr_pct": accounting[2]["tfp_index_cagr_pct"],
        "postwar_tfp_cagr_pct": accounting[0]["tfp_index_cagr_pct"],
        "labor_input_fold_change": farm_values["labor_index"][end]
        / farm_values["labor_index"][first],
    }
    learning = read_table(processed / "learning_official_comparisons.csv")
    summary["education"] = [
        row
        for row in learning
        if int(row["focal_year"]) == 2024 and int(row["target_year"]) in {2011, 2019}
    ]
    if len(summary["education"]) != 4 or any(
        row["provider_significance"] != "LOWER" or row["significance_displayable"] != "1"
        for row in summary["education"]
    ):
        raise ValueError("Review the learning interpretation: official paired-year results changed")
    outcomes = [
        {"metric": key, "source_table": table, "field": field, **summary[key]}
        for key, table, field, _ in metrics
    ]
    files = []
    for name, rows in [
        ("holistic_outcome_comparisons", outcomes),
        ("farm_growth_accounting", accounting),
    ]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        files.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return summary, files
