import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pytest
from PIL import Image

from unstuck.charts import audit_text, canvas, house_style
from unstuck.data import write_csv
from unstuck.extra_charts import cancer_mortality_chart, solar_cost_chart
from unstuck.postwar_charts import energy_history_chart, gdp_history_chart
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


def test_chart_audit_ignores_out_of_view_ticks_that_are_not_rendered():
    house_style()
    fig = canvas("A title", "A subtitle", "A source")
    ax = fig.add_axes((0.2, 0.2, 0.5, 0.5))
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_locator(ticker.FixedLocator([-10, 0, 1, 10]))
    try:
        audit_text(fig)
        fig.text(1.1, 0.5, "Visible clipped annotation")
        with pytest.raises(ValueError, match="Clipped chart text"):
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


def test_gdp_history_uses_actual_1945_data_and_does_not_plot_an_unavailable_endpoint(tmp_path):
    write_csv(
        tmp_path / "data/processed/real_gdp_per_capita_annual.csv",
        [
            {"year": year, "derived_real_gdp_per_capita_chained_2017_usd": value}
            for year, value in [(1945, 10000), (1947, 12000), (2025, 80000), (2026, None)]
        ],
    )
    summary = {
        "historical_context": {
            "frame_start_year": 1945,
            "real_gdp_per_capita": {
                "first_value": 10000,
                "latest_value": 80000,
                "latest_year": 2025,
            },
        }
    }
    house_style()
    fig, rows, _, _ = gdp_history_chart(tmp_path, summary)
    try:
        assert [int(row["year"]) for row in rows] == [1945, 1947, 2025]
        assert None in fig.axes[0].lines[0].get_ydata()
    finally:
        plt.close(fig)


def test_energy_history_figure_does_not_turn_missing_pre_series_data_into_zero(tmp_path):
    write_csv(
        tmp_path / "data/processed/postwar_energy_annual.csv",
        [
            {
                "year": year,
                "generation_kwh_per_person": generation,
                "real_residential_price_cents_per_kwh": price,
            }
            for year, generation, price in [
                (1945, None, None),
                (1949, 500, None),
                (1960, 1000, 20),
                (2025, 2000, 10),
            ]
        ],
    )
    summary = {
        "historical_context": {
            "energy": {
                "first_generation_year": 1949,
                "first_price_year": 1960,
            }
        }
    }
    house_style()
    fig, rows, _, _ = energy_history_chart(tmp_path, summary)
    try:
        assert rows[0]["generation_mwh_per_person"] is None
        assert rows[1]["generation_mwh_per_person"] == 0.5
        assert fig.axes[0].lines[0].get_ydata()[0] is None
    finally:
        plt.close(fig)
