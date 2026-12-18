"""Traceable editorial claims with numbers bound to the current analytical snapshot."""

from __future__ import annotations

import json
from pathlib import Path

from .sources import sha256

START = "<!-- BEGIN GENERATED TAKEAWAYS -->"
END = "<!-- END GENERATED TAKEAWAYS -->"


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
    return {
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
    }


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


def render_synthesis(root: Path, summary: dict, contract: dict, specs: list[dict]) -> list[dict]:
    facts = claim_facts(summary)
    metrics = {row["id"]: row for row in contract["metrics"]}
    claims = []
    for spec in specs:
        validate_claim_direction(spec, facts)
        claims.append(
            {
                **spec,
                "statement": spec["statement"].format(**facts),
                "metric_refs": [
                    f"data/processed/{metrics[key]['table']}.csv:{metrics[key]['field']}"
                    for key in spec["metrics"]
                ],
                "source_manifest_sha256": sha256(root / "data/raw/manifest.json"),
                "snapshot": summary["snapshot_retrieved_at_utc"],
                "status": "reviewed_exploratory_interpretation",
            }
        )
    conclusion = (
        "**Real progress is evident, but it is uneven across technologies, industries and final "
        "outcomes. The evidence supports sectoral advances more clearly than a durable, "
        "broad-based post-2011 acceleration.** This is not a verdict that nothing improved: "
        "it distinguishes cheaper capabilities, actual deployment and improvements in people's "
        "lives. Computing alone cannot settle an argument that already allows computing progress."
    )
    body = "# Has technological progress become unstuck?\n\n" + conclusion + "\n\n"
    body += (
        "The main study is U.S.-focused and framed from 1945, not a reconstruction of every "
        "measure back to that year. This synthesis is exploratory and source-backed; its claims "
        "have different scopes and are not votes in a composite index. "
        "[Technical baseline](pilot.md) · [All sectors](../sectors/README.md) · "
        "[Research contract](../research/README.md)\n\n## Key takeaways\n\n"
    )
    for index, claim in enumerate(claims, start=1):
        body += (
            f'<a id="{claim["id"]}"></a>\n\n'
            f"### {index}. {claim['title']}\n\n{claim['statement']}\n\n"
            f"**Inference:** {claim['kind']}. **Limit:** {claim['limitation']}\n\n"
            f"**Counterevidence:** {claim['counterevidence']}\n\n"
            f"**What would change the interpretation:** {claim['changes_view']}\n\n"
            f"![{claim['title']}](../publication/substack/{claim['figure']}.png)\n\n"
        )
    body += "## Is there evidence of acceleration?\n\n"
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
        "[Complete data, code and figures](../downloads/unstuck-pilot.zip)\n"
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
        '<p align="center"><img src="publication/substack/outcomes_overview.png" '
        'width="1200" alt="Six selected U.S. outcomes in their own units and periods"></p>\n\n'
    )
    for claim in claims:
        compact += (
            f"[**{claim['title']}**](reports/overview.md#{claim['id']}). {claim['statement']}\n\n"
        )
    compact += (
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
