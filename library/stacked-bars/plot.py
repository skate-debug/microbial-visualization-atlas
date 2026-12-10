# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Stacked proportion bars: a Research Visualization Atlas template.

Shows the composition of each sample as a bar divided into parts that sum to
100%. Samples are grouped, parts keep one fixed order, and parts beyond the
largest MAX_PARTS fold into Other.

Data (data.csv): one row per sample and part.
  sample              category  sample identifier
  habitat             category  group used to order and label samples
  taxon               category  the part
  relative_abundance  number    share of the sample; each sample sums to 1

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "stacked-bars"
WIDTH_MM, HEIGHT_MM = 89, 64
SAMPLE, GROUP, PART, VALUE = "sample", "habitat", "taxon", "relative_abundance"
Y_LABEL = "Relative abundance (% of reads)"
GROUP_ORDER = None   # None keeps file order
MAX_PARTS = 6        # more than six colours cannot be told apart; the rest fold into Other
OTHER = "Other"
NORMALISE = False    # True rescales each sample to 100%; False stops if a sample does not sum to 1
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"]  # Okabe–Ito
OTHER_COLOR = "#BBBBBB"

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
share = defaultdict(dict)
group_of = {}
for r in rows:
    share[r[SAMPLE]][r[PART]] = share[r[SAMPLE]].get(r[PART], 0) + float(r[VALUE])
    group_of[r[SAMPLE]] = r[GROUP]
for sample, parts in share.items():
    total = sum(parts.values())
    if NORMALISE:
        share[sample] = {k: v / total for k, v in parts.items()}
    elif abs(total - 1) > 0.01:
        raise SystemExit(f"{sample} sums to {total:.3f}, not 1. Fix the data or set NORMALISE = True.")

mean_share = defaultdict(float)
for parts in share.values():
    for part, v in parts.items():
        if part != OTHER:
            mean_share[part] += v / len(share)
kept = sorted(mean_share, key=mean_share.get, reverse=True)[:MAX_PARTS]
order = kept + [OTHER]
table = {s: {p: 0.0 for p in order} for s in share}
for s, parts in share.items():
    for part, v in parts.items():
        table[s][part if part in kept else OTHER] += v

groups = GROUP_ORDER or list(dict.fromkeys(group_of[r[SAMPLE]] for r in rows))
samples, x, gap = [], [], 0.0
for g in groups:  # within a group, order samples by the share of the largest part
    for s in sorted((s for s in share if group_of[s] == g), key=lambda s: -table[s][kept[0]]):
        x.append(len(samples) + gap)
        samples.append(s)
    gap += 0.8  # space between groups
x = np.array(x)

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
bottom = np.zeros(len(samples))
colors = dict(zip(kept, COLORS)) | {OTHER: OTHER_COLOR}
for part in order:
    heights = np.array([100 * table[s][part] for s in samples])
    ax.bar(x, heights, bottom=bottom, width=0.86, color=colors[part], edgecolor="white", linewidth=0.3, label=part)
    bottom += heights
ax.set_xticks(x, samples, rotation=90, fontsize=5.5)
ax.tick_params(axis="x", length=0, pad=2)
ax.set_ylim(0, 100)
ax.set_xlim(x[0] - 0.6, x[-1] + 0.6)
ax.set_ylabel(Y_LABEL)
ax.spines["bottom"].set_visible(False)
for g in groups:  # group labels under each block of samples
    xs = x[[i for i, s in enumerate(samples) if group_of[s] == g]]
    ax.annotate("", xy=(xs[0] - 0.4, -0.15), xytext=(xs[-1] + 0.4, -0.15), xycoords=("data", "axes fraction"),
                arrowprops=dict(arrowstyle="-", color="#444444", linewidth=0.6))
    ax.text(xs.mean(), -0.2, g, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=6.5)
handles, labels = ax.get_legend_handles_labels()
ax.legend(handles[::-1], labels[::-1], loc="center left", bbox_to_anchor=(1.01, 0.5), handlelength=1, handleheight=1)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
