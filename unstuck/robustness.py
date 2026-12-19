"""Baseline sensitivity and a direction ledger over every registered U.S. measure.

This answers two critiques: that headline indicators were selected after seeing
results, and that conclusions depend on the 2011 essay year as a baseline.
Directions are reported per measure in native units; they are never summed into
a score or vote count.
"""

from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path

from .analysis import read_table
from .data import number, write_csv
from .sources import sha256

BASELINES = [2007, 2011, 2015, 2019]
REFERENCE = 2011
PANEL_LABELS = {"MAT": "mathematics", "RED": "reading"}
EXCLUDED_DOMAINS = {"sectors", "international"}


def series_for(root: Path, spec: dict) -> dict[str, dict[int, float | None]]:
    rows = read_table(root / "data/processed" / f"{spec['table']}.csv")
    keys = spec.get("panel_keys", [])
    grouped: dict[str, dict[int, float | None]] = defaultdict(dict)
    for row in rows:
        label = "/".join(row[key] for key in keys)
        grouped[label][int(row["year"])] = number(row[spec["field"]])
    return grouped


def endpoint_change(values: dict, spec: dict, start: int, end: int) -> dict:
    record = {
        "start_year": start,
        "end_year": end,
        "start_value": values.get(start),
        "end_value": values.get(end),
        "change": None,
        "change_unit": None,
        "direction": "unavailable",
    }
    if start >= end or record["start_value"] is None or record["end_value"] is None:
        return record
    if any(start < year <= end for year in spec["breaks"]):
        record["direction"] = "not_like_for_like"
        return record
    a, b = record["start_value"], record["end_value"]
    if spec["change"] == "log":
        record.update(change=100 * (b / a - 1), change_unit="percent")
        signed = math.log(b / a)
    else:
        record.update(change=b - a, change_unit=spec["unit"])
        signed = b - a
    improvement = spec["direction"] * signed
    record["direction"] = (
        "improved" if improvement > 0 else "worsened" if improvement < 0 else "unchanged"
    )
    return record


def analyze_robustness(root: Path, contract: dict, claims: list[dict]) -> tuple[dict, list[dict]]:
    headline = {metric for claim in claims for metric in claim["metrics"]}
    sensitivity, ledger = [], []
    for spec in contract["metrics"]:
        if spec["domain"] in EXCLUDED_DOMAINS:
            continue
        for label, values in sorted(series_for(root, spec).items()):
            name = spec["label"] + (f", {PANEL_LABELS.get(label, label)}" if label else "")
            observed = [year for year, value in values.items() if value is not None]
            latest = max(observed)
            rows = []
            for start in BASELINES:
                endpoints = [latest] + ([2019] if start < 2019 < latest else [])
                for end in endpoints:
                    row = {
                        "metric": name,
                        "metric_id": spec["id"],
                        "role": spec["role"],
                        "domain": spec["domain"],
                        "improvement_direction": "higher" if spec["direction"] > 0 else "lower",
                        **endpoint_change(values, spec, start, end),
                    }
                    rows.append(row)
            sensitivity.extend(rows)
            latest_rows = [
                row
                for row in rows
                if row["end_year"] == latest
                and row["direction"] in {"improved", "worsened", "unchanged"}
            ]
            directions = {row["direction"] for row in latest_rows}
            # The essay year where comparable; otherwise the first later comparable baseline.
            reference = next((row for row in latest_rows if row["start_year"] >= REFERENCE), None)
            primary = next(
                (row for row in rows if row["start_year"] == 2011 and row["end_year"] == latest),
                None,
            )
            precovid = next(
                (row for row in rows if row["start_year"] == 2011 and row["end_year"] == 2019), None
            )
            ledger.append(
                {
                    "metric": name,
                    "metric_id": spec["id"],
                    "role": spec["role"],
                    "domain": spec["domain"],
                    "unit": spec["unit"],
                    "change_type": spec["change"],
                    "latest_year": latest,
                    "direction_2011_to_latest": primary["direction"] if primary else "unavailable",
                    "change_2011_to_latest": primary["change"] if primary else None,
                    "change_unit": primary["change_unit"] if primary else None,
                    "direction_2011_to_2019": precovid["direction"] if precovid else "unavailable",
                    "reference_baseline": reference["start_year"] if reference else None,
                    "direction_from_reference": reference["direction"]
                    if reference
                    else "unavailable",
                    "change_from_reference": reference["change"] if reference else None,
                    "comparable_baselines": len(latest_rows),
                    "baseline_robustness": "no comparable baseline"
                    if not latest_rows
                    else "single comparable baseline; robustness untested"
                    if len(latest_rows) == 1
                    else "same direction from every comparable baseline"
                    if len(directions) == 1
                    else "direction depends on baseline",
                    "in_headline_takeaway": spec["id"] in headline,
                }
            )
    paths = []
    for name, rows in [("baseline_sensitivity", sensitivity), ("direction_ledger", ledger)]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return {
        "baselines": BASELINES,
        "sensitivity": sensitivity,
        "ledger": ledger,
        "qualification": "Endpoint changes in native units for every registered U.S. "
        "measure, not only those in the takeaways. Windows crossing a registered "
        "definition break are marked not like-for-like rather than computed. A direction "
        "is a sign, not a materiality or significance judgement, and directions are "
        "never added into a progress score. Roles differ: a capability price falling "
        "is not the same kind of evidence as a household outcome improving.",
    }, paths
