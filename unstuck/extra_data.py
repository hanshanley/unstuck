"""Normalize additional outcome and cost sources with explicit source definitions."""

from __future__ import annotations

import json
import math
import re
from html.parser import HTMLParser
from pathlib import Path

from .data import number, unique


def clean(value: str) -> str:
    return " ".join(value.split())


class SourceTable(HTMLParser):
    def __init__(self, table_id: str):
        super().__init__(convert_charrefs=True)
        self.table_id = table_id
        self.active = False
        self.in_cell = False
        self.rows: list[list[dict]] = []
        self.cells: list[dict] = []
        self.parts: list[str] = []
        self.span = 1

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "table" and attributes.get("id") == self.table_id:
            self.active = True
        if not self.active:
            return
        if tag == "tr":
            self.cells = []
        elif tag in {"th", "td"}:
            self.in_cell = True
            self.parts = []
            self.span = int(attributes.get("colspan", "1"))

    def handle_data(self, data: str) -> None:
        if self.active and self.in_cell:
            self.parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if not self.active:
            return
        if tag in {"th", "td"}:
            self.cells.append({"text": clean("".join(self.parts)), "colspan": self.span})
            self.in_cell = False
        elif tag == "tr":
            self.rows.append(self.cells)
        elif tag == "table":
            self.active = False


def table_rows(html: str, table_id: str) -> list[list[dict]]:
    parser = SourceTable(table_id)
    parser.feed(html)
    if not parser.rows:
        raise ValueError(f"Source table {table_id} is missing")
    return parser.rows


def total_factor_productivity(raw: Path, sources: list[dict]) -> list[dict]:
    html = (raw / "fred_tfp_history.html").read_text()
    for marker in ["MFPNFBS", "Index 2017=100", "Not Seasonally Adjusted", "Annual"]:
        if marker not in html:
            raise ValueError(f"FRED TFP definition changed: missing {marker}")
    table = table_rows(html, "data-table-observations")
    if [cell["text"] for cell in table[0]] != ["DATE", "VALUE"]:
        raise ValueError("Unexpected FRED observation headers")
    rows = []
    for cells in table[1:]:
        if len(cells) != 2 or not re.fullmatch(r"\d{4}-01-01", cells[0]["text"]):
            raise ValueError("Unexpected annual TFP observation")
        rows.append(
            {
                "year": int(cells[0]["text"][:4]),
                "index_2017_100": number(cells[1]["text"]),
                "source_id": "fred_tfp_history",
                "bls_validation_source_id": "",
            }
        )
    unique(rows, ("year",))
    by_year = {row["year"]: row for row in rows}
    checked = set()
    for source in sources:
        if not source["id"].startswith("bls_tfp_"):
            continue
        payload = json.loads((raw / source["file"]).read_text())
        for series in payload["Results"]["series"]:
            if series["seriesID"] != "MPU4910012":
                raise ValueError("Unexpected direct BLS TFP series")
            for item in series["data"]:
                year = int(item["year"])
                if item["period"] != "A01" or year in checked:
                    raise ValueError("Duplicate or non-annual BLS TFP observation")
                value = number(item["value"])
                if (
                    year not in by_year
                    or value is None
                    or not math.isclose(
                        value, by_year[year]["index_2017_100"], abs_tol=0.00051, rel_tol=0
                    )
                ):
                    raise ValueError(f"{year}: FRED history disagrees with direct BLS TFP")
                by_year[year]["bls_validation_source_id"] = source["id"]
                checked.add(year)
    if not checked or max(checked) != max(by_year):
        raise ValueError("Latest TFP observation lacks direct BLS validation")
    return sorted(rows, key=lambda row: row["year"])


def cancer_mortality(html: str) -> list[dict]:
    context = clean(re.sub(r"<[^>]+>", " ", html))
    if "All Races, Both Sexes. Rates are Age-Adjusted." not in context:
        raise ValueError("Cancer mortality population or age-adjustment definition changed")
    table = table_rows(html, "scrapeTable_01")
    column = 0
    observed_column = None
    for cell in table[0]:
        if "Death Rate" in cell["text"] and "U.S." in cell["text"]:
            if cell["colspan"] != 2:
                raise ValueError("Unexpected cancer mortality column grouping")
            observed_column = column
        column += cell["colspan"]
    if observed_column is None or table[1][observed_column - 1]["text"] != "Observed":
        raise ValueError("Observed U.S. mortality column cannot be identified")
    if table[1][observed_column]["text"] != "Modeled Trend":
        raise ValueError("Publisher modeled trend is not clearly separated")
    rows = []
    for cells in table[2:]:
        if len(cells) != column:
            raise ValueError("Cancer source row has a changed number of columns")
        rows.append(
            {
                "year": int(cells[0]["text"]),
                "observed_deaths_per_100k": number(cells[observed_column]["text"]),
                "publisher_modeled_rate_not_used": number(cells[observed_column + 1]["text"]),
                "population": "United States; all races; both sexes",
                "age_standard": "2000 U.S. standard population",
                "source_id": "seer_all",
            }
        )
    unique(rows, ("year",))
    return sorted(rows, key=lambda row: row["year"])


def solar_costs(path: Path) -> tuple[list[dict], list[dict]]:
    sheets = json.loads(path.read_text())["sheets"]
    capex = sheets["CapEx Trend (PV-only)"]["rows"]
    units = next(row for row in capex if row[0] and str(row[0]).startswith("Installed Costs "))
    match = re.fullmatch(r"Installed Costs (\d{4}) \$/WAC", units[0])
    if not match or units[10] != f"Installed Costs {match[1]} $/WDC":
        raise ValueError("Solar source AC/DC cost units changed")
    base = int(match[1])
    header_index = next(i for i, row in enumerate(capex) if row[0] == "Solar COD")
    header = capex[header_index]
    if clean(header[3]) != "All Capacity-Weighted Mean" or clean(header[13]) != clean(header[3]):
        raise ValueError("Solar capacity-weighted mean columns changed")
    rows = []
    for index, row in enumerate(capex[header_index + 1 :], start=header_index + 2):
        if not isinstance(row[0], (float, int)):
            continue
        year = int(row[0])
        if row[10] != row[0] or row[1] <= 0 or row[11] <= 0:
            raise ValueError("Solar AC/DC sample years or counts are invalid")
        rows.append(
            {
                "year": year,
                "weighted_mean_usd_per_w_ac": row[3],
                "weighted_mean_usd_per_w_dc": row[13],
                "median_usd_per_w_dc": row[14],
                "p20_usd_per_w_dc": row[15],
                "p80_usd_per_w_dc": row[16],
                "sample_projects_ac": row[1],
                "sample_projects_dc": row[11],
                "sample_capacity_mw_ac": row[2],
                "sample_capacity_mw_dc": row[12],
                "dollar_base_year": base,
                "source_preliminary": year >= 2024,
                "source_sheet_row": index,
                "source_id": "lbnl_solar_2026",
            }
        )
    lcoe_sheet = sheets["LCOE Trend (PV only)"]["rows"]
    lcoe_header = next(
        i for i, row in enumerate(lcoe_sheet) if row[0] == "Commercial Operation Date"
    )
    if "without Tax Credits" not in lcoe_sheet[lcoe_header][3]:
        raise ValueError("Solar estimated LCOE tax-credit definition changed")
    lcoe = []
    for index, row in enumerate(lcoe_sheet[lcoe_header + 1 :], start=lcoe_header + 2):
        if not isinstance(row[0], (float, int)) or not 1900 <= row[0] <= 2100:
            continue
        lcoe.append(
            {
                "year": int(row[0]),
                "estimated_lcoe_without_itc_ptc_usd_per_mwh": row[3],
                "estimated_lcoe_with_tax_credits_usd_per_mwh": row[4],
                "sample_projects": row[1],
                "sample_capacity_mw_ac": row[2],
                "dollar_base_year": base,
                "source_preliminary": row[0] >= 2024,
                "source_sheet_row": index,
                "source_id": "lbnl_solar_2026",
            }
        )
    for table in (rows, lcoe):
        unique(table, ("year",))
        if not table:
            raise ValueError("Missing solar historical cost observations")
        for row in table:
            for key, value in row.items():
                if key.startswith(("weighted_mean", "estimated_lcoe", "sample_")) and (
                    value is None or not math.isfinite(value) or value <= 0
                ):
                    raise ValueError(f"{row['year']}: invalid solar cost or sample input {key}")
    return rows, lcoe
