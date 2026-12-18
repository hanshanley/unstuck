"""Editorial inference figures that preserve estimands and denominators."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from .vizstyle import ACCENT, BLUE, GRID, MUTED, TEXT, canvas


def rate_comparison_chart(root: Path, summary: dict) -> tuple:
    rows = [row for row in summary["inference"]["comparisons"] if row["primary_family"]]
    labels = {
        "labor_productivity": "Output per hour",
        "tfp": "Private nonfarm TFP",
        "gdp_person": "Real GDP per person",
    }
    end = rows[0]["end_year"]
    lag = rows[0]["hac_lags"]
    counts = (
        str(rows[0]["before_years"])
        if rows[0]["before_years"] == rows[0]["after_years"]
        else f"{rows[0]['before_years']} / {rows[0]['after_years']}"
    )
    sensitivities = "/".join(
        str(value) for value in summary["inference"]["sensitivity_hac_lags"] if value != lag
    )
    fig = canvas(
        "Is post-2011 macro growth faster?",
        f"1997-2011 versus 2011-{end} | Difference in mean annual log-growth, percentage points",
        "Sources: BLS and BEA; separate sector coverage for each measure. "
        "Dots are estimates; lines are approximate 95% HAC/t intervals.\n"
        f"{counts} annual changes per regime; lag={lag} with finite-sample correction. "
        f"Lags {sensitivities} and adjusted p-values are in the data.\n"
        "Exploratory, conditional temporal uncertainty, not source measurement error or a causal "
        "technology effect. Overlap with zero is not proof of no change.",
    )
    ax = fig.add_axes((0.26, 0.30, 0.67, 0.44))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    ax.axvline(0, color=TEXT, linewidth=0.9)
    points = []
    for i, row in enumerate(rows):
        y = len(rows) - i - 1
        value = row["difference"]
        if value is None:
            ax.text(0, y, "N.A.", color=MUTED, va="center")
            continue
        ax.scatter(value, y, s=40, color=ACCENT, zorder=3)
        points.append(value)
        if row["ci95_low"] is not None:
            ax.plot([row["ci95_low"], row["ci95_high"]], [y, y], color=ACCENT, linewidth=2)
            points.extend([row["ci95_low"], row["ci95_high"]])
    pad = max(0.2, (max(points) - min(points)) * 0.12)
    ax.set_xlim(min(0, min(points)) - pad, max(0, max(points)) + pad)
    ax.set_ylim(-0.65, len(rows) - 0.35)
    ax.set_yticks(range(len(rows) - 1, -1, -1), [labels[row["metric"]] for row in rows])
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=5))
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, _: f"{x:+.1f}"))
    ax.set_xlabel("Post-2011 minus pre-2011 mean log-growth (pp/year)", labelpad=10)
    caption = (
        "Three different macro series compare annual first differences of log levels in "
        f"1997-2011 and 2011-{end}. Dots are the differences in means and lines are "
        f"approximate 95% HAC/t intervals with lag {lag} and finite-sample correction. "
        "The units are annual log-growth percentage points, not GDP contributions or causal "
        "technology effects. Stable regime means and sufficiently weak dependence are assumed. "
        f"Lag {sensitivities} sensitivities and Holm-adjusted primary p-values are supplied. "
        "This is exploratory, not a data-selected break test; non-rejection is not equivalence."
    )
    return (
        fig,
        rows,
        caption,
        "Three rate differences and approximate uncertainty intervals. " + caption,
    )


def breadth_chart(root: Path, summary: dict) -> tuple:
    groups = {
        "all_industries": "All industries",
        "outside_core_ICT": "Outside core ICT",
        "outside_broad_ICT": "Outside broader ICT",
        "excluding_selected_measurement_sensitive": "Measurement sensitivity",
    }
    rows = [
        row
        for row in summary["breadth"]["coverage"]
        if row["nominal_weight_year"] == 2011
        and row["period_start"] in {2011, 2019}
        and row["period_end"] in {2019, 2024}
    ]
    lookup = {(row["group"], row["period_start"]): row for row in rows}
    coverage = lookup[("excluding_selected_measurement_sensitive", 2019)][
        "included_share_of_whole_account_pct"
    ]
    fig = canvas(
        "How widespread is positive measured TFP growth?",
        "2011-2019 versus 2019-2024 | Industry counts and fixed-2011 nominal weights",
        "Source: BEA-BLS integrated account, all 63 industries; "
        "each sensitivity uses its own explicitly reported group.\n"
        "Weights are nominal value added, not real output or welfare. "
        f"The measurement-sensitivity group covers {coverage:.1f}% of the account.\n"
        "ICT definitions and excluded sectors are in the data/report. "
        "Other industries also use computing; no binomial sampling interval is implied.",
    )
    for panel, title in enumerate(["Share of available industries", "Weighted share within group"]):
        ax = fig.add_axes((0.265 + panel * 0.365, 0.30, 0.31, 0.43))
        ax.grid(axis="x")
        ax.set_axisbelow(True)
        for i, group in enumerate(groups):
            y = len(groups) - i - 1
            values = []
            for start in [2011, 2019]:
                row = lookup[(group, start)]
                values.append(
                    100 * row["positive_industries"] / row["available_industries"]
                    if panel == 0 and row["available_industries"]
                    else row["positive_share_within_group_pct"]
                    if panel == 1
                    else None
                )
            if all(value is not None for value in values):
                ax.plot(values, [y, y], color=GRID, linewidth=1.5)
            for value, color in zip(values, [BLUE, ACCENT], strict=True):
                if value is not None:
                    ax.scatter(value, y, s=32, color=color, zorder=3)
        ax.set_yticks(range(len(groups) - 1, -1, -1), list(groups.values()) if panel == 0 else [])
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.6, len(groups) - 0.4)
        ax.set_xticks([0, 50, 100], ["0%", "50%", "100%"])
        ax.spines["left"].set_visible(False)
        ax.set_title(title, fontsize=11, pad=15)
    fig.legend(
        handles=[
            plt.Line2D([], [], marker="o", color=color, linestyle="None", label=label)
            for color, label in [(BLUE, "2011-2019"), (ACCENT, "2019-2024")]
        ],
        loc="center",
        bbox_to_anchor=(0.61, 0.23),
        ncol=2,
        frameon=False,
        fontsize=11,
    )
    caption = (
        "Positive within-industry integrated-TFP growth is measured over identical windows. "
        "The left panel counts industries; the right weights them with fixed 2011 nominal "
        "value-added shares within each displayed group. These are not real-output, population "
        "or welfare shares. Whole-account coverage, missing weights and denominators are in "
        "the plotted data. Core ICT contains computers/electronics, information/data processing "
        "and systems design; the broader group adds mixed publishing/software and broadcasting/"
        "telecom. The measurement sensitivity excludes finance, property, education, health "
        "and government, not an allegedly error-free remainder. No sample-based count test is used."
    )
    return (
        fig,
        rows,
        caption,
        "Counts and nominal weights give different views of breadth. " + caption,
    )
