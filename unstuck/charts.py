"""Render exact-data editorial charts, companion text, and verified previews."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.text import Text
from PIL import Image, PngImagePlugin

from .analysis import read_table, verify_analysis
from .data import number, write_csv
from .extra_charts import cancer_mortality_chart, solar_cost_chart, tfp_chart
from .frontier_charts import (
    drug_chart,
    hardware_chart,
    income_uncertainty_chart,
    launch_chart,
    peer_income_chart,
)
from .holistic_charts import (
    carbon_chart,
    farm_chart,
    household_chart,
    learning_chart,
    outcomes_overview,
    peer_gdp_chart,
    peer_life_chart,
    reliability_chart,
)
from .inference_charts import breadth_chart, era_growth_chart, rate_comparison_chart
from .outcome_charts import computer_chart, construction_chart, fare_chart
from .postwar_charts import energy_history_chart, gdp_history_chart, life_history_chart
from .sector_charts import sector_contribution_chart, sector_history_chart
from .sources import ROOT, sha256
from .tech_charts import (
    computing_frontier,
    physical_frontier,
    research_effort_chart,
    technology_rates,
)
from .vizstyle import (
    ACCENT,
    BACKGROUNDS,
    BLUE,
    EXPORT_DPI,
    MUTED,
    TEXT,
    canvas,
    end_label,
    house_style,
    paper_copy,
)


def audit_text(fig: plt.Figure) -> None:
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boundary = fig.bbox
    inactive_tick_labels = set()
    for ax in fig.axes:
        for axis, interval in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            low, high = sorted(interval)
            for tick in [*axis.get_major_ticks(), *axis.get_minor_ticks()]:
                if not low <= tick.get_loc() <= high:
                    inactive_tick_labels.update((id(tick.label1), id(tick.label2)))
    for ax in fig.axes:
        bottom, top = sorted(ax.get_ylim())
        labels = [
            label.get_text()
            for value, label in zip(ax.get_yticks(), ax.get_yticklabels(), strict=True)
            if bottom <= value <= top and label.get_text()
        ]
        if len(set(labels)) != len(labels):
            raise ValueError(f"Duplicate rendered y-axis labels: {labels}")
    for artist in fig.findobj(match=Text):
        if (
            not artist.get_visible()
            or not artist.get_text().strip()
            or id(artist) in inactive_tick_labels
        ):
            continue
        bounds = artist.get_window_extent(renderer)
        if (
            bounds.x0 < boundary.x0 - 1
            or bounds.y0 < boundary.y0 - 1
            or bounds.x1 > boundary.x1 + 1
            or bounds.y1 > boundary.y1 + 1
        ):
            raise ValueError(f"Clipped chart text: {artist.get_text()!r}")
    title, subtitle = [text.get_window_extent(renderer) for text in fig.texts[:2]]
    if title.y0 - subtitle.y1 < 5 * fig.dpi / 72:
        raise ValueError("Chart title and subtitle need at least five points of clearance")


def export(fig: plt.Figure, name: str, out: Path) -> list[dict]:
    audit_text(fig)
    files = []
    svgs = []
    for theme, background in BACKGROUNDS.items():
        directory = out / theme
        directory.mkdir(parents=True, exist_ok=True)
        fig.set_facecolor(background)
        for ax in fig.axes:
            ax.set_facecolor(background)
        png = directory / f"{name}.png"
        svg = directory / f"{name}.svg"
        if theme == "substack":
            fig.savefig(
                png,
                dpi=EXPORT_DPI,
                bbox_inches="tight",
                pad_inches=0.15,
                metadata={"Software": "Unstuck"},
            )
        else:
            with Image.open(out / "substack" / f"{name}.png") as original:
                variant = paper_copy(original, background)
            metadata = PngImagePlugin.PngInfo()
            metadata.add_text("Software", "Unstuck")
            variant.save(png, pnginfo=metadata, dpi=(EXPORT_DPI, EXPORT_DPI))
        fig.savefig(
            svg,
            facecolor=background,
            bbox_inches="tight",
            pad_inches=0.15,
            metadata={"Date": None, "Creator": "Unstuck"},
        )
        svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
        svgs.append(svg.read_text().replace(background.lower(), "PAPER"))
        files.extend(
            {"path": path.relative_to(out).as_posix(), "sha256": sha256(path)}
            for path in (png, svg)
        )
        for width in (1200, 640):
            preview = out / "previews" / theme / f"{name}-{width}.png"
            preview.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(png) as original:
                resized = original.resize(
                    (width, round(original.height * width / original.width)),
                    Image.Resampling.LANCZOS,
                )
                resized.save(preview)
            files.append(
                {
                    "path": preview.relative_to(out).as_posix(),
                    "sha256": sha256(preview),
                    "source_png": png.relative_to(out).as_posix(),
                    "source_png_sha256": sha256(png),
                    "preview_width": width,
                }
            )
    plt.close(fig)
    if any(svg != svgs[0] for svg in svgs[1:]):
        raise ValueError(f"{name}: paper variants changed non-background SVG content")
    return files


def productivity_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = read_table(root / "reports" / "rolling_productivity.csv")
    years = [int(row["year"]) for row in rows]
    fig = canvas(
        "U.S. labor productivity growth",
        f"Nonfarm business output per hour: five- and ten-year growth, {years[0]}-{years[-1]}",
        "Source: BLS PRS85006093; compound growth of annual indexes. Partial 2026 excluded.\n"
        "Pandemic employment composition affects the comparison. Neither line isolates technology.",
    )
    ax = fig.add_axes((0.095, 0.23, 0.76, 0.54))
    ax.grid(axis="y")
    ax.set_axisbelow(True)
    for key, label, style, width, offset in [
        ("five_year_cagr_pct", "5-year", "-", 2.8, -0.13),
        ("ten_year_cagr_pct", "10-year", "--", 1.8, 0.13),
    ]:
        values = [number(row[key]) for row in rows]
        ax.plot(years, values, color=TEXT, linewidth=width, linestyle=style)
        ax.scatter(years[-1], values[-1], color=TEXT, s=22, zorder=3)
        end_label(
            ax,
            years[-1] + 1.2,
            values[-1] + offset,
            f"{label}: {values[-1]:.1f}%",
            TEXT,
        )
    ax.set_xlim(years[0], years[-1] + 10)
    ax.set_ylim(bottom=0)
    ax.set_xticks([1960, 1980, 2000, 2020])
    ax.tick_params(axis="x", pad=8)
    ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5, integer=True))
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=100, decimals=0))
    ax.set_ylabel("Annualized growth", labelpad=12)
    ax.set_xlabel("Year", labelpad=5)
    p = summary["productivity"]
    caption = (
        f"U.S. nonfarm business labor productivity, {years[0]}-{years[-1]}. "
        f"Trailing five-year growth ends at {p['latest_five_year_cagr_pct']:.2f}%, "
        f"compared with {p['latest_ten_year_cagr_pct']:.2f}% over ten years. "
        "The windows show sensitivity, not separate forecasts or causal estimates."
    )
    return fig, rows, caption, "Two lines compare five- and ten-year growth. " + caption


def energy_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    processed = root / "data" / "processed"
    mix = {int(row["year"]): row for row in read_table(processed / "electricity_mix_annual.csv")}
    prices = {
        int(row["year"]): row
        for row in read_table(processed / "residential_electricity_annual.csv")
    }
    e = summary["energy"]
    end = e["latest_common_year"]
    rows = [
        {
            "year": year,
            "wind_solar_share_pct": number(mix.get(year, {}).get("wind_solar_share_pct", "")),
            "real_residential_cents_per_kwh": number(
                prices.get(year, {}).get("real_cents_per_kwh", "")
            ),
            "real_price_base_year": e["real_price_base_year"],
            "cpi_available_monthly_observations": prices.get(year, {}).get(
                "cpi_available_monthly_observations", ""
            ),
            "cpi_monthly_coverage_notes": prices.get(year, {}).get(
                "cpi_monthly_coverage_notes", ""
            ),
            "retail_coverage_regime": (
                "electric_utilities" if year < 1996 else "utilities_and_retail_service_providers"
            ),
        }
        for year in range(1990, end + 1)
    ]
    base = e["real_price_base_year"]
    fig = canvas(
        "U.S. electricity: generation and residential prices",
        f"Annual observations, 1990-{end} | 2011: Thiel's stagnation essay",
        "Sources: EIA 7.2a/9.8; BLS CPI-U. Solar excludes small-scale generation.\n"
        "Dotted price link: 1996 retail-provider coverage expansion. "
        f"Prices: {base} dollars, incl. taxes; not bills.\n"
        "The 2025 CPI has 11 available monthly indexes; "
        "the published annual value is used, not our own imputation.",
    )
    for left, field, title, ylabel, color in [
        (0.08, "wind_solar_share_pct", "Wind + utility-scale solar", "Share of generation", ACCENT),
        (
            0.56,
            "real_residential_cents_per_kwh",
            "Residential electricity",
            f"Cents/kWh ({base} dollars)",
            BLUE,
        ),
    ]:
        ax = fig.add_axes((left, 0.25, 0.36, 0.48))
        ax.set_title(title, fontsize=13, pad=15)
        years = [row["year"] for row in rows]
        values = [row[field] for row in rows]
        ax.grid(axis="y")
        ax.set_axisbelow(True)
        if field == "real_residential_cents_per_kwh":
            split = years.index(1996)
            ax.plot(
                years[:split] + [1995.5] + years[split:],
                values[:split] + [None] + values[split:],
                color=color,
                linewidth=2.3,
            )
            ax.plot(
                years[split - 1 : split + 1],
                values[split - 1 : split + 1],
                color=color,
                linewidth=2.0,
                linestyle=(0, (1, 2)),
            )
        else:
            ax.plot(years, values, color=color, linewidth=2.3)
        ax.axvline(2011, color=MUTED, linestyle=(0, (2, 4)), linewidth=0.8)
        for target in (2011, end):
            value = next(row[field] for row in rows if row["year"] == target)
            ax.scatter(target, value, color=color, s=25, zorder=3)
            label = f"{value:.1f}%" if field.endswith("pct") else f"{value:.1f}c"
            ax.annotate(
                label,
                (target, value),
                xytext=(0, 12),
                textcoords="offset points",
                color=color,
                fontsize=11,
                ha="center",
            )
        ax.set_xlim(1990, end + 3)
        ax.set_ylim(0, max(value for value in values if value is not None) * 1.24)
        ax.set_xticks([1990, 2000, 2011, end])
        ax.tick_params(axis="x", labelsize=10)
        ax.tick_params(axis="x", pad=8)
        if field.endswith("pct"):
            ax.yaxis.set_major_locator(ticker.MultipleLocator(5))
            ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=100, decimals=0))
        ax.set_ylabel(ylabel, fontsize=11, labelpad=8)
        ax.set_xlabel("Year", labelpad=4)
    direction = "higher" if e["real_price_change_pct"] >= 0 else "lower"
    caption = (
        f"Wind plus utility-scale solar supplied {e['wind_solar_share_start_pct']:.2f}% of "
        f"U.S. generation in 2011 and {e['wind_solar_share_end_pct']:.2f}% in {end}. "
        f"Real residential electricity prices were {abs(e['real_price_change_pct']):.1f}% "
        f"{direction} over that interval. Both generation numerator and denominator exclude "
        "small-scale solar; retail prices include non-generation costs. "
        "A dotted price link marks expanded retail-provider coverage in 1996. "
        "The two panels show different units and do not estimate renewables' effect on prices."
        " The 2025 CPI has 11 available monthly indexes because October is unavailable; "
        "the published annual deflator is retained."
    )
    return (
        fig,
        rows,
        caption,
        "Two panels contrast generation share and the retail unit price. " + caption,
    )


def sequencing_chart(root: Path, summary: dict) -> tuple[plt.Figure, list[dict], str, str]:
    rows = read_table(root / "data" / "processed" / "sequencing_costs.csv")
    s = summary["sequencing"]
    dates = [date.fromisoformat(row["date"]) for row in rows]
    costs = [float(row["cost_per_genome_usd"]) for row in rows]
    fig = canvas(
        "DNA sequencing production costs",
        "Human-sized genome | NHGRI centers, September 2001-May 2022 | Nominal USD (log scale)",
        f"Source: NHGRI ({len(rows)} observations). Excludes downstream interpretation.\n"
        "The 2008 platform/coverage change is marked. Not clinical bills or health outcomes.",
    )
    ax = fig.add_axes((0.11, 0.23, 0.78, 0.54))
    ax.set_yscale("log")
    ax.grid(axis="y", which="major")
    ax.set_axisbelow(True)
    ax.plot(dates, costs, color=ACCENT, linewidth=2.3, marker="o", markersize=2)
    ax.axvline(date(2008, 1, 1), color=MUTED, linestyle=(0, (2, 4)), linewidth=0.9)
    ax.text(
        date(2008, 5, 1),
        4e7,
        "Next-generation\nsequencing begins",
        color=MUTED,
        fontsize=11,
        va="top",
    )
    end_label(ax, date(2002, 1, 1), costs[0], f"${costs[0] / 1e6:.1f}m", ACCENT)
    end_label(ax, date(2022, 10, 1), costs[-1], f"${costs[-1]:,.0f}", ACCENT)
    ax.set_xlim(date(2001, 1, 1), date(2025, 1, 1))
    ax.set_ylim(200, 2e8)
    ax.set_xticks([date(year, 1, 1) for year in (2002, 2006, 2010, 2014, 2018, 2022)])
    ax.set_xticklabels([2002, 2006, 2010, 2014, 2018, 2022])
    ax.tick_params(axis="x", pad=8)
    ticks = [1e3, 1e4, 1e5, 1e6, 1e7, 1e8]
    ax.set_yticks(ticks, ["$1k", "$10k", "$100k", "$1m", "$10m", "$100m"])
    ax.yaxis.set_minor_locator(ticker.NullLocator())
    ax.set_ylabel("Production cost per human-sized genome", labelpad=12)
    ax.set_xlabel("Year", labelpad=5)
    caption = (
        f"NHGRI's sequencing production cost fell approximately {s['fold_reduction']:,.0f}-fold "
        f"between {s['first_date']} and {s['last_date']}, in nominal USD. "
        "The logarithmic scale shows multiplicative changes. Technology and coverage assumptions "
        "change in 2008. Downstream analysis, clinical access and health benefits are not measured."
    )
    return (
        fig,
        rows,
        caption,
        "A line on a log-cost axis falls sharply, especially after 2008. " + caption,
    )


def chart_specs() -> list[tuple]:
    return [
        ("productivity", productivity_chart),
        ("electricity", energy_chart),
        ("sequencing", sequencing_chart),
        ("total_factor_productivity", tfp_chart),
        ("solar_costs", solar_cost_chart),
        ("cancer_mortality", cancer_mortality_chart),
        ("real_gdp_per_capita", gdp_history_chart),
        ("life_expectancy", life_history_chart),
        ("postwar_energy", energy_history_chart),
        ("sector_contributions", sector_contribution_chart),
        ("sector_history", sector_history_chart),
        ("construction_time", construction_chart),
        ("airline_fares", fare_chart),
        ("computer_prices", computer_chart),
        ("rate_comparison", rate_comparison_chart),
        ("era_growth", era_growth_chart),
        ("breadth_diffusion", breadth_chart),
        ("household_income", household_chart),
        ("farm_productivity", farm_chart),
        ("electricity_reliability", reliability_chart),
        ("energy_co2", carbon_chart),
        ("peer_gdp_growth", peer_gdp_chart),
        ("peer_life_expectancy", peer_life_chart),
        ("learning_outcomes", learning_chart),
        ("outcomes_overview", outcomes_overview),
        ("income_uncertainty", income_uncertainty_chart),
        ("drug_approvals", drug_chart),
        ("launch_costs", launch_chart),
        ("hardware_price_performance", hardware_chart),
        ("peer_median_income", peer_income_chart),
        ("technology_rates", technology_rates),
        ("computing_frontier", computing_frontier),
        ("physical_frontier", physical_frontier),
        ("research_effort", research_effort_chart),
    ]


def charts(root: Path = ROOT) -> dict:
    verify_analysis(root)
    summary = json.loads((root / "reports" / "pilot.json").read_text())
    out = root / "publication"
    (out / "data").mkdir(parents=True, exist_ok=True)
    house_style()
    outputs = []
    descriptions = {}
    for name, plot in chart_specs():
        fig, rows, caption, alt = plot(root, summary)
        outputs.extend(export(fig, name, out))
        data_path = out / "data" / f"{name}.csv"
        write_csv(data_path, rows)
        outputs.append({"path": data_path.relative_to(out).as_posix(), "sha256": sha256(data_path)})
        descriptions[name] = {"caption": caption, "alt_text": alt}
    captions = out / "captions.json"
    captions.write_text(json.dumps(descriptions, indent=2) + "\n")
    outputs.append({"path": "captions.json", "sha256": sha256(captions)})
    manifest = {
        "analysis_manifest_sha256": sha256(root / "reports" / "manifest.json"),
        "processed_manifest_sha256": sha256(root / "data" / "processed" / "manifest.json"),
        "code_sha256": {
            name: sha256(ROOT / "unstuck" / name)
            for name in (
                "charts.py",
                "extra_charts.py",
                "postwar_charts.py",
                "sector_charts.py",
                "outcome_charts.py",
                "inference_charts.py",
                "holistic_charts.py",
                "frontier_charts.py",
                "tech_charts.py",
                "vizstyle.py",
            )
        },
        "export_dpi": EXPORT_DPI,
        "chart_names": [name for name, _ in chart_specs()],
        "style_reference": "UK Decline README and vizstyle; self-contained local implementation",
        "paper_variant_svg_content_matches": True,
        "files": outputs,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify_charts(root: Path = ROOT) -> dict:
    verify_analysis(root)
    out = root / "publication"
    manifest = json.loads((out / "manifest.json").read_text())
    for name, digest in manifest["code_sha256"].items():
        if sha256(ROOT / "unstuck" / name) != digest:
            raise ValueError(f"{name} changed; rerender the publication charts")
    if sha256(root / "reports" / "manifest.json") != manifest["analysis_manifest_sha256"]:
        raise ValueError("Analysis changed; rerender the publication charts")
    if (
        sha256(root / "data" / "processed" / "manifest.json")
        != manifest["processed_manifest_sha256"]
    ):
        raise ValueError("Processed data changed; rerender the publication charts")
    for item in manifest["files"]:
        if sha256(out / item["path"]) != item["sha256"]:
            raise ValueError(f"{item['path']}: chart artifact checksum mismatch")
        if "source_png" in item and sha256(out / item["source_png"]) != item["source_png_sha256"]:
            raise ValueError(f"{item['path']}: stale preview")
    for name, _ in chart_specs():
        variants = [
            (out / theme / f"{name}.svg").read_text().replace(background.lower(), "PAPER")
            for theme, background in BACKGROUNDS.items()
        ]
        if any(variant != variants[0] for variant in variants[1:]):
            raise ValueError(f"{name}: paper variants differ in non-background content")
        with Image.open(out / "substack" / f"{name}.png") as original:
            for theme, background in BACKGROUNDS.items():
                with Image.open(out / theme / f"{name}.png") as variant:
                    expected = paper_copy(original, background)
                    if (
                        variant.size != original.size
                        or variant.convert("RGBA").tobytes() != expected.tobytes()
                    ):
                        raise ValueError(f"{name}: {theme} changed non-background pixels")
    return manifest
