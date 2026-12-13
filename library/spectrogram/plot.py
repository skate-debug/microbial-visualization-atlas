# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Spectrogram: a Research Visualization Atlas template.

Shows which frequencies a signal contains, and when: power from a short-time
Fourier transform (Hann window) in decibels relative to the maximum, under
the waveform on the same time axis. The settings used are printed on the
figure.

Data (signal.csv): one row per sample, evenly spaced in time.
  time_s     number  time of the sample, in seconds
  amplitude  number  signal value

Replace signal.csv with your own recording, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example signal is synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "signal.csv"
OUTPUT = HERE / "output" / "spectrogram"
WIDTH_MM, HEIGHT_MM = 89, 80
WINDOW = 256         # samples per window: longer gives finer frequency, coarser time
OVERLAP = 0.75       # fraction of each window shared with the next
DB_RANGE = 70        # dB below the maximum that are shown
MAX_FREQUENCY = None # in Hz; None shows up to half the sampling rate
COLORMAP = "viridis"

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

# Data and transform -------------------------------------------------------
with DATA.open(newline="", encoding="utf-8") as f:
    t, x = np.array([[float(r["time_s"]), float(r["amplitude"])] for r in csv.DictReader(f)]).T
step = np.diff(t)
if np.ptp(step) > 0.01 * step.mean():
    raise SystemExit("Samples are not evenly spaced: resample the signal first.")
fs = 1 / step.mean()
hop = max(1, int(WINDOW * (1 - OVERLAP)))
hann = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(WINDOW) / WINDOW)
starts = np.arange(0, len(x) - WINDOW + 1, hop)
power = np.array([np.abs(np.fft.rfft((x[s:s + WINDOW] - x[s:s + WINDOW].mean()) * hann)) ** 2 for s in starts])
db = 10 * np.log10(power / power.max() + 1e-20)
times = t[0] + (starts + WINDOW / 2) / fs
freqs = np.fft.rfftfreq(WINDOW, 1 / fs)
top = MAX_FREQUENCY or fs / 2

# Plot ---------------------------------------------------------------------
fig, (wave, spec) = plt.subplots(2, 1, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharex=True,
                                 gridspec_kw={"height_ratios": [1, 3]}, layout="constrained")
wave.plot(t, x, color="#333333", linewidth=0.3)
wave.set_ylabel("Amplitude")
wave.set_yticks([])
image = spec.pcolormesh(times, freqs / 1000, db.T, shading="nearest", cmap=COLORMAP, vmin=-DB_RANGE, vmax=0, rasterized=True)
spec.set_ylim(0, top / 1000)
spec.set_xlim(t[0], t[-1])
spec.set_xlabel("Time (s)")
spec.set_ylabel("Frequency (kHz)")
bar = fig.colorbar(image, ax=spec, aspect=20, pad=0.02)
bar.set_label("Power (dB re maximum)")
bar.outline.set_linewidth(0.4)
bar.ax.tick_params(width=0.4, length=2)
wave.set_title(f"Sampling rate {fs:g} Hz; Hann window {WINDOW} samples ({1000 * WINDOW / fs:.0f} ms), "
               f"{OVERLAP:.0%} overlap", fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
