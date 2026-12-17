"""Additional evidence charts, keeping populations, models, and provisional data distinct."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from .analysis import read_table
from .data import number
from .vizstyle import ACCENT, MUTED, TEXT, canvas, end_label


def tfp_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = read_table(root / "reports" / "rolling_total_factor_productivity.csv")
    years = [int(row["year"]) for row in rows]
    t = summary["total_factor_productivity"]
    fig = canvas(
        "U.S. total factor productivity growth",
        f"Private nonfarm business: five- and ten-year annualized growth, {years[0]}-{years[-1]}",
        "Source: BLS via FRED; 1987-onward observations checked against direct BLS. "
        "Historical SIC/NAICS link.\n"
        "Output adjusted for capital and labor inputs; not pure technology. "
        "Cycles and measurement affect the result.",
    )
    ax = fig.add_axes((0.095, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    all_values = []
    for key, label, style, width, offset in [
        ("five_year_cagr_pct", "5-year", "-", 2.8, 0.08),
        ("ten_year_cagr_pct", "10-year", "--", 1.8, -0.08),
    ]:
        values = [number(row[key]) for row in rows]
        all_values.extend(value for value in values if value is not None)
        ax.plot(years, values, color=TEXT, linewidth=width, linestyle=style)
        ax.scatter(years[-1], values[-1], color=TEXT, s=22, zorder=3)
        end_label(ax, years[-1] + 1.2, values[-1] + offset, f"{label}: {values[-1]:.1f}%", TEXT)
    ax.axhline(0, color=TEXT, linewidth=0.8)
    ax.set_xlim(years[0], years[-1] + 10)
    ax.set_ylim(min(0, min(all_values)) - 0.15, max(all_values) + 0.2)
    ax.set_xticks([1960, 1980, 2000, 2020])
    ax.tick_params(axis="x", pad=8)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5))
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=100, decimals=1))
    ax.set_ylabel("Annualized TFP growth", labelpad=12)
    ax.set_xlabel("Year", labelpad=5)
    caption = (
        f"Private nonfarm business total factor productivity, {years[0]}-{years[-1]}. "
        f"Latest five-year growth is {t['latest_five_year_cagr_pct']:.2f}%, "
        f"versus {t['latest_ten_year_cagr_pct']:.2f}% over ten years. "
        "The index adjusts for combined capital and labor inputs, but does not isolate technology. "
        "It has different sectoral coverage from the labor-productivity chart. "
        f"All {t['direct_bls_checked_years']} 1987-onward observations "
        "were cross-checked against BLS."
    )
    return fig, rows, caption, "Solid five-year and dashed ten-year growth lines. " + caption


def solar_cost_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = sorted(
        read_table(root / "data" / "processed" / "solar_capex_annual.csv"),
        key=lambda row: int(row["year"]),
    )
    s = summary["solar_costs"]
    years = [int(row["year"]) for row in rows]
    values = [number(row["weighted_mean_usd_per_w_dc"]) for row in rows]
    provisional = [row["source_preliminary"] == "True" for row in rows]
    first_provisional = next((i for i, flag in enumerate(provisional) if flag), len(rows))
    if any(not flag for flag in provisional[first_provisional:]):
        raise ValueError("Solar provisional observations are not a trailing source-vintage block")
    fig = canvas(
        "U.S. utility-scale solar installation costs",
        f"PV-only plants >5 MWac | Capacity-weighted mean, {years[0]}-{years[-1]}",
        f"Source: Berkeley Lab, 2026 edition; {s['dollar_base_year']} USD/Wdc, not AC watts. "
        "Early 2007-2009 samples: n=1-2.\n"
        "Open points/dashes: preliminary 2024-2025 estimates; "
        f"2025 DC sample n={s['latest_dc_sample_projects']}. "
        "Plant cost is not a retail or firm-power price.",
    )
    ax = fig.add_axes((0.095, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.plot(years[:first_provisional], values[:first_provisional], color=ACCENT, linewidth=2.8)
    if first_provisional < len(rows):
        start = max(0, first_provisional - 1)
        ax.plot(years[start:], values[start:], color=ACCENT, linewidth=1.8, linestyle="--")
        ax.scatter(
            years[first_provisional:],
            values[first_provisional:],
            facecolors="none",
            edgecolors=ACCENT,
            s=34,
            linewidths=1.3,
            zorder=3,
        )
    baseline = years.index(s["baseline_year"])
    ax.scatter(years[baseline], values[baseline], color=ACCENT, s=24, zorder=3)
    end_label(
        ax, years[baseline] + 0.25, values[baseline] + 0.3, f"2011: ${values[baseline]:.2f}", ACCENT
    )
    suffix = " (prel.)" if provisional[-1] else ""
    end_label(ax, years[-1] + 0.4, values[-1], f"${values[-1]:.2f}{suffix}", ACCENT)
    ax.set_xlim(years[0], years[-1] + 4)
    ax.set_ylim(0, max(values) * 1.12)
    ax.set_xticks([2007, 2011, 2015, 2020, years[-1]])
    ax.tick_params(axis="x", pad=8)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, integer=True))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda value, _: f"${value:g}"))
    ax.set_ylabel(f"Installed cost ({s['dollar_base_year']} USD/Wdc)", labelpad=12)
    ax.set_xlabel("Commercial operation year", labelpad=5)
    caption = (
        "Berkeley Lab's sampled, ground-mounted PV-only projects larger than 5 MWac. "
        f"The capacity-weighted mean fell from ${s['baseline_weighted_mean_dc']:.2f}/Wdc "
        f"in 2011 (n={s['baseline_dc_sample_projects']}) to "
        f"${s['latest_weighted_mean_dc']:.2f} in {s['latest_year']} "
        f"(n={s['latest_dc_sample_projects']}, preliminary), in {s['dollar_base_year']} dollars. "
        "The 2024-2025 source data may not represent final EIA estimates. "
        "Earlier samples are sparse and project composition changes; this is not a fixed panel, "
        "a technology-only learning estimate, or the cost of delivered firm power."
    )
    return (
        fig,
        rows,
        caption,
        "An installation-cost line declines, then levels out; "
        "its last two points are open and connected by dashes. " + caption,
    )


def cancer_mortality_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    source = read_table(root / "data" / "processed" / "cancer_mortality_annual.csv")
    rows = [
        {
            key: row[key]
            for key in (
                "year",
                "observed_deaths_per_100k",
                "population",
                "age_standard",
                "source_id",
            )
        }
        for row in sorted(source, key=lambda row: int(row["year"]))
    ]
    c = summary["cancer_mortality"]
    years = [int(row["year"]) for row in rows]
    values = [number(row["observed_deaths_per_100k"]) for row in rows]
    fig = canvas(
        "U.S. cancer mortality",
        "All cancer sites, all races, both sexes | "
        f"Observed age-adjusted death rates, {years[0]}-{years[-1]}",
        "Source: NCI SEER / NCHS; deaths per 100,000, standardized to the 2000 U.S. population.\n"
        "2011 line: Thiel's essay, not an intervention. "
        "Prevention, screening and treatment all matter.\n"
        "The vertical axis does not start at zero. No causal sequencing effect is estimated.",
    )
    ax = fig.add_axes((0.105, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    ax.plot(years, values, color=TEXT, linewidth=2.8)
    ax.axvline(c["baseline_year"], color=MUTED, linewidth=0.8, linestyle=(0, (2, 4)))
    for year in (c["baseline_year"], c["latest_year"]):
        value = values[years.index(year)]
        ax.scatter(year, value, color=TEXT, s=24, zorder=3)
        end_label(
            ax, year + 0.5, value + (6 if year == c["baseline_year"] else 0), f"{value:.1f}", TEXT
        )
    ax.set_xlim(years[0], years[-1] + 5)
    observed = [value for value in values if value is not None]
    ax.set_ylim(max(0, min(observed) - 20), max(observed) + 10)
    ax.set_xticks([1975, 1990, 2011, years[-1]])
    ax.tick_params(axis="x", pad=8)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, integer=True))
    ax.set_ylabel("Age-adjusted deaths per 100,000", labelpad=12)
    ax.set_xlabel("Year", labelpad=5)
    caption = (
        f"Observed U.S. all-cancer mortality fell from {c['baseline_deaths_per_100k']:.2f} "
        f"deaths per 100,000 in 2011 to {c['latest_deaths_per_100k']:.2f} in {c['latest_year']}, "
        f"a {abs(c['change_since_2011_pct']):.1f}% reduction. Rates use the 2000 U.S. "
        "standard population, all races and both sexes. The 2011 line marks the thesis date, "
        "not an intervention. No publisher-modeled points or 2026 death projections are plotted. "
        "The vertical axis does not start at zero. "
        "This is not a crude death rate, patient-survival rate, or causal estimate of sequencing."
    )
    return (
        fig,
        rows,
        caption,
        "A mortality line peaks in the early 1990s and declines thereafter. " + caption,
    )
