# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Dendrogram: a Research Visualization Atlas template.

Shows which samples are most alike across many variables: a tree from
hierarchical clustering, drawn with the leaves on the right, joins at their
distances, a mark for each sample's known group, and the cophenetic
correlation, which says how well the tree preserves the original distances.

Data (data.csv): one row per sample.
  sample      category  sample identifier
  group       category  known group, used to mark the leaves
  V01 ... V12 number    one column per variable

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
from matplotlib.patches import Patch
from scipy.cluster import hierarchy
from scipy.spatial.distance import pdist

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "dendrogram"
WIDTH_MM, HEIGHT_MM = 89, 85
SCALE = True             # standardise each variable first, so that no variable dominates by its units
METRIC = "euclidean"     # any scipy distance, such as "braycurtis" or "correlation"
LINKAGE = "average"      # average linkage (UPGMA); also "complete", "single" or "ward"
GROUP_COLORS = {"Soil": "#E69F00", "Sediment": "#009E73", "Water": "#0072B2"}   # one colour per habitat, in every figure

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

# Data and clustering --------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
variables = [c for c in rows[0] if c not in ("sample", "group")]
X = np.array([[float(r[v]) for v in variables] for r in rows])
if SCALE:
    X = (X - X.mean(axis=0)) / X.std(axis=0, ddof=1)
names = [r["sample"] for r in rows]
group_of = {r["sample"]: r["group"] for r in rows}
unknown = set(group_of.values()) - set(GROUP_COLORS)
if unknown:
    raise SystemExit(f"Add colours for: {', '.join(sorted(unknown))}")
distances = pdist(X, metric=METRIC)
tree = hierarchy.linkage(distances, method=LINKAGE)
cophenetic, _ = hierarchy.cophenet(tree, distances)
layout = hierarchy.dendrogram(tree, labels=names, no_plot=True)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for ys, xs in zip(layout["icoord"], layout["dcoord"]):
    ax.plot(xs, ys, color="#444444", linewidth=0.6, solid_capstyle="butt")
top = tree[:, 2].max()
for i, name in enumerate(layout["ivl"]):   # leaves sit at 5, 15, 25, ... in scipy's layout
    y = 5 + 10 * i
    ax.scatter(-0.035 * top, y, s=16, marker="s", color=GROUP_COLORS[group_of[name]], linewidths=0)
    ax.text(-0.075 * top, y, name, va="center", ha="left", fontsize=5.5)
ax.set_xlim(top * 1.04, -0.24 * top)        # root on the left, leaves on the right
ax.set_ylim(0, 10 * len(names))
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.spines["bottom"].set_bounds(top, 0)
ax.set_xticks([t for t in ax.get_xticks() if 0 <= t <= top])   # distances are never negative
ax.set_xlabel(f"{METRIC.capitalize()} distance" + (", standardised variables" if SCALE else ""))
ax.set_title(f"{LINKAGE.capitalize()} linkage; cophenetic correlation {cophenetic:.2f}", fontsize=6, color="#444444", loc="left")
present = [g for g in GROUP_COLORS if g in group_of.values()]
fig.legend([Patch(color=GROUP_COLORS[g]) for g in present], present, loc="outside lower center", ncol=len(present),
           handlelength=0.9, handleheight=0.9)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
