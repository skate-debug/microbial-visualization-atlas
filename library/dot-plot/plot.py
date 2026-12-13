# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Cleveland dot plot: a Research Visualization Atlas template.

Compares one value across many named categories: one dot per category on a
shared scale, sorted by value, with light guides to the labels. Dots are read
by position, which people judge more accurately than bar length or angle.

Data (data.csv): one row per category.
  category  category  the name of each item
  value     number    its value, in its units

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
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
OUTPUT = HERE / "output" / "dot-plot"
WIDTH_MM, HEIGHT_MM = 89, 70
VALUE_LABEL = r"Nitrogen deposition (kg N ha$^{-1}$ yr$^{-1}$)"
SORT = True           # largest at the top; False keeps the file order (use it for a natural order)
INCLUDE_ZERO = True   # start the axis at zero when readers will compare ratios
COLOR = "#0072B2"     # Okabe–Ito blue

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
    rows = [(r["category"], float(r["value"])) for r in csv.DictReader(f)]
rows = sorted(rows, key=lambda r: r[1]) if SORT else rows[::-1]   # the first row ends up at the top
names = [r[0] for r in rows]
values = np.array([r[1] for r in rows])
y = np.arange(len(rows))

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for yi in y:
    ax.axhline(yi, color="#E4E4E4", linewidth=0.5, zorder=0)
ax.scatter(values, y, s=18, color=COLOR, zorder=3)
ax.set_yticks(y, names)
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)
ax.set_ylim(-0.7, len(rows) - 0.3)
low = 0 if INCLUDE_ZERO else values.min() - 0.05 * np.ptp(values)
ax.set_xlim(low, values.max() * 1.05)
ax.set_xlabel(VALUE_LABEL + ("" if INCLUDE_ZERO else ", axis does not start at zero"))

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
