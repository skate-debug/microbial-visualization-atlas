# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Interval (forest) plot: a Research Visualization Atlas template.

Shows estimated effects with their intervals against a reference value.
Filled points mark intervals that exclude the reference; open points mark
intervals that include it.

Data (data.csv): one row per estimate.
  term      category  the effect, coefficient or comparison
  estimate  number    the point estimate
  lower     number    lower interval bound
  upper     number    upper interval bound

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
OUTPUT = HERE / "output" / "interval-plot"
WIDTH_MM, HEIGHT_MM = 89, 62
X_LABEL = "Standardised effect on richness (95% CI)"
REFERENCE = 0.0      # 0 for differences and coefficients; use 1 with LOG_X for ratios
LOG_X = False
SORT = True          # sort by estimate; False keeps the file order (use it when terms have a natural order)
COLOR = "#0072B2"    # Okabe–Ito blue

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
    rows = [{**r, **{k: float(r[k]) for k in ("estimate", "lower", "upper")}} for r in csv.DictReader(f)]
bad = [r["term"] for r in rows if not r["lower"] <= r["estimate"] <= r["upper"]]
if bad:
    raise SystemExit(f"Estimate outside its interval for: {', '.join(bad)}")
if SORT:
    rows.sort(key=lambda r: r["estimate"])
else:
    rows.reverse()  # first row of the file at the top
y = np.arange(len(rows))
est = np.array([r["estimate"] for r in rows])
lo = np.array([r["lower"] for r in rows])
hi = np.array([r["upper"] for r in rows])
excludes = (lo > REFERENCE) | (hi < REFERENCE)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.axvline(REFERENCE, color="#999999", linewidth=0.6, zorder=0)
ax.hlines(y, lo, hi, color=COLOR, linewidth=1)
ax.scatter(est[excludes], y[excludes], s=14, color=COLOR, zorder=3, label="Interval excludes reference")
ax.scatter(est[~excludes], y[~excludes], s=14, facecolor="white", edgecolor=COLOR, linewidth=0.9, zorder=3,
           label="Interval includes reference")
ax.set_yticks(y, [r["term"] for r in rows])
ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False)
ax.set_ylim(-0.7, len(rows) - 0.3)
if LOG_X:
    ax.set_xscale("log")
ax.set_xlabel(X_LABEL)
ax.legend(loc="lower right", handletextpad=0.3, borderaxespad=0.2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
