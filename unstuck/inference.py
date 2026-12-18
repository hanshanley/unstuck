"""Exploratory rate comparisons with explicit temporal, not causal, uncertainty."""

from __future__ import annotations

import math
from itertools import pairwise
from pathlib import Path
from statistics import mean

import numpy as np
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

from .analysis import read_table
from .data import number, write_csv
from .sources import sha256


def changes(values: dict, start: int, end: int, spec: dict) -> list[float] | None:
    if end <= start:
        raise ValueError("An improvement rate needs a positive elapsed interval")
    if any(start < year <= end for year in spec["breaks"]):
        return None
    levels = [values.get(year) for year in range(start, end + 1)]
    if any(value is None for value in levels):
        return None
    if spec["change"] == "log":
        if any(value <= 0 for value in levels):
            raise ValueError("Log-rate comparisons require positive levels")
        return [spec["direction"] * 100 * math.log(b / a) for a, b in pairwise(levels)]
    return [spec["direction"] * (b - a) for a, b in pairwise(levels)]


def compare_rates(
    values: dict,
    spec: dict,
    start: int,
    split: int,
    end: int,
    *,
    minimum: int,
    lags: int,
    primary_lag: int = 2,
) -> dict:
    before = changes(values, start, split, spec)
    after = changes(values, split, end, spec)
    record = {
        "metric": spec["id"],
        "start_year": start,
        "split_year": split,
        "end_year": end,
        "before_years": split - start,
        "after_years": end - split,
        "rate_unit": "improvement log-points/year"
        if spec["change"] == "log"
        else f"improvement {spec['unit']}/year",
        "before_mean": mean(before) if before else None,
        "after_mean": mean(after) if after else None,
        "difference": mean(after) - mean(before) if before and after else None,
        "ci95_low": None,
        "ci95_high": None,
        "p_value": None,
        "adjusted_p_value": None,
        "hac_lags": lags,
        "primary_family": start == 1997 and split == 2011 and lags == primary_lag,
        "status": "unavailable_or_definition_break",
        "interpretation": "Exploratory conditional time-series comparison, not a causal effect",
    }
    if not before or not after:
        return record
    if min(len(before), len(after)) < minimum:
        record["status"] = "short_regime_descriptive_only"
        return record
    observed = np.asarray([*before, *after])
    design = np.column_stack((np.ones(len(observed)), [0] * len(before) + [1] * len(after)))
    model = OLS(observed, design).fit(
        cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": True}, use_t=True
    )
    if np.max(np.abs(model.resid)) < 1e-10:
        record["status"] = "no_residual_variation_descriptive_only"
        return record
    low, high = map(float, model.conf_int(alpha=0.05)[1])
    record.update(
        ci95_low=low,
        ci95_high=high,
        p_value=float(model.pvalues[1]),
        status="approximate_HAC_interval",
    )
    return record


def analyze_inference(root: Path, contract: dict) -> tuple[dict, list[dict]]:
    windows, contrasts = [], []
    primary_lag = contract["hac_lags"]
    sensitivity_lags = sorted({max(0, primary_lag - 1), primary_lag, primary_lag + 1})
    for spec in contract["metrics"]:
        if spec.get("panel_keys"):
            continue
        rows = read_table(root / "data/processed" / f"{spec['table']}.csv")
        values = {int(row["year"]): number(row[spec["field"]]) for row in rows}
        end = max(year for year, value in values.items() if value is not None)
        for start, stop in [
            (1950, 1973),
            (1997, 2011),
            (2011, 2019),
            (2019, end),
            (2021, end),
            (2011, end),
        ]:
            rate = changes(values, start, stop, spec)
            windows.append(
                {
                    "metric": spec["id"],
                    "start_year": start,
                    "end_year": stop,
                    "elapsed_years": stop - start,
                    "native_unit": spec["unit"],
                    "improvement_rate": mean(rate) if rate else None,
                    "rate_scale": "log-points/year" if spec["change"] == "log" else "units/year",
                    "status": "available" if rate else "unavailable_or_definition_break",
                }
            )
        if spec["id"] not in {"labor_productivity", "tfp", "gdp_person"}:
            continue
        for start, split, lag in [
            *((1997, 2011, lag) for lag in sensitivity_lags),
            (2011, 2019, primary_lag),
        ]:
            contrasts.append(
                compare_rates(
                    values,
                    spec,
                    start,
                    split,
                    end,
                    minimum=contract["minimum_regime_observations"],
                    lags=lag,
                    primary_lag=primary_lag,
                )
            )
    primary = [row for row in contrasts if row["primary_family"] and row["p_value"] is not None]
    if primary:
        adjusted = multipletests([row["p_value"] for row in primary], method="holm")[1]
        for row, q in zip(primary, adjusted, strict=True):
            row["adjusted_p_value"] = float(q)
    paths = []
    for name, rows in [("improvement_windows", windows), ("rate_comparisons", contrasts)]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return {
        "comparisons": contrasts,
        "windows": windows,
        "primary_hac_lag": primary_lag,
        "sensitivity_hac_lags": sensitivity_lags,
        "qualification": "Model-based temporal uncertainty, not source measurement error. "
        f"HAC/t intervals are approximate. {contract['minimum_regime_observations']} "
        "years per regime is a reporting guard, not proof of durability. "
        f"Primary lag={primary_lag}; neighbouring lags are sensitivity checks. "
        "Holm family-wise correction covers the three primary macro comparisons only. "
        "Inference assumes stable regime means and sufficiently weak temporal dependence; "
        "it does not itself establish a permanent structural growth regime.",
    }, paths
