# Questions, inference and counterevidence

## The argument being tested

Primary reference: Peter Thiel, [The End of the Future, 3 October 2011](https://www.nationalreview.com/2011/10/end-future-peter-thiel).
The following is this project's paraphrased operationalisation, not a quotation
or a claim that the essay proposed these exact statistical tests.

| Question | Appropriate test | What is not sufficient |
| --- | --- | --- |
| Has progress slowed relative to earlier physical/economic advances? | Compare native-unit improvement rates, historical trajectories and credible era sensitivities | Showing that output is higher than in 1945 |
| Is computing exceptional relative to other fields? | Explicit digital-production groupings, non-digital results and direct physical-world outcomes | Relabelling all information or professional services as AI |
| Are capabilities being translated into widely available services? | Deployment, use, access, service quality and final delivery costs | Equipment costs, research spending or a successful demonstration alone |
| Does progress improve prosperity and people's lives? | Typical-household income, distribution, health and essential-service affordability alongside output | GDP per person alone or one improving disease |
| Did a particular technology cause an outcome? | A defensible scoped intervention/counterfactual design or assessed causal study | A national before/after comparison, TFP residual or an experience curve |

The original argument already makes an exception for computing. A literal
absence of non-computing progress is also a different, stronger claim than a
slowdown or uneven diffusion. Evaluate each proposition rather than count
favourable examples or announce a single numerical probability of being unstuck.

## What the first inference layer estimates

`metrics.toml` identifies the native-unit series, improvement direction,
measurement role and registered definition breaks. Panel keys prevent the
63-industry account from being collapsed into one arbitrary annual series.
`claims.toml` binds reviewed interpretations to specific metrics and records
counterevidence and the evidence that would change the interpretation.

For positive index levels, annual rates are `100 * log(level_t / level_(t-1))`.
The macro contrast is the post-period mean minus the pre-period mean, in annual
log-growth percentage points. These are not differences of aggregate sector
contributions. Native differences, such as life-expectancy years, remain in their
own units. Lower-is-better metrics reverse direction only when explicitly
reporting improvement rates. Missing years and registered definition breaks
make an affected window unavailable, not zero.

The primary **exploratory** family compares 1997-2011 with 2011-latest for
labor productivity, private nonfarm TFP and real GDP/person. The adjacent periods
avoid pretending separated historical eras are consecutive observations for
autocovariance estimation. The post-2019 comparison and post-2021 sensitivities
are separate; they are not selected as the sole headline because they look better.
Earlier era comparisons remain descriptive context.

OLS on annual rates with an intercept and period indicator estimates the mean
contrast. Approximate 95% intervals use HAC covariance, the registered lag
(initially 2), finite-sample correction and a t reference distribution. Adjacent
lags are sensitivity checks. Holm adjustment covers the three primary raw
p-values, controlling the family-wise error criterion without assuming the
macro measures are independent. Unadjusted intervals are identified as such.

These intervals describe a conditional model of temporal variability. They do
not include source measurement error, revisions or model-selection uncertainty.
Stable within-regime means and sufficiently weak dependence are assumptions,
not results established by fitting the regression. Small samples and exceptional
shocks limit the approximation. The minimum of eight annual changes per regime
is a conservative reporting guard, not a theorem about power or durability.
Shorter comparisons retain the effect size but no confidence interval/p-value.
An exactly fitted deterministic trajectory does not get invented stochastic
precision. Non-rejection of a difference is not an equivalence test.

The data and earlier windows have already been inspected. This is not a
retroactive preregistration or a causal structural-break design. New tests,
alternate specifications and source revisions must remain identifiable.

## Breadth and concentration

Positive growth, faster growth, industry count, economic coverage and contribution
concentration answer different questions. Publish them together. Fixed-2011 and
endpoint nominal value-added weights come from the same integrated account, not
real-output or household-welfare weights. Whole-account and within-group shares
have explicit denominators; unobserved members are reported rather than silently
reweighted. Counts describe the observed accounting universe and have no naive
binomial sampling interval.

Core ICT uses production-account codes 334, 514 and 5415. The broader sensitivity
adds 511 and 513, whose publishing/software and broadcasting/telecom components
are mixed. Neither grouping is all AI, nor does it mean other industries do not
use computing. A separate sensitivity excludes selected imputation/quality/
nonmarket-sensitive sectors. It is not labelled the true or error-free economy.

Concentration divides the largest positive contributions by either all positive
contributions or the net total including negative offsets. The latter can exceed
100%; it must not be presented as a share of all technological progress. Current
and experimental historical account vintages are never spliced.

## Narrative and release integrity

Every headline has exact metric references, a source-manifest hash, scope,
inference type and contrary evidence in `reports/claims.json`. Numeric prose is
generated from the same result objects as the figures. Directional guards stop
a reviewed interpretation silently surviving a reversed result. Statistical
library versions, dependency lock, analytical code and research configuration
are fingerprinted; changes require rebuilding the analysis.

The causal-study and international-comparison tracks are separate additions.
No coefficient in this first rate comparison is called an effect of AI,
renewables, sequencing or a national technology regime.
