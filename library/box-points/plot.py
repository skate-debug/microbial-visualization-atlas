# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Box plot with observations: a Research Visualization Atlas template.

Shows the median, quartiles and range of a measurement in each group as Tukey
boxes, with every observation drawn on top and the group size under each
label. Groups with fewer than five observations get points only.

Data (data.csv): one row per observation.
  group  category  the group the observation belongs to
  value  number    the measurement, in its units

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
OUTPUT = HERE / "output" / "box-points"
WIDTH_MM, HEIGHT_MM = 89, 62
VALUE_LABEL = r"Chlorophyll $a$ (µg L$^{-1}$)"
GROUP_ORDER = None      # None keeps file order
LOG_Y = False
POINT_COLOR = "#0072B2"  # one series, one colour: the axis already names each group
SEED = 1                 # fixes the point jitter so reruns are identical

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
groups = GROUP_ORDER or list(dict.fromkeys(r["group"] for r in rows))
values = {g: np.array([float(r["value"]) for r in rows if r["group"] == g]) for g in groups}

# Plot ---------------------------------------------------------------------
rng = np.random.default_rng(SEED)
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for i, group in enumerate(groups):
    v = values[group]
    if len(v) >= 5:  # a box from fewer points would mislead
        q1, median, q3 = np.percentile(v, [25, 50, 75])
        low = v[v >= q1 - 1.5 * (q3 - q1)].min()
        high = v[v <= q3 + 1.5 * (q3 - q1)].max()
        ax.add_patch(plt.Rectangle((i - 0.25, q1), 0.5, q3 - q1, facecolor="white", edgecolor="black", linewidth=0.7, zorder=2))
        ax.plot([i - 0.25, i + 0.25], [median, median], color="black", linewidth=1.4, zorder=3)
        for end, edge in ((low, q1), (high, q3)):
            ax.plot([i, i], [end, edge], color="black", linewidth=0.7, zorder=1)
            ax.plot([i - 0.07, i + 0.07], [end, end], color="black", linewidth=0.7, zorder=1)
    ax.scatter(i + rng.uniform(-0.17, 0.17, len(v)), v, s=9, color=POINT_COLOR, alpha=0.8, edgecolor="white",
               linewidth=0.3, zorder=4)
ax.set_xticks(range(len(groups)), [f"{g}\nn = {len(values[g])}" for g in groups])
ax.set_xlim(-0.6, len(groups) - 0.4)
ax.tick_params(axis="x", length=0)
if LOG_Y:
    ax.set_yscale("log")
ax.set_ylabel(VALUE_LABEL)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
