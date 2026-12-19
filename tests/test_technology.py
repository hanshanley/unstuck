"""Tests for the technology frontier panel."""

import math
from pathlib import Path

import pytest

from unstuck.tech_analysis import contrast_table, era_table, era_trend
from unstuck.tech_charts import pace
from unstuck.tech_data import corn_yield, fossil_heat_rate, registry, vehicle_fuel_economy

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"


def growth(start: int, stop: int, rate: float, base: float = 100.0) -> list[tuple[int, float]]:
    return [(y, base * math.exp(rate * (y - start))) for y in range(start, stop + 1)]


def test_trend_rate_is_signed_so_that_falling_prices_are_improvement():
    falling = growth(2000, 2010, -0.10)
    assert era_trend(falling, sign=-1)["rate"] == pytest.approx(10.0)
    assert era_trend(falling, sign=1)["rate"] == pytest.approx(-10.0)


def test_trend_needs_six_observations_but_still_reports_endpoint_rate():
    short = growth(2000, 2004, 0.05)
    record = era_trend(short, sign=1)
    assert record["rate"] is None and record["status"] == "too_few_observations"
    assert record["endpoint_rate"] == pytest.approx(5.0)


def test_acceleration_is_detected_and_a_constant_rate_is_not(monkeypatch):
    noise = [0.01 * (-1) ** y for y in range(1995, 2026)]

    def series(late_rate):
        values = []
        level = 0.0
        for i, year in enumerate(range(1995, 2026)):
            level += 0.05 if year <= 2011 else late_rate
            values.append((year, math.exp(level + noise[i])))
        return values

    specs = [
        {"id": "steady", "short": "Steady", "realm": "computing", "direction": "higher"},
        {"id": "faster", "short": "Faster", "realm": "computing", "direction": "higher"},
    ]
    points = {"steady": series(0.05), "faster": series(0.20)}
    contrasts = contrast_table(era_table(specs, points), specs)
    primary = {r["series"]: r for r in contrasts if r["family"] == "primary"}
    assert primary["faster"]["classification"] == "faster"
    assert primary["steady"]["classification"] == "no detectable change"
    assert primary["faster"]["endpoint_agrees"] is True
    postwar = {r["series"]: r for r in contrasts if r["family"] == "postwar"}
    assert postwar["faster"]["classification"] == "not testable"


def test_pace_text_switches_to_percent_for_slow_series():
    def spec(direction, early, late):
        return {
            "direction": direction,
            "eras": {"IT boom and aftermath": {"rate": early}, "Since the essay": {"rate": late}},
        }

    assert pace(spec("higher", 69.3147, 34.6574)) == "Doubled every 1.0 → 2.0 yrs"
    assert pace(spec("lower", 0.5, 0.8)) == "Fell 0.5% → 0.8% a year"


def test_registry_covers_both_realms_with_valid_directions():
    specs = registry(ROOT)
    assert {s["realm"] for s in specs} == {"computing", "beyond computing"}
    assert all(s["direction"] in {"higher", "lower"} for s in specs)


def test_derived_heat_rate_uses_one_definition_and_matches_eia_scale():
    rows = fossil_heat_rate(RAW / "eia_power_fuel.csv", RAW / "eia_power_generation.csv")
    years = [r["year"] for r in rows]
    assert years[0] == 1949 and years == list(range(1949, years[-1] + 1))
    assert 14_000 < rows[0]["heat_rate_btu_per_kwh"] < 16_000
    assert 8_000 < rows[-1]["heat_rate_btu_per_kwh"] < 10_000


def test_source_parsers_keep_full_history_and_flag_preliminary_values():
    corn = corn_yield(RAW / "usda_feed_grains.xlsx")
    assert corn[0]["year"] == 1866 and corn[-1]["preliminary"] is True
    assert not any(r.get("preliminary") for r in corn[:-1])
    cars = vehicle_fuel_economy(RAW / "epa_automotive_trends.pdf")
    assert cars[0] == {
        "year": 1975,
        "value": 13.1,
        "production_thousands": 10224.0,
        "preliminary": False,
    }
    assert cars[-1]["preliminary"] is True
