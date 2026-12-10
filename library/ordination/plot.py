# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Ordination plot (PCA or PCoA): a Research Visualization Atlas template.

Shows samples on the first two axes of a principal component analysis (PCA)
or a principal coordinates analysis (PCoA) on Bray-Curtis dissimilarity, with
equal axis scaling and the variance each axis explains. Group is shown by
both colour and shape. Axis signs are arbitrary; each axis is flipped so that
the first sample has a positive score, matching the R template.

Data (data.csv): one row per sample.
  sample      category  sample identifier
  group       category  group used for colour and shape
  F01 ... F25 number    one column per feature (counts for PCoA)

Replace data.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example counts are synthetic.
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
OUTPUT = HERE / "output" / "ordination"
WIDTH_MM, HEIGHT_MM = 89, 80
METHOD = "pca"   # "pca": log(x + 1), then standardised variables; "pcoa": Bray-Curtis on relative abundances
GROUP_STYLE = {"Soil": ("#E69F00", "o"), "Sediment": ("#009E73", "s"), "Water": ("#0072B2", "^")}  # colour and shape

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

# Data and ordination ------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
features = [c for c in rows[0] if c not in ("sample", "group")]
X = np.array([[float(r[c]) for c in features] for r in rows])
groups = [r["group"] for r in rows]
unknown = set(groups) - set(GROUP_STYLE)
if unknown:
    raise SystemExit(f"Add a colour and shape for: {', '.join(sorted(unknown))}")

if METHOD == "pca":
    Z = np.log1p(X)
    Z = Z[:, Z.std(axis=0, ddof=1) > 0]
    Z = (Z - Z.mean(axis=0)) / Z.std(axis=0, ddof=1)
    u, s, _ = np.linalg.svd(Z, full_matrices=False)
    scores = u[:, :2] * s[:2]
    explained = s**2 / np.sum(s**2)
    names = ("PC1", "PC2")
elif METHOD == "pcoa":
    P = X / X.sum(axis=1, keepdims=True)
    D = np.abs(P[:, None, :] - P[None, :, :]).sum(axis=2) / (P[:, None, :] + P[None, :, :]).sum(axis=2)
    n = len(D)
    J = np.eye(n) - np.ones((n, n)) / n
    values, vectors = np.linalg.eigh(-0.5 * J @ (D**2) @ J)
    keep = np.argsort(values)[::-1]
    values, vectors = values[keep], vectors[:, keep]
    scores = vectors[:, :2] * np.sqrt(values[:2])
    explained = values / values[values > 0].sum()   # share of the positive eigenvalues
    names = ("PCoA 1", "PCoA 2")
else:
    raise SystemExit('METHOD must be "pca" or "pcoa".')
scores *= np.where(scores[0] < 0, -1, 1)   # sign convention shared with the R template

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.axhline(0, color="#DDDDDD", linewidth=0.5, zorder=0)
ax.axvline(0, color="#DDDDDD", linewidth=0.5, zorder=0)
for g, (color, marker) in GROUP_STYLE.items():
    pick = [i for i, x in enumerate(groups) if x == g]
    if pick:
        ax.scatter(scores[pick, 0], scores[pick, 1], s=14, color=color, marker=marker, edgecolor="white",
                   linewidth=0.4, label=f"{g} (n = {len(pick)})", zorder=3)
ax.set_aspect("equal", adjustable="datalim")   # equal scaling keeps distances honest
ax.set_xlabel(f"{names[0]} ({100 * explained[0]:.1f}%)")
ax.set_ylabel(f"{names[1]} ({100 * explained[1]:.1f}%)")
ax.legend(loc="best", handletextpad=0.2)
ax.set_title("PCA of log(x + 1), standardised" if METHOD == "pca" else "PCoA, Bray–Curtis on relative abundance",
             fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
