# Computing and AI: hardware slowed while AI compute accelerated

**Key takeaway:** Transistors per chip doubled every 2.1 years after 2011, against 1.7 in 1995-2011, and memory prices halved every 7.0 years, against 1.4; 5 of 6 registered computing measures slowed. Training compute of the largest AI model grew about 4.5 times a year. Peak AI-accelerator performance per release-price dollar doubled every 2.0 years at each chip's best precision (95% interval 1.6-2.5), but only every 4.7 years at FP32. A randomized writing experiment found 40% less task time and 18% higher rated quality. Neither is a national AI effect.

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | The technology panel's six computing series, Epoch AI accelerator price-performance and one controlled writing-task result. |
| Deployment | Representative firm workflow use is not established by experimental exposure or self-reported follow-up adoption. |
| Benefit | Studied task time/rated quality; not measured GDP spillovers. |
| Attribution | Random assignment to availability, not identical actual usage. Published estimates, not our participant-level reanalysis. |

## Counterevidence and interpretation limits

Short incentivised tasks, selected college-educated participants, control-group usage and evaluator scores limit transportability. Peak FLOP/s at list price is not delivered performance or AI capability, and much of the best-precision trend comes from lower-precision formats. Near-flat BEA investment prices alone would not establish a slowdown; the panel's transistor, supercomputer, memory and disk series are needed alongside it. Computing progress alone cannot refute a thesis that already allows it.

![Computing and AI: hardware slowed while AI compute accelerated](../../publication/substack/computing_frontier.png)

![Computing and AI: hardware slowed while AI compute accelerated](../../publication/substack/hardware_price_performance.png)

![Computing and AI: hardware slowed while AI compute accelerated](../../publication/substack/computer_prices.png)


[Assessed studies and design gates](../causal_evidence.md).


## Data and reproduction

[technology_series](../../data/processed/technology_series.csv) · [ml_hardware_price_performance](../../data/processed/ml_hardware_price_performance.csv) · [computer_investment_prices_annual](../../data/processed/computer_investment_prices_annual.csv) · [industry_productivity_annual](../../data/processed/industry_productivity_annual.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
