"""Sector-wide accounting graphics: contributions, not aggregated industry indexes."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

from .analysis import read_table
from .data import number
from .sector_data import HISTORICAL_GROUPS
from .vizstyle import ACCENT, BLUE, GRID, MUTED, TEXT, canvas

SHORT_NAMES = {
    "11": "Agriculture & forestry",
    "21": "Mining",
    "22": "Utilities",
    "23": "Construction",
    "31-33": "Manufacturing",
    "42": "Wholesale trade",
    "44-45": "Retail trade",
    "48-49": "Transport & warehousing",
    "51": "Information",
    "52": "Finance & insurance",
    "53": "Real estate & rental",
    "54": "Professional services",
    "55": "Company management",
    "56": "Admin & waste services",
    "61": "Education",
    "62": "Health & social assistance",
    "71": "Arts & recreation",
    "72": "Accommodation & food",
    "81": "Other services",
    "GOV": "Government",
}


def sector_contribution_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = read_table(root / "reports/sector_snapshot.csv")
    fig = canvas(
        "U.S. sector contributions from integrated TFP",
        "Mean annual contribution to aggregate real value-added growth, 2011-2019 vs 2019-2024",
        "Source: BEA-BLS integrated account, April 2026 release; "
        "all 63 industries grouped without overlap.\n"
        "Units are pp/year contributions, not sector TFP growth rates "
        "or causal technology effects.\n"
        "* Selected imputation/quality/nonmarket cautions: finance, property, education, "
        "health and government; not an exhaustive list.",
        figsize=(11, 7.8),
    )
    ax = fig.add_axes((0.27, 0.18, 0.67, 0.64))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    points = []
    labels = []
    for index, row in enumerate(rows):
        y = len(rows) - index - 1
        older = number(row["tfp_contribution_pp_2011_2019"])
        newer = number(row["tfp_contribution_pp_2019_2024"])
        label = SHORT_NAMES[row["sector_code"]]
        labels.append(label + ("*" if row["measurement_caution"] == "True" else ""))
        if older is not None and newer is not None:
            ax.plot([older, newer], [y, y], color=GRID, linewidth=1.5, zorder=1)
        for value, color in [(older, BLUE), (newer, ACCENT)]:
            if value is not None:
                ax.scatter(value, y, color=color, s=28, zorder=3)
                points.append(value)
        if older is None and newer is None:
            ax.text(0, y, "N.A.", va="center", color=MUTED, fontsize=10)
    ax.set_yticks(list(range(len(rows) - 1, -1, -1)), labels, fontsize=10.5)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    span = max(points) - min(points)
    ax.set_xlim(min(0, min(points)) - span * 0.1, max(0, max(points)) + span * 0.1)
    ax.axvline(0, color=TEXT, linewidth=0.8)
    ax.spines["left"].set_visible(False)
    ax.xaxis.set_major_locator(ticker.MaxNLocator(nbins=5))
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda value, _: f"{value:+.2f}"))
    ax.tick_params(axis="x", pad=8)
    ax.set_xlabel("Contribution to aggregate real value-added growth (pp/year)", labelpad=8)
    handles = [
        plt.Line2D([], [], marker="o", color=color, linestyle="None", markersize=5, label=label)
        for color, label in [(BLUE, "2011-2019"), (ACCENT, "2019-2024")]
    ]
    ax.legend(
        handles=handles,
        loc="lower left",
        bbox_to_anchor=(0, 1.01),
        ncol=2,
        frameon=False,
        fontsize=11,
        borderaxespad=0,
    )
    caption = (
        "Source-published integrated-TFP contributions are summed across non-overlapping "
        "industries into 20 major sectors, not averaged as productivity indexes. "
        "Dots compare mean annual percentage-point contributions to aggregate real value-added "
        "growth in 2011-2019 and 2019-2024. The periods differ in length and include pandemic "
        "effects; a 2021-2024 sensitivity is in the report. Contribution size depends on economic "
        "weight as well as industry TFP. Integrated gross-output TFP differs from official BLS "
        "productivity statistics. It does not directly measure service quality "
        "or causal technology effects."
    )
    return (
        fig,
        rows,
        caption,
        "Paired dots compare the same sector's contributions in two periods. " + caption,
    )


def sector_history_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    source = read_table(root / "data/processed/sector_historical_contributions.csv")
    periods = [(1947, 1963), (1963, 1973), (1973, 1995), (1995, 2000), (2000, 2007), (2007, 2016)]
    rows = [
        row
        for row in source
        if row["component"] == "MFP"
        and row["sector_key"] != "ALL"
        and (int(row["period_start"]), int(row["period_end"])) in periods
    ]
    lookup = {
        (row["sector_key"], int(row["period_start"]), int(row["period_end"])): number(
            row["published_average_annual_value"]
        )
        for row in rows
    }
    groups = list(HISTORICAL_GROUPS)
    matrix = [[lookup.get((group, start, end)) for start, end in periods] for group in groups]
    finite = [value for row in matrix for value in row if value is not None]
    limit = max(0.1, math.ceil(max(abs(value) for value in finite) * 10) / 10)
    cmap = LinearSegmentedColormap.from_list(
        "sector_history", [ACCENT, "#EEECE6", BLUE]
    ).with_extremes(bad="#DDDAD4")
    fig = canvas(
        "Historical sector contributions from TFP",
        "1947-2016 source periods | Experimental 2020 research vintage, not the current release",
        "Source: BEA-BLS historical research tables, Table 11.7. "
        "Publisher warns these estimates are lower quality.\n"
        "Cells are mean annual pp contributions to aggregate value-added growth, "
        "not sector growth rates; rounded to two decimals.\n"
        "Historical and current vintages are kept separate, "
        "never stitched into a supposedly comparable 1947-2024 series.",
    )
    ax = fig.add_axes((0.285, 0.255, 0.67, 0.52))
    data = [[math.nan if value is None else value for value in row] for row in matrix]
    image = ax.imshow(
        data,
        cmap=cmap,
        norm=TwoSlopeNorm(vmin=-limit, vcenter=0, vmax=limit),
        aspect="auto",
        interpolation="nearest",
    )
    ax.set_xticks(
        range(len(periods)), [f"{start}-{str(end)[-2:]}" for start, end in periods], fontsize=10
    )
    ax.set_yticks(range(len(groups)), [HISTORICAL_GROUPS[group] for group in groups], fontsize=10.5)
    ax.tick_params(top=True, labeltop=True, bottom=False, labelbottom=False, pad=8)
    ax.set_xticks([value - 0.5 for value in range(len(periods) + 1)], minor=True)
    ax.set_yticks([value - 0.5 for value in range(len(groups) + 1)], minor=True)
    ax.grid(which="minor", color=GRID, linewidth=0.35)
    ax.tick_params(which="minor", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    for i, values in enumerate(matrix):
        for j, value in enumerate(values):
            label = "N.A." if value is None else "0.00" if abs(value) < 0.005 else f"{value:+.2f}"
            color = "white" if value is not None and abs(value) > limit * 0.7 else TEXT
            ax.text(j, i, label, ha="center", va="center", fontsize=10.5, color=color)
    color_ax = fig.add_axes((0.43, 0.18, 0.39, 0.018))
    colorbar = fig.colorbar(image, cax=color_ax, orientation="horizontal")
    colorbar.set_ticks([-limit, 0, limit], labels=[f"{-limit:.1f}", "0", f"{limit:.1f}"])
    colorbar.ax.tick_params(labelsize=9, length=0)
    colorbar.set_label("Contribution (percentage points per year)", fontsize=9, labelpad=3)
    caption = (
        "Published average annual TFP/MFP contributions to aggregate real value-added growth "
        "for nine broad groups, in the experimental 2020 BEA-BLS research vintage. "
        "The source warns that quality is significantly lower than the current integrated account. "
        "The source periods have different lengths and are not annual observations. "
        "Values are percentage points per year, not each sector's own productivity growth rate. "
        "They are not spliced to the current 1997-2024 account. A small economic sector can "
        "contribute little to aggregate growth even when its own productivity improves rapidly."
    )
    return (
        fig,
        rows,
        caption,
        "A signed contribution matrix shows sector and period differences. " + caption,
    )
