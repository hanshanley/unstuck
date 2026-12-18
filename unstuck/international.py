"""Selected harmonised benchmarks, never spliced onto incompatible U.S. series."""

from __future__ import annotations

from pathlib import Path

from .analysis import read_table
from .data import number, write_csv
from .holistic_data import PEERS
from .sources import sha256

PEER_ORDER = ["USA", "GBR", "DEU", "FRA", "JPN", "KOR"]


def common_history(rows: list[dict], baseline: int = 2011) -> tuple[dict, list[int]]:
    series = {code: {} for code in PEER_ORDER}
    for row in rows:
        series[row["country_code"]][int(row["year"])] = number(row["value"])
    common = set.intersection(
        *[
            {year for year, value in values.items() if value is not None}
            for values in series.values()
        ]
    )
    if not common or baseline not in common:
        raise ValueError("Peer baseline is not jointly observed")
    end = max(common)
    years = list(range(baseline, end + 1))
    if len(years) < 10 or not set(years) <= common:
        raise ValueError("Peer comparison lacks a complete shared annual history")
    return series, years


def analyze_international(root: Path) -> tuple[dict, list[dict]]:
    if set(PEER_ORDER) != PEERS:
        raise ValueError("Peer presentation and source-country definitions differ")
    summary, comparisons = {}, []
    for key, name in [("gdp", "peer_real_gdp_annual"), ("life", "peer_life_expectancy_annual")]:
        rows = read_table(root / "data/processed" / f"{name}.csv")
        series, years = common_history(rows)
        names = {row["country_code"]: row["country"] for row in rows}
        countries = []
        for code in PEER_ORDER:
            start, end = series[code][years[0]], series[code][years[-1]]
            countries.append(
                {
                    "measure": key,
                    "country_code": code,
                    "country": names[code],
                    "start_year": years[0],
                    "end_year": years[-1],
                    "first_value": start,
                    "last_value": end,
                    "native_unit": rows[0]["unit"],
                    "change": 100 * (end / start - 1) if key == "gdp" else end - start,
                    "change_unit": "real-volume percent"
                    if key == "gdp"
                    else "life-expectancy years",
                    "observation_count": len(years),
                }
            )
        comparisons.extend(countries)
        summary[key] = {"first_year": years[0], "last_year": years[-1], "countries": countries}
    national = {
        int(row["year"]): number(row["period_life_expectancy_at_birth_years"])
        for row in read_table(root / "data/processed/life_expectancy_annual.csv")
    }
    wdi = {
        int(row["year"]): number(row["value"])
        for row in read_table(root / "data/processed/peer_life_expectancy_annual.csv")
        if row["country_code"] == "USA"
    }
    un = {
        int(row["year"]): number(row["value"])
        for row in read_table(root / "data/processed/peer_life_expectancy_un_annual.csv")
        if row["country_code"] == "USA"
    }
    reconciliation = [
        {
            "year": year,
            "nchs_period_years": national.get(year),
            "wdi_period_years": wdi.get(year),
            "un_wpp_2024_period_years": un.get(year),
            "wdi_minus_nchs_years": wdi[year] - national[year]
            if wdi.get(year) is not None and national.get(year) is not None
            else None,
            "un_minus_nchs_years": un[year] - national[year]
            if un.get(year) is not None and national.get(year) is not None
            else None,
        }
        for year in sorted(wdi)
    ]
    latest_shared = max(
        year for year in wdi if national.get(year) is not None and un.get(year) is not None
    )
    audit = next(row for row in reconciliation if row["year"] == latest_shared)
    summary["life_source_reconciliation"] = audit
    text = """# The U.S. in selected international context

These are preselected benchmarks, not a representative global sample or an
identified policy counterfactual. The UK, Germany, France and Japan are mature
comparators; South Korea is an explicitly labelled catch-up/technology comparator.
Every comparison uses one provider definition and a complete shared annual window.

## Real output per person

World Bank/Eurostat/OECD/IMF national-accounts estimates, distributed by Our World
in Data, in constant international dollars at the 2021 PPP benchmark. Growth is
real-volume growth, not nominal dollars, household income or market exchange rates.
The full selected source history starts in 1990; direct comparisons start in 2011.

![Peer real output growth](../publication/substack/peer_gdp_growth.png)

## Period life expectancy

The main comparison uses World Bank WDI country estimates distributed by FRED
for every country, over its complete shared history since 2011. These are period
estimates, not cohort forecasts. National mortality systems, estimation methods
and release vintages still differ; one provider does not remove every limitation.
The separate U.S. NCHS series is not appended to this comparison.

UN World Population Prospects 2024 estimates are retained as a provider
sensitivity, not spliced onto WDI. The UN input is restricted to 1950-2023;
earlier mixed historical sources and later projections are excluded.

![Peer period life expectancy](../publication/substack/peer_life_expectancy.png)

| Measure | Country | Common period | Change | Change units |
| --- | --- | --- | --- | --- |
"""
    for row in comparisons:
        text += (
            f"| {row['measure']} | {row['country']} | {row['start_year']}-{row['end_year']} | "
            f"{row['change']:+.2f} | {row['change_unit']} |\n"
        )
    text += (
        f"\n## Provider reconciliation, not a real-world jump\n\nIn {latest_shared}, "
        f"U.S. period life expectancy is {audit['nchs_period_years']:.2f} in NCHS, "
        f"{audit['wdi_period_years']:.2f} in WDI and "
        f"{audit['un_wpp_2024_period_years']:.2f} in UN WPP 2024. "
        "These are distinct provider estimates/vintages, not three observations of a "
        "change in the same year. The full overlap is in the "
        "[source reconciliation](life_expectancy_source_comparison.csv). "
        "The main national analysis retains NCHS; the selected-country comparison "
        "retains WDI consistently for all countries.\n"
    )
    text += """

## What this comparison establishes

Growth and health need not give the same account of relative U.S. performance.
Peer outcomes help distinguish a general frontier limit from a possible U.S.
delivery problem, but they do not themselves identify technology, policy or
healthcare as the cause. Household-equivalised disposable-income comparisons
are still a distinct gap: U.S. Census household money income cannot be spliced
onto an OECD disposable-income series or labelled a common international measure.

All published selected-country observations, including the longer source history,
remain in the [GDP](../data/processed/peer_real_gdp_annual.csv) and
[life-expectancy](../data/processed/peer_life_expectancy_annual.csv) tables.
The exact common-period [comparisons](peer_comparisons.csv) and complete provider
metadata are included in the replayable download. Credit the original providers
and OWID; the retained original-source metadata specify CC BY 4.0 for WDI and
CC BY 3.0 IGO for the UN observations used here. No pre-1950 Riley/JSTOR numbers
are needed for or included in the selected life-expectancy input.
"""
    report, table = root / "reports/international.md", root / "reports/peer_comparisons.csv"
    reconciliation_path = root / "reports/life_expectancy_source_comparison.csv"
    report.write_text(text)
    write_csv(table, comparisons)
    write_csv(reconciliation_path, reconciliation)
    return summary, [
        {"path": path.relative_to(root).as_posix(), "sha256": sha256(path)}
        for path in (report, table, reconciliation_path)
    ]
