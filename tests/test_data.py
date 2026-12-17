import json
from pathlib import Path

import pytest

from unstuck.data import generation_mix, number, parse_bls, parse_eia, real_residential_prices
from unstuck.sources import validate_download


def test_bls_silent_truncation_is_rejected():
    payload = {"status": "REQUEST_SUCCEEDED", "message": ["Year range has been reduced"]}
    with pytest.raises(ValueError, match="modified request"):
        validate_download({"format": "json", "id": "test"}, json.dumps(payload).encode())


def test_bls_index_annual_and_incomplete_quarters_stay_distinct(tmp_path: Path):
    source = {"id": "bls_test", "file": "bls.json"}
    records = [
        {"year": "2025", "period": "Q05", "value": "118.434", "footnotes": [{}]},
        {"year": "2026", "period": "Q01", "value": "120.0", "footnotes": [{}]},
    ]
    payload = {"Results": {"series": [{"seriesID": "PRS85006093", "data": records}]}}
    (tmp_path / "bls.json").write_text(json.dumps(payload))
    annual, quarterly, _ = parse_bls(tmp_path, [source])
    assert [row["year"] for row in annual] == [2025]
    assert quarterly[0]["period"] == "2026-Q1"
    assert annual[0]["index_2017_100"] == 118.434


def test_duplicate_bls_observations_are_rejected(tmp_path: Path):
    item = {"year": "2025", "period": "Q05", "value": "100", "footnotes": [{}]}
    payload = {"Results": {"series": [{"seriesID": "PRS85006093", "data": [item, item]}]}}
    (tmp_path / "bls.json").write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="Duplicate"):
        parse_bls(tmp_path, [{"id": "bls_test", "file": "bls.json"}])


def test_eia_annual_periods_and_unavailable_values(tmp_path: Path):
    path = tmp_path / "eia.csv"
    path.write_text(
        "MSN,YYYYMM,Value,Description,Unit\n"
        "SOETPUS,202501,10,Solar,Million Kilowatthours\n"
        "SOETPUS,202513,Not Available,Solar,Million Kilowatthours\n"
        "WYETPUS,202513,0,Wind,Million Kilowatthours\n"
    )
    rows = parse_eia(
        path, field="generation_gwh", expected_unit="Million Kilowatthours", source_id="test"
    )
    assert len(rows) == 2
    assert rows[0]["generation_gwh"] is None
    assert rows[1]["generation_gwh"] == 0


def test_generation_share_uses_matching_observed_denominator():
    values = {"ELETPUS": 200, "WYETPUS": 20, "SOETPUS": 10}
    rows = [
        {"year": 2025, "series_id": series, "generation_gwh": value}
        for series, value in values.items()
    ]
    assert generation_mix(rows)[0]["wind_solar_share_pct"] == 15
    rows[-1]["generation_gwh"] = None
    assert generation_mix(rows)[0]["wind_solar_share_pct"] is None


def test_real_prices_preserve_missing_deflators_and_use_common_base():
    prices = [
        {"year": year, "series_id": "ESRCUUS", "nominal_cents_per_kwh": value, "source_id": "eia"}
        for year, value in [(2010, 10), (2011, 11), (2025, 20)]
    ]
    cpi = [
        {"year": year, "index_1982_84_100": value, "source_id": "bls"}
        for year, value in [(2010, 100), (2025, 200)]
    ]
    rows = real_residential_prices(prices, cpi)
    assert [row["real_cents_per_kwh"] for row in rows] == [20, None, 20]
    assert all(row["real_base_year"] == 2025 for row in rows)


def test_nonfinite_data_are_not_treated_as_observations():
    with pytest.raises(ValueError, match="Non-finite"):
        number("nan")
