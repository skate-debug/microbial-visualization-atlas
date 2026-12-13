# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Vector field (phase portrait): a Research Visualization Atlas template.

Shows the direction and speed of a two-dimensional field: an arrow of equal
length at each grid point gives the direction, its colour the speed, and any
equilibria are marked. Both axes share one scale so that directions are true.

Data (grid.csv): one row per point of a regular grid.
  x, y  number  position
  u, v  number  the two components of the vector at that point

Replace grid.csv with your own grid, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example is a predator-prey model.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "grid.csv"
OUTPUT = HERE / "output" / "vector-field"
WIDTH_MM, HEIGHT_MM = 89, 66
X_LABEL, Y_LABEL = "Prey density", "Predator density"
SPEED_LABEL = "Speed of change"
EQUILIBRIA = [(4.0, 2.75)]   # points to mark, such as the fixed points of a model; [] for none
ARROW = 0.8                  # arrow length as a fraction of the grid spacing
COLORMAP = "viridis"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "legend.fontsize": 6.5, "legend.frameon": False,
    "axes.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "svg.fonttype": "none",   # text stays editable in vector editors
    "pdf.fonttype": 42,       # embeds TrueType fonts, as most journals require
    "svg.hashsalt": "atlas",  # stable element ids between runs
})

# Data ---------------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    x, y, u, v = np.array([[float(r[k]) for k in ("x", "y", "u", "v")] for r in csv.DictReader(f)]).T
speed = np.hypot(u, v)
with np.errstate(invalid="ignore", divide="ignore"):
    du, dv = np.where(speed > 0, u / speed, 0), np.where(speed > 0, v / speed, 0)
spacing = min(np.diff(np.unique(x)).min(), np.diff(np.unique(y)).min())

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
arrows = ax.quiver(x, y, du, dv, speed, cmap=COLORMAP, angles="xy", scale_units="xy", scale=1 / (ARROW * spacing),
                   pivot="mid", width=0.0045, headwidth=3.5, headlength=4, headaxislength=3.5)
for ex, ey in EQUILIBRIA:
    ax.scatter(ex, ey, s=22, facecolor="white", edgecolor="black", linewidth=0.8, zorder=3)
    ax.annotate("Equilibrium", (ex, ey), xytext=(5, 5), textcoords="offset points", fontsize=6, zorder=4,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.9))
ax.set_aspect("equal")
ax.set_xlim(x.min() - spacing, x.max() + spacing)
ax.set_ylim(y.min() - spacing, y.max() + spacing)
ax.set_xlabel(X_LABEL)
ax.set_ylabel(Y_LABEL)
bar = fig.colorbar(arrows, ax=ax, shrink=0.8, aspect=18, pad=0.02)
bar.set_label(SPEED_LABEL)
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
