"""Source-published postwar context, without backcasting later-starting measures."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader

from .data import number, unique
from .extra_data import clean, table_rows


def fred_annual(path: Path, series_id: str, units: str) -> list[dict]:
    html = path.read_text()
    if any(token not in html for token in [series_id, units, "Annual"]):
        raise ValueError(f"{series_id}: annual source definition changed")
    table = table_rows(html, "data-table-observations")
    if [cell["text"] for cell in table[0]] != ["DATE", "VALUE"]:
        raise ValueError(f"{series_id}: unexpected observation headers")
    rows = []
    for cells in table[1:]:
        if len(cells) != 2 or not re.fullmatch(r"\d{4}-01-01", cells[0]["text"]):
            raise ValueError(f"{series_id}: non-annual observation")
        rows.append({"year": int(cells[0]["text"][:4]), "value": number(cells[1]["text"])})
    unique(rows, ("year",))
    return sorted(rows, key=lambda row: row["year"])


def real_gdp_per_person(raw: Path) -> list[dict]:
    gdp = {
        row["year"]: row["value"]
        for row in fred_annual(
            raw / "fred_real_gdp.html",
            "GDPCA",
            "Billions of Chained 2017 Dollars",
        )
    }
    population = {
        row["year"]: row["value"]
        for row in fred_annual(
            raw / "fred_bea_population.html",
            "B230RC0A052NBEA",
            "Thousands",
        )
    }
    rows = []
    for year in sorted(gdp.keys() | population.keys()):
        output, people = gdp.get(year), population.get(year)
        if any(value is not None and value <= 0 for value in (output, people)):
            raise ValueError(f"{year}: non-positive real GDP or population")
        rows.append(
            {
                "year": year,
                "real_gdp_billions_chained_2017_usd": output,
                "population_thousands": people,
                "derived_real_gdp_per_capita_chained_2017_usd": (
                    output * 1_000_000 / people
                    if output is not None and people is not None
                    else None
                ),
                "gdp_source_id": "fred_real_gdp",
                "population_source_id": "fred_bea_population",
            }
        )
    if not any(
        row["year"] == 1945 and row["derived_real_gdp_per_capita_chained_2017_usd"] is not None
        for row in rows
    ):
        raise ValueError("The 1945 macroeconomic anchor requires actual GDP and population data")
    return rows


def postwar_energy(generation: list[dict], prices: list[dict], macro: list[dict]) -> list[dict]:
    output = {row["year"]: row for row in generation if row["series_id"] == "ELETPUS"}
    residential = {row["year"]: row for row in prices}
    population = {row["year"]: row["population_thousands"] for row in macro}
    end = max(output.keys() | residential.keys())
    rows = []
    for year in range(1945, end + 1):
        value = output.get(year, {}).get("generation_gwh")
        people = population.get(year)
        price = residential.get(year, {})
        if people is not None and people <= 0:
            raise ValueError(f"{year}: invalid population for generation per person")
        rows.append(
            {
                "year": year,
                "generation_gwh": value,
                "population_thousands": people,
                "generation_kwh_per_person": value * 1000 / people
                if value is not None and people is not None
                else None,
                "real_residential_price_cents_per_kwh": price.get("real_cents_per_kwh"),
                "price_dollar_base_year": price.get("real_base_year"),
                "price_deflator_available_monthly_observations": price.get(
                    "cpi_available_monthly_observations"
                ),
                "price_deflator_monthly_coverage_notes": price.get(
                    "cpi_monthly_coverage_notes", ""
                ),
                "generation_source_id": "eia_generation" if year in output else "",
                "price_source_id": "eia_prices" if price else "",
                "population_source_id": "fred_bea_population" if people is not None else "",
            }
        )
    return rows


def life_expectancy_table(pages: list[tuple[int, str]], report_year: int = 2024) -> list[dict]:
    rows = []
    for page_number, text in pages:
        text = unicodedata.normalize("NFC", text)
        if "Table 19. Estimated life expectancy at birth" not in clean(text):
            continue
        if "All races and origins" not in clean(text) or not re.search(
            r"Area and year\s+sexes\s+Male\s+Female", text
        ):
            raise ValueError("NCHS Table 19 population or sex-column order changed")
        for line in text.splitlines():
            match = re.match(
                r"^\s*((?:19|20)\d{2})([\s.*\u2020\u2021\u00a7\u00b6]*?)(\d{1,3}\.\d+)"
                r"\s+(\d{1,3}\.\d+)\s+(\d{1,3}\.\d+)\b",
                line,
            )
            if not match:
                continue
            year = int(match[1])
            both, male, female = (float(match[index]) for index in (3, 4, 5))
            if not 0 < min(male, female) <= both <= max(male, female) < 130:
                raise ValueError(f"{year}: implausible or misaligned life-expectancy columns")
            rows.append(
                {
                    "year": year,
                    "period_life_expectancy_at_birth_years": both,
                    "male_period_life_expectancy_years": male,
                    "female_period_life_expectancy_years": female,
                    "geographic_coverage": "United States"
                    if year >= 1929
                    else "Death-registration states",
                    "population": "All races and origins; both sexes",
                    "source_year_flags": match[2].replace(".", "").strip(),
                    "source_pdf_page": page_number,
                    "nonresident_deaths_excluded": year >= 1970,
                    "annual_table_method": (
                        "complete"
                        if year >= 1997
                        else "abridged"
                        if year >= 1945
                        else "historical estimates"
                    ),
                    "source_id": "nchs_life_report_2024",
                }
            )
    unique(rows, ("year",))
    observed = {row["year"] for row in rows}
    if missing := set(range(1945, report_year + 1)) - observed:
        raise ValueError(f"NCHS life history is missing required years: {sorted(missing)}")
    if max(observed) != report_year:
        raise ValueError("NCHS life-table endpoint does not match the report year")
    return sorted(rows, key=lambda row: row["year"])


def life_expectancy(path: Path) -> list[dict]:
    pages = []
    reader = PdfReader(path)
    for index, page in enumerate(reader.pages, start=1):
        if "Table 19. Estimated life expectancy at birth" in clean(page.extract_text() or ""):
            pages.append((index, page.extract_text(extraction_mode="layout")))
    return life_expectancy_table(pages)
