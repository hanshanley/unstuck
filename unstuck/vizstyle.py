"""Local UK Decline house style, without a dependency on another checkout."""

from __future__ import annotations

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.text import Text
from PIL import Image, ImageChops

BG, TEXT, MUTED, GRID = "#F7F5F0", "#1A1A1A", "#6B6B6B", "#D6D3CC"
ACCENT, BLUE = "#C85A3D", "#3D6F8C"
EXPORT_DPI = 200
BACKGROUNDS = {
    "substack": BG,
    "marginoferror": "#F2EFE7",
    "page_background": "#F5F5F5",
}
RC_PARAMS = {
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.8,
    "grid.color": GRID,
    "grid.alpha": 0.6,
    "grid.linewidth": 0.5,
    "font.family": "serif",
    "font.size": 12,
    "axes.titlesize": 17,
    "axes.titleweight": "bold",
    "axes.labelsize": 12,
    "figure.titlesize": 18,
    "legend.framealpha": 0.0,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": True,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "text.parse_math": False,
    "svg.fonttype": "none",
    "svg.hashsalt": "unstuck-pilot",
}


def house_style() -> None:
    plt.rcParams.update(RC_PARAMS)


def source_note(fig: plt.Figure, text: str) -> Text:
    return fig.text(
        0.015, 0.015, text, fontsize=8.5, color=MUTED, style="italic", va="bottom", linespacing=1.35
    )


def canvas(title: str, subtitle: str, note: str, *, figsize=(11, 6)) -> plt.Figure:
    fig = plt.figure(figsize=figsize, dpi=EXPORT_DPI)
    fig.text(0.5, 0.97, title, fontsize=18.5, fontweight="bold", va="top", ha="center")
    fig.text(0.5, 0.897, subtitle, fontsize=12, color=MUTED, va="top", ha="center")
    source_note(fig, note)
    return fig


def end_label(ax, x, y, text: str, color: str, *, fontsize: float = 10.5) -> Text:
    return ax.text(
        x,
        y,
        text,
        fontsize=fontsize,
        fontweight="bold",
        color=color,
        va="center",
        ha="left",
        path_effects=[pe.withStroke(linewidth=3, foreground="white")],
    )


def annual_line(ax, years, values, *, breaks=(), color=TEXT, linewidth=2.8) -> None:
    x, y = [], []
    for index, (year, value) in enumerate(zip(years, values, strict=True)):
        if index and (year in breaks or year != years[index - 1] + 1):
            x.append(year - 0.5)
            y.append(None)
        x.append(year)
        y.append(value)
    ax.plot(x, y, color=color, linewidth=linewidth)
    observed = dict(zip(years, values, strict=True))
    for year in breaks:
        if observed.get(year) is not None and observed.get(year - 1) is not None:
            ax.plot(
                [year - 1, year],
                [observed[year - 1], observed[year]],
                color=color,
                linewidth=linewidth * 0.8,
                linestyle=":",
            )


def paper_copy(image: Image.Image, background: str) -> Image.Image:
    rgba = image.convert("RGBA")
    source_color = Image.new("RGBA", (1, 1), BG).getpixel((0, 0))
    mask = Image.new("L", rgba.size, 255)
    for channel, expected in zip(rgba.split(), source_color, strict=True):
        selected = channel.point(lambda value, expected=expected: 255 if value == expected else 0)
        mask = ImageChops.multiply(mask, selected)
    return Image.composite(Image.new("RGBA", rgba.size, background), rgba, mask)
