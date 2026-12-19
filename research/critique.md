# Critique of the project and how each point was addressed

This is a self-critique of the study as published at commit `6ca4380`, written
before the changes it describes. Each item states the weakness, why it matters,
and the response: **fixed**, **partly addressed** or **accepted limitation**.
A second round of fixes followed, marked *Second round*. A third round
refocused the study on technology itself, marked *Third round*. The statuses
below are current.
Numbers quoted here refer to the December 2026 source snapshot; the generated
[synthesis](../reports/overview.md) is the authoritative, regenerated version.

## A. The question and the inference

### 1. The acceleration test asked a weak question — **fixed**

*Critique.* The primary test compared 1997–2011 with 2011–latest. That asks
whether the 2010s beat the IT-boom years, not whether growth has returned to
the postwar pace that the stagnation argument uses as its benchmark. Its wide
intervals made an inconclusive result almost guaranteed, and an inconclusive
result was then easy to read as "no evidence either way".

*Response.* [`inference.py`](../unstuck/inference.py) now estimates mean annual
log growth for four conventional eras (1947–1973, 1973–1995, 1995–2011,
2011–latest) with HAC standard errors, and contrasts the recent era against the
postwar boom and the 1973–1995 slowdown. Separated eras are treated as
independent, with a conservative t reference on the smaller era's degrees of
freedom, and Holm adjustment within each three-measure family. 1947 replaces
the 1945 wartime peak. See the [era section](../reports/overview.md#is-growth-back-to-the-postwar-pace)
and the [era chart](../publication/substack/era_growth.png).

*Result.* Output-per-hour and TFP growth since 2011 are about 1.1 and 1.0
points a year below their postwar means. Unadjusted approximate intervals
exclude zero; the Holm-adjusted p-value is 0.069, so the family-wise evidence
is suggestive rather than decisive at 5%. Output-per-hour growth is
statistically indistinguishable from the 1973–1995 slowdown. Real GDP per
person is not distinguishable from its postwar pace. This was added after the
original analysis and is labelled exploratory, not preregistered.

### 2. The headline conclusion was hard-coded — **fixed**

*Critique.* The opening verdict was a fixed string. A source refresh could
reverse the evidence and the README would still say the same thing.

*Response.* [`synthesis.overall_conclusion`](../unstuck/synthesis.py) now
generates the conclusion from results and refuses to build if any premise
stops holding: registered outcomes must be genuinely mixed, the postwar-pace
gap must remain below zero for both productivity measures, and the slowdown
comparison must still include zero. The era chart's headline is also derived
from the computed means. Tests in
[`test_critique_responses.py`](../tests/test_critique_responses.py) reverse each
premise and check that publication stops.

### 3. Takeaways were selected after seeing the data — **fixed**

*Critique.* Eight takeaways were chosen by the analyst with the results in
view. Nothing showed what the selection left out. Checking proved the concern
real: grade-4 reading and mathematics had both fallen, with NCES classifying
the declines as statistically significant, yet neither was a headline.

*Response.* [`robustness.py`](../unstuck/robustness.py) produces a
[direction ledger](../reports/direction_ledger.csv) for every registered U.S.
measure, flagging which appear in takeaways, and the synthesis prints it in
full. Learning is now a ninth takeaway. Directions are signs in native units,
shown with magnitudes and never summed into a score.

### 4. Results depended on 2011 as the baseline — **fixed**

*Critique.* 2011 is the essay's date, not a structural break. A different start
year could reverse a direction, and a long gain could hide a recent decline.

*Response.* The [baseline sensitivity table](../reports/baseline_sensitivity.csv)
recomputes every measure from 2007, 2011, 2015 and 2019, with a pre-pandemic
2019 endpoint where relevant. Windows crossing a registered definition break are
marked *not like-for-like* instead of computed. Each measure is classed as
same-direction, baseline-dependent, or untested when only one comparable
baseline exists, as for Census income after the 2013 and 2017 survey changes.
The computer investment price index and outage duration are baseline-dependent,
and the conclusion reports them separately rather than as gains or losses.

### 5. Recent windows are contaminated by the pandemic — **partly addressed**

*Critique.* 2019–2025 includes a composition-driven productivity jump and a
mortality shock; short post-2019 windows cannot separate them from trend.

*Response.* The ledger reports 2011–2019 alongside 2011–latest, the 2021–latest
sensitivity remains, and post-2019 comparisons are labelled too short for
intervals. The era test still includes pandemic years in 2011–latest, because
dropping them would be another analyst choice. Only more years can resolve this.

### 6. Forking paths and multiple comparisons — **partly addressed**

*Critique.* With many windows, measures and sensitivities, some comparison will
look significant by chance; adding tests after a critique compounds this.

*Response.* Holm-adjusted p-values are reported for each family, the era tests
are labelled post hoc, every contrast and lag sensitivity is published, and no
claim rests on a single favourable window. A genuinely confirmatory test
requires out-of-sample years: the registered contracts make that possible.

*Second round.* Five confirmatory tests are now frozen in
[`preregistration.toml`](preregistration.toml) before their data exist: labor
productivity growth 2025–2030 against 1947–1973, the same for TFP, life
expectancy in 2029 against 2019 plus 0.5 years, FDA approvals 2023–2027 against
2004–2010, and NAEP reading in 2026 against 2024. Each fixes its source,
estimator, threshold and decision rule. The file's SHA-256 is pinned in the
tests and printed in the synthesis, so a silent edit fails the build. These
tests cannot be evaluated yet; everything already published remains exploratory.

### 7. Productivity is not technology — **fixed by refocusing the study**

*Critique.* Labor productivity reflects capital deepening, composition and
cycles; TFP is a residual that also absorbs measurement error, utilization and
reallocation. Neither isolates technological progress.

*Response.* Both are labelled as accounting/outcome cross-checks, never as
technology effects. The study pairs them with direct capability, deployment
and outcome measures for that reason. No data available here can remove this.

*Third round.* This was the deepest problem: the headline answer still rested
mostly on productivity, income and health, and only three of twenty registered
metrics measured technology. The study now leads with a
[technology frontier panel](../reports/technology.md) of 13 series measured in
their own units: transistors per chip, the fastest supercomputer, memory and
disk prices, BEA's quality-adjusted computer prices, AI training compute, solar
module prices, onshore wind cost, U.S. fossil power-plant fuel per kWh, corn
yield, new-vehicle fuel economy, launch cost to orbit and genome sequencing
cost. The [registry](technology.toml) fixed the series, eras, estimator and
classification rule before any rate was computed. Productivity and household
outcomes are now the second question, whether technology reaches people.

### 8. The essay's own examples are only partly tested — **mostly addressed**

*Critique.* The stagnation argument cites specific physical-world examples. A
fair test should map each to evidence, rather than to whatever data were easiest.

| Example in the argument | Evidence here | Gap |
| --- | --- | --- |
| Energy | Solar cost, deployment, real prices, reliability, energy CO2 | Firm delivered-system cost |
| Transport speed | Relative airline fares only | Journey times, speed, freight |
| Food and agriculture | USDA farm TFP since 1948 | Food affordability, nutrition |
| Medicine | Mortality, life expectancy, three assessed RCTs, **FDA new-drug approvals 1946–2022** | Drug development cost per approval |
| Living standards | GDP/person, median income **with sampling error**, Gini, **peer disposable income** | Wealth |
| Computing (conceded) | Hardware prices, **ML accelerator price-performance**, one writing RCT | Delivered (not peak) compute per dollar |
| Space | **Launch cost per kg by vehicle, 1962–2019** | Realised prices with reuse |

*Second round.* Two of the three most important missing tests are now in the
study, plus a third that was not on the list:

- **Drug approvals.** FDA approved 41.6 new molecular entities a year in
  2011–2022, against 23.9 in 2004–2010 under the same definition (rate ratio
  1.74, 95% interval 1.33–2.28, quasi-Poisson). The FDA series changes
  definition in 1951, 1977 and 2004, so comparisons stay within a definition.
  Counts are output, not therapeutic value; R&D cost per approval is still
  missing because the standard estimates are licensed or paywalled.
- **Launch cost.** The cheapest dedicated launch to low Earth orbit was
  $5,400/kg (Saturn V, 1967) and $5,100/kg (Zenit 2, 1985), then $2,600 with
  Falcon 9 in 2010 and $1,500 with Falcon Heavy in 2018, in 2021 dollars. This
  is the clearest physical-world plateau-then-break in the study. The CSIS
  series ends with vehicles first launched in 2019 and gives per-vehicle cost
  estimates, not realised prices with reuse.
- **Journey times** are still missing. The ACS commute tables now require a
  Census API key, and FRED carries only county and state series. Airline fares
  remain the only transport performance measure.

See the [space](../reports/chapters/space.md) and
[health](../reports/chapters/health.md) chapters.

### 9. The computing chapter is thin — **fixed**

*Critique.* It rests on an investment price index and one short writing
experiment; there is no fixed-task performance-per-dollar series.

*Response.* The essay concedes computing progress, so this gap matters less for
the central question than physical-world measures. A licensed public hardware
price-performance series is the natural next addition. Meanwhile no headline
claims a computing or AI effect.

*Second round.* Epoch AI's machine-learning hardware data (CC BY 4.0) now give
peak FLOP/s per release-price dollar for 54 priced accelerators, 2008–2025. At
each chip's best supported precision, price-performance doubled every 2.0 years
(95% interval 1.6–2.5); at FP32 it doubled every 4.7 years (3.1–10.5). Much of
the headline gain therefore comes from lower-precision arithmetic rather than
faster arithmetic at fixed precision. This is peak throughput at list price,
not delivered performance, total cost of ownership or AI capability.

*Third round.* Six computing series now have era trend tests. Against
1995-2011, five improved more slowly after 2011 (transistors per chip, the
fastest supercomputer, memory and disk prices, BEA computer prices) and one,
AI training compute, accelerated. Fixed-task delivered performance per dollar
is still missing.

### 10. The peer countries were chosen by the analyst — **fixed**

*Critique.* Six peers, including South Korea as a catch-up economy, invite the
suspicion that the comparison was tuned.

*Response.* A [G7 sensitivity](../reports/international.md) uses the fixed club
and the same provider file. The U.S. still ranks first of seven on real
GDP-per-person growth since 2011, and the peers takeaway now states this.

### 11. The causal studies were hand-picked — **partly addressed**

*Critique.* Three trials and one experiment chosen by the analyst can tell any
story, and successful interventions are easier to find.

*Response.* [`causal_studies.toml`](causal_studies.toml) now records an
explicit inclusion rule, including a required null or mortality
counterexample. The registry rejects any headline takeaway whose kind is
causal, so assessed studies cannot drive the verdict. Selection within the
rule is still the analyst's; this is not a systematic review.

### 12. Household income is fragile — **mostly addressed**

*Critique.* Census money income differs from GDP in population, deflator and
taxes/transfers; survey changes in 2013 and 2017 leave one comparable baseline;
sampling error is not in the extract.

*Response.* The takeaway compares 2019–latest only, the ledger marks robustness
as untested, and no significance is claimed. Equivalised disposable income and
published Census standard errors are the needed additions.

*Second round.* Both are added.

- **Sampling error.** Census P60 Table 2 publishes 90% margins of error for
  each year's median. Converted to standard errors, median household income
  rose 2.5% from 2019 to 2025 (95% interval +0.4% to +4.6%, p = 0.02). The
  calculation treats the two samples as independent; adjacent CPS samples are
  positively correlated, so this interval is, if anything, too wide.
- **Survey breaks.** The same table reports 2017 and 2013 under both the old
  and new methods. Chaining through those overlaps gives +23.2% from 2011 to
  2025, against +26.6% from simply joining the published series. The build
  fails if the overlap ratios change from the published values.
- **Disposable income abroad.** World Bank PIP median income per person (after
  taxes and benefits, 2021 PPP) grew 2.75% a year in the U.S. over 2012–2019,
  first of seven preselected peers. Only countries whose two endpoints share
  one survey comparability spell are compared; South Korea is excluded rather
  than bridged. The window ends in 2019 so that no country crosses a pandemic
  spell break.

Census money income is still pretax and household-based, and PIP is per
person; the two are never spliced. Wealth is not covered.

### 13. A direction is not a material change — **accepted, disclosed**

*Critique.* A 0.3-year life-expectancy gain and a 41% fall in relative airfares
both read as "improved".

*Response.* The ledger always prints magnitudes in native units and is never
summed. Materiality thresholds would be another analyst choice; readers get the
numbers instead.

### 14. The evidence matrix was stale — **fixed**

*Critique.* It still listed reliability, income access and household outcomes
as unmeasured after they were added.

*Response.* [`evidence_matrix.csv`](../reports/evidence_matrix.csv) now matches
the data. It is regenerated with the analysis, but its prose still needs review
whenever new sources are added.

## B. Engineering and reproducibility

### 15. A growing archive was committed on every release — **fixed**

*Critique.* The complete ZIP grew from 13 MB to 37 MB and was committed with
every release, permanently enlarging every clone and heading toward GitHub's
100 MB file limit.

*Response.* The ZIP is now a GitHub Release asset at a stable URL:
`https://github.com/hanshanley/unstuck/releases/latest/download/unstuck-pilot.zip`.
The committed [`downloads/manifest.json`](../downloads/manifest.json) records the
archive hash and every member hash. A fresh checkout verifies every member from
the manifest; the archive bytes are checked whenever it is present. Earlier
archives remain in Git history. The previous `raw.githubusercontent.com/.../downloads/unstuck-pilot.zip`
link no longer serves the current release.

### 16. "Byte-identical replay" was only shown on one platform — **fixed, and a claim corrected**

*Critique.* CI rebuilt and replayed its own bundle, which shows internal
consistency but not that the committed outputs reproduce elsewhere. Earlier
release notes described the replay as byte-identical without that qualification.

*Response.* A strict check was added first: fail if a Linux rebuild changes any
committed file. It failed, and the failure was informative. Raw and processed
data and every Markdown report reproduced exactly. Analysis CSV/JSON outputs
differed only in trailing floating-point digits from platform math libraries.
Every rendered PNG differed because Linux and macOS rasterise fonts
differently, so the archive hash cannot be identical across operating systems.

[`crosscheck.py`](../unstuck/crosscheck.py) now encodes exactly that: data and
prose must match byte-for-byte, numeric results must agree within a 1e-9
relative tolerance, and only images and the manifests that hash them may
differ. Any other difference fails CI. Same-platform replay from an extracted
archive remains byte-identical. The corrected claim is in the README.

### 17. Manual refresh means data age — **accepted limitation**

*Critique.* No schedule fetches new vintages, so the study silently ages.

*Response.* Automatic refresh would publish changed conclusions without review.
Refreshes remain deliberate, but are now safer: claim, conclusion and causal
guards stop the build if a reviewed direction reverses.

### 18. Code organisation — **partly addressed**

*Critique.* `analysis.py` is long and mixes reporting with computation; names
such as `pilot.md` and `unstuck-pilot.zip` are legacy.

*Response.* Kept to avoid breaking links and history in the same release as
substantive fixes. New work lives in focused modules
(`inference.py`, `robustness.py`, `synthesis.py`) with tests.

*Second round.* The technical-baseline report writer moved out of
`analysis.py` into [`baseline_report.py`](../unstuck/baseline_report.py), with
byte-identical output, cutting `analysis.py` by about a third. The new
evidence lives in its own modules: `frontier_sources.py`, `frontier_data.py`,
`frontier_analysis.py`, `frontier_charts.py` and `preregistration.py`. The
legacy `pilot` names are kept so that published links keep working.

## Remaining gaps after the second round

- **Journey times and transport speed.** Blocked by the Census API key
  requirement; no keyless official series was found.
- **Drug R&D cost per approval.** The standard estimates are licensed.
- **Realised launch prices with reuse.** No public series of transacted prices.
- **Delivered compute per dollar.** Benchmarks at fixed tasks would replace
  peak throughput at list price.
- **Productivity still cannot isolate technology** (item 7). The study now measures
  technology directly, but the productivity outcomes it reports remain mixtures.
- **Pandemic years** (item 5). Only time resolves it; the preregistered tests
  are the mechanism.
- **Transport speed and batteries.** No open series of airliner or journey
  speed was found, and battery price series are licensed or carry no licence.

## What changed in the answer

*Third round.* Measuring technology directly changed the shape of the answer
more than any earlier fix. The essay conceded computing and doubted
everything else; since 2011 the data show close to the reverse for hardware.
Five of six computing measures improved more slowly than in 1995-2011, while
solar, wind and power-plant efficiency improved faster. AI training compute
accelerated, but roughly three quarters of that growth came from spending more,
not cheaper chips. Corn yields, vehicle fuel economy and launch cost kept their
pre-2011 pace, and corn yield growth is well below its postwar rate. Real R&D
is about eight times its postwar level, while TFP growth per R&D dollar is about
5% of what it was. The new conclusion is generated from these tests and stops
publication if their pattern changes.


The verdict moved from "uneven progress, no demonstrated acceleration" to a
sharper and more falsifiable statement: progress is real but uneven, recent
productivity growth sits below the postwar pace and near the 1973–1995
slowdown, and measured outcomes — including learning, which the original
selection omitted — are mixed. Each part is now guarded so that new data
which contradict it stop publication rather than leave it stale.

The second round sharpened rather than reversed this. The new frontier
evidence shows real breaks in specific domains — drug approvals, launch cost
and AI hardware — while household income growth since 2019 is now shown to be
statistically distinguishable from zero but modest. Breakthroughs at the
frontier have not yet been matched by a broad acceleration in productivity.
