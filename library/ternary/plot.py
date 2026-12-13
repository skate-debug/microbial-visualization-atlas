# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Ternary plot: a Research Visualization Atlas template.

Shows how samples divide among three parts that make up a whole: each sample
is a point inside a triangle whose corners are the three parts. Gridlines run
every 20%; each axis is labelled along its own edge, in the direction its
share increases.

Data (data.csv): one row per sample.
  sample            category  sample identifier
  group             category  group for colour and shape
  sand, silt, clay  number    the three parts, in percent, summing to 100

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
OUTPUT = HERE / "output" / "ternary"
WIDTH_MM, HEIGHT_MM = 89, 80
PARTS = ("sand", "silt", "clay")        # corners: bottom left, bottom right, top
PART_NAMES = ("Sand", "Silt", "Clay")
NORMALISE = False    # True rescales rows to 100%; False stops if a row does not sum to 100
STYLE = {"Floodplain": ("#0072B2", "o"), "Upland": ("#E69F00", "s"), "Wetland": ("#009E73", "^")}  # colour and shape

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

H = np.sqrt(3) / 2


def xy(a, b, c):
    """Position of composition (a, b, c) in percent: a at bottom left, b at bottom right, c at the top."""
    total = a + b + c
    return (b + c / 2) / total, H * c / total


# Data ---------------------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
parts = np.array([[float(r[p]) for p in PARTS] for r in rows])
off = np.abs(parts.sum(axis=1) - 100) > 0.5
if off.any() and not NORMALISE:
    raise SystemExit(f"{off.sum()} rows do not sum to 100. Fix the data or set NORMALISE = True.")
unknown = {r["group"] for r in rows} - set(STYLE)
if unknown:
    raise SystemExit(f"Add a colour and shape for: {', '.join(sorted(unknown))}")

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for v in (20, 40, 60, 80):
    w = 100 - v
    for start, end in (((w, 0, v), (0, w, v)), ((v, w, 0), (v, 0, w)), ((w, v, 0), (0, v, w))):  # clay, sand, silt
        (x0, y0), (x1, y1) = xy(*start), xy(*end)
        ax.plot([x0, x1], [y0, y1], color="#DDDDDD", linewidth=0.5, zorder=0)
    x, y = xy(w, 0, v)
    ax.text(x - 0.02, y, f"{v}", ha="right", va="center", fontsize=5.5, color="#555555")            # clay, left edge
    x, y = xy(v, w, 0)
    ax.text(x, y - 0.03, f"{v}", ha="center", va="top", fontsize=5.5, color="#555555")               # sand, bottom edge
    x, y = xy(0, v, w)
    ax.text(x + 0.02, y, f"{v}", ha="left", va="center", fontsize=5.5, color="#555555")              # silt, right edge
ax.plot([0, 1, 0.5, 0], [0, 0, H, 0], color="#333333", linewidth=0.7)
ax.text(0.17, H / 2 + 0.06, f"{PART_NAMES[2]} (%) \u2192", rotation=60, ha="center", va="center", fontsize=6.5)
ax.text(0.83, H / 2 + 0.06, f"{PART_NAMES[1]} (%) \u2192", rotation=-60, ha="center", va="center", fontsize=6.5)
ax.text(0.5, -0.12, f"\u2190 {PART_NAMES[0]} (%)", ha="center", va="center", fontsize=6.5)
for group, (color, marker) in STYLE.items():
    pick = [i for i, r in enumerate(rows) if r["group"] == group]
    if pick:
        x, y = xy(*parts[pick].T)
        ax.scatter(x, y, s=14, color=color, marker=marker, edgecolor="white", linewidth=0.4, zorder=3,
                   label=f"{group} (n = {len(pick)})")
ax.set_aspect("equal")
ax.set_xlim(-0.12, 1.12)
ax.set_ylim(-0.17, H + 0.04)
ax.axis("off")
ax.legend(loc="upper right", bbox_to_anchor=(1.1, 1.02), handletextpad=0.2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
