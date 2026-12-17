import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pytest
from PIL import Image

from unstuck.charts import audit_text, canvas, house_style
from unstuck.data import write_csv
from unstuck.extra_charts import cancer_mortality_chart, solar_cost_chart
from unstuck.vizstyle import paper_copy


def test_chart_audit_rejects_distinct_ticks_rounded_to_identical_labels():
    house_style()
    fig = canvas("A title", "A subtitle", "A source")
    ax = fig.add_axes((0.2, 0.2, 0.5, 0.5))
    ax.set_ylim(0, 1)
    ax.set_yticks([0, 0.5, 1])
    ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=100, decimals=0))
    try:
        with pytest.raises(ValueError, match="Duplicate rendered y-axis labels"):
            audit_text(fig)
    finally:
        plt.close(fig)


def test_page_background_changes_only_fully_opaque_exact_paper_pixels():
    original = Image.new("RGBA", (4, 1))
    pixels = [(247, 245, 240, 255), (26, 26, 26, 255), (246, 245, 240, 255), (247, 245, 240, 0)]
    original.putdata(pixels)
    variant = paper_copy(original, "#F5F5F5")
    assert variant.getpixel((0, 0)) == (245, 245, 245, 255)
    assert [variant.getpixel((index, 0)) for index in range(1, 4)] == pixels[1:]


def test_cancer_figure_and_download_do_not_substitute_modeled_points(tmp_path):
    write_csv(
        tmp_path / "data/processed/cancer_mortality_annual.csv",
        [
            {
                "year": year,
                "observed_deaths_per_100k": observed,
                "publisher_modeled_rate_not_used": 999,
                "population": "U.S.; all races; both sexes",
                "age_standard": "2000 U.S. standard",
                "source_id": "seer_all",
            }
            for year, observed in [(2011, 100), (2024, 80)]
        ],
    )
    summary = {
        "cancer_mortality": {
            "baseline_year": 2011,
            "latest_year": 2024,
            "baseline_deaths_per_100k": 100,
            "latest_deaths_per_100k": 80,
            "change_since_2011_pct": -20,
        }
    }
    house_style()
    fig, rows, _, _ = cancer_mortality_chart(tmp_path, summary)
    try:
        assert list(fig.axes[0].lines[0].get_ydata()) == [100, 80]
        assert all("publisher_modeled_rate_not_used" not in row for row in rows)
    finally:
        plt.close(fig)


def test_solar_figure_distinguishes_provisional_source_points(tmp_path):
    write_csv(
        tmp_path / "data/processed/solar_capex_annual.csv",
        [
            {"year": year, "weighted_mean_usd_per_w_dc": value, "source_preliminary": provisional}
            for year, value, provisional in [
                (2011, 4.73, False),
                (2023, 1.25, False),
                (2024, 1.26, True),
                (2025, 1.31, True),
            ]
        ],
    )
    summary = {
        "solar_costs": {
            "baseline_year": 2011,
            "latest_year": 2025,
            "dollar_base_year": 2025,
            "baseline_dc_sample_projects": 28,
            "latest_dc_sample_projects": 178,
            "baseline_weighted_mean_dc": 4.73,
            "latest_weighted_mean_dc": 1.31,
        }
    }
    house_style()
    fig, _, _, _ = solar_cost_chart(tmp_path, summary)
    try:
        solid, provisional = fig.axes[0].lines
        assert max(solid.get_xdata()) == 2023
        assert list(provisional.get_xdata()) == [2023, 2024, 2025]
        assert provisional.get_linestyle() == "--"
    finally:
        plt.close(fig)
