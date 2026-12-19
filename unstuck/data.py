"""Normalize archived observations without filling gaps or averaging partial years."""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import xlrd

from .sources import ROOT, sha256, verify_raw

MISSING = {"", ".", "-", "--", "NA", "Not Available", "Not Applicable"}


def number(value: str | float) -> float | None:
    text = str(value).strip()
    if text in MISSING:
        return None
    result = float(text)
    if not math.isfinite(result):
        raise ValueError(f"Non-finite observation: {value}")
    return result


def unique(rows: list[dict], keys: tuple[str, ...]) -> None:
    seen = set()
    for row in rows:
        key = tuple(row[column] for column in keys)
        if key in seen:
            raise ValueError(f"Duplicate observation: {key}")
        seen.add(key)


def monthly_coverage(observations: list[dict], series_id: str, year: int) -> dict:
    months = [
        row
        for row in observations
        if row["series_id"] == series_id
        and row["year"] == year
        and row["period"] in {f"M{month:02}" for month in range(1, 13)}
    ]
    available = {row["period"] for row in months if row["value"] is not None}
    missing = [f"{month:02}" for month in range(1, 13) if f"M{month:02}" not in available]
    notes = sorted(
        {row["footnotes"] for row in months if row["value"] is None and row["footnotes"]}
    )
    return {
        "available_monthly_observations": len(available),
        "unavailable_months": ";".join(missing),
        "monthly_coverage_notes": "; ".join(notes),
    }


def parse_bls(raw: Path, sources: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    annual, quarterly, cpi = [], [], []
    observations = []
    for source in sources:
        if not source["id"].startswith("bls_"):
            continue
        payload = json.loads((raw / source["file"]).read_text())
        for series in payload["Results"]["series"]:
            for item in series["data"]:
                row = {
                    "year": int(item["year"]),
                    "period": item["period"],
                    "series_id": series["seriesID"],
                    "value": number(item["value"]),
                    "source_id": source["id"],
                    "footnotes": "; ".join(
                        footnote["text"] for footnote in item["footnotes"] if footnote.get("text")
                    ),
                }
                observations.append(row)
    unique(observations, ("series_id", "year", "period"))
    for row in sorted(observations, key=lambda row: (row["year"], row["period"])):
        metadata = {key: row[key] for key in ("year", "source_id", "footnotes")}
        if row["series_id"] == "PRS85006093":
            record = {**metadata, "index_2017_100": row["value"]}
            if row["period"] == "Q05":
                annual.append(record)
            elif row["period"] in {"Q01", "Q02", "Q03", "Q04"}:
                quarterly.append(
                    {
                        **record,
                        "quarter": int(row["period"][1:]),
                        "period": f"{row['year']}-Q{int(row['period'][1:])}",
                    }
                )
            else:
                raise ValueError(f"Unexpected productivity period: {row['period']}")
        elif row["series_id"] == "CUUR0000SA0" and row["period"] == "M13":
            cpi.append(
                {
                    **metadata,
                    "index_1982_84_100": row["value"],
                    **monthly_coverage(observations, "CUUR0000SA0", row["year"]),
                }
            )
    return annual, quarterly, cpi


def parse_eia(path: Path, *, field: str, expected_unit: str, source_id: str) -> list[dict]:
    records = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for item in csv.DictReader(handle):
            if not item["YYYYMM"].endswith("13"):
                continue
            if item["Unit"].strip() != expected_unit:
                raise ValueError(f"{source_id}: unexpected unit {item['Unit']}")
            records.append(
                {
                    "year": int(item["YYYYMM"][:4]),
                    "series_id": item["MSN"],
                    "description": item["Description"],
                    field: number(item["Value"]),
                    "source_value": item["Value"],
                    "source_id": source_id,
                }
            )
    unique(records, ("series_id", "year"))
    return sorted(records, key=lambda row: (row["year"], row["series_id"]))


def generation_mix(generation: list[dict]) -> list[dict]:
    by_year = defaultdict(dict)
    for row in generation:
        by_year[row["year"]][row["series_id"]] = row["generation_gwh"]
    records = []
    for year, values in sorted(by_year.items()):
        total, wind, solar = (values.get(code) for code in ("ELETPUS", "WYETPUS", "SOETPUS"))
        share = None
        if total is not None and total <= 0:
            raise ValueError(f"{year}: non-positive generation denominator")
        if all(value is not None for value in (total, wind, solar)):
            share = 100 * (wind + solar) / total
            if not 0 <= share <= 100:
                raise ValueError(f"{year}: invalid generation share")
        records.append(
            {
                "year": year,
                "total_gwh": total,
                "wind_gwh": wind,
                "solar_utility_gwh": solar,
                "wind_solar_share_pct": share,
                "source_id": "eia_generation",
            }
        )
    return records


def real_residential_prices(prices: list[dict], cpi: list[dict]) -> list[dict]:
    deflators = {row["year"]: row for row in cpi if row["index_1982_84_100"] is not None}
    residential = [row for row in prices if row["series_id"] == "ESRCUUS"]
    common = [
        row["year"]
        for row in residential
        if row["nominal_cents_per_kwh"] is not None and row["year"] in deflators
    ]
    if not common:
        raise ValueError("No common observed electricity-price/CPI base year")
    base_year = max(common)
    base_cpi = deflators[base_year]["index_1982_84_100"]
    records = []
    for row in residential:
        deflator = deflators.get(row["year"])
        cpi_value = deflator["index_1982_84_100"] if deflator else None
        nominal = row["nominal_cents_per_kwh"]
        if cpi_value is not None and cpi_value <= 0:
            raise ValueError(f"{row['year']}: non-positive CPI denominator")
        records.append(
            {
                "year": row["year"],
                "nominal_cents_per_kwh": nominal,
                "cpi_index_1982_84_100": cpi_value,
                "real_cents_per_kwh": (
                    nominal * base_cpi / cpi_value
                    if nominal is not None and cpi_value is not None
                    else None
                ),
                "real_base_year": base_year,
                "price_source_id": row["source_id"],
                "cpi_source_id": deflator["source_id"] if deflator else "",
                "cpi_available_monthly_observations": (
                    deflator.get("available_monthly_observations") if deflator else None
                ),
                "cpi_monthly_coverage_notes": deflator.get("monthly_coverage_notes", "")
                if deflator
                else "",
            }
        )
    return sorted(records, key=lambda row: row["year"])


def sequencing_costs(path: Path) -> list[dict]:
    book = xlrd.open_workbook(path)
    sheet = book.sheet_by_name("Data Table")
    if sheet.row_values(0) != ["Date", "Cost per Mb", "Cost per Genome"]:
        raise ValueError("Unexpected NHGRI column definitions")
    rows = []
    for index in range(1, sheet.nrows):
        date_value, mb, genome = sheet.row_values(index)
        date = xlrd.xldate_as_datetime(date_value, book.datemode).date()
        if mb <= 0 or genome <= 0:
            raise ValueError("Non-positive NHGRI cost")
        rows.append(
            {
                "date": date.isoformat(),
                "cost_per_mb_usd": mb,
                "cost_per_genome_usd": genome,
                "technology_regime": "sanger" if date.year < 2008 else "next_generation",
                "source_id": "nhgri_sequencing",
            }
        )
    unique(rows, ("date",))
    return sorted(rows, key=lambda row: row["date"])


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"Cannot write an empty analysis table: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build(root: Path = ROOT) -> dict:
    from .extra_data import cancer_mortality, solar_costs, total_factor_productivity
    from .frontier_data import frontier_tables
    from .holistic_data import holistic_tables
    from .outcome_data import outcome_tables
    from .postwar_data import life_expectancy, postwar_energy, real_gdp_per_person
    from .sector_data import sector_tables
    from .tech_data import tech_tables

    sources = verify_raw(root)
    raw = root / "data" / "raw"
    annual, quarterly, cpi = parse_bls(raw, sources)
    generation = parse_eia(
        raw / "eia_generation.csv",
        field="generation_gwh",
        expected_unit="Million Kilowatthours",
        source_id="eia_generation",
    )
    prices = parse_eia(
        raw / "eia_prices.csv",
        field="nominal_cents_per_kwh",
        expected_unit="Cents per Kilowatthour,  Including Taxes",
        source_id="eia_prices",
    )
    capex, lcoe = solar_costs(raw / "lbnl_solar_2026_sheets.json")
    macro = real_gdp_per_person(raw)
    residential = real_residential_prices(prices, cpi)
    tables = {
        "productivity_annual": (annual, "Index 2017=100; BLS published annual observations"),
        "productivity_quarterly": (quarterly, "Index 2017=100; seasonally adjusted quarters"),
        "cpi_annual": (cpi, "CPI-U all items, U.S. city average; index 1982-84=100, NSA"),
        "electricity_generation_annual": (generation, "GWh; excludes small-scale solar"),
        "electricity_prices_annual": (prices, "Nominal cents/kWh, including taxes"),
        "electricity_mix_annual": (
            generation_mix(generation),
            "Generation GWh and wind + utility-scale solar share (%)",
        ),
        "residential_electricity_annual": (
            residential,
            "Cents/kWh; real_base_year identifies CPI-U base",
        ),
        "sequencing_costs": (
            sequencing_costs(raw / "nhgri_sequencing.xls"),
            "Nominal production USD per Mb / genome",
        ),
        "total_factor_productivity_annual": (
            total_factor_productivity(raw, sources),
            "Private nonfarm business TFP index 2017=100, NSA; direct BLS overlap checked",
        ),
        "cancer_mortality_annual": (
            cancer_mortality((raw / "seer_all.html").read_text()),
            "Observed U.S. cancer deaths/100,000, all races, both sexes, age-adjusted to 2000",
        ),
        "solar_capex_annual": (
            capex,
            "LBNL PV-only sampled plants >5 MWac; published real USD/W, AC and DC separate",
        ),
        "solar_lcoe_estimates_annual": (
            lcoe,
            "LBNL modeled LCOE from project inputs, real USD/MWh; not observed retail prices",
        ),
        "real_gdp_per_capita_annual": (
            macro,
            "Derived BEA GDP/person, 2017 USD: GDP billions x 1e6 / population thousands",
        ),
        "life_expectancy_annual": (
            life_expectancy(raw / "nchs_life_tables_2024.pdf"),
            "NCHS period life expectancy at birth, years; Table 19, all races/origins, both sexes",
        ),
        "postwar_energy_annual": (
            postwar_energy(generation, residential, macro),
            "1945 frame: generation kWh/person from 1949; real retail prices from 1960",
        ),
    }
    tables.update(sector_tables(raw))
    tables.update(outcome_tables(raw, sources, cpi))
    tables.update(holistic_tables(raw, prices, macro))
    tables.update(frontier_tables(raw))
    tables.update(tech_tables(raw, tables, root))
    files = []
    for name, (rows, units) in tables.items():
        path = root / "data" / "processed" / f"{name}.csv"
        write_csv(path, rows)
        period = next(
            (key for key in ("date", "period", "year", "period_start") if key in rows[0]), None
        )
        files.append(
            {
                "path": path.relative_to(root).as_posix(),
                "sha256": sha256(path),
                "rows": len(rows),
                "first_period": min(row[period] for row in rows) if period else None,
                "last_period": max(row.get("period_end", row[period]) for row in rows)
                if period
                else None,
                "units": units,
                "missing_values": {
                    key: sum(row[key] is None for row in rows)
                    for key in rows[0]
                    if any(row[key] is None for row in rows)
                },
            }
        )
    manifest = {
        "raw_manifest_sha256": sha256(raw / "manifest.json"),
        "code_sha256": {
            name: sha256(ROOT / "unstuck" / name)
            for name in (
                "sources.py",
                "data.py",
                "extra_data.py",
                "postwar_data.py",
                "sector_data.py",
                "outcome_data.py",
                "holistic_data.py",
                "holistic_sources.py",
                "frontier_data.py",
                "frontier_sources.py",
                "tech_data.py",
                "tech_sources.py",
            )
        },
        "config_sha256": {path: sha256(root / path) for path in ("research/technology.toml",)},
        "files": files,
    }
    (root / "data" / "processed" / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    return manifest


def verify_processed(root: Path = ROOT) -> dict:
    verify_raw(root)
    manifest = json.loads((root / "data" / "processed" / "manifest.json").read_text())
    if sha256(root / "data" / "raw" / "manifest.json") != manifest["raw_manifest_sha256"]:
        raise ValueError("Raw source manifest changed; rebuild the processed data")
    for name, digest in manifest["code_sha256"].items():
        if sha256(ROOT / "unstuck" / name) != digest:
            raise ValueError(f"{name} changed; rebuild the processed data")
    for path, digest in manifest.get("config_sha256", {}).items():
        if sha256(root / path) != digest:
            raise ValueError(f"{path} changed; rebuild the processed data")
    for item in manifest["files"]:
        if sha256(root / item["path"]) != item["sha256"]:
            raise ValueError(f"{item['path']}: processed data checksum mismatch")
    return manifest
