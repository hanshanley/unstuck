"""Download complete public-source vintages and preserve their provenance."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tempfile
import urllib.request
import urllib.response
from datetime import UTC, datetime
from email.parser import BytesHeaderParser
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "UnstuckResearch/0.1 (https://github.com/hanshanley/unstuck)"
# The complete archive is a GitHub Release asset; downloads/manifest.json is committed.
RELEASE_URL = "https://github.com/hanshanley/unstuck/releases/latest/download/unstuck-pilot.zip"


def open_download(source: dict, request, cache: Path):
    if source.get("transport") != "curl":
        return urllib.request.urlopen(request, timeout=source.get("timeout_seconds", 90))
    if "request_json" in source:
        raise ValueError("The secure curl transport supports GET sources only")
    timeout = source.get("timeout_seconds", 90)
    with tempfile.TemporaryDirectory(prefix="source-curl-", dir=cache) as folder:
        body, headers = Path(folder) / "body", Path(folder) / "headers"
        result = subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--silent",
                "--show-error",
                "--proto",
                "=https",
                "--max-time",
                str(timeout),
                "--max-filesize",
                str(80 * 1024 * 1024),
                "--user-agent",
                USER_AGENT,
                "--output",
                str(body),
                "--dump-header",
                str(headers),
                "--write-out",
                "%{url_effective}",
                source["url"],
            ],
            capture_output=True,
            check=True,
            timeout=timeout + 5,
        )
        blocks = [
            block
            for block in re.split(rb"\r?\n\r?\n", headers.read_bytes())
            if block.startswith(b"HTTP/")
        ]
        if not blocks:
            raise ValueError("Missing secure curl response headers")
        header_bytes = b"\n".join(blocks[-1].splitlines()[1:])
        metadata = BytesHeaderParser().parsebytes(header_bytes)
        data = body.read_bytes()
        if len(data) > 80 * 1024 * 1024:
            raise ValueError("Source exceeds the 80 MiB limit")
        return urllib.response.addinfourl(BytesIO(data), metadata, result.stdout.decode(), 200)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def request_sha256(source: dict) -> str:
    return hashlib.sha256(
        json.dumps(
            {"url": source["url"], "body": source.get("request_json")}, sort_keys=True
        ).encode()
    ).hexdigest()


def retrieve(source: dict, root: Path = ROOT, *, refresh: bool = False) -> tuple[bytes, dict]:
    cache = root / "data" / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / f"{source['id']}.bin"
    receipt = cache / f"{source['id']}.json"
    request_hash = request_sha256(source)
    if target.exists() and receipt.exists() and not refresh:
        metadata = json.loads(receipt.read_text())
        if (
            metadata["request_sha256"] != request_hash
            or sha256(target) != metadata["upstream_sha256"]
        ):
            raise ValueError(f"{source['id']}: changed cache; inspect before refreshing")
        return target.read_bytes(), metadata
    body = json.dumps(source["request_json"]).encode() if "request_json" in source else None
    headers = {"User-Agent": USER_AGENT}
    if body:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(source["url"], data=body, headers=headers)
    limit = 80 * 1024 * 1024
    with open_download(source, request, cache) as response:
        parts = []
        size = 0
        while chunk := response.read(1024 * 1024):
            size += len(chunk)
            if size > limit:
                raise ValueError(f"{source['id']}: download exceeds the 80 MiB limit")
            parts.append(chunk)
        data = b"".join(parts)
        length = response.headers.get("Content-Length")
        if length and len(data) != int(length):
            raise ValueError(f"{source['id']}: incomplete source download")
        metadata = {
            "resolved_url": response.url,
            "content_type": response.headers.get("Content-Type"),
            "last_modified": response.headers.get("Last-Modified"),
            "retrieved_at_utc": datetime.now(UTC).isoformat(),
            "upstream_sha256": hashlib.sha256(data).hexdigest(),
            "upstream_bytes": len(data),
            "request_sha256": request_hash,
        }
    target.write_bytes(data)
    receipt.write_text(json.dumps(metadata, indent=2) + "\n")
    return data, metadata


def source_requests(end_year: int) -> list[dict]:
    sources = [
        {
            "id": "eia_generation",
            "file": "eia_generation.csv",
            "url": "https://www.eia.gov/totalenergy/data/browser/csv.php?tbl=T07.02A",
            "publisher": "U.S. Energy Information Administration",
            "title": "Monthly Energy Review, Table 7.2a: Electricity Net Generation, All Sectors",
            "format": "csv",
            "rights": "U.S. federal government data; cite EIA and retain source qualifications.",
        },
        {
            "id": "eia_prices",
            "file": "eia_prices.csv",
            "url": "https://www.eia.gov/totalenergy/data/browser/csv.php?tbl=T09.08",
            "publisher": "U.S. Energy Information Administration",
            "title": "Monthly Energy Review, Table 9.8: Average Retail Prices of Electricity",
            "format": "csv",
            "rights": "U.S. federal government data; cite EIA and retain source qualifications.",
        },
        {
            "id": "nhgri_sequencing",
            "file": "nhgri_sequencing.xls",
            "url": (
                "https://www.genome.gov/sites/default/files/media/files/2023-05/"
                "Sequencing_Cost_Data_Table_May2022.xls"
            ),
            "publisher": "National Human Genome Research Institute",
            "title": "DNA Sequencing Costs, May 2022 workbook",
            "documentation_url": (
                "https://www.genome.gov/about-genomics/fact-sheets/DNA-Sequencing-Costs-Data"
            ),
            "format": "xls",
            "rights": "NHGRI explicitly permits downloading and reusing these data and graphs.",
        },
    ]
    for table, filename in [("T07.02A", "generation"), ("T09.08", "prices")]:
        sources.append(
            {
                "id": f"eia_{filename}_notes",
                "file": f"eia_{filename}_notes.xlsx",
                "url": f"https://www.eia.gov/totalenergy/data/browser/xls.php?tbl={table}&freq=a",
                "publisher": "U.S. Energy Information Administration",
                "title": f"Monthly Energy Review {table}: annual table and release metadata",
                "format": "xlsx",
                "rights": "Federal government data; cite EIA and retain source qualifications.",
            }
        )
        sources.append(
            {
                "id": f"eia_{filename}_footnotes",
                "file": f"eia_{filename}_footnotes.pdf",
                "url": (
                    "https://www.eia.gov/totalenergy/data/monthly/pdf/"
                    + ("sec7_5.pdf" if filename == "generation" else "sec9_11.pdf")
                ),
                "publisher": "U.S. Energy Information Administration",
                "title": f"Monthly Energy Review {table}: printed table and methodology footnotes",
                "format": "pdf",
                "rights": "Federal government data; cite EIA and retain source qualifications.",
            }
        )
    for start in range(1947, end_year + 1, 10):
        end = min(start + 9, end_year)
        sources.append(
            {
                "id": f"bls_{start}_{end}",
                "file": f"bls_{start}_{end}.json",
                "url": "https://api.bls.gov/publicAPI/v2/timeseries/data/",
                "request_json": {
                    "seriesid": ["PRS85006093", "CUUR0000SA0"],
                    "startyear": str(start),
                    "endyear": str(end),
                    "annualaverage": True,
                },
                "publisher": "U.S. Bureau of Labor Statistics",
                "title": "Nonfarm business productivity index and all-items CPI-U",
                "format": "json",
                "rights": "Federal government data; cite BLS and retain source qualifications.",
            }
        )
    sources.extend(
        [
            {
                "id": "bls_cpi_1945_1946",
                "file": "bls_cpi_1945_1946.json",
                "url": "https://api.bls.gov/publicAPI/v2/timeseries/data/",
                "request_json": {
                    "seriesid": ["CUUR0000SA0"],
                    "startyear": "1945",
                    "endyear": "1946",
                    "annualaverage": True,
                },
                "publisher": "U.S. Bureau of Labor Statistics",
                "title": "All-items CPI-U: 1945-1946 historical extension",
                "format": "json",
                "rights": "Federal government data; cite BLS.",
            },
            {
                "id": "fred_real_gdp",
                "file": "fred_real_gdp.html",
                "url": "https://fred.stlouisfed.org/data/GDPCA.txt",
                "publisher": "Federal Reserve Bank of St. Louis; underlying data: U.S. BEA",
                "title": "Annual real gross domestic product, GDPCA",
                "format": "html",
                "expected_markers": [
                    "GDPCA",
                    "data-table-observations",
                    "Billions of Chained 2017 Dollars",
                ],
                "rights": "Underlying BEA observations are federal data; cite BEA and FRED.",
                "timeout_seconds": 25,
            },
            {
                "id": "fred_bea_population",
                "file": "fred_bea_population.html",
                "url": "https://fred.stlouisfed.org/data/B230RC0A052NBEA.txt",
                "publisher": "Federal Reserve Bank of St. Louis; underlying data: U.S. BEA",
                "title": "BEA national accounts population, B230RC0A052NBEA",
                "format": "html",
                "expected_markers": ["B230RC0A052NBEA", "data-table-observations", "Thousands"],
                "rights": "Underlying BEA observations are federal data; cite BEA and FRED.",
                "timeout_seconds": 25,
            },
            {
                "id": "nchs_life_report_2024",
                "file": "nchs_life_tables_2024.pdf",
                "url": "https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf",
                "publisher": "National Center for Health Statistics",
                "title": "United States Life Tables, 2024; Table 19 historical compilation",
                "format": "pdf",
                "rights": "Public domain federal government report; cite NCHS and its authors.",
            },
            {
                "id": "nchs_life_definition",
                "file": "nchs_life_definition.html",
                "url": "https://www.cdc.gov/nchs/nvss/life-expectancy.htm",
                "publisher": "National Center for Health Statistics",
                "title": "NVSS life expectancy definitions and final report catalogue",
                "format": "html",
                "expected_markers": ["Period life tables", "2024"],
                "rights": "Federal government methodology; cite NCHS.",
            },
            {
                "id": "fred_tfp_history",
                "file": "fred_tfp_history.html",
                "url": "https://fred.stlouisfed.org/data/MFPNFBS.txt",
                "publisher": "Federal Reserve Bank of St. Louis; underlying data: U.S. BLS",
                "title": "Private nonfarm business total factor productivity, MFPNFBS",
                "format": "html",
                "expected_markers": ["data-table-observations", "MFPNFBS", "Index 2017=100"],
                "rights": "Underlying BLS observations are federal data; cite BLS and FRED.",
                "timeout_seconds": 25,
            },
            {
                "id": "seer_all",
                "file": "seer_all.html",
                "url": "https://seer.cancer.gov/statfacts/html/all.html",
                "publisher": "National Cancer Institute, SEER; mortality data: NCHS",
                "title": "Cancer Stat Facts: Cancer of Any Site",
                "format": "html",
                "expected_markers": ["scrapeTable_01", "Death Rate", "Modeled Trend"],
                "rights": "Federal government data; cite NCI SEER and NCHS.",
            },
            {
                "id": "nci_age_standard",
                "file": "nci_age_standard.html",
                "url": "https://seer.cancer.gov/stdpopulations/2000stdpop-use.html",
                "publisher": "National Cancer Institute",
                "title": "Use of the 2000 U.S. standard population for age adjustment",
                "format": "html",
                "expected_markers": ["2000 U.S. standard population", "mortality"],
                "rights": "Federal government methodology; cite NCI.",
            },
            {
                "id": "lbnl_solar_2026",
                "file": "lbnl_solar_2026_sheets.json",
                "url": (
                    "https://eta-publications.lbl.gov/sites/default/files/2026-10/"
                    "utility_scale_solar_2026_edition_datafile.xlsx"
                ),
                "documentation_url": (
                    "https://energyanalysis.lbl.gov/publications/us-utility-scale-solar-2026-edition"
                ),
                "publisher": "Lawrence Berkeley National Laboratory",
                "title": "Utility-Scale Solar, 2026 Data Update: complete selected source sheets",
                "format": "workbook_sheet_extract",
                "capture_sheets": [
                    "Introduction",
                    "CapEx Trend (PV-only)",
                    "LCOE Trend (PV only)",
                ],
                "capture_description": (
                    "Complete cached cell values of the three named sheets, including notes, "
                    "headers and regional LCOE tables. The full workbook remains at the upstream "
                    "URL and in the ignored local cache; its byte hash and size are recorded."
                ),
                "rights": (
                    "CC BY 4.0, The Regents of the University of California / LBNL. "
                    "Retain attribution and the Introduction sheet's copyright notice."
                ),
            },
        ]
    )
    for start in range(1987, end_year, 10):
        end = min(start + 9, end_year - 1)
        sources.append(
            {
                "id": f"bls_tfp_{start}_{end}",
                "file": f"bls_tfp_{start}_{end}.json",
                "url": "https://api.bls.gov/publicAPI/v2/timeseries/data/",
                "request_json": {
                    "seriesid": ["MPU4910012"],
                    "startyear": str(start),
                    "endyear": str(end),
                },
                "publisher": "U.S. Bureau of Labor Statistics",
                "title": "Private nonfarm business TFP index: direct-source validation",
                "format": "json",
                "rights": "Federal government data; cite BLS.",
            }
        )
    for identifier, filename, url, title in [
        (
            "bea_klems_2024",
            "bea_klems_1997_2024.xlsx",
            "https://www.bea.gov/sites/default/files/2026-04/BEA-BLS-industry-level-production-account-1997-2024.xlsx",
            "Integrated BEA-BLS production account, 1997-2024, April 2026 release",
        ),
        (
            "bea_klems_contributions_2024",
            "bea_klems_contributions_1998_2024.xlsx",
            "https://www.bea.gov/sites/default/files/2026-04/BEA-BLS-industry-level-production-account-1998-2024-CONTR.xlsx",
            "Integrated BEA-BLS growth contributions, 1998-2024, April 2026 release",
        ),
        (
            "bea_klems_history",
            "bea_klems_historical_research_tables.xlsx",
            "https://www.bea.gov/sites/default/files/2020-11/KLEMS-Research-Tables-BEA-BLS-Integrated-Industry-Level-Production-Account-1947-2016_0.xlsx",
            "Historical experimental production-account research tables, 1947-2016",
        ),
        (
            "bea_klems_history_inputs",
            "bea_klems_historical_research_inputs.xlsx",
            "https://www.bea.gov/sites/default/files/2020-11/KLEMS-Research-Tables-Underlying-Data_0.xlsx",
            "Historical experimental research inputs and quality disclaimer, October 2020 vintage",
        ),
    ]:
        sources.append(
            {
                "id": identifier,
                "file": filename,
                "url": url,
                "title": title,
                "publisher": "U.S. Bureau of Economic Analysis and U.S. Bureau of Labor Statistics",
                "format": "xlsx",
                "rights": "Federal government data; cite BEA, BLS and source authors.",
            }
        )
    sources.append(
        {
            "id": "bea_klems_methods_2026",
            "file": "bea_klems_methods_2026.html",
            "url": "https://apps.bea.gov/scb/issues/2026/04-april/0426-integrated-industry-level-production.htm",
            "publisher": "U.S. Bureau of Economic Analysis, Survey of Current Business",
            "title": "Integrated BEA-BLS account, 1997-2024: methods and interpretation",
            "format": "html",
            "expected_markers": ["1997", "2024", "TFP"],
            "rights": "Federal government article; cite BEA and its authors.",
        }
    )
    sources.extend(
        [
            {
                "id": "census_construction_methods",
                "file": "census_construction_methods.html",
                "url": "https://www.census.gov/construction/nrc/data/time.html",
                "publisher": "U.S. Census Bureau",
                "title": "Construction duration: population and month conventions",
                "format": "html",
                "expected_markers": ["permit-issuing", "1.5 months", "2.5 months"],
                "rights": "Federal government methods; cite Census.",
            },
            {
                "id": "census_construction_time",
                "file": "census_construction_time.xlsx",
                "url": "https://www.census.gov/construction/nrc/xls/avg_starttocomp_cust.xlsx",
                "documentation_url": "https://www.census.gov/construction/nrc/data/time.html",
                "publisher": "U.S. Census Bureau and Department of Housing and Urban Development",
                "title": "Survey of Construction: average start-to-completion months, all regions",
                "format": "xlsx",
                "rights": "Federal government data; cite Census and HUD.",
            },
            {
                "id": "fred_computer_prices",
                "file": "fred_computer_prices.html",
                "url": "https://fred.stlouisfed.org/data/B935RG3A086NBEA.txt",
                "publisher": "U.S. Bureau of Economic Analysis, distributed by FRED",
                "title": "Private fixed investment: computers/peripherals, price index",
                "format": "html",
                "expected_markers": ["B935RG3A086NBEA", "Annual", "2017=100"],
                "rights": "Federal government data; cite BEA and FRED.",
            },
        ]
    )
    for start in range(1964, 2026, 10):
        end = min(start + 9, 2025)
        sources.append(
            {
                "id": f"bls_airfares_{start}_{end}",
                "file": f"bls_airfares_{start}_{end}.json",
                "url": "https://api.bls.gov/publicAPI/v2/timeseries/data/",
                "request_json": {
                    "seriesid": ["CUUR0000SETG01"],
                    "startyear": str(start),
                    "endyear": str(end),
                    "annualaverage": True,
                },
                "publisher": "U.S. Bureau of Labor Statistics",
                "title": "Airline fares CPI-U, U.S. city average, NSA; published M13 annuals",
                "documentation_url": "https://www.bls.gov/cpi/factsheets/airline-fares.htm",
                "format": "json",
                "rights": "Federal government data; cite BLS.",
            }
        )
    from .frontier_sources import source_requests as frontier_requests
    from .holistic_sources import source_requests as holistic_requests
    from .tech_sources import source_requests as tech_requests

    return sources + holistic_requests() + frontier_requests() + tech_requests()


def extract_workbook(data: bytes, source: dict) -> bytes:
    from openpyxl import load_workbook

    book = load_workbook(BytesIO(data), read_only=True, data_only=True)
    try:
        sheets = {}
        for name in source["capture_sheets"]:
            sheet = book[name]
            sheets[name] = {
                "rows": [list(row) for row in sheet.iter_rows(values_only=True)],
                "max_row": sheet.max_row,
                "max_column": sheet.max_column,
            }
        payload = {
            "capture_format": "complete-sheet-values-v1",
            "upstream_sha256": hashlib.sha256(data).hexdigest(),
            "upstream_bytes": len(data),
            "available_sheet_names": book.sheetnames,
            "sheets": sheets,
        }
    finally:
        book.close()
    return (
        json.dumps(payload, indent=2, allow_nan=False, default=lambda value: value.isoformat())
        + "\n"
    ).encode()


def validate_download(source: dict, data: bytes) -> None:
    if source["format"] == "workbook_sheet_extract":
        payload = json.loads(data)
        if payload["capture_format"] != "complete-sheet-values-v1":
            raise ValueError("Unsupported source-sheet capture")
        if set(payload["sheets"]) != set(source["capture_sheets"]):
            raise ValueError("Incomplete Berkeley Lab source-sheet capture")
        for name, sheet in payload["sheets"].items():
            if len(sheet["rows"]) != sheet["max_row"] or any(
                len(row) != sheet["max_column"] for row in sheet["rows"]
            ):
                raise ValueError(f"{name}: incomplete source rows or columns")
    elif source["format"] == "clinical_trial_json":
        payload = json.loads(data)
        identity = payload.get("protocolSection", {}).get("identificationModule", {})
        if identity.get("nctId") != source["trial_id"] or not payload.get("resultsSection"):
            raise ValueError(f"{source['id']}: missing trial identity or full results")
    elif source["format"] == "naep_json":
        payload = json.loads(data)
        rows = payload.get("result")
        if payload.get("status") != 200 or not isinstance(rows, list) or not rows:
            raise ValueError(f"{source['id']}: unsuccessful or empty NAEP query")
        q = source["query"]
        if any(
            row.get("subject") != q["subject"]
            or row.get("grade") != 4
            or row.get("jurisdiction") != "NT"
            or row.get("variable") != "TOTAL"
            or row.get("scale") != q["subscale"]
            or row.get("stattype", row.get("statType")) != q["stattype"]
            for row in rows
        ):
            raise ValueError(f"{source['id']}: NAEP population/query mismatch")
        years = {int(year[:4]) for year in q["Year"].split(",")}
        if q["type"] == "data" and (
            {row["year"] for row in rows} != years or len(rows) != len(years)
        ):
            raise ValueError(f"{source['id']}: incomplete NAEP assessment-year response")
        if q["type"] == "sigacrossyear":
            pairs = {(a, b) for a in years for b in years if a != b}
            if (
                len(rows) != len(pairs)
                or {(row["focalYear"], row["targetYear"]) for row in rows} != pairs
            ):
                raise ValueError(f"{source['id']}: incomplete NAEP paired-year response")
    elif source["format"] == "owid_indicator_metadata":
        payload = json.loads(data)
        if payload.get("nonRedistributable") is not False or not payload.get("origins"):
            raise ValueError(f"{source['id']}: missing redistribution/provenance declaration")
    elif source["format"] == "csv_columns":
        import csv
        from io import StringIO

        reader = csv.reader(StringIO(data.decode("utf-8-sig")))
        header = next(reader, [])
        if not set(source["required_columns"]) <= set(header) or next(reader, None) is None:
            raise ValueError(f"{source['id']}: missing required columns or rows")
    elif source["format"] == "owid_metadata":
        payload = json.loads(data)
        if not isinstance(payload.get("columns"), dict) or not payload.get("chart"):
            raise ValueError(f"{source['id']}: missing provider definitions")
    elif source["format"] == "owid_csv":
        import csv
        from io import StringIO

        reader = csv.DictReader(StringIO(data.decode("utf-8-sig")))
        if not {"Entity", "Code", "Year", source["value_column"]} <= set(reader.fieldnames or []):
            raise ValueError(f"{source['id']}: incomplete provider CSV schema")
        codes = {row["Code"] for row in reader}
        if not {"USA", "GBR", "DEU", "FRA", "JPN", "KOR"} <= codes:
            raise ValueError(f"{source['id']}: lost required peer coverage")
    elif source["format"] == "html":
        html = data.decode("utf-8-sig")
        if any(marker not in html for marker in source["expected_markers"]):
            raise ValueError(f"{source['id']}: missing required source-page markers")
    elif source["format"] == "json":
        payload = json.loads(data)
        if payload.get("status") != "REQUEST_SUCCEEDED" or payload.get("message"):
            raise ValueError(f"{source['id']}: BLS rejected or modified request: {payload}")
        series = payload.get("Results", {}).get("series", [])
        expected = set(source["request_json"]["seriesid"])
        if {item["seriesID"] for item in series} != expected:
            raise ValueError(f"{source['id']}: missing BLS series")
        start = int(source["request_json"]["startyear"])
        end = int(source["request_json"]["endyear"])
        for item in series:
            if not item.get("data"):
                raise ValueError(f"{source['id']}: empty BLS series")
            if any(not start <= int(row["year"]) <= end for row in item["data"]):
                raise ValueError(f"{source['id']}: BLS returned years outside request")
    elif source["format"] == "csv":
        if not data.decode("utf-8-sig").startswith('"MSN","YYYYMM","Value"'):
            raise ValueError(f"{source['id']}: unexpected EIA CSV header")
    elif source["format"] == "xlsx":
        if not data.startswith(b"PK\x03\x04"):
            raise ValueError(f"{source['id']}: expected an Excel .xlsx workbook")
    elif source["format"] == "pdf":
        if not data.startswith(b"%PDF-"):
            raise ValueError(f"{source['id']}: expected a PDF table with footnotes")
    elif not data.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):
        raise ValueError(f"{source['id']}: expected an Excel .xls workbook")


def fetch(root: Path = ROOT, *, refresh: bool = False, end_year: int | None = None) -> None:
    raw = root / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest_path = raw / "manifest.json"
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    entries = {item["id"]: item for item in previous.get("sources", [])}
    end_year = end_year or datetime.now(UTC).year
    requests = source_requests(end_year)
    active_ids = {source["id"] for source in requests}
    entries = {key: value for key, value in entries.items() if key in active_ids}
    with tempfile.TemporaryDirectory(prefix="raw-stage-", dir=root / "data") as folder:
        staged = Path(folder)
        for source in requests:
            target = raw / source["file"]
            if target.exists() and not refresh:
                entry = entries.get(source["id"])
                if not entry or sha256(target) != entry["sha256"]:
                    raise ValueError(
                        f"{target}: untracked or changed raw source; inspect before refreshing"
                    )
                archived_request = entry.get("request_sha256") or request_sha256(entry)
                if archived_request != request_sha256(source):
                    raise ValueError(f"{source['id']}: request changed; review and refresh")
                validate_download(source, target.read_bytes())
                entries[source["id"]] = {**entry, **source, "request_sha256": archived_request}
                print(f"Verified cached {source['file']}", flush=True)
                continue
            data, response_metadata = retrieve(source, root, refresh=refresh)
            if source["format"] == "workbook_sheet_extract":
                data = extract_workbook(data, source)
            validate_download(source, data)
            candidate = staged / source["file"]
            candidate.write_bytes(data)
            entries[source["id"]] = {
                **source,
                **response_metadata,
                "bytes": len(data),
                "sha256": sha256(candidate),
            }
            print(f"Staged {source['file']}: {len(data):,} bytes", flush=True)
        candidate_manifest = staged / "manifest.json"
        candidate_manifest.write_text(
            json.dumps(
                {
                    "request_end_year": end_year,
                    "sources": sorted(entries.values(), key=lambda item: item["id"]),
                },
                indent=2,
            )
            + "\n"
        )
        for source in requests:
            candidate = staged / source["file"]
            if candidate.exists():
                candidate.replace(raw / source["file"])
        candidate_manifest.replace(manifest_path)


def verify_raw(root: Path = ROOT) -> list[dict]:
    raw = root / "data" / "raw"
    manifest = json.loads((raw / "manifest.json").read_text())
    sources = manifest["sources"]
    if "request_end_year" in manifest:
        expected = {item["id"]: item for item in source_requests(manifest["request_end_year"])}
        if len(sources) != len(expected) or {item["id"] for item in sources} != set(expected):
            raise ValueError("Raw source manifest has incomplete requested coverage")
        if any(item["request_sha256"] != request_sha256(expected[item["id"]]) for item in sources):
            raise ValueError("Declared source request changed; inspect and fetch before rebuilding")
    for source in sources:
        path = raw / source["file"]
        if sha256(path) != source["sha256"] or path.stat().st_size != source["bytes"]:
            raise ValueError(f"{path}: source checksum or size mismatch")
        validate_download(source, path.read_bytes())
        if source["format"] == "workbook_sheet_extract":
            payload = json.loads(path.read_text())
            if (
                payload["upstream_sha256"] != source["upstream_sha256"]
                or payload["upstream_bytes"] != source["upstream_bytes"]
            ):
                raise ValueError(f"{path}: upstream workbook provenance mismatch")
    return sources
