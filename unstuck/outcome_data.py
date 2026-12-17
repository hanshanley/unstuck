"""Direct sector outcomes and prices, not proxies for an industry TFP residual."""

from __future__ import annotations

import json
import re
from pathlib import Path

from openpyxl import load_workbook

from .data import monthly_coverage, number, unique
from .postwar_data import fred_annual


def construction_time(path: Path) -> list[dict]:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        cells = list(book["United States"].iter_rows(values_only=True))
    finally:
        book.close()
    if (
        "Start to Completion" not in str(cells[0][0])
        or cells[1][0] != "Average Number of Months"
        or cells[4][1] != "Buildings with 1 unit"
        or cells[5][1] != "Total 1"
    ):
        raise ValueError("Census construction-time definition or total column changed")
    notes = " ".join(str(cell) for row in cells for cell in row if cell is not None)
    if "Includes units built for rent (not shown separately)" not in notes:
        raise ValueError("Census published-total footnote changed")
    result = []
    for row_number, row in enumerate(cells, start=1):
        if not re.fullmatch(r"\d{4}", str(row[0])):
            continue
        value = None if row[1] is None else number(row[1])
        if value is not None and value <= 0:
            raise ValueError("Non-positive one-unit construction duration")
        result.append(
            {
                "year": int(row[0]),
                "mean_months_start_to_completion": value,
                "population": "New private one-unit buildings in permit areas; U.S. total",
                "cohort": "Year of completion, not year of start",
                "includes_built_for_rent": True,
                "source_sheet": "United States",
                "source_sheet_row": row_number,
                "source_id": "census_construction_time",
            }
        )
    unique(result, ("year",))
    return sorted(result, key=lambda row: row["year"])


def airline_fares(raw: Path, sources: list[dict], cpi: list[dict]) -> list[dict]:
    observations = []
    for source in sources:
        if not source["id"].startswith("bls_airfares_"):
            continue
        payload = json.loads((raw / source["file"]).read_text())
        for series in payload["Results"]["series"]:
            if series["seriesID"] != "CUUR0000SETG01":
                raise ValueError("Unexpected airline-fare series")
            for item in series["data"]:
                observations.append(
                    {
                        "year": int(item["year"]),
                        "period": item["period"],
                        "value": number(item["value"]),
                        "series_id": series["seriesID"],
                        "source_id": source["id"],
                        "footnotes": "; ".join(
                            note["text"] for note in item["footnotes"] if note.get("text")
                        ),
                    }
                )
    unique(observations, ("series_id", "year", "period"))
    annual = {row["year"]: row for row in observations if row["period"] == "M13"}
    deflators = {row["year"]: row for row in cpi}
    if 2011 not in annual or 2011 not in deflators:
        raise ValueError("Airfare relative-price baseline unavailable")
    fare_base = annual[2011]["value"]
    cpi_base = deflators[2011]["index_1982_84_100"]
    if fare_base is None or cpi_base is None or min(fare_base, cpi_base) <= 0:
        raise ValueError("Airfare relative-price baseline must be observed and positive")
    result = []
    for year, row in sorted(annual.items()):
        denominator = deflators.get(year, {})
        price = denominator.get("index_1982_84_100")
        fare = row["value"]
        if any(value is not None and value <= 0 for value in (fare, price)):
            raise ValueError("Non-positive published fare or CPI index")
        coverage = monthly_coverage(observations, "CUUR0000SETG01", year)
        result.append(
            {
                "year": year,
                "published_airfare_cpi_1982_84_100": fare,
                "published_all_items_cpi_1982_84_100": price,
                "relative_fare_price_2011_100": (
                    100 * (fare / price) / (fare_base / cpi_base)
                    if fare is not None and price is not None
                    else None
                ),
                "fare_available_monthly_observations": coverage["available_monthly_observations"],
                "fare_unavailable_months": coverage["unavailable_months"],
                "fare_monthly_coverage_notes": coverage["monthly_coverage_notes"],
                "cpi_available_monthly_observations": denominator.get(
                    "available_monthly_observations"
                ),
                "cpi_unavailable_months": denominator.get("unavailable_months", ""),
                "cpi_monthly_coverage_notes": denominator.get("monthly_coverage_notes", ""),
                "source_annual_footnotes": row["footnotes"],
                "fare_source_id": row["source_id"],
                "cpi_source_id": denominator.get("source_id", ""),
            }
        )
    return result


def outcome_tables(raw: Path, sources: list[dict], cpi: list[dict]) -> dict:
    computer = [
        {
            "year": row["year"],
            "published_price_index_2017_100": row["value"],
            "source_id": "fred_computer_prices",
        }
        for row in fred_annual(raw / "fred_computer_prices.html", "B935RG3A086NBEA", "2017=100")
    ]
    if any(
        row["published_price_index_2017_100"] is not None
        and row["published_price_index_2017_100"] <= 0
        for row in computer
    ):
        raise ValueError("Non-positive computer investment price index")
    return {
        "construction_time_annual": (
            construction_time(raw / "census_construction_time.xlsx"),
            "Published average months: start to completion, one-unit buildings, completion cohort",
        ),
        "airline_fares_annual": (
            airline_fares(raw, sources, cpi),
            "Published annual fare CPI / all-items CPI, rebased 2011=100; no monthly averaging",
        ),
        "computer_investment_prices_annual": (
            computer,
            "BEA chained price index, computers/peripherals private fixed investment, 2017=100",
        ),
    }
