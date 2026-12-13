# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Confusion matrix: a Research Visualization Atlas template.

Shows how a classifier's predictions fall against the true classes. Each cell
gives the number of cases and its share of the true class (the row); shading
follows that share, so rare classes are as readable as common ones. Recall is
printed at the end of each row, precision under each column, and overall
accuracy in the corner.

Data (data.csv): one row per held-out case.
  true       category  the true class
  predicted  category  the predicted class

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
OUTPUT = HERE / "output" / "confusion-matrix"
WIDTH_MM, HEIGHT_MM = 89, 85
CLASS_ORDER = ["Water", "Forest", "Grassland", "Cropland", "Urban"]   # None sorts the class names
COLORMAP = "Blues"   # one hue, light to dark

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
    pairs = [(r["true"], r["predicted"]) for r in csv.DictReader(f)]
seen = {c for pair in pairs for c in pair}
classes = CLASS_ORDER or sorted(seen)
if seen - set(classes):
    raise SystemExit(f"Classes missing from CLASS_ORDER: {', '.join(sorted(seen - set(classes)))}")
k = len(classes)
index = {c: i for i, c in enumerate(classes)}
counts = np.zeros((k, k), dtype=int)
for true, predicted in pairs:
    counts[index[true], index[predicted]] += 1
rows, cols = counts.sum(axis=1), counts.sum(axis=0)
share = counts / np.maximum(rows, 1)[:, None]
with np.errstate(invalid="ignore", divide="ignore"):
    recall = np.diag(counts) / rows        # undefined for a class with no true cases
    precision = np.diag(counts) / cols     # undefined for a class never predicted
accuracy = np.trace(counts) / counts.sum()


def rate(v):
    return "–" if np.isnan(v) else f"{v:.2f}"


# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.imshow(share, cmap=COLORMAP, vmin=0, vmax=1)
for i in range(k):
    for j in range(k):
        ink = "white" if share[i, j] > 0.6 else "black"
        if counts[i, j]:
            ax.text(j, i - 0.13, f"{counts[i, j]}", ha="center", va="center", fontsize=6.5, color=ink)
            ax.text(j, i + 0.22, f"{share[i, j]:.0%}", ha="center", va="center", fontsize=5.5, color=ink)
        else:
            ax.text(j, i, "0", ha="center", va="center", fontsize=6.5, color="#999999")
margin = k + 0.15   # the recall column and the precision row
for i in range(k):
    ax.text(margin, i, rate(recall[i]), ha="center", va="center", fontsize=6.5)
    ax.text(i, margin, rate(precision[i]), ha="center", va="center", fontsize=6.5)
ax.text(margin, margin, f"{accuracy:.2f}", ha="center", va="center", fontsize=6.5, fontweight="bold")
ax.set_xticks([*range(k), margin], [*classes, "Recall"], rotation=40, ha="left", rotation_mode="anchor")
ax.set_yticks([*range(k), margin], [*classes, "Precision"])
ax.xaxis.tick_top()
ax.xaxis.set_label_position("top")
ax.tick_params(length=0)
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_xlim(-0.5, margin + 0.5)
ax.set_ylim(margin + 0.5, -0.5)
ax.set_xlabel("Predicted class")
ax.set_ylabel("True class")
fig.suptitle(f"n = {counts.sum():,}; shading and percentages: share of the true class; bold: accuracy",
             fontsize=6, color="#444444", x=0.02, ha="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
