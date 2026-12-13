# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Hexagonal binning (hexbin): a Research Visualization Atlas template.

Shows how two variables relate when there are too many points to see: the
plane is cut into hexagons coloured by how many observations fall in each,
on a log colour scale so that sparse regions stay visible.

Data (data.csv): one row per observation.
  cell_area_um2    number  first variable (set X_COLUMN for another column)
  fluorescence_au  number  second variable (set Y_COLUMN for another column)

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.colors import LogNorm
from matplotlib.ticker import FuncFormatter

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "hexbin"
WIDTH_MM, HEIGHT_MM = 89, 72
X_COLUMN, Y_COLUMN = "cell_area_um2", "fluorescence_au"
X_LABEL, Y_LABEL = "Cell area (µm²)", "Mean fluorescence (a.u.)"
BINS = 45            # hexagons across the x range; keep it fixed across compared panels
LOG_COUNTS = True    # log colour scale so that sparse regions stay visible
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
    rows = list(csv.DictReader(f))
x = np.array([float(r[X_COLUMN]) for r in rows])
y = np.array([float(r[Y_COLUMN]) for r in rows])

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
cells = ax.hexbin(x, y, gridsize=BINS, mincnt=1, cmap=COLORMAP, norm=LogNorm() if LOG_COUNTS else None,
                  linewidths=0.1, edgecolors="face")
bar = fig.colorbar(cells, ax=ax, aspect=25, pad=0.02)
bar.set_label("Observations per hexagon" + (", log scale" if LOG_COUNTS else ""))
bar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)
ax.set_xlabel(X_LABEL)
ax.set_ylabel(Y_LABEL)
ax.set_title(f"n = {len(x):,} cells; {BINS} hexagons across", fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
