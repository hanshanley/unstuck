"""Charts for the critique's open gaps, in native units with explicit uncertainty."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.ticker as ticker
import numpy as np

from .analysis import read_table
from .vizstyle import ACCENT, BLUE, GRID, MUTED, TEXT, annual_line, canvas, end_label

CLASS_COLORS = {"Heavy": ACCENT, "Medium": BLUE, "Small": MUTED}


def income_uncertainty_chart(root: Path, summary: dict) -> tuple:
    rows = [
        r
        for r in read_table(root / "data/processed/census_median_income_moe.csv")
        if r["method_vintage"] == "current"
    ]
    inc = summary["frontier"]["income"]
    since = inc["since_2019"]
    fig = canvas(
        "Median household income with its sampling error",
        f"Census CPS ASEC, {rows[0]['year']}-{rows[-1]['year']}, 2025 dollars | Bars: 90% margins "
        "of error",
        "Source: Census, Income in the United States: 2025, Table 2. Current processing method "
        "only (comparable from 2017).\n"
        f"2019 to {since['end_year']}: {since['change_pct']:+.1f}% (95% interval "
        f"{since['ci95_low_pct']:+.1f}% to {since['ci95_high_pct']:+.1f}%), treating samples as "
        "independent. Pretax money income, not disposable.\n"
        "Pandemic-era nonresponse affected income collected in 2020 (income year 2019). "
        "The vertical axis does not start at zero.",
    )
    ax = fig.add_axes((0.11, 0.27, 0.78, 0.49))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    years = [int(r["year"]) for r in rows]
    values = [float(r["median_income_2025_usd"]) for r in rows]
    moes = [float(r["moe90_usd"]) for r in rows]
    ax.errorbar(
        years,
        values,
        yerr=moes,
        fmt="o",
        color=ACCENT,
        ecolor=MUTED,
        elinewidth=1.4,
        capsize=3,
        markersize=5,
    )
    ax.plot(years, values, color=ACCENT, linewidth=1, alpha=0.6)
    ax.set_xticks(years)
    ax.set_xlim(years[0] - 0.6, years[-1] + 0.6)
    low = min(v - m for v, m in zip(values, moes, strict=True))
    high = max(v + m for v, m in zip(values, moes, strict=True))
    ax.set_ylim(math.floor(low / 2000) * 2000, math.ceil(high / 2000) * 2000)
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v / 1000:.0f}k"))
    ax.set_ylabel("Median household income (2025 dollars)", labelpad=10)
    ax.set_xlabel("Income year", labelpad=8)
    caption = (
        "Census median household money income in 2025 C-CPI-U dollars with published 90% "
        "margins of error, for years on the current processing method (2017 onward). The "
        "2019-to-latest interval converts margins to standard errors and treats the two samples "
        "as independent. This is pretax money income per household, not equivalised disposable "
        "income. Census's own 2013 and 2017 method overlaps are used only for the separately "
        "reported long-run bridge, not plotted here."
    )
    return fig, rows, caption, "Median income by year with margins of error. " + caption


def drug_chart(root: Path, summary: dict) -> tuple:
    rows = [
        r
        for r in read_table(root / "data/processed/fda_new_molecular_entities_annual.csv")
        if r["new_molecular_entities"] and int(r["year"]) >= 1946
    ]
    fda = summary["frontier"]["fda"]
    test = fda["within_definition_test"]
    years = [int(r["year"]) for r in rows]
    values = [int(r["new_molecular_entities"]) for r in rows]
    fig = canvas(
        "New drugs approved each year by the FDA",
        f"New molecular entities, 1946-{fda['latest_year']} | Dotted joins cross "
        "definition changes; dashes are period means",
        "Source: FDA History Office, Summary of NDA approvals and receipts. 1951: source change; "
        "1977: fiscal to calendar years; 2004 on: includes biologics.\n"
        f"Same-definition comparison, 2011-{fda['latest_year']} vs 2004-2010: rate ratio "
        f"{test['rate_ratio']:.2f} (95% interval {test['ci95_low']:.2f}-{test['ci95_high']:.2f}, "
        "quasi-Poisson). Counts measure output,\nnot therapeutic value or R&D cost per approval. "
        "The 1962 efficacy amendments are a regulatory change, not a definition break.",
    )
    ax = fig.add_axes((0.1, 0.27, 0.8, 0.49))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    annual_line(ax, years, values, breaks=(1951, 1977, 2004), color=TEXT, linewidth=1.8)
    for period in fda["periods"]:
        ax.plot(
            [period["start_year"], period["end_year"]],
            [period["mean_new_molecular_entities"]] * 2,
            color=ACCENT,
            linewidth=2.4,
            linestyle=(0, (4, 2)),
        )
    ax.axvline(1962, color=MUTED, linewidth=0.8, linestyle=(0, (2, 4)))
    ax.text(1962.5, max(values) * 0.95, "1962 amendments", color=MUTED, fontsize=9.5)
    ax.set_xlim(1945, fda["latest_year"] + 1)
    ax.set_ylim(0, math.ceil(max(values) / 10) * 10)
    ax.set_xticks([1946, 1962, 1977, 2004, 2011, fda["latest_year"]])
    ax.set_ylabel("New molecular entities approved", labelpad=10)
    ax.set_xlabel("Year", labelpad=8)
    caption = (
        "Annual FDA new molecular entity approvals from the FDA History Office summary, with "
        "lines broken at registered definition changes (1951, 1977, 2004) and dashed period "
        "means. Only the 2004-onward periods share a definition; their quasi-Poisson rate "
        "ratio and interval are stated. Approval counts do not measure clinical value, cost "
        "per approval or patient access."
    )
    return fig, rows, caption, "Annual drug approvals with period means. " + caption


def launch_chart(root: Path, summary: dict) -> tuple:
    rows = read_table(root / "data/processed/launch_cost_vehicles.csv")
    launch = summary["frontier"]["launch"]
    plateau_years = launch["stall_to_year"] - launch["plateau_year"]
    fig = canvas(
        f"The cheapest launch to orbit barely moved for {plateau_years} years",
        "Launch cost per kg to low Earth orbit by vehicle, 2021 dollars | Line: cheapest available",
        "Source: CSIS Aerospace Security Project (2022), via Our World in Data. Each dot is a "
        "vehicle at its first successful launch year.\n"
        "Dedicated-launch cost estimates, not realised prices with reuse or rideshare. "
        f"Vehicles first launched after {launch['last_first_launch_year']} are not included.\n"
        f"Plateau: the cheapest cost stayed within 10% of its {launch['stall_from_year']} level. "
        "Log scale. Classes: small <2,000 kg, medium 2,000-20,000 kg, heavy >20,000 kg "
        "to low Earth orbit.",
    )
    ax = fig.add_axes((0.11, 0.27, 0.78, 0.49))
    ax.set_yscale("log")
    ax.grid(axis="y", which="major")
    ax.set_axisbelow(True)
    for cls, color in CLASS_COLORS.items():
        sub = [r for r in rows if r["vehicle_class"] == cls]
        ax.scatter(
            [int(r["first_successful_launch_year"]) for r in sub],
            [float(r["usd_2021_per_kg_leo"]) for r in sub],
            color=color,
            s=22,
            alpha=0.85,
            label=cls,
            zorder=3,
        )
    path = launch["frontier"]
    xs, ys = [], []
    for point, nxt in zip(path, [*path[1:], None], strict=True):
        stop = nxt["year"] if nxt else launch["last_first_launch_year"]
        xs.extend([point["year"], stop])
        ys.extend([point["usd_2021_per_kg_leo"]] * 2)
    ax.plot(xs, ys, color=TEXT, linewidth=1.4, zorder=2)
    labelled = {launch["plateau_vehicle"], launch["stall_from_vehicle"]}
    labelled |= set(launch["post_stall_vehicles"])
    for point in path:
        if point["vehicle"] in labelled:
            end_label(
                ax,
                point["year"] + 0.6,
                point["usd_2021_per_kg_leo"] * 0.8,
                f"{point['vehicle']} ${point['usd_2021_per_kg_leo']:,.0f}",
                TEXT,
                fontsize=9.5,
            )
    ax.set_xlim(1960, launch["last_first_launch_year"] + 4)
    ax.set_ylim(800, 200000)
    ax.set_yticks([1000, 10000, 100000], ["$1k", "$10k", "$100k"])
    ax.yaxis.set_minor_locator(ticker.NullLocator())
    ax.legend(loc="upper right", frameon=False, fontsize=10, ncol=3)
    ax.set_ylabel("Cost per kg to low Earth orbit", labelpad=10)
    ax.set_xlabel("First successful launch", labelpad=8)
    final = path[-1]
    caption = (
        "CSIS estimates of dedicated-launch cost per kilogram to low Earth orbit for "
        f"{launch['vehicles']} vehicles, plotted at each vehicle's first successful launch year "
        "in constant 2021 dollars. The step line is the cheapest vehicle available by that year. "
        f"It reached {launch['plateau_vehicle']}'s ${launch['plateau_cost']:,.0f} in "
        f"{launch['plateau_year']}, was ${launch['stall_cost']:,.0f} with "
        f"{launch['stall_from_vehicle']} in {launch['stall_from_year']}, then fell to "
        f"${launch['stall_to_cost']:,.0f} with {launch['stall_to_vehicle']} in "
        f"{launch['stall_to_year']} and ${final['usd_2021_per_kg_leo']:,.0f} with "
        f"{final['vehicle']} in {final['year']}. These are estimates per vehicle, not market "
        "prices over time, and exclude reuse effects."
    )
    return (
        fig,
        rows,
        caption,
        "Launch costs by vehicle with the cheapest-available line. " + caption,
    )


def compact(value: float, _position=None) -> str:
    for size, suffix in [(1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "k")]:
        if value >= size:
            return f"{value / size:g}{suffix}"
    return f"{value:g}"


def hardware_chart(root: Path, summary: dict) -> tuple:
    rows = read_table(root / "data/processed/ml_hardware_price_performance.csv")
    hw = summary["frontier"]["hardware"]
    best, fp32 = hw["best_precision"], hw["fp32"]
    separated = best["doubling_time_ci95"][1] < fp32["doubling_time_ci95"][0]
    fig = canvas(
        "AI chips: price-performance gains depend on number precision"
        if separated
        else "AI chip price-performance at two number precisions",
        f"Machine-learning accelerators, {hw['first_release'][:4]}-{hw['last_release'][:4]} | "
        "Peak FLOP/s per release-price dollar, log scale",
        "Source: Epoch AI, Data on machine learning hardware (CC BY 4.0). Nominal list prices "
        "at release; peak theoretical throughput, not delivered performance.\n"
        f"Doubling time: {hw['best_precision']['doubling_time_years']:.1f} years at each chip's "
        f"best precision; {hw['fp32']['doubling_time_years']:.1f} years at FP32 (OLS on log2, "
        "HC3 95% intervals in the plotted data).\n"
        "A selected set of priced accelerators, not all computing or a measure of AI capability.",
    )
    ax = fig.add_axes((0.11, 0.27, 0.78, 0.49))
    ax.set_yscale("log", base=10)
    ax.grid(axis="y", which="major")
    ax.set_axisbelow(True)
    for field, trend, label, color in [
        ("best_precision_flops_per_usd", hw["best_precision"], "Best precision", ACCENT),
        ("fp32_flops_per_release_usd", hw["fp32"], "FP32", BLUE),
    ]:
        sub = [r for r in rows if r[field]]
        x = [float(r["release_year_decimal"]) for r in sub]
        ax.scatter(
            x, [float(r[field]) for r in sub], color=color, s=20, alpha=0.8, label=label, zorder=3
        )
        grid = np.linspace(min(x), max(x), 50)
        ax.plot(grid, 2 ** (trend["intercept"] + trend["slope"] * grid), color=color, linewidth=1.4)
    ax.yaxis.set_major_locator(ticker.LogLocator(base=10, numticks=10))
    ax.yaxis.set_minor_locator(ticker.NullLocator())
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(compact))
    ax.legend(loc="upper left", frameon=False, fontsize=10.5)
    ax.set_ylabel("FLOP/s per dollar", labelpad=10)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(5))
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.set_xlabel("Release date", labelpad=8)
    caption = (
        "Epoch AI machine-learning accelerators with known release prices: peak FP32 FLOP/s and "
        "Epoch's best-precision FLOP/s per nominal release-price dollar, with log-linear trends: "
        f"doubling every {best['doubling_time_years']:.1f} years (95% interval "
        f"{best['doubling_time_ci95'][0]:.1f}-{best['doubling_time_ci95'][1]:.1f}) at best "
        f"precision and {fp32['doubling_time_years']:.1f} years "
        f"({fp32['doubling_time_ci95'][0]:.1f}-{fp32['doubling_time_ci95'][1]:.1f}) at FP32. "
        "Peak throughput "
        "at list price is not delivered performance, total cost of ownership or AI capability."
    )
    return fig, rows, caption, "Hardware price-performance at two precisions. " + caption


def peer_income_chart(root: Path, summary: dict) -> tuple:
    pip = summary["frontier"]["pip"]
    rows = sorted(
        (r for r in pip["countries"] if r["annualized_growth_pct"] is not None),
        key=lambda r: -r["annualized_growth_pct"],
    )
    fig = canvas(
        "Median disposable income growth across peers",
        f"World Bank PIP median income per person, {pip['start_year']}-{pip['end_year']} | "
        "Same survey spell only",
        "Source: World Bank Poverty and Inequality Platform via Our World in Data; per-capita "
        "income after taxes and benefits, 2021 PPP dollars.\n"
        f"Excluded for a survey comparability break: {', '.join(pip['excluded'])}. "
        "The window ends before the pandemic to keep one spell per country.\n"
        "Preselected peers, not a global sample. Per-capita medians differ from Census "
        "household medians and are not spliced with them.",
    )
    ax = fig.add_axes((0.24, 0.27, 0.68, 0.48))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    for i, r in enumerate(rows):
        y = len(rows) - i - 1
        ax.barh(
            y,
            r["annualized_growth_pct"],
            color=ACCENT if r["country_code"] == "USA" else GRID,
            height=0.55,
        )
        end_label(
            ax,
            r["annualized_growth_pct"] + 0.05,
            y,
            f"{r['annualized_growth_pct']:+.2f}%",
            TEXT,
            fontsize=10,
        )
    ax.set_yticks(range(len(rows) - 1, -1, -1), [r["country"] for r in rows])
    growth = [r["annualized_growth_pct"] for r in rows]
    ax.set_xlim(min(growth) - 0.6 if min(growth) < 0 else 0, max(growth) + 0.6)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(0.5))
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:g}%"))
    ax.axvline(0, color=TEXT, linewidth=0.8)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Annualised growth in median income per person", labelpad=10)
    caption = (
        "Annualised growth in World Bank PIP median income per person per day, 2021 PPP, for "
        f"{pip['start_year']}-{pip['end_year']}, only where both endpoints share one survey "
        "comparability spell. Countries with a break are excluded rather than bridged. Bars start "
        "at zero. This is a per-person disposable-income median, distinct from Census household "
        "money income."
    )
    return fig, rows, caption, "Peer median income growth bars. " + caption
