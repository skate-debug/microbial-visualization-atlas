# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Sankey diagram: a Research Visualization Atlas template.

Shows how a conserved quantity, or a membership, divides and recombines
between stages. Node height and ribbon width are proportional to the value.
The script stops if what enters a middle node differs from what leaves it.

Data (data.csv): one row per flow between adjacent stages.
  from_stage, from  category  stage and node the flow leaves
  to_stage, to      category  stage and node the flow enters
  value             number    amount flowing, in one stated unit

Replace data.csv with your own table in the same shape, edit the settings,
then run:  python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA = HERE / "data.csv"
OUTPUT = HERE / "output" / "sankey"
WIDTH_MM, HEIGHT_MM = 89, 70
UNIT = "genomes"
FIRST_STAGE_COLORS = {"Soil": "#E69F00", "Sediment": "#009E73", "Water": "#0072B2"}  # ribbons take their source colour
LATER_COLOR = "#BBBBBB"   # ribbons and nodes after the first stage
NODE_WIDTH = 0.07         # in stage units (stages are 1 apart)
GAP = 0.03                # space between nodes, as a fraction of the stage total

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
    flows = [{**r, "value": float(r["value"])} for r in csv.DictReader(f)]
stages = list(dict.fromkeys(s for r in flows for s in (r["from_stage"], r["to_stage"])))
inflow, outflow = defaultdict(float), defaultdict(float)
for r in flows:
    outflow[(r["from_stage"], r["from"])] += r["value"]
    inflow[(r["to_stage"], r["to"])] += r["value"]
unbalanced = [k for k in inflow if k in outflow and abs(inflow[k] - outflow[k]) > 1e-9 * max(inflow[k], 1)]
if unbalanced:
    raise SystemExit("Flows are not conserved at: " + ", ".join(f"{s}: {n}" for s, n in unbalanced))
size = {k: max(inflow.get(k, 0), outflow.get(k, 0)) for k in set(inflow) | set(outflow)}

# Order nodes: the first stage keeps file order; each later stage sits at the
# weighted mean position of its sources, which reduces crossings.
order = {stages[0]: list(dict.fromkeys(r["from"] for r in flows if r["from_stage"] == stages[0]))}
for prev, stage in zip(stages, stages[1:]):
    rank = {n: i for i, n in enumerate(order[prev])}
    pull = defaultdict(lambda: [0.0, 0.0])
    for r in flows:
        if r["from_stage"] == prev and r["to_stage"] == stage:
            pull[r["to"]][0] += rank[r["from"]] * r["value"]
            pull[r["to"]][1] += r["value"]
    order[stage] = sorted(pull, key=lambda n: pull[n][0] / pull[n][1])

total = max(sum(size[(s, n)] for n in order[s]) for s in stages)
top = {}
for s in stages:  # each stage stacks its nodes from the top, centred vertically
    height = sum(size[(s, n)] for n in order[s]) + GAP * total * (len(order[s]) - 1)
    y = (total * (1 + GAP * 4) + height) / 2
    for n in order[s]:
        top[(s, n)] = y
        y -= size[(s, n)] + GAP * total


def ribbon(x0, x1, y0_top, y0_bottom, y1_top, y1_bottom, steps=40):
    """A smooth band between two vertical slices, using a cubic ease."""
    t = np.linspace(0, 1, steps)
    ease = 3 * t**2 - 2 * t**3
    xs = x0 + (x1 - x0) * t
    upper = y0_top + (y1_top - y0_top) * ease
    lower = y0_bottom + (y1_bottom - y0_bottom) * ease
    return np.r_[xs, xs[::-1]], np.r_[upper, lower[::-1]]


# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
out_cursor, in_cursor = dict(top), dict(top)
for i, (prev, stage) in enumerate(zip(stages, stages[1:])):
    pair = [r for r in flows if r["from_stage"] == prev and r["to_stage"] == stage]
    pair.sort(key=lambda r: (order[prev].index(r["from"]), order[stage].index(r["to"])))
    for r in pair:
        a, b, v = (prev, r["from"]), (stage, r["to"]), r["value"]
        xs, ys = ribbon(i + NODE_WIDTH / 2, i + 1 - NODE_WIDTH / 2, out_cursor[a], out_cursor[a] - v, in_cursor[b], in_cursor[b] - v)
        ax.fill(xs, ys, color=FIRST_STAGE_COLORS.get(r["from"], LATER_COLOR) if i == 0 else LATER_COLOR,
                alpha=0.45, linewidth=0)
        out_cursor[a] -= v
        in_cursor[b] -= v
for i, s in enumerate(stages):
    for n in order[s]:
        h = size[(s, n)]
        ax.add_patch(plt.Rectangle((i - NODE_WIDTH / 2, top[(s, n)] - h), NODE_WIDTH, h, linewidth=0,
                                   color=FIRST_STAGE_COLORS.get(n, "#666666") if i == 0 else "#666666"))
        ax.text(i + NODE_WIDTH / 2 + 0.03, top[(s, n)] - h / 2, f"{n} ({h:g})", ha="left", va="center", fontsize=6)
    ax.text(i, total * (1 + GAP * 4) + 0.02 * total, s, ha="center", va="bottom", fontsize=6.5, fontweight="bold")
ax.set_xlim(-0.12, len(stages) - 1 + 0.66)  # room for the last labels
ax.set_ylim(0, total * (1.07 + GAP * 4))
ax.axis("off")
ax.set_title(f"Ribbon width: number of {UNIT} (total {total:g})", fontsize=6, color="#444444", loc="left", pad=8)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
