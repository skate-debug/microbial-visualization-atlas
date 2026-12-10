# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Research Visualization Atlas contributors
"""Time series with events: a Research Visualization Atlas template.

Shows repeated measurements of one quantity for a few series on a shared time
axis, with event periods shaded and each series named at its end. Lines break
across gaps longer than MAX_GAP_DAYS instead of implying continuity.

Data:
  data.csv    one row per measurement: date (YYYY-MM-DD), series, value
  events.csv  one row per event: start, end (YYYY-MM-DD), label

Replace both files with your own, edit the settings, then run:
    python plot.py
The figure is written to output/ as SVG, PDF and a 600-dpi PNG.
Requires numpy and matplotlib. The example data are synthetic.
"""
import csv
import datetime as dt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only: exact physical size, no window
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np

HERE = Path(__file__).resolve().parent

# Settings -----------------------------------------------------------------
DATA, EVENTS = HERE / "data.csv", HERE / "events.csv"
OUTPUT = HERE / "output" / "time-series"
WIDTH_MM, HEIGHT_MM = 89, 60
Y_LABEL = r"Dissolved oxygen (mg L$^{-1}$)"
X_LABEL = "Date (2026)"
MAX_GAP_DAYS = 10    # break the line across longer gaps
SHOW_POINTS = True   # mark the sampling dates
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
with DATA.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
with EVENTS.open(newline="", encoding="utf-8") as f:
    events = list(csv.DictReader(f))
series = list(dict.fromkeys(r["series"] for r in rows))
if len(series) > len(COLORS):
    raise SystemExit(f"{len(series)} series but {len(COLORS)} colours: use panels instead.")
data = {}
for s in series:
    points = sorted((dt.date.fromisoformat(r["date"]), float(r["value"])) for r in rows if r["series"] == s)
    dates, values = [p[0] for p in points], [p[1] for p in points]
    for i in range(len(dates) - 1, 0, -1):  # insert a break where sampling paused
        if (dates[i] - dates[i - 1]).days > MAX_GAP_DAYS:
            dates.insert(i, dates[i - 1] + (dates[i] - dates[i - 1]) / 2)
            values.insert(i, np.nan)
    data[s] = (dates, np.array(values))

# Plot ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(WIDTH_MM / 25.4, HEIGHT_MM / 25.4), layout="constrained")
for e in events:
    start, end = dt.date.fromisoformat(e["start"]), dt.date.fromisoformat(e["end"])
    ax.axvspan(start, end + dt.timedelta(days=1), color="#000000", alpha=0.07, linewidth=0)
    ax.text(start + (end - start) / 2, 1.0, e["label"], transform=ax.get_xaxis_transform(), ha="center", va="bottom",
            fontsize=6, color="#444444")
last_date = max(d[-1] for d, _ in data.values())
ends = []
for i, s in enumerate(series):
    dates, values = data[s]
    ax.plot(dates, values, color=COLORS[i], linewidth=0.9)
    if SHOW_POINTS:
        ax.scatter(dates, values, s=2, color=COLORS[i], linewidths=0)
    ends.append([values[~np.isnan(values)][-1], s])
ends.sort(reverse=True)
span = np.nanmax([np.nanmax(v) for _, v in data.values()]) - np.nanmin([np.nanmin(v) for _, v in data.values()])
for k in range(1, len(ends)):  # keep end labels at least 6% of the range apart
    ends[k][0] = min(ends[k][0], ends[k - 1][0] - 0.06 * span)
for y_end, s in ends:
    ax.text(last_date + dt.timedelta(days=3), y_end, s, va="center", fontsize=6, color="#333333")
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
ax.set_xlim(min(d[0] for d, _ in data.values()), last_date + dt.timedelta(days=26))
ax.spines["bottom"].set_bounds(mdates.date2num(min(d[0] for d, _ in data.values())), mdates.date2num(last_date))
ax.set_xlabel(X_LABEL)
ax.set_ylabel(Y_LABEL)

# Export -------------------------------------------------------------------
OUTPUT.parent.mkdir(exist_ok=True)
for ext in ("svg", "pdf", "png"):
    fig.savefig(f"{OUTPUT}.{ext}", dpi=600)
