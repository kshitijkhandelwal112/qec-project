"""Figures for the learning companion (exact formulas only; no simulation).

Run from the repository root:  python docs/learning_companion/figures/make_figures.py
Writes PNG files next to this script. Read-only with respect to the rest of the repository.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from qec import classical

HERE = Path(__file__).resolve().parent
# Categorical slots 1-4 (validated light-mode palette; lines are also directly labelled and use
# distinct markers, because two slots are below 3:1 contrast on the surface).
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
MARKERS = ["o", "s", "^", "D"]
INK, MUTED, GRID = "#1f1f1e", "#6b6a64", "#e4e3de"


def style(ax):
    ax.grid(True, color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def fig_repetition():
    """Figure 2.1: majority-vote failure probability of repetition codes against p."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), facecolor="#fcfcfb")
    p_log = np.logspace(-3, np.log10(0.5), 200)
    p_lin = np.linspace(0, 0.5, 200)
    for i, n in enumerate((1, 3, 5, 7)):
        f = (lambda p: p) if n == 1 else (lambda p, n=n: classical.repetition_failure_probability(n, p))
        y_log = np.array([f(p) for p in p_log])
        y_lin = np.array([f(p) for p in p_lin])
        label = "no code (n = 1)" if n == 1 else f"n = {n}"
        mk = np.arange(0, 200, 25)
        left.loglog(p_log, y_log, color=COLORS[i], lw=2, marker=MARKERS[i], markevery=list(mk), ms=6, label=label)
        right.plot(p_lin, y_lin, color=COLORS[i], lw=2, marker=MARKERS[i], markevery=list(mk), ms=6, label=label)
        # direct label at the left end of the log panel
        left.annotate(label, (p_log[0], y_log[0]), xytext=(-6, 0), textcoords="offset points",
                      ha="right", va="center", fontsize=9, color=INK)
    left.set_xlim(2e-4, 0.6)
    left.set_ylim(1e-12, 1)
    left.set_xlabel("physical flip probability p (log scale)")
    left.set_ylabel("probability that majority vote is wrong (log scale)")
    left.set_title("Small p: straight lines of slope (n+1)/2", color=INK, fontsize=11, loc="left")
    right.set_xlabel("physical flip probability p")
    right.set_ylabel("probability that majority vote is wrong")
    right.set_title("All codes meet at p = 1/2 (break-even)", color=INK, fontsize=11, loc="left")
    right.axvline(0.5, color=MUTED, lw=1, ls="--")
    right.legend(frameon=False, loc="upper left")
    for ax in (left, right):
        style(ax)
    fig.suptitle("Figure 2.1  Repetition codes under the binary symmetric channel (exact formulas, DERIVED)",
                 x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
    fig.tight_layout()
    out = HERE / "fig2_1_repetition_codes.png"
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    fig_repetition()
