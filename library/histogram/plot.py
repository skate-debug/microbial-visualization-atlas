# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Histogram: a Research Visualization Atlas template.

Shows how one measurement is distributed across its range, with the bin width
stated on the figure.

Data (data.csv): one row per observation.
  diameter_nm  number  the measurement (set VALUE_COLUMN for another column)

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

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "histogram"
WIDTH_MM, HEIGHT_MM = 89, 58
VALUE_COLUMN = "diameter_nm"
VALUE_LABEL, UNIT = "Particle diameter", "nm"
BIN_WIDTH = None   # in data units; None uses the Freedman-Diaconis rule, rounded to 1, 2 or 5 x 10^k
COLOR = "#0072B2"  # Okabe–Ito blue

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
    x = np.array([float(r[VALUE_COLUMN]) for r in csv.DictReader(f)])

width = BIN_WIDTH
if width is None:
    raw = 2 * np.subtract(*np.percentile(x, [75, 25])) * len(x) ** (-1 / 3)
    power = 10 ** np.floor(np.log10(raw))
    width = min([1, 2, 5, 10], key=lambda b: abs(b - raw / power)) * power
start = np.floor(x.min() / width) * width
edges = np.arange(start, x.max() + width, width)
counts, _ = np.histogram(x, edges)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.bar(edges[:-1], counts, width=width, align="edge", color=COLOR, edgecolor="white", linewidth=0.3)
ax.set_xlim(edges[0], edges[-1])
ax.set_ylim(0, counts.max() * 1.08)
ax.set_xlabel(f"{VALUE_LABEL} ({UNIT})")
ax.set_ylabel("Count")
ax.text(0.98, 0.96, f"n = {len(x)}\nbin width {width:g} {UNIT}", transform=ax.transAxes,
        ha="right", va="top", fontsize=6, color="#444444", linespacing=1.4)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
