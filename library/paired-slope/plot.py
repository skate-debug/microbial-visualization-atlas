# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Paired slope plot: a Research Visualization Atlas template.

Shows how each subject changes between two conditions: one line per subject,
coloured by the direction of change. The thick line joins the two means.
The title gives the mean paired change and its 95% confidence interval.

Data (data.csv): one row per subject and condition.
  subject    category  identifier shared by the two measurements
  condition  category  one of the two conditions in CONDITIONS
  value      number    the measurement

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
from scipy import stats

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "paired-slope"
WIDTH_MM, HEIGHT_MM = 89, 72
CONDITIONS = ("Before", "After")
VALUE_LABEL = r"Soil respiration (µmol CO$_2$ m$^{-2}$ s$^{-1}$)"
UP, DOWN = "#0072B2", "#D55E00"   # Okabe–Ito blue and vermillion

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
pairs = {}
for r in rows:
    subject, condition = r["subject"].strip(), r["condition"].strip()
    if not subject or condition not in CONDITIONS:
        raise SystemExit("Every row needs a subject and one of the two configured conditions.")
    pair = pairs.setdefault(subject, {})
    if condition in pair:
        raise SystemExit(f"Duplicate measurement for {subject} in {condition}.")
    if not r["value"] or not np.isfinite(float(r["value"])):
        raise SystemExit("Each paired measurement must be finite.")
    pair[condition] = float(r["value"])
broken = [s for s, v in pairs.items() if set(v) != set(CONDITIONS)]
if broken:
    raise SystemExit(f"Subjects without both conditions: {', '.join(broken)}")
first = np.array([v[CONDITIONS[0]] for v in pairs.values()])
second = np.array([v[CONDITIONS[1]] for v in pairs.values()])
diff = second - first
n = len(diff)
if n < 2 or np.ptp(diff) == 0:
    raise SystemExit("The paired interval needs at least two pairs with varying differences.")
half = stats.t.ppf(0.975, n - 1) * diff.std(ddof=1) / np.sqrt(n)
minus = lambda v: f"{v:+.2f}".replace("-", "\u2212")

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for a, b in zip(first, second):
    color = UP if b > a else DOWN if b < a else "#777777"
    ax.plot([0, 1], [a, b], color=color, linewidth=0.7, alpha=0.75)
    ax.scatter([0, 1], [a, b], s=8, color=color, linewidths=0, zorder=3)
ax.plot([0, 1], [first.mean(), second.mean()], color="#222222", linewidth=2.2, zorder=4, solid_capstyle="round")
ax.plot([], [], color=UP, linewidth=1, label=f"Increase ({(diff > 0).sum()})")
ax.plot([], [], color=DOWN, linewidth=1, label=f"Decrease ({(diff < 0).sum()})")
if np.any(diff == 0):
    ax.plot([], [], color="#777777", linewidth=1, label=f"Unchanged ({(diff == 0).sum()})")
ax.plot([], [], color="#222222", linewidth=2.2, label="Means")
ax.set_xticks([0, 1], CONDITIONS)
ax.set_xlim(-0.35, 1.35)
ax.tick_params(axis="x", length=0)
ax.set_ylabel(VALUE_LABEL)
ax.legend(loc="upper left", handlelength=1.4)
ax.set_title(f"Mean change {minus(diff.mean())} (95% CI {minus(diff.mean() - half)} to {minus(diff.mean() + half)}), "
             f"n = {n} pairs", fontsize=6.5, color="#333333", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
