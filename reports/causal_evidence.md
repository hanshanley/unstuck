# What can we actually attribute to an intervention?

**Inclusion rule.** Included only if (1) randomized with a registered or published primary endpoint, (2) complete public results are available without a licence barrier, (3) the outcome is a final health or task outcome rather than a surrogate alone, and (4) the set contains at least one primary-null or mortality counterexample. Studies were chosen by the analyst within these rules; the rules limit, but do not remove, selection bias. No assessed study feeds a headline takeaway.

These are **selected assessed examples**, not a systematic review, a random
sample of innovations or an estimate of the fraction of research that succeeds.
They include a primary-null trial and a mortality counterexample, not successes
alone. Different populations, outcomes, increments and follow-up periods are
not averaged into a causal progress score or ranked on one coefficient axis.

The clinical input contains the full registered protocol, results and adverse
events. Results are sponsor-reported in ClinicalTrials.gov, cross-referenced to
the primary papers; they are not independently re-estimated patient-level data.
An enrolment count is not necessarily the analysis denominator for each endpoint.
The reported 95% intervals are retained exactly; hazard ratios are **not**
percentage-point risk changes, absolute benefits or national mortality effects.

## Native-unit results

| Study | Endpoint | Estimate | Reported 95% interval | Units |
| --- | --- | --- | --- | --- |
| fourier | Time to Cardiovascular Death, Myocardial Infarction, Hospitalization for Unstable Angina, Stroke, or Coronary Revascularization | 0.85 | [0.79, 0.92] | hazard ratio vs placebo |
| fourier | Time to All Cause Death | 1.04 | [0.91, 1.19] | hazard ratio vs placebo |
| dapa_hf | Subjects Included in the Composite Endpoint of CV Death, Hospitalization Due to Heart Failure or Urgent Visit Due to Heart Failure. | 0.74 | [0.65, 0.85] | hazard ratio vs placebo |
| dapa_hf | Subjects Included in the Endpoint of All-cause Mortality. | 0.83 | [0.71, 0.97] | hazard ratio vs placebo |
| evolve | Time to Primary Composite Endpoint (All-cause Mortality, Myocardial Infarction, Hospitalization for Unstable Angina, Heart Failure or Peripheral Vascular Event) | 0.93 | [0.85, 1.02] | hazard ratio vs placebo |
| noy_zhang | Writing-task completion time | -40.00 | Not extracted; not invented | percent change, published rounded estimate |
| noy_zhang | Evaluator-rated writing quality | 18.00 | Not extracted; not invented | percent change, published rounded estimate |


## Interpretation and contrary evidence

FOURIER and DAPA-HF support clinical benefits for their defined interventions
and populations. FOURIER's all-cause mortality interval includes one: its
primary composite benefit is not proof of a mortality reduction. EVOLVE's
primary result did not establish a benefit; non-rejection is not proof of no
effect, and adherence/crossover and adjusted analyses complicate interpretation.
All three clinical trials have industry sponsors. These are not complete
benefit-cost or safety reviews; the underlying adverse-event tables remain
available and should not be assumed to contain no harms.

Noy and Zhang report less time and higher evaluator scores under randomized
ChatGPT availability in selected writing tasks. Some control participants used
ChatGPT too: assignment is not identical to actual usage. These results do not
identify national AI productivity, permanent job displacement or the effects
of AI on school learning. Follow-up adoption reports are not observed firm-wide
deployment. The numeric publication extract is complete for the two reported
outcomes here; no confidence interval is fabricated from a p-value bound.

For every result, treatment access, selection, transportability, costs and
national uptake are separate questions. A real micro-level causal benefit can
coexist with weak aggregate outcomes; neither fact makes the other disappear.

## Original-study feasibility gate

| Candidate | Decision | Reason |
| --- | --- | --- |
| National AI before/after comparison | Reject identification | No assignment; pandemic, capital and composition confound timing |
| Solar experience-curve causal coefficient | Reject identification | Costs and deployment jointly determined; finance and mix affect both |
| Refit clinical hazard ratios from registry aggregates | Not identified from these inputs | Individual event/censoring histories unavailable; use reported estimates |
| Noy-Zhang original participant-level replication | Not included pending data/reuse review | OSF project node_license is null; neither public replication README states an explicit reuse license. No full-text participant essays or unlicensed original code/data are redistributed. This does not assert that reuse is legally prohibited. |

## Study scope and sources

**fourier:** Selected patients with established atherosclerotic cardiovascular disease receiving statin therapy; multinational trial. Primary composite includes nonfatal events and revascularization. The original follow-up did not establish an all-cause mortality reduction; this is not a nationwide life-expectancy effect. [Primary paper](https://doi.org/10.1056/NEJMoa1615664).

**dapa_hf:** Selected symptomatic heart-failure patients with reduced ejection fraction, with or without diabetes; multinational trial. The estimate concerns a defined heart-failure population and follow-up. Treatment access, costs, harms and realised national uptake are separate questions. [Primary paper](https://doi.org/10.1056/NEJMoa1911303).

**evolve:** Selected dialysis patients with secondary hyperparathyroidism; multinational trial. The primary unadjusted analysis did not establish benefit. Nonadherence, crossover and alternative adjusted analyses matter; a null primary result is not proof of no possible effect. [Primary paper](https://doi.org/10.1056/NEJMoa1205624).

**noy_zhang:** 453 college-educated professionals recruited online for incentivized occupation-specific writing tasks, not a representative sample of firms. Published rounded results, not our reanalysis. Assignment is not identical to actual use. Short tasks and evaluator grades do not identify firm-wide or national productivity; follow-up use is self-reported. [Primary paper](https://doi.org/10.1126/science.adh2586).

No new national causal effect is estimated. A participant-level original analysis is conditional, not a deliverable manufactured by ignoring identification or reuse uncertainty. OSF's absent explicit license is not described as a legal prohibition; no participant essays or undocumented raw inputs are redistributed.

[All extracted estimates](causal_evidence.csv) · [Design review](causal_design_review.csv) · [Research contract](../research/causal_studies.toml)
