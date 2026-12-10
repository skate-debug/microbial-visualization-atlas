# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Sampling-site map: a Research Visualization Atlas template.

Shows where samples were collected on an equal-area Equal Earth world map.
Site type is shown by both colour and shape; symbol area shows sampling effort.
The projection is computed here from its published equations, so no GIS
library is needed; use cartopy or geopandas for other projections and layers.

Data:
  sites.csv     one row per site: site, lon, lat (decimal degrees, WGS84),
                habitat (site type), n_samples (sampling effort)
  land.geojson  land polygons (Natural Earth 1:110m, public domain)

Replace sites.csv with your own table, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example sites are synthetic.
"""
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
SITES, LAND = HERE / "sites.csv", HERE / "land.geojson"
OUTPUT = HERE / "output" / "point-map"
WIDTH_MM, HEIGHT_MM = 120, 70
CENTRAL_MERIDIAN = 0
STYLE = {"Soil": ("#E69F00", "o"), "Sediment": ("#009E73", "s"), "Water": ("#0072B2", "^")}  # colour and shape per site type
EFFORT_KEY = [5, 10, 20]   # sample counts shown in the size key
LAND_COLOR = "#E4E4E4"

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


def equal_earth(lon, lat):
    """Equal Earth projection (Savric, Patterson and Jenny, 2019) on a unit sphere."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    d = np.asarray(lon, float) - CENTRAL_MERIDIAN
    lam = np.radians(np.where(d > 180, d - 360, np.where(d < -180, d + 360, d)))  # keeps +180 on the right edge
    theta = np.arcsin(np.sqrt(3) / 2 * np.sin(np.radians(np.asarray(lat, float))))
    t2 = theta**2
    t6 = t2**3
    x = 2 * np.sqrt(3) * lam * np.cos(theta) / (3 * (9 * a4 * t6 * t2 + 7 * a3 * t6 + 3 * a2 * t2 + a1))
    y = theta * (a4 * t6 * t2 + a3 * t6 + a2 * t2 + a1)
    return x, y


def area(n):
    """Marker area in points squared, proportional to the number of samples."""
    return 2 * np.asarray(n, float)


# Data ---------------------------------------------------------------------
with SITES.open(newline="", encoding="utf-8") as f:
    sites = list(csv.DictReader(f))
unknown = {s["habitat"] for s in sites} - set(STYLE)
if unknown:
    raise SystemExit(f"Add a colour and shape for: {', '.join(sorted(unknown))}")
bad = [s["site"] for s in sites if not (-180 <= float(s["lon"]) <= 180 and -90 <= float(s["lat"]) <= 90)]
if bad:
    raise SystemExit(f"Coordinates out of range for: {', '.join(bad)}")
land = json.loads(LAND.read_text(encoding="utf-8"))

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for feature in land["features"]:
    geometry = feature["geometry"]
    polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for rings in polygons:  # exterior ring plus any holes, as one compound path
        paths = [MplPath(np.column_stack(equal_earth(*np.array(ring).T)), closed=True) for ring in rings]
        ax.add_patch(PathPatch(MplPath.make_compound_path(*paths), facecolor=LAND_COLOR, edgecolor="none"))
for lon in range(-180, 181, 60):
    ax.plot(*equal_earth(np.full(91, lon), np.linspace(-90, 90, 91)), color="#CCCCCC", linewidth=0.3, zorder=0)
for lat in range(-60, 61, 30):
    ax.plot(*equal_earth(np.linspace(-180, 180, 181), np.full(181, lat)), color="#CCCCCC", linewidth=0.3, zorder=0)
edge = np.r_[np.linspace(-90, 90, 91), np.linspace(90, -90, 91)]
ax.plot(*equal_earth(np.r_[np.full(91, -180), np.full(91, 180)], edge), color="#999999", linewidth=0.5)

for habitat, (color, marker) in STYLE.items():
    group = [s for s in sites if s["habitat"] == habitat]
    if group:
        x, y = equal_earth([float(s["lon"]) for s in group], [float(s["lat"]) for s in group])
        ax.scatter(x, y, s=area([float(s["n_samples"]) for s in group]), color=color, marker=marker,
                   edgecolor="white", linewidth=0.4, alpha=0.9, zorder=3)
ax.set_aspect("equal")
ax.axis("off")

handles = [Line2D([], [], marker=m, linestyle="", markersize=4.5, markerfacecolor=c, markeredgecolor="white", label=h)
           for h, (c, m) in STYLE.items()]
handles += [Line2D([], [], marker="o", linestyle="", markersize=np.sqrt(area(n)), markerfacecolor="none",
                   markeredgecolor="#555555", markeredgewidth=0.5, label=f"{n} samples") for n in EFFORT_KEY]
fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), handletextpad=0.2, columnspacing=1.1)
ax.text(0.0, 0.0, "Equal Earth projection; land: Natural Earth", transform=ax.transAxes, fontsize=5, color="#777777")

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
