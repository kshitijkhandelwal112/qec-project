"""Phase 7 figure: where the qubits and checks of the rotated surface code are (distance 3 and 5).

Drawn from qec.surface.rotated_layout, the same object that the tests compare
with Stim's circuit. No simulation and no random numbers are involved.

Usage:  python scripts/phase7_layout_figure.py
"""

import argparse
from pathlib import Path

from qec import plotting, provenance, surface

NAME = "phase7_layout"
X_COLOUR, Z_COLOUR = plotting.SERIES[0], plotting.SERIES[1]


def draw(ax, distance, with_stim_numbers):
    from matplotlib.patches import Polygon

    layout = surface.rotated_layout(distance)
    size = 2 * distance

    def stim_number(x, y):          # Stim's numbering rule, checked in tests/test_surface.py
        return x + (size + 1) * (y // 2)

    for checks, colour, letter in ((layout.x_checks, X_COLOUR, "X"), (layout.z_checks, Z_COLOUR, "Z")):
        for (cx, cy), support in checks.items():
            if len(support) == 4:
                corners = [(cx - 1, cy - 1), (cx + 1, cy - 1), (cx + 1, cy + 1), (cx - 1, cy + 1)]
                letter_at = (cx, cy)
            else:                   # side check: a triangle with the measure qubit at its outer tip
                corners = [*support, (cx, cy)]
                letter_at = ((support[0][0] + support[1][0] + cx) / 3, (support[0][1] + support[1][1] + cy) / 3)
            ax.add_patch(Polygon(corners, closed=True, facecolor=colour, alpha=0.32, edgecolor="none", zorder=1))
            ax.add_patch(Polygon(corners, closed=True, facecolor="none", edgecolor=plotting.SURFACE, linewidth=2,
                                 zorder=2))
            ax.text(*letter_at, letter, ha="center", va="center", fontsize=11 if distance == 3 else 9,
                    color=plotting.TEXT, fontweight="bold", zorder=4)
            if with_stim_numbers:
                # below the letter in a square; just beyond the tip of a triangle
                dx, dy = (0, 0.42) if len(support) == 4 else (1.5 * (cx - letter_at[0]), 1.5 * (cy - letter_at[1]))
                ax.text(letter_at[0] + dx, letter_at[1] + dy, str(stim_number(cx, cy)), ha="center", va="center",
                        fontsize=7.5, color=plotting.TEXT_SECONDARY, zorder=4)
    # Logical operators: Z on the top row, X on the left column.
    ax.plot([1, size + 0.55], [1, 1], color=plotting.TEXT_SECONDARY, linewidth=2, solid_capstyle="round", zorder=3)
    ax.plot([1, 1], [1, size + 0.2], color=plotting.TEXT_SECONDARY, linewidth=2, solid_capstyle="round", zorder=3)
    ax.text(size + 0.7, 1, "logical Z:\nZ on this row", ha="left", va="center", fontsize=8.5,
            color=plotting.TEXT_SECONDARY)
    ax.text(1, size + 0.35, "logical X:\nX on this column", ha="center", va="top", fontsize=8.5,
            color=plotting.TEXT_SECONDARY)
    xs, ys = zip(*layout.data)
    ax.plot(xs, ys, linestyle="none", marker="o", markersize=11 if distance == 3 else 8.5, color=plotting.TEXT,
            markeredgecolor=plotting.SURFACE, markeredgewidth=1.5, zorder=5)
    if with_stim_numbers:
        for x, y in layout.data:
            ax.text(x + 0.3, y - 0.3, str(stim_number(x, y)), ha="left", va="center", fontsize=7.5,
                    color=plotting.TEXT_SECONDARY, zorder=6)
    plotting.style_axes(ax)
    ax.grid(False)
    ax.set_aspect("equal")
    ax.set_xlim(-0.6, size + 3.4)
    ax.set_ylim(size + 1.6, -0.6)             # y grows downwards, as in Stim's diagrams
    ax.set_xticks(range(0, size + 1))
    ax.set_yticks(range(0, size + 1))
    ax.set_xlabel("x")
    ax.set_ylabel("y", rotation=0, labelpad=10)
    counts = surface.expected_counts(distance, rounds=1)
    ax.set_title(f"distance {distance}: {counts['data_qubits']} data qubits, {counts['measure_qubits']} checks",
                 loc="left", fontsize=10.5, color=plotting.TEXT_SECONDARY)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--figures-dir", type=Path, default=provenance.REPO_ROOT / "figures")
    args = parser.parse_args()

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch

    fig, (left, right) = plt.subplots(1, 2, figsize=(11.5, 6.9), width_ratios=[10, 14], layout="constrained")
    # rect = (left, bottom, width, height): room for the title above, the legend and caption below
    fig.get_layout_engine().set(rect=(0, 0.13, 1, 0.78))
    fig.set_facecolor(plotting.SURFACE)
    draw(left, 3, with_stim_numbers=True)
    draw(right, 5, with_stim_numbers=False)
    handles = [
        Line2D([], [], linestyle="none", marker="o", markersize=9, color=plotting.TEXT,
               markeredgecolor=plotting.SURFACE, markeredgewidth=1.5, label="data qubit"),
        Patch(facecolor=X_COLOUR, alpha=0.32, label="X-type check: the product of X on its corners"),
        Patch(facecolor=Z_COLOUR, alpha=0.32, label="Z-type check: the product of Z on its corners"),
    ]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.005, 0.07), ncols=3, frameon=False, fontsize=9,
               labelcolor=plotting.TEXT_SECONDARY)
    fig.text(0.015, 0.975, "The rotated surface code: where the qubits and the checks are", ha="left", va="top",
             fontsize=12.5, color=plotting.TEXT, fontweight="bold")
    fig.text(
        0.015, 0.015,
        "Every coloured patch is one check and has one measure qubit: in the centre of a square, at the outer tip "
        "of a triangle.\nSmall numbers in the left panel are Stim's qubit numbers. Coordinates are those of "
        "Stim's generated circuits.",
        ha="left", va="bottom", fontsize=8.5, color=plotting.TEXT_SECONDARY)
    args.figures_dir.mkdir(parents=True, exist_ok=True)
    path = args.figures_dir / f"{NAME}.png"
    fig.savefig(path, dpi=160, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
