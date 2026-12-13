# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Quantile-quantile (Q-Q) plot: a Research Visualization Atlas template.

Compares a sample's quantiles with those of a normal distribution. The
reference line passes through the quartiles, as in R's qqline, and the band
is a 95% envelope from simulated normal samples of the same size. Points
outside the envelope are highlighted.

Data (data.csv): one row per observation.
  error_um  number  the values to check (set VALUE_COLUMN for another column)

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "qq-plot"
WIDTH_MM, HEIGHT_MM = 89, 72
VALUE_COLUMN = "error_um"
VALUE_LABEL = "Sample quantiles: measurement error (µm)"
LEVEL = 0.95          # envelope coverage
SIMULATIONS = 999     # simulated samples for the envelope
SEED = 1
INSIDE, OUTSIDE = "#0072B2", "#D55E00"  # Okabe–Ito blue and vermillion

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
    x = np.sort([float(r[VALUE_COLUMN]) for r in csv.DictReader(f)])
n = len(x)
normal = NormalDist()
theory = np.array([normal.inv_cdf((i - 0.5) / n) for i in range(1, n + 1)])  # Hazen plotting positions
q1, q3 = np.percentile(x, [25, 75])
slope = (q3 - q1) / (normal.inv_cdf(0.75) - normal.inv_cdf(0.25))
intercept = q1 - slope * normal.inv_cdf(0.25)
sims = np.sort(np.random.default_rng(SEED).normal(intercept, slope, size=(SIMULATIONS, n)), axis=1)
low, high = np.percentile(sims, [50 * (1 - LEVEL), 50 * (1 + LEVEL)], axis=0)
outside = (x < low) | (x > high)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.fill_between(theory, low, high, color=INSIDE, alpha=0.13, linewidth=0, label=f"{LEVEL:.0%} simulation envelope")
ax.plot(theory[[0, -1]], intercept + slope * theory[[0, -1]], color="#555555", linewidth=0.8,
        label="Normal line through the quartiles")
ax.scatter(theory[~outside], x[~outside], s=7, color=INSIDE, linewidths=0, zorder=3)
ax.scatter(theory[outside], x[outside], s=10, color=OUTSIDE, linewidths=0, zorder=4,
           label=f"Outside the envelope ({outside.sum()} of {n})")
ax.set_xlabel("Theoretical quantiles of a standard normal distribution")
ax.set_ylabel(VALUE_LABEL)
ax.legend(loc="upper left", handlelength=1.4)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
