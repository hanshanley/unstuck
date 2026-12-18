# Energy: plant cost, deployment, delivery and environmental outcomes

**Key takeaway:** Preliminary PV capex changed -72.3% since 2011, wind/utility-solar generation reached 17.2%, and real residential prices changed +3.1%. Energy CO2 per person changed -17.7%.

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | Sampled PV installation costs; modeled LCOE kept separate. |
| Deployment | Wind/utility-solar generation, excluding rooftop output. |
| Benefit | IEEE all-event SAIDI: 209.0 to 269.2 minutes/customer/year in 2015-2025; without major-event days: 117.0 to 125.3. The fixed-use cost/income benchmark moves from 1.89% to 1.98% in 2019-2025; it is not observed household energy burden. |
| Attribution | No causal effect of renewables is inferred from national co-movement. |

## Counterevidence and interpretation limits

Event classification, utility coverage and weather affect reliability. Electricity prices are not total bills. The affordability illustration uses same-year nominal prices and income, not mixed real deflators. Energy CO2 excludes other GHGs and embodied imports. Preliminary solar sample mix, grid/storage costs, land and financing matter.

![Energy: plant cost, deployment, delivery and environmental outcomes](../../publication/substack/electricity.png)

![Energy: plant cost, deployment, delivery and environmental outcomes](../../publication/substack/electricity_reliability.png)

![Energy: plant cost, deployment, delivery and environmental outcomes](../../publication/substack/energy_co2.png)


## Data and reproduction

[solar_capex_annual](../../data/processed/solar_capex_annual.csv) · [electricity_mix_annual](../../data/processed/electricity_mix_annual.csv) · [electricity_reliability_annual](../../data/processed/electricity_reliability_annual.csv) · [electricity_affordability_benchmark](../../data/processed/electricity_affordability_benchmark.csv) · [energy_co2_per_person_annual](../../data/processed/energy_co2_per_person_annual.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
