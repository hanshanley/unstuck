"""Outcome-led chapter figures in native units, without a composite progress score."""

from __future__ import annotations

import math
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from .analysis import read_table
from .data import number
from .vizstyle import ACCENT, BLUE, MUTED, TEXT, annual_line, canvas, end_label


def series(root: Path, table: str, field: str, start: int) -> tuple[list[dict], list[int], list]:
    rows = [
        row
        for row in read_table(root / "data/processed" / f"{table}.csv")
        if int(row["year"]) >= start
    ]
    return rows, [int(row["year"]) for row in rows], [number(row[field]) for row in rows]


def household_chart(root: Path, summary: dict) -> tuple:
    h = summary["holistic"]
    base = h["income"]["dollar_base_year"]
    fig = canvas(
        "Household prosperity is not GDP per person",
        f"Census household money income and inequality | 2017-{h['income']['end_year']}",
        "Source: Census CPS ASEC via FRED. Pretax household money income, "
        "not equivalised disposable income or individual welfare.\n"
        f"Real income uses the publisher's {base}-dollar C-CPI-U adjustment. "
        "2017 starts after the registered processing change.\n"
        "Gini is a 0-1 coefficient, not a percentage. "
        "Source sampling errors are not in this extract; no significance test is invented.",
    )
    plotted = []
    for i, (table, field, title, unit) in enumerate(
        [
            (
                "household_income_annual",
                "real_median_household_income_usd",
                "Real median income",
                f"{base} USD",
            ),
            (
                "household_inequality_annual",
                "money_income_gini",
                "Money-income Gini",
                "Coefficient, 0-1",
            ),
        ]
    ):
        rows, years, values = series(root, table, field, 2017)
        ax = fig.add_axes((0.105 + i * 0.48, 0.27, 0.34, 0.47))
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        annual_line(ax, years, values)
        ax.scatter(years[-1], values[-1], color=TEXT, s=22, zorder=3)
        ax.set_xlim(years[0], years[-1] + 1.8)
        ax.set_xticks([2017, 2019, years[-1]])
        ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=4))
        ax.yaxis.set_major_formatter(
            ticker.FuncFormatter(
                (lambda value, _: f"${value / 1000:g}k")
                if i == 0
                else (lambda value, _: f"{value:.3f}")
            )
        )
        ax.set_title(title, fontsize=12, pad=15)
        ax.set_xlabel("Year", labelpad=8)
        end_label(
            ax,
            years[-1] + 0.15,
            values[-1],
            f"${values[-1] / 1000:.1f}k" if i == 0 else f"{values[-1]:.3f}",
            TEXT,
            fontsize=9.5,
        )
        plotted.extend(
            {"panel": title, "year": year, "value": value, "unit": unit, "source_table": table}
            for year, value in zip(years, values, strict=True)
        )
    caption = (
        "Census/FRED real median household money income and household money-income Gini, "
        "starting in 2017 after the processing transition. These are survey point estimates "
        "for households before taxes, not equivalised disposable income, a welfare index or "
        "individual earnings. The real-dollar base/adjustment is the publisher's; no second "
        "CPI deflation is applied. Gini is in coefficient units. Different axes/scales are used; "
        "neither starts at zero. Sampling uncertainty is not fabricated from annual variation."
    )
    return fig, plotted, caption, "Income and inequality in separate native-unit panels. " + caption


def farm_chart(root: Path, summary: dict) -> tuple:
    rows = read_table(root / "data/processed/agricultural_productivity_annual.csv")
    years = [int(row["year"]) for row in rows]
    fold = summary["holistic"]["agriculture"]["output_index_fold_change"]
    fig = canvas(
        f"Farm output grew {fold:.1f}-fold",
        f"U.S. farm-sector accounts, {years[0]}-{years[-1]} | "
        f"Each series indexed to {years[0]}=100",
        "Source: USDA ERS, June 2026 national agricultural productivity accounts; "
        "published indexes 2015=1, rebased here.\n"
        "TFP reconciles output/input within source rounding. "
        "This is growth accounting, not an identified effect of mechanisation or biotechnology.\n"
        "Quantities are economic indexes, not tonnes of food. "
        "Weather, mix, quality and unmeasured environmental costs affect interpretation.",
    )
    ax = fig.add_axes((0.105, 0.25, 0.74, 0.52))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    plot_rows = [dict(row) for row in rows]
    high = 0
    for field, label, color in [
        ("output_index", "Output", TEXT),
        ("tfp_index", "TFP", ACCENT),
        ("input_index", "Inputs", BLUE),
    ]:
        base = number(rows[0][field])
        values = [100 * number(row[field]) / base if row[field] else None for row in rows]
        annual_line(ax, years, values, color=color, linewidth=2.3)
        end_label(ax, years[-1] + 1, values[-1], f"{label} {values[-1]:.0f}", color)
        high = max(high, max(value for value in values if value is not None))
        for row, value in zip(plot_rows, values, strict=True):
            row[f"plot_{field}_1948_100"] = value
    ax.set_xlim(years[0], years[-1] + 12)
    ax.set_ylim(0, math.ceil(high / 50) * 50)
    ax.set_xticks([1948, 1973, 1995, 2011, years[-1]])
    ax.set_ylabel("Each published series rebased to 1948=100", labelpad=10)
    ax.set_xlabel("Year", labelpad=8)
    caption = (
        "USDA aggregate farm output, input and TFP indexes, each rebased from 2015=1 to "
        "its own 1948=100. Indexes are not additive or physical tonnage. The output/input "
        "identity reconciles within five-decimal source precision. Growth accounting does "
        "not identify technology's causal contribution or measure consumer food affordability, "
        "nutrition or environmental welfare. Long-run progress is not proof of recent acceleration."
    )
    return fig, plot_rows, caption, "Output and TFP rise far more than aggregate inputs. " + caption


def reliability_chart(root: Path, summary: dict) -> tuple:
    rows = read_table(root / "data/processed/electricity_reliability_annual.csv")
    years = [int(row["year"]) for row in rows]
    fig = canvas(
        "Major events change the reliability picture",
        f"U.S. reporting distribution utilities, {years[0]}-{years[-1]} | "
        "IEEE SAIDI, hours/customer/year",
        "Source: EIA Electric Power Annual Table 11.1 / Form EIA-861. "
        "Published minutes are converted to hours.\n"
        "IEEE major-event days use a rolling five-year duration threshold. "
        "Any-method metrics are not spliced onto IEEE metrics.\n"
        "Reporting utilities/customers change; not a fixed panel or a renewables effect. "
        "Excluding major-event days is not an all-weather reliability measure.",
    )
    ax = fig.add_axes((0.105, 0.25, 0.78, 0.48))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    plotted = [dict(row) for row in rows]
    high = 0
    for field, label, color in [
        ("ieee_all_events_saidi_minutes", "All events", ACCENT),
        ("ieee_without_major_days_saidi_minutes", "Without major-event days", BLUE),
    ]:
        values = [number(row[field]) / 60 if row[field] else None for row in rows]
        annual_line(ax, years, values, color=color, linewidth=2.3)
        ax.lines[-1].set_label(label)
        high = max(high, max(value for value in values if value is not None))
        for row, value in zip(plotted, values, strict=True):
            row[field + "_plot_hours"] = value
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.03), ncol=2, frameon=False, fontsize=11)
    ax.set_xlim(years[0], years[-1] + 0.5)
    ax.set_ylim(0, math.ceil(high / 2) * 2)
    ax.set_xticks([years[0], 2019, years[-1]])
    ax.set_ylabel("Non-momentary interruption hours/customer/year", labelpad=10)
    ax.set_xlabel("Year", labelpad=8)
    caption = (
        "EIA IEEE-method SAIDI for reporting distribution utilities, all events versus "
        "without major-event days, in hours per customer per year. The exact plotted conversion "
        "is minutes/60. Major-event classification uses IEEE rules, not a causal climate or "
        "technology classification. Provider coverage changes, and this is not a fixed utility "
        "panel or an estimate of the effect of generation mix. Any-method series are retained "
        "separately in the input, never mixed into these lines."
    )
    return (
        fig,
        plotted,
        caption,
        "Outage duration varies much more when major events are included. " + caption,
    )


def carbon_chart(root: Path, summary: dict) -> tuple:
    rows, years, values = series(
        root, "energy_co2_per_person_annual", "energy_co2_metric_tons_per_person", 1973
    )
    h = summary["holistic"]["co2_person"]
    fig = canvas(
        "U.S. energy-related CO2 per person",
        f"{h['change_pct']:+.1f}% since 2011 | "
        "Territorial energy emissions, not the full global footprint",
        "Sources: EIA Monthly Energy Review Table 11.1 and same-year BEA population. "
        "Million tonnes x 1,000 / population thousands.\n"
        "Excludes other greenhouse gases and emissions embodied in imports. "
        "Not an estimate of renewables' causal effect or total environmental welfare.",
    )
    ax = fig.add_axes((0.105, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    annual_line(ax, years, values, color=ACCENT)
    ax.axvline(2011, color=MUTED, linestyle=(0, (2, 4)), linewidth=0.8)
    ax.scatter(years[-1], values[-1], color=TEXT, s=22)
    end_label(ax, years[-1] + 1, values[-1], f"{values[-1]:.1f} t", TEXT)
    ax.set_xlim(years[0], years[-1] + 7)
    ax.set_ylim(0, math.ceil(max(v for v in values if v is not None) / 5) * 5)
    ax.set_xticks([1973, 1990, 2011, years[-1]])
    ax.set_ylabel("Energy-related CO2 (metric tonnes/person)", labelpad=10)
    ax.set_xlabel("Year", labelpad=8)
    caption = (
        "EIA's published total energy-related CO2 divided by same-year BEA population. "
        "The analyst conversion is million metric tonnes times 1,000 divided by population "
        "in thousands. These are territorial energy emissions, not all greenhouse gases or "
        "consumption-based emissions including imports. A decline alongside output growth "
        "is a descriptive accounting observation, not identification of its causes or the "
        "net global environmental impact of technological change."
    )
    return fig, rows, caption, "Energy-related CO2 per person falls from earlier peaks. " + caption


def peer_gdp_chart(root: Path, summary: dict) -> tuple:
    h = summary["international"]["gdp"]
    rows = h["countries"]
    fig = canvas(
        "Real output growth differs across selected peers",
        f"Real GDP per person, {h['first_year']}-{h['last_year']} | Complete shared annual period",
        "Source: World Bank/Eurostat/OECD/IMF via OWID; "
        "constant-2021-PPP volume series, not current dollars or market exchange rates.\n"
        "Preselected mature peers plus South Korea as a catch-up comparator. "
        "Not a representative global sample or a technology/policy ranking.",
    )
    ax = fig.add_axes((0.23, 0.25, 0.67, 0.51))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    for i, row in enumerate(rows):
        y = len(rows) - i - 1
        color = (
            ACCENT
            if row["country_code"] == "USA"
            else BLUE
            if row["country_code"] == "KOR"
            else MUTED
        )
        ax.barh(y, row["change"], color=color, height=0.5)
        end_label(ax, row["change"] + 0.6, y, f"{row['change']:+.1f}%", TEXT, fontsize=10)
    ax.set_yticks(range(len(rows) - 1, -1, -1), [row["country"] for row in rows])
    ax.set_xlim(
        min(0, min(row["change"] for row in rows)) - 0.5, max(row["change"] for row in rows) + 8
    )
    ax.xaxis.set_major_formatter(ticker.PercentFormatter(xmax=100, decimals=0))
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("Real-volume growth in GDP per person (%)", labelpad=10)
    caption = (
        "Percentage change in real GDP/person over the same 2011-latest complete shared "
        "period for all six preselected countries, using the constant-2021-PPP WDI/OWID series. "
        "Bars start at zero and country order is preselected, not a ranking of technology. "
        "This is output, not median income or welfare. South Korea is an explicit catch-up "
        "comparator; the selected countries do not represent the world. Full annual observations "
        "and provider metadata are retained."
    )
    return (
        fig,
        rows,
        caption,
        "Six preselected countries show different real output growth. " + caption,
    )


def peer_life_chart(root: Path, summary: dict) -> tuple:
    h = summary["international"]["life"]
    rows = h["countries"]
    fig = canvas(
        "Longevity tells a different international story",
        f"Period life expectancy at birth | {h['first_year']} versus {h['last_year']} | "
        "Selected peers",
        "Source: World Bank WDI country estimates via FRED; "
        "same shared period, not a splice of national and UN releases.\n"
        "National methods/vintages still vary. NCHS and UN provider reconciliation is published. "
        "Period estimates are not cohort forecasts.\n"
        "Preselected peers, not a representative global sample. "
        "Differences do not identify a causal technology or healthcare-system effect.",
    )
    ax = fig.add_axes((0.23, 0.25, 0.67, 0.49))
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    all_values = []
    for i, row in enumerate(rows):
        y = len(rows) - i - 1
        a, b = row["first_value"], row["last_value"]
        all_values.extend([a, b])
        ax.plot([a, b], [y, y], color="#D6D3CC", linewidth=1.5)
        ax.scatter([a, b], [y, y], c=[BLUE, ACCENT], s=30, zorder=3)
        end_label(ax, b + 0.1, y, f"{b:.1f}", TEXT, fontsize=9.5)
    ax.set_yticks(range(len(rows) - 1, -1, -1), [row["country"] for row in rows])
    ax.set_xlim(min(all_values) - 0.6, max(all_values) + 0.9)
    ax.spines["left"].set_visible(False)
    ax.legend(
        handles=[
            plt.Line2D([], [], marker="o", color=color, linestyle="None", label=str(year))
            for color, year in [(BLUE, h["first_year"]), (ACCENT, h["last_year"])]
        ],
        loc="lower left",
        bbox_to_anchor=(0, 1.02),
        ncol=2,
        frameon=False,
        fontsize=11,
    )
    ax.set_xlabel("Period life expectancy at birth (years)", labelpad=10)
    caption = (
        "Paired WDI/FRED country period-life-expectancy estimates over the same shared years "
        "for six preselected peers. Country methods and release vintages still vary. NCHS "
        "remains the separate national U.S. source and UN WPP 2024 is retained as a provider "
        "sensitivity; neither is appended to these lines. This is not a causal comparison "
        "of healthcare or technology and not a forecast of the lifespan of a birth cohort."
    )
    return (
        fig,
        rows,
        caption,
        "Paired country longevity estimates, not an output ranking. " + caption,
    )


def learning_chart(root: Path, summary: dict) -> tuple:
    rows = read_table(root / "data/processed/learning_outcomes_assessments.csv")
    fig = canvas(
        "U.S. grade 4 mathematics and reading",
        "National all-student means | 2011-2024 | NCES classifies both 2024 means below 2019",
        "Source: NCES NAEP Data Service, mean scores and official paired-year comparisons. "
        "Points are assessment years, not annual values.\n"
        "Separate subject calibrations; scores are not percentages correct or interchangeable "
        "achievement levels. Axis ranges differ.\n"
        "Repeated student cohorts, not individual learning trajectories. "
        "No causal attribution to technology, pandemic policy or school resources is identified.",
    )
    for i, (subject, title) in enumerate([("MAT", "Mathematics"), ("RED", "Reading")]):
        data = [row for row in rows if row["subject"] == subject]
        years = [int(row["year"]) for row in data]
        values = [number(row["mean_scale_score"]) for row in data]
        ax = fig.add_axes((0.105 + i * 0.48, 0.27, 0.35, 0.47))
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        ax.plot(years, values, color=ACCENT, linewidth=2, marker="o", markersize=3)
        ax.set_title(title, fontsize=12, pad=15)
        ax.set_xticks([2011, 2019, 2024])
        ax.set_xlim(2010.5, 2025)
        ax.set_ylim(min(values) - 2, max(values) + 2)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=4))
        ax.set_ylabel("Subject-specific scale points", fontsize=10, labelpad=8)
        ax.set_xlabel("Assessment year", labelpad=8)
    caption = (
        "NCES NAEP national all-student grade-four mean scores at the seven requested "
        "assessment years, with no annual interpolation. Subject scales are different "
        "calibrations and must not be averaged into one performance score. Official paired-"
        "year significance results are retained separately; source standard errors are not "
        "fabricated from year-to-year variation. Different cohorts and assessment conditions "
        "do not identify effects of technology, remote learning or a particular policy."
    )
    return (
        fig,
        rows,
        caption,
        "Separate mathematics and reading assessment trajectories. " + caption,
    )


def outcomes_overview(root: Path, summary: dict) -> tuple:
    base = summary["holistic"]["income"]["dollar_base_year"]
    fig = canvas(
        "What reaches people? Six selected outcomes",
        "U.S. measures in their own units and comparable periods | Not a progress score",
        "Sources: Census/FRED, NCHS, NCES NAEP, Census/HUD, BLS and EIA. "
        "Full definitions, source flags and plotted data accompany the chapters.\n"
        "Scales and starts differ. Income and the budget illustration start after the CPS "
        "processing change; NAEP points are assessment years only.\n"
        "The electricity budget fixes usage at 10,000 kWh, not an observed bill. "
        "No panel or colour identifies a causal technology effect.",
        figsize=(11, 9.3),
    )
    specs = [
        (
            f"Real median household income ({base} USD)",
            "household_income_annual",
            "real_median_household_income_usd",
            2017,
            f"{base} USD",
        ),
        (
            "Period life expectancy (years)",
            "life_expectancy_annual",
            "period_life_expectancy_at_birth_years",
            2011,
            "years",
        ),
        (
            "Grade 4 reading (scale points)",
            "learning_outcomes_assessments",
            "mean_scale_score",
            2011,
            "NAEP points",
        ),
        (
            "One-unit building duration (months)",
            "construction_time_annual",
            "mean_months_start_to_completion",
            2011,
            "months",
        ),
        (
            "Relative airline fares (2011=100)",
            "airline_fares_annual",
            "relative_fare_price_2011_100",
            2011,
            "index",
        ),
        (
            "Fixed-use electricity / income (%)",
            "electricity_affordability_benchmark",
            "fixed_usage_cost_share_of_median_income_pct",
            2017,
            "percent",
        ),
    ]
    plotted = []
    for i, (title, table, field, start, unit) in enumerate(specs):
        data, years, values = series(root, table, field, start)
        if table == "learning_outcomes_assessments":
            data = [r for r in data if r["subject"] == "RED"]
            years = [int(r["year"]) for r in data]
            values = [number(r[field]) for r in data]
        ax = fig.add_axes((0.105 + (i % 2) * 0.48, 0.65 - (i // 2) * 0.26, 0.35, 0.16))
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        if table == "learning_outcomes_assessments":
            ax.plot(years, values, color=TEXT, linewidth=2, marker="o", markersize=2)
        else:
            annual_line(ax, years, values, linewidth=2)
        ax.scatter(years[-1], values[-1], color=ACCENT, s=15, zorder=3)
        ax.set_title(title, fontsize=11, pad=10)
        ax.set_xticks([years[0], years[-1]])
        ax.set_xlim(years[0], years[-1] + 0.4)
        ax.tick_params(labelsize=9.5, pad=5)
        ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=3))
        if table == "household_income_annual":
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"${v / 1000:g}k"))
        elif unit == "percent":
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.2f}%"))
        plotted.extend(
            {"panel": title, "year": year, "value": value, "unit": unit, "source_table": table}
            for year, value in zip(years, values, strict=True)
        )
    caption = (
        "Six selected U.S. outcomes in their own units, scales and observed comparison "
        "periods. Some axes do not start at zero. Census income and the fixed-usage "
        "electricity illustration start in 2017 after a methodology transition; the "
        "budget ratio uses same-year nominal prices and nominal income, not mixed real "
        "deflators. Reading scores are assessed-year national estimates, not percentages "
        "correct or annual interpolations. These panels are not a complete welfare "
        "inventory, a composite progress score, or causal estimates of technological effects."
    )
    return (
        fig,
        plotted,
        caption,
        "Six small multiples show different household and service outcomes. " + caption,
    )
