# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Node-link network: a Research Visualization Atlas template.

Shows which entities are linked and how they group into modules. Nodes are
placed by a seeded force-directed layout, coloured by group and sized by
degree; solid and dashed edges show positive and negative weights.

Data:
  nodes.csv  one row per node: id (identifier), group (module or type)
  edges.csv  one row per edge: source, target, weight (signed strength)

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy, matplotlib and networkx. The example network is synthetic.
"""
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx
import numpy as np
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
NODES, EDGES = HERE / "nodes.csv", HERE / "edges.csv"
OUTPUT = HERE / "output" / "node-link"
WIDTH_MM, HEIGHT_MM = 89, 80
SEED = 7   # the layout is random: fix the seed so the figure can be reproduced
COLORS = ["#0072B2", "#E69F00", "#009E73", "#56B4E9"]  # Okabe–Ito; at most four groups stay distinct when any two can touch
POSITIVE, NEGATIVE = "#9A9A9A", "#333333"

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
    nodes = list(csv.DictReader(f))
with EDGES.open(newline="", encoding="utf-8") as f:
    edges = list(csv.DictReader(f))
G = nx.Graph()
for node in nodes:
    G.add_node(node["id"], group=node["group"])
for e in edges:
    if e["source"] not in G or e["target"] not in G:
        raise SystemExit(f"Edge {e['source']}-{e['target']} uses a node missing from nodes.csv")
    w = float(e["weight"])
    G.add_edge(e["source"], e["target"], weight=w, strength=abs(w))
groups = list(dict.fromkeys(n["group"] for n in nodes))
if len(groups) > len(COLORS):
    raise SystemExit(f"{len(groups)} groups but {len(COLORS)} colours: merge small groups into Other.")
color = dict(zip(groups, COLORS))
pos = nx.spring_layout(G, weight="strength", seed=SEED)  # Fruchterman-Reingold
degree = dict(G.degree())

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for a, b, data in G.edges(data=True):
    (x0, y0), (x1, y1) = pos[a], pos[b]
    negative = data["weight"] < 0
    ax.plot([x0, x1], [y0, y1], color=NEGATIVE if negative else POSITIVE, linewidth=0.3 + 0.8 * data["strength"],
            linestyle=(0, (2.5, 1.5)) if negative else "solid", alpha=0.8, zorder=1, solid_capstyle="round")
xy = np.array([pos[n] for n in G.nodes])
ax.scatter(xy[:, 0], xy[:, 1], s=[6 + 5 * degree[n] for n in G.nodes], c=[color[G.nodes[n]["group"]] for n in G.nodes],
           edgecolor="white", linewidth=0.5, zorder=2)
ax.set_aspect("equal")
ax.axis("off")

handles = [Line2D([], [], marker="o", linestyle="", markersize=4, markerfacecolor=color[g], markeredgecolor="white",
                  label=g) for g in groups]
handles += [Line2D([], [], color=POSITIVE, linewidth=0.9, label="Positive"),
            Line2D([], [], color=NEGATIVE, linewidth=0.9, linestyle=(0, (2.5, 1.5)), label="Negative")]
fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), handlelength=1.6, columnspacing=1,
           handletextpad=0.4)
ax.set_title(f"{G.number_of_nodes()} nodes, {G.number_of_edges()} edges; node area shows degree",
             fontsize=6, color="#444444", loc="left")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
