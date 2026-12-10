# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Correlation matrix (correlogram): a Research Visualization Atlas template.

Shows pairwise correlations among continuous variables as a lower triangle on
a diverging colour scale centred at zero, with each coefficient printed.

Data (data.csv): one row per sample; one column per variable.
  sample           category  sample identifier (ID_COLUMN, excluded)
  depth_m, ...     number    the variables to correlate

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "correlation-matrix"
WIDTH_MM, HEIGHT_MM = 89, 80
ID_COLUMN = "sample"
METHOD = "spearman"   # "spearman" (ranks) or "pearson"
LABELS = {"depth_m": "Depth", "temperature_c": "Temperature", "salinity_psu": "Salinity", "ph": "pH",
          "oxygen_mg_l": "Oxygen", "nitrate_umol_l": "Nitrate", "chlorophyll_ug_l": "Chlorophyll a"}
DIVERGING = LinearSegmentedColormap.from_list("blue-grey-red", ["#2166AC", "#F7F7F7", "#B2182B"])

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


def average_ranks(a):
    """Ranks starting at 1, with ties given their average rank."""
    order = np.argsort(a, kind="mergesort")
    position = np.empty(len(a), dtype=int)
    position[order] = np.arange(len(a))
    ordered = a[order]
    new = np.r_[True, ordered[1:] != ordered[:-1]]
    dense = new.cumsum()[position]
    starts = np.r_[np.flatnonzero(new), len(a)]
    return 0.5 * (starts[dense] + starts[dense - 1] + 1)


# Data ---------------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
columns = [c for c in rows[0] if c != ID_COLUMN]
X = np.array([[float(r[c]) for c in columns] for r in rows])
if METHOD == "spearman":
    X = np.column_stack([average_ranks(col) for col in X.T])
corr = np.corrcoef(X, rowvar=False)
names = [LABELS.get(c, c) for c in columns]
k = len(columns)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for i in range(1, k):
    for j in range(i):
        r = corr[i, j]
        ax.add_patch(plt.Rectangle((j, k - 1 - i), 0.94, 0.94, facecolor=DIVERGING((r + 1) / 2), linewidth=0))
        ax.text(j + 0.47, k - 1 - i + 0.47, f"{r:.2f}".replace("-", "−"), ha="center", va="center",
                fontsize=5.5, color="white" if abs(r) > 0.6 else "#222222")
ax.set_xlim(-0.06, k - 1)
ax.set_ylim(-0.06, k - 1)
ax.set_aspect("equal")
ax.set_xticks(np.arange(k - 1) + 0.47, names[:-1], rotation=45, ha="right", rotation_mode="anchor")
ax.set_yticks(np.arange(k - 1) + 0.47, names[1:][::-1])
ax.tick_params(length=0)
for side in ("left", "bottom"):
    ax.spines[side].set_visible(False)
bar = fig.colorbar(plt.cm.ScalarMappable(cmap=DIVERGING, norm=plt.Normalize(-1, 1)), ax=ax, shrink=0.6,
                   aspect=18, ticks=[-1, -0.5, 0, 0.5, 1])
bar.set_label(f"{METHOD.capitalize()} correlation (n = {len(rows)})")
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
