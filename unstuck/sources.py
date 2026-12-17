"""Download complete public-source vintages and preserve their provenance."""

from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER_AGENT = "UnstuckResearch/0.1 (https://github.com/hanshanley/unstuck)"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    return sources


def validate_download(source: dict, data: bytes) -> None:
    if source["format"] == "json":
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
    for source in requests:
        target = raw / source["file"]
        if target.exists() and not refresh:
            entry = entries.get(source["id"])
            if not entry or sha256(target) != entry["sha256"]:
                raise ValueError(
                    f"{target}: untracked or changed raw source; inspect before refreshing"
                )
            validate_download(source, target.read_bytes())
            entries[source["id"]] = {**entry, **source}
            print(f"Verified cached {source['file']}", flush=True)
            continue
        body = json.dumps(source["request_json"]).encode() if "request_json" in source else None
        headers = {"User-Agent": USER_AGENT}
        if body:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(source["url"], data=body, headers=headers)
        with urllib.request.urlopen(request, timeout=90) as response:
            data = response.read()
            response_metadata = {
                "resolved_url": response.url,
                "content_type": response.headers.get("Content-Type"),
                "last_modified": response.headers.get("Last-Modified"),
            }
        validate_download(source, data)
        target.write_bytes(data)
        entries[source["id"]] = {
            **source,
            **response_metadata,
            "retrieved_at_utc": datetime.now(UTC).isoformat(),
            "bytes": len(data),
            "sha256": sha256(target),
        }
        manifest_path.write_text(
            json.dumps({"sources": sorted(entries.values(), key=lambda item: item["id"])}, indent=2)
            + "\n"
        )
        print(f"Downloaded {source['file']}: {len(data):,} bytes", flush=True)
    manifest_path.write_text(
        json.dumps({"sources": sorted(entries.values(), key=lambda item: item["id"])}, indent=2)
        + "\n"
    )


def verify_raw(root: Path = ROOT) -> list[dict]:
    raw = root / "data" / "raw"
    sources = json.loads((raw / "manifest.json").read_text())["sources"]
    for source in sources:
        path = raw / source["file"]
        if sha256(path) != source["sha256"] or path.stat().st_size != source["bytes"]:
            raise ValueError(f"{path}: source checksum or size mismatch")
        validate_download(source, path.read_bytes())
    return sources
