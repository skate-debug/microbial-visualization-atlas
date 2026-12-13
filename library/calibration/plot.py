# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Calibration plot: a Research Visualization Atlas template.

Shows whether predicted probabilities can be taken at face value. Cases are
binned by predicted probability; each point is a bin's mean prediction
against the share of cases in it that had the event, with a 95% Wilson
interval. Points on the diagonal are well calibrated. The panel below shows
how many predictions fall in each bin, and the legend gives each model's
Brier score.

Data (data.csv): one row per held-out case.
  case      category  case identifier
  label     number    observed outcome, 1 (event) or 0
  model_a   number    predicted probability from the first model
  model_b   number    predicted probability from the second model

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
OUTPUT = HERE / "output" / "calibration"
WIDTH_MM, HEIGHT_MM = 89, 88
MODELS = {"model_a": "Model A", "model_b": "Model B"}   # probability column: display name
BINS = 10                                              # equal-width bins of predicted probability
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9"]  # Okabe–Ito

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
label = np.array([int(r["label"]) for r in rows])
if set(label) != {0, 1}:
    raise SystemExit("label must contain both outcomes, coded 1 and 0.")
edges = np.linspace(0, 1, BINS + 1)


def wilson(k, n, z=1.959964):
    """95% Wilson score interval for k events in n cases."""
    p = k / n
    centre = (p + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return centre - half, centre + half


# Plot ---------------------------------------------------------------------
fig, (top, bottom) = plt.subplots(2, 1, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharex=True,
                                  height_ratios=[3.2, 1], layout="constrained")
top.plot([0, 1], [0, 1], color="#AAAAAA", linewidth=0.6, linestyle=(0, (3, 2)), label="Perfect calibration")
for i, (column, name) in enumerate(MODELS.items()):
    score = np.array([float(r[column]) for r in rows])
    if ((score < 0) | (score > 1)).any():
        raise SystemExit(f"{column} must hold probabilities between 0 and 1.")
    which = np.digitize(score, edges[1:-1])   # bin 0 .. BINS-1; a prediction of 1 joins the last bin
    n = np.bincount(which, minlength=BINS)
    k = np.bincount(which, weights=label, minlength=BINS)
    mean = np.bincount(which, weights=score, minlength=BINS)
    used = n > 0
    x, observed = mean[used] / n[used], k[used] / n[used]
    low, high = wilson(k[used], n[used])
    brier = np.mean((score - label) ** 2)
    top.errorbar(x, observed, yerr=[observed - low, high - observed], fmt="-o", color=COLORS[i], linewidth=0.9,
                 markersize=3, elinewidth=0.6, capsize=0, label=f"{name}, Brier {brier:.3f}")
    bottom.hist(score, bins=edges, histtype="step", color=COLORS[i], linewidth=0.9)
top.set_xlim(0, 1)
top.set_ylim(0, 1.02)
top.set_ylabel("Observed event frequency")
top.legend(loc="upper left", handlelength=1.6)
bottom.set_xlabel("Predicted probability")
bottom.set_ylabel("Cases")
fig.suptitle(f"{BINS} equal-width bins with 95% Wilson intervals; n = {len(label):,}, {label.sum():,} events",
             fontsize=6, color="#444444", x=0.02, ha="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
