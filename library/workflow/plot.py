# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Analysis workflow diagram: a Research Visualization Atlas template.

Shows which inputs and steps each result depends on. Boxes are drawn from a
table, so the diagram is versioned with the analysis. Arrows mean "is an input
to", not "happened before". Box style distinguishes data, steps, legacy
branches and outputs; legacy arrows are dashed.

Data:
  nodes.csv  one row per box: id, label, column, row (grid position),
             kind (data, step, legacy or output)
  edges.csv  one row per dependency: from, to

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires matplotlib. The example workflow is illustrative.
"""
import csv
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
NODES, EDGES = HERE / "nodes.csv", HERE / "edges.csv"
OUTPUT = HERE / "output" / "workflow"
WIDTH_MM, HEIGHT_MM = 120, 50
BOX_W, BOX_H = 0.8, 0.62     # in grid units (columns and rows are 1 apart)
WRAP = 12                    # characters per line inside a box
STYLE = {  # kind: (fill, edge colour, line style, legend label)
    "data": ("#EEF3F8", "#0072B2", "solid", "Data"),
    "step": ("#FFFFFF", "#333333", "solid", "Analysis step"),
    "legacy": ("#FFFFFF", "#999999", (0, (3, 2)), "Legacy branch"),
    "output": ("#333333", "#333333", "solid", "Output"),
}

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
with NODES.open(newline="", encoding="utf-8") as f:
    nodes = {r["id"]: {**r, "x": float(r["column"]), "y": -float(r["row"])} for r in csv.DictReader(f)}
with EDGES.open(newline="", encoding="utf-8") as f:
    edges = list(csv.DictReader(f))
stray = {e[k] for e in edges for k in ("from", "to")} - set(nodes)
if stray:
    raise SystemExit(f"Edges use unknown boxes: {', '.join(sorted(stray))}")
unknown = {n["kind"] for n in nodes.values()} - set(STYLE)
if unknown:
    raise SystemExit(f"Unknown kinds: {', '.join(sorted(unknown))}; use {', '.join(STYLE)}")

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
boxes = {}
for key, n in nodes.items():
    fill, edge, line, _ = STYLE[n["kind"]]
    box = FancyBboxPatch((n["x"] - BOX_W / 2, n["y"] - BOX_H / 2), BOX_W, BOX_H, boxstyle="round,pad=0,rounding_size=0.06",
                         facecolor=fill, edgecolor=edge, linewidth=0.7, linestyle=line, zorder=2)
    ax.add_patch(box)
    boxes[key] = box
    ax.text(n["x"], n["y"], "\n".join(textwrap.wrap(n["label"], WRAP)), ha="center", va="center", fontsize=5.8,
            color="white" if n["kind"] == "output" else "#222222", zorder=3, linespacing=1.15)
for e in edges:
    a, b = nodes[e["from"]], nodes[e["to"]]
    legacy = "legacy" in (a["kind"], b["kind"])
    ax.add_patch(FancyArrowPatch((a["x"], a["y"]), (b["x"], b["y"]), patchA=boxes[e["from"]], patchB=boxes[e["to"]],
                                 arrowstyle="-|>", mutation_scale=6, linewidth=0.6, shrinkA=1, shrinkB=1.5,
                                 color="#999999" if legacy else "#555555", linestyle=(0, (3, 2)) if legacy else "solid",
                                 zorder=1))
xs = [n["x"] for n in nodes.values()]
ys = [n["y"] for n in nodes.values()]
ax.set_xlim(min(xs) - 0.5, max(xs) + 0.5)
ax.set_ylim(min(ys) - 0.5, max(ys) + 0.5)
ax.set_aspect("equal")
ax.axis("off")
kinds = [k for k in STYLE if k in {n["kind"] for n in nodes.values()}]
fig.legend([Patch(facecolor=STYLE[k][0], edgecolor=STYLE[k][1], linestyle=STYLE[k][2], linewidth=0.7) for k in kinds],
           [STYLE[k][3] for k in kinds], loc="outside lower center", ncol=len(kinds), handlelength=1.4, handleheight=1)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
