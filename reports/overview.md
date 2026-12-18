# Has technological progress become unstuck?

**Real progress is evident, but it is uneven across technologies, industries and final outcomes. The evidence supports sectoral advances more clearly than a durable, broad-based post-2011 acceleration.** This is not a verdict that nothing improved: it distinguishes cheaper capabilities, actual deployment and improvements in people's lives. Computing alone cannot settle an argument that already allows computing progress.

The main study is U.S.-focused and framed from 1945, not a reconstruction of every measure back to that year. This synthesis is exploratory and source-backed; its claims have different scopes and are not votes in a composite index. [Technical baseline](pilot.md) · [All sectors](../sectors/README.md) · [Research contract](../research/README.md)

## Key takeaways

### 1. Rising output is not the same as a new growth regime

Output/hour grew 2.25% a year in 2019-2025, against 1.19% in 2011-2019 and 2.78% in 1947-1973. Recent improvement must be tested against temporary shocks and longer windows.

**Inference:** observed/derived fact. **Limit:** The recent period contains pandemic composition effects; neither productivity nor GDP identifies the causal contribution of technology.

**Counterevidence:** Shorter and longer recent windows disagree about the pace; postwar growth provides a more demanding comparator than the weak 2010s.

**What would change the interpretation:** A persistent, robust acceleration in improvement rates, corroborated across output, inputs and final outcomes.

![Rising output is not the same as a new growth regime](../publication/substack/productivity.png)

### 2. Breadth looks different when industries are counted or economically weighted

37 of 63 industries had positive measured TFP growth in 2019-2024, versus 39 in 2011-2019. With fixed 2011 nominal weights, positive industries cover 66.7% of the account versus 77.8% before. The mean TFP contribution moved from 0.464 to 0.860 pp/year.

**Inference:** accounting decomposition. **Limit:** These are unweighted counts from an observed accounting universe, not independent samples or a direct welfare measure.

**Counterevidence:** Industry acceleration, positive growth, economic coverage and contribution concentration are different concepts; imputation-sensitive property output contributes substantially.

**What would change the interpretation:** Broad improvement across non-digital activities that remains visible under economic weights and alternative groupings.

![Breadth looks different when industries are counted or economically weighted](../publication/substack/breadth_diffusion.png)

### 3. Plant costs, deployment and household prices answer different questions

In LBNL's changing project sample, preliminary 2025 solar capex per DC watt changed -72.3% since 2011. Wind plus utility-scale solar reached 17.2% of generation, while real residential electricity prices changed +3.1%.

**Inference:** observed/derived fact. **Limit:** Latest solar costs are preliminary and sample composition changes; installed PV cost is not the cost of reliable delivered electricity.

**Counterevidence:** Retail prices include delivery and other costs. Their co-movement does not estimate what prices would have been without renewables.

**What would change the interpretation:** Consistent evidence on delivered system cost, reliability, bills and household affordability, not equipment prices alone.

![Plant costs, deployment and household prices answer different questions](../publication/substack/electricity.png)

### 4. Disease-specific progress is not the whole population-health story

Age-adjusted cancer mortality changed -17.9% since 2011, while period life expectancy gained 0.3 years through 2024. The pre-pandemic 2011-2019 life-expectancy gain was also small: 0.1 years.

**Inference:** observed/derived fact. **Limit:** Period life expectancy is not a birth-cohort forecast; neither series attributes national outcomes to sequencing or any particular treatment.

**Counterevidence:** Prevention, smoking, cardiovascular disease, injuries, public health and access can change the aggregate picture.

**What would change the interpretation:** Broader disease/age-specific improvements, equitable treatment uptake and credible evidence connecting interventions to their appropriate outcomes.

![Disease-specific progress is not the whole population-health story](../publication/substack/life_expectancy.png)

### 5. Delivery time tests a different part of physical-world progress

Published mean one-unit building duration moved from 6.6 months in 2011 to 7.4 in 2025, a +12.1% change.

**Inference:** observed/derived fact. **Limit:** Completion cohorts, building size/mix, financing and weather affect duration; this excludes permitting time and is not a construction-cost or output/hour estimate.

**Counterevidence:** The latest mean is below the pandemic-era peak; a longer comparison does not imply continuous deterioration.

**What would change the interpretation:** Better fixed-quality construction costs, delivery, housing access and infrastructure outcomes across multiple windows.

![Delivery time tests a different part of physical-world progress](../publication/substack/construction_time.png)

### 6. Lower relative fares are a genuine but narrow price outcome

Published airline fares relative to all-items CPI changed -41.1% since 2011; the last endpoint with 12 available monthly observations gives -38.3%.

**Inference:** observed/derived fact. **Limit:** Official annuals are retained despite October 2025 unavailability; this is not dollars per trip, income affordability, journey time or all freight/transport.

**Counterevidence:** Competition, energy, regulation, taxes and service quality also affect prices; earlier history is less favourable to a simple continuous-decline narrative.

**What would change the interpretation:** Corroborating safety, access, journey-time and passenger/freight service evidence.

![Lower relative fares are a genuine but narrow price outcome](../publication/substack/airline_fares.png)

### 7. Computing needs a capability measure, not just an accounting price index

The BEA computer-investment price index changed -0.24% in 2011-2025. That does not establish an equivalent change in fixed-task compute performance, software capability or AI adoption.

**Inference:** hypothesis. **Limit:** Quality adjustment and equipment composition matter. The original stagnation argument already allows computing progress.

**Counterevidence:** A nearly flat investment price index can coexist with better performance on particular tasks; it is not evidence that computing stopped improving.

**What would change the interpretation:** Stable-quality task cost/performance, representative adoption and credible measured workflow benefits, kept distinct from national spillovers.

![Computing needs a capability measure, not just an accounting price index](../publication/substack/computer_prices.png)

## Is there evidence of acceleration?

The primary exploratory comparison uses 1997-2011 versus 2011-latest annual log-growth rates for three macro measures. The weak 2010s versus the post-2019 period is reported separately, not selected as the sole test. Intervals describe conditional temporal variability, not uncertainty in the published source measurements or a causal technology effect. Non-rejection is not proof of no change.

| Measure | Periods | Log-growth change (pp/year) | Approx. 95% interval | Status |
| --- | --- | --- | --- | --- |
| labor_productivity | 1997-2011 vs 2011-2025 | -0.99 | [-2.01, +0.02] | approximate_HAC_interval |
| labor_productivity | 2011-2019 vs 2019-2025 | +1.05 | Not reported | short_regime_descriptive_only |
| tfp | 1997-2011 vs 2011-2025 | -0.25 | [-1.02, +0.51] | approximate_HAC_interval |
| tfp | 2011-2019 vs 2019-2025 | +0.44 | Not reported | short_regime_descriptive_only |
| gdp_person | 1997-2011 vs 2011-2025 | +0.45 | [-0.92, +1.82] | approximate_HAC_interval |
| gdp_person | 2011-2019 vs 2019-2025 | +0.12 | Not reported | short_regime_descriptive_only |

Model-based temporal uncertainty, not source measurement error. HAC/t intervals are approximate. 8 years per regime is a reporting guard, not proof of durability. Primary lag=2; neighbouring lags are sensitivity checks. Holm family-wise correction covers the three primary macro comparisons only. Inference assumes stable regime means and sufficiently weak temporal dependence; it does not itself establish a permanent structural growth regime.

![Post-2011 macro rate comparisons](../publication/substack/rate_comparison.png)

[All contrasts, raw/adjusted p-values and lag sensitivities](rate_comparisons.csv) · [Native-unit improvement windows](improvement_windows.csv)

## How wide are the gains?

[Industry distributions and economic coverage](breadth_coverage.csv) retain both fixed 2011 and endpoint nominal weights, the entire account and explicitly labelled grouping sensitivities. [Contribution concentration](contribution_concentration.csv) separates positive contributions from negative offsets: a share of the net total is not the same as a share of positive gains.

Nominal accounting weights, not real-output, population or welfare weights. Exclusions are sensitivity analyses, not a corrected economy. These observed industry counts have no binomial sampling confidence interval.

## What this does and does not settle

The available evidence contradicts a literal claim of no meaningful progress outside computing, but that is weaker than disproving a claim about slower, uneven or poorly distributed progress. Household distribution, representative adoption, direct service quality and credible intervention evidence are needed to distinguish these claims. No regression here identifies AI's contribution or the causal effect of a national technology regime. Published causal evidence and international benchmarks belong in separate, scoped analyses, not an unexplained confidence badge.

[Claim ledger with exact metric references](claims.json) · [Complete data, code and figures](../downloads/unstuck-pilot.zip)
