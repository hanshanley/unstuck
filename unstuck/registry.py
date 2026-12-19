"""Validated analytical contracts, not a second source of published observations."""

from __future__ import annotations

import csv
import tomllib
from pathlib import Path

from .data import number, unique
from .sector_data import SECTORS

# Causal estimates live in the separate assessed-evidence report, never in headlines.
HEADLINE_KINDS = {
    "observed/derived fact",
    "statistical trend inference",
    "accounting decomposition",
    "hypothesis",
}


def load_contract(root: Path) -> tuple[dict, list[dict]]:
    contract = tomllib.loads((root / "research/metrics.toml").read_text())
    claims = tomllib.loads((root / "research/claims.toml").read_text())["claims"]
    if contract["minimum_regime_observations"] < 4 or not (
        0 <= contract["hac_lags"] < contract["minimum_regime_observations"] - 2
    ):
        raise ValueError("Invalid temporal inference support/lag contract")
    unique(contract["metrics"], ("id",))
    unique(claims, ("id",))
    ids = {row["id"] for row in contract["metrics"]}
    for spec in contract["metrics"]:
        if spec["change"] not in {"log", "difference"} or spec["direction"] not in {-1, 1}:
            raise ValueError(f"Invalid change specification: {spec['id']}")
        if not spec.get("label"):
            raise ValueError(f"Metric {spec['id']} needs a readable label")
        if spec["role"] not in {
            "capability",
            "capability_context",
            "deployment",
            "outcome",
            "accounting",
        }:
            raise ValueError(f"Unknown metric role: {spec['id']}")
        with (root / "data/processed" / f"{spec['table']}.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        if not rows or any(spec["field"] not in row for row in rows):
            raise ValueError(f"Unresolved metric: {spec['id']}")
        unique(rows, ("year", *spec.get("panel_keys", [])))
        if spec["change"] == "log" and any(
            number(row[spec["field"]]) is not None and number(row[spec["field"]]) <= 0
            for row in rows
        ):
            raise ValueError(f"Non-positive logarithmic metric: {spec['id']}")
    series_ids = {
        row["id"]
        for row in tomllib.loads((root / "research/technology.toml").read_text())["series"]
    }
    for claim in claims:
        if not set(claim["metrics"]) <= ids:
            raise ValueError(f"Unknown claim metric: {claim['id']}")
        if claim.get("section") not in {"technology", "reach"}:
            raise ValueError(f"Claim {claim['id']}: section must be technology or reach")
        if not set(claim.get("series", [])) <= series_ids:
            raise ValueError(f"Unknown technology series in claim {claim['id']}")
        if not claim["metrics"] and not claim.get("series"):
            raise ValueError(f"Claim {claim['id']} cites no registered evidence")
        if claim["kind"] not in HEADLINE_KINDS:
            raise ValueError(f"Claim {claim['id']}: headline kind must be one of {HEADLINE_KINDS}")
        for field in ("limitation", "counterevidence", "changes_view", "kind"):
            if not claim.get(field):
                raise ValueError(f"Claim {claim['id']} needs {field}")
    with (root / "research/sector_domain_map.csv").open() as handle:
        mapping = list(csv.DictReader(handle))
    unique(mapping, ("sector_code",))
    if {row["sector_code"] for row in mapping} != set(SECTORS):
        raise ValueError("Sector/domain coverage lost an accounting sector")
    return contract, claims
