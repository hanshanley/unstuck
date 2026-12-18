import csv
import hashlib
import json

import pytest
from openpyxl import Workbook

from unstuck import sources
from unstuck.holistic_data import PEERS, farm_productivity, household_tables, peer_series


def fred_file(path, series, units, observations):
    rows = "".join(
        f"<tr><td>{year}-01-01</td><td>{value}</td></tr>" for year, value in observations
    )
    path.write_text(
        f"<p>{series} Annual R-CPI-U-RS (pre-2000)</p>"
        f"<table><tr><th>Units</th><td>{units}</td></tr></table>"
        '<table id="data-table-observations"><tr><th>DATE</th><th>VALUE</th></tr>'
        + rows
        + "</table>"
    )


def test_affordability_uses_same_year_nominal_money_not_real_income(tmp_path):
    fred_file(
        tmp_path / "fred_median_household_income.html",
        "MEHOINUSA672N",
        "2025 C-CPI-U Dollars",
        [(2019, 20000), (2025, 25000)],
    )
    fred_file(
        tmp_path / "fred_nominal_household_income.html",
        "MEHOINUSA646N",
        "Current Dollars",
        [(2019, 10000), (2025, 25000)],
    )
    fred_file(tmp_path / "fred_household_gini.html", "GINIALLRH", "Ratio", [(2025, 0.4)])
    tables = household_tables(
        tmp_path,
        [
            {"year": 2019, "series_id": "ESRCUUS", "nominal_cents_per_kwh": 10},
            {"year": 2025, "series_id": "ESRCUUS", "nominal_cents_per_kwh": 20},
        ],
    )
    rows = tables["electricity_affordability_benchmark"][0]
    assert [row["fixed_usage_cost_share_of_median_income_pct"] for row in rows] == [10, 8]
    assert all(row["benchmark_annual_kwh"] == 10000 for row in rows)


@pytest.mark.parametrize("bad_tfp", [False, True])
def test_farm_accounting_is_checked_in_published_index_units(tmp_path, bad_tfp):
    book = Workbook()
    sheet = book.active
    sheet.title = "productivity"
    for row in [
        ["Farm account"],
        [
            "Year",
            "Total agricultural output",
            "Total agricultural inputs",
            "Total factor productivity (TFP)",
            "Labor inputs: total",
        ],
    ]:
        sheet.append(row)
    for year in range(1948, 2024):
        values = (
            [0.4, 1, 0.4, 3]
            if year == 1948
            else ([1.1, 1, 1.2 if bad_tfp else 1.1, 0.8] if year == 2023 else [1, 1, 1, 1])
        )
        sheet.append([year, *values])
    sheet.append(["Note: Index (2015 = 1)"])
    path = tmp_path / "farm.xlsx"
    book.save(path)
    if bad_tfp:
        with pytest.raises(ValueError, match="source identity"):
            farm_productivity(path)
    else:
        rows, check = farm_productivity(path)
        assert rows[-1]["tfp_index"] == 1.1 and check["checked_equations"] == 76


def test_peer_life_excludes_other_historical_sources_and_projection_years(tmp_path):
    metadata = {
        "columns": {
            "Period life expectancy at birth": {
                "descriptionProcessing": "From 1950 onwards, we use the United Nations "
                "World Population Prospects (2024)",
                "unit": "years",
            }
        }
    }
    (tmp_path / "owid_peer_life.metadata.json").write_text(json.dumps(metadata))
    with (tmp_path / "owid_peer_life.csv").open("w", newline="") as h:
        writer = csv.writer(h)
        writer.writerow(["Entity", "Code", "Year", "Life expectancy"])
        for code in PEERS:
            for year in range(1949, 2025):
                writer.writerow([code, code, year, 70])
    rows = peer_series(tmp_path, "owid_peer_life")
    assert {row["year"] for row in rows} == set(range(1950, 2024))
    assert {row["country_code"] for row in rows} == PEERS


def test_peer_gdp_rejects_current_price_ppp_substitution(tmp_path):
    (tmp_path / "owid_peer_gdp.metadata.json").write_text(
        json.dumps(
            {
                "columns": {
                    "GDP per capita, PPP (constant 2021 international $)": {
                        "unit": "current international-$"
                    }
                }
            }
        )
    )
    with pytest.raises(ValueError, match="price/PPP basis"):
        peer_series(tmp_path, "owid_peer_gdp")


def fake_sources():
    return [
        {
            "id": name,
            "file": name + ".html",
            "url": "https://example.test/" + name,
            "format": "html",
            "expected_markers": ["MARKER"],
        }
        for name in ["a", "b"]
    ]


def test_failed_refresh_does_not_promote_any_source_or_manifest(tmp_path, monkeypatch):
    requests = fake_sources()
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    entries = []
    for item in requests:
        data = b"MARKER old"
        (raw / item["file"]).write_bytes(data)
        entries.append(
            {
                **item,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "request_sha256": sources.request_sha256(item),
            }
        )
    manifest = json.dumps({"request_end_year": 2026, "sources": entries})
    (raw / "manifest.json").write_text(manifest)
    monkeypatch.setattr(sources, "source_requests", lambda year: requests)

    def retrieve(item, root, **kwargs):
        if item["id"] == "b":
            raise OSError("provider outage")
        return b"MARKER new", {"request_sha256": sources.request_sha256(item)}

    monkeypatch.setattr(sources, "retrieve", retrieve)
    with pytest.raises(OSError, match="provider outage"):
        sources.fetch(tmp_path, refresh=True)
    assert (raw / "a.html").read_bytes() == b"MARKER old"
    assert (raw / "manifest.json").read_text() == manifest


def test_changed_request_cannot_reattribute_legacy_cached_bytes(tmp_path, monkeypatch):
    requests = fake_sources()[:1]
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    old = {
        **requests[0],
        "url": "https://example.test/old",
        "bytes": 10,
        "sha256": hashlib.sha256(b"MARKER old").hexdigest(),
    }
    (raw / "a.html").write_bytes(b"MARKER old")
    (raw / "manifest.json").write_text(json.dumps({"sources": [old]}))
    monkeypatch.setattr(sources, "source_requests", lambda year: requests)
    with pytest.raises(ValueError, match="request changed"):
        sources.fetch(tmp_path)


def test_raw_verification_rejects_incomplete_active_source_coverage(tmp_path, monkeypatch):
    raw = tmp_path / "data/raw"
    raw.mkdir(parents=True)
    (raw / "manifest.json").write_text(json.dumps({"request_end_year": 2026, "sources": []}))
    monkeypatch.setattr(sources, "source_requests", lambda year: fake_sources())
    with pytest.raises(ValueError, match="incomplete requested coverage"):
        sources.verify_raw(tmp_path)
