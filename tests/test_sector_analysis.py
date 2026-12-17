import matplotlib.pyplot as plt
import pytest

from unstuck.data import write_csv
from unstuck.sector_analysis import mean_contribution
from unstuck.sector_charts import sector_contribution_chart, sector_history_chart
from unstuck.vizstyle import house_style


def test_contribution_windows_use_mean_pp_and_exclude_the_baseline_year():
    assert mean_contribution({2011: 99, 2012: 0.1, 2013: 0.3}, 2011, 2013) == pytest.approx(0.2)


def test_missing_contribution_year_is_not_replaced_by_a_shorter_period():
    assert mean_contribution({2012: 0.1}, 2011, 2013) is None


def test_sector_figure_plots_contributions_not_industry_growth_rates(tmp_path):
    rows = [
        {
            "sector_code": code,
            "sector": name,
            "tfp_contribution_pp_2011_2019": older,
            "tfp_contribution_pp_2019_2024": newer,
            "measurement_caution": False,
            "tfp_cagr_pct": 99,
        }
        for code, name, older, newer in [
            ("23", "Construction", 0.1, -0.1),
            ("31-33", "Manufacturing", 0.2, 0.4),
        ]
    ]
    write_csv(tmp_path / "reports/sector_snapshot.csv", rows)
    house_style()
    fig, _, _, _ = sector_contribution_chart(tmp_path, {})
    try:
        plotted = [
            float(value)
            for collection in fig.axes[0].collections
            for value in collection.get_offsets()[:, 0]
        ]
        assert sorted(plotted) == [-0.1, 0.1, 0.2, 0.4]
    finally:
        plt.close(fig)


def test_historical_sector_figure_preserves_missing_cells_as_unavailable(tmp_path):
    write_csv(
        tmp_path / "data/processed/sector_historical_contributions.csv",
        [
            {
                "component": "MFP",
                "sector_key": "Construction",
                "period_start": 1947,
                "period_end": 1963,
                "published_average_annual_value": -0.03,
            }
        ],
    )
    house_style()
    fig, _, _, _ = sector_history_chart(tmp_path, {})
    try:
        labels = [text.get_text() for text in fig.axes[0].texts]
        assert "-0.03" in labels
        assert labels.count("N.A.") == 53
    finally:
        plt.close(fig)
