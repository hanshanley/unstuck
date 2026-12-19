"""Selected harmonised benchmarks, never spliced onto incompatible U.S. series."""

from __future__ import annotations

from pathlib import Path

from .analysis import read_table
from .data import number, write_csv
from .holistic_data import G7, PEERS
from .sources import sha256

PEER_ORDER = ["USA", "GBR", "DEU", "FRA", "JPN", "KOR"]


def common_history(
    rows: list[dict], baseline: int = 2011, codes: list[str] = PEER_ORDER
) -> tuple[dict, list[int]]:
    series = {code: {} for code in codes}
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


def analyze_international(root: Path, pip: dict) -> tuple[dict, list[dict]]:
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
    g7_rows = read_table(root / "data/processed/g7_real_gdp_annual.csv")
    g7_codes = sorted(G7)
    g7_series, g7_years = common_history(g7_rows, codes=g7_codes)
    g7_names = {row["country_code"]: row["country"] for row in g7_rows}
    g7 = sorted(
        (
            {
                "country_code": code,
                "country": g7_names[code],
                "change": 100 * (g7_series[code][g7_years[-1]] / g7_series[code][g7_years[0]] - 1),
            }
            for code in g7_codes
        ),
        key=lambda row: -row["change"],
    )
    for position, row in enumerate(g7, start=1):
        row["position"] = position
    summary["g7_gdp"] = {
        "first_year": g7_years[0],
        "last_year": g7_years[-1],
        "countries": g7,
        "us_position": next(r["position"] for r in g7 if r["country_code"] == "USA"),
        "median_change": sorted(r["change"] for r in g7)[len(g7) // 2],
    }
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
    g7_summary = summary["g7_gdp"]
    text += (
        "\n## Sensitivity: the predefined G7 instead of chosen peers\n\n"
        "The six benchmark countries above were chosen by the analyst. To remove that "
        "discretion, the same provider file is compared across the fixed G7 membership "
        f"over {g7_summary['first_year']}-{g7_summary['last_year']}. Positions are a "
        "descriptive ordering of real output growth within a fixed club, not a technology "
        "ranking or welfare comparison.\n\n| Position | Country | Real GDP/person change |\n"
        "| --- | --- | --- |\n"
    )
    for row in g7_summary["countries"]:
        text += f"| {row['position']} | {row['country']} | {row['change']:+.1f}% |\n"
    text += (
        "\n## Household income on a common definition\n\n"
        "Output growth is not household income. The World Bank Poverty and Inequality "
        "Platform publishes median income per person after taxes and benefits, in 2021 PPP "
        "dollars, with survey comparability spells. Annualised growth over "
        f"{pip['start_year']}-{pip['end_year']} is compared only where both endpoints share "
        "one spell; the window ends before the pandemic for that reason.\n\n"
        "| Position | Country | Annualised growth | Status |\n| --- | --- | --- | --- |\n"
    )
    for row in sorted(pip["countries"], key=lambda r: r.get("position") or 99):
        growth = (
            "N.A."
            if row["annualized_growth_pct"] is None
            else f"{row['annualized_growth_pct']:+.2f}%"
        )
        text += f"| {row.get('position', '-')} | {row['country']} | {growth} | {row['status']} |\n"
    text += (
        "\n![Peer median income growth](../publication/substack/peer_median_income.png)\n\n"
        "This per-person disposable-income median is a different concept from the Census "
        "household money-income median in the national chapter; the two are not spliced. "
        "[Spell-level data](../data/processed/peer_median_income_pip.csv) · "
        "[Growth comparison](peer_median_income_growth.csv)\n"
    )
    text += """

## What this comparison establishes

Growth and health need not give the same account of relative U.S. performance.
Peer outcomes help distinguish a general frontier limit from a possible U.S.
delivery problem, but they do not themselves identify technology, policy or
healthcare as the cause. The household-income comparison above uses one
provider's disposable-income definition; U.S. Census household money income is
never spliced onto it.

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
    g7_path = root / "reports/g7_gdp_comparison.csv"
    report.write_text(text)
    write_csv(table, comparisons)
    write_csv(reconciliation_path, reconciliation)
    write_csv(g7_path, g7_summary["countries"])
    return summary, [
        {"path": path.relative_to(root).as_posix(), "sha256": sha256(path)}
        for path in (report, table, reconciliation_path, g7_path)
    ]
