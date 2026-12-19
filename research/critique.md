# Critique of the project and how each point was addressed

This is a self-critique of the study as published at commit `6ca4380`, written
before the changes it describes. Each item states the weakness, why it matters,
and the response: **fixed**, **partly addressed** or **accepted limitation**.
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

### 6. Forking paths and multiple comparisons — **accepted, disclosed**

*Critique.* With many windows, measures and sensitivities, some comparison will
look significant by chance; adding tests after a critique compounds this.

*Response.* Holm-adjusted p-values are reported for each family, the era tests
are labelled post hoc, every contrast and lag sensitivity is published, and no
claim rests on a single favourable window. A genuinely confirmatory test
requires out-of-sample years: the registered contracts make that possible.

### 7. Productivity is not technology — **accepted limitation**

*Critique.* Labor productivity reflects capital deepening, composition and
cycles; TFP is a residual that also absorbs measurement error, utilization and
reallocation. Neither isolates technological progress.

*Response.* Both are labelled as accounting/outcome cross-checks, never as
technology effects. The study pairs them with direct capability, deployment
and outcome measures for that reason. No data available here can remove this.

### 8. The essay's own examples are only partly tested — **partly addressed**

*Critique.* The stagnation argument cites specific physical-world examples. A
fair test should map each to evidence, rather than to whatever data were easiest.

| Example in the argument | Evidence here | Gap |
| --- | --- | --- |
| Energy | Solar cost, deployment, real prices, reliability, energy CO2 | Firm delivered-system cost |
| Transport speed | Relative airline fares only | Journey times, speed, freight |
| Food and agriculture | USDA farm TFP since 1948 | Food affordability, nutrition |
| Medicine | Mortality, life expectancy, three assessed RCTs | Drug development cost and approvals |
| Living standards | GDP/person, median income, Gini | Disposable income, wealth |
| Computing (conceded) | Hardware prices, one writing RCT | Fixed-task compute-cost series |
| Space | Not measured | Launch cost and capability |

Journey times, drug development costs and launch costs remain the most
important missing tests of the original examples.

### 9. The computing chapter is thin — **accepted limitation**

*Critique.* It rests on an investment price index and one short writing
experiment; there is no fixed-task performance-per-dollar series.

*Response.* The essay concedes computing progress, so this gap matters less for
the central question than physical-world measures. A licensed public hardware
price-performance series is the natural next addition. Meanwhile no headline
claims a computing or AI effect.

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

### 12. Household income is fragile — **accepted, disclosed**

*Critique.* Census money income differs from GDP in population, deflator and
taxes/transfers; survey changes in 2013 and 2017 leave one comparable baseline;
sampling error is not in the extract.

*Response.* The takeaway compares 2019–latest only, the ledger marks robustness
as untested, and no significance is claimed. Equivalised disposable income and
published Census standard errors are the needed additions.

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

### 18. Code organisation — **accepted limitation**

*Critique.* `analysis.py` is long and mixes reporting with computation; names
such as `pilot.md` and `unstuck-pilot.zip` are legacy.

*Response.* Kept to avoid breaking links and history in the same release as
substantive fixes. New work lives in focused modules
(`inference.py`, `robustness.py`, `synthesis.py`) with tests.

## What changed in the answer

The verdict moved from "uneven progress, no demonstrated acceleration" to a
sharper and more falsifiable statement: progress is real but uneven, recent
productivity growth sits below the postwar pace and near the 1973–1995
slowdown, and measured outcomes — including learning, which the original
selection omitted — are mixed. Each part is now guarded so that new data
which contradict it stop publication rather than leave it stale.
