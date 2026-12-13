# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Ridgeline plot: a Research Visualization Atlas template.

Shows how a distribution shifts across many ordered groups: one density curve
per group on a shared value axis, stacked top to bottom with a slight overlap,
and a tick at each median. Every ridge is scaled to the same height.

Data (data.csv): one row per observation.
  group  category  the ordered group, such as the month (file order is kept)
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
OUTPUT = HERE / "output" / "ridgeline"
WIDTH_MM, HEIGHT_MM = 89, 85
VALUE_LABEL = "Sea-surface temperature (°C)"
OVERLAP = 1.7       # ridge height, in multiples of the spacing between ridges
FILL, LINE = "#99C7E0", "#0072B2"  # a light tint of Okabe–Ito blue, with the full colour for outlines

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
groups = list(dict.fromkeys(r["group"] for r in rows))
values = {g: np.array([float(r["value"]) for r in rows if r["group"] == g]) for g in groups}


def ridge(x):
    """Gaussian kernel density (Silverman's rule) from 3 bandwidths beyond the data, near-zero tails trimmed."""
    iqr = np.subtract(*np.percentile(x, [75, 25]))
    bw = 0.9 * min(x.std(ddof=1), iqr / 1.34) * len(x) ** -0.2
    grid = np.linspace(x.min() - 3 * bw, x.max() + 3 * bw, 300)
    dens = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(axis=1)
    keep = np.flatnonzero(dens >= 0.005 * dens.max())
    span = slice(keep[0], keep[-1] + 1)
    return grid[span], dens[span] / dens.max()


# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for i, group in enumerate(groups):  # the first group at the top; lower ridges drawn over upper ones
    base = len(groups) - 1 - i
    grid, height = ridge(values[group])
    top = base + OVERLAP * height
    ax.fill_between(grid, base, top, facecolor=FILL, edgecolor="white", linewidth=0.8, zorder=2 * i)
    ax.plot(grid, top, color=LINE, linewidth=0.7, zorder=2 * i + 1)
    median = np.median(values[group])
    ax.plot([median, median], [base, base + OVERLAP * np.interp(median, grid, height)], color=LINE, linewidth=0.8,
            zorder=2 * i + 1)
ax.set_yticks(range(len(groups)), groups[::-1])
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)
ax.set_ylim(-0.2, len(groups) - 1 + OVERLAP + 0.2)
ax.set_xlabel(VALUE_LABEL)
ax.text(1, 1, f"n = {min(len(v) for v in values.values())}" + ("" if len({len(v) for v in values.values()}) == 1 else "+") +
        " per group; ticks mark medians", transform=ax.transAxes, ha="right", va="top", fontsize=6, color="#444444")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
