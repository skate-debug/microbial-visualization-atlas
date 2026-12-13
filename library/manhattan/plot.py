# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Manhattan plot: a Research Visualization Atlas template.

Shows a genome-wide scan: the negative log10 P value of each variant against
its position, chromosomes in alternating shades, with the genome-wide and
suggestive thresholds drawn and variants past the genome-wide threshold
highlighted. Each locus is labelled once, at its lead variant, with loci
merged within a window. The genomic inflation factor is printed, because
inflated P values make every peak look stronger.

Data (data.csv): one row per variant.
  chromosome  number  chromosome number (code X, Y and MT as 23, 24 and 25)
  position    number  position, in bases
  p_value     number  P value of the association test

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG; the points
are rasterized, so files stay small with millions of variants.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from pathlib import Path
from statistics import NormalDist

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "manhattan"
WIDTH_MM, HEIGHT_MM = 120, 58
GENOME_WIDE = 5e-8         # the conventional genome-wide threshold for common variants
SUGGESTIVE = 1e-5          # None to leave it out
LOCUS_WINDOW_BP = 1_000_000   # hits closer than this to a stronger hit join its locus
SHADES = ["#0072B2", "#56B4E9"]   # alternating chromosomes
HIT_COLOR = "#D55E00"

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
    rows = [(int(r["chromosome"]), int(r["position"]), float(r["p_value"])) for r in csv.DictReader(f)]
chrom, pos, p = (np.array(c) for c in zip(*rows))
if ((p <= 0) | (p > 1)).any():
    raise SystemExit("p_value must lie in (0, 1]: check for zeros written by underflow.")
order = np.lexsort((pos, chrom))
chrom, pos, p = chrom[order], pos[order], p[order]
y = -np.log10(p)

chromosomes = np.unique(chrom)
gap = 0.01 * sum(pos[chrom == c].max() for c in chromosomes)   # space between chromosomes
offset, start, centres = {}, 0.0, []
for c in chromosomes:
    offset[c] = start
    centres.append(start + pos[chrom == c].max() / 2)
    start += pos[chrom == c].max() + gap
x = pos + np.array([offset[c] for c in chrom])

# Genomic inflation: the median association chi-square over its expected median, 0.4549.
z = NormalDist().inv_cdf(1 - np.median(p) / 2)
inflation = z ** 2 / 0.454936

# Loci: the strongest hit, then the next strongest outside its window, and so on.
hits = np.flatnonzero(p < GENOME_WIDE)
leads = []
for i in hits[np.argsort(p[hits])]:
    if all(chrom[i] != chrom[j] or abs(pos[i] - pos[j]) > LOCUS_WINDOW_BP for j in leads):
        leads.append(i)


def sci(v):
    """5e-08 as 5 × 10⁻⁸, with the exponent set as math text."""
    mantissa, exponent = f"{v:.0e}".split("e")
    return f"{mantissa} × 10$^{{{int(exponent)}}}$"


# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for k, c in enumerate(chromosomes):
    keep = (chrom == c) & (p >= GENOME_WIDE)
    ax.scatter(x[keep], y[keep], s=2.5, color=SHADES[k % 2], linewidths=0, rasterized=True)
ax.scatter(x[hits], y[hits], s=4, color=HIT_COLOR, linewidths=0, rasterized=True, zorder=3)
ax.axhline(-np.log10(GENOME_WIDE), color="#333333", linewidth=0.5, linestyle=(0, (4, 2)))
if SUGGESTIVE:
    ax.axhline(-np.log10(SUGGESTIVE), color="#999999", linewidth=0.5, linestyle=(0, (1, 1.5)))
for i in leads:
    ax.annotate(f"{chrom[i]}:{pos[i] / 1e6:.1f} Mb", (x[i], y[i]), xytext=(0, 3), textcoords="offset points",
                ha="center", va="bottom", fontsize=5.5)
ax.set_xticks(centres, [str(c) for c in chromosomes])
ax.tick_params(axis="x", length=0)
ax.set_xlim(-gap, start)
ax.set_ylim(0, max(y.max(), -np.log10(GENOME_WIDE)) * 1.12)
ax.set_xlabel("Chromosome")
ax.set_ylabel(r"$-\log_{10}P$")
ax.set_title(f"{len(p):,} variants; genomic inflation λ = {inflation:.2f}; dashed: P = {sci(GENOME_WIDE)}"
             + (f"; dotted: P = {sci(SUGGESTIVE)}" if SUGGESTIVE else ""), fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600 if ext == "png" else 300)   # dpi of the rasterized points in SVG and PDF
