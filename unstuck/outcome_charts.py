"""One direct sector outcome per graphic, with unlike measures kept separate."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from .analysis import read_table
from .data import number
from .vizstyle import MUTED, TEXT, annual_line, canvas, end_label


def outcome_chart(root: Path, summary: dict, kind: str) -> tuple[plt.Figure, list[dict], str, str]:
    outcome = summary["sectors"]["domain_outcomes"][kind]
    specs = {
        "construction": {
            "table": "construction_time_annual",
            "field": "mean_months_start_to_completion",
            "title": "U.S. one-unit home-building duration",
            "subtitle": f"Mean months: {outcome['baseline_value']:.1f} in 2011 vs "
            f"{outcome['latest_value']:.1f} in {outcome['latest_year']} | "
            "New private buildings in permit areas",
            "source": "Source: Census/HUD Survey of Construction; national one-unit total, "
            "including built-for-rent units.\n"
            "Completion-year cohorts; start-to-completion excludes permitting/pre-start time. "
            "Size, mix, financing and weather also matter.\n"
            "Survey means use Census month conventions, not exact elapsed days. "
            "Not construction cost, output/hour or a causal technology estimate.",
            "ylabel": "Average start-to-completion time (months)",
            "suffix": " months",
            "caption": "Published mean months from start to completion for new private one-unit "
            "buildings completed in U.S. permit-issuing places. The total includes "
            "built-for-rent units and is not an unweighted mean of builder subgroups. "
            "The cohort is completion year, not start year. Census assigns durations "
            "from monthly survey observations using published conventions. Size, mix, "
            "financing, weather and capacity can change this mean. Historical standard "
            "errors are not supplied in this workbook; annual changes are not "
            "significance tests. This is neither permitting time nor a productivity index.",
        },
        "airfares": {
            "table": "airline_fares_annual",
            "field": "relative_fare_price_2011_100",
            "title": "U.S. airline fares relative to overall prices",
            "subtitle": "Published airline-fare CPI / all-items CPI | 2011=100 | "
            f"{outcome['latest_value']:.1f} in {outcome['latest_year']}",
            "source": "Source: BLS CPI-U, CUUR0000SETG01 / CUUR0000SA0, "
            "U.S. city average, NSA; published M13 annual indexes.\n"
            "Early fare sampling is sparse. October 2025 is unavailable in both series; "
            "official annuals are retained without monthly imputation.\n"
            "A relative consumer-price index, not dollars/trip, travel time, "
            "income affordability or a causal innovation estimate.",
            "ylabel": "Airline fares / all-items CPI (2011=100)",
            "suffix": "",
            "caption": "Published annual airline-fare CPI divided by same-year all-items CPI, "
            "rebased to 2011=100. Annual observations are BLS M13 values, never analyst "
            "averages of available months. Early sampling is sparse; October 2025 is "
            "unavailable for both indexes because of the lapse in appropriations. "
            "The report also uses the last endpoint with 12 monthly observations. "
            "The index does not measure dollars per trip, a live fare quote, "
            "passenger-mile cost, travel time, access, or affordability relative to income. "
            "Competition, regulation, taxes, energy and service quality also affect prices.",
        },
        "computer_prices": {
            "table": "computer_investment_prices_annual",
            "field": "published_price_index_2017_100",
            "title": "U.S. computer investment prices",
            "subtitle": "Computers and peripherals | BEA chained price index, 2017=100 | "
            "Logarithmic scale",
            "source": "Source: BEA via FRED, B935RG3A086NBEA, "
            "annual private fixed-investment price index; no CPI deflation.\n"
            "Quality adjustment and equipment composition matter. "
            "Not a retail quote, fixed-task compute-per-dollar benchmark or AI capability.\n"
            f"Published nominal index change, 2011-{outcome['latest_year']}: "
            f"{outcome['change_since_2011_pct']:+.2f}%. "
            "The 2011 marker is a comparison date, not an intervention.",
            "ylabel": "Published chained price index (2017=100)",
            "suffix": "",
            "caption": "BEA's published quality-adjusted chained price index for computers and "
            "peripheral equipment in private fixed investment, distributed by FRED. "
            "The logarithmic axis shows multiplicative changes. No CPI deflation is "
            "applied. Quality adjustment and changing equipment composition matter. "
            "This is not a retail price, fixed-task cost/performance benchmark, "
            "frontier GPU price, AI capability or adoption measure. Its historical "
            "decline must not be extrapolated into the recent window without checking it.",
        },
    }
    spec = specs[kind]
    rows = read_table(root / "data/processed" / f"{spec['table']}.csv")
    years = [int(row["year"]) for row in rows]
    values = [number(row[spec["field"]]) for row in rows]
    observed = [value for value in values if value is not None]
    end = outcome["latest_year"]
    fig = canvas(spec["title"], spec["subtitle"], spec["source"])
    ax = fig.add_axes((0.115, 0.26, 0.74, 0.51))
    if kind == "computer_prices":
        ax.set_yscale("log")
        powers = range(
            math.floor(math.log10(min(observed))), math.ceil(math.log10(max(observed))) + 1
        )
        ticks = [10**power for power in powers]
        ax.set_ylim(min(observed) * 0.75, ticks[-1] * 1.15)
        visible = [value for value in ticks if value >= min(observed) * 0.75]
        ax.set_yticks(
            visible,
            [
                f"{v / 1e6:g}m" if v >= 1e6 else f"{v / 1000:g}k" if v >= 1000 else f"{v:g}"
                for v in visible
            ],
        )
        ax.yaxis.set_minor_locator(ticker.NullLocator())
    else:
        step = 2 if kind == "construction" else 20
        ax.set_ylim(0, math.ceil(max(observed) / step) * step)
        ax.yaxis.set_major_locator(ticker.MultipleLocator(step))
    ax.grid(axis="y", which="major")
    ax.set_axisbelow(True)
    annual_line(ax, years, values)
    ax.axvline(2011, color=MUTED, linewidth=0.8, linestyle=(0, (2, 4)))
    ax.scatter(
        [2011, end],
        [outcome["baseline_value"], outcome["latest_value"]],
        color=TEXT,
        s=24,
        zorder=3,
    )
    end_label(
        ax,
        end + 1.1,
        outcome["latest_value"],
        f"{outcome['latest_value']:.1f}{spec['suffix']}",
        TEXT,
    )
    ax.set_xlim(years[0], end + 8)
    ax.set_xticks(sorted({years[0], 1980, 1995, 2011, end}))
    ax.tick_params(axis="x", pad=8)
    ax.set_xlabel("Year", labelpad=5)
    ax.set_ylabel(spec["ylabel"], labelpad=12)
    caption = spec["caption"] + (
        f" The latest value is {outcome['latest_value']:.3f} in {end}, "
        f"a {outcome['change_since_2011_pct']:+.2f}% change from 2011. "
        "The 2011 line marks the comparison year, not a causal intervention."
    )
    return fig, rows, caption, f"Annual {spec['ylabel'].lower()} over time. " + caption


def construction_chart(root: Path, summary: dict) -> tuple:
    return outcome_chart(root, summary, "construction")


def fare_chart(root: Path, summary: dict) -> tuple:
    return outcome_chart(root, summary, "airfares")


def computer_chart(root: Path, summary: dict) -> tuple:
    return outcome_chart(root, summary, "computer_prices")
