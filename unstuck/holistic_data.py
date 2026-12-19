"""Household, physical-production and international evidence with explicit scopes."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from openpyxl import load_workbook

from .data import number, parse_eia, unique
from .extra_data import clean
from .postwar_data import fred_annual

PEERS = {"USA", "GBR", "DEU", "FRA", "JPN", "KOR"}
# Predefined membership, used as a sensitivity that removes analyst choice of peers.
G7 = {"USA", "GBR", "DEU", "FRA", "JPN", "CAN", "ITA"}
PEER_NAMES = {
    "USA": "United States",
    "GBR": "United Kingdom",
    "DEU": "Germany",
    "FRA": "France",
    "JPN": "Japan",
    "KOR": "South Korea",
}


def fred_units(path: Path) -> str:
    match = re.search(r"<th[^>]*>Units</th>\s*<td[^>]*>(.*?)</td>", path.read_text(), re.S)
    if not match:
        raise ValueError(f"{path.name}: source units are unavailable")
    return clean(match[1])


def household_tables(raw: Path, prices: list[dict]) -> dict:
    real_path = raw / "fred_median_household_income.html"
    units = fred_units(real_path)
    match = re.fullmatch(r"(\d{4}) C-CPI-U Dollars", units)
    if not match or "R-CPI-U-RS (pre-2000)" not in real_path.read_text():
        raise ValueError("Census real-income price adjustment changed")
    base = int(match[1])
    real = {row["year"]: row["value"] for row in fred_annual(real_path, "MEHOINUSA672N", units)}
    nominal_path = raw / "fred_nominal_household_income.html"
    if fred_units(nominal_path) != "Current Dollars":
        raise ValueError("Nominal median-income currency units changed")
    nominal = {
        row["year"]: row["value"]
        for row in fred_annual(nominal_path, "MEHOINUSA646N", "Current Dollars")
    }
    if base not in real or base not in nominal or abs(real[base] - nominal[base]) > 0.51:
        raise ValueError("Real and nominal income do not reconcile in the price-base year")
    income = [
        {
            "year": year,
            "real_median_household_income_usd": real.get(year),
            "nominal_median_household_income_usd": nominal.get(year),
            "dollar_base_year": base,
            "price_adjustment": "C-CPI-U from 2000; R-CPI-U-RS before 2000; publisher-adjusted",
            "population": "Household pretax money income; not equivalised disposable income",
            "comparability": "Questionnaire break 2013; updated processing from income year 2017",
            "real_source_id": "fred_median_household_income",
            "nominal_source_id": "fred_nominal_household_income",
        }
        for year in sorted(real.keys() | nominal.keys())
    ]
    if fred_units(raw / "fred_household_gini.html") != "Ratio":
        raise ValueError("Household Gini units changed")
    inequality = []
    for row in fred_annual(raw / "fred_household_gini.html", "GINIALLRH", "Ratio"):
        if row["value"] is not None and not 0 <= row["value"] <= 1:
            raise ValueError("Household Gini outside its coefficient scale")
        inequality.append(
            {
                "year": row["year"],
                "money_income_gini": row["value"],
                "unit": "coefficient, 0-1",
                "source_id": "fred_household_gini",
            }
        )
    affordability = []
    for row in prices:
        if row["series_id"] != "ESRCUUS" or row["year"] not in nominal:
            continue
        year, cents = row["year"], row["nominal_cents_per_kwh"]
        money = nominal[year]
        if money is not None and money <= 0:
            raise ValueError("Non-positive nominal household income")
        cost = cents * 100 if cents is not None else None
        affordability.append(
            {
                "year": year,
                "benchmark_annual_kwh": 10000,
                "benchmark_cost_nominal_usd": cost,
                "nominal_median_household_income_usd": money,
                "fixed_usage_cost_share_of_median_income_pct": 100 * cost / money
                if cost is not None and money is not None
                else None,
                "interpretation": "Fixed-use illustration; not observed bills or energy burden",
                "source_id": "eia_prices;fred_nominal_household_income",
            }
        )
    return {
        "household_income_annual": (
            income,
            f"Census household money income; real {base} USD and nominal",
        ),
        "household_inequality_annual": (
            inequality,
            "Census household money-income Gini, coefficient 0-1",
        ),
        "electricity_affordability_benchmark": (
            affordability,
            "Cost of 10,000 kWh / median pretax household income; nominal same-year ratio",
        ),
    }


def farm_productivity(path: Path) -> tuple[list[dict], dict]:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        cells = list(book["productivity"].iter_rows(values_only=True))
    finally:
        book.close()
    headers = list(cells[1])
    aliases = {
        "Total agricultural output": "output_index",
        "Total agricultural inputs": "input_index",
        "Total factor productivity (TFP)": "tfp_index",
        "Labor inputs: total": "labor_index",
    }
    if not set(aliases) <= set(headers) or "Index (2015 = 1)" not in " ".join(
        str(value) for row in cells for value in row if value is not None
    ):
        raise ValueError("USDA farm account concept or base changed")
    names = [
        aliases.get(label, re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_"))
        for label in headers[1:]
    ]
    if len(set(names)) != len(names):
        raise ValueError("USDA column normalization created a duplicate measure")
    output, residuals = [], []
    for source_row, row in enumerate(cells, start=1):
        if not isinstance(row[0], (float, int)) or not 1900 <= row[0] <= 2100:
            continue
        record = {
            "year": int(row[0]),
            **{
                key: None if value is None else number(value)
                for key, value in zip(names, row[1:], strict=True)
            },
        }
        for key in aliases.values():
            if record[key] is not None and record[key] <= 0:
                raise ValueError(f"USDA non-positive primary index: {key}")
        y, x, tfp = (record[key] for key in ["output_index", "input_index", "tfp_index"])
        if all(value is not None for value in (y, x, tfp)):
            half = 0.000005
            if not (y - half) / (x + half) - half <= tfp <= (y + half) / (x - half) + half:
                raise ValueError("USDA output/input/TFP source identity fails rounding bounds")
            residuals.append(abs(y / x - tfp))
        record.update(
            index_base_year=2015,
            index_base_value=1,
            source_sheet_row=source_row,
            source_id="usda_national_productivity",
        )
        output.append(record)
    unique(output, ("year",))
    if not set(range(1948, 2024)) <= {row["year"] for row in output}:
        raise ValueError("USDA lost required published national history")
    base = next(row for row in output if row["year"] == 2015)
    if any(base[key] != 1 for key in names):
        raise ValueError("USDA base-year indexes no longer equal one")
    return output, {
        "check": "USDA aggregate output/input equals TFP within five-decimal rounding",
        "checked_equations": len(residuals),
        "max_absolute_residual": max(residuals),
    }


def reliability(path: Path) -> list[dict]:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        cells = list(book["epa_11_01"].iter_rows(values_only=True))
    finally:
        book.close()
    if cells[1][1] != "IEEE" or cells[1][10] != "Any Method" or cells[3][0] != "Year":
        raise ValueError("Reliability method/column structure changed")
    methods = [
        "ieee_all_events",
        "ieee_without_major_days",
        "ieee_loss_of_supply_removed",
        "any_method_all_events",
        "any_method_without_major_events",
    ]
    names = [
        f"{method}_{metric}"
        for method in methods
        for metric in ["saidi_minutes", "saifi_interruptions", "caidi_minutes"]
    ]
    rows = []
    for row in cells[4:]:
        if not isinstance(row[0], (float, int)) or not 1900 <= row[0] <= 2100:
            continue
        result = {
            "year": int(row[0]),
            **{
                key: None if value is None else number(value)
                for key, value in zip(names, row[1:], strict=True)
            },
        }
        if any(result[key] is not None and result[key] < 0 for key in names):
            raise ValueError("Negative reliability duration/frequency")
        result.update(
            source_id="eia_reliability_history",
            population="Reporting distribution utilities; not a fixed customer/utility panel",
        )
        rows.append(result)
    unique(rows, ("year",))
    return rows


def peer_series(raw: Path, identifier: str, codes: set[str] = PEERS) -> list[dict]:
    metadata = json.loads((raw / f"{identifier}.metadata.json").read_text())
    if identifier == "owid_peer_gdp":
        spec = metadata["columns"]["GDP per capita, PPP (constant 2021 international $)"]
        if spec["unit"] != "international-$ in 2021 prices":
            raise ValueError("GDP peer price/PPP basis changed")
        column, start, end = "GDP per capita", 1990, 2025
        kind = "Published national-accounts estimates, subject to revision"
    else:
        spec = metadata["columns"]["Period life expectancy at birth"]
        process = spec["descriptionProcessing"]
        if (
            "From 1950 onwards, we use the United Nations World Population Prospects (2024)"
            not in clean(process)
        ):
            raise ValueError("Peer life expectancy no longer has the selected common UN vintage")
        column, start, end = "Life expectancy", 1950, 2023
        kind = "UN WPP 2024 historical period estimates; no projections"
    output = []
    with (raw / f"{identifier}.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            year = int(row["Year"])
            if row["Code"] not in codes or not start <= year <= end:
                continue
            value = number(row[column])
            if value is not None and value <= 0:
                raise ValueError("Non-positive peer GDP/life-expectancy level")
            output.append(
                {
                    "country_code": row["Code"],
                    "country": row["Entity"],
                    "year": year,
                    "value": value,
                    "unit": spec["unit"],
                    "estimate_kind": kind,
                    "source_id": identifier
                    + ("_filtered" if identifier == "owid_peer_life" else ""),
                    "metadata_source_id": identifier + "_metadata",
                }
            )
    unique(output, ("country_code", "year"))
    if {row["country_code"] for row in output} != codes:
        raise ValueError("Incomplete selected peer-country coverage")
    for code in codes:
        observed = {
            row["year"]
            for row in output
            if row["country_code"] == code and row["value"] is not None
        }
        if not set(range(start, end + 1)) <= observed:
            raise ValueError(f"{code}: lost required published peer-country history")
    return sorted(output, key=lambda row: (row["country_code"], row["year"]))


def national_peer_life(raw: Path) -> list[dict]:
    output = []
    for code in sorted(PEERS):
        path = raw / f"fred_peer_life_{code}.html"
        unit = fred_units(path)
        if unit != "Number of Years":
            raise ValueError(f"{code}: WDI life-expectancy units changed")
        for row in fred_annual(path, "SPDYNLE00IN" + code, unit):
            output.append(
                {
                    "country_code": code,
                    "country": PEER_NAMES[code],
                    "year": row["year"],
                    "value": row["value"],
                    "unit": "years",
                    "source_unit": unit,
                    "estimate_kind": "WDI country estimates; methods and vintages vary",
                    "source_id": "fred_peer_life_" + code,
                }
            )
    unique(output, ("country_code", "year"))
    for code in PEERS:
        if not set(range(2011, 2025)) <= {
            row["year"]
            for row in output
            if row["country_code"] == code and row["value"] is not None
        }:
            raise ValueError(f"{code}: lost required WDI life-expectancy history")
    return output


def learning_outcomes(raw: Path) -> tuple[list[dict], list[dict]]:
    means, comparisons = [], []
    for subject in ["MAT", "RED"]:
        mean_id, compare_id = "naep_grade4_service_" + subject, "naep_grade4_comparison_" + subject
        values = json.loads((raw / f"{mean_id}.json").read_text())
        gaps = json.loads((raw / f"{compare_id}.json").read_text())
        unique(values["result"], ("year",))
        unique(gaps["result"], ("focalYear", "targetYear"))
        if values["serviceVersion"] != gaps["serviceVersion"]:
            raise ValueError("NAEP means and paired tests are from different service versions")
        lookup = {int(row["year"]): row for row in values["result"]}
        for year, row in sorted(lookup.items()):
            means.append(
                {
                    "year": year,
                    "subject": subject,
                    "grade": 4,
                    "jurisdiction": "NT",
                    "mean_scale_score": number(row["value"])
                    if row["isStatDisplayable"] == 1
                    else None,
                    "source_error_flag": row["errorFlag"],
                    "sample": row["sample"],
                    "source_api_version": values["serviceVersion"],
                    "source_id": mean_id,
                }
            )
        for row in gaps["result"]:
            focal, target = int(row["focalYear"]), int(row["targetYear"])
            if (
                abs(float(row["gap"]) - (float(row["focalValue"]) - float(row["targetValue"])))
                > 1e-7
            ):
                raise ValueError(
                    "NAEP paired gap has a different sign or magnitude than focal-target"
                )
            if (
                abs(float(row["focalValue"]) - float(lookup[focal]["value"])) > 1e-7
                or abs(float(row["targetValue"]) - float(lookup[target]["value"])) > 1e-7
            ):
                raise ValueError("NAEP paired comparison and mean estimates do not reconcile")
            comparisons.append(
                {
                    "subject": subject,
                    "grade": 4,
                    "focal_year": focal,
                    "target_year": target,
                    "focal_mean": row["focalValue"],
                    "target_mean": row["targetValue"],
                    "difference_points": number(row["gap"]),
                    "provider_significance": row["sig"],
                    "significance_displayable": row["isSigDisplayable"],
                    "source_id": compare_id,
                }
            )
    unique(means, ("subject", "year"))
    unique(comparisons, ("subject", "focal_year", "target_year"))
    return means, comparisons


def holistic_tables(raw: Path, prices: list[dict], macro: list[dict]) -> dict:
    farms, check = farm_productivity(raw / "usda_national_productivity.xlsx")
    learning, learning_comparisons = learning_outcomes(raw)
    carbon = parse_eia(
        raw / "eia_energy_co2.csv",
        field="emissions_million_metric_tons",
        expected_unit="Million Metric Tons of Carbon Dioxide",
        source_id="eia_energy_co2",
    )
    population = {row["year"]: row["population_thousands"] for row in macro}
    carbon_person = []
    for row in carbon:
        if row["series_id"] != "TETCEUS":
            continue
        people, emissions = population.get(row["year"]), row["emissions_million_metric_tons"]
        if people is not None and people <= 0:
            raise ValueError("Invalid emissions population denominator")
        carbon_person.append(
            {
                "year": row["year"],
                "energy_co2_million_metric_tons": emissions,
                "population_thousands": people,
                "energy_co2_metric_tons_per_person": emissions * 1000 / people
                if emissions is not None and people is not None
                else None,
                "source_id": "eia_energy_co2;fred_bea_population",
            }
        )
    return {
        **household_tables(raw, prices),
        "agricultural_productivity_annual": (farms, "USDA farm quantity/TFP indexes, 2015=1"),
        "electricity_reliability_annual": (
            reliability(raw / "eia_reliability.xlsx"),
            "EIA SAIDI/CAIDI minutes and SAIFI interruptions; methods kept separate",
        ),
        "peer_real_gdp_annual": (
            peer_series(raw, "owid_peer_gdp"),
            "Selected peers, constant-2021-PPP output/person; not median income",
        ),
        "g7_real_gdp_annual": (
            peer_series(raw, "owid_peer_gdp", G7),
            "Predefined G7 sensitivity, constant-2021-PPP output/person; same provider file",
        ),
        "peer_life_expectancy_un_annual": (
            peer_series(raw, "owid_peer_life"),
            "Provider sensitivity: selected peers, UN WPP 2024 history from 1950 through 2023",
        ),
        "peer_life_expectancy_annual": (
            national_peer_life(raw),
            "Selected WDI country estimates via FRED; no splice to the U.S. NCHS series",
        ),
        "learning_outcomes_assessments": (
            learning,
            "NAEP grade 4 national all students; subject scale points, assessment years only",
        ),
        "learning_official_comparisons": (
            learning_comparisons,
            "NCES paired-year differences and significance; focal minus target, not our p-values",
        ),
        "holistic_data_checks": ([check], "Internal source accounting and rounding QA"),
        "energy_co2_annual": (carbon, "EIA territorial energy-related CO2, million metric tons"),
        "energy_co2_per_person_annual": (
            carbon_person,
            "EIA energy CO2 million tonnes x 1000 / BEA population thousands = tonnes/person",
        ),
    }
