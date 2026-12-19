# The U.S. in selected international context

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
| gdp | United States | 2011-2025 | +27.68 | real-volume percent |
| gdp | United Kingdom | 2011-2025 | +13.16 | real-volume percent |
| gdp | Germany | 2011-2025 | +8.41 | real-volume percent |
| gdp | France | 2011-2025 | +10.06 | real-volume percent |
| gdp | Japan | 2011-2025 | +15.95 | real-volume percent |
| gdp | South Korea | 2011-2025 | +36.78 | real-volume percent |
| life | United States | 2011-2024 | +0.25 | life-expectancy years |
| life | United Kingdom | 2011-2024 | +0.44 | life-expectancy years |
| life | Germany | 2011-2024 | +0.36 | life-expectancy years |
| life | France | 2011-2024 | +0.87 | life-expectancy years |
| life | Japan | 2011-2024 | +1.45 | life-expectancy years |
| life | South Korea | 2011-2024 | +3.06 | life-expectancy years |

## Provider reconciliation, not a real-world jump

In 2023, U.S. period life expectancy is 78.40 in NCHS, 78.39 in WDI and 79.30 in UN WPP 2024. These are distinct provider estimates/vintages, not three observations of a change in the same year. The full overlap is in the [source reconciliation](life_expectancy_source_comparison.csv). The main national analysis retains NCHS; the selected-country comparison retains WDI consistently for all countries.

## Sensitivity: the predefined G7 instead of chosen peers

The six benchmark countries above were chosen by the analyst. To remove that discretion, the same provider file is compared across the fixed G7 membership over 2011-2025. Positions are a descriptive ordering of real output growth within a fixed club, not a technology ranking or welfare comparison.

| Position | Country | Real GDP/person change |
| --- | --- | --- |
| 1 | United States | +27.7% |
| 2 | Japan | +16.0% |
| 3 | United Kingdom | +13.2% |
| 4 | France | +10.1% |
| 5 | Germany | +8.4% |
| 6 | Italy | +8.4% |
| 7 | Canada | +8.0% |

## Household income on a common definition

Output growth is not household income. The World Bank Poverty and Inequality Platform publishes median income per person after taxes and benefits, in 2021 PPP dollars, with survey comparability spells. Annualised growth over 2012-2019 is compared only where both endpoints share one spell; the window ends before the pandemic for that reason.

| Position | Country | Annualised growth | Status |
| --- | --- | --- | --- |
| 1 | United States | +2.75% | same comparability spell |
| 2 | Germany | +1.72% | same comparability spell |
| 3 | United Kingdom | +1.62% | same comparability spell |
| 4 | Italy | +1.49% | same comparability spell |
| 5 | Canada | +0.99% | same comparability spell |
| 6 | France | +0.31% | same comparability spell |
| 7 | Japan | +0.04% | same comparability spell |
| - | South Korea | N.A. | excluded: spell break or missing endpoint |

![Peer median income growth](../publication/substack/peer_median_income.png)

This per-person disposable-income median is a different concept from the Census household money-income median in the national chapter; the two are not spliced. [Spell-level data](../data/processed/peer_median_income_pip.csv) · [Growth comparison](peer_median_income_growth.csv)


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
