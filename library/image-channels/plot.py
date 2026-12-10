# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Multichannel image with scale bar: a Research Visualization Atlas template.

Shows each channel of a two-channel image in greyscale beside a magenta and
green merge (readable for most colour-blind readers; overlap appears white),
with a scale bar calibrated from the pixel size. Both channels get one linear
display range each, applied identically in every panel.

Data:
  image.png  channel 1 stored in red, channel 2 in green
  PIXEL_SIZE_UM  micrometres per pixel, from the acquisition metadata

Replace image.png with your own image (or load a TIFF with tifffile), set the
pixel size, then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example image is synthetic.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
IMAGE = HERE / "image.png"
OUTPUT = HERE / "output" / "image-channels"
WIDTH_MM, HEIGHT_MM = 120, 46
PIXEL_SIZE_UM = 0.1             # from the microscope metadata; the scale bar depends on it
SCALE_BAR_UM = 5
CHANNELS = ["Cell stain", "Foci marker"]
DISPLAY_PERCENTILES = (0.5, 99.8)   # linear display range per channel; report it in the caption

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
image = plt.imread(IMAGE)[..., :3].astype(float)
channels = []
for k in range(2):
    low, high = np.percentile(image[..., k], DISPLAY_PERCENTILES)
    channels.append(np.clip((image[..., k] - low) / (high - low), 0, 1))
merge = np.dstack([channels[0], channels[1], channels[0]])  # magenta (red + blue) and green
height, width = channels[0].shape
bar_px = SCALE_BAR_UM / PIXEL_SIZE_UM
if bar_px > 0.5 * width:
    raise SystemExit("The scale bar would cover more than half the image: choose a shorter SCALE_BAR_UM.")

# Plot ---------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
panels = [(channels[0], CHANNELS[0]), (channels[1], CHANNELS[1]), (merge, "Merge")]
for ax, (data, title) in zip(axes, panels):
    ax.imshow(data, cmap="gray" if data.ndim == 2 else None, vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(title, fontsize=6.5, loc="left", pad=3)
    ax.axis("off")
merge_ax = axes[2]
x0, y0 = width - 8 - bar_px, height - 10
merge_ax.add_patch(plt.Rectangle((x0, y0), bar_px, 2.5, color="white", linewidth=0))
merge_ax.text(x0 + bar_px / 2, y0 - 3, f"{SCALE_BAR_UM:g} µm", color="white", ha="center", va="bottom", fontsize=6)
axes[0].text(0, height + 3, f"Pixel size {PIXEL_SIZE_UM:g} µm", va="top", fontsize=5.5, color="#555555")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
