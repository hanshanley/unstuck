"""Analyses for the stagnation argument's own examples and household-income uncertainty."""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import stats
from statsmodels.regression.linear_model import OLS

from .analysis import read_table
from .data import write_csv
from .sources import sha256

Z95 = float(stats.norm.ppf(0.975))


def income_uncertainty(processed: Path) -> dict:
    rows = read_table(processed / "census_median_income_moe.csv")
    current = {int(r["year"]): r for r in rows if r["method_vintage"] == "current"}
    bridges = {
        int(r["overlap_year"]): float(r["method_effect_pct"])
        for r in read_table(processed / "census_income_method_bridges.csv")
    }
    latest = max(current)

    def contrast(start: int) -> dict:
        a, b = (current[y] for y in (start, latest))
        va, vb = float(a["median_income_2025_usd"]), float(b["median_income_2025_usd"])
        se = math.hypot(float(a["standard_error_usd"]), float(b["standard_error_usd"]))
        diff = vb - va
        return {
            "start_year": start,
            "end_year": latest,
            "start_median": va,
            "end_median": vb,
            "change_usd": diff,
            "change_pct": 100 * diff / va,
            "ci95_low_pct": 100 * (diff - Z95 * se) / va,
            "ci95_high_pct": 100 * (diff + Z95 * se) / va,
            "z": diff / se,
            "p_value": float(2 * stats.norm.sf(abs(diff / se))),
            "basis": "published 90% MOEs converted to SEs; independent samples assumed",
        }

    # Bridge the 2011 legacy-method estimate to current methods using Census's own overlaps.
    legacy_2011 = next(
        float(r["median_income_2025_usd"])
        for r in rows
        if int(r["year"]) == 2011 and r["method_vintage"] == "legacy_questions"
    )
    factor = (1 + bridges[2013] / 100) * (1 + bridges[2017] / 100)
    bridged = legacy_2011 * factor
    end = float(current[latest]["median_income_2025_usd"])
    return {
        "since_2019": contrast(2019),
        "since_2024": contrast(latest - 1),
        "bridge_factor_2011": factor,
        "bridged_2011_median": bridged,
        "bridged_change_2011_pct": 100 * (end / bridged - 1),
        "unbridged_change_2011_pct": 100 * (end / legacy_2011 - 1),
        "bridges": bridges,
        "latest_year": latest,
    }


def quasi_poisson_ratio(recent: list[int], prior: list[int]) -> dict:
    """Rate ratio of two count periods, Poisson SE inflated by Pearson dispersion."""
    rates = []
    pearson, df = 0.0, 0
    for counts in (recent, prior):
        mu = mean(counts)
        rates.append(mu)
        pearson += sum((c - mu) ** 2 / mu for c in counts)
        df += len(counts) - 1
    dispersion = max(1.0, pearson / df)
    se = math.sqrt(dispersion * (1 / sum(recent) + 1 / sum(prior)))
    ratio = rates[0] / rates[1]
    return {
        "recent_mean": rates[0],
        "prior_mean": rates[1],
        "rate_ratio": ratio,
        "ci95_low": ratio * math.exp(-Z95 * se),
        "ci95_high": ratio * math.exp(Z95 * se),
        "dispersion": dispersion,
    }


def fda_analysis(processed: Path) -> tuple[dict, list[dict]]:
    rows = read_table(processed / "fda_new_molecular_entities_annual.csv")
    counts = {
        int(r["year"]): int(r["new_molecular_entities"])
        for r in rows
        if r["new_molecular_entities"]
    }
    latest = max(counts)
    periods = [
        (1946, 1950, "Postwar, de Haen compilation"),
        (1951, 1962, "Before the 1962 efficacy amendments"),
        (1963, 1976, "After the 1962 amendments, fiscal years"),
        (1977, 2003, "Calendar years"),
        (2004, 2010, "Includes biologics, before 2011"),
        (2011, latest, "Includes biologics, since the essay"),
    ]
    table = [
        {
            "period": label,
            "start_year": a,
            "end_year": b,
            "mean_new_molecular_entities": mean(counts[y] for y in range(a, b + 1)),
            "years": b - a + 1,
        }
        for a, b, label in periods
    ]
    test = quasi_poisson_ratio(
        [counts[y] for y in range(2011, latest + 1)], [counts[y] for y in range(2004, 2011)]
    )
    return {
        "periods": table,
        "latest_year": latest,
        "latest_count": counts[latest],
        "within_definition_test": {**test, "recent": f"2011-{latest}", "prior": "2004-2010"},
    }, table


def launch_analysis(processed: Path) -> dict:
    rows = read_table(processed / "launch_cost_vehicles.csv")

    def cheapest(selected: list[dict]) -> dict:
        return min(selected, key=lambda r: float(r["usd_2021_per_kg_leo"]))

    years = [int(r["first_successful_launch_year"]) for r in rows]
    frontier, current = [], None
    for year in range(min(years), max(years) + 1):
        best = cheapest([r for r in rows if int(r["first_successful_launch_year"]) <= year])
        if best["vehicle"] != current:
            current = best["vehicle"]
            frontier.append(
                {
                    "year": year,
                    "vehicle": current,
                    "usd_2021_per_kg_leo": float(best["usd_2021_per_kg_leo"]),
                }
            )
    stalls = [(b["year"] - a["year"], a, b) for a, b in zip(frontier, frontier[1:], strict=False)]
    gap, start, end = max(stalls, key=lambda item: item[0])
    # The plateau starts at the first frontier vehicle within 10% of the cost that then stalled.
    plateau = next(
        p for p in frontier if p["usd_2021_per_kg_leo"] <= start["usd_2021_per_kg_leo"] * 1.1
    )
    before = cheapest([r for r in rows if int(r["first_successful_launch_year"]) < 2011])
    after = cheapest([r for r in rows if int(r["first_successful_launch_year"]) >= 2011])
    return {
        "frontier": frontier,
        "longest_stall_years": gap,
        "stall_from_vehicle": start["vehicle"],
        "stall_from_year": start["year"],
        "stall_cost": start["usd_2021_per_kg_leo"],
        "stall_to_vehicle": end["vehicle"],
        "stall_to_year": end["year"],
        "stall_to_cost": end["usd_2021_per_kg_leo"],
        "plateau_vehicle": plateau["vehicle"],
        "plateau_year": plateau["year"],
        "plateau_cost": plateau["usd_2021_per_kg_leo"],
        "post_stall_vehicles": [p["vehicle"] for p in frontier if p["year"] >= end["year"]],
        "pre_2011_cheapest": before["vehicle"],
        "pre_2011_cheapest_year": int(before["first_successful_launch_year"]),
        "pre_2011_cheapest_usd_per_kg": float(before["usd_2021_per_kg_leo"]),
        "since_2011_cheapest": after["vehicle"],
        "since_2011_cheapest_year": int(after["first_successful_launch_year"]),
        "since_2011_cheapest_usd_per_kg": float(after["usd_2021_per_kg_leo"]),
        "last_first_launch_year": max(years),
        "vehicles": len(rows),
    }


def doubling_trend(x: list[float], values: list[float]) -> dict:
    model = OLS(np.log2(values), np.column_stack((np.ones(len(x)), x))).fit(cov_type="HC3")
    slope, se = float(model.params[1]), float(model.bse[1])
    low, high = slope - Z95 * se, slope + Z95 * se
    if low <= 0:
        raise ValueError("Hardware price-performance trend is no longer clearly positive")
    return {
        "doubling_time_years": 1 / slope,
        "doubling_time_ci95": [1 / high, 1 / low],
        "entries": len(x),
        "intercept": float(model.params[0]),
        "slope": slope,
    }


def hardware_analysis(processed: Path) -> dict:
    rows = read_table(processed / "ml_hardware_price_performance.csv")
    fp32 = doubling_trend(
        [float(r["release_year_decimal"]) for r in rows],
        [float(r["fp32_flops_per_release_usd"]) for r in rows],
    )
    best = [r for r in rows if r["best_precision_flops_per_usd"]]
    epoch = doubling_trend(
        [float(r["release_year_decimal"]) for r in best],
        [float(r["best_precision_flops_per_usd"]) for r in best],
    )
    return {
        "fp32": fp32,
        "best_precision": epoch,
        "first_release": rows[0]["release_date"],
        "last_release": rows[-1]["release_date"],
    }


def pip_analysis(processed: Path, start: int = 2012, end: int = 2019) -> tuple[dict, list[dict]]:
    rows = read_table(processed / "peer_median_income_pip.csv")
    series = defaultdict(dict)
    for r in rows:
        series[r["country_code"]][int(r["year"])] = (
            r["country"],
            int(r["comparability_spell"]),
            float(r["median_per_day_ppp2021"]),
        )
    results = []
    for code, values in sorted(series.items()):
        a, b = values.get(start), values.get(end)
        same = a is not None and b is not None and a[1] == b[1]
        results.append(
            {
                "country_code": code,
                "country": next(iter(values.values()))[0],
                "start_year": start,
                "end_year": end,
                "start_median_per_day": a[2] if a else None,
                "end_median_per_day": b[2] if b else None,
                "annualized_growth_pct": 100 * ((b[2] / a[2]) ** (1 / (end - start)) - 1)
                if same
                else None,
                "status": "same comparability spell"
                if same
                else "excluded: spell break or missing endpoint",
            }
        )
    ranked = sorted(
        (r for r in results if r["annualized_growth_pct"] is not None),
        key=lambda r: -r["annualized_growth_pct"],
    )
    for position, r in enumerate(ranked, start=1):
        r["position"] = position
    us = next(r for r in results if r["country_code"] == "USA")
    return {
        "start_year": start,
        "end_year": end,
        "countries": results,
        "us_position": us.get("position"),
        "compared": len(ranked),
        "excluded": [r["country"] for r in results if r["annualized_growth_pct"] is None],
        "us_growth": us["annualized_growth_pct"],
    }, results


def analyze_frontier(root: Path) -> tuple[dict, list[dict]]:
    processed = root / "data/processed"
    fda, fda_table = fda_analysis(processed)
    pip, pip_table = pip_analysis(processed)
    summary = {
        "income": income_uncertainty(processed),
        "fda": fda,
        "launch": launch_analysis(processed),
        "hardware": hardware_analysis(processed),
        "pip": pip,
    }
    paths = []
    income = summary["income"]
    for name, rows in [
        ("fda_approval_periods", fda_table),
        ("peer_median_income_growth", pip_table),
        ("income_significance", [income["since_2019"], income["since_2024"]]),
    ]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return summary, paths
