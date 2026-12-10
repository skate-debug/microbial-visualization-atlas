# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Raincloud plot: a Research Visualization Atlas template.

Shows how a measurement is distributed in each group, with every observation
visible beside a density outline and a box summary.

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
OUTPUT = HERE / "output" / "raincloud"
WIDTH_MM, HEIGHT_MM = 89, 62
VALUE_LABEL = "Cell length (µm)"
GROUP_ORDER = None      # e.g. ["Control", "Low salt", "High salt"]; None keeps file order
BANDWIDTH = None        # density bandwidth in data units; None uses Silverman's rule
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"]  # Okabe–Ito
SEED = 1                # fixes the point jitter so reruns are identical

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
if len(groups) > len(COLORS):
    raise SystemExit(f"{len(groups)} groups but {len(COLORS)} colours: merge groups or use panels.")


def bandwidth_for(x):
    """Silverman's rule of thumb, unless BANDWIDTH is set."""
    if BANDWIDTH is not None:
        return BANDWIDTH
    iqr = np.subtract(*np.percentile(x, [75, 25]))
    return 0.9 * min(x.std(ddof=1), iqr / 1.34) * len(x) ** -0.2


def cloud(x):
    """Gaussian kernel density from 3 bandwidths beyond the data, with near-zero tails trimmed."""
    bw = bandwidth_for(x)
    grid = np.linspace(x.min() - 3 * bw, x.max() + 3 * bw, 400)
    dens = np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(axis=1)
    keep = np.flatnonzero(dens >= 0.005 * dens.max())
    span = slice(keep[0], keep[-1] + 1)
    return grid[span], dens[span] / dens.max()


# Plot ---------------------------------------------------------------------
rng = np.random.default_rng(SEED)
clouds = {g: cloud(values[g]) for g in groups}
left = min(c[0][0] for c in clouds.values())
right = max(c[0][-1] for c in clouds.values())
label_x = right + 0.02 * (right - left)

fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for i, group in enumerate(groups):
    x, color, y = values[group], COLORS[i], len(groups) - 1 - i   # first group on top
    grid, height = clouds[group]
    ax.fill_between(grid, y + 0.08, y + 0.08 + 0.4 * height, color=color, alpha=0.3, linewidth=0)
    ax.plot(grid, y + 0.08 + 0.4 * height, color=color, linewidth=0.8)

    q1, median, q3 = np.percentile(x, [25, 50, 75])
    lo_whisker = x[x >= q1 - 1.5 * (q3 - q1)].min()
    hi_whisker = x[x <= q3 + 1.5 * (q3 - q1)].max()
    ax.plot([lo_whisker, hi_whisker], [y, y], color="black", linewidth=0.6)
    ax.add_patch(plt.Rectangle((q1, y - 0.045), q3 - q1, 0.09, facecolor="white", edgecolor="black", linewidth=0.6, zorder=3))
    ax.plot([median, median], [y - 0.045, y + 0.045], color="black", linewidth=1.1, zorder=4)

    rain = y - 0.12 - rng.uniform(0, 0.2, len(x))
    ax.scatter(x, rain, s=3, color=color, alpha=0.75, linewidths=0)
    ax.text(label_x, y, f"n = {len(x)}", va="center", fontsize=6, color="#444444")

ax.set_yticks(range(len(groups)), labels=groups[::-1])
ax.set_ylim(-0.42, len(groups) - 0.5)
ax.set_xlim(left, right + 0.14 * (right - left))
ax.set_xlabel(VALUE_LABEL)
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
