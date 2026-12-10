# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Phylogenetic tree with tip data: a Research Visualization Atlas template.

Shows an inferred tree as a rectangular phylogram with a scale bar, and two
traits aligned to its tips: a categorical strip and a numeric bar.

Data:
  tree.nwk    Newick tree with branch lengths
  traits.csv  one row per tip
    tip             category  tip label, matching the tree
    habitat         category  a categorical trait
    genome_size_mb  number    a numeric trait

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy, matplotlib and biopython. The example tree and traits are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from Bio import Phylo
from matplotlib.patches import Patch, Rectangle

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
TREE = HERE / "tree.nwk"
TRAITS = HERE / "traits.csv"
OUTPUT = HERE / "output" / "phylogeny"
WIDTH_MM, HEIGHT_MM = 89, 80
CATEGORY, NUMBER = "habitat", "genome_size_mb"
NUMBER_LABEL = "Genome size (Mb)"
BRANCH_UNIT = "substitutions per site"
CATEGORY_COLORS = {"Soil": "#E69F00", "Sediment": "#009E73", "Water": "#0072B2"}  # one colour per habitat, in every figure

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
tree = Phylo.read(TREE, "newick")
with TRAITS.open(newline="", encoding="utf-8") as f:
    traits = {r["tip"]: r for r in csv.DictReader(f)}
tips = tree.get_terminals()
missing = [t.name for t in tips if t.name not in traits]
if missing:
    raise SystemExit(f"No traits for tips: {', '.join(missing)}")
unknown = {traits[t.name][CATEGORY] for t in tips} - set(CATEGORY_COLORS)
if unknown:
    raise SystemExit(f"Add colours for: {', '.join(sorted(unknown))}")

has_lengths = all(c.branch_length is not None for c in tree.find_clades() if c is not tree.root)
depth = tree.depths(unit_branch_lengths=not has_lengths)
y = {tip: i for i, tip in enumerate(tips)}  # first tip at the top


def place(clade):
    """Internal nodes sit midway between their outermost children."""
    if not clade.is_terminal():
        ys = [place(child) for child in clade.clades]
        y[clade] = (min(ys) + max(ys)) / 2
    return y[clade]


place(tree.root)
longest = max(depth.values())
power = 10 ** np.floor(np.log10(longest / 4))
scale = min([1, 2, 5, 10], key=lambda b: abs(b * power - longest / 4)) * power
n = len(tips)

# Plot ---------------------------------------------------------------------
fig, (ax, ax_cat, ax_num) = plt.subplots(1, 3, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharey=True,
                                         gridspec_kw={"width_ratios": [6, 0.45, 2.2], "wspace": 0.04},
                                         layout="constrained")
for clade in tree.find_clades():
    if clade.is_terminal():
        continue
    child_y = [y[c] for c in clade.clades]
    ax.plot([depth[clade]] * 2, [min(child_y), max(child_y)], color="black", linewidth=0.6, solid_capstyle="projecting")
    for child in clade.clades:
        ax.plot([depth[clade], depth[child]], [y[child]] * 2, color="black", linewidth=0.6, solid_capstyle="projecting")
ax.plot([-0.03 * longest, 0], [y[tree.root]] * 2, color="black", linewidth=0.6)
for tip in tips:
    ax.text(depth[tip] + 0.02 * longest, y[tip], tip.name, va="center", fontsize=5.5)
ax.plot([0, scale], [n + 0.2] * 2, color="black", linewidth=0.8)
ax.text(0, n + 0.55, f"{scale:g} {BRANCH_UNIT}", ha="left", va="top", fontsize=5.5)
ax.set_xlim(-0.04 * longest, longest * 1.28)
ax.set_ylim(n + 1.6, -0.8)
ax.axis("off")

for tip in tips:
    ax_cat.add_patch(Rectangle((0, y[tip] - 0.4), 1, 0.8, color=CATEGORY_COLORS[traits[tip.name][CATEGORY]], linewidth=0))
ax_cat.set_xlim(0, 1)
ax_cat.axis("off")

ax_num.barh([y[t] for t in tips], [float(traits[t.name][NUMBER]) for t in tips], height=0.6, color="#888888")
ax_num.set_xlabel(NUMBER_LABEL)
ax_num.spines["left"].set_visible(False)
ax_num.tick_params(axis="y", left=False)
ax_num.spines["bottom"].set_bounds(0, ax_num.get_xlim()[1])

present = [c for c in CATEGORY_COLORS if c in {traits[t.name][CATEGORY] for t in tips}]
fig.legend([Patch(color=CATEGORY_COLORS[c]) for c in present], present, loc="outside lower center", ncol=len(present),
           handlelength=0.9, handleheight=0.9, columnspacing=1.2, title=CATEGORY.capitalize(), title_fontsize=6.5)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
