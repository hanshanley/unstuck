"""Parsers for the technology frontier panel.

Each parser returns one value per year in the series' native unit, following
the aggregation rule fixed in research/technology.toml. Nothing is interpolated:
years without an observation are absent, not filled.
"""

from __future__ import annotations

import csv
import math
import re
import tomllib
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook
from pypdf import PdfReader

from .data import unique
from .postwar_data import fred_annual

# Coal, petroleum and natural gas. "Other fossil gases" (OJEGPUS) is reported only from
# 1989 and is under 0.1% of fossil generation; it is left out in every year so the
# definition does not change in 1989.
FOSSIL_GENERATION = ["CLEGPUS", "PAEGPUS", "NGEGPUS"]


def registry(root: Path) -> list[dict]:
    with (root / "research/technology.toml").open("rb") as handle:
        series = tomllib.load(handle)["series"]
    unique(series, ("id",))
    for item in series:
        if item["direction"] not in {"higher", "lower"}:
            raise ValueError(f"{item['id']}: direction must be higher or lower")
        if item["realm"] not in {"computing", "beyond computing"}:
            raise ValueError(f"{item['id']}: unknown realm")
    return series


def owid_world(path: Path, column: str) -> list[dict]:
    with path.open(encoding="utf-8-sig") as handle:
        rows = [row for row in csv.DictReader(handle) if row["Entity"] == "World"]
    output = [
        {"year": int(row["Year"]), "value": float(row[column])} for row in rows if row[column]
    ]
    if not output:
        raise ValueError(f"{path.name}: no world observations for {column}")
    unique(output, ("year",))
    return sorted(output, key=lambda row: row["year"])


def eia_annual(path: Path, msn: str) -> dict[int, float]:
    with path.open(encoding="utf-8-sig") as handle:
        rows = [row for row in csv.DictReader(handle) if row["MSN"] == msn]
    values = {}
    for row in rows:
        if row["YYYYMM"].endswith("13") and row["Value"] not in {"Not Available", ""}:
            values[int(row["YYYYMM"][:4])] = float(row["Value"])
    if not values:
        raise ValueError(f"{path.name}: no annual values for {msn}")
    return values


def fossil_heat_rate(fuel_path: Path, generation_path: Path) -> list[dict]:
    """Fossil fuel input to the electric power sector divided by its fossil net generation."""
    fuel = eia_annual(fuel_path, "FFEIBUS")
    parts = {msn: eia_annual(generation_path, msn) for msn in FOSSIL_GENERATION}
    rows = []
    for year in sorted(fuel):
        if not all(year in part for part in parts.values()):
            continue
        generation = sum(part[year] for part in parts.values())
        rows.append(
            {
                "year": year,
                "fossil_fuel_input_trillion_btu": fuel[year],
                "fossil_net_generation_million_kwh": generation,
                "heat_rate_btu_per_kwh": fuel[year] * 1e12 / (generation * 1e6),
            }
        )
    first = rows[0]["heat_rate_btu_per_kwh"]
    # EIA's published Table A6 fossil heat rate for 1949 is 15,033 Btu/kWh.
    if rows[0]["year"] != 1949 or not 14_000 < first < 16_000:
        raise ValueError("Derived 1949 fossil heat rate no longer resembles EIA's published one")
    return rows


def corn_yield(path: Path) -> list[dict]:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = list(book["FGYearbookTable01"].iter_rows(values_only=True))
    finally:
        book.close()
    header = rows[1]
    if header[0] != "Commodity" or "Yield per harvested acre" not in str(header[5]):
        raise ValueError("USDA feed grains Table 1 layout changed")
    output, commodity = [], None
    for row in rows[2:]:
        commodity = row[0] or commodity
        if commodity != "Corn":
            if output:
                break
            continue
        match = re.fullmatch(r"(\d{4})/\d{2}", str(row[1] or "").strip())
        if match and isinstance(row[5], int | float):
            output.append({"year": int(match.group(1)), "value": float(row[5])})
    unique(output, ("year",))
    if output[0]["year"] != 1866 or len(output) < 150:
        raise ValueError("USDA corn yield history is incomplete")
    if "Latest data may be preliminary or projected" not in str(rows):
        raise ValueError("USDA preliminary-data note changed")
    output[-1]["preliminary"] = True
    return output


def vehicle_fuel_economy(path: Path) -> list[dict]:
    reader = PdfReader(path)
    page = next(
        (
            page.extract_text()
            for page in reader.pages
            if "Table 2.1. Production and Fuel Economy for Model Year 1975"
            in (page.extract_text() or "")
            and "(000)" in (page.extract_text() or "")
        ),
        None,
    )
    if page is None:
        raise ValueError("EPA Table 2.1 not found")
    output = []
    for year, preliminary, production, mpg in re.findall(
        r"\b((?:19|20)\d{2})( \(prelim\))? ([\d,]+ )?(\d{2}\.\d)\b", page
    ):
        output.append(
            {
                "year": int(year),
                "value": float(mpg),
                "production_thousands": float(production.replace(",", "")) if production else None,
                "preliminary": bool(preliminary),
            }
        )
    unique(output, ("year",))
    output.sort(key=lambda row: row["year"])
    years = [row["year"] for row in output]
    if years[0] != 1975 or years != list(range(1975, years[-1] + 1)):
        raise ValueError("EPA fuel economy years are incomplete")
    return output


def ai_training_compute(path: Path) -> list[dict]:
    best: dict[int, tuple[float, str]] = {}
    counts: dict[int, int] = defaultdict(int)
    with path.open(encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            compute = row["Training compute (FLOP)"].strip()
            if not compute:
                continue
            year = int(row["Publication date"][:4])
            value = float(compute)
            counts[year] += 1
            if year not in best or value > best[year][0]:
                best[year] = (value, row["Model"])
    return [
        {"year": year, "value": value, "label": model, "observations": counts[year]}
        for year, (value, model) in sorted(best.items())
    ]


def cheapest_launch(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    column = "Launch cost per kilogram of payload"
    vehicles = [(int(r["Year"]), float(r[column]), r["Entity"]) for r in rows if r[column]]
    output = []
    for year in range(min(v[0] for v in vehicles), max(v[0] for v in vehicles) + 1):
        cost, name = min((c, n) for y, c, n in vehicles if y <= year)
        output.append({"year": year, "value": cost, "label": name})
    return output


def sequencing_cost(costs: list[dict], cpi_rows: list[dict]) -> list[dict]:
    cpi = {
        int(row["year"]): float(row["index_1982_84_100"])
        for row in cpi_rows
        if row["index_1982_84_100"] is not None
    }
    base_year = max(cpi)
    best: dict[int, float] = {}
    for row in costs:
        year, value = int(str(row["date"])[:4]), float(row["cost_per_genome_usd"])
        best[year] = min(value, best.get(year, math.inf))
    return [
        {
            "year": year,
            "value": value * cpi[base_year] / cpi[year],
            "nominal_value": value,
            "cpi_base_year": base_year,
        }
        for year, value in sorted(best.items())
    ]


def computer_prices(rows: list[dict]) -> list[dict]:
    return [
        {"year": int(row["year"]), "value": float(row["published_price_index_2017_100"])}
        for row in rows
    ]


def series_values(raw: Path, built: dict) -> dict[str, list[dict]]:
    heat = fossil_heat_rate(raw / "eia_power_fuel.csv", raw / "eia_power_generation.csv")
    return {
        "transistors": owid_world(raw / "owid_transistors.csv", "Transistors per microprocessor"),
        "supercomputer": owid_world(
            raw / "owid_supercomputer.csv", "Computational capacity of the fastest supercomputer"
        ),
        "memory_price": owid_world(raw / "owid_memory_storage.csv", "Memory"),
        "disk_price": owid_world(raw / "owid_memory_storage.csv", "Disk"),
        "computer_prices": computer_prices(built["computer_investment_prices_annual"][0]),
        "ai_training_compute": ai_training_compute(raw / "epoch_ai_models.csv"),
        "solar_module_price": owid_world(raw / "owid_solar_module.csv", "Solar PV module cost"),
        "onshore_wind_cost": owid_world(raw / "owid_lcoe.csv", "Onshore wind"),
        "fossil_heat_rate": [
            {"year": row["year"], "value": row["heat_rate_btu_per_kwh"]} for row in heat
        ],
        "corn_yield": corn_yield(raw / "usda_feed_grains.xlsx"),
        "vehicle_fuel_economy": vehicle_fuel_economy(raw / "epa_automotive_trends.pdf"),
        "launch_cost": cheapest_launch(raw / "owid_launch_cost.csv"),
        "sequencing_cost": sequencing_cost(built["sequencing_costs"][0], built["cpi_annual"][0]),
    }


def tech_tables(raw: Path, built: dict, root: Path) -> dict:
    """Technology tables; `built` holds already-parsed tables (CPI, sequencing, BEA prices)."""
    specs = {item["id"]: item for item in registry(root)}
    values = series_values(raw, built)
    if set(values) != set(specs):
        raise ValueError("Technology registry and parsed series differ")
    long = []
    for series_id, rows in values.items():
        spec = specs[series_id]
        for row in rows:
            if not row["value"] > 0:
                raise ValueError(f"{series_id}: non-positive value cannot be logged")
            long.append(
                {
                    "series": series_id,
                    "year": row["year"],
                    "value": row["value"],
                    "unit": spec["unit"],
                    "label": row.get("label", ""),
                    "preliminary": row.get("preliminary", False),
                    "source_id": spec["source_id"],
                }
            )
    rd = [
        {**row, "source_id": "fred_real_rd"}
        for row in fred_annual(
            raw / "fred_real_rd.html", "Y694RX1A020NBEA", "Billions of Chained 2017 Dollars"
        )
    ]
    return {
        "technology_series": (
            long,
            "Technology frontier panel: one value per series-year in native units",
        ),
        "fossil_heat_rate_annual": (
            fossil_heat_rate(raw / "eia_power_fuel.csv", raw / "eia_power_generation.csv"),
            "Derived U.S. fossil power plant heat rate from EIA MER Tables 2.6 and 7.2b",
        ),
        "real_rd_annual": (
            rd,
            "BEA real research and development investment, billions of chained 2017 USD",
        ),
    }
