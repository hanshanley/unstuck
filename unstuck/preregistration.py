"""Evaluate registered confirmatory tests only when their data are complete."""

from __future__ import annotations

import tomllib
from pathlib import Path

from .analysis import read_table
from .data import number, write_csv
from .frontier_analysis import quasi_poisson_ratio
from .inference import changes, compare_eras, hac_mean
from .sources import sha256


def series(root: Path, spec: dict) -> dict[int, float | None]:
    rows = read_table(root / "data/processed" / f"{spec['table']}.csv")
    return {int(r["year"]): number(r[spec["field"]]) for r in rows}


def era_contrast(values: dict, spec: dict, hypothesis: dict) -> dict:
    eras = []
    for label, (start, end) in [
        ("reference", hypothesis["reference"]),
        ("window", hypothesis["window"]),
    ]:
        rates = changes(values, start, end, spec)
        estimate, se = hac_mean(rates, 1)
        eras.append(
            {
                "metric": spec["id"],
                "era": label,
                "start_year": start,
                "end_year": end,
                "annual_changes": len(rates),
                "mean_rate": estimate,
                "hac_se": se,
            }
        )
    result = compare_eras(eras, "reference", "window", hypothesis["id"])
    low, high = result["ci95_low"], result["ci95_high"]
    verdict = "confirmed" if high < 0 else "rejected" if low > -0.5 else "inconclusive"
    return {
        "estimate": result["recent_minus_reference"],
        "ci95_low": low,
        "ci95_high": high,
        "verdict": verdict,
    }


def evaluate(root: Path, contract: dict) -> tuple[dict, list[dict]]:
    registration = tomllib.loads((root / "research/preregistration.toml").read_text())
    specs = {m["id"]: m for m in contract["metrics"]}
    rows = []
    for h in registration["hypotheses"]:
        spec = specs[h["metric"]]
        needed = h["window"][1]
        record = {
            "id": h["id"],
            "question": h["question"],
            "metric": h["metric"],
            "required_year": needed,
            "latest_available": None,
            "status": "awaiting data",
            "estimate": None,
            "ci95_low": None,
            "ci95_high": None,
            "verdict": None,
            "rule_confirmed": h["rule_confirmed"],
            "rule_rejected": h["rule_rejected"],
        }
        if spec.get("panel_keys"):
            record["latest_available"] = max(
                int(r["year"]) for r in read_table(root / "data/processed" / f"{spec['table']}.csv")
            )
        else:
            values = series(root, spec)
            record["latest_available"] = max(y for y, v in values.items() if v is not None)
        if record["latest_available"] >= needed and not spec.get("panel_keys"):
            if h["id"] in {"H1_productivity_pace", "H2_tfp_pace"}:
                record.update(era_contrast(values, spec, h))
            elif h["id"] == "H3_life_expectancy":
                diff = values[needed] - values[h["window"][0]]
                record.update(estimate=diff, verdict="confirmed" if diff >= 0.5 else "rejected")
            elif h["id"] == "H4_drug_approvals":
                test = quasi_poisson_ratio(
                    [int(values[y]) for y in range(h["window"][0], needed + 1)],
                    [int(values[y]) for y in range(h["reference"][0], h["reference"][1] + 1)],
                )
                record.update(
                    estimate=test["rate_ratio"],
                    ci95_low=test["ci95_low"],
                    ci95_high=test["ci95_high"],
                    verdict="confirmed"
                    if test["ci95_low"] > 1
                    else "rejected"
                    if test["ci95_high"] < 1
                    else "inconclusive",
                )
            record["status"] = "evaluated"
        elif record["latest_available"] >= needed:
            record["status"] = "data available: apply the NCES official classification"
        rows.append(record)
    path = root / "reports/preregistration_status.csv"
    write_csv(path, rows)
    return (
        {
            "registered": registration["registered"],
            "hypotheses": rows,
            "file_sha256": sha256(root / "research/preregistration.toml"),
        },
        [{"path": path.relative_to(root).as_posix(), "sha256": sha256(path)}],
    )
