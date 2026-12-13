# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Parallel coordinates: a Research Visualization Atlas template.

Shows many variables per sample at once: one vertical axis per variable, each
scaled from its minimum to its maximum, and one line per sample across them,
coloured by group. Thick lines are group medians. Each axis prints its range,
because the scaling is otherwise invisible. Only neighbouring axes can be
compared directly, so choose their order on purpose.

Data (data.csv): one row per sample.
  sample      category  sample identifier
  treatment   category  group, shown by colour
  ...         number    one column per variable, named in VARIABLES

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
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "parallel-coordinates"
WIDTH_MM, HEIGHT_MM = 120, 66
GROUP = "treatment"
GROUP_ORDER = None   # None keeps the order of first appearance
VARIABLES = {        # column: axis label, in drawing order (neighbours are the comparisons readers see)
    "carbon_pct": "Carbon\n(%)", "manganese_pct": "Manganese\n(%)", "chromium_pct": "Chromium\n(%)",
    "hardness_hv": "Hardness\n(HV)", "yield_mpa": "Yield strength\n(MPa)", "elongation_pct": "Elongation\n(%)",
}
SHOW_MEDIANS = True
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"]  # Okabe–Ito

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
columns = list(VARIABLES)
values = np.array([[float(r[c]) for c in columns] for r in rows])
group = np.array([r[GROUP] for r in rows])
groups = GROUP_ORDER or list(dict.fromkeys(group))
if len(groups) > len(COLORS):
    raise SystemExit(f"{len(groups)} groups but {len(COLORS)} colours: merge groups or use small multiples.")
low, high = values.min(axis=0), values.max(axis=0)
if (high == low).any():
    raise SystemExit("A variable is constant: drop it, since its axis would carry no information.")
scaled = (values - low) / (high - low)   # each axis runs from its minimum (0) to its maximum (1)
xs = np.arange(len(columns))

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.vlines(xs, 0, 1, color="#888888", linewidth=0.6, zorder=0)
handles = []
for i, g in enumerate(groups):
    lines = scaled[group == g]
    ax.add_collection(LineCollection([np.column_stack([xs, line]) for line in lines], colors=COLORS[i],
                                     linewidths=0.5, alpha=0.35))
    if SHOW_MEDIANS:
        ax.plot(xs, np.median(lines, axis=0), color=COLORS[i], linewidth=1.8, solid_capstyle="round", zorder=3)
    handles.append(Line2D([], [], color=COLORS[i], linewidth=1.8 if SHOW_MEDIANS else 0.8, label=f"{g} (n = {len(lines)})"))
for x, lo, hi in zip(xs, low, high):
    ax.text(x, 1.025, f"{hi:g}", ha="center", va="bottom", fontsize=6)
    ax.text(x, -0.025, f"{lo:g}", ha="center", va="top", fontsize=6)
ax.set_xticks(xs, list(VARIABLES.values()))
ax.tick_params(axis="x", length=0, pad=11)
ax.set_yticks([])
for side in ("left", "bottom"):
    ax.spines[side].set_visible(False)
ax.set_xlim(-0.3, len(columns) - 0.7)
ax.set_ylim(0, 1)
fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), handlelength=1.4)
fig.suptitle("Each axis runs from its minimum (bottom) to its maximum (top); thin lines are samples"
             + (", thick lines group medians" if SHOW_MEDIANS else ""), fontsize=6, color="#444444", x=0.02, ha="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
