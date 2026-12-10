# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Filled contour plot: a Research Visualization Atlas template.

Shows a quantity defined across two continuous dimensions, here a vertical
ocean section, as filled bands between contour levels with labelled contour
lines and the stations where profiles were measured.

Data (data.csv): one row per grid point (a complete, regular grid).
  distance_km    number  first coordinate
  depth_m        number  second coordinate (drawn increasing downward)
  temperature_c  number  the value at that point

Replace data.csv with your own grid, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example field is synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "contour"
WIDTH_MM, HEIGHT_MM = 89, 62
X, Y, Z = "distance_km", "depth_m", "temperature_c"
X_LABEL, Y_LABEL, Z_LABEL = "Distance along transect (km)", "Depth (m)", "Temperature (°C)"
LEVELS = np.arange(8, 28, 2)          # contour interval: state it in the caption
INVERT_Y = True                       # depth increases downward
STATIONS = [20, 80, 140, 200, 260]    # where profiles were measured; [] to omit
COLORMAP = "viridis"                  # perceptually uniform; avoid rainbow maps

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
    rows = [(float(r[X]), float(r[Y]), float(r[Z])) for r in csv.DictReader(f)]
xs = np.unique([r[0] for r in rows])
ys = np.unique([r[1] for r in rows])
if len(rows) != len(xs) * len(ys):
    raise SystemExit("The data are not a complete regular grid: interpolate first, and say how.")
grid = np.full((len(ys), len(xs)), np.nan)
for x, y, z in rows:
    grid[np.searchsorted(ys, y), np.searchsorted(xs, x)] = z

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
filled = ax.contourf(xs, ys, grid, levels=LEVELS, cmap=COLORMAP, extend="both")
lines = ax.contour(xs, ys, grid, levels=LEVELS, colors="black", linewidths=0.3)
ax.clabel(lines, levels=LEVELS[::2], fmt="%g", fontsize=5.5, inline_spacing=2)
for s in STATIONS:
    ax.plot(s, ys.min(), marker="v", markersize=3.5, color="black", clip_on=False, zorder=5)
if INVERT_Y:
    ax.invert_yaxis()
ax.set_xlabel(X_LABEL)
ax.set_ylabel(Y_LABEL)
bar = fig.colorbar(filled, ax=ax, aspect=25, pad=0.02)
bar.set_label(Z_LABEL)
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
