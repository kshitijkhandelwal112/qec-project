"""Shared look for every figure in the project: colours and axis styling.

The series colours are a fixed, ordered set that was checked for colour-blind
separation. Use them in order (first series = SERIES[0], ...) and keep text in
the TEXT colours, never in a series colour. Two of the colours (index 2 and 3)
are pale against the background, so always add direct labels or a data table.
"""

SURFACE = "#fcfcfb"         # figure and axes background
TEXT = "#0b0b0b"            # titles
TEXT_SECONDARY = "#52514e"  # axis labels, direct labels, captions
MUTED = "#898781"           # tick labels, quiet annotations
GRID = "#e1e0d9"
AXIS = "#c3c2b7"

SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]

LINE_WIDTH = 2
MARKER = dict(marker="o", markersize=7, markeredgecolor=SURFACE, markeredgewidth=1.5)


def style_axes(ax):
    """Quiet axes: no box, thin solid grid behind the data, muted ticks."""
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(AXIS)
        ax.spines[side].set_linewidth(1)
    ax.grid(True, which="major", color=GRID, linewidth=0.8, linestyle="-")
    ax.grid(False, which="minor")
    ax.set_axisbelow(True)
    ax.tick_params(which="both", colors=MUTED, labelsize=9, length=3)
    ax.tick_params(which="minor", length=0)
    ax.xaxis.label.set_color(TEXT_SECONDARY)
    ax.yaxis.label.set_color(TEXT_SECONDARY)
