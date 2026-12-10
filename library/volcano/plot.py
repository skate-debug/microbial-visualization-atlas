# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Volcano plot: a Research Visualization Atlas template.

Shows effect size against significance for many features tested in one
contrast, with the thresholds drawn and the strongest changes labelled.

Data (data.csv): one row per feature.
  feature           category  feature identifier
  log2_fold_change  number    effect size on a log2 scale
  adjusted_p        number    P value after multiple-testing correction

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
OUTPUT = HERE / "output" / "volcano"
WIDTH_MM, HEIGHT_MM = 89, 70
FC_THRESHOLD = 1.0   # absolute log2 fold change
P_THRESHOLD = 0.05   # adjusted P
LABEL_TOP = 6        # label this many of the most significant features past both thresholds
UP, DOWN, OTHER = "#D55E00", "#0072B2", "#BBBBBB"  # Okabe–Ito vermillion and blue, neutral grey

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
names = np.array([r["feature"] for r in rows])
lfc = np.array([float(r["log2_fold_change"]) for r in rows])
p = np.array([float(r["adjusted_p"]) for r in rows])
if (p <= 0).any() or (p > 1).any():
    raise SystemExit("Adjusted P values must lie in (0, 1].")
y = -np.log10(p)
up = (lfc >= FC_THRESHOLD) & (p < P_THRESHOLD)
down = (lfc <= -FC_THRESHOLD) & (p < P_THRESHOLD)
other = ~(up | down)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.scatter(lfc[other], y[other], s=2.5, color=OTHER, linewidths=0, alpha=0.7, rasterized=False)
ax.scatter(lfc[down], y[down], s=5, color=DOWN, linewidths=0, label=f"Lower ({down.sum()})")
ax.scatter(lfc[up], y[up], s=5, color=UP, linewidths=0, label=f"Higher ({up.sum()})")
for v in (-FC_THRESHOLD, FC_THRESHOLD):
    ax.axvline(v, color="#999999", linewidth=0.5, linestyle=(0, (3, 2)), zorder=0)
ax.axhline(-np.log10(P_THRESHOLD), color="#999999", linewidth=0.5, linestyle=(0, (3, 2)), zorder=0)

# Labels form a column just outside the points on each side, in the order of
# their points from top to bottom, each at least GAP below the one above.
hits = np.flatnonzero(up | down)
chosen = hits[np.argsort(p[hits])][:LABEL_TOP]
gap = 0.06 * y.max()
labels = {1: [], -1: []}
for side in (1, -1):
    column_x = (lfc.max() if side > 0 else lfc.min()) + side * 0.35
    above = np.inf
    for i in sorted((i for i in chosen if np.sign(lfc[i]) == side), key=lambda i: -y[i]):
        above = min(y[i], above - gap)
        labels[side].append(ax.annotate(
            names[i], (lfc[i], y[i]), xytext=(column_x, above), ha="left" if side > 0 else "right",
            va="center", fontsize=5.5, color="#333333",
            arrowprops=dict(arrowstyle="-", color="#999999", linewidth=0.4, shrinkA=1, shrinkB=1.5)))

limit = np.ceil(np.abs(lfc).max()) + 0.5
ax.set_xlim(-limit, limit)
ax.set_ylim(0, y.max() * 1.08)
for _ in range(3):  # widen the x-axis until every label fits inside it
    fig.canvas.draw()
    to_data = ax.transData.inverted()
    edges = [to_data.transform(t.get_window_extent())[:, 0] for t in labels[1] + labels[-1]]
    ax.set_xlim(min([-limit] + [e[0] - 0.1 for e in edges]), max([limit] + [e[1] + 0.1 for e in edges]))
ax.set_xlabel(r"$\log_2$ fold change")
ax.set_ylabel(r"$-\log_{10}$ adjusted $P$")
ax.legend(loc="upper left", handletextpad=0.2, borderaxespad=0.1, markerscale=1.6)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
