"""Traceable editorial claims with numbers bound to the current analytical snapshot."""

from __future__ import annotations

import json
import math
from pathlib import Path

from .sources import RELEASE_URL, sha256

START = "<!-- BEGIN GENERATED TAKEAWAYS -->"
END = "<!-- END GENERATED TAKEAWAYS -->"


ERA_KEYS = {
    "Postwar boom": "postwar",
    "Slowdown": "slowdown",
    "IT boom and aftermath": "it",
    "Since the essay": "recent",
}


def reader_label(label: str) -> str:
    return label if label[1:2].isupper() else label[0].lower() + label[1:]


def series_list(labels: list[str]) -> str:
    labels = [reader_label(label) for label in labels]
    return labels[0] if len(labels) == 1 else ", ".join(labels[:-1]) + " and " + labels[-1]


SECTIONS = [
    ("technology", "Key takeaways: technology"),
    ("reach", "Does it reach the economy and people?"),
]


def technology_facts(s: dict) -> dict:
    tech, facts = s["technology"], {}
    for series_id, series in tech["series"].items():
        for era, row in series["eras"].items():
            if row.get("rate") is not None:
                facts[f"t_{series_id}_{ERA_KEYS[era]}"] = row["rate"]
            if row.get("doubling_years") is not None:
                facts[f"d_{series_id}_{ERA_KEYS[era]}"] = row["doubling_years"]
    for row in tech["contrasts"]:
        if row["difference"] is not None:
            key = f"t_{row['series']}_{row['family']}"
            facts.update(
                {
                    key + "_diff": row["difference"],
                    key + "_low": row["ci95_low"],
                    key + "_high": row["ci95_high"],
                    key + "_holm": row["holm_p_value"],
                }
            )
    primary = [r for r in tech["contrasts"] if r["family"] == "primary" and r["p_value"]]
    by_realm = tech["tally"]["primary"]
    computing = by_realm["computing"]
    facts.update(
        {
            "tech_tested": len(primary),
            "tech_faster": sum(r["classification"] == "faster" for r in primary),
            "tech_slower": sum(r["classification"] == "slower" for r in primary),
            "tech_same": sum(r["classification"] == "no detectable change" for r in primary),
            "computing_tested": sum(len(v) for k, v in computing.items() if k != "not testable"),
            "computing_slower_n": len(computing.get("slower", [])),
            "computing_faster_n": len(computing.get("faster", [])),
        }
    )
    effort = {ERA_KEYS[row["era"]]: row for row in tech["research_effort"]}
    facts.update(
        {
            "rd_recent_ratio": effort["recent"]["rd_relative_to_postwar"],
            "rd_it_ratio": effort["it"]["rd_relative_to_postwar"],
            "rp_recent": effort["recent"]["research_productivity_index"],
            "rp_it": effort["it"]["research_productivity_index"],
            "rd_tfp_postwar": effort["postwar"]["tfp_growth"],
            "rd_tfp_recent": effort["recent"]["tfp_growth"],
            "rd_tfp_start": effort["postwar"]["start_year"],
        }
    )
    hardware = s["frontier"]["hardware"]["best_precision"]
    hw_rate = 100 * math.log(2) / hardware["doubling_time_years"]
    ai = facts["t_ai_training_compute_recent"]
    facts.update(
        {
            "hw_rate": hw_rate,
            "ai_multiple": math.exp(ai / 100),
            "ai_rest": ai - hw_rate,
            "ai_rest_share": (ai - hw_rate) / ai,
            "tech_registry_sha": tech["registry_sha256"][:12],
            "half": 0.5,
        }
    )
    return facts


def claim_facts(s: dict) -> dict:
    windows = {
        (row["start_year"], row["end_year"]): row["annualized_growth_pct"]
        for row in s["productivity"]["windows"]
    }
    end = s["productivity"]["latest_complete_year"]
    breadth = {(row["period_start"], row["period_end"]): row for row in s["sectors"]["breadth"]}
    prior, recent = breadth[(2011, 2019)], breadth[(2019, 2024)]
    outcomes = s["sectors"]["domain_outcomes"]
    building, fare, computer = (
        outcomes[key] for key in ["construction", "airfares", "computer_prices"]
    )
    coverage = {
        (row["period_start"], row["period_end"]): row
        for row in s["breadth"]["coverage"]
        if row["group"] == "all_industries" and row["nominal_weight_year"] == 2011
    }
    h, international = s["holistic"], s["international"]
    farms = h["agriculture"]
    peer_gdp = {row["country_code"]: row for row in international["gdp"]["countries"]}
    peer_life = {row["country_code"]: row for row in international["life"]["countries"]}
    era = {(row["metric"], row["era"]): row for row in s["inference"]["eras"]}
    era_cmp = {(row["metric"], row["family"]): row for row in s["inference"]["era_comparisons"]}
    lp_pw, tfp_pw = (era_cmp[(key, "postwar_pace")] for key in ("labor_productivity", "tfp"))
    lp_slow = era_cmp[("labor_productivity", "slowdown_comparison")]
    learning = {
        (row["subject"], int(row["target_year"])): float(row["difference_points"])
        for row in h["education"]
    }
    fr = s["frontier"]
    inc, fda, launch, hw, pip = (fr[k] for k in ("income", "fda", "launch", "hardware", "pip"))
    frontier_path = launch["frontier"]
    return {
        "inc_low": inc["since_2019"]["ci95_low_pct"],
        "inc_high": inc["since_2019"]["ci95_high_pct"],
        "inc_p": inc["since_2019"]["p_value"],
        "inc_bridged_2011": inc["bridged_change_2011_pct"],
        "inc_unbridged_2011": inc["unbridged_change_2011_pct"],
        "nme_recent": fda["within_definition_test"]["recent_mean"],
        "nme_prior": fda["within_definition_test"]["prior_mean"],
        "nme_rr": fda["within_definition_test"]["rate_ratio"],
        "nme_rr_low": fda["within_definition_test"]["ci95_low"],
        "nme_rr_high": fda["within_definition_test"]["ci95_high"],
        "nme_end": fda["latest_year"],
        "nme_end_count": fda["latest_count"],
        "nme_rr_low_minus_one": fda["within_definition_test"]["ci95_low"] - 1,
        "launch_plateau_vehicle": launch["plateau_vehicle"],
        "launch_plateau_year": launch["plateau_year"],
        "launch_plateau_cost": launch["plateau_cost"],
        "launch_stall_vehicle": launch["stall_from_vehicle"],
        "launch_stall_cost": launch["stall_cost"],
        "launch_stall_from": launch["stall_from_year"],
        "launch_break_vehicle": launch["stall_to_vehicle"],
        "launch_break_year": launch["stall_to_year"],
        "launch_break_cost": launch["stall_to_cost"],
        "launch_best_vehicle": frontier_path[-1]["vehicle"],
        "launch_best_cost": frontier_path[-1]["usd_2021_per_kg_leo"],
        "launch_best_year": frontier_path[-1]["year"],
        "launch_post_stall": " and ".join(launch["post_stall_vehicles"]),
        "hw_best": hw["best_precision"]["doubling_time_years"],
        "hw_best_low": hw["best_precision"]["doubling_time_ci95"][0],
        "hw_best_high": hw["best_precision"]["doubling_time_ci95"][1],
        "hw_fp32": hw["fp32"]["doubling_time_years"],
        "pip_us_growth": pip["us_growth"],
        "pip_us_position": pip["us_position"],
        "pip_compared": pip["compared"],
        "lp_era_recent": era[("labor_productivity", "Since the essay")]["mean_rate"],
        "lp_era_postwar": era[("labor_productivity", "Postwar boom")]["mean_rate"],
        "lp_era_slowdown": era[("labor_productivity", "Slowdown")]["mean_rate"],
        "lp_postwar_diff": lp_pw["recent_minus_reference"],
        "lp_postwar_low": lp_pw["ci95_low"],
        "lp_postwar_high": lp_pw["ci95_high"],
        "lp_postwar_adj_p": lp_pw["adjusted_p_value"],
        "lp_slowdown_low": lp_slow["ci95_low"],
        "lp_slowdown_high": lp_slow["ci95_high"],
        "tfp_postwar_diff": tfp_pw["recent_minus_reference"],
        "tfp_postwar_low": tfp_pw["ci95_low"],
        "tfp_postwar_high": tfp_pw["ci95_high"],
        "tfp_postwar_adj_p": tfp_pw["adjusted_p_value"],
        "g7_us_position": international["g7_gdp"]["us_position"],
        "g7_count": len(international["g7_gdp"]["countries"]),
        "read_2019": learning[("RED", 2019)],
        "math_2019": learning[("MAT", 2019)],
        "read_2011": learning[("RED", 2011)],
        "math_2011": learning[("MAT", 2011)],
        "end": end,
        "lp_recent": windows[(2019, end)],
        "lp_prior": windows[(2011, 2019)],
        "lp_postwar": windows[(1947, 1973)],
        "industry_count": s["sectors"]["industry_count"],
        "positive_prior": prior["positive_measured_tfp_industries"],
        "positive_recent": recent["positive_measured_tfp_industries"],
        "tfp_pp_prior": prior["aggregate_mean_tfp_contribution_pp"],
        "tfp_pp_recent": recent["aggregate_mean_tfp_contribution_pp"],
        "weighted_recent": coverage[(2019, 2024)]["observed_positive_share_of_whole_account_pct"],
        "weighted_prior": coverage[(2011, 2019)]["observed_positive_share_of_whole_account_pct"],
        "solar_change": s["solar_costs"]["capex_change_since_2011_pct"],
        "solar_year": s["solar_costs"]["latest_year"],
        "renewables": s["energy"]["wind_solar_share_end_pct"],
        "power_change": s["energy"]["real_price_change_pct"],
        "cancer_change": s["cancer_mortality"]["change_since_2011_pct"],
        "life_gain": s["historical_context"]["life_expectancy"]["change_since_2011_years"],
        "life_gain_precovid": next(
            row["change_in_period_life_expectancy_years"]
            for row in s["historical_context"]["life_expectancy"]["growth_windows"]
            if (row["start_year"], row["end_year"]) == (2011, 2019)
        ),
        "health_end": s["cancer_mortality"]["latest_year"],
        "build_start": building["baseline_value"],
        "build_end": building["latest_value"],
        "build_year": building["latest_year"],
        "build_change": building["change_since_2011_pct"],
        "fare_change": fare["change_since_2011_pct"],
        "fare_sensitivity": fare["change_to_full_coverage_endpoint_pct"],
        "computer_change": computer["change_since_2011_pct"],
        "computer_end": computer["latest_year"],
        "co2_change": h["co2_person"]["change_pct"],
        "income_change": h["income"]["change_pct"],
        "income_end": h["income"]["end_year"],
        "gdp_2019_change": h["gdp_person_since_2019"]["change_pct"],
        "farm_output_fold": farms["output_index_fold_change"],
        "farm_input_change": 100 * (farms["input_index_fold_change"] - 1),
        "farm_tfp_fold": farms["tfp_index_fold_change"],
        "farm_tfp_change": 100 * (farms["tfp_index_fold_change"] - 1),
        "farm_end": farms["end_year"],
        "farm_recent_rate": farms["recent_tfp_cagr_pct"],
        "farm_postwar_rate": farms["postwar_tfp_cagr_pct"],
        "peer_gdp_end": international["gdp"]["last_year"],
        "peer_life_end": international["life"]["last_year"],
        "peer_us_growth": peer_gdp["USA"]["change"],
        "peer_uk_growth": peer_gdp["GBR"]["change"],
        "peer_korea_growth": peer_gdp["KOR"]["change"],
        "peer_us_life": peer_life["USA"]["last_value"],
        "peer_japan_life": peer_life["JPN"]["last_value"],
    } | technology_facts(s)


def validate_claim_direction(claim: dict, facts: dict) -> None:
    for field in claim.get("require_positive", []):
        if facts[field] <= 0:
            raise ValueError(f"Review stale claim {claim['id']}: {field} no longer positive")
    for field in claim.get("require_negative", []):
        if facts[field] >= 0:
            raise ValueError(f"Review stale claim {claim['id']}: {field} no longer negative")
    for comparison in claim.get("require_less_than", []):
        left, right = comparison.split(":")
        if facts[left] >= facts[right]:
            raise ValueError(f"Review stale claim {claim['id']}: changed comparison")


def era_section(summary: dict) -> str:
    labels = {
        "labor_productivity": "Output per hour",
        "tfp": "Private nonfarm TFP",
        "gdp_person": "Real GDP per person",
    }
    text = (
        "## Is growth back to the postwar pace?\n\n"
        "Comparing only adjacent recent windows asks a weak question: whether the 2010s "
        "were better than the 2000s. The argument being tested is about the postwar "
        "benchmark. Mean annual log growth by era, with approximate 95% HAC intervals:\n\n"
        "| Measure | Era | Years | Mean growth (log points/year) | Approx. 95% interval |\n"
        "| --- | --- | --- | --- | --- |\n"
    )
    for row in summary["inference"]["eras"]:
        mean = "N.A." if row["mean_rate"] is None else f"{row['mean_rate']:.2f}"
        interval = (
            "Not reported"
            if row["ci95_low"] is None
            else f"{row['ci95_low']:.2f} to {row['ci95_high']:.2f}"
        )
        text += (
            f"| {labels[row['metric']]} | {row['era']} | {row['start_year']}-"
            f"{row['end_year']} | {mean} | {interval} |\n"
        )
    text += (
        "\n| Measure | Since 2011 minus | Difference | Approx. 95% interval | "
        "Holm-adjusted p |\n| --- | --- | --- | --- | --- |\n"
    )
    for row in summary["inference"]["era_comparisons"]:
        if row["recent_minus_reference"] is None:
            continue
        interval = (
            "Not reported"
            if row["ci95_low"] is None
            else f"{row['ci95_low']:+.2f} to {row['ci95_high']:+.2f}"
        )
        adjusted = "N.A." if row["adjusted_p_value"] is None else f"{row['adjusted_p_value']:.3f}"
        text += (
            f"| {labels[row['metric']]} | {row['reference_era']} ({row['reference_years']}) "
            f"| {row['recent_minus_reference']:+.2f} | {interval} | {adjusted} |\n"
        )
    return text + (
        "\nTFP has a SIC/NAICS link around 1987 that is registered as a definition break, so "
        "its slowdown-era mean is not computed rather than bridged. "
        + summary["inference"]["era_qualification"]
        + "\n\n![Growth by era](../publication/substack/era_growth.png)\n\n"
        "[Era means](era_growth_rates.csv) · [Era comparisons](era_comparisons.csv)\n\n"
    )


NATIVE_UNITS = {
    "life_expectancy": " years",
    "renewables": " pp",
    "construction_time": " months",
    "household_gini": " Gini",
    "electricity_budget": " pp",
    "reliability": " minutes",
    "learning": " scale points",
    "fda_nme": " approvals",
}


def ledger_section(summary: dict) -> str:
    text = (
        "## Every registered measure, not only the takeaways\n\n"
        "Headline takeaways are a selection. To show what the selection leaves out, every "
        "registered U.S. measure is listed with its change from 2011 (or the first later "
        "comparable year after a registered definition break) and whether that direction "
        "holds from 2007, 2011, 2015 and 2019. Directions are signs, not significance tests, "
        "and are not added up.\n\n"
        "| Measure | Role | Window | Change | Direction | Baseline check | In takeaways |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n"
    )
    for row in summary["robustness"]["ledger"]:
        change = row["change_from_reference"]
        unit = "%" if row["change_type"] == "log" else NATIVE_UNITS.get(row["metric_id"], "")
        window = (
            "None comparable"
            if row["reference_baseline"] is None
            else f"{row['reference_baseline']}-{row['latest_year']}"
        )
        digits = 3 if row["metric_id"] == "household_gini" else 2
        value = "N.A." if change is None else f"{change:+.{digits}f}{unit}"
        text += (
            f"| {row['metric']} | {row['role']} | {window} | {value} | "
            f"{row['direction_from_reference']} | {row['baseline_robustness']} | "
            f"{'yes' if row['in_headline_takeaway'] else 'no'} |\n"
        )
    return (
        text
        + "\n"
        + summary["robustness"]["qualification"]
        + (
            "\n\n[Full baseline sensitivity](baseline_sensitivity.csv) · "
            "[Direction ledger](direction_ledger.csv)\n\n"
        )
    )


def prereg_section(summary: dict) -> str:
    reg = summary["preregistration"]
    text = (
        "## Registered tests on future data\n\n"
        "The era tests above were added after seeing the data, so they cannot confirm "
        f"themselves. On {reg['registered']} the project registered "
        "[confirmatory tests](../research/preregistration.toml) with fixed windows and decision "
        "rules, to be evaluated only when the data exist. Editing the registration changes a "
        "pinned hash and fails the test suite.\n\n"
        "| Test | Question | Needs data through | Status |\n| --- | --- | --- | --- |\n"
    )
    for row in reg["hypotheses"]:
        status = row["status"] if row["verdict"] is None else f"{row['status']}: {row['verdict']}"
        text += f"| {row['id']} | {row['question']} | {row['required_year']} | {status} |\n"
    return text + "\n[Status table](preregistration_status.csv)\n\n"


def outcome_directions(summary: dict) -> tuple[list[dict], list[dict]]:
    outcomes = [row for row in summary["robustness"]["ledger"] if row["role"] == "outcome"]
    robust = [
        row for row in outcomes if row["baseline_robustness"] != "direction depends on baseline"
    ]
    improved = [row for row in robust if row["direction_from_reference"] == "improved"]
    worsened = [row for row in robust if row["direction_from_reference"] == "worsened"]
    sensitive = [
        row for row in outcomes if row["baseline_robustness"] == "direction depends on baseline"
    ]
    return improved, worsened, sensitive


def overall_conclusion(summary: dict, facts: dict) -> str:
    """Generated from results; refuses to publish if its stated premises stop holding."""
    improved, worsened, sensitive = outcome_directions(summary)
    tally = summary["technology"]["tally"]["primary"]
    computing, beyond = tally["computing"], tally["beyond computing"]
    if len(computing.get("slower", [])) <= len(computing.get("faster", [])):
        raise ValueError("Review the overall conclusion: computing no longer mostly slowed")
    if not beyond.get("faster") or not computing.get("faster"):
        raise ValueError("Review the overall conclusion: accelerating series changed")
    if not improved or not worsened:
        raise ValueError("Review the overall conclusion: registered outcomes are no longer mixed")
    if facts["lp_postwar_high"] >= 0 or facts["tfp_postwar_high"] >= 0:
        raise ValueError("Review the overall conclusion: the postwar-pace gap changed")

    def names(rows: list[dict]) -> str:
        return series_list([row["metric"] for row in rows])

    beyond_rest = ""
    if beyond.get("no detectable change"):
        beyond_rest += f", {series_list(beyond['no detectable change'])} kept their pace"
    if beyond.get("slower"):
        beyond_rest += f" and {series_list(beyond['slower'])} slowed"
    return (
        "**Technology has not stalled, but it has not broadly accelerated either. Since 2011 "
        "the fastest progress has moved from computer hardware to AI scale-up and energy.** "
        f"Of {facts['tech_tested']} registered technology series that can be tested against "
        f"1995-2011, {facts['tech_faster']} improved faster after 2011, "
        f"{facts['tech_slower']} more slowly and {facts['tech_same']} showed no detectable "
        "change. In computing, the domain the stagnation argument conceded, improvement "
        f"slowed for {series_list(computing['slower'])}; only "
        f"{series_list(computing['faster'])} accelerated, mainly because budgets grew. Beyond "
        f"computing, {series_list(beyond['faster'])} improved faster{beyond_rest}. "
        f"Real R&D investment is {facts['rd_recent_ratio']:.1f} times its postwar level, yet "
        f"TFP growth per research dollar is {facts['rp_recent']:.0f}% of what it was. The "
        "payoff in the wider economy is modest: output-per-hour and TFP growth since 2011 are "
        f"{abs(facts['lp_postwar_diff']):.1f} and {abs(facts['tfp_postwar_diff']):.1f} "
        "percentage points a year below their 1947-1973 pace, and outcomes are mixed. From "
        "2011, or the first later comparable year after a definition break, these improved: "
        f"{names(improved)}. These worsened: {names(worsened)}."
        + (
            f" The direction of {names(sensitive)} depends on the baseline year."
            if sensitive
            else ""
        )
    )


def technology_section(summary: dict) -> str:
    tech = summary["technology"]
    body = (
        "## Technology: has the rate of improvement changed?\n\n"
        "Each row is a registered technology series in its own units. Rates are log-linear "
        "trend slopes in log points a year, signed so that improvement is positive (for "
        "prices, a fall). The change compares 2011-latest with 1995-2011, with Newey-West "
        "HAC 95% intervals and Holm-adjusted p-values across series. The series, eras and "
        "rule were [fixed before the rates were computed](../research/technology.toml).\n\n"
        "| Technology | Realm | 1995-2011 | Since 2011 | Change [95% interval] | Holm p | "
        "Result |\n| --- | --- | --- | --- | --- | --- | --- |\n"
    )

    def rate(value):
        return "N.A." if value is None else f"{value:.1f}"

    for row in tech["contrasts"]:
        if row["family"] != "primary":
            continue
        change = (
            f"{row['difference']:+.1f} [{row['ci95_low']:+.1f}, {row['ci95_high']:+.1f}]"
            if row["difference"] is not None
            else "Not testable"
        )
        holm = f"{row['holm_p_value']:.3f}" if row["holm_p_value"] is not None else ""
        body += (
            f"| {row['label']} | {row['realm']} | {rate(row['reference_rate'])} | "
            f"{rate(row['recent_rate'])} | {change} | {holm} | {row['classification']} |\n"
        )
    body += (
        "\n![Technology improvement rates by era](../publication/substack/"
        "technology_rates.png)\n\n"
        "[Every era, the postwar comparison, endpoint cross-checks and each series' "
        "limitations](technology.md)\n\n"
    )
    return body


def render_synthesis(root: Path, summary: dict, contract: dict, specs: list[dict]) -> list[dict]:
    facts = claim_facts(summary)
    metrics = {row["id"]: row for row in contract["metrics"]}
    claims = []
    for spec in specs:
        validate_claim_direction(spec, facts)
        claims.append(
            {
                **spec,
                **{
                    field: spec[field].format(**facts)
                    for field in ("statement", "limitation", "counterevidence", "changes_view")
                },
                "metric_refs": [
                    f"data/processed/{metrics[key]['table']}.csv:{metrics[key]['field']}"
                    for key in spec["metrics"]
                ]
                + [
                    f"data/processed/technology_series.csv:series={key}"
                    for key in spec.get("series", [])
                ],
                "source_manifest_sha256": sha256(root / "data/raw/manifest.json"),
                "snapshot": summary["snapshot_retrieved_at_utc"],
                "status": "reviewed_exploratory_interpretation",
            }
        )
    conclusion = overall_conclusion(summary, facts)
    body = "# Has technological progress become unstuck?\n\n" + conclusion + "\n\n"
    body += (
        "The main study is U.S.-focused and framed from 1945, not a reconstruction of every "
        "measure back to that year. This synthesis is exploratory and source-backed; its claims "
        "have different scopes and are not votes in a composite index. "
        "[Technical baseline](pilot.md) · [All sectors](../sectors/README.md) · "
        "[Research contract](../research/README.md)\n\n"
    )
    body += technology_section(summary)
    index = 0
    for section, heading in SECTIONS:
        body += f"## {heading}\n\n"
        for claim in (c for c in claims if c["section"] == section):
            index += 1
            body += (
                f'<a id="{claim["id"]}"></a>\n\n'
                f"### {index}. {claim['title']}\n\n{claim['statement']}\n\n"
                f"**Inference:** {claim['kind']}. **Limit:** {claim['limitation']}\n\n"
                f"**Counterevidence:** {claim['counterevidence']}\n\n"
                f"**What would change the interpretation:** {claim['changes_view']}\n\n"
                f"![{claim['title']}](../publication/substack/{claim['figure']}.png)\n\n"
            )
    body += era_section(summary)
    body += ledger_section(summary)
    body += prereg_section(summary)
    body += "## Is there evidence of economy-wide acceleration?\n\n"
    body += (
        "The primary exploratory comparison uses 1997-2011 versus 2011-latest annual "
        "log-growth rates for three macro measures. The weak 2010s versus the post-2019 period "
        "is reported separately, not selected as the sole test. Intervals describe conditional "
        "temporal variability, not uncertainty in the published source measurements or a "
        "causal technology effect. Non-rejection is not proof of no change.\n\n"
        "| Measure | Periods | Log-growth change (pp/year) | Approx. 95% interval | Status |\n"
        "| --- | --- | --- | --- | --- |\n"
    )
    for row in summary["inference"]["comparisons"]:
        if not (
            row["primary_family"]
            or (row["start_year"] == 2011 and row["hac_lags"] == contract["hac_lags"])
        ):
            continue
        interval = (
            f"[{row['ci95_low']:+.2f}, {row['ci95_high']:+.2f}]"
            if row["ci95_low"] is not None
            else "Not reported"
        )
        effect = f"{row['difference']:+.2f}" if row["difference"] is not None else "N.A."
        body += (
            f"| {row['metric']} | {row['start_year']}-{row['split_year']} vs "
            f"{row['split_year']}-{row['end_year']} | {effect} | {interval} | {row['status']} |\n"
        )
    body += "\n" + summary["inference"]["qualification"] + "\n\n"
    body += "![Post-2011 macro rate comparisons](../publication/substack/rate_comparison.png)\n\n"
    body += (
        "[All contrasts, raw/adjusted p-values and lag sensitivities](rate_comparisons.csv) · "
        "[Native-unit improvement windows](improvement_windows.csv)\n\n"
        "## How wide are the gains?\n\n"
        "[Industry distributions and economic coverage](breadth_coverage.csv) retain both fixed "
        "2011 and endpoint nominal weights, the entire account and explicitly labelled grouping "
        "sensitivities. [Contribution concentration](contribution_concentration.csv) separates "
        "positive contributions from negative offsets: a share of the net total is not the "
        "same as a share of positive gains.\n\n" + summary["breadth"]["qualification"] + "\n\n"
        "## What this does and does not settle\n\n"
        "The available evidence contradicts a literal claim of no meaningful progress outside "
        "computing, but that is weaker than disproving a claim about slower, uneven or poorly "
        "distributed progress. Household and learning outcomes, selected peer comparisons "
        "and scoped randomized evidence now sharpen that distinction. Representative uptake "
        "and direct quality measures remain incomplete. "
        "No regression here identifies AI's contribution or the causal effect of a national "
        "technology regime. Experimental findings are assessed in "
        "[causal evidence](causal_evidence.md), including a primary-null trial and a mortality "
        "counterexample. [International benchmarks](international.md) retain matched periods "
        "and publish the provider reconciliation, not an unexplained confidence badge.\n\n"
        "[Claim ledger with exact metric references](claims.json) · "
        f"[Complete data, code and figures]({RELEASE_URL})\n"
    )
    body += "\n## Thematic chapters and all-sector coverage\n\n"
    for chapter in summary["chapters"]:
        body += f"- [{chapter['title']}](chapters/{chapter['id']}.md)\n"
    body += "\n[Every sector: outcome coverage and gaps](sector_outcome_coverage.md).\n"
    overview = root / "reports/overview.md"
    overview.write_text(body)
    ledger = root / "reports/claims.json"
    ledger.write_text(json.dumps({"facts": facts, "claims": claims}, indent=2) + "\n")
    readme = root / "README.md"
    text = readme.read_text()
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("README requires exactly one generated-takeaways block")
    compact = "## Key takeaways\n\n" + conclusion + "\n\n"
    compact += (
        '<p align="center"><img src="publication/substack/technology_rates.png" '
        'width="1200" alt="Improvement rates of registered technologies, 1995-2011 versus '
        'since 2011"></p>\n\n'
    )
    for claim in (c for c in claims if c["section"] == "technology"):
        compact += (
            f"[**{claim['title']}**](reports/overview.md#{claim['id']}). {claim['statement']}\n\n"
        )
    compact += (
        "### Does it reach the economy and people?\n\n"
        "Technology is the subject; these outcomes test how far it spreads and whom it "
        "benefits. Each links to its evidence, limits and counterevidence.\n\n"
    )
    for claim in (c for c in claims if c["section"] == "reach"):
        compact += f"- [{claim['title']}](reports/overview.md#{claim['id']})\n"
    compact += (
        "\n[Technology frontier panel: every series, era and test](reports/technology.md) · "
        "[Full inference-led synthesis, counterevidence and robustness](reports/overview.md) · "
        "[Traceable claim ledger](reports/claims.json) · "
        "[Assessed causal evidence](reports/causal_evidence.md)\n\n"
        "## Explore the thematic evidence\n\n"
    )
    for chapter in summary["chapters"]:
        compact += f"- [{chapter['title']}]({chapter['path']})\n"
    compact += (
        "\n[International benchmarks](reports/international.md) · "
        "[All-sector outcome coverage](reports/sector_outcome_coverage.md)\n"
    )
    before, remainder = text.split(START)
    _, after = remainder.split(END)
    readme.write_text(before + START + "\n" + compact + END + after)
    return [
        {"path": path.relative_to(root).as_posix(), "sha256": sha256(path)}
        for path in (overview, ledger, readme)
    ]
