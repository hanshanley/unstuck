# Computing and AI: task capability versus realised use

**Key takeaway:** Peak AI-accelerator performance per release-price dollar doubled every 2.0 years at each chip's best precision (95% interval 1.6-2.5), but only every 4.7 years at FP32. A randomized writing experiment found 40% less task time and 18% higher rated quality. Neither is a national AI effect.

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | Epoch AI accelerator price-performance (fixed-task proxy) and one controlled writing-task result; the BEA hardware price index is cost context. |
| Deployment | Representative firm workflow use is not established by experimental exposure or self-reported follow-up adoption. |
| Benefit | Studied task time/rated quality; not measured GDP spillovers. |
| Attribution | Random assignment to availability, not identical actual usage. Published estimates, not our participant-level reanalysis. |

## Counterevidence and interpretation limits

Short incentivised tasks, selected college-educated participants, control-group usage and evaluator scores limit transportability. Peak FLOP/s at list price is not delivered performance or AI capability, and much of the best-precision trend comes from lower-precision formats. Near-flat BEA investment prices do not establish computing stagnation. Computing progress alone cannot refute a thesis that already allows it.

![Computing and AI: task capability versus realised use](../../publication/substack/hardware_price_performance.png)

![Computing and AI: task capability versus realised use](../../publication/substack/computer_prices.png)


[Assessed studies and design gates](../causal_evidence.md).


## Data and reproduction

[ml_hardware_price_performance](../../data/processed/ml_hardware_price_performance.csv) · [computer_investment_prices_annual](../../data/processed/computer_investment_prices_annual.csv) · [industry_productivity_annual](../../data/processed/industry_productivity_annual.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
