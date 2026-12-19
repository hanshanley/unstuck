"""Charts for the technology frontier panel: native units, era trends, explicit intervals."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.ticker as ticker
import numpy as np

from .analysis import read_table
from .vizstyle import ACCENT, BLUE, GRID, MUTED, TEXT, canvas

SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
FITS = [("IT boom and aftermath", 1995, 2011, BLUE), ("Since the essay", 2011, None, ACCENT)]


def power_label(value: float, _position=None) -> str:
    exponent = round(math.log10(value))
    if 0 <= exponent <= 3:
        return f"{10**exponent:g}"
    return "10" + str(exponent).translate(SUPERSCRIPT)


def pace(spec: dict) -> str:
    """Plain-words pace in each era: a doubling/halving time, or % a year when slow."""
    rates = [spec["eras"][era].get("rate") for era, *_ in FITS]
    if any(rate is None for rate in rates):
        return ""
    if all(rate > 100 * math.log(2) / 30 for rate in rates):
        verb = "Doubled" if spec["direction"] == "higher" else "Halved"
        times = [100 * math.log(2) / rate for rate in rates]
        return (
            f"{verb} every "
            + " → ".join(f"{t:.1f}" if t < 10 else f"{t:.0f}" for t in times)
            + " yrs"
        )
    if spec["direction"] == "higher":
        changes = [100 * (math.exp(rate / 100) - 1) for rate in rates]
        verb = "Rose"
    else:
        changes = [100 * (1 - math.exp(-rate / 100)) for rate in rates]
        verb = "Fell"
    return f"{verb} " + " → ".join(f"{c:.1f}%" for c in changes) + " a year"


def compact_number(value: float, _position=None) -> str:
    for size, suffix in [(1e9, "B"), (1e6, "M"), (1e3, "k")]:
        if value >= size:
            return f"{value / size:g}{suffix}"
    return f"{value:g}"


def frontier_panels(root: Path, summary: dict, realm: str, title: str, columns: int, sources: str):
    tech = summary["technology"]["series"]
    specs = [spec for spec in tech.values() if spec["realm"] == realm]
    rows = [r for r in read_table(root / "data/processed/technology_series.csv")]
    rows_by = {spec["id"]: [r for r in rows if r["series"] == spec["id"]] for spec in specs}
    count = len(specs)
    grid_rows = math.ceil(count / columns)
    fig = canvas(
        title,
        "Observed values on a log scale | Blue: 1995-2011 trend · Terracotta: since-2011 trend",
        f"Sources: {sources}. Series and eras fixed in research/technology.toml.\n"
        "Lines are OLS fits of log value on year within each era. For prices, fuel use and "
        "launch cost, falling is improvement.\n"
        "Each panel has its own units and scale; panels are not combined into an index.",
        figsize=(11, 3.2 + 2.75 * grid_rows),
    )
    plotted = []
    top, height = 0.80, 0.62 / grid_rows
    for i, spec in enumerate(specs):
        data = rows_by[spec["id"]]
        start = max(1945, spec["first_year"])
        years = [int(r["year"]) for r in data if int(r["year"]) >= start]
        values = [float(r["value"]) for r in data if int(r["year"]) >= start]
        col, row = i % columns, i // columns
        width = 0.84 / columns
        ax = fig.add_axes(
            (
                0.075 + col * (width + 0.02),
                top - (row + 1) * height + 0.04,
                width - 0.05,
                height - 0.11,
            )
        )
        ax.set_yscale("log")
        ax.grid(axis="y", which="major")
        ax.set_axisbelow(True)
        sparse = len(years) < (years[-1] - years[0]) * 0.8
        ax.plot(
            years,
            values,
            color=TEXT,
            linewidth=1.3,
            marker="o" if sparse else None,
            markersize=2.2,
        )
        for era, lo, hi, color in FITS:
            hi = years[-1] if hi is None else hi
            x = [y for y in years if lo <= y <= hi]
            if spec["eras"][era].get("rate") is None or len(x) < 2:
                continue
            v = [values[years.index(y)] for y in x]
            slope, intercept = np.polyfit(x, np.log(v), 1)
            ax.plot(
                [x[0], x[-1]],
                np.exp(intercept + slope * np.array([x[0], x[-1]])),
                color=color,
                linewidth=2.4,
                alpha=0.9,
            )
        ax.axvline(2011, color=GRID, linewidth=0.8, linestyle=":")
        ax.set_title(spec["short"], fontsize=11.5, loc="left", pad=31)
        ax.text(
            0,
            1.03,
            f"{spec['unit']}\n{pace(spec)}",
            transform=ax.transAxes,
            fontsize=8.6,
            linespacing=1.25,
            color=MUTED,
            va="bottom",
        )
        ax.yaxis.set_minor_locator(ticker.NullLocator())
        if max(values) / min(values) < 100:
            ticks = [
                t
                for t in ticker.MaxNLocator(4).tick_values(min(values), max(values))
                if min(values) * 0.9 <= t <= max(values) * 1.1 and t > 0
            ]
            ax.yaxis.set_major_locator(ticker.FixedLocator(ticks))
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(compact_number))
        else:
            ax.yaxis.set_major_locator(ticker.LogLocator(base=10, numticks=4))
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(power_label))
        ax.set_xlim(years[0] - 1, years[-1] + 1)
        ax.xaxis.set_major_locator(ticker.MaxNLocator(4, integer=True))
        ax.tick_params(labelsize=9, pad=3)
        plotted.extend(
            {
                "series": spec["id"],
                "panel": spec["short"],
                "year": y,
                "value": v,
                "unit": spec["unit"],
            }
            for y, v in zip(years, values, strict=True)
        )
    return fig, plotted


def computing_frontier(root: Path, summary: dict) -> tuple:
    fig, rows = frontier_panels(
        root,
        summary,
        "computing",
        "The computing frontier: what hardware can do and cost",
        3,
        "Rupp; TOP500; McCallum and BLS; BEA; Epoch AI (CC BY 4.0); via Our World in Data",
    )
    caption = (
        "Six computing measures on log scales with era trend lines for 1995-2011 and since "
        "2011: transistors per microprocessor, the fastest supercomputer, memory and disk "
        "prices per terabyte, BEA's quality-adjusted computer investment price index and "
        "training compute of the largest notable AI model each year. Each panel states the "
        "doubling or halving time in each era."
    )
    return fig, rows, caption, "Small multiples of computing technology series. " + caption


def physical_frontier(root: Path, summary: dict) -> tuple:
    fig, rows = frontier_panels(
        root,
        summary,
        "beyond computing",
        "Beyond computing: energy, food, vehicles, space and biology",
        4,
        "IRENA via Our World in Data; EIA; USDA ERS; EPA; CSIS via Our World in Data; NHGRI",
    )
    caption = (
        "Seven technology measures beyond computing on log scales with era trend lines: solar "
        "module price, onshore wind levelized cost, U.S. fossil power-plant fuel per kWh, "
        "U.S. corn yield, new-vehicle fuel economy, the cheapest launch cost to low Earth "
        "orbit and the cost of sequencing a human genome. Each panel states the doubling or "
        "halving time in 1995-2011 and since 2011."
    )
    return fig, rows, caption, "Small multiples of non-computing technology series. " + caption


def technology_rates(root: Path, summary: dict) -> tuple:
    tech = summary["technology"]
    tally = tech["tally"]["primary"]
    computing, beyond = tally["computing"], tally["beyond computing"]
    pattern = len(computing.get("slower", [])) > len(computing.get("faster", [])) and beyond.get(
        "faster"
    )
    contrasts = [r for r in tech["contrasts"] if r["family"] == "primary"]
    groups = [("Computing", "computing"), ("Beyond computing", "beyond computing")]
    n_rows = len(contrasts) + len(groups)
    fig = canvas(
        "Since 2011, computer hardware slowed while energy technology sped up"
        if pattern
        else "How technology improvement rates changed after 2011",
        "Improvement rate in log points a year, 95% intervals | Blue: 1995-2011 · "
        "Terracotta: since 2011",
        "Rates are OLS slopes of log value on year within each era, with Newey-West HAC "
        "intervals; for prices and fuel use, the rate of decline.\n"
        "Each row has its own scale from zero (grey line). 'Faster' or 'slower' only when "
        "the 95% interval for the change excludes zero.\n"
        "Series, eras and rule fixed in research/technology.toml before any rate was "
        "computed; Holm-adjusted p-values in reports/technology.md.",
        figsize=(11, 2.6 + 0.46 * n_rows),
    )
    plotted, y_top, step = [], 0.84, 0.70 / n_rows
    position = 0
    for heading, realm in groups:
        fig.text(
            0.03,
            y_top - position * step - step * 0.45,
            heading,
            fontsize=12.5,
            fontweight="bold",
            va="center",
        )
        position += 1
        for row in (r for r in contrasts if r["realm"] == realm):
            spec = tech["series"][row["series"]]
            y = y_top - position * step - step
            fig.text(0.03, y + step * 0.45, spec["short"], fontsize=11, va="center")
            ax = fig.add_axes((0.30, y + step * 0.12, 0.47, step * 0.66))
            eras = [spec["eras"]["IT boom and aftermath"], spec["eras"]["Since the essay"]]
            bounds = [v for e in eras for v in (e.get("ci95_low"), e.get("ci95_high")) if v]
            low, high = min(0, *bounds), max(0, *bounds)
            pad = (high - low) * 0.08
            ax.set_xlim(low - pad, high + pad)
            ax.set_ylim(-0.6, 1.6)
            ax.axvline(0, color=GRID, linewidth=1.1)
            for level, (era, color) in enumerate(zip(eras, (BLUE, ACCENT), strict=True)):
                if era.get("rate") is None:
                    continue
                yy = 1 - level
                ax.plot([era["ci95_low"], era["ci95_high"]], [yy, yy], color=color, lw=1.6)
                ax.scatter(era["rate"], yy, color=color, s=28, zorder=3)
                ax.text(
                    era["ci95_high"] + pad * 0.3,
                    yy,
                    f"{era['rate']:.1f}",
                    fontsize=9,
                    color=color,
                    va="center",
                )
                plotted.append(
                    {
                        "series": row["series"],
                        "era": "1995-2011" if level == 0 else "2011-latest",
                        "rate": era["rate"],
                        "ci95_low": era["ci95_low"],
                        "ci95_high": era["ci95_high"],
                        "classification": row["classification"],
                    }
                )
            ax.axis("off")
            result = row["classification"]
            fig.text(
                0.83,
                y + step * 0.45,
                result.replace("no detectable change", "no detectable change"),
                fontsize=10.5,
                va="center",
                fontweight="bold" if result != "no detectable change" else "normal",
                color={"faster": ACCENT, "slower": BLUE}.get(result, MUTED),
            )
            position += 1
    caption = (
        "For each registered technology series, the improvement rate in 1995-2011 (blue) and "
        "since 2011 (terracotta) with 95% HAC intervals, on a row-specific scale starting at "
        "zero improvement. The right column gives the pre-specified result of the change "
        "test. Rates are not comparable across rows: a log point a year of corn yield and of "
        "memory price describe different technologies."
    )
    return fig, plotted, caption, "Dot-and-interval rows comparing two eras. " + caption


def research_effort_chart(root: Path, summary: dict) -> tuple:
    rows = summary["technology"]["research_effort"]
    latest = rows[-1]
    fig = canvas(
        f"R&D is {latest['rd_relative_to_postwar']:.0f} times its postwar level; TFP growth "
        f"per dollar is {latest['research_productivity_index']:.0f}% of it",
        "U.S. real R&D investment and private nonfarm TFP growth by era",
        "Sources: BEA real R&D investment (billions of chained 2017 dollars) via FRED; BLS "
        "private nonfarm TFP. Era means; TFP growth is the annualised log change.\n"
        "The 1973-1995 era crosses the registered 1987 TFP definition break, so its TFP "
        "growth is not computed. After Bloom, Jones, Van Reenen and Webb (2020).\n"
        "Aggregate R&D is not specific to any technology, and TFP is a residual that also "
        "reflects measurement, reallocation and the business cycle.",
    )
    short = {"IT boom and aftermath": "IT boom", "Since the essay": "Since 2011"}
    labels = [f"{short.get(r['era'], r['era'])}\n{r['start_year']}-{r['end_year']}" for r in rows]
    x = np.arange(len(rows))
    left = fig.add_axes((0.07, 0.27, 0.40, 0.48))
    left.bar(x, [r["real_rd_mean_billion_2017usd"] for r in rows], color=BLUE, width=0.6)
    for xi, r in zip(x, rows, strict=True):
        left.text(
            xi,
            r["real_rd_mean_billion_2017usd"] * 1.02,
            f"${r['real_rd_mean_billion_2017usd']:,.0f}B",
            ha="center",
            va="bottom",
            fontsize=9.5,
        )
    left.set_title("Real R&D investment, era mean", fontsize=12, loc="left", pad=12)
    right = fig.add_axes((0.56, 0.27, 0.40, 0.48))
    for ax in (left, right):
        ax.set_xticks(x, labels, fontsize=8.6)
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(4))
    left.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v:,.0f}B"))
    for xi, r in zip(x, rows, strict=True):
        value = r["research_productivity_index"]
        if value is None:
            right.text(
                xi, 4, "definition\nbreak", ha="center", va="bottom", fontsize=9, color=MUTED
            )
            continue
        right.bar(xi, value, color=ACCENT if xi == x[-1] else GRID, width=0.6)
        right.text(xi, value + 2, f"{value:.0f}", ha="center", va="bottom", fontsize=9.5)
    right.set_ylim(0, 115)
    right.set_title("TFP growth per R&D dollar (postwar = 100)", fontsize=12, loc="left", pad=12)
    caption = (
        "Left: mean real U.S. R&D investment in each era. Right: TFP growth per real R&D "
        "dollar, indexed to the postwar boom. The 1973-1995 era is not computed because it "
        "crosses a registered TFP definition break. This aggregate ratio follows the logic "
        "of 'Are ideas getting harder to find?' and is not specific to any technology."
    )
    return fig, rows, caption, "Two bar panels of research effort and productivity. " + caption
