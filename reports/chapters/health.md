# Biotechnology, treatment and population health

**Key takeaway:** Cancer mortality changed -17.9% since 2011, while NCHS period life expectancy gained 0.3 years through 2024. The pre-pandemic 2011-2019 gain was 0.1 years, so the flattening is not solely a result of choosing the pandemic trough as the endpoint.

[Synthesis](../overview.md) · [All sectors](../../sectors/README.md) · [Coverage map](../sector_outcome_coverage.md)

## Keep the evidence chain separate

| Role | Evidence and scope |
| --- | --- |
| Capability | NHGRI production costs to May 2022, not clinical prices. FDA approved 41.6 new molecular entities a year in 2011-2022 vs 23.9 in 2004-2010 (same definition; rate ratio 1.74, 95% interval 1.33-2.28). |
| Deployment | National uptake/access are not inferred from approvals or cost. |
| Benefit | Observed age-adjusted cancer mortality and national period life tables; selected randomized clinical endpoints are assessed separately. |
| Attribution | FOURIER/DAPA-HF identify scoped treatment contrasts; EVOLVE supplies a primary-null counterexample. These do not identify a genomics effect on national mortality or all healthcare productivity. |

## Counterevidence and interpretation limits

Prevention, smoking, cardiovascular disease, injuries, public health, access and other causes affect population outcomes. Period estimates are not cohort forecasts. International WDI/UN/NCHS differences are reconciled rather than spliced. Drug-trial benefits do not establish national uptake, net cost-effectiveness or the absence of harms.

![Biotechnology, treatment and population health](../../publication/substack/drug_approvals.png)

![Biotechnology, treatment and population health](../../publication/substack/sequencing.png)

![Biotechnology, treatment and population health](../../publication/substack/cancer_mortality.png)

![Biotechnology, treatment and population health](../../publication/substack/life_expectancy.png)


[Assessed studies and design gates](../causal_evidence.md).

[Peer longevity and provider reconciliation](../international.md).


## Data and reproduction

[fda_new_molecular_entities_annual](../../data/processed/fda_new_molecular_entities_annual.csv) · [sequencing_costs](../../data/processed/sequencing_costs.csv) · [cancer_mortality_annual](../../data/processed/cancer_mortality_annual.csv) · [life_expectancy_annual](../../data/processed/life_expectancy_annual.csv) · [Definitions and sources](../../data/README.md).

Rebuild from the repository root with `python -m unstuck analyze` and `python -m unstuck charts`. The complete bundle includes source responses, all selected observations, exact plotted data, methods and code. Unmeasured outcomes remain gaps, not evidence of no progress.
