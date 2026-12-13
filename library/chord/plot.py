# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Chord diagram: a Research Visualization Atlas template.

Shows directed flows among a few groups. Each group's arc has a solid part for
what leaves it and a pale part for what arrives; ribbons run from the source's
solid part to the target's pale part, in the source's colour, with widths
proportional to the flow.

Data (data.csv): one row per flow.
  from   category  source group
  to     category  target group
  value  number    amount flowing, in one stated unit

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
from matplotlib.patches import PathPatch, Wedge
from matplotlib.path import Path as MplPath

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "chord"
WIDTH_MM, HEIGHT_MM = 89, 89
UNIT = "individuals"
GROUP_ORDER = None   # None keeps the order of first appearance
GAP_DEGREES = 3      # gap between neighbouring arcs
VIEW = 1.55          # half-width of the view, in circle radii: raise it if long group names are cut off
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9", "#D55E00", "#CC79A7"]  # Okabe–Ito; neighbours stay distinct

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
    flows = [(r["from"], r["to"], float(r["value"])) for r in csv.DictReader(f)]
groups = GROUP_ORDER or list(dict.fromkeys(g for a, b, _ in flows for g in (a, b)))
if len(groups) > len(COLORS):
    raise SystemExit(f"{len(groups)} groups but {len(COLORS)} colours: merge small groups or use a heatmap.")
color = dict(zip(groups, COLORS))
out_total = {g: sum(v for a, _, v in flows if a == g) for g in groups}
in_total = {g: sum(v for _, b, v in flows if b == g) for g in groups}
total = sum(out_total.values()) + sum(in_total.values())
per_unit = (360 - GAP_DEGREES * len(groups)) / total

# Arc positions, in degrees counter-clockwise from the top: each group's outflow, then its inflow.
start, angle = {}, 90.0
for g in groups:
    start[g] = angle
    angle -= (out_total[g] + in_total[g]) * per_unit + GAP_DEGREES
out_cursor = {g: start[g] for g in groups}
in_cursor = {g: start[g] - out_total[g] * per_unit for g in groups}


def point(deg, radius):
    return radius * np.cos(np.radians(deg)), radius * np.sin(np.radians(deg))


def arc(a0, a1, radius, steps=24):
    return [point(a, radius) for a in np.linspace(a0, a1, steps)]


# Plot ---------------------------------------------------------------------
fig = plt.figure(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4))
ax = fig.add_axes((0, 0, 1, 0.93))   # a fixed frame; VIEW leaves room for the labels
R = 1.0
for a, b, v in sorted(flows, key=lambda f: (groups.index(f[0]), groups.index(f[1]))):
    s0, s1 = out_cursor[a], out_cursor[a] - v * per_unit
    t0, t1 = in_cursor[b], in_cursor[b] - v * per_unit
    out_cursor[a], in_cursor[b] = s1, t1
    verts = arc(s0, s1, R) + [(0, 0), point(t0, R)] + arc(t0, t1, R)[1:] + [(0, 0), point(s0, R)]
    codes = ([MplPath.MOVETO] + [MplPath.LINETO] * 23 + [MplPath.CURVE3, MplPath.CURVE3]
             + [MplPath.LINETO] * 23 + [MplPath.CURVE3, MplPath.CURVE3])
    ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=color[a], alpha=0.5, edgecolor="white", linewidth=0.3))
for g in groups:
    out_end = start[g] - out_total[g] * per_unit
    end = out_end - in_total[g] * per_unit
    ax.add_patch(Wedge((0, 0), R + 0.08, out_end, start[g], width=0.06, facecolor=color[g], linewidth=0))
    ax.add_patch(Wedge((0, 0), R + 0.08, end, out_end, width=0.06, facecolor=color[g], alpha=0.35, linewidth=0))
    mid = (start[g] + end) / 2
    x, y = point(mid, R + 0.14)
    c, s = np.cos(np.radians(mid)), np.sin(np.radians(mid))   # labels grow away from the circle
    ax.text(x, y, f"{g}\n{out_total[g]:g} out\n{in_total[g]:g} in", fontsize=6, linespacing=1.25,
            ha="left" if c > 0.3 else "right" if c < -0.3 else "center",
            va="bottom" if s > 0.3 else "top" if s < -0.3 else "center",
            multialignment="left" if c > 0.3 else "right" if c < -0.3 else "center")
ax.set_xlim(-VIEW, VIEW)
ax.set_ylim(-VIEW * 0.93, VIEW * 0.93)   # the frame is 0.93 times as tall as it is wide
ax.set_aspect("equal")
ax.axis("off")
fig.text(0.02, 0.98, f"Ribbon width: {UNIT} moving (total {sum(v for *_, v in flows):g}); "
         "solid arcs leave, pale arcs arrive", fontsize=6, color="#444444", va="top")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
