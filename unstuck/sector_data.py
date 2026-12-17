"""Comparable industry data and additive sector accounting, not averaged TFP indexes."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

from .data import number, unique
from .extra_data import clean

SECTORS = {
    "11": "Agriculture, forestry, fishing and hunting",
    "21": "Mining",
    "22": "Utilities",
    "23": "Construction",
    "31-33": "Manufacturing",
    "42": "Wholesale trade",
    "44-45": "Retail trade",
    "48-49": "Transportation and warehousing",
    "51": "Information",
    "52": "Finance and insurance",
    "53": "Real estate, rental and leasing",
    "54": "Professional, scientific and technical services",
    "55": "Company management",
    "56": "Administrative and waste services",
    "61": "Educational services",
    "62": "Health care and social assistance",
    "71": "Arts, entertainment and recreation",
    "72": "Accommodation and food services",
    "81": "Other services",
    "GOV": "Government",
}
INDUSTRY_ALIASES = {
    "Publishing industries, except internet (includes software)": (
        "Publishing industries (includes software)"
    ),
    "Data processing, internet publishing, and other information services": (
        "Information and data processing services"
    ),
    "Federal": "Federal government",
    "State and local": "State and local government",
}
HISTORICAL_GROUPS = {
    "Agriculture, Forestry, Fishing, Hunting, Mining": "Resources",
    "Transportation, Warehousing, Utilities": "Transport and utilities",
    "Construction": "Construction",
    "Manufacturing": "Manufacturing",
    "Trade": "Trade",
    "Information": "Information",
    "Finance, Insurance, Real Esate, Rental and Leasing": "Finance, insurance and property",
    "Other Services": "Other services",
    "Government": "Government",
}
TOP_COMPONENTS = {"Value Added", "Capital", "Labor", "Integrated TFP Growth"}
MEASUREMENT_CAUTION_SECTORS = {"52", "53", "61", "62", "GOV"}


def sector_for_code(code: str) -> str:
    if code in {"GF", "GSL"}:
        return "GOV"
    prefix = code[:2]
    if prefix in {"31", "32", "33"}:
        return "31-33"
    if prefix in {"44", "45"}:
        return "44-45"
    if prefix in {"48", "49"}:
        return "48-49"
    if prefix not in SECTORS:
        raise ValueError(f"Unmapped production-account industry code: {code}")
    return prefix


def source_number(value) -> float | None:
    if value is None or str(value).strip() in {"N.A.", "N.A", "(NA)", "N/A"}:
        return None
    return number(value)


def year_header(rows: list[tuple], *, component: bool = False) -> tuple[int, list[tuple[int, int]]]:
    for index, row in enumerate(rows):
        if row[0] == "Industry Description" and (not component or row[1] == "component"):
            columns = [
                (i, int(str(value)))
                for i, value in enumerate(row)
                if re.fullmatch(r"\d{4}", str(value))
            ]
            expected = list(range(1998 if component else 1997, 2025))
            if [year for _, year in columns] != expected:
                raise ValueError("Unexpected integrated-account year coverage")
            return index, columns
    raise ValueError("Integrated-account industry/year header not found")


def industry_map(book) -> list[dict]:
    rows = list(book["NAICS codes"].iter_rows(values_only=True))
    header = next(
        i
        for i, row in enumerate(rows)
        if row[0] == "Descriptions" and row[1] == "Production Account Codes"
    )
    result = []
    for row in rows[header + 1 :]:
        if row[1] is None:
            continue
        code = str(row[1]).strip()
        if isinstance(row[1], float) and row[1].is_integer():
            code = str(int(row[1]))
        group = sector_for_code(code)
        result.append(
            {
                "industry_code": code,
                "industry": clean(row[0]),
                "source_naics_codes": str(row[2]).strip(),
                "sector_code": group,
                "sector": SECTORS[group],
                "measurement_caution": group in MEASUREMENT_CAUTION_SECTORS,
            }
        )
    unique(result, ("industry_code",))
    unique(result, ("industry",))
    return result


def measure_sheet(book, name: str, mapping: list[dict], *, indexed: bool = True) -> dict:
    rows = list(book[name].iter_rows(values_only=True))
    title = str(rows[0][0])
    expected_unit = "2017=100" if indexed else "Millions of dollars"
    if expected_unit not in title:
        raise ValueError(f"{name}: output units or index base changed")
    header, columns = year_header(rows)
    by_name = {row["industry"]: row for row in mapping}
    result = {}
    for row in rows[header + 1 :]:
        label = clean(str(row[0])) if row[0] is not None else ""
        canonical = INDUSTRY_ALIASES.get(label, label)
        if canonical not in by_name:
            if any(isinstance(row[column], (float, int)) for column, _ in columns):
                raise ValueError(f"{name}: unexpected numeric industry row {label}")
            continue
        code = by_name[canonical]["industry_code"]
        if code in result:
            raise ValueError(f"{name}: duplicate industry {code}")
        result[code] = {year: source_number(row[column]) for column, year in columns}
        if indexed:
            if any(value is not None and value <= 0 for value in result[code].values()):
                raise ValueError(f"{name}: non-positive index for {code}")
            base = result[code][2017]
            if base is not None and abs(base - 100) > 0.00051:
                raise ValueError(f"{name}: non-100 base-year index for {code}")
    if set(result) != {row["industry_code"] for row in mapping}:
        raise ValueError(f"{name}: lost required industry rows")
    return result


def check_labor_productivity(
    gross: float, hours: float, productivity: float
) -> tuple[float, float]:
    low = (gross - 0.0005) / (hours + 0.0005) * 100 - 0.0005
    high = (gross + 0.0005) / (hours - 0.0005) * 100 + 0.0005
    if not low - 1e-8 <= productivity <= high + 1e-8:
        raise ValueError(
            "Integrated labor productivity is not gross output per hour within source precision"
        )
    return abs(productivity - gross / hours * 100), max(high - productivity, productivity - low)


def parse_current_account(book, mapping: list[dict]) -> tuple[list[dict], dict]:
    definitions = {
        "tfp_index": "Integrated TFP Index",
        "gross_output_per_hour_index": "Integrated Labor Productivity",
        "gross_output_quantity_index": "Gross Output_Quantity",
        "value_added_quantity_index": "VA_Quantity",
        "hours_index": "Labor Hours_Quantity",
        "quality_adjusted_labor_input_index": "Labor Input_Quantity",
        "nominal_value_added_millions": "Value Added",
    }
    metrics = {
        key: measure_sheet(book, name, mapping, indexed=key != "nominal_value_added_millions")
        for key, name in definitions.items()
    }
    denominators = {}
    for year in range(1997, 2025):
        values = [
            metrics["nominal_value_added_millions"][row["industry_code"]][year] for row in mapping
        ]
        denominators[year] = sum(values) if all(value is not None for value in values) else None
        if denominators[year] is not None and denominators[year] <= 0:
            raise ValueError("Non-positive account-wide nominal value added")
    result, checks = [], []
    for industry in mapping:
        code = industry["industry_code"]
        for year in range(1997, 2025):
            row = {
                **industry,
                "year": year,
                **{key: values[code][year] for key, values in metrics.items()},
            }
            denominator = denominators[year]
            row["share_of_account_nominal_value_added_pct"] = (
                100 * row["nominal_value_added_millions"] / denominator
                if denominator is not None
                else None
            )
            triple = [
                row[key]
                for key in (
                    "gross_output_quantity_index",
                    "hours_index",
                    "gross_output_per_hour_index",
                )
            ]
            if all(value is not None for value in triple):
                checks.append(check_labor_productivity(*triple))
            row["source_id"] = "bea_klems_2024"
            result.append(row)
    return result, {
        "check": "Integrated labor productivity equals gross output divided by hours",
        "checked_equations": len(checks),
        "max_absolute_residual": max(value[0] for value in checks),
        "tolerance": "Propagated 0.0005 index-point rounding intervals",
        "units": "index points",
    }


def parse_contributions(book, mapping: list[dict]) -> tuple[list[dict], list[dict]]:
    rows = list(book["Contributions to VA growth"].iter_rows(values_only=True))
    header, columns = year_header(rows, component=True)
    by_name = {row["industry"]: row for row in mapping}
    by_name["All industries"] = {"industry_code": "ALL", "industry": "All industries"}
    result = []
    for row in rows[header + 1 :]:
        if row[0] is None or row[1] is None:
            continue
        label = clean(str(row[0]))
        canonical = INDUSTRY_ALIASES.get(label, label)
        if canonical not in by_name:
            if any(isinstance(row[column], (float, int)) for column, _ in columns):
                raise ValueError(f"Unexpected contribution industry {label}")
            continue
        industry = by_name[canonical]
        component = clean(str(row[1]))
        capital_details = {
            "IT Capital",
            "R&D Capital",
            "Software Capital",
            "Entertainment Originals Capital",
            "Other Capital",
        }
        labor_details = {"College Labor", "Non-College Labor"}
        parent = (
            "Capital"
            if component in capital_details
            else "Labor"
            if component in labor_details
            else "Value Added"
            if component in {"Capital", "Labor", "Integrated TFP Growth"}
            else ""
        )
        level = 2 if parent in {"Capital", "Labor"} else 1 if parent else 0
        for column, year in columns:
            result.append(
                {
                    "industry_code": industry["industry_code"],
                    "industry": industry["industry"],
                    "year": year,
                    "component": component,
                    "component_parent": parent,
                    "component_level": level,
                    "value": source_number(row[column]),
                    "unit": "percent"
                    if industry["industry_code"] == "ALL" and component == "Value Added"
                    else "percentage points of aggregate real value-added growth",
                    "source_id": "bea_klems_contributions_2024",
                }
            )
    unique(result, ("industry_code", "year", "component"))
    lookup = {(row["industry_code"], row["year"], row["component"]): row["value"] for row in result}
    codes = [row["industry_code"] for row in mapping]
    aggregate_residuals, source_residuals = [], []
    for year in range(1998, 2025):
        for component in TOP_COMPONENTS:
            values = [lookup[(code, year, component)] for code in codes]
            total = lookup[("ALL", year, component)]
            if total is not None and all(value is not None for value in values):
                residual = abs(sum(values) - total)
                if residual > (len(codes) + 1) * 0.0005 + 1e-8:
                    raise ValueError(
                        "Industry contributions do not reconcile to the published aggregate"
                    )
                aggregate_residuals.append(residual)
        for code in ["ALL", *codes]:
            values = [
                lookup[(code, year, key)] for key in ("Capital", "Labor", "Integrated TFP Growth")
            ]
            total = lookup[(code, year, "Value Added")]
            if total is not None and all(value is not None for value in values):
                residual = abs(sum(values) - total)
                if residual > 0.00200001:
                    raise ValueError(
                        "Capital, labor and integrated TFP do not reconcile to value-added growth"
                    )
                source_residuals.append(residual)
    return result, [
        {
            "check": "Industry contributions sum to aggregate",
            "checked_equations": len(aggregate_residuals),
            "max_absolute_residual": max(aggregate_residuals),
            "tolerance": "0.0005 x number of rounded terms",
            "units": "percentage points",
        },
        {
            "check": "Capital plus labor plus integrated TFP equals value-added contribution",
            "checked_equations": len(source_residuals),
            "max_absolute_residual": max(source_residuals),
            "tolerance": "0.00200001",
            "units": "percentage points",
        },
    ]


def aggregate_sectors(industries: list[dict], contributions: list[dict]) -> list[dict]:
    unique(industries, ("industry_code", "year"))
    unique(contributions, ("industry_code", "year", "component"))
    contribution_lookup = {
        (row["industry_code"], row["year"], row["component"]): row["value"] for row in contributions
    }
    groups = defaultdict(list)
    for row in industries:
        groups[(row["sector_code"], row["year"])].append(row)
    result = []
    for (sector_code, year), members in sorted(groups.items()):
        values = [row["nominal_value_added_millions"] for row in members]
        shares = [row["share_of_account_nominal_value_added_pct"] for row in members]
        row = {
            "sector_code": sector_code,
            "sector": SECTORS[sector_code],
            "year": year,
            "industry_count": len(members),
            "nominal_value_added_millions": sum(values)
            if all(v is not None for v in values)
            else None,
            "share_of_account_nominal_value_added_pct": sum(shares)
            if all(v is not None for v in shares)
            else None,
        }
        for component in sorted(TOP_COMPONENTS):
            values = [
                contribution_lookup.get((item["industry_code"], year, component))
                for item in members
            ]
            row[f"{component.lower().replace(' ', '_')}_contribution_pp"] = (
                sum(values) if all(value is not None for value in values) else None
            )
        row["source_id"] = "bea_klems_2024;bea_klems_contributions_2024"
        result.append(row)
    return result


def historical_contributions(book, inputs) -> tuple[list[dict], list[dict]]:
    notes = clean(
        " ".join(
            str(value)
            for row in inputs["notes"].iter_rows(values_only=True)
            for value in row
            if value is not None
        )
    )
    if "experimental" not in notes.lower() or "quality is significantly less" not in notes.lower():
        raise ValueError("Historical research-vintage quality declaration changed")
    rows = list(book["Table11.7"].iter_rows(values_only=True))
    header = next(row for row in rows if "1947-2016" in row)
    periods = [
        (i, str(value))
        for i, value in enumerate(header)
        if re.fullmatch(r"\d{4}-\d{4}", str(value))
    ]
    if len(periods) != 7:
        raise ValueError("Unexpected historical research periods")
    component = None
    result = []
    for source_row, row in enumerate(rows, start=1):
        label = clean(str(row[0])) if row[0] is not None else ""
        if label in {"Capital Input", "Labor Input", "MFP"}:
            component = label
            continue
        if label == "Aggregate Value Added Growth":
            current_component, code, display = "Value Added", "ALL", "All sectors"
        elif component and (label in HISTORICAL_GROUPS or label == "Aggregate"):
            current_component = component
            code = "ALL" if label == "Aggregate" else label
            display = "All sectors" if code == "ALL" else HISTORICAL_GROUPS[label]
        else:
            continue
        for column, period in periods:
            start, end = map(int, period.split("-"))
            result.append(
                {
                    "source_sector_label": label,
                    "sector": display,
                    "sector_key": code,
                    "component": current_component,
                    "period_start": start,
                    "period_end": end,
                    "published_average_annual_value": source_number(row[column]),
                    "unit": "percent"
                    if current_component == "Value Added"
                    else "percentage points per year",
                    "source_sheet_row": source_row,
                    "vintage": "2020 experimental research",
                    "source_id": "bea_klems_history",
                    "quality": "Lower confidence than current integrated account",
                }
            )
    unique(result, ("sector_key", "component", "period_start", "period_end"))
    lookup = {
        (row["sector_key"], row["component"], row["period_start"], row["period_end"]): row[
            "published_average_annual_value"
        ]
        for row in result
    }
    residuals, accounting = [], []
    for _, period in periods:
        start, end = map(int, period.split("-"))
        for key in ("Capital Input", "Labor Input", "MFP"):
            value = sum(lookup[(group, key, start, end)] for group in HISTORICAL_GROUPS)
            residuals.append(abs(value - lookup[("ALL", key, start, end)]))
        accounting.append(
            abs(
                sum(
                    lookup[("ALL", key, start, end)]
                    for key in ("Capital Input", "Labor Input", "MFP")
                )
                - lookup[("ALL", "Value Added", start, end)]
            )
        )
    if max([*residuals, *accounting]) > 0.00060001:
        raise ValueError("Historical research-sector accounting does not reconcile")
    return result, [
        {
            "check": "Historical sectors reconcile to research-vintage totals",
            "checked_equations": len(residuals),
            "max_absolute_residual": max(residuals),
            "tolerance": "0.00060001",
            "units": "percentage points",
        },
        {
            "check": "Historical growth-accounting source equation",
            "checked_equations": len(accounting),
            "max_absolute_residual": max(accounting),
            "tolerance": "0.00060001",
            "units": "percentage points",
        },
    ]


def sector_tables(raw: Path) -> dict:
    book = load_workbook(raw / "bea_klems_1997_2024.xlsx", read_only=True, data_only=True)
    contributions = load_workbook(
        raw / "bea_klems_contributions_1998_2024.xlsx", read_only=True, data_only=True
    )
    history = load_workbook(
        raw / "bea_klems_historical_research_tables.xlsx", read_only=True, data_only=True
    )
    inputs = load_workbook(
        raw / "bea_klems_historical_research_inputs.xlsx", read_only=True, data_only=True
    )
    try:
        mapping = industry_map(book)
        if len(mapping) != 63 or {row["sector_code"] for row in mapping} != set(SECTORS):
            raise ValueError("Current account lost required industry or major-sector coverage")
        industry_rows, ratio_check = parse_current_account(book, mapping)
        contribution_rows, contribution_checks = parse_contributions(contributions, mapping)
        historical_rows, historical_checks = historical_contributions(history, inputs)
        sectors = aggregate_sectors(industry_rows, contribution_rows)
    finally:
        for handle in (book, contributions, history, inputs):
            handle.close()
    return {
        "industry_productivity_annual": (
            industry_rows,
            "Integrated account; indexes 2017=100; LP is gross output/hour, not value added/hour",
        ),
        "industry_growth_contributions_annual": (
            contribution_rows,
            "Published aggregate real-VA growth contributions (pp); ALL Value Added is percent",
        ),
        "sector_growth_contributions_annual": (
            sectors,
            "20 groups: additive nominal VA and published contributions; no sector TFP index",
        ),
        "sector_industry_map": (
            mapping,
            "Production-account concordance, explicit aliases and broad-sector grouping",
        ),
        "sector_historical_contributions": (
            historical_rows,
            "Published averages, experimental 2020 vintage; not spliced to current data",
        ),
        "sector_data_checks": (
            [ratio_check, *contribution_checks, *historical_checks],
            "Accounting/unit checks, not independent validation of the economic model",
        ),
    }
