# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""UpSet plot: a Research Visualization Atlas template.

Shows how items are shared among three or more sets. Each column is one exact
(exclusive) combination of sets: an item counts once, in the combination it
belongs to. Bars give the size of each combination and of each set.

Data (data.csv): one row per item and set it belongs to.
  item  category  item identifier
  set   category  a set the item belongs to

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example memberships are synthetic.
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "upset"
WIDTH_MM, HEIGHT_MM = 89, 70
SHOW_TOP = 12          # the largest combinations to show; the figure states how many were left out
ITEM_NAME = "ASVs"
INK, FAINT = "#333333", "#DDDDDD"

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
membership = defaultdict(set)
for r in rows:
    membership[r["item"]].add(r["set"])
set_size = Counter(r["set"] for r in {(r["item"], r["set"]): r for r in rows}.values())
sets = sorted(set_size, key=lambda s: (-set_size[s], s))          # largest set on top
combos = Counter(frozenset(m) for m in membership.values())
ranked = sorted(combos.items(), key=lambda kv: (-kv[1], sorted(sets.index(s) for s in kv[0])))
shown = ranked[:SHOW_TOP]
left_out = len(ranked) - len(shown)

# Plot ---------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained",
                         gridspec_kw={"width_ratios": [1.2, 4], "height_ratios": [2.2, 1]})
corner, bars, sizes, matrix = axes[0, 0], axes[0, 1], axes[1, 0], axes[1, 1]
corner.axis("off")
x = np.arange(len(shown))
counts = [c for _, c in shown]
bars.bar(x, counts, width=0.6, color=INK)
for xi, c in zip(x, counts):
    bars.text(xi, c, str(c), ha="center", va="bottom", fontsize=5.5)
bars.set_xlim(-0.6, len(shown) - 0.4)
bars.set_xticks([])
bars.set_ylabel(f"{ITEM_NAME} in exactly\nthis combination")
bars.spines["bottom"].set_visible(False)

y = np.arange(len(sets))[::-1]
for xi, (combo, _) in zip(x, shown):
    member = [yi for yi, s in zip(y, sets) if s in combo]
    matrix.scatter(np.full(len(sets), xi), y, s=14, color=[INK if s in combo else FAINT for s in sets], zorder=2)
    if len(member) > 1:
        matrix.plot([xi, xi], [min(member), max(member)], color=INK, linewidth=1, zorder=1)
matrix.set_xlim(bars.get_xlim())
matrix.set_ylim(-0.6, len(sets) - 0.4)
matrix.axis("off")

sizes.barh(y, [set_size[s] for s in sets], height=0.55, color="#888888")
sizes.set_ylim(matrix.get_ylim())
sizes.invert_xaxis()
sizes.yaxis.tick_right()
sizes.set_yticks(y, sets)
sizes.tick_params(axis="y", length=0, pad=2)
sizes.spines["left"].set_visible(False)
sizes.spines["right"].set_visible(False)
sizes.set_xlabel("Set size")
if left_out:
    corner.text(0, 0.1, f"{left_out} smaller\ncombinations\nnot shown", fontsize=5.5, color="#555555", va="bottom")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
