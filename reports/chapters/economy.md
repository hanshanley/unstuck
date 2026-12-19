# Economy, productivity and household prosperity

**Key takeaway:** Since 2011, output-per-hour growth has averaged 1.63 log points a year versus 2.74 in 1947-1973 and 1.43 in the 1973-1995 slowdown. The faster 2.25% pace in 2019-2025 is too short to establish a new regime.

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | GDP/productivity cross-checks, not frontier capability. |
| Deployment | All 63 industries; counts, fixed/end-period weights and concentration. |
| Benefit | Real median household income: +2.5% in 2019-2025; money-income Gini change +0.006. |
| Attribution | Exploratory temporal inference/accounting; no causal AI effect. |

## Counterevidence and interpretation limits

GDP/person and household income have different populations, deflators and meanings. Their growth gap is not an inequality decomposition. CPS processing/questionnaire changes limit pre-2017 comparisons. Source income sampling errors are not supplied in the FRED extract.

![Economy, productivity and household prosperity](../../publication/substack/era_growth.png)

![Economy, productivity and household prosperity](../../publication/substack/productivity.png)

![Economy, productivity and household prosperity](../../publication/substack/rate_comparison.png)

![Economy, productivity and household prosperity](../../publication/substack/income_uncertainty.png)

![Economy, productivity and household prosperity](../../publication/substack/household_income.png)


## Data and reproduction

[productivity_annual](../../data/processed/productivity_annual.csv) · [total_factor_productivity_annual](../../data/processed/total_factor_productivity_annual.csv) · [household_income_annual](../../data/processed/household_income_annual.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
