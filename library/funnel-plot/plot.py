# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Funnel plot: a Research Visualization Atlas template.

Shows whether small studies report different effects from large ones: each
study's effect against its standard error (inverted, so large studies sit at
the top), around the fixed-effect pooled estimate, with the pseudo 95%
confidence funnel. An optional Egger test requires a suitable effect measure.

Data (data.csv): one row per study.
  study   category  study label
  effect  number    effect estimate on an additive scale, such as a log odds ratio
  se      number    its standard error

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
OUTPUT = HERE / "output" / "funnel-plot"
WIDTH_MM, HEIGHT_MM = 89, 72
EFFECT_LABEL = "Log odds ratio"
NULL_EFFECT = 0.0      # the value of no effect on this scale
COLOR = "#0072B2"      # Okabe–Ito blue
# For suitable measures such as raw mean differences, with varied precision.
# Leave off for odds ratios and standardised mean differences. See Cochrane
# Handbook 13.3.4.4 for limitations of the original Egger test.
RUN_EGGER = False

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
effect = np.array([float(r["effect"]) for r in rows])
se = np.array([float(r["se"]) for r in rows])
k = len(effect)
if k < 2 or not np.isfinite(effect).all() or not np.isfinite(se).all() or np.any(se <= 0):
    raise SystemExit("Provide at least two finite estimates with positive, finite standard errors.")
weight = 1 / se**2
pooled = np.sum(weight * effect) / np.sum(weight)
# Egger's test: regress the standard normal deviate on precision; the intercept measures asymmetry.
fmt = lambda v: f"{v:.2f}".replace("-", "\u2212")
note = f"Pooled (fixed effect) {fmt(pooled)}\n{k} studies"
if RUN_EGGER:
    if k < 10 or np.allclose(se, se[0]):
        raise SystemExit("Egger's test needs at least ten studies with varied precision.")
    fit = stats.linregress(1 / se, effect / se)
    if not np.isfinite(fit.intercept_stderr) or fit.intercept_stderr <= 0:
        raise SystemExit("Egger's intercept standard error is undefined or zero.")
    p = 2 * stats.t.sf(abs(fit.intercept / fit.intercept_stderr), k - 2)
    note += f"\nEgger test intercept {fmt(fit.intercept)}, P = {p:.2g}"

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
top = se.max() * 1.08
grid = np.array([0, top])
ax.fill_betweenx(grid, pooled - 1.96 * grid, pooled + 1.96 * grid, color="#999999", alpha=0.12, linewidth=0)
for sign in (-1, 1):
    ax.plot(pooled + sign * 1.96 * grid, grid, color="#666666", linewidth=0.6, linestyle=(0, (4, 2)))
ax.axvline(pooled, color="#333333", linewidth=0.8)
ax.axvline(NULL_EFFECT, color="#BBBBBB", linewidth=0.6, linestyle=(0, (1, 1.5)))
ax.scatter(effect, se, s=14, color=COLOR, edgecolor="white", linewidth=0.3, zorder=3)
ax.set_ylim(top, 0)
ax.set_xlabel(EFFECT_LABEL)
ax.set_ylabel("Standard error")
ax.text(0.98, 0.03, note,
        transform=ax.transAxes, ha="right", va="bottom", fontsize=6, color="#333333", linespacing=1.4)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
