# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Stacked spectra: a Research Visualization Atlas template.

Shows a few spectra on one physical axis, offset vertically so their shapes
can be compared, with the peaks of interest marked. Offsets change where a
curve sits, not its shape; the figure says so.

Data:
  data.csv   one row per sample and position: sample, raman_shift_cm1, intensity
  peaks.csv  peaks to mark: position, label

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example spectra are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA, PEAKS = HERE / "data.csv", HERE / "peaks.csv"
OUTPUT = HERE / "output" / "spectrum"
WIDTH_MM, HEIGHT_MM = 89, 64
X_COLUMN = "raman_shift_cm1"
X_LABEL = r"Raman shift (cm$^{-1}$)"
Y_LABEL = "Intensity (a.u., offset)"
OFFSET = 0.75        # vertical offset between spectra, as a fraction of the largest intensity
INVERT_X = False     # True for conventions such as infrared wavenumber decreasing to the right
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
with PEAKS.open(newline="", encoding="utf-8") as f:
    peaks = [(float(r["position"]), r["label"]) for r in csv.DictReader(f)]
samples = list(dict.fromkeys(r["sample"] for r in rows))
spectra = {}
for s in samples:
    pts = sorted((float(r[X_COLUMN]), float(r["intensity"])) for r in rows if r["sample"] == s)
    spectra[s] = np.array(pts).T
step = OFFSET * max(y.max() for _, y in spectra.values())

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
top = 0.0
for i, s in enumerate(samples):
    x, y = spectra[s]
    ax.plot(x, y + i * step, color=COLORS[i % len(COLORS)], linewidth=0.7)
    ax.text(x[-1], y[-1] + i * step + 0.06 * step, s, ha="right", va="bottom", fontsize=6, color="#333333")
    top = max(top, (y + i * step).max())
for position, label in peaks:
    ax.axvline(position, color="#999999", linewidth=0.4, linestyle=(0, (2, 2)), zorder=0)
    ax.text(position, top * 1.04, label, ha="center", va="bottom", fontsize=5.5, color="#444444")
ax.set_ylim(0, top * 1.12)
ax.set_xlim(min(x.min() for x, _ in spectra.values()), max(x.max() for x, _ in spectra.values()))
if INVERT_X:
    ax.invert_xaxis()
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_xlabel(X_LABEL)
ax.set_ylabel(Y_LABEL)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
