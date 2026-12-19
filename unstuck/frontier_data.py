"""Parsers for medicine, space, computing, income uncertainty and peer household income.

These fill gaps named in research/critique.md. Every parser preserves the
publisher's definition breaks and fails on unexpected structure rather than
guessing; no value is interpolated across a break or a missing year.
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

from openpyxl import load_workbook

from .data import number, unique
from .extra_data import clean

FDA_PERIODS = [
    (1938, 1950, "de Haen compilation from 1940; fiscal/calendar basis unknown"),
    (1951, 1976, "FDA CDER statistical report; fiscal years"),
    (1977, 2003, "FDA; calendar years"),
    (2004, 2100, "Calendar years; includes therapeutic biologics transferred to CDER"),
]
PIP_PEERS = {"USA", "GBR", "DEU", "FRA", "JPN", "KOR", "CAN", "ITA"}


def html_table_rows(html: str) -> list[list[str]]:
    tables = re.findall(r"<table.*?</table>", html, re.S)
    if len(tables) != 1:
        raise ValueError("FDA page no longer has exactly one data table")
    return [
        [
            clean(re.sub(r"<[^>]+>", " ", cell)).replace("&nbsp;", "").strip()
            for cell in re.findall(r"<t[hd].*?</t[hd]>", row, re.S)
        ]
        for row in re.findall(r"<tr.*?</tr>", tables[0], re.S)
    ]


def fda_approvals(path: Path) -> list[dict]:
    html = path.read_text()
    text = clean(re.sub(r"<[^>]+>", " ", html)).replace("&nbsp;", " ")
    for marker in [
        "Approvals for 2004 and after include Biologic License Applications",
        "Data through 1976 are reported for the fiscal year",
    ]:
        if marker not in text:
            raise ValueError(f"FDA definition note changed: {marker}")
    rows = html_table_rows(html)
    if rows[0][:3] != ["Year", "NDAs Approved a", "New Molecular Entities"]:
        raise ValueError("FDA approvals table header changed")
    output = []
    for cells in rows[1:]:
        year = int(cells[0])
        raw = cells[2]
        match = re.fullmatch(r"(\d+)(?:\s*\(1940 only\))?(?:\s*e)?", raw)
        if raw and not match:
            raise ValueError(f"Unparsed FDA NME cell for {year}: {raw!r}")
        approvals = int(match[1]) if raw else None
        nda = re.fullmatch(r"(\d+)\s*[a-z]?", cells[1])
        period = next(label for start, end, label in FDA_PERIODS if start <= year <= end)
        output.append(
            {
                "year": year,
                "new_molecular_entities": approvals,
                "nda_approvals": int(nda[1]) if nda else None,
                "source_cell": raw,
                "comparability_period": period,
                "source_id": "fda_nda_summary",
            }
        )
    unique(output, ("year",))
    observed = [row["year"] for row in output if row["new_molecular_entities"] is not None]
    if min(observed) > 1940 or max(observed) < 2022:
        raise ValueError("FDA NME history lost required coverage")
    return output


def census_income_with_error(path: Path) -> tuple[list[dict], list[dict]]:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = list(book.active.iter_rows(values_only=True))
    finally:
        book.close()
    header = rows[4]
    if header[12] != "Estimate" or "Margin of error" not in str(header[13]):
        raise ValueError("Census Table 2 median/MOE columns moved")
    notes = " ".join(str(row[0]) for row in rows if row[0])
    for marker in [
        "90 percent confidence interval",
        "updated processing system",
        "redesigned questions for income",
    ]:
        if marker not in notes:
            raise ValueError(f"Census Table 2 footnote changed: {marker}")
    vintage = "current"
    output = []
    for row in rows[6:]:
        label = str(row[0] or "").strip()
        if not re.match(r"^\d{4}", label):
            break
        year, note = int(label[:4]), label[4:].strip()
        if output and year == output[-1]["year"]:
            vintage = {2017: "redesigned_questions_legacy_processing", 2013: "legacy_questions"}[
                year
            ]
        median, moe = number(row[12]), number(row[13])
        output.append(
            {
                "year": year,
                "source_label": label,
                "footnote": note,
                "method_vintage": vintage,
                "median_income_2025_usd": median,
                "moe90_usd": moe,
                "standard_error_usd": moe / 1.645 if moe is not None else None,
                "source_id": "census_p60_table2",
            }
        )
    unique(output, ("year", "method_vintage"))
    bridges = []
    for year, newer, older in [
        (2017, "current", "redesigned_questions_legacy_processing"),
        (2013, "redesigned_questions_legacy_processing", "legacy_questions"),
    ]:
        a = next(r for r in output if r["year"] == year and r["method_vintage"] == newer)
        b = next(r for r in output if r["year"] == year and r["method_vintage"] == older)
        bridges.append(
            {
                "overlap_year": year,
                "newer_method": newer,
                "older_method": older,
                "newer_median": a["median_income_2025_usd"],
                "older_median": b["median_income_2025_usd"],
                "method_effect_pct": 100
                * (a["median_income_2025_usd"] / b["median_income_2025_usd"] - 1),
                "source_id": "census_p60_table2",
            }
        )
    return sorted(output, key=lambda r: (r["year"], r["method_vintage"])), bridges


def launch_costs(path: Path, metadata_path: Path) -> list[dict]:
    metadata = json.loads(metadata_path.read_text())
    unit = metadata["columns"]["Launch cost per kilogram of payload"]["unit"]
    if unit != "constant 2021 US$ per kilogram":
        raise ValueError("Launch-cost price basis changed")
    output = []
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            cost = number(row["Launch cost per kilogram of payload"])
            if cost is None or cost <= 0:
                raise ValueError("Launch cost must be positive and observed")
            output.append(
                {
                    "vehicle": row["Entity"],
                    "first_successful_launch_year": int(row["Year"]),
                    "usd_2021_per_kg_leo": cost,
                    "vehicle_class": row["Launch vehicle class"],
                    "source_id": "owid_launch_cost",
                }
            )
    unique(output, ("vehicle",))
    return sorted(output, key=lambda r: (r["first_successful_launch_year"], r["vehicle"]))


def ml_hardware(path: Path) -> list[dict]:
    output = []
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            price = number(row["Release price (USD)"] or "")
            fp32 = number(row["FP32 (single precision) performance (FLOP/s)"] or "")
            date = row["Release date"].strip()
            if price is None or fp32 is None or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
                continue
            if price <= 0 or fp32 <= 0:
                raise ValueError("Hardware price/performance must be positive")
            year, month = int(date[:4]), int(date[5:7])
            output.append(
                {
                    "hardware": row["Hardware name"],
                    "manufacturer": row["Manufacturer"],
                    "type": row["Type"],
                    "release_date": date,
                    "release_year_decimal": year + (month - 0.5) / 12,
                    "release_price_usd_nominal": price,
                    "fp32_flops": fp32,
                    "fp32_flops_per_release_usd": fp32 / price,
                    "best_precision_flops_per_usd": number(row["Price-performance"] or ""),
                    "source_id": "epoch_ml_hardware",
                }
            )
    unique(output, ("hardware",))
    if len(output) < 30:
        raise ValueError("Too few priced hardware entries for a trend")
    return sorted(output, key=lambda r: r["release_date"])


def pip_median(path: Path, metadata_path: Path) -> list[dict]:
    names = list(json.loads(metadata_path.read_text())["columns"])
    with path.open(newline="") as handle:
        rows = list(csv.reader(handle))
    if len(rows[0]) - 3 != len(names):
        raise ValueError("PIP CSV columns no longer match the metadata column order")
    parsed = []
    for name in names:
        match = re.search(r"- (Income|Consumption) with spells - Spell (\d+)$", name)
        if not match or "2021 prices" not in name:
            raise ValueError(f"Unexpected PIP column: {name}")
        parsed.append((match[1].lower(), int(match[2])))
    output = []
    for row in rows[1:]:
        if row[1] not in PIP_PEERS:
            continue
        for (welfare, spell), value in zip(parsed, row[3:], strict=True):
            if value:
                output.append(
                    {
                        "country_code": row[1],
                        "country": row[0],
                        "year": int(row[2]),
                        "welfare_type": welfare,
                        "comparability_spell": spell,
                        "median_per_day_ppp2021": float(value),
                        "source_id": "owid_pip_median",
                    }
                )
    unique(output, ("country_code", "year"))
    if {row["country_code"] for row in output} != PIP_PEERS:
        raise ValueError("PIP peer coverage incomplete")
    if any(row["welfare_type"] != "income" for row in output):
        raise ValueError("A peer switched to consumption surveys; review comparability")
    return sorted(output, key=lambda r: (r["country_code"], r["year"]))


def frontier_tables(raw: Path) -> dict:
    income, bridges = census_income_with_error(raw / "census_p60_table2.xlsx")
    expected = {2017: -0.38, 2013: 3.17}
    for row in bridges:
        if not math.isclose(row["method_effect_pct"], expected[row["overlap_year"]], abs_tol=0.02):
            raise ValueError("Census method-overlap effects no longer match the published ones")
    return {
        "fda_new_molecular_entities_annual": (
            fda_approvals(raw / "fda_nda_summary.html"),
            "FDA new molecular entity approvals per year; definition periods kept separate",
        ),
        "census_median_income_moe": (
            income,
            "Census median household income, 2025 C-CPI-U dollars, with 90% MOE",
        ),
        "census_income_method_bridges": (
            bridges,
            "Published same-year overlaps quantifying the 2013 and 2017 method changes",
        ),
        "launch_cost_vehicles": (
            launch_costs(raw / "owid_launch_cost.csv", raw / "owid_launch_cost.metadata.json"),
            "CSIS launch cost per kg to LEO, constant 2021 USD, by vehicle first-launch year",
        ),
        "ml_hardware_price_performance": (
            ml_hardware(raw / "epoch_ml_hardware.csv"),
            "Epoch AI ML accelerators: peak FP32 FLOP/s per nominal release-price USD",
        ),
        "peer_median_income_pip": (
            pip_median(raw / "owid_pip_median.csv", raw / "owid_pip_median.metadata.json"),
            "World Bank PIP median income per person per day, 2021 PPP, by comparability spell",
        ),
    }
