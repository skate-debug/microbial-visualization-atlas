# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Violin plot: a Research Visualization Atlas template.

Shows the shape of a measurement's distribution in each group as a mirrored
density outline, trimmed to the data, with the quartiles, the median and
every observation inside. Each violin has the same maximum width.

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
OUTPUT = HERE / "output" / "violin"
WIDTH_MM, HEIGHT_MM = 89, 62
VALUE_LABEL = "Root length (cm)"
GROUP_ORDER = None   # None keeps file order
BANDWIDTH = None     # in data units; None uses Silverman's rule (R's "nrd0") for each group
TRIM = True          # end each outline at the smallest and largest observation
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"]  # Okabe–Ito
SEED = 1             # fixes the point jitter so reruns are identical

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


def density(x):
    """Gaussian kernel density on a grid over the data (or 3 bandwidths beyond it when not trimmed)."""
    iqr = np.subtract(*np.percentile(x, [75, 25]))
    bw = BANDWIDTH or 0.9 * min(x.std(ddof=1), iqr / 1.34) * len(x) ** -0.2
    pad = 0 if TRIM else 3 * bw
    grid = np.linspace(x.min() - pad, x.max() + pad, 300)
    return grid, np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(axis=1)


# Plot ---------------------------------------------------------------------
rng = np.random.default_rng(SEED)
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for i, group in enumerate(groups):
    v = values[group]
    grid, dens = density(v)
    half = 0.38 * dens / dens.max()
    ax.fill_betweenx(grid, i - half, i + half, color=COLORS[i], alpha=0.3, linewidth=0)
    ax.plot(i - half, grid, color=COLORS[i], linewidth=0.7)
    ax.plot(i + half, grid, color=COLORS[i], linewidth=0.7)
    ax.scatter(i + rng.uniform(-0.06, 0.06, len(v)), v, s=2.5, color="#333333", alpha=0.45, linewidths=0, zorder=3)
    q1, median, q3 = np.percentile(v, [25, 50, 75])
    ax.plot([i, i], [q1, q3], color="#222222", linewidth=2.4, solid_capstyle="butt", zorder=4)
    ax.scatter([i], [median], s=12, color="white", edgecolor="#222222", linewidth=0.6, zorder=5)
ax.set_xticks(range(len(groups)), [f"{g}\nn = {len(values[g])}" for g in groups])
ax.set_xlim(-0.55, len(groups) - 0.45)
ax.tick_params(axis="x", length=0)
ax.set_ylabel(VALUE_LABEL)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
