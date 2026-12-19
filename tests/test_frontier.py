"""Tests for the second round of critique responses."""

import csv
import hashlib
import math
from pathlib import Path

import pytest

from unstuck.frontier_analysis import launch_analysis, pip_analysis, quasi_poisson_ratio
from unstuck.frontier_data import census_income_with_error, fda_approvals
from unstuck.preregistration import era_contrast

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
REGISTERED_SHA256 = "385c8367b6e2dbc60d3edf818bbe40b6c3d3d0ddcdf8c13c2b1f244856082111"


def test_registration_is_frozen():
    digest = hashlib.sha256((ROOT / "research/preregistration.toml").read_bytes()).hexdigest()
    assert digest == REGISTERED_SHA256, "Append a dated amendment instead of editing"


def test_census_method_overlaps_reproduce_published_effects():
    rows, bridges = census_income_with_error(RAW / "census_p60_table2.xlsx")
    effects = {b["overlap_year"]: b["method_effect_pct"] for b in bridges}
    assert effects[2017] == pytest.approx(-0.38, abs=0.01)
    assert effects[2013] == pytest.approx(3.17, abs=0.01)
    vintages = {(r["year"], r["method_vintage"]) for r in rows}
    assert (2019, "current") in vintages and (2011, "legacy_questions") in vintages
    assert all(r["standard_error_usd"] == pytest.approx(r["moe90_usd"] / 1.645) for r in rows)


def test_fda_series_keeps_definition_periods_and_flagged_cells():
    rows = {r["year"]: r for r in fda_approvals(RAW / "fda_nda_summary.html")}
    assert rows[1939]["new_molecular_entities"] is None
    assert rows[2004]["new_molecular_entities"] == 36
    assert "biologics" in rows[2004]["comparability_period"]
    assert rows[2003]["comparability_period"] != rows[2004]["comparability_period"]
    assert rows[1950]["comparability_period"] != rows[1951]["comparability_period"]


def test_quasi_poisson_inflates_uncertainty_for_overdispersed_counts():
    steady = quasi_poisson_ratio([20] * 10, [10] * 10)
    noisy = quasi_poisson_ratio([5, 35] * 5, [2, 18] * 5)
    assert steady["rate_ratio"] == noisy["rate_ratio"] == pytest.approx(2)
    assert steady["dispersion"] == 1.0 and noisy["dispersion"] > 1
    assert noisy["ci95_high"] - noisy["ci95_low"] > steady["ci95_high"] - steady["ci95_low"]


def write(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def test_peer_income_excludes_rather_than_bridges_a_spell_break(tmp_path):
    rows = []
    for code, spells in [("USA", (1, 1)), ("KOR", (0, 1))]:
        for year, spell, value in [(2012, spells[0], 50.0), (2019, spells[1], 60.0)]:
            rows.append(
                {
                    "country_code": code,
                    "country": code,
                    "year": year,
                    "comparability_spell": spell,
                    "median_per_day_ppp2021": value,
                }
            )
    write(tmp_path / "peer_median_income_pip.csv", rows)
    result, _ = pip_analysis(tmp_path)
    assert result["excluded"] == ["KOR"] and result["compared"] == 1
    assert result["us_growth"] == pytest.approx(100 * ((60 / 50) ** (1 / 7) - 1))


def test_launch_frontier_reports_the_longest_stall(tmp_path):
    rows = [
        {
            "vehicle": v,
            "first_successful_launch_year": y,
            "usd_2021_per_kg_leo": c,
            "vehicle_class": "Heavy",
        }
        for v, y, c in [
            ("A", 1960, 9000),
            ("B", 1967, 5000),
            ("C", 1990, 7000),
            ("D", 2010, 2500),
            ("E", 2018, 1500),
        ]
    ]
    write(tmp_path / "launch_cost_vehicles.csv", rows)
    result = launch_analysis(tmp_path)
    assert [p["vehicle"] for p in result["frontier"]] == ["A", "B", "D", "E"]
    assert (result["longest_stall_years"], result["stall_from_vehicle"]) == (43, "B")


def test_registered_pace_test_needs_its_rules_not_a_point_estimate():
    spec = {"id": "lp", "change": "log", "direction": 1, "breaks": []}
    values, level = {}, 100.0
    for year in range(1947, 2031):
        rate = (3 if year <= 1973 else 1) + 0.3 * math.sin(year)
        values[year] = level = level * math.exp(rate / 100)
    hypothesis = {"id": "H", "reference": [1947, 1973], "window": [2025, 2030]}
    assert era_contrast(values, spec, hypothesis)["verdict"] == "confirmed"
    for year in range(2026, 2031):
        values[year] = values[year - 1] * math.exp(0.0295 + 0.0005 * math.sin(year))
    assert era_contrast(values, spec, hypothesis)["verdict"] == "rejected"
