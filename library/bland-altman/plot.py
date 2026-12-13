# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Bland-Altman agreement plot: a Research Visualization Atlas template.

Shows whether two measurement methods agree: the difference between them
against their mean, with the mean difference (bias), the 95% limits of
agreement and the 95% confidence intervals of all three. A regression of the
differences on the means tests for proportional bias and is drawn when it is
significant.

Data (data.csv): one row per sample measured by both methods.
  sample    category  sample identifier
  method_a  number    result from the first method
  method_b  number    result from the second method, in the same units

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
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
OUTPUT = HERE / "output" / "bland-altman"
WIDTH_MM, HEIGHT_MM = 89, 70
NAME_A, NAME_B = "Colorimetric", "Ion chromatography"
UNIT = r"µmol L$^{-1}$"
COLOR = "#0072B2"    # Okabe–Ito blue
TREND = "#D55E00"    # proportional-bias line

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

# Data and statistics ------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
a = np.array([float(r["method_a"]) for r in rows])
b = np.array([float(r["method_b"]) for r in rows])
mean, diff = (a + b) / 2, a - b
n = len(diff)
bias, sd = diff.mean(), diff.std(ddof=1)
t = stats.t.ppf(0.975, n - 1)
limits = {"Upper limit": bias + 1.96 * sd, "Bias": bias, "Lower limit": bias - 1.96 * sd}
half = {"Bias": t * sd / np.sqrt(n)} | {k: t * sd * np.sqrt(3 / n) for k in ("Upper limit", "Lower limit")}  # Bland and Altman (1999)
trend = stats.linregress(mean, diff)
fmt = lambda v: f"{v:.2f}".replace("-", "\u2212")

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.axhline(0, color="#DDDDDD", linewidth=0.6, zorder=0)
for name, value in limits.items():
    ax.axhspan(value - half[name], value + half[name], color="#999999", alpha=0.15, linewidth=0, zorder=1)
    ax.axhline(value, color="#333333", linewidth=0.8 if name == "Bias" else 0.6,
               linestyle="solid" if name == "Bias" else (0, (4, 2)), zorder=2)
    label = "Mean difference" if name == "Bias" else ("+1.96 SD" if name == "Upper limit" else "\u22121.96 SD")
    ax.text(1.0, value, f" {label}\n {fmt(value)}", transform=ax.get_yaxis_transform(), va="center", ha="left",
            fontsize=6, color="#333333", linespacing=1.2)
ax.scatter(mean, diff, s=12, color=COLOR, edgecolor="white", linewidth=0.3, zorder=3)
if trend.pvalue < 0.05:
    xs = np.array([mean.min(), mean.max()])
    ax.plot(xs, trend.intercept + trend.slope * xs, color=TREND, linewidth=0.8, linestyle=(0, (1, 1.5)), zorder=2)
    ax.text(0.02, 0.97, f"Proportional bias: slope {trend.slope:.3f}, P = {trend.pvalue:.2g}", transform=ax.transAxes,
            va="top", fontsize=6, color=TREND)
ax.set_xlabel(f"Mean of the two methods ({UNIT})")
ax.set_ylabel(f"{NAME_A} \u2212 {NAME_B} ({UNIT})")
ax.set_title(f"n = {n} samples; bands show 95% confidence intervals", fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
