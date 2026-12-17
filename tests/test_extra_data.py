import hashlib
import json
from pathlib import Path

import pytest

from unstuck.extra_data import cancer_mortality, solar_costs, total_factor_productivity
from unstuck.sources import retrieve


@pytest.mark.parametrize("observed,expected", [("123.4", 123.4), ("-", None)])
def test_cancer_parser_uses_observations_not_modeled_or_headline_estimates(observed, expected):
    html = f"""<p>Estimated deaths in 2026: 999999</p>
    <p>All Races, Both Sexes. Rates are Age-Adjusted.</p>
    <table id="scrapeTable_01"><tr><th>Year</th><th colspan="2">Incidence</th>
    <th colspan="2">Death Rate &mdash; U.S.</th></tr>
    <tr><th>Observed</th><th>Modeled Trend</th><th>Observed</th><th>Modeled Trend</th></tr>
    <tr><td>2024</td><td>400</td><td>401</td><td>{observed}</td><td>999</td></tr></table>"""
    row = cancer_mortality(html)[0]
    assert row["year"] == 2024
    assert row["observed_deaths_per_100k"] == expected
    assert row["publisher_modeled_rate_not_used"] == 999


def test_cancer_parser_rejects_an_unverified_population_definition():
    with pytest.raises(ValueError, match="population or age-adjustment"):
        cancer_mortality("<p>Males only; crude rates.</p>")


def solar_fixture(path: Path) -> dict:
    units, header, values = [[None] * 17 for _ in range(3)]
    units[0], units[10] = "Installed Costs 2025 $/WAC", "Installed Costs 2025 $/WDC"
    header[0] = header[10] = "Solar COD"
    header[3] = header[13] = "All Capacity-Weighted Mean"
    values[:7] = [2025, 2, 100, 3, 3.1, 2, 4]
    values[10:] = [2025, 1, 120, 2.5, 2.6, 2.1, 3.1]
    payload = {
        "sheets": {
            "CapEx Trend (PV-only)": {"rows": [units, header, values]},
            "LCOE Trend (PV only)": {
                "rows": [
                    ["Commercial Operation Date", "Count", "MW", "without Tax Credits"],
                    [2025, 2, 100, 60, 40],
                    [None, 2, 100, None, None],
                ]
            },
        }
    }
    path.write_text(json.dumps(payload))
    return payload


def test_solar_ac_and_dc_units_and_different_samples_are_not_conflated(tmp_path: Path):
    path = tmp_path / "solar.json"
    solar_fixture(path)
    rows, lcoe = solar_costs(path)
    assert rows[0]["weighted_mean_usd_per_w_ac"] == 3
    assert rows[0]["weighted_mean_usd_per_w_dc"] == 2.5
    assert (rows[0]["sample_projects_ac"], rows[0]["sample_projects_dc"]) == (2, 1)
    assert rows[0]["source_preliminary"] is True
    assert lcoe[0]["estimated_lcoe_without_itc_ptc_usd_per_mwh"] == 60


def test_solar_parser_rejects_relabelled_watt_basis(tmp_path: Path):
    path = tmp_path / "solar.json"
    payload = solar_fixture(path)
    payload["sheets"]["CapEx Trend (PV-only)"]["rows"][0][0] = "Installed Costs 2025 $/WDC"
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="AC/DC cost units"):
        solar_costs(path)


def test_tfp_crosscheck_rejects_a_different_source_vintage(tmp_path: Path):
    (tmp_path / "fred_tfp_history.html").write_text(
        "MFPNFBS Index 2017=100 Not Seasonally Adjusted Annual"
        '<table id="data-table-observations"><tr><th>DATE</th><th>VALUE</th></tr>'
        "<tr><th>2025-01-01</th><td>108.8</td></tr></table>"
    )
    payload = {
        "Results": {
            "series": [
                {
                    "seriesID": "MPU4910012",
                    "data": [
                        {"year": "2025", "period": "A01", "value": "109.0"},
                    ],
                }
            ]
        }
    }
    (tmp_path / "bls.json").write_text(json.dumps(payload))
    with pytest.raises(ValueError, match="disagrees with direct BLS"):
        total_factor_productivity(tmp_path, [{"id": "bls_tfp_test", "file": "bls.json"}])


def test_download_cache_rejects_modified_bytes_without_contacting_network(tmp_path, monkeypatch):
    cache = tmp_path / "data" / "cache"
    cache.mkdir(parents=True)
    (cache / "test.bin").write_bytes(b"changed")
    query = {"url": "https://example.invalid/source", "body": None}
    (cache / "test.json").write_text(
        json.dumps(
            {
                "request_sha256": hashlib.sha256(
                    json.dumps(query, sort_keys=True).encode()
                ).hexdigest(),
                "upstream_sha256": hashlib.sha256(b"original").hexdigest(),
            }
        )
    )
    monkeypatch.setattr(
        "urllib.request.urlopen", lambda *args, **kwargs: pytest.fail("Network used")
    )
    with pytest.raises(ValueError, match="changed cache"):
        retrieve({"id": "test", "url": query["url"]}, tmp_path)
