# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Clustered heatmap: a Research Visualization Atlas template.

Shows a features-by-samples table as colour, with rows ordered by
hierarchical clustering (dendrogram on the left) and a strip above that marks
each sample's group. Columns stay grouped by sample group.

Data:
  data.csv     one row per feature: feature, then one column per sample
  samples.csv  one row per sample: sample, habitat (group)

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy, scipy and matplotlib. The example counts are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.patches import Patch
from scipy.cluster import hierarchy

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA, SAMPLES = HERE / "data.csv", HERE / "samples.csv"
OUTPUT = HERE / "output" / "heatmap"
WIDTH_MM, HEIGHT_MM = 89, 90
TRANSFORM = "log10(x + 1)"   # or "none"; state it in the caption
SCALE_ROWS = False           # True shows each row as z-scores on a diverging scale
LINKAGE = "average"          # clustering of rows on Euclidean distance of the transformed values
GROUP_COLORS = {"Soil": "#E69F00", "Sediment": "#009E73", "Water": "#0072B2"}  # one colour per habitat, in every figure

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
with SAMPLES.open(newline="", encoding="utf-8") as f:
    group_of = {r["sample"]: r["habitat"] for r in csv.DictReader(f)}
samples = [c for c in rows[0] if c != "feature"]
missing = [s for s in samples if s not in group_of]
if missing:
    raise SystemExit(f"No group for samples: {', '.join(missing)}")
features = [r["feature"] for r in rows]
X = np.array([[float(r[s]) for s in samples] for r in rows])
if TRANSFORM == "log10(x + 1)":
    X = np.log10(X + 1)
label = f"{TRANSFORM.replace('x', 'count')}" if TRANSFORM != "none" else "Value"
if SCALE_ROWS:
    X = (X - X.mean(axis=1, keepdims=True)) / X.std(axis=1, ddof=1, keepdims=True)
    label = "Row z-score"
tree = hierarchy.linkage(X, method=LINKAGE, metric="euclidean")
order = hierarchy.leaves_list(tree)

# Plot ---------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained",
                         gridspec_kw={"width_ratios": [1, 5], "height_ratios": [0.35, 8]})
axes[0, 0].axis("off")
dendro_ax, strip_ax, heat_ax = axes[1, 0], axes[0, 1], axes[1, 1]
hierarchy.dendrogram(tree, ax=dendro_ax, orientation="left", no_labels=True, link_color_func=lambda _: "#444444")
for line in dendro_ax.collections:
    line.set_linewidth(0.5)
dendro_ax.invert_yaxis()
dendro_ax.axis("off")

cmap = "RdBu_r" if SCALE_ROWS else "viridis"
limit = np.abs(X).max() if SCALE_ROWS else None
mesh = heat_ax.pcolormesh(X[order], cmap=cmap, vmin=-limit if SCALE_ROWS else None, vmax=limit,
                          edgecolors="white", linewidth=0.3)
heat_ax.set_ylim(len(features), 0)
heat_ax.set_yticks(np.arange(len(features)) + 0.5, [features[i] for i in order], fontsize=5.5)
heat_ax.yaxis.tick_right()
heat_ax.set_xticks(np.arange(len(samples)) + 0.5, samples, rotation=90, fontsize=5.5)
heat_ax.tick_params(length=0)
for side in heat_ax.spines.values():
    side.set_visible(False)

for j, s in enumerate(samples):
    strip_ax.add_patch(plt.Rectangle((j, 0), 0.94, 1, color=GROUP_COLORS.get(group_of[s], "#BBBBBB"), linewidth=0))
strip_ax.set_xlim(0, len(samples))
strip_ax.set_ylim(0, 1)
strip_ax.axis("off")

bar = fig.colorbar(mesh, ax=heat_ax, location="bottom", shrink=0.6, aspect=25, pad=0.02)
bar.set_label(label)
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)
groups = [g for g in GROUP_COLORS if g in group_of.values()]
fig.legend([Patch(color=GROUP_COLORS[g]) for g in groups], groups, loc="outside upper center", ncol=len(groups),
           handlelength=0.9, handleheight=0.9)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
