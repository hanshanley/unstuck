"""Economic coverage and concentration without treating industries as random draws."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .analysis import read_table
from .data import write_csv
from .sector_data import MEASUREMENT_CAUTION_SECTORS
from .sources import sha256


def contribution_concentration(values: list[float]) -> dict:
    positives = sorted((value for value in values if value > 0), reverse=True)
    positive = sum(positives)
    net = sum(values)
    top = sum(positives[:3])
    return {
        "positive_contributions_pp": positive,
        "negative_offsets_pp": net - positive,
        "net_contributions_pp": net,
        "top_three_positive_pp": top,
        "top_three_share_of_positive_pct": 100 * top / positive if positive else None,
        "top_three_share_of_net_pct": 100 * top / net if net > 0 else None,
    }


def analyze_breadth(root: Path, contract: dict) -> tuple[dict, list[dict]]:
    panel = read_table(root / "data/processed/industry_productivity_annual.csv")
    windows = read_table(root / "reports/industry_productivity_windows.csv")
    available_codes = {row["industry_code"] for row in panel}
    groupings = contract["digital_groupings"]
    if not set(groupings["broad"]) <= available_codes:
        raise ValueError("Digital-grouping codes do not match the production account")
    weights = {
        (row["industry_code"], int(row["year"])): float(
            row["share_of_account_nominal_value_added_pct"]
        )
        for row in panel
    }
    output = []
    for start, end in sorted(
        {(int(row["period_start"]), int(row["period_end"])) for row in windows}
    ):
        members = [
            row
            for row in windows
            if (int(row["period_start"]), int(row["period_end"])) == (start, end)
        ]
        groups = {
            "all_industries": members,
            "outside_core_ICT": [
                row for row in members if row["industry_code"] not in groupings["core"]
            ],
            "outside_broad_ICT": [
                row for row in members if row["industry_code"] not in groupings["broad"]
            ],
            "excluding_selected_measurement_sensitive": [
                row for row in members if row["sector_code"] not in MEASUREMENT_CAUTION_SECTORS
            ],
        }
        for group, rows in groups.items():
            for weight_year in sorted({2011, end}):
                observed = [row for row in rows if row["tfp_cagr_pct"] != ""]
                positive = [row for row in observed if float(row["tfp_cagr_pct"]) > 0]
                total_weight = sum(weights[(row["industry_code"], weight_year)] for row in rows)
                positive_weight = sum(
                    weights[(row["industry_code"], weight_year)] for row in positive
                )
                rates = [float(row["tfp_cagr_pct"]) for row in observed]
                quantiles = np.quantile(rates, [0.25, 0.5, 0.75]) if rates else [None] * 3
                output.append(
                    {
                        "group": group,
                        "period_start": start,
                        "period_end": end,
                        "nominal_weight_year": weight_year,
                        "group_industries": len(rows),
                        "available_industries": len(observed),
                        "positive_industries": len(positive),
                        "included_share_of_whole_account_pct": total_weight,
                        "observed_positive_share_of_whole_account_pct": positive_weight,
                        "unobserved_share_of_whole_account_pct": sum(
                            weights[(row["industry_code"], weight_year)]
                            for row in rows
                            if row["tfp_cagr_pct"] == ""
                        ),
                        "positive_share_within_group_pct": 100 * positive_weight / total_weight
                        if total_weight and len(observed) == len(rows)
                        else None,
                        "industry_tfp_q25_pct": quantiles[0],
                        "industry_tfp_median_pct": quantiles[1],
                        "industry_tfp_q75_pct": quantiles[2],
                    }
                )
    snapshots = read_table(root / "reports/sector_snapshot.csv")
    concentration = []
    for start, end in [(2011, 2019), (2019, 2024)]:
        values = [float(row[f"tfp_contribution_pp_{start}_{end}"]) for row in snapshots]
        concentration.append(
            {"start_year": start, "end_year": end, **contribution_concentration(values)}
        )
    paths = []
    for name, rows in [("breadth_coverage", output), ("contribution_concentration", concentration)]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        paths.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return {
        "coverage": output,
        "concentration": concentration,
        "grouping_qualification": groupings["qualification"],
        "qualification": "Nominal accounting weights, not real-output, population or welfare "
        "weights. Exclusions are sensitivity analyses, not a corrected economy. "
        "These observed industry counts have no binomial sampling confidence interval.",
    }, paths
