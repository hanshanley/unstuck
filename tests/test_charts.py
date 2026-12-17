import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pytest

from unstuck.charts import audit_text, canvas, house_style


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
