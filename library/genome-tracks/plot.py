# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Genome tracks with synteny: a Research Visualization Atlas template.

Shows genes as arrows on aligned tracks for a few related genomes, coloured by
function category, with shaded links between homologous genes on neighbouring
tracks. Link opacity shows percent identity.

Data:
  genes.csv  one row per gene: genome, start, end (bases), strand (1 or -1),
             gene (name), category (function category)
  links.csv  one row per homologous pair on adjacent tracks:
             genome1, start1, end1, genome2, start2, end2, identity (percent)

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example loci are synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.patches import Patch, Polygon

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
GENES, LINKS = HERE / "genes.csv", HERE / "links.csv"
OUTPUT = HERE / "output" / "genome-tracks"
WIDTH_MM, HEIGHT_MM = 120, 62
CATEGORY_COLORS = {"Metabolism": "#0072B2", "Transport": "#E69F00", "Regulation": "#009E73",
                   "Mobile element": "#56B4E9", "Hypothetical": "#BBBBBB"}   # Okabe–Ito; grey for unknown function
TRACK_GAP = 1.0        # vertical distance between tracks
ARROW_HALF = 0.16      # half the arrow height
SCALE_BAR_BP = 2000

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
with GENES.open(newline="", encoding="utf-8") as f:
    genes = [{**r, "start": float(r["start"]), "end": float(r["end"]), "strand": int(r["strand"])} for r in csv.DictReader(f)]
with LINKS.open(newline="", encoding="utf-8") as f:
    links = list(csv.DictReader(f))
unknown = {g["category"] for g in genes} - set(CATEGORY_COLORS)
if unknown:
    raise SystemExit(f"Add colours for: {', '.join(sorted(unknown))}")
genomes = list(dict.fromkeys(g["genome"] for g in genes))
y_of = {name: -i * TRACK_GAP for i, name in enumerate(genomes)}
identities = np.array([float(l["identity"]) for l in links]) if links else np.array([100.0])
low_id, high_id = identities.min(), identities.max()


def arrow(start, end, strand, y):
    """Gene outline: a box with a pointed end in the direction of transcription."""
    head = min(0.35 * (end - start), 300)
    h = ARROW_HALF
    if strand >= 0:
        return [(start, y - h), (end - head, y - h), (end, y), (end - head, y + h), (start, y + h)]
    return [(end, y - h), (start + head, y - h), (start, y), (start + head, y + h), (end, y + h)]


# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for l in links:
    y1, y2 = y_of[l["genome1"]] - ARROW_HALF - 0.03, y_of[l["genome2"]] + ARROW_HALF + 0.03
    strength = 0.12 + 0.5 * (float(l["identity"]) - low_id) / max(high_id - low_id, 1e-9)
    ax.add_patch(Polygon([(float(l["start1"]), y1), (float(l["end1"]), y1), (float(l["end2"]), y2), (float(l["start2"]), y2)],
                         facecolor="#555555", alpha=strength, linewidth=0))
for name in genomes:
    track = [g for g in genes if g["genome"] == name]
    left, right = min(g["start"] for g in track), max(g["end"] for g in track)
    ax.plot([left, right], [y_of[name]] * 2, color="#999999", linewidth=0.5, zorder=1)
    for g in track:
        ax.add_patch(Polygon(arrow(g["start"], g["end"], g["strand"], y_of[name]), facecolor=CATEGORY_COLORS[g["category"]],
                             edgecolor="white", linewidth=0.4, zorder=2))
    ax.text(left - 250, y_of[name], name, ha="right", va="center", fontsize=6.5)
x_max = max(g["end"] for g in genes)
y_bar = y_of[genomes[-1]] - 0.55
ax.plot([x_max - SCALE_BAR_BP, x_max], [y_bar, y_bar], color="black", linewidth=0.8)
ax.text(x_max - SCALE_BAR_BP / 2, y_bar - 0.08, f"{SCALE_BAR_BP / 1000:g} kb", ha="center", va="top", fontsize=6)
ax.set_xlim(min(g["start"] for g in genes) - 2600, x_max + 200)
ax.set_ylim(y_bar - 0.35, 0.45)
ax.axis("off")

present = [c for c in CATEGORY_COLORS if c in {g["category"] for g in genes}]
handles = [Patch(color=CATEGORY_COLORS[c], label=c) for c in present]
handles += [Patch(color="#555555", alpha=a, label=f"{v:.0f}% identity") for a, v in ((0.12, low_id), (0.62, high_id))]
fig.legend(handles=handles, loc="outside lower center", ncol=4, handlelength=1, handleheight=0.9, columnspacing=1.2)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
