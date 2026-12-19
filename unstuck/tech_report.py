"""Render reports/technology.md: the full technology frontier panel."""

from __future__ import annotations

from pathlib import Path

ERA_ORDER = ["Postwar boom", "Slowdown", "IT boom and aftermath", "Since the essay"]
ERA_HEADINGS = ["1947-1973", "1973-1995", "1995-2011", "2011-latest"]


def cell(row: dict) -> str:
    if row.get("rate") is None:
        if row.get("observations", 0) >= 2:
            return f"({row['endpoint_rate']:.1f})"
        return ""
    return f"{row['rate']:.1f} [{row['ci95_low']:.1f}, {row['ci95_high']:.1f}]"


def contrast_rows(contrasts: list[dict], family: str) -> str:
    text = (
        "| Technology | Reference | Since 2011 | Change [95% interval] | p | Holm p | Result | "
        "Endpoint check |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n"
    )
    for row in contrasts:
        if row["family"] != family or row["difference"] is None:
            continue
        agrees = {True: "agrees", False: "disagrees", None: ""}[row["endpoint_agrees"]]
        text += (
            f"| {row['label']} | {row['reference_rate']:.1f} | {row['recent_rate']:.1f} | "
            f"{row['difference']:+.1f} [{row['ci95_low']:+.1f}, {row['ci95_high']:+.1f}] | "
            f"{row['p_value']:.3f} | {row['holm_p_value']:.3f} | {row['classification']} | "
            f"{agrees} |\n"
        )
    untestable = [
        r["label"] for r in contrasts if r["family"] == family and r["difference"] is None
    ]
    if untestable:
        text += "\nNot testable for lack of coverage in one of the two eras: "
        text += ", ".join(untestable) + ".\n"
    return text + "\n"


def render_technology_report(root: Path, tech: dict) -> Path:
    series = tech["series"]
    body = (
        "# Technology frontier panel\n\n"
        "The study's primary evidence: what technologies can do, or cost at roughly fixed "
        "quality, in their own units. The stagnation argument conceded computing and "
        "claimed that progress elsewhere had slowed. So the question here is not whether "
        "anything improved but whether the *rate* of improvement changed, in computing and "
        "beyond it.\n\n"
        "## Method, fixed in advance\n\n"
        f"The [registry](../research/technology.toml) (SHA-256 `{tech['registry_sha256'][:12]}`) "
        "fixed every series, its direction, its aggregation rule, the eras and the "
        "classification rule before any rate was computed. In each era the improvement "
        "rate is the OLS slope of log value on year, signed so that improvement is positive "
        "(for prices and fuel use, a fall), in log points a year. A rate of 69 log points "
        "a year is a doubling (or halving) every year; 6.9 is every ten years. Intervals "
        "use Newey-West HAC standard errors; an era needs six observations. A change is "
        "called faster or slower only when its 95% interval excludes zero; Holm-adjusted "
        "p-values are shown across series. Values in brackets in the era table are "
        "endpoint rates for eras with too few observations for a trend.\n\n"
        "The eras match the productivity tests in the [synthesis](overview.md): the "
        "postwar boom (1947-1973), the slowdown (1973-1995), the IT boom and aftermath "
        "(1995-2011) and the years since the essay (2011-latest).\n\n"
        "![Computing frontier](../publication/substack/computing_frontier.png)\n\n"
        "![Technologies beyond computing](../publication/substack/physical_frontier.png)\n\n"
        "## Improvement rate by era\n\n"
        "Log points a year, with 95% intervals.\n\n"
        "| Technology | Realm | Unit | Coverage | " + " | ".join(ERA_HEADINGS) + " |\n"
        "| --- | --- | --- | --- | " + " | ".join("---" for _ in ERA_HEADINGS) + " |\n"
    )
    for spec in series.values():
        cells = " | ".join(cell(spec["eras"][era]) for era in ERA_ORDER)
        body += (
            f"| {spec['short']} | {spec['realm']} | {spec['unit']} | "
            f"{spec['first_year']}-{spec['last_year']} | {cells} |\n"
        )
    body += (
        "\n## Did improvement speed up after 2011?\n\n"
        "Primary test: since 2011 against 1995-2011.\n\n"
        + contrast_rows(tech["contrasts"], "primary")
        + "![Technology improvement rates](../publication/substack/technology_rates.png)\n\n"
        "## Is it back to the postwar pace?\n\n"
        "Secondary test: since 2011 against 1947-1973, only where both eras are covered.\n\n"
        + contrast_rows(tech["contrasts"], "postwar")
        + "## Are ideas getting harder to find?\n\n"
        "Bloom, Jones, Van Reenen and Webb (2020) argue that steady exponential progress "
        "needs ever more research effort. The aggregate version below divides TFP growth by "
        "mean real R&D investment in each era and indexes it to the postwar boom. Aggregate "
        "R&D is not specific to any technology above, and TFP is a residual.\n\n"
        "| Era | Years | Real R&D, mean (billion 2017 USD) | R&D vs postwar | TFP growth "
        "(% a year) | TFP growth per R&D dollar (postwar = 100) |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
    )
    for row in tech["research_effort"]:
        tfp = "definition break" if row["tfp_growth"] is None else f"{row['tfp_growth']:.2f}"
        index = (
            ""
            if row["research_productivity_index"] is None
            else f"{row['research_productivity_index']:.1f}"
        )
        body += (
            f"| {row['era']} | {row['start_year']}-{row['end_year']} | "
            f"{row['real_rd_mean_billion_2017usd']:,.0f} | {row['rd_relative_to_postwar']:.2f}x | "
            f"{tfp} | {index} |\n"
        )
    body += (
        "\n![Research effort and productivity](../publication/substack/research_effort.png)\n\n"
        "## What each series measures, and what it does not\n\n"
    )
    for spec in series.values():
        body += (
            f"- **{spec['label']}** ({spec['geography']}; {spec['unit']}; "
            f"{spec['aggregation']}). {spec['limitation']}\n"
        )
    body += (
        "\n## Gaps\n\n"
        "- **Transport speed.** No open series of airliner or journey speed was found; "
        "ACS commute times now require a Census API key.\n"
        "- **Batteries.** Battery cell price series on Our World in Data are licensed and "
        "not redistributable; the open Ziegler-Trancik data carry no licence.\n"
        "- **Drug development.** R&D cost per approval estimates are licensed. Approvals "
        "per year are in the [health chapter](chapters/health.md).\n"
        "- **Delivered performance.** Transistor counts, peak FLOP/s and training compute "
        "are inputs or peaks, not delivered capability on fixed tasks.\n\n"
        "## Data\n\n"
        "[All series, one row per series-year](../data/processed/technology_series.csv) · "
        "[Era rates](technology_era_rates.csv) · [Contrasts](technology_contrasts.csv) · "
        "[Research effort](research_effort.csv) · "
        "[Derived heat rate with its EIA components]"
        "(../data/processed/fossil_heat_rate_annual.csv)\n"
    )
    path = root / "reports/technology.md"
    path.write_text(body)
    return path
