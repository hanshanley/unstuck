# Has technological progress become unstuck?

**Technology has not stalled, but it has not broadly accelerated either. Since 2011 the fastest progress has moved from computer hardware to AI scale-up and energy.** Of 13 registered technology series that can be tested against 1995-2011, 4 improved faster after 2011, 6 more slowly and 3 showed no detectable change. In computing, the domain the stagnation argument conceded, improvement slowed for transistors per chip, fastest supercomputer, memory price, disk price and computer prices (BEA); only AI training compute accelerated, mainly because budgets grew. Beyond computing, solar module price, onshore wind cost and fossil plant fuel per kWh improved faster, corn yield, new-vehicle fuel economy and launch cost to orbit kept their pace and genome sequencing cost slowed. Real R&D investment is 8.2 times its postwar level, yet TFP growth per research dollar is 5% of what it was. The payoff in the wider economy is modest: output-per-hour and TFP growth since 2011 are 1.1 and 1.0 percentage points a year below their 1947-1973 pace, and outcomes are mixed. From 2011, or the first later comparable year after a definition break, these improved: output per hour, real GDP per person, period life expectancy, cancer mortality (age-adjusted), relative airline fares, real median household income and energy CO2 per person. These worsened: real residential electricity price, one-unit building duration, household income Gini, fixed-use electricity / income, grade 4 NAEP score, mathematics and grade 4 NAEP score, reading. The direction of outage duration (SAIDI, all events) depends on the baseline year.

The main study is U.S.-focused and framed from 1945, not a reconstruction of every measure back to that year. This synthesis is exploratory and source-backed; its claims have different scopes and are not votes in a composite index. [Technical baseline](pilot.md) · [All sectors](../sectors/README.md) · [Research contract](../research/README.md)

## Technology: has the rate of improvement changed?

Each row is a registered technology series in its own units. Rates are log-linear trend slopes in log points a year, signed so that improvement is positive (for prices, a fall). The change compares 2011-latest with 1995-2011, with Newey-West HAC 95% intervals and Holm-adjusted p-values across series. The series, eras and rule were [fixed before the rates were computed](../research/technology.toml).

| Technology | Realm | 1995-2011 | Since 2011 | Change [95% interval] | Holm p | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Transistors per chip | computing | 39.9 | 32.8 | -7.1 [-11.2, -2.9] | 0.017 | slower |
| Fastest supercomputer | computing | 65.7 | 37.2 | -28.6 [-32.3, -24.9] | 0.000 | slower |
| Memory price | computing | 48.9 | 9.9 | -39.1 [-48.3, -29.8] | 0.000 | slower |
| Disk price | computing | 56.4 | 12.0 | -44.5 [-52.8, -36.2] | 0.000 | slower |
| Computer prices (BEA) | computing | 14.0 | 0.1 | -13.9 [-17.3, -10.6] | 0.000 | slower |
| AI training compute | computing | 52.9 | 150.3 | +97.5 [+58.8, +136.1] | 0.001 | faster |
| Solar module price | beyond computing | 7.2 | 16.2 | +9.0 [+4.5, +13.5] | 0.004 | faster |
| Onshore wind cost | beyond computing | 4.5 | 9.8 | +5.3 [+3.5, +7.1] | 0.000 | faster |
| Fossil plant fuel per kWh | beyond computing | 0.5 | 0.8 | +0.4 [+0.2, +0.5] | 0.000 | faster |
| Corn yield | beyond computing | 1.6 | 1.5 | -0.1 [-1.3, +1.1] | 0.838 | no detectable change |
| New-vehicle fuel economy | beyond computing | 0.6 | 1.2 | +0.6 [-0.1, +1.4] | 0.247 | no detectable change |
| Launch cost to orbit | beyond computing | 2.5 | 6.4 | +3.9 [-2.9, +10.8] | 0.429 | no detectable change |
| Genome sequencing cost | beyond computing | 98.3 | 29.4 | -68.9 [-95.0, -42.9] | 0.001 | slower |

![Technology improvement rates by era](../publication/substack/technology_rates.png)

[Every era, the postwar comparison, endpoint cross-checks and each series' limitations](technology.md)

## Key takeaways: technology

<a id="computing_slowdown"></a>

### 1. Computing hardware improved more slowly after 2011, not faster

5 of 6 registered computing measures improved more slowly after 2011 than in 1995-2011, with 95% intervals that exclude no change. Transistors per chip doubled every 2.1 years, against 1.7; the fastest supercomputer every 1.9 years, against 1.1. Memory prices per terabyte halved every 7.0 years, against 1.4, and disk prices every 5.8, against 1.2. BEA's quality-adjusted computer price index fell 0.1 log points a year, against 14.0.

**Inference:** statistical trend inference. **Limit:** 1995-2011 includes the late-1990s speed-up in chip improvement, a demanding benchmark: against 1973-1995, transistor growth since 2011 is similar (33 log points a year then, 33 since 2011). Transistor counts and benchmark peaks are not delivered performance, and BEA's index depends on its quality adjustment.

**Counterevidence:** AI training compute accelerated over the same years, and machine-learning accelerators doubled peak price-performance about every 2.0 years at their best precision.

**What would change the interpretation:** Faster gains in fixed-task performance per dollar, or memory and storage price declines returning to their pre-2011 pace.

![Computing hardware improved more slowly after 2011, not faster](../publication/substack/computing_frontier.png)

<a id="ai_compute"></a>

### 2. The exception is AI: training compute accelerated, mostly through bigger budgets

Training compute of the largest notable AI model grew 150 log points a year since 2011 (about 4.5 times a year), against 53 in 1995-2011 (difference +97, 95% interval +59 to +136). Peak price-performance of machine-learning chips improved about 35 log points a year, so roughly 115 log points a year, 76% of the growth, came from more chips, longer training runs and larger budgets rather than cheaper computation.

**Inference:** accounting decomposition. **Limit:** Approximate accounting: the chip trend covers 2008-2025 at peak throughput and list price, and compute is for the largest model each year on Epoch AI's notable-model list. Training compute is an input to AI capability, not capability itself.

**Counterevidence:** Algorithmic efficiency, which cuts the compute needed for a given capability, is not measured here and would make effective progress faster than compute alone. Spending growth can stop as easily as it started.

**What would change the interpretation:** Direct measures of capability per unit of compute, or a sustained slowdown in frontier training budgets.

![The exception is AI: training compute accelerated, mostly through bigger budgets](../publication/substack/technology_rates.png)

<a id="energy_acceleration"></a>

### 3. Energy technologies improved faster after 2011

Solar module prices fell 16 log points a year since 2011, against 7 in 1995-2011, and onshore wind's levelized cost 9.8 against 4.5. U.S. fossil power plants cut the fuel burned per kWh by 0.84 log points a year, against 0.47. For all three, the 95% interval for the change excludes zero.

**Inference:** statistical trend inference. **Limit:** Module prices and new-project costs are global and are not the cost of firm delivered power. The heat rate is a fleet average, so part of its gain is the shift from coal to gas plants rather than better plants of a given type.

**Counterevidence:** Real U.S. residential electricity prices changed +3.1% since 2011: cheaper generating equipment has not yet reached household bills.

**What would change the interpretation:** Delivered system costs including storage and transmission, and household prices that fall with equipment costs.

![Energy technologies improved faster after 2011](../publication/substack/physical_frontier.png)

<a id="physical_pace"></a>

### 4. Beyond energy, physical and biological technologies did not speed up

Since 2011, corn yields grew 1.5 log points a year, against 1.6 in 1995-2011 and 4.1 in 1947-1973; new-vehicle fuel economy 1.2 against 0.6; and the cheapest launch cost to orbit fell 6.4 against 2.5. None of these changes from 1995-2011 is statistically distinguishable from zero, but corn yield growth is clearly below its postwar pace. Genome sequencing costs fell 29 log points a year, far below the 98 of the 2000s, when new sequencing methods arrived.

**Inference:** statistical trend inference. **Limit:** No detectable change is not proof of no change: launch costs end in 2019 and move only when a cheaper vehicle flies. Corn gains are close to constant in bushels, so log rates fall mechanically. Fuel economy is a fleet average shaped by regulation and the shift to trucks.

**Counterevidence:** Within this window launch cost per kg roughly halved twice, with Falcon 9 and Falcon Heavy; a step series can hide a genuine break that a trend test averages away.

**What would change the interpretation:** Faster yield, efficiency or launch-cost declines in post-2019 data, or fixed-quality measures such as realised prices for reusable launch.

![Beyond energy, physical and biological technologies did not speed up](../publication/substack/physical_frontier.png)

<a id="frontier_examples"></a>

### 5. On the argument's own physical examples, several frontiers moved after 2010

FDA approved 41.6 new molecular entities a year in 2011-2022, versus 23.9 in 2004-2010 under the same definition (rate ratio 1.74, 95% interval 1.33 to 2.28). The cheapest launch to low Earth orbit was $5,400/kg with Saturn V in 1967 and still $5,100 with Zenit 2 in 1985, before Falcon 9 cut it to $2,600 in 2010 and Falcon Heavy to $1,500 in 2018.

**Inference:** observed/derived fact. **Limit:** Approval counts measure output, not therapeutic value or R&D cost per approval. Launch costs are CSIS estimates per vehicle at first launch in constant 2021 dollars, not realised prices with reuse; the series ends with vehicles first launched in 2019.

**Counterevidence:** Approvals vary sharply by year and fell to 37 in 2022. Rising R&D cost per approval is not measured here. The launch break rests on Falcon 9 and Falcon Heavy alone.

**What would change the interpretation:** Value-weighted or cost-per-approval drug evidence, realised launch prices with reuse, and diffusion of these frontiers into ordinary services.

![On the argument's own physical examples, several frontiers moved after 2010](../publication/substack/launch_costs.png)

<a id="research_effort"></a>

### 6. Each research dollar buys far less measured productivity growth than after the war

Real U.S. research and development investment since 2011 averaged 8.2 times its 1948-1973 level, while private nonfarm TFP growth slowed from 1.86% to 0.84% a year. TFP growth per real R&D dollar is 5% of its postwar level (11% in 1995-2011).

**Inference:** observed/derived fact. **Limit:** This follows the logic of Bloom, Jones, Van Reenen and Webb (2020), 'Are ideas getting harder to find?', using BEA real R&D investment rather than deflated researcher counts. Aggregate R&D is not specific to any technology, includes work whose benefits TFP misses, and TFP is a residual.

**Counterevidence:** Several technology series held or raised their improvement rates despite this, so harder-to-find ideas have not meant uniformly slower technical progress.

**What would change the interpretation:** Faster TFP growth without a matching rise in R&D, or evidence that R&D increasingly produces quality gains that TFP does not measure.

![Each research dollar buys far less measured productivity growth than after the war](../publication/substack/research_effort.png)

## Does it reach the economy and people?

<a id="pace"></a>

### 7. Productivity growth since 2011 is below the postwar pace and close to the slowdown era

Since 2011, annual log growth in output per hour averaged 1.63 points, against 2.74 in 1947-1973: a gap of -1.12 (approximate 95% interval -2.09 to -0.14). For TFP the gap is -1.02 (-1.87 to -0.16). Output-per-hour growth is statistically indistinguishable from the 1973-1995 slowdown (1.43). The faster 2.25% a year in 2019-2025 is too short to test as a new regime.

**Inference:** statistical trend inference. **Limit:** Approximate HAC intervals; unadjusted intervals exclude zero but Holm-adjusted p-values across the three macro measures are 0.069 (output/hour) and 0.069 (TFP). The era test was added after a project critique and is exploratory. Productivity is not a pure technology measure.

**Counterevidence:** Real GDP per person since 2011 is not statistically distinguishable from its postwar pace, and 2019-2025 productivity growth was faster than in the 2010s. A longer post-2019 record could change the comparison.

**What would change the interpretation:** Several more years of sustained productivity growth near postwar rates, corroborated by TFP and by outcomes outside computing.

![Productivity growth since 2011 is below the postwar pace and close to the slowdown era](../publication/substack/era_growth.png)

<a id="breadth"></a>

### 8. Breadth looks different when industries are counted or economically weighted

37 of 63 industries had positive measured TFP growth in 2019-2024, versus 39 in 2011-2019. With fixed 2011 nominal weights, positive industries cover 66.7% of the account versus 77.8% before. The mean TFP contribution moved from 0.464 to 0.860 pp/year.

**Inference:** accounting decomposition. **Limit:** These are unweighted counts from an observed accounting universe, not independent samples or a direct welfare measure.

**Counterevidence:** Industry acceleration, positive growth, economic coverage and contribution concentration are different concepts; imputation-sensitive property output contributes substantially.

**What would change the interpretation:** Broad improvement across non-digital activities that remains visible under economic weights and alternative groupings.

![Breadth looks different when industries are counted or economically weighted](../publication/substack/breadth_diffusion.png)

<a id="energy"></a>

### 9. Plant costs, deployment and household prices answer different questions

Preliminary 2025 solar capex per DC watt changed -72.3% since 2011 in LBNL's changing sample, while real residential electricity prices changed +3.1%. Territorial energy CO2 per person changed -17.7% over the same baseline.

**Inference:** observed/derived fact. **Limit:** Latest solar costs are preliminary and sample composition changes; installed PV cost is not the cost of reliable delivered electricity.

**Counterevidence:** Retail prices include delivery and other costs. Their co-movement does not estimate what prices would have been without renewables.

**What would change the interpretation:** Consistent delivered-system costs and household burdens. Reliability and a fixed-usage affordability illustration are now measured, but they do not isolate a renewables effect.

![Plant costs, deployment and household prices answer different questions](../publication/substack/electricity.png)

<a id="health"></a>

### 10. Disease-specific progress is not the whole population-health story

Age-adjusted cancer mortality changed -17.9% since 2011, while period life expectancy gained 0.3 years through 2024. The pre-pandemic 2011-2019 life-expectancy gain was also small: 0.1 years.

**Inference:** observed/derived fact. **Limit:** Period life expectancy is not a birth-cohort forecast; neither series attributes national outcomes to sequencing or any particular treatment.

**Counterevidence:** Prevention, smoking, cardiovascular disease, injuries, public health and access can change the aggregate picture.

**What would change the interpretation:** Broader disease/age-specific improvements, equitable treatment uptake and credible evidence connecting interventions to their appropriate outcomes.

![Disease-specific progress is not the whole population-health story](../publication/substack/life_expectancy.png)

<a id="physical_services"></a>

### 11. Physical-world delivery is neither uniformly stuck nor uniformly improving

Mean one-unit building duration changed +12.1% since 2011, from 6.6 to 7.4 months. Relative airline fares changed -41.1%. These are different final-service outcomes, not votes in a technology score.

**Inference:** observed/derived fact. **Limit:** Building mix and completion cohorts affect duration. Fares are a relative CPI, not journey time or all freight. Neither identifies a causal innovation effect.

**Counterevidence:** Building duration is below its pandemic-era peak; lower fares can reflect competition, energy, taxes and service changes.

**What would change the interpretation:** Fixed-quality construction costs, transport safety/access and infrastructure delivery across robust windows.

![Physical-world delivery is neither uniformly stuck nor uniformly improving](../publication/substack/outcomes_overview.png)

<a id="households"></a>

### 12. Typical household income rose, but less than output per person

Real median household money income changed +2.5% in 2019-2025 (95% interval +0.4% to +4.6% from Census margins of error), versus +11.7% for real output per person. Since 2011, bridging Census's own method overlaps, the gain is +23.2% rather than the unadjusted +26.6%.

**Inference:** observed/derived fact. **Limit:** Census pretax household money income is not equivalised disposable income. The interval treats the 2019 and 2025 samples as independent. The bridged change assumes Census's 2013 and 2017 method effects were constant over time, as Census itself cautions.

**Counterevidence:** The two measures have different populations and deflators, so their gap is not an inequality decomposition. Pandemic-era nonresponse affected income collected in 2020.

**What would change the interpretation:** Comparable disposable-income, percentile and essential-service outcomes, not GDP alone.

![Typical household income rose, but less than output per person](../publication/substack/income_uncertainty.png)

<a id="agriculture"></a>

### 13. Substantial physical productivity progress predates the AI boom

USDA accounts estimate farm output at 3.10 times its 1948 level by 2023, with aggregate inputs changing +9.1%. Farm TFP is 2.84 times its initial level, but its 2011-2023 growth rate is slower than in 1948-1973.

**Inference:** accounting decomposition. **Limit:** TFP is an accounting residual, not an identified effect of mechanisation or biotechnology. Weather, composition, quality and unmeasured environmental costs matter.

**Counterevidence:** A large long-run gain is not evidence of renewed recent acceleration; food affordability, nutrition and environmental outcomes are separate.

**What would change the interpretation:** Sustained improvement in input efficiency, deployment and consumer/environmental outcomes, not production volume alone.

![Substantial physical productivity progress predates the AI boom](../publication/substack/farm_productivity.png)

<a id="peers"></a>

### 14. U.S. relative performance depends on the outcome

Over the common 2011-2025 window, real GDP/person changed +27.7% in the U.S., +13.2% in the UK and +36.8% in South Korea. Within the fixed G7, U.S. growth ranks 1 of 7. On World Bank median disposable income per person within one survey spell, U.S. growth of 2.75% a year over 2012-2019 ranks 1 of 7 comparable peers. In the matched 2024 WDI comparison, U.S. life expectancy is 78.9 years versus Japan's 84.0.

**Inference:** observed/derived fact. **Limit:** These preselected peers are not a representative global sample or an identified policy counterfactual. Country methods/vintages still vary.

**Counterevidence:** The U.S. outperforms several mature peers on output, while South Korea is an explicit catch-up comparator. Longevity magnitudes depend on the provider; the reconciliation is published.

**What would change the interpretation:** Harmonised, source-robust evidence about deployment and final benefits, with international household definitions kept distinct.

![U.S. relative performance depends on the outcome](../publication/substack/peer_gdp_growth.png)

<a id="learning"></a>

### 15. Measured learning has fallen, not risen, alongside new technology

NCES grade-4 national means in 2024 were -5.4 scale points in reading and -3.0 in mathematics relative to 2019, and -6.2 and -3.2 relative to 2011. NCES classifies all four differences as statistically lower.

**Inference:** observed/derived fact. **Limit:** Grade 4 only, repeated cohorts rather than individual learning, and subject-specific scale points rather than percentages. Nothing here attributes the decline to technology, the pandemic or school policy.

**Counterevidence:** Scores were broadly flat from 2011 to 2019, so most of the fall is recent. Older students, adults and skills outside reading and mathematics are not measured.

**What would change the interpretation:** Recovery across grades and long-term-trend assessments, plus credible evidence on how education technology affects learning.

![Measured learning has fallen, not risen, alongside new technology](../publication/substack/learning_outcomes.png)

## Is growth back to the postwar pace?

Comparing only adjacent recent windows asks a weak question: whether the 2010s were better than the 2000s. The argument being tested is about the postwar benchmark. Mean annual log growth by era, with approximate 95% HAC intervals:

| Measure | Era | Years | Mean growth (log points/year) | Approx. 95% interval |
| --- | --- | --- | --- | --- |
| Output per hour | Postwar boom | 1947-1973 | 2.74 | 2.23 to 3.25 |
| Output per hour | Slowdown | 1973-1995 | 1.43 | 0.83 to 2.02 |
| Output per hour | IT boom and aftermath | 1995-2011 | 2.54 | 1.88 to 3.21 |
| Output per hour | Since the essay | 2011-2025 | 1.63 | 0.81 to 2.44 |
| Private nonfarm TFP | Postwar boom | 1948-1973 | 1.86 | 1.14 to 2.58 |
| Private nonfarm TFP | Slowdown | 1973-1995 | N.A. | Not reported |
| Private nonfarm TFP | IT boom and aftermath | 1995-2011 | 1.07 | 0.47 to 1.67 |
| Private nonfarm TFP | Since the essay | 2011-2025 | 0.84 | 0.44 to 1.25 |
| Real GDP per person | Postwar boom | 1947-1973 | 2.47 | 1.48 to 3.47 |
| Real GDP per person | Slowdown | 1973-1995 | 1.80 | 0.71 to 2.89 |
| Real GDP per person | IT boom and aftermath | 1995-2011 | 1.52 | 0.25 to 2.79 |
| Real GDP per person | Since the essay | 2011-2025 | 1.78 | 1.23 to 2.32 |

| Measure | Since 2011 minus | Difference | Approx. 95% interval | Holm-adjusted p |
| --- | --- | --- | --- | --- |
| Output per hour | Postwar boom (1947-1973) | -1.12 | -2.09 to -0.14 | 0.069 |
| Output per hour | Slowdown (1973-1995) | +0.20 | -0.82 to +1.22 | 1.000 |
| Private nonfarm TFP | Postwar boom (1948-1973) | -1.02 | -1.87 to -0.16 | 0.069 |
| Real GDP per person | Postwar boom (1947-1973) | -0.69 | -1.87 to +0.48 | 0.225 |
| Real GDP per person | Slowdown (1973-1995) | -0.02 | -1.28 to +1.23 | 1.000 |

TFP has a SIC/NAICS link around 1987 that is registered as a definition break, so its slowdown-era mean is not computed rather than bridged. Era means of annual log growth with HAC standard errors per era. Era contrasts treat separated eras as independent and use a t reference with the smaller era's degrees of freedom, a conservative approximation. Holm correction is applied within each three-measure family. These era tests were added after the original analysis in response to the project critique: exploratory, not preregistered. 1947 is used instead of the 1945 wartime peak.

![Growth by era](../publication/substack/era_growth.png)

[Era means](era_growth_rates.csv) · [Era comparisons](era_comparisons.csv)

## Every registered measure, not only the takeaways

Headline takeaways are a selection. To show what the selection leaves out, every registered U.S. measure is listed with its change from 2011 (or the first later comparable year after a registered definition break) and whether that direction holds from 2007, 2011, 2015 and 2019. Directions are signs, not significance tests, and are not added up.

| Measure | Role | Window | Change | Direction | Baseline check | In takeaways |
| --- | --- | --- | --- | --- | --- | --- |
| Output per hour | outcome | 2011-2025 | +25.59% | improved | same direction from every comparable baseline | yes |
| Private nonfarm TFP | accounting | 2011-2025 | +12.54% | improved | same direction from every comparable baseline | yes |
| Real GDP per person | outcome | 2011-2025 | +28.24% | improved | same direction from every comparable baseline | yes |
| Period life expectancy | outcome | 2011-2024 | +0.30 years | improved | same direction from every comparable baseline | yes |
| Cancer mortality (age-adjusted) | outcome | 2011-2024 | -17.86% | improved | same direction from every comparable baseline | yes |
| Solar installation cost | capability | 2011-2025 | -72.30% | improved | same direction from every comparable baseline | yes |
| Wind and utility solar share | deployment | 2011-2025 | +14.18 pp | improved | same direction from every comparable baseline | yes |
| Real residential electricity price | outcome | 2011-2025 | +3.13% | worsened | same direction from every comparable baseline | yes |
| One-unit building duration | outcome | 2011-2025 | +0.80 months | worsened | same direction from every comparable baseline | yes |
| Relative airline fares | outcome | 2011-2025 | -41.14% | improved | same direction from every comparable baseline | yes |
| Computer investment price index | capability_context | 2011-2025 | -0.24% | improved | direction depends on baseline | no |
| FDA new molecular entity approvals | capability | 2011-2022 | +7.00 approvals | improved | direction depends on baseline | yes |
| Real median household income | outcome | 2019-2025 | +2.51% | improved | single comparable baseline; robustness untested | yes |
| Household income Gini | outcome | 2019-2025 | +0.006 Gini | worsened | single comparable baseline; robustness untested | yes |
| Fixed-use electricity / income | outcome | 2019-2025 | +0.08 pp | worsened | single comparable baseline; robustness untested | yes |
| Farm TFP | accounting | 2011-2023 | +8.96% | improved | same direction from every comparable baseline | yes |
| Energy CO2 per person | outcome | 2011-2025 | -17.67% | improved | same direction from every comparable baseline | yes |
| Outage duration (SAIDI, all events) | outcome | 2015-2025 | +60.20 minutes | worsened | direction depends on baseline | yes |
| Grade 4 NAEP score, mathematics | outcome | 2011-2024 | -3.19 scale points | worsened | same direction from every comparable baseline | yes |
| Grade 4 NAEP score, reading | outcome | 2011-2024 | -6.17 scale points | worsened | same direction from every comparable baseline | yes |

Endpoint changes in native units for every registered U.S. measure, not only those in the takeaways. Windows crossing a registered definition break are marked not like-for-like rather than computed. A direction is a sign, not a materiality or significance judgement, and directions are never added into a progress score. Roles differ: a capability price falling is not the same kind of evidence as a household outcome improving.

[Full baseline sensitivity](baseline_sensitivity.csv) · [Direction ledger](direction_ledger.csv)

## Registered tests on future data

The era tests above were added after seeing the data, so they cannot confirm themselves. On 2026-12-19 the project registered [confirmatory tests](../research/preregistration.toml) with fixed windows and decision rules, to be evaluated only when the data exist. Editing the registration changes a pinned hash and fails the test suite.

| Test | Question | Needs data through | Status |
| --- | --- | --- | --- |
| H1_productivity_pace | Is output-per-hour growth in 2025-2030 still below the 1947-1973 pace? | 2030 | awaiting data |
| H2_tfp_pace | Is private nonfarm TFP growth in 2025-2030 still below the 1948-1973 pace? | 2030 | awaiting data |
| H3_life_expectancy | Does NCHS period life expectancy in 2029 exceed its 2019 level by at least 0.5 years? | 2029 | awaiting data |
| H4_drug_approvals | Do FDA new molecular entity approvals in 2023-2027 exceed the 2004-2010 rate? | 2027 | awaiting data |
| H5_reading_recovery | Is the 2026 NAEP grade-4 national reading mean not lower than 2024? | 2026 | awaiting data |

[Status table](preregistration_status.csv)

## Is there evidence of economy-wide acceleration?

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

The available evidence contradicts a literal claim of no meaningful progress outside computing, but that is weaker than disproving a claim about slower, uneven or poorly distributed progress. Household and learning outcomes, selected peer comparisons and scoped randomized evidence now sharpen that distinction. Representative uptake and direct quality measures remain incomplete. No regression here identifies AI's contribution or the causal effect of a national technology regime. Experimental findings are assessed in [causal evidence](causal_evidence.md), including a primary-null trial and a mortality counterexample. [International benchmarks](international.md) retain matched periods and publish the provider reconciliation, not an unexplained confidence badge.

[Claim ledger with exact metric references](claims.json) · [Complete data, code and figures](https://github.com/hanshanley/unstuck/releases/latest/download/unstuck-pilot.zip)

## Thematic chapters and all-sector coverage

- [Economy, productivity and household prosperity](chapters/economy.md)
- [Energy: plant cost, deployment, delivery and environmental outcomes](chapters/energy.md)
- [Biotechnology, treatment and population health](chapters/health.md)
- [Computing and AI: hardware slowed while AI compute accelerated](chapters/computing.md)
- [Housing, construction and infrastructure delivery](chapters/built_environment.md)
- [Transport and logistics: a narrow price gain is not the whole system](chapters/transport.md)
- [Space launch: a long stall, then a break](chapters/space.md)
- [Agriculture and food: a substantial physical-production counterexample](chapters/agriculture.md)
- [Manufacturing, materials and automation: inspect the industries](chapters/manufacturing.md)
- [Learning, public services and market services](chapters/services.md)

[Every sector: outcome coverage and gaps](sector_outcome_coverage.md).
