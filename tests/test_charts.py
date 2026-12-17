import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import pytest
from PIL import Image

from unstuck.charts import audit_text, canvas, house_style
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
