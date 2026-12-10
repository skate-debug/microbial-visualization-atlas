# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Scatter plot with fitted line: a Research Visualization Atlas template.

Shows how one variable changes with another, with an ordinary least-squares
fit, its 95% band and the fitted equation. With both log axes switched on,
the fit is a power law on log10 scales.

Data (data.csv): one row per observation.
  species           category  identifier of the observation
  body_mass_g       number    predictor (set X_COLUMN for another column)
  metabolic_rate_w  number    response (set Y_COLUMN for another column)

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy, scipy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "scatter-fit"
WIDTH_MM, HEIGHT_MM = 89, 70
X_COLUMN, Y_COLUMN = "body_mass_g", "metabolic_rate_w"
X_LABEL, Y_LABEL = "Body mass (g)", "Metabolic rate (W)"
LOG_X, LOG_Y = True, True   # fit and draw on log10 scales
BAND = "confidence"         # "confidence" for the fitted mean, "prediction" for new observations
COLOR = "#0072B2"           # Okabe–Ito blue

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

# Data and fit -------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
X = np.array([float(r[X_COLUMN]) for r in rows])
Y = np.array([float(r[Y_COLUMN]) for r in rows])
if (LOG_X and (X <= 0).any()) or (LOG_Y and (Y <= 0).any()):
    raise SystemExit("Log axes need positive values.")
x = np.log10(X) if LOG_X else X
y = np.log10(Y) if LOG_Y else Y

n = len(x)
fit = stats.linregress(x, y)
residual_sd = np.sqrt(np.sum((y - (fit.intercept + fit.slope * x)) ** 2) / (n - 2))
t = stats.t.ppf(0.975, n - 2)
grid = np.linspace(x.min(), x.max(), 200)
centre = fit.intercept + fit.slope * grid
extra = 1.0 if BAND == "prediction" else 0.0
half = t * residual_sd * np.sqrt(extra + 1 / n + (grid - x.mean()) ** 2 / np.sum((x - x.mean()) ** 2))
back_x = (lambda v: 10**v) if LOG_X else (lambda v: v)
back_y = (lambda v: 10**v) if LOG_Y else (lambda v: v)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.fill_between(back_x(grid), back_y(centre - half), back_y(centre + half), color=COLOR, alpha=0.18, linewidth=0)
ax.plot(back_x(grid), back_y(centre), color=COLOR, linewidth=1)
ax.scatter(X, Y, s=9, color=COLOR, alpha=0.8, edgecolor="white", linewidth=0.3, zorder=3)
if LOG_X:
    ax.set_xscale("log")
if LOG_Y:
    ax.set_yscale("log")
ax.set_xlabel(X_LABEL + (", log scale" if LOG_X else ""))
ax.set_ylabel(Y_LABEL + (", log scale" if LOG_Y else ""))
slope_ci = t * fit.stderr
ax.text(0.03, 0.97, f"slope {fit.slope:.2f} (95% CI {fit.slope - slope_ci:.2f} to {fit.slope + slope_ci:.2f})\n"
        f"$R^2$ = {fit.rvalue**2:.2f}, n = {n}; band: 95% {BAND} interval",
        transform=ax.transAxes, ha="left", va="top", fontsize=6, color="#333333", linespacing=1.5)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
