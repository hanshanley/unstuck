"""Has the rate of technological improvement changed? Era trends for the frontier panel.

For every registered series, the improvement rate in an era is the OLS slope of
log value on year (signed so that improvement is positive), in log points per
year, with Newey-West HAC standard errors. Contrasts between eras are
independent-era Welch-style differences. Eras, contrasts, the minimum number of
observations and the classification rule were fixed in research/technology.toml
before any rate was computed.
"""

from __future__ import annotations

import math
import tomllib
from collections import defaultdict
from pathlib import Path
from statistics import mean

import numpy as np
from scipy import stats
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.multitest import multipletests

from .analysis import read_table
from .data import write_csv
from .inference import ERAS
from .sources import sha256
from .tech_data import registry
from .tech_report import render_technology_report

MINIMUM = 6
RECENT = "Since the essay"
CONTRASTS = [
    ("primary", "IT boom and aftermath"),
    ("postwar", "Postwar boom"),
]


ERA_FIELDS = [
    "observations",
    "first_year",
    "last_year",
    "rate",
    "se",
    "ci95_low",
    "ci95_high",
    "endpoint_rate",
    "hac_lags",
    "doubling_years",
    "status",
]


def newey_west_lags(n: int) -> int:
    return max(1, math.floor(4 * (n / 100) ** (2 / 9)))


def era_trend(points: list[tuple[int, float]], sign: int) -> dict:
    """Improvement rate (log points a year) from a log-linear trend, with a HAC interval."""
    years = np.array([p[0] for p in points], dtype=float)
    logs = np.log([p[1] for p in points])
    endpoint = float(sign * 100 * (logs[-1] - logs[0]) / (years[-1] - years[0]))
    record = {
        "observations": len(points),
        "first_year": int(years[0]),
        "last_year": int(years[-1]),
        "rate": None,
        "se": None,
        "ci95_low": None,
        "ci95_high": None,
        "endpoint_rate": endpoint,
        "status": "too_few_observations",
    }
    if len(points) < MINIMUM:
        return record
    lags = newey_west_lags(len(points))
    model = OLS(logs, np.column_stack((np.ones(len(years)), years - years[0]))).fit(
        cov_type="HAC", cov_kwds={"maxlags": lags, "use_correction": True}, use_t=True
    )
    rate, se = sign * 100 * float(model.params[1]), 100 * float(model.bse[1])
    half = float(stats.t.ppf(0.975, len(points) - 2)) * se
    record.update(
        rate=rate,
        se=se,
        ci95_low=rate - half,
        ci95_high=rate + half,
        hac_lags=lags,
        status="HAC_interval",
    )
    return record


def doubling_years(rate: float | None) -> float | None:
    return 100 * math.log(2) / rate if rate and rate > 0 else None


def series_points(rows: list[dict]) -> dict[str, list[tuple[int, float]]]:
    points = defaultdict(list)
    for row in rows:
        points[row["series"]].append((int(row["year"]), float(row["value"])))
    return {key: sorted(value) for key, value in points.items()}


def era_table(specs: list[dict], points: dict) -> list[dict]:
    rows = []
    for spec in specs:
        sign = 1 if spec["direction"] == "higher" else -1
        series = points[spec["id"]]
        latest = series[-1][0]
        for start, stop, era in ERAS:
            stop = latest if stop is None else stop
            within = [p for p in series if start <= p[0] <= stop]
            record = {
                "series": spec["id"],
                "label": spec["short"],
                "realm": spec["realm"],
                "era": era,
                "era_start": start,
                "era_end": stop,
            }
            record.update(dict.fromkeys(ERA_FIELDS))
            if len(within) < 2:
                record.update(observations=len(within), status="not_covered")
            else:
                trend = era_trend(within, sign)
                trend["doubling_years"] = doubling_years(trend["rate"])
                record.update(trend)
            rows.append(record)
    return rows


def contrast_table(eras: list[dict], specs: list[dict]) -> list[dict]:
    lookup = {(row["series"], row["era"]): row for row in eras}
    rows = []
    for family, reference in CONTRASTS:
        for spec in specs:
            a = lookup[(spec["id"], reference)]
            b = lookup[(spec["id"], RECENT)]
            record = {
                "family": family,
                "series": spec["id"],
                "label": spec["short"],
                "realm": spec["realm"],
                "reference_era": reference,
                "reference_rate": a.get("rate"),
                "recent_rate": b.get("rate"),
                "difference": None,
                "ci95_low": None,
                "ci95_high": None,
                "p_value": None,
                "holm_p_value": None,
                "classification": "not testable",
                "endpoint_difference": None,
                "endpoint_agrees": None,
            }
            if a.get("endpoint_rate") is not None and b.get("endpoint_rate") is not None:
                record["endpoint_difference"] = b["endpoint_rate"] - a["endpoint_rate"]
            if a.get("se") is not None and b.get("se") is not None:
                diff = b["rate"] - a["rate"]
                se = math.hypot(a["se"], b["se"])
                df = min(a["observations"], b["observations"]) - 2
                half = float(stats.t.ppf(0.975, df)) * se
                record.update(
                    difference=diff,
                    ci95_low=diff - half,
                    ci95_high=diff + half,
                    p_value=float(2 * stats.t.sf(abs(diff / se), df)),
                    classification="faster"
                    if diff - half > 0
                    else "slower"
                    if diff + half < 0
                    else "no detectable change",
                )
                if record["classification"] in {"faster", "slower"}:
                    record["endpoint_agrees"] = bool(
                        (record["endpoint_difference"] > 0) == (diff > 0)
                    )
            rows.append(record)
    for family, _ in CONTRASTS:
        tested = [r for r in rows if r["family"] == family and r["p_value"] is not None]
        if tested:
            adjusted = multipletests([r["p_value"] for r in tested], method="holm")[1]
            for row, p in zip(tested, adjusted, strict=True):
                row["holm_p_value"] = float(p)
    return rows


def tally(contrasts: list[dict], family: str) -> dict:
    result = {}
    for realm in ("computing", "beyond computing"):
        rows = [r for r in contrasts if r["family"] == family and r["realm"] == realm]
        counts = defaultdict(list)
        for row in rows:
            counts[row["classification"]].append(row["label"])
        result[realm] = dict(counts)
    return result


def research_effort(root: Path) -> list[dict]:
    """Aggregate research productivity in the spirit of Bloom et al. (2020).

    TFP growth per era divided by the era's mean real R&D investment, indexed to
    the postwar boom. Aggregate R&D is not specific to any technology series.
    Eras crossing a registered TFP definition break get no TFP growth.
    """
    with (root / "research/metrics.toml").open("rb") as handle:
        tfp_spec = next(m for m in tomllib.load(handle)["metrics"] if m["id"] == "tfp")
    processed = root / "data/processed"
    rd = {int(r["year"]): float(r["value"]) for r in read_table(processed / "real_rd_annual.csv")}
    tfp = {
        int(r["year"]): float(r["index_2017_100"])
        for r in read_table(processed / f"{tfp_spec['table']}.csv")
    }
    rows = []
    for start, stop, era in ERAS:
        stop = max(tfp) if stop is None else stop
        start = max(start, min(tfp))
        rd_mean = mean(rd[y] for y in range(start, stop + 1))
        broken = any(start < b <= stop for b in tfp_spec["breaks"])
        growth = None if broken else 100 * math.log(tfp[stop] / tfp[start]) / (stop - start)
        rows.append(
            {
                "era": era,
                "start_year": start,
                "end_year": stop,
                "tfp_growth": growth,
                "tfp_status": "definition_break" if broken else "available",
                "real_rd_mean_billion_2017usd": rd_mean,
                "real_rd_growth": 100 * math.log(rd[stop] / rd[start]) / (stop - start),
            }
        )
    base = rows[0]
    for row in rows:
        row["rd_relative_to_postwar"] = (
            row["real_rd_mean_billion_2017usd"] / base["real_rd_mean_billion_2017usd"]
        )
        row["research_productivity_index"] = (
            None
            if row["tfp_growth"] is None
            else 100
            * (row["tfp_growth"] / row["real_rd_mean_billion_2017usd"])
            / (base["tfp_growth"] / base["real_rd_mean_billion_2017usd"])
        )
    return rows


def analyze_technology(root: Path) -> tuple[dict, list[dict]]:
    processed = root / "data/processed"
    specs = registry(root)
    points = series_points(read_table(processed / "technology_series.csv"))
    eras = era_table(specs, points)
    contrasts = contrast_table(eras, specs)
    effort = research_effort(root)
    summary = {
        "series": {
            spec["id"]: {
                **spec,
                "first_year": points[spec["id"]][0][0],
                "last_year": points[spec["id"]][-1][0],
                "eras": {
                    row["era"]: {k: v for k, v in row.items() if k not in spec}
                    for row in eras
                    if row["series"] == spec["id"]
                },
            }
            for spec in specs
        },
        "contrasts": contrasts,
        "tally": {family: tally(contrasts, family) for family, _ in CONTRASTS},
        "research_effort": effort,
        "registry_sha256": sha256(root / "research/technology.toml"),
    }
    paths = []
    for name, rows in [
        ("technology_era_rates", eras),
        ("technology_contrasts", contrasts),
        ("research_effort", effort),
    ]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    report = render_technology_report(root, summary)
    paths.append({"path": report.relative_to(root).as_posix(), "sha256": sha256(report)})
    return summary, paths
