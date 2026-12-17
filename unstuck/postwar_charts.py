"""Postwar context using actual 1945 observations and explicit later source starts."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from .analysis import read_table
from .data import number
from .vizstyle import MUTED, TEXT, annual_line, canvas, end_label


def gdp_history_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    h = summary["historical_context"]
    g = h["real_gdp_per_capita"]
    rows = [
        row
        for row in read_table(root / "data/processed/real_gdp_per_capita_annual.csv")
        if int(row["year"]) >= h["frame_start_year"]
        and number(row["derived_real_gdp_per_capita_chained_2017_usd"]) is not None
    ]
    years = [int(row["year"]) for row in rows]
    values = [number(row["derived_real_gdp_per_capita_chained_2017_usd"]) for row in rows]
    fig = canvas(
        "U.S. real output per person since 1945",
        f"${values[0] / 1000:.1f}k in 1945 to ${values[-1] / 1000:.1f}k in {years[-1]} | "
        "Chained 2017 dollars, logarithmic scale",
        "Sources: BEA via FRED, GDPCA and national accounts population; "
        "same-year unit conversion, no CPI deflation.\n"
        "1945 includes wartime production; 1947/1950 sensitivities are in the report. "
        "GDP is not median income or technology alone.",
    )
    ax = fig.add_axes((0.105, 0.23, 0.76, 0.54))
    ax.set_yscale("log")
    ax.grid(axis="y", which="major")
    ax.set_axisbelow(True)
    annual_line(ax, years, values)
    ax.scatter([years[0], years[-1]], [values[0], values[-1]], color=TEXT, s=24, zorder=3)
    end_label(ax, years[-1] + 1.1, values[-1], f"${values[-1] / 1000:.1f}k", TEXT)
    ax.set_xlim(1945, years[-1] + 8)
    low = math.floor(math.log2(min(values) / 10000))
    high = max(low + 1, math.ceil(math.log2(max(values) / 10000)))
    ticks = [10000 * 2**power for power in range(low, high + 1)]
    ax.set_ylim(ticks[0], ticks[-1])
    ax.set_yticks(ticks, [f"${value / 1000:g}k" for value in ticks])
    ax.yaxis.set_minor_locator(ticker.NullLocator())
    ax.set_xticks([1945, 1965, 1985, 2005, years[-1]])
    ax.tick_params(axis="x", pad=8)
    ax.set_xlabel("Year", labelpad=5)
    ax.set_ylabel("Real GDP per person (chained 2017 USD)", labelpad=12)
    caption = (
        f"Real output per person rose from ${g['first_value']:,.0f} in 1945 to "
        f"${g['latest_value']:,.0f} in {g['latest_year']}, in chained 2017 dollars. "
        "The analyst-derived measure is annual BEA real GDP in billions multiplied by 1,000,000 "
        "and divided by same-year BEA population in thousands. "
        "No additional CPI deflation is used. "
        "The logarithmic scale shows multiplicative changes. The wartime baseline is not neutral; "
        "higher output levels do not establish accelerating technology or household welfare."
    )
    return (
        fig,
        rows,
        caption,
        "Real GDP per person drops after 1945, then rises over the postwar decades. " + caption,
    )


def life_history_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    h = summary["historical_context"]
    life = h["life_expectancy"]
    rows = [
        row
        for row in read_table(root / "data/processed/life_expectancy_annual.csv")
        if int(row["year"]) >= h["frame_start_year"]
    ]
    years = [int(row["year"]) for row in rows]
    values = [number(row["period_life_expectancy_at_birth_years"]) for row in rows]
    fig = canvas(
        "U.S. period life expectancy at birth",
        f"All races and origins, both sexes | NCHS historical estimates, 1945-{years[-1]}",
        "Source: NCHS, United States Life Tables 2024, Table 19. "
        "Dotted links mark 1970/1997 coverage and method changes.\n"
        "Period estimates apply a year's mortality rates; they are not birth-cohort forecasts. "
        "The vertical axis does not start at zero.",
    )
    ax = fig.add_axes((0.095, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    annual_line(ax, years, values, breaks=(1970, 1997))
    for target in [1945, 2011, years[-1]]:
        value = values[years.index(target)]
        ax.scatter(target, value, color=TEXT, s=24, zorder=3)
        end_label(ax, target + 0.7, value + (0.45 if target == 2011 else 0), f"{value:.1f}", TEXT)
    ax.axvline(2011, color=MUTED, linewidth=0.8, linestyle=(0, (2, 4)))
    ax.set_xlim(1945, years[-1] + 6)
    ax.set_ylim(min(values) - 2, max(values) + 2)
    ax.set_xticks([1945, 1965, 1985, 2011, years[-1]])
    ax.tick_params(axis="x", pad=8)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, integer=True))
    ax.set_xlabel("Year", labelpad=5)
    ax.set_ylabel("Period life expectancy (years)", labelpad=12)
    caption = (
        f"NCHS period life expectancy at birth increased from {life['first_value']:.1f} years "
        f"in 1945 to {life['latest_value']:.1f} in {life['latest_year']}; the gain since 2011 "
        f"is {life['change_since_2011_years']:.1f} years. "
        "All values come from the same 2024-report "
        "historical compilation, Table 19, for all races/origins and both sexes. "
        "The 2011 line marks the essay date, not a medical intervention. Dotted connectors mark "
        "nonresident-death exclusion in 1970 and complete life-table construction from 1997. "
        "The non-zero-based vertical axis focuses on variation. Period life expectancy is not "
        "the observed lifespan or forecast for a birth cohort."
    )
    return (
        fig,
        rows,
        caption,
        "Life expectancy rises over the long run, flattens recently, and dips in 2020-2021. "
        + caption,
    )


def energy_history_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = read_table(root / "data/processed/postwar_energy_annual.csv")
    history = summary["historical_context"]["energy"]
    years = [int(row["year"]) for row in rows]
    plot_rows = [
        {
            **row,
            "generation_mwh_per_person": (
                number(row["generation_kwh_per_person"]) / 1000
                if number(row["generation_kwh_per_person"]) is not None
                else None
            ),
        }
        for row in rows
    ]
    fig = canvas(
        "U.S. electricity in the postwar period",
        f"1945 frame | Generation observed from {history['first_generation_year']}; "
        f"prices from {history['first_price_year']} | Through {years[-1]}",
        "Sources: EIA MER 7.2a/9.8, BEA population and BLS CPI-U. "
        "Early unavailable spans are blank, not zero.\n"
        "Dotted links mark producer/utility coverage changes. "
        "The 2025 CPI has 11 available months; its published annual value is used.\n"
        "Generation is production, not consumption or efficiency; "
        "retail prices are not bills or causal technology effects.",
    )
    for left, field, title, ylabel, breaks in [
        (0.085, "generation_mwh_per_person", "Utility-scale generation", "MWh per person", (1989,)),
        (
            0.565,
            "real_residential_price_cents_per_kwh",
            "Real residential price",
            "Cents/kWh (2025 dollars)",
            (1980, 1983, 1984, 1996),
        ),
    ]:
        ax = fig.add_axes((left, 0.26, 0.35, 0.47))
        ax.set_title(title, fontsize=13, pad=15)
        values = [number(row[field]) if row[field] is not None else None for row in plot_rows]
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        annual_line(ax, years, values, breaks=breaks)
        observed = [
            (year, value) for year, value in zip(years, values, strict=True) if value is not None
        ]
        for year, value in (observed[0], observed[-1]):
            ax.scatter(year, value, color=TEXT, s=22, zorder=3)
        year, value = observed[-1]
        end_label(ax, year + 0.6, value, f"{value:.1f}", TEXT, fontsize=10)
        ax.set_xlim(1945, years[-1] + 6)
        ax.set_ylim(0, max(value for value in values if value is not None) * 1.2)
        ax.set_xticks([1945, 1965, 1985, 2005, years[-1]])
        ax.tick_params(axis="x", labelsize=9, pad=8)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, integer=True))
        ax.set_ylabel(ylabel, fontsize=11, labelpad=8)
        ax.set_xlabel("Year", labelpad=4)
    caption = (
        "The figure is framed from 1945 but does not backfill earlier energy observations. "
        f"Generation per person starts in {history['first_generation_year']}, and real retail "
        f"prices in {history['first_price_year']}. Generation is EIA total GWh times 1,000 "
        "divided by same-year BEA population in thousands, then shown as MWh/person. "
        "Producer coverage expands in 1989; retail coverage changes in 1980, 1983, 1984 and 1996 "
        "are dotted links, not missing years. The 2025 CPI omits October, with the published "
        "annual index retained. Production is not consumption or welfare, and retail prices "
        "include more than generation costs."
    )
    return (
        fig,
        plot_rows,
        caption,
        "Two panels show generation per person and real retail prices, with genuine early gaps. "
        + caption,
    )
