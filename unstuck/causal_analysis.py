"""Assess scoped experimental evidence without relabelling macro associations as causal."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

from .data import write_csv
from .sources import sha256


def registered_effect(payload: dict, spec: dict, index: int, role: str) -> dict:
    protocol = payload["protocolSection"]
    design = protocol["designModule"]
    if design["designInfo"].get("allocation") != "RANDOMIZED":
        raise ValueError(f"{spec['id']}: trial no longer has the reviewed randomized design")
    outcome = payload["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"][index]
    if role == "primary" and outcome["type"] != "PRIMARY":
        raise ValueError("Causal outcome index no longer identifies the primary endpoint")
    if role == "secondary_all_cause" and "all" not in outcome["title"].lower():
        raise ValueError("Reviewed all-cause outcome changed")
    analysis = next(
        (row for row in outcome["analyses"] if row.get("paramType") == "Hazard Ratio (HR)"), None
    )
    if analysis is None:
        raise ValueError(
            "Expected registered hazard ratio is unavailable; do not relabel an effect"
        )
    if float(analysis["ciPctValue"]) != 95:
        raise ValueError("Do not relabel a non-95% clinical interval")
    value, low, high = map(
        float, [analysis["paramValue"], analysis["ciLowerLimit"], analysis["ciUpperLimit"]]
    )
    if not 0 < low <= value <= high:
        raise ValueError("Invalid registered hazard-ratio interval")
    expected_ci = (
        spec["reviewed_primary_ci"] if role == "primary" else spec.get("reviewed_mortality_ci")
    )
    if (expected_ci == "below_one" and high >= 1) or (
        expected_ci == "includes_one" and not low <= 1 <= high
    ):
        raise ValueError("Review the causal interpretation: registered primary estimate changed")
    p = next((row["pValue"] for row in outcome["analyses"] if row.get("pValue")), "Not extracted")
    return {
        "study": spec["id"],
        "domain": "health",
        "design": "randomized clinical trial",
        "enrolled": design["enrollmentInfo"]["count"],
        "outcome_role": role,
        "outcome": outcome["title"],
        "metric": "hazard ratio vs placebo",
        "estimate": value,
        "ci95_low": low,
        "ci95_high": high,
        "p_value_text": p,
        "time_frame": outcome["timeFrame"],
        "population": spec["population"],
        "treatment": spec["treatment"],
        "control": spec["control"],
        "sponsor": protocol["sponsorCollaboratorsModule"]["leadSponsor"]["name"],
        "source_id": spec["source_id"],
        "source_outcome_index": index,
        "source_url": "https://clinicaltrials.gov/study/"
        + protocol["identificationModule"]["nctId"],
        "doi": spec["doi"],
        "limitation": spec["limitation"],
    }


def analyze_causal(root: Path) -> tuple[dict, list[dict]]:
    contract = tomllib.loads((root / "research/causal_studies.toml").read_text())
    estimates = []
    for spec in contract["studies"]:
        payload = json.loads((root / "data/raw" / f"{spec['source_id']}.json").read_text())
        estimates.append(registered_effect(payload, spec, spec["primary_outcome_index"], "primary"))
        if "mortality_outcome_index" in spec:
            estimates.append(
                registered_effect(
                    payload, spec, spec["mortality_outcome_index"], "secondary_all_cause"
                )
            )
    for spec in contract["published_experiments"]:
        for field, outcome in [
            ("time_change_pct", "Writing-task completion time"),
            ("quality_change_pct", "Evaluator-rated writing quality"),
        ]:
            estimates.append(
                {
                    "study": spec["id"],
                    "domain": "computing",
                    "design": "randomized online experiment",
                    "enrolled": 453,
                    "outcome_role": "published_experimental_result",
                    "outcome": outcome,
                    "metric": "percent change, published rounded estimate",
                    "estimate": spec[field],
                    "ci95_low": None,
                    "ci95_high": None,
                    "p_value_text": spec["p_value_text"],
                    "time_frame": "Short incentivized writing tasks",
                    "population": spec["population"],
                    "treatment": spec["treatment"],
                    "control": spec["control"],
                    "sponsor": "Not coded in this extract",
                    "source_id": "research/causal_studies.toml",
                    "source_outcome_index": None,
                    "source_url": spec["source_url"],
                    "doi": spec["doi"],
                    "limitation": spec["limitation"],
                }
            )
    designs = [
        {
            "candidate": "National AI before/after comparison",
            "decision": "Reject identification",
            "reason": "No assignment; pandemic, capital and composition confound timing",
        },
        {
            "candidate": "Solar experience-curve causal coefficient",
            "decision": "Reject identification",
            "reason": "Costs and deployment jointly determined; finance and mix affect both",
        },
        {
            "candidate": "Refit clinical hazard ratios from registry aggregates",
            "decision": "Not identified from these inputs",
            "reason": "Individual event/censoring histories unavailable; use reported estimates",
        },
        {
            "candidate": "Noy-Zhang original participant-level replication",
            "decision": "Not included pending data/reuse review",
            "reason": contract["published_experiments"][0]["reuse_review"],
        },
    ]
    text = """# What can we actually attribute to an intervention?

**Inclusion rule.** {selection}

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
"""
    text = text.replace("{selection}", contract["selection_rule"])
    for row in estimates:
        interval = (
            f"[{row['ci95_low']:.2f}, {row['ci95_high']:.2f}]"
            if row["ci95_low"] is not None
            else "Not extracted; not invented"
        )
        text += (
            f"| {row['study']} | {row['outcome']} | {row['estimate']:.2f} | "
            f"{interval} | {row['metric']} |\n"
        )
    text += """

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
"""
    for row in designs:
        text += f"| {row['candidate']} | {row['decision']} | {row['reason']} |\n"
    text += "\n## Study scope and sources\n\n"
    for spec in [*contract["studies"], *contract["published_experiments"]]:
        text += (
            f"**{spec['id']}:** {spec['population']}. {spec['limitation']} "
            f"[Primary paper](https://doi.org/{spec['doi']}).\n\n"
        )
    text += (
        "No new national causal effect is estimated. A participant-level original analysis "
        "is conditional, not a deliverable manufactured by ignoring identification or reuse "
        "uncertainty. OSF's absent explicit license is not described as a legal prohibition; "
        "no participant essays or undocumented raw inputs are redistributed.\n\n"
        "[All extracted estimates](causal_evidence.csv) · "
        "[Design review](causal_design_review.csv) · "
        "[Research contract](../research/causal_studies.toml)\n"
    )
    files = []
    for name, rows in [("causal_evidence", estimates), ("causal_design_review", designs)]:
        path = root / "reports" / f"{name}.csv"
        write_csv(path, rows)
        files.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    report = root / "reports/causal_evidence.md"
    report.write_text(text)
    files.append({"path": "reports/causal_evidence.md", "sha256": sha256(report)})
    return {"scope": contract["scope"], "estimates": estimates, "design_review": designs}, files
