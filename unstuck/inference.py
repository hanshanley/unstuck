"""Exploratory rate comparisons with explicit temporal, not causal, uncertainty."""

from __future__ import annotations

import math
from itertools import pairwise
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import stats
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


ERAS = [
    (1947, 1973, "Postwar boom"),
    (1973, 1995, "Slowdown"),
    (1995, 2011, "IT boom and aftermath"),
    (2011, None, "Since the essay"),
]


def hac_mean(rates: list[float], lags: int) -> tuple[float, float | None]:
    """Mean annual rate and its HAC standard error; no SE without residual variation."""
    observed = np.asarray(rates)
    model = OLS(observed, np.ones((len(observed), 1))).fit(
        cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": True}, use_t=True
    )
    if np.max(np.abs(model.resid)) < 1e-10:
        return float(model.params[0]), None
    return float(model.params[0]), float(model.bse[0])


def era_rates(values: dict, spec: dict, end: int, *, minimum: int, lags: int) -> list[dict]:
    first = min(year for year, value in values.items() if value is not None)
    rows = []
    for start, stop, label in ERAS:
        stop = end if stop is None else stop
        start = max(start, first)
        rates = changes(values, start, stop, spec)
        record = {
            "metric": spec["id"],
            "era": label,
            "start_year": start,
            "end_year": stop,
            "annual_changes": len(rates) if rates else 0,
            "mean_rate": None,
            "hac_se": None,
            "ci95_low": None,
            "ci95_high": None,
            "hac_lags": lags,
            "status": "unavailable_or_definition_break",
        }
        if rates:
            estimate, se = hac_mean(rates, lags)
            record.update(mean_rate=estimate, status="descriptive_mean")
            if se is not None and len(rates) >= minimum:
                half = float(stats.t.ppf(0.975, len(rates) - 1)) * se
                record.update(
                    hac_se=se,
                    ci95_low=estimate - half,
                    ci95_high=estimate + half,
                    status="approximate_HAC_interval",
                )
        rows.append(record)
    return rows


def compare_eras(eras: list[dict], reference: str, recent: str, family: str) -> dict:
    """Recent minus reference era: independent-era Welch-style HAC contrast, t with min(n)-1 df."""
    a = next(row for row in eras if row["era"] == reference)
    b = next(row for row in eras if row["era"] == recent)
    record = {
        "metric": a["metric"],
        "family": family,
        "reference_era": reference,
        "reference_years": f"{a['start_year']}-{a['end_year']}",
        "recent_years": f"{b['start_year']}-{b['end_year']}",
        "reference_mean": a["mean_rate"],
        "recent_mean": b["mean_rate"],
        "recent_minus_reference": None,
        "ci95_low": None,
        "ci95_high": None,
        "p_value": None,
        "adjusted_p_value": None,
        "status": "unavailable",
    }
    if a["mean_rate"] is None or b["mean_rate"] is None:
        return record
    record["recent_minus_reference"] = b["mean_rate"] - a["mean_rate"]
    if a["hac_se"] is None or b["hac_se"] is None:
        record["status"] = "descriptive_only"
        return record
    se = math.hypot(a["hac_se"], b["hac_se"])
    df = min(a["annual_changes"], b["annual_changes"]) - 1
    half = float(stats.t.ppf(0.975, df)) * se
    diff = record["recent_minus_reference"]
    record.update(
        ci95_low=diff - half,
        ci95_high=diff + half,
        p_value=float(2 * stats.t.sf(abs(diff / se), df)),
        status="approximate_HAC_interval",
    )
    return record


def analyze_inference(root: Path, contract: dict) -> tuple[dict, list[dict]]:
    windows, contrasts, eras, era_contrasts = [], [], [], []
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
        metric_eras = era_rates(
            values, spec, end, minimum=contract["minimum_regime_observations"], lags=primary_lag
        )
        eras.extend(metric_eras)
        for reference, family in [
            ("Postwar boom", "postwar_pace"),
            ("Slowdown", "slowdown_comparison"),
        ]:
            era_contrasts.append(compare_eras(metric_eras, reference, "Since the essay", family))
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
    for family in ["postwar_pace", "slowdown_comparison"]:
        tested = [
            row for row in era_contrasts if row["family"] == family and row["p_value"] is not None
        ]
        if tested:
            adjusted = multipletests([row["p_value"] for row in tested], method="holm")[1]
            for row, q in zip(tested, adjusted, strict=True):
                row["adjusted_p_value"] = float(q)
    paths = []
    for name, rows in [
        ("improvement_windows", windows),
        ("rate_comparisons", contrasts),
        ("era_growth_rates", eras),
        ("era_comparisons", era_contrasts),
    ]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return {
        "comparisons": contrasts,
        "windows": windows,
        "eras": eras,
        "era_comparisons": era_contrasts,
        "era_qualification": "Era means of annual log growth with HAC standard errors per era. "
        "Era contrasts treat separated eras as independent and use a t reference with the "
        "smaller era's degrees of freedom, a conservative approximation. Holm correction is "
        "applied within each three-measure family. These era tests were added after the "
        "original analysis in response to the project critique: exploratory, not preregistered. "
        "1947 is used instead of the 1945 wartime peak.",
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
