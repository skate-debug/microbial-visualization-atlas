# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Bode plot: a Research Visualization Atlas template.

Shows a system's frequency response: gain in decibels and phase in degrees
against log frequency, in two aligned panels that share the frequency axis
(never two y-axes in one panel). The first frequency at which each system's
gain falls 3 dB below its low-frequency gain is marked in both panels and
given in the legend.

Data (data.csv): one row per frequency and system.
  frequency_hz  number    frequency, in hertz
  system        category  which system
  magnitude_db  number    gain, in dB (20 log10 of the amplitude ratio)
  phase_deg     number    phase, in degrees

Replace data.csv with your own measurements or model output, edit the
settings, then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example responses are computed from models.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "bode"
WIDTH_MM, HEIGHT_MM = 89, 80
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9"]  # Okabe–Ito
MARK_3DB = True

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
systems = list(dict.fromkeys(r["system"] for r in rows))
curves = {}
for s in systems:
    pts = sorted((float(r["frequency_hz"]), float(r["magnitude_db"]), float(r["phase_deg"])) for r in rows if r["system"] == s)
    curves[s] = np.array(pts).T


def minus_3db(f, gain):
    """First frequency where the gain falls 3 dB below its low-frequency value, interpolated on log frequency."""
    below = np.flatnonzero(gain < gain[0] - 3)
    if not len(below) or below[0] == 0:
        return None
    i = below[0]
    w = (gain[i - 1] - (gain[0] - 3)) / (gain[i - 1] - gain[i])
    return 10 ** (np.log10(f[i - 1]) + w * (np.log10(f[i]) - np.log10(f[i - 1])))


# Plot ---------------------------------------------------------------------
fig, (top, bottom) = plt.subplots(2, 1, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharex=True, layout="constrained")
for i, s in enumerate(systems):
    f, gain, phase = curves[s]
    corner = minus_3db(f, gain) if MARK_3DB else None
    label = f"{s} (\u22123 dB at {corner:,.0f} Hz)" if corner else s
    top.semilogx(f, gain, color=COLORS[i], linewidth=1, label=label)
    bottom.semilogx(f, phase, color=COLORS[i], linewidth=1)
    if corner:
        for ax in (top, bottom):
            ax.axvline(corner, color=COLORS[i], linewidth=0.5, linestyle=(0, (1, 1.5)))
top.set_ylabel("Gain (dB)")
top.legend(loc="lower left", handlelength=1.4)
bottom.set_ylabel("Phase (°)")
bottom.yaxis.set_major_locator(MultipleLocator(45))
bottom.set_xlabel("Frequency (Hz)")
bottom.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
for ax in (top, bottom):
    ax.grid(axis="both", color="#EEEEEE", linewidth=0.5)
    ax.set_axisbelow(True)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
