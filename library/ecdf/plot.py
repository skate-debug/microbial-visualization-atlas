# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Empirical cumulative distribution (ECDF): a Research Visualization Atlas template.

Shows, for each group, the fraction of observations at or below every value,
so whole distributions and their quantiles can be compared without bins.

Data (data.csv): one row per observation.
  group  category  the group the observation belongs to
  value  number    the measurement, in its units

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
from matplotlib.ticker import FuncFormatter, NullFormatter

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "ecdf"
WIDTH_MM, HEIGHT_MM = 89, 60
VALUE_LABEL = "Read length (kb)"
LOG_X = True        # log scale for skewed, positive values; all values must be > 0
GROUP_ORDER = None  # None keeps file order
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
groups = GROUP_ORDER or list(dict.fromkeys(r["group"] for r in rows))
values = {g: np.sort([float(r["value"]) for r in rows if r["group"] == g]) for g in groups}
if LOG_X and min(v.min() for v in values.values()) <= 0:
    raise SystemExit("A log axis needs positive values: set LOG_X = False or handle zeros explicitly.")

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
ax.axhline(0.5, color="#dddddd", linewidth=0.6, zorder=0)
for i, group in enumerate(groups):
    x = values[group]
    fraction = np.arange(1, len(x) + 1) / len(x)
    ax.step(np.r_[x[0], x], np.r_[0, fraction], where="post", color=COLORS[i], linewidth=1,
            label=f"{group} (n = {len(x)})")
if LOG_X:
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.xaxis.set_minor_formatter(NullFormatter())
ax.set_ylim(0, 1.02)
ax.set_xlabel(VALUE_LABEL + (", log scale" if LOG_X else ""))
ax.set_ylabel("Cumulative fraction")
ax.legend(loc="lower right", handlelength=1.4)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
