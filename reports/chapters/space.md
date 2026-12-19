# Space launch: a long stall, then a break

**Key takeaway:** The cheapest launch to low Earth orbit was $5,400/kg with Saturn V in 1967 and $5,100 with Zenit 2 in 1985, then fell to $2,600 with Falcon 9 in 2010 and $1,500 with Falcon Heavy in 2018 (constant 2021 dollars).

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | CSIS dedicated-launch cost per kg by vehicle, an engineering-cost frontier. |
| Deployment | Launch counts and realised prices with reuse are not measured here. |
| Benefit | Indirect: cheaper launch enables services such as satellite broadband, which are not measured. |
| Attribution | A descriptive frontier; it does not identify which design, management or policy changes caused the break. |

## Counterevidence and interpretation limits

Estimates at each vehicle's first launch, not prices over its life. The series ends with vehicles first launched in 2019, so later reuse gains and newer vehicles are absent. The post-stall frontier is Falcon 9 and Falcon Heavy alone.

![Space launch: a long stall, then a break](../../publication/substack/launch_costs.png)


## Data and reproduction

[launch_cost_vehicles](../../data/processed/launch_cost_vehicles.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
