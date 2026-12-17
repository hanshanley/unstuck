import json

import pytest
from openpyxl import Workbook

from unstuck.outcome_data import airline_fares, construction_time


def test_construction_uses_published_total_not_subgroup_mean_or_rse(tmp_path):
    book = Workbook()
    sheet = book.active
    sheet.title = "United States"
    for row in [
        ["Average Length of Time from Start to Completion - United States"],
        ["Average Number of Months"],
        [],
        ["Annual Data"],
        ["Year", "Buildings with 1 unit"],
        [None, "Total 1", "Built for sale", "Contractor", "Owner"],
        ["2011", 6.6, 5.4, 7.7, 10.8],
        ["2025", None, 6.1, 10.5, 12.8],
        ["RSE", 3],
        ["1 Includes units built for rent (not shown separately)."],
    ]:
        sheet.append(row)
    path = tmp_path / "construction.xlsx"
    book.save(path)
    rows = construction_time(path)
    assert [row["year"] for row in rows] == [2011, 2025]
    assert [row["mean_months_start_to_completion"] for row in rows] == [6.6, None]
    assert rows[0]["includes_built_for_rent"] is True


def fare_input(tmp_path):
    records = [
        {"year": str(year), "period": period, "value": value, "footnotes": notes}
        for year, period, value, notes in [
            (2011, "M13", "100", [{}]),
            (2011, "M06", "50", [{}]),
            (2024, "M13", "95", [{}]),
            (2025, "M13", "90", [{}]),
            (2025, "M01", "80", [{}]),
            (2025, "M10", "-", [{"text": "Data unavailable due to lapse in appropriations"}]),
        ]
    ]
    (tmp_path / "fares.json").write_text(
        json.dumps(
            {
                "Results": {"series": [{"seriesID": "CUUR0000SETG01", "data": records}]},
            }
        )
    )
    sources = [{"id": "bls_airfares_test", "file": "fares.json"}]
    cpi = [
        {"year": 2011, "index_1982_84_100": 100, "source_id": "cpi"},
        {
            "year": 2025,
            "index_1982_84_100": 200,
            "source_id": "cpi",
            "available_monthly_observations": 11,
            "unavailable_months": "10",
        },
    ]
    return sources, cpi


def test_fares_use_published_m13_not_available_monthly_mean(tmp_path):
    sources, cpi = fare_input(tmp_path)
    latest = airline_fares(tmp_path, sources, cpi)[-1]
    assert latest["published_airfare_cpi_1982_84_100"] == 90
    assert latest["relative_fare_price_2011_100"] == 45
    assert latest["fare_available_monthly_observations"] == 1
    assert "10" in latest["fare_unavailable_months"].split(";")
    assert "appropriations" in latest["fare_monthly_coverage_notes"]
    assert latest["cpi_available_monthly_observations"] == 11


def test_fares_preserve_missing_same_year_deflator(tmp_path):
    sources, cpi = fare_input(tmp_path)
    missing = airline_fares(tmp_path, sources, cpi)[1]
    assert missing["year"] == 2024
    assert missing["published_airfare_cpi_1982_84_100"] == 95
    assert missing["relative_fare_price_2011_100"] is None


def test_fares_reject_unobserved_baseline(tmp_path):
    sources, cpi = fare_input(tmp_path)
    cpi[0]["index_1982_84_100"] = None
    with pytest.raises(ValueError, match="baseline must be observed and positive"):
        airline_fares(tmp_path, sources, cpi)
