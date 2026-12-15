# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Kymograph: a Research Visualization Atlas template.

Shows intensity along a line through time: each image row is one frame, so a
track shows displacement across time. Velocity is Δposition / Δtime. The left panel is
the kymograph alone; the right panel repeats it, at the same display range,
with the traced tracks drawn over it and their velocities in the legend.

Data
  kymograph.png  one row per frame, one column per position along the line
                 (export it from Fiji/ImageJ: Analyze > Multi Kymograph)
  tracks.csv     one row per point along a traced track
    track        category  track name
    position_um  number    position along the line, in micrometres
    time_s       number    time, in seconds

Replace both files with your own, set the pixel size and frame interval, then
run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
IMAGE = HERE / "kymograph.png"
TRACKS = HERE / "tracks.csv"
OUTPUT = HERE / "output" / "kymograph"
WIDTH_MM, HEIGHT_MM = 89, 75
PIXEL_SIZE_UM = 0.1        # from the microscope metadata
FRAME_INTERVAL_S = 0.5     # time between frames
DISPLAY_PERCENTILES = (0.5, 99.8)   # one linear display range for both panels; report it in the caption
INVERT = True              # dark signal on white, as often printed; False for white on black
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
image = plt.imread(IMAGE)
if image.ndim == 3:
    image = image[..., :3].mean(axis=2)   # grey PNGs are often saved as RGB
low, high = np.percentile(image, DISPLAY_PERCENTILES)
frames, width = image.shape
with TRACKS.open(newline="", encoding="utf-8") as f:
    points = [(r["track"], float(r["position_um"]), float(r["time_s"])) for r in csv.DictReader(f)]
tracks = {}
for name, x, t in points:
    tracks.setdefault(name, []).append((t, x))
if len(tracks) > len(COLORS):
    raise SystemExit(f"{len(tracks)} tracks but {len(COLORS)} colours: show fewer, or plot velocities separately.")
# Pixel centres sit at whole multiples of the pixel size and frame interval.
extent = (-0.5 * PIXEL_SIZE_UM, (width - 0.5) * PIXEL_SIZE_UM,
          (frames - 0.5) * FRAME_INTERVAL_S, -0.5 * FRAME_INTERVAL_S)


def velocities(path):
    """Velocity of each straight segment of a track, in µm/s."""
    path = sorted(path)
    return [(x1 - x0) / (t1 - t0) for (t0, x0), (t1, x1) in zip(path, path[1:]) if t1 > t0]


# Plot ---------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), sharey=True, layout="constrained")
handles = []
for ax, title in zip(axes, ("Kymograph", "Traced tracks")):
    ax.imshow(image, cmap="gray_r" if INVERT else "gray", vmin=low, vmax=high, extent=extent, aspect="auto",
              interpolation="nearest")
    ax.set_title(title, fontsize=6.5, loc="left", pad=3)
    ax.set_xlabel("Position (µm)")
for i, (name, path) in enumerate(tracks.items()):
    t, x = np.array(sorted(path)).T
    axes[1].plot(x, t, color=COLORS[i], linewidth=1.1, solid_capstyle="round")
    speeds = ", ".join(f"{v:+.2f}".replace("-", "−") for v in velocities(path))
    handles.append(Line2D([], [], color=COLORS[i], linewidth=1.1, label=f"{name}: {speeds} µm/s"))
axes[0].set_ylabel("Time (s)")
fig.legend(handles=handles, loc="outside lower center", ncol=min(len(handles), 2), handlelength=1.2,
           columnspacing=1.2)
fig.suptitle(f"Pixel {PIXEL_SIZE_UM:g} µm, frame interval {FRAME_INTERVAL_S:g} s; positive velocities run left to right",
             fontsize=6, color="#444444", x=0.02, ha="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
